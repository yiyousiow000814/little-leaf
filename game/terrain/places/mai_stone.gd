extends Node3D
## A15. Exterior footprint of the supplied turf and paved vehicle bay.
const LOT=[[7253.1,8509.5],[7264.9,8518.9],[7272.6,8523.9],[7284.35,8509.45],[7266.1,8494.1]]
const CUTS={
	7228955:[332431,34504,36646,72524,74816,85004,89630,90824,91560],
	5577270:[7934,1690,1708,3724,3784,4044,4244],
	21237359:[171236,88762,89275,110629,110962,165179,165467],
	6514775:[22835,20627,20727,22312,22314],
}
var home
var yard
var last_light:=Vector4.INF
var last_lamps:=-1.
var approaches:={}

func _init():
	name="Stone11090"

func _ready():
	home=load("res://maiqiu_houses/house_11090/house_11090.tscn").instantiate()
	home.position=home.world_position
	home.rotation_degrees.y=home.world_rotation_y
	add_child(home)
	yard=load("res://maiqiu_houses/yard/yard_11090.tscn").instantiate()
	add_child(yard)
	for body in find_children("*","CollisionObject3D",true,false):
		body.collision_layer=8
		body.collision_mask=0
		if body.get_parent()==yard:body.set_meta("mai_step_axis",home.global_basis.x)
	for id in yard.gates:
		var spec=yard.gates[id]
		var leaf=yard.get_node("pieces").find_child(spec[0],true,false)
		var pair=yard.gates[id.replace("左","右") if id.ends_with("左") else id.replace("右","左")]
		var other=yard.get_node("pieces").find_child(pair[0],true,false)
		approaches[id]=.5*(leaf.global_position+other.global_position)+Vector3.UP*1.3

func follow(eye:Vector3,world):
	if eye.distance_squared_to(home.position)>240.*240.:return
	var sky=world.sky
	if sky:
		var light:=Vector4(sky.env.tonemap_exposure,sky.wheat_night(),sky.dusk,sky.rain)
		if light!=last_light:
			last_light=light
			home.set_light(light.x,sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES,sky.wheat_fill(),sky.wheat_sun())
		if last_lamps!=sky.wheat_lamps():
			last_lamps=sky.wheat_lamps()
			home.set_lamps(last_lamps)
	# The room has not been delivered. Only the two courtyard gates operate.
	for id in approaches:yard.set_open(id,eye.distance_squared_to(approaches[id])<10.24)

static func grade(world,origin:Vector2i,im:Image):
	var clip:=Rect2i(7250,8491,38,36).intersection(Rect2i(origin,im.get_size()))
	if not clip.has_area():return
	var poly=PackedVector2Array()
	for corner in LOT:poly.append(Vector2(corner[0],corner[1]))
	for x in range(clip.position.x,clip.end.x):
		for z in range(clip.position.y,clip.end.y):
			var p:=Vector2(x,z)
			var dist:=0.
			if not Geometry2D.is_point_in_polygon(p,poly):
				dist=INF
				for j in poly.size():
					dist=minf(dist,p.distance_to(Geometry2D.get_closest_point_to_segment(p,poly[j-1],poly[j])))
			if dist>=2.6:continue
			var at=Vector2i(x,z)-origin
			var cap:float=62.33-world.height_at(x,z)
			im.set_pixelv(at,Color(lerpf(cap,im.get_pixelv(at).r,smoothstep(1.,2.6,dist)),0,0))

static func remove_old(key:int,geo:Array):
	if CUTS.has(key):preload("res://terrain/places/mai_slope.gd").remove_spans(key,geo,CUTS[key])
