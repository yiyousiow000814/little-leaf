extends Node3D
## #740 A07. Keep the imported doors, their hinges, materials and split LOD.
## Ranges in triangles after the shared village cuts. Other plots share these pages.
const CUTS := {
	5577270: [8212,4392,4482],
	7228955: [345193,33770,34699,97846,100926,101714,101902,345055,345103],
	6514775: [23069,9814,9922,17615,17665],
}

static func remove_old(key:int,geo:Array):
	if not CUTS.has(key):return
	var spans:Array=CUTS[key]
	if geo[0].size()!=spans[0]*36:
		push_error("Recheck 11082 yard page %d"%key)
		return
	for ch in 3:
		var stride:=48 if ch==2 else 36
		var keep:=PackedByteArray()
		var start:=0
		for i in range(1,spans.size(),2):
			keep.append_array(geo[ch].slice(start,spans[i]*stride))
			start=spans[i+1]*stride
		keep.append_array(geo[ch].slice(start))
		geo[ch]=keep

var house
var a18
var inside:=false
var last_light:=Vector4.INF
var last_lamps:=-1.

func _init():
	name="Sample11082"
	position=Vector3(7287.26,64.20,8528.13)
	rotation_degrees.y=231.34

func _ready():
	house=load("res://house_11082/house_11082.tscn").instantiate()
	add_child(house)
	# The supplied bolt is a sibling in closed pose. Retain its pose
	# and let it travel with the right-hand vehicle gate.
	house.get_node("Outside/gate_latch").reparent(house.get_node("Outside/gate_G2_right"))
	for body in house.find_children("*","CollisionObject3D",true,false):
		body.collision_layer=8
		body.collision_mask=0
		if body.name=="院子地面":body.set_meta("mai_step_axis",global_basis.z)

func follow(eye:Vector3,world):
	var q:=to_local(eye)
	if q.length_squared()>240.*240.:return
	var rooms=world.get_node_or_null("rooms")
	if not a18:
		var loaded:bool=rooms!=null and rooms.active.has("wheat") and rooms.active.wheat.occupants.has("11082")
		if inside!=loaded:
			inside=loaded
			house.set_interior(inside)
	var sky=world.sky
	if sky:
		var light:=Vector4(sky.env.tonemap_exposure,sky.wheat_night(),sky.dusk,sky.rain)
		if last_lamps!=sky.wheat_lamps():
			last_lamps=sky.wheat_lamps()
			house.set_lamps(last_lamps)
		if light!=last_light:
			last_light=light
			apply_sky(sky)
	var p:=Vector2(q.x,q.z)
	var near_floor:=absf(q.y-1.)<2.
	var front:=near_floor and p.distance_to(Vector2(.08,-.165))<2.47
	var back:=near_floor and p.distance_to(Vector2(2.15,-8.635))<2.47
	if a18:
		a18.set_outer("11082_前门",front)
		a18.set_outer("11082_后门",back)
	else:
		house.set_open("M1",front)
		house.set_open("M2",back)
	# Left pedestrian leaf is already open in the approved scene.
	house.set_open("G1_右",near_floor and p.distance_to(Vector2(.08,5.5))<2.)
	var vehicle:=near_floor and p.distance_to(Vector2(7.05,5.5))<3.2
	house.set_open("G2_左",vehicle)
	house.set_open("G2_右",vehicle)

func apply_sky(sky):
	var fill:Vector3=sky.wheat_fill()
	var direct:Vector3=sky.wheat_sun()
	house.set_light(sky.env.tonemap_exposure,sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES,fill,direct)
