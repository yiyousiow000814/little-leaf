extends RefCounted
## Scene-owned. Prepare during asset loading, not when a patron starts paying.
## The register owns the only pick surface. Effects below contain no body or actor.

const Frames = preload("res://scripts/rendering/asset_frames.gd")
const FX := "res://assets/effects/daybook/daybook-"
const EXCHANGE := "daybook_fx/exchange"
const EXCHANGE_SHA := "74f3d7baa70c821bbac5c2986b8609d049cebee745e5c5476901f6ae19aaef75"
const ENTRY_SHA := [
	"c4ead5ff85d14fc9dfb482fd7aae578af8ee090f523305e0736fbb24f120079d",
	"6d51b36d07e0f02c91408df7c0385b5d6efc84bda37d18418c278bdfc12fdddf",
	"63054599ba9d429dff7f38834e5dfd14037ed0fad77c152df23dbbaf8bdd61a5",
	"5b72d1084a1c2ee65a795a6684e1f2425a66a496f27fcb61c7e8c70d160200f4",
]
const BELL_TICK := 20
const RELEASE_TICK := 37
const PURSE_TICK := 40
const SETTLEMENT_TICK := 96
const PAYMENT_SOUNDS := {BELL_TICK:"bell", 73:"coin"}
const ENTRY_SOUNDS := {116:"page", 193:"ink", 259:"flourish", 360:"lower", 372:"upper"}
const END_TICK := 482

var _bank := Frames.new()
var _facings := {}


func _append(path: String, digest: String, id: String) -> bool:
	if _bank.assets.has(id):
		return true
	if not FileAccess.file_exists(path) or FileAccess.get_sha256(path) != digest:
		return false
	var data = bytes_to_var(FileAccess.get_file_as_bytes(path))
	return data is Dictionary and _bank.load_pack(data) and _bank.assets.has(id)


func prepare(facing: int) -> bool:
	if _facings.has(facing):
		return true
	if facing < 0 or facing >= ENTRY_SHA.size():
		return false
	if not _append(FX + "exchange.frames", EXCHANGE_SHA, EXCHANGE):
		return false
	var key := "daybook_fx/entry/t%d" % facing
	if not _append(FX + "entry-t%d.frames" % facing, ENTRY_SHA[facing], key):
		return false
	var exchange = _bank.assets[EXCHANGE].directions[facing].exchange
	var tail = _bank.assets[key].directions[facing].entry
	if exchange.frames.size() * 2 != SETTLEMENT_TICK or tail.frames.size() * 2 != END_TICK - SETTLEMENT_TICK:
		return false
	# Index once. Never submit the transparent sentinel or expose a partial facing.
	var poses := []
	for clip in [exchange, tail]:
		for frame in clip.frames:
			var slots := {}
			for layer in frame:
				if layer.slot != "body":
					slots[layer.slot] = layer.cell
			slots.make_read_only()
			poses.append(slots)
	_facings[facing] = poses
	return true


## Source lookup only. A source flash is not permission to show a receipt.
func cells(facing: int, tick: int) -> Dictionary:
	if not _facings.has(facing) or tick < 0 or tick >= END_TICK:
		return {}
	return _facings[facing][tick >> 1]

# Presentation only. The live checkout owns the payment clock and emits the
# receipt. The clerk may finish the entry while the customer walks away.
const Motion = preload("res://scripts/rendering/cast_motion.gd")
const RIGHT := Vector3(.70710678,0,-.70710678)
const DOWN := Vector3(.35355339,-.8660254,.35355339)
var desk := {}
var clerk_key := ""
var guest_key := ""
var _paid_at := -1.0
var _slot := -1
var _tick := 0
var _frame := {}
var _origin := Vector2.ZERO
var _pouch_shift := Vector2.ZERO
var _pen_grip := Vector2.INF

# The exchange clip starts with a pouch already in hand. Keep its local
# clock separate from the bell, without moving the payment or receipt.
func _exchange_tick()->float:
	if _tick>=SETTLEMENT_TICK:return _tick
	return remap(_tick,PURSE_TICK,SETTLEMENT_TICK,0.0,SETTLEMENT_TICK)

# Keep the writing hand in the clear strip between the cheek and the page.
func _ink_offset():
	return [Vector2(-2,5),Vector2(-4,0),Vector2(4,0),Vector2(2,5)][desk.rot]

# The rear work cell can be reached within the route tolerance.
# Do not let that small difference carry through to the writing hand.
static func stance(register,position:Vector2,cashier:bool)->Vector2:
	var normal=Vector2.DOWN.rotated(register.rot*PI/2)
	var center=Vector2(register.x+.5,register.z+.5)
	if not cashier:
		return -normal*.22*(1-smoothstep(.0,.56,position.distance_to(center+normal)))
	var rear=center-normal
	if position.distance_to(rear)>.03:return Vector2.ZERO
	var across=[0.0,-.075,.075,0.0][register.rot]
	return rear-position+Vector2(across,.245).rotated(register.rot*PI/2)

func settled(id,now):
	if guest_key=="guest_%s"%id and not desk.is_empty():
		_paid_at=now

