extends Node3D
## The walk lamps and the six sets of ramp lights already exist in the
## shipped district. Reuse the same downward-only lighting on the world map.
var world
var quality
var points:=PackedVector3Array()
var pool: Array[SpotLight3D]=[]
var last:=Vector3.INF
var last_level:=-1.
var last_count:=-1
var paper_material:ShaderMaterial

# Original PorchLight pages only. Separate from the poles, caps and railings.
static func paper(path:String,offset:int) -> bool:
	return (path=="town/antler/fixtures00.bin" and offset in [10634572,10635859,10642487,10645165]) or (path=="town/antler/houses00.bin" and offset==14882422)

func _ready():
	world=get_parent().get_parent().get_parent()
	if not world.get("cam"):return
	var places=get_parent().get_parent()
	paper_material=places.materials[places.antler_slot]
	quality=get_node("/root/Quality")
	for group in [["fixtures","low_lights"],["houses","tower_lights"]]:
		var meta=JSON.parse_string(FileAccess.get_file_as_string("res://town/antler/"+group[0]+".json"))
		for p in meta[group[1]]:points.append(Vector3(p[0],p[2],p[1]))

func _process(_delta):
	if not quality or not world.sky:return
	update_lamps(world.cam.global_position,world.sky.hour)

func lamp(i:int) -> SpotLight3D:
	if i==pool.size():
		var beam:=SpotLight3D.new()
		beam.rotation.x=-PI/2.
		beam.spot_range=2.65
		beam.spot_angle=74.
		beam.light_color=Color("ffda99")
		add_child(beam)
		quality.lamp(beam,false)
		pool.append(beam)
	return pool[i]

func update_lamps(eye:Vector3,hour:float):
	var gain:=smoothstep(-1080.,600.,(absf(hour-12.)-6.)*3600.)
	var count:=ceili(16.*quality.amount("lamps"))
	if count==last_count and gain==last_level and (gain==0. or last.distance_squared_to(eye)<.04):return
	last=eye
	last_level=gain
	paper_material.set_shader_parameter("energy",.74*gain)
	last_count=count
	var order:=[]
	if gain>0. and count>0:
		for i in points.size():
			var distance:=eye.distance_to(points[i])
			if distance<70.:order.append(Vector2(distance,i))
		order.sort()
	var cutoff:float=order[count].x if order.size()>count else 70.
	var live:=mini(count,order.size())
	for i in live:
		var beam:=lamp(i)
		beam.global_position=points[int(order[i].y)]
		beam.light_energy=1.68*gain*smoothstep(0.,2.,cutoff-order[i].x)
		beam.visible=beam.light_energy>0.
	for i in range(live,pool.size()):pool[i].visible=false
