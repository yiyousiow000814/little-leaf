extends Node3D
## A01. The imported scene owns both houses, including their far model,
## water, all nine doors and the three terraces at the upper house.
const GATES={
	"11084_车门":Vector3(8.25,1.4,2.0),
	"11051_院门":Vector3(-15.02,3.27,2.28),
	"11051_后院门":Vector3(-19.87,5.61,-8.59),
}
var houses
var last_light:=Vector4.INF
var last_lamps:=-1.
var last_wind:=Vector2.INF

func _init():
	name="SlopeHomes"
	position=Vector3(7302.87,63.50,8640.87)
	rotation_degrees.y=154.58

func _ready():
	houses=load("res://slope_homes/slope_homes.tscn").instantiate()
	add_child(houses)
	for body in houses.find_children("*","CollisionObject3D",true,false):
		body.collision_layer=8
		body.collision_mask=0

func follow(eye:Vector3,world):
	var q=to_local(eye)
	var sky=world.sky
	if sky:
		var light:=Vector4(sky.env.tonemap_exposure,sky.wheat_night(),sky.dusk,sky.rain)
		var flow:Vector2=sky.wind*(1.+sky.rain) if sky.storm_wind.is_zero_approx() else sky.storm_wind
		if flow!=last_wind:
			last_wind=flow
			houses.set_wind(flow)
		if last_lamps!=sky.wheat_lamps():
			last_lamps=sky.wheat_lamps()
			houses.set_lamps(last_lamps,last_lamps)
		if light!=last_light:
			last_light=light
			var fill:Vector3=sky.wheat_fill()
			var direct:Vector3=sky.wheat_sun()
			houses.set_light(light.x,sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES,fill,direct)
	# Per #740 leave all six house and cellar doors locked pending interiors.
	for gate in GATES:
		var limit:=3.25 if gate=="11084_车门" else 1.85
		houses.set_open(gate,q.distance_to(GATES[gate])<limit)

# At the two pedestrian gates the public paving ends up to 19 cm
# before the lot collider. Keep feet at sill level over this joint.
func sill_height(at:Vector3)->float:
	var q=to_local(at)
	if absf(q.x+15.02)<.51 and absf(q.z-2.28)<.23:return 65.245
	var rear=Vector2(q.x+19.87,q.z+8.59)
	if absf(rear.dot(Vector2(.413,-.911)))<.51 and absf(rear.dot(Vector2(.911,.413)))<.22:return 67.58
	return -INF

static func grade(world,origin:Vector2i,im:Image):
	var clip=Rect2i(7280,8631,46,37).intersection(Rect2i(origin,im.get_size()))
	if not clip.has_area():return
	var heights=FileAccess.get_file_as_bytes("res://terrain/places/mai_slope.bin").to_float32_array()
	for x in range(clip.position.x,clip.end.x):
		for z in range(clip.position.y,clip.end.y):
			var k=((x-7280)*37+z-8631)*2
			if heights[k+1]<=0.:continue
			var at=Vector2i(x,z)-origin
			var cap=heights[k]-world.height_at(x,z)
			im.set_pixelv(at,Color(lerpf(im.get_pixelv(at).r,cap,heights[k+1]),0,0))

# Measured triangle runs after A07 and B07. Preserve adjacent properties
# and the street and pavement that share these survey tiles.
const CUTS := {
	6075875:[18552,18312,18552],
	7228955:[340948,0,665,12938,13599,33770,34843,104913,108691,108941,110021,111795,112215,113179,114019],
	5577270:[8122,1996,2014,4592,4752,4842,4852],
	11943514:[393639,197272,197824,268029,268289,274466,274726],
	21237359:[173754,87175,87688,106338,106450,151665,153198,166322,166682],
	6514775:[22911,20523,20591,22408,22416],
}

static func remove_old(key:int,geo:Array):
	if not CUTS.has(key):return
	var spans:Array=CUTS[key]
	remove_spans(key,geo,spans)

static func remove_spans(key:int,geo:Array,spans:Array):
	if geo[0].size()!=spans[0]*36:
		push_error("Recheck Wheat Hill yard page %d"%key)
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