func submit(a,rows,show_service):
	var g=a.game
	clerk_key=""
	guest_key=""
	if not show_service or g.editing or g.save_recovery_blocked:
		_paid_at=-1
		return
	for i in g.staff_states.size():
		var worker=g.staff_states[i]
		if worker.role!="cashier" or not worker.on_duty:continue
		if worker.art_action=="taking_payment" and worker.job_kind=="take_payment":
			_paid_at=-1
			var order=g.service_guests.get(worker.job_guest_id,{})
			if order.is_empty() or order.token!=worker.job_token:continue
			var guest=order.guest
			if guest.phase!="paying" or guest.checkout_token!=worker.job_token or guest.checkout_register_id!=worker.station_id:continue
			var station=a._presentation_item(worker.station_id)
			if station!=desk:desk=station.duplicate()
			if desk.is_empty() or not prepare(desk.rot):return
			_slot=i
			guest_key="guest_%s"%guest.id
			_tick=clampi(int(SETTLEMENT_TICK*worker.art_phase),0,SETTLEMENT_TICK-1)
		elif _paid_at>=0 and i==_slot:
			var previous=_tick
			_tick=SETTLEMENT_TICK+roundi((g.animation_time-_paid_at)*60)
			# A render can land between the settlement signal and the next
			# simulation tick. The completed job still displays its final pose.
			var at_desk=worker.art_action in ["standby","taking_payment"]
			if not at_desk or _tick>=END_TICK or _tick<SETTLEMENT_TICK or a._presentation_item(desk.id)!=desk or g.compact_ui.hud._reduced_motion_requested():
				_paid_at=-1
				continue
			# Follow the visible page and pen. A repeated draw cannot replay a stroke.
			for at in ENTRY_SOUNDS:
				if previous<at and at<=_tick and _tick-at<12:
					g.settings_controls.play_sfx(ENTRY_SOUNDS[at])
		else:continue
		clerk_key="staff_%s"%i
		_origin=a.iso(desk.x+.5,desk.z+.5)
		_pouch_shift=Vector2.ZERO
		_pen_grip=Vector2.INF
		var exchange=_exchange_tick()
		_frame=cells(desk.rot,floori(exchange))
		if exchange<0:return
		var depth=desk.x+desk.z+1.0
		# The page belongs to the open book. Only hand-held effects cross
		# the near actor. Keep the page below the split forearm pass (+.02).
		if _frame.has("leaf"):
			a._person_slot(rows,{"type":"daybook","entry":desk,"page":true,"depth":depth+.01,"anchor":_origin})
			if _frame.size()==1:return
		var front=depth+.04
		# In a rear view the purse passes behind the guest, never over their back.
		if desk.rot in [1,2]:
			front=depth+1.16
			# Route the handoff around the front of the dome, not over its knob.
			if _frame.has("pouch"):
				_pouch_shift.y=15*smoothstep(32,46,exchange)*(1-smoothstep(48,65,exchange))
		elif _frame.has("pouch"):
			_pouch_shift=Vector2(-19 if desk.rot==0 else 19,0)*(1-smoothstep(22,43,exchange))
		# Interpolate the baked 30 Hz centres as the bag crosses the counter.
		if _frame.has("pouch"):
			var next=cells(desk.rot,floori(exchange)+2).get("pouch")
			if next!=null:
				_pouch_shift+=(next.anchors.center-_frame.pouch.anchors.center)*fmod(exchange,2.0)*.5
		a._person_slot(rows,{"type":"daybook","entry":desk,"depth":front,"anchor":_origin})
		return
	_paid_at=-1

func paint(a,row):
	a.art_transform(row.anchor,0,Vector2.ONE*a.ui_scale*a.zoom)
	for slot in _frame:
		if (slot=="leaf")!=row.get("page",false):continue
		if slot.ends_with("glint") and a.game.compact_ui.hud._reduced_motion_requested():continue
		var shift=_ink_offset() if _tick>=174 and slot!="leaf" else Vector2.ZERO
		if slot=="pen" and _pen_grip.is_finite():
			# Keep the nib on the authored stroke while the cap rests in the live paw.
			var pen=_frame.pen
			var tip=pen.anchors.tip
			var vector=pen.anchors.cap-tip
			var grip=_pen_grip-shift-tip
			var unit=a.ui_scale*a.zoom
			var mix=smoothstep(175,191,_tick)*(1-smoothstep(409,421,_tick))
			var angle=vector.angle_to(grip)*mix
			var ratio=lerpf(1.0,clampf(grip.length()/maxf(.1,vector.length()),.85,1.22),mix)
			var correction=(grip-vector.rotated(angle)*ratio)*mix
			a.art_transform(row.anchor+(shift+tip+correction)*unit,angle,Vector2.ONE*unit*ratio)
			pen.draw_hd(a,-tip)
			a.art_transform(row.anchor,0,Vector2.ONE*unit)
			continue
		if slot=="tender_glint":shift=_pouch_shift
		if slot=="pouch":
			shift=_pouch_shift
			var size=smoothstep(PURSE_TICK,PURSE_TICK+9,_tick)
			var center=_frame[slot].anchors.center
			if size<1:
				if size>0:
					var cell=_frame[slot]
					var rect=Rect2(shift+center+(cell.bounds.position-center)*size,cell.bounds.size*size)
					a.art_draw_texture_rect_region(cell.texture,rect,cell.region)
				continue
		_frame[slot].draw_hd(a,shift)
	a.art_transform(Vector2.ZERO)

