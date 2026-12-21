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
const Checkout = preload("res://scripts/gameplay/cafe_checkout.gd")
const PURSE_TICK := Checkout.PURSE_TICK
const EXCHANGE_TICKS := Checkout.EXCHANGE_TICKS
# Local ticks from the purse appearing, after the bell.
const THROW := 34
const CATCH := 57
const PALM_OFFSET := Vector2(0,-3.4)
const PAYMENT_SOUNDS := {BELL_TICK:"bell", PURSE_TICK + CATCH:"coin"}
# Each line lands on the first frame where its ink disappears.
const ENTRY_SOUNDS := {116:"page", 386:"ink_tap", 400:"ink_tap"}
const END_TICK := 482

var _bank := Frames.new()
var _facings := {}


# One scene-owned job, for one known entry orientation. Nothing on the worker
# refers to the scene, GPU, texture bank, service state, or another worker.
class EntryDecode:
	var facing: int
	var pack: Dictionary
	var pages: Array[Frames.DecodedPage] = []

	func run(path: String, digest: String) -> void:
		if not FileAccess.file_exists(path):
			return
		var bytes := FileAccess.get_file_as_bytes(path)
		var checksum := HashingContext.new()
		if checksum.start(HashingContext.HASH_SHA256) != OK or checksum.update(bytes) != OK or checksum.finish().hex_encode() != digest:
			return
		var data = bytes_to_var(bytes)
		if not data is Dictionary or data.get("format") != 1 or not data.get("pages") is Array:
			return
		if data.pages.is_empty() or data.pages.size() > 64:
			return
		var total := 0
		for source in data.pages:
			if not source is Dictionary or not source.get("png") is PackedByteArray:
				return
			var size := Frames.page_size(source.png)
			total += size.x * size.y
			if size == Vector2i.ZERO or total > Frames.MAX_PIXELS:
				return
			var page := Frames.DecodedPage.new()
			page.rgba = Frames.decode_rgba(source.png, size)
			if page.rgba == null:
				return
			page.alpha = page.rgba.duplicate()
			page.alpha.convert(Image.FORMAT_LA8)
			pages.append(page)
		# Publish last. The owner reads nothing until the pool task is joined.
		pack = data


var _threaded := OS.has_feature("threads")
var _wanted := -1
var _attempted := -1
var _task := -1
var _job: EntryDecode
var _retiring := false


var _model_id := 0
var _revision := -1


func observe_layout(model) -> void:
	if not _threaded:return
	# Restore may replace the model without changing its numeric revision.
	var identity: int = model.get_instance_id()
	if identity != _model_id or model.revision != _revision:
		_model_id = identity
		_revision = model.revision
		observe_facing(model.checkout_register().get("rot",-1))
	elif _retiring:
		poll_rotation()


func observe_facing(facing: int) -> void:
	if not _threaded or _wanted == facing:
		return
	_wanted = facing
	_attempted = -1
	poll_rotation()


func poll_rotation() -> void:
	_retiring = false
	if _task >= 0:
		if _job.facing == _wanted:
			return
		if not WorkerThreadPool.is_task_completed(_task):
			_retiring = true
			return
		_join()
	if _wanted < 0 or _wanted >= ENTRY_SHA.size() or _facings.has(_wanted) or _attempted == _wanted:
		return
	_attempted = _wanted
	_job = EntryDecode.new()
	_job.facing = _wanted
	_task = WorkerThreadPool.add_task(_job.run.bind(FX + "entry-t%d.frames" % _wanted, ENTRY_SHA[_wanted]), false, "Daybook entry decode")
	if _task < 0:
		_job = null


func _join() -> EntryDecode:
	if _task < 0:
		return null
	var complete := WorkerThreadPool.wait_for_task_completion(_task) == OK
	var result := _job
	_task = -1
	_job = null
	return result if complete else null


func close() -> void:
	_wanted = -1
	_retiring = false
	_join()


