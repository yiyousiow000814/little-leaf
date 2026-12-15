extends RefCounted
## Basic Water changes the illustration only. Keep the original service and single cup owner.
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const PACK := "res://assets/furniture/plain_water.frames"
const CHECK := "0bea30f011f8021e32472fbb2687aa882d4c9b1b7fd7e260701426859989c3e3"
const ID := "beverage.basic"
const LIQUID := "a4c3ce"
const SURFACE := "d0e1e5"
const STREAM := "7898a5"

static var library
var _after_hand := {}
var pickup_socket := Callable()
var _lifts := {}
var _drawn := {}
var cup_submitted := false

static func create():
	if library == null:
		if not FileAccess.file_exists(PACK) or FileAccess.get_sha256(PACK)!=CHECK:return null
		var data := Frames.new()
		if not data.load_pack(bytes_to_var(FileAccess.get_file_as_bytes(PACK))):return null
		if not data.assets.has(ID) or data.assets[ID].footprint!=Vector2i.ONE:return null
		for face in data.assets[ID].directions:
			var layers: Array=face.idle.sample(0.0)
			if layers.size()!=2 or layers[0].slot!="body" or layers[1].plane!="foreground":return null
		library=data
	return new()

func begin() -> void:
	_after_hand.clear()
	_lifts.clear()
	_drawn.clear()

# Use the same existing grip, carry socket, plant shift and service clock.
# Collect only an actual front-facing stock lift, never inventory or previews.
func record_grip(a, target: Dictionary, staff: Dictionary, key: String, index: int, anchor: Vector2) -> void:
	var rot := int(target.rot)
	if rot not in [0,3] or a.game.editing or a.directional_character.get_script()!=a.DirectionalCharacter:return
	if staff.art_payload!="drink" or not staff.art_contact or staff.art_phase>=1.0:return
	var ticket: Dictionary = a.game.service_guests.get(int(staff.job_guest_id),{})
	if ticket.get("drink_owner")!="staff" or ticket.drink_staff_index!=index or ticket.token!=staff.job_token:return
	if not a.character_facings.has(key) or not a.carry_hand_offsets.has(key):return
	var pose: Dictionary = a.motion.sample(key)
	var facing: Dictionary = a.character_facings[key]
	pose.mirror=facing.mirror
	pose.view_back=facing.back
	var body: Vector2 = a.DirectionalCharacter.body_offset(pose,pose.blend>.02,pose.phase)
	var scale: float = a.zoom*a.ui_scale*(1.55 if a.game.wall_detail else 1.0)
	var delta: Vector2 = (anchor-a.iso(target.x+.5,target.z+.5))/scale
	var grip: Vector2 = delta+a.carry_hand_offsets[key]+(body+a.DirectionalCharacter.DRINK_HAND_TO_CUP)*Vector2(facing.mirror,1)
	var base: Vector2 = a._drink_surface_point(rot)
	var mix := smoothstep(CafeModel.DRINK_PICKUP_PHASE,1.0,staff.art_phase)
	_lifts[int(target.id)]={"bottom":base.lerp(grip,mix),"index":index}

func has_drawn(index: int) -> bool:
	return _drawn.has(index)

func defer_once(id: int) -> bool:
	if _after_hand.has(id):return false
	_after_hand[id]=true
	return true

func _draw_layer(a, pos: Vector2, rot: int, layer: int) -> void:
	var c=library.assets[ID].directions[posmod(rot,4)].idle.sample(0.0)[layer].cell
	a.art_draw_texture_rect_region(c.texture,Rect2(pos+c.bounds.position,c.bounds.size),c.region,Color(1,1,1,a.opacity))

func cabinet(a, pos: Vector2, rot: int, id: int) -> void:
	_draw_layer(a,pos,rot,0)
	if id>0 and pos==Vector2.ZERO:
		a._station_payloads(id,"beverage",rot)
		# An active lift can be in front of the shelf but still under its hood.
		# The actor owns the glass and yields its own draw for this frame only.
		if rot==0 and not _after_hand.has(id) and pickup_socket.is_valid() and not a.game.editing:
			var held = pickup_socket.call(a,id)
			if held is Vector2 and held.is_finite():a._cup(held,true,false)
		elif _lifts.has(id):
			var lift: Dictionary = _lifts[id]
			a._cup(lift.bottom,true,false)
			_drawn[lift.index]=true
	if not _after_hand.has(id):_draw_layer(a,pos,rot,1)

func foreground(a, rot: int, id: int) -> void:
	if _after_hand.erase(id):_draw_layer(a,Vector2.ZERO,rot,1)

# The casing hides part of the real 0.5-unit gap. No enlarged air gap.
# Continue the existing stroke inside the glass, to the current water surface only.
func jet(a, bottom: Vector2, fill: float, rot: int) -> void:
	var c=library.assets[ID].directions[posmod(rot,4)].idle.sample(0.0)[1].cell
	a.line(c.anchors.outlet,bottom-Vector2(0,.8+5.8*fill),STREAM,.75)