func animate(a,e,j,guest,yaw):
	var t=float(_tick)
	var receive=smoothstep(53,76,t)*(1-smoothstep(84,121,t))
	var press=smoothstep(0,BELL_TICK-5,t)*(1-smoothstep(BELL_TICK+7,RELEASE_TICK,t))
	var offer=smoothstep(PURSE_TICK+6,61,t)*(1-smoothstep(65,88,t))
	var write=smoothstep(120,179,t)*(1-smoothstep(418,468,t))
	var lift=maxf(press*.55,offer) if guest else maxf(receive,write)
	var body:Transform3D=j.Body
	var head:Transform3D=j.Head
	var glance=smoothstep(175,238,t)-smoothstep(307,354,t)
	body.basis=Basis(Vector3.RIGHT,.095*lift+.025*glance)*body.basis
	if guest and desk.rot in [0,3]:
		body.basis=Basis(Vector3.RIGHT,.14*press)*body.basis
	head.basis=Basis(Vector3.RIGHT,.12*lift+.035*write+.04*glance)*Basis(Vector3.UP,.30*lift-.08*glance)*head.basis
	j.Body=body
	j.Head=head
	var role=_purse_hand(guest)
	var chest=Transform3D(Basis(Vector3.UP,yaw),Vector3.ZERO)*j.Root*body
	var origin=(_origin-e.anchor)/(a.ui_scale*a.zoom)
	if guest and press>0:
		var button=bell_anchor()
		var tap=smoothstep(BELL_TICK-5,BELL_TICK,t)*(1-smoothstep(BELL_TICK+2,BELL_TICK+7,t))
		var other="L" if role=="R" else "R"
		# The authored anchor is the top of the plunger. Leave one paw radius
		# above it. Bend through a low arc instead of swinging a straight arm.
		var contact=button+origin+Vector2(0,-6.2+2.6*tap)
		if desk.rot in [0,3]:
			contact.y+=21*(1-press)
			contact.x+=(4 if desk.rot==0 else -4)*sin(PI*press)
		_reach(j,chest,other,contact,press)
	var pen=not guest and t>=120
	if pen:role="L" if desk.rot%2 else "R"
	var at=clampi(floori(_exchange_tick()),0,28) if guest else (clampi(_tick,180,412) if pen else clampi(_tick,70,82))
	var grip=cells(desk.rot,at).get("pen" if pen else "pouch")
	if grip==null or not grip.anchors.has("reach"):return
	var goal=grip.anchors.reach+origin
	if pen:goal+=_ink_offset()
	if guest:
		goal+=Vector2(0,5)
		goal.x+=(-1 if desk.rot>=2 else 1)*3*smoothstep(PURSE_TICK,60,t)
	_reach(j,chest,role,goal,offer if guest else lift)

func bell_anchor()->Vector2:
	return preload("res://scripts/rendering/cafe_checkout_art.gd").prepared_daybook_cell(desk.rot).anchors.bell

func _purse_hand(guest):
	if guest:return "R" if desk.rot in [1,3] else "L"
	return "L" if desk.rot<2 else "R"

# Project the authored grip onto the rig's shoulder plane. Keep the
# elbow below the hand and the feet planted.
func _reach(j,chest,role,goal,weight):
	var scale=preload("res://scripts/rendering/cast_rig.gd").CHARACTER_SCALE
	var shoulder=chest*j["Upper."+role].origin
	var error=goal/scale-Vector2(RIGHT.dot(shoulder),DOWN.dot(shoulder))
	# Bias the free depth toward the desk, avoiding an inward elbow fold.
	var ray=RIGHT.cross(DOWN)
	var forward=chest.basis.z
	var target=shoulder+RIGHT*error.x+DOWN*error.y+ray*ray.dot(forward)*minf(11,sqrt(maxf(0,15.7*15.7-error.length_squared())))
	Motion.arm(j,role,chest.affine_inverse()*target,weight)

func align_prop(a,e,rig,guest):
	var pen=not guest and _frame.has("pen") and _tick>=174 and _tick<=420
	if not pen and not _frame.has("pouch"):return
	if guest and desk.rot in [0,3]:return
	var exchange=_exchange_tick()
	var weight=1-smoothstep(30,50,exchange) if guest else smoothstep(52,68,exchange)
	if weight<=0:return
	var side=_purse_hand(guest)
	if pen:side="L" if desk.rot%2 else "R"
	var hand=rig.actor.global_transform*rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Paw."+side)).origin
	var palm=Vector2(RIGHT.dot(hand),DOWN.dot(hand))+(e.anchor-_origin)/(a.ui_scale*a.zoom)
	if pen:
		_pen_grip=palm
		return
	var offset=palm-_frame.pouch.anchors.center+Vector2(0,-3.4)
	_pouch_shift+=offset*weight