func warm_standby(facing: int) -> void:
	if _facings.has(facing):return
	if _threaded:
		observe_facing(facing)
		# A stance needs no texture. Only the first visible exchange may wait.
		if _task >= 0 and not WorkerThreadPool.is_task_completed(_task):return
	prepare(facing)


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
	var installed := false
	if _task >= 0 and _job.facing == facing:
		var decoded := _join()
		if decoded != null and not decoded.pack.is_empty():
			installed = _bank.install_decoded(decoded.pack, decoded.pages) and _bank.assets.has(key)
	# No worker, stale orientation, pool failure or failed validation: retain
	# the original synchronous loader and its atomic rollback semantics.
	if not installed and not _append(FX + "entry-t%d.frames" % facing, ENTRY_SHA[facing], key):
		return false
	var exchange = _bank.assets[EXCHANGE].directions[facing].exchange
	var tail = _bank.assets[key].directions[facing].entry
	if exchange.frames.size() * 2 != EXCHANGE_TICKS or tail.frames.size() * 2 != END_TICK - EXCHANGE_TICKS:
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
# Local clip time. Negative ticks are reserved for the bell, zero draws the
# purse and the entry starts at EXCHANGE_TICKS, all at the original 60 Hz.
var _tick := 0
var _frame := {}
var _origin := Vector2.ZERO
var _pouch_shift := Vector2.ZERO
var _pen_grip := Vector2.INF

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
			_tick=clampi(int(Checkout.PAYMENT_TICKS*worker.art_phase),0,Checkout.PAYMENT_TICKS-1)-PURSE_TICK
		elif _paid_at>=0 and i==_slot:
			var previous=_tick
			_tick=EXCHANGE_TICKS+roundi((g.animation_time-_paid_at)*60)
			# A render can land between the settlement signal and the next
			# simulation tick. The completed job still displays its final pose.
			var at_desk=worker.art_action in ["standby","taking_payment"]
			if not at_desk or _tick>=END_TICK or _tick<EXCHANGE_TICKS or a._presentation_item(desk.id)!=desk or g.compact_ui.hud._reduced_motion_requested():
				_paid_at=-1
				continue
			# Keep writing and flight silent. Repeated draws must not replay a landing.
			for at in ENTRY_SOUNDS:
				if previous<at and at<=_tick and _tick-at<12:
					g.settings_controls.play_sfx(ENTRY_SOUNDS[at],Vector2(desk.x+.5,desk.z+.5),30.0)
		else:continue
		clerk_key="staff_%s"%i
		_origin=a.iso(desk.x+.5,desk.z+.5)
		_pouch_shift=Vector2.ZERO
		_pen_grip=Vector2.INF
		_frame=cells(desk.rot,_tick)
		if _tick<0:return
		var depth=desk.x+desk.z+1.0
		# The page belongs to the open book. Only hand-held effects cross
		# the near actor. Keep the page below the split forearm pass (+.02).
		if _frame.has("leaf"):
			a._person_slot(rows,{"type":"daybook","entry":desk,"page":true,"depth":depth+.01,"anchor":_origin})
			if _frame.size()==1:return
		var front=depth+.04
		# Draw after the holding paw. Once released, the bag can pass
		# behind a near guest and above the far clerk's reaching arm.
		if desk.rot in [1,2] or (_frame.has("pouch") and _tick<=THROW):
			front=depth+1.16
		if _frame.has("pouch"):
			_pouch_shift=_pouch_center(_tick)-_frame.pouch.anchors.center
		a._person_slot(rows,{"type":"daybook","entry":desk,"depth":front,"anchor":_origin})
		return
	_paid_at=-1

# Projected centres relative to the register, mirrored for the opposite side.
# Both wrists aim at these same endpoints. No hand correction during flight.
func _pouch_center(t:float)->Vector2:
	var near_clerk=desk.rot in [1,2]
	var start=Vector2(-32,-36) if near_clerk else Vector2(-3,-22)
	var finish=Vector2(8,-19) if near_clerk else Vector2(27,-39)
	var u=clampf((t-THROW)/(CATCH-THROW),0,1)
	var p=start.lerp(finish,u)
	var height=6.0 if near_clerk else 10.0
	p.y-=4.0*height*u*(1-u)
	if desk.rot>=2:p.x=-p.x
	return p

func _purse_palm(t:float,guest:bool)->Vector2:
	var direction=1.0 if desk.rot<2 else -1.0
	if guest:
		# Lift through release, then follow through as the elbow relaxes.
		var swing=smoothstep(THROW-7,THROW+3,t)-smoothstep(THROW-7,THROW+3,THROW)
		return _pouch_center(THROW)-PALM_OFFSET+Vector2(10*direction,-4 if desk.rot in [1,2] else -12)*swing
	# Give slightly with the weight, then bring the hand back up.
	var settle=1.0-pow(1.0-clampf((t-CATCH)/5.0,0,1),2)
	settle*=1.0-smoothstep(CATCH+5,CATCH+17,t)
	return _pouch_center(CATCH)-PALM_OFFSET+Vector2(1.6*direction,3.1)*settle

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
			var size=smoothstep(0,10,_tick)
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
	var bell_t=t+PURSE_TICK
	var receive=smoothstep(14,CATCH-6,t)*(1-smoothstep(84,121,t))
	var press=smoothstep(0,BELL_TICK-5,bell_t)*(1-smoothstep(BELL_TICK+7,RELEASE_TICK,bell_t))
	var offer=smoothstep(17,THROW,t)*(1-smoothstep(THROW+4,74,t))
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
		var tap=smoothstep(BELL_TICK-5,BELL_TICK,bell_t)*(1-smoothstep(BELL_TICK+2,BELL_TICK+7,bell_t))
		var other="L" if desk.rot in [1,3] else "R"
		# The authored anchor is the top of the plunger. Leave one paw radius
		# above it. Bend through a low arc instead of swinging a straight arm.
		var contact=button+origin+Vector2(0,-6.2+2.6*tap)
		if desk.rot in [0,3]:
			contact.y+=21*(1-press)
			contact.x+=(4 if desk.rot==0 else -4)*sin(PI*press)
		_reach(j,chest,other,contact,press)
	if not guest and t>=120:
		var pen=cells(desk.rot,clampi(_tick,180,412)).get("pen")
		if pen!=null and pen.anchors.has("reach"):
			_reach(j,chest,"L" if desk.rot%2 else "R",pen.anchors.reach+origin+_ink_offset(),lift)
	else:
		var weight=offer if guest else receive
		if weight>0:_reach(j,chest,role,_purse_palm(t,guest)+origin,weight)

func bell_anchor()->Vector2:
	return preload("res://scripts/rendering/cafe_checkout_art.gd").prepared_daybook_cell(desk.rot).anchors.bell

func _purse_hand(guest):
	if guest:return "R" if desk.rot<2 else "L"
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
	if not pen and (_tick>THROW if guest else _tick<CATCH):return
	var side=("L" if desk.rot%2 else "R") if pen else _purse_hand(guest)
	var hand=rig.actor.global_transform*rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Paw."+side)).origin
	var palm=Vector2(RIGHT.dot(hand),DOWN.dot(hand))+(e.anchor-_origin)/(a.ui_scale*a.zoom)
	if pen:
		_pen_grip=palm
		return
	_pouch_shift=palm+PALM_OFFSET-_frame.pouch.anchors.center
