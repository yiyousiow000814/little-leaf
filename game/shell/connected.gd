extends Node3D
## Share Pearl's meshes, colliders, door pivots and animated materials.
## Only the world owns the terrain, daylight, paths, vehicles and ocean.
const Pearl=preload("res://shell/pearl.gd")
const Shop=preload("res://shell/shop_finish.gd")
var old_slots:={}
var island_keys:={}
var buildings:=[]
var live:={}
var source:FileAccess
var stone:ShaderMaterial
var clock:=0.

class Parcel extends Node3D:
	var pearl=Pearl.new([])
	var relocation=preload("res://shell/relocation.gd").new()
	var fields
	var cam
	var shop_materials=[]
	var mechanisms=[]
	var pulleys=[]
	var atelier_lights=[]
	var tray_angle=0.
	var tray_cue=-1.
	var flame_level=1.
	var distant:bool
	func chunk(file):
		var length=file.get_32()
		return file.get_buffer(file.get_32()).decompress(length,FileAccess.COMPRESSION_DEFLATE)
	func shop_surface(item,retail):
		Shop.apply(self,item,retail)
	func build(host,info,far):
		fields=host.get_parent().get_parent().fields
		cam=host.get_viewport().get_camera_3d()
		distant=far
		host.source.seek(info[1])
		var solid=pearl.install_row(self,host.source,info[0],host.stone,far)
		if not far and not solid.is_empty():
			var shape=ConcavePolygonShape3D.new()
			shape.set_faces(solid)
			shape.backface_collision=true
			var collider=CollisionShape3D.new()
			collider.shape=shape
			var body=StaticBody3D.new()
			body.collision_layer=8
			body.collision_mask=0
			body.add_child(collider)
			add_child(body)

func prepare():
	var catalogue=Pearl.new()
	var survey=JSON.parse_string(FileAccess.get_file_as_string("res://shell/island.json"))
	catalogue.prepare({"survey":survey})
	var file=FileAccess.open("res://shell/island.bin",FileAccess.READ)
	Pearl.skip(file,3)
	for group in survey.groups:
		var key=group[0]
		if catalogue.removed.has(key):old_slots[file.get_position()]=true
		elif key in Pearl.PILES or key in ["objects163_438","fence11"]:island_keys[file.get_position()]=key
		Pearl.skip(file,3)
	assert(file.get_position()==file.get_length())
	source=FileAccess.open("res://shell/pearl.bin",FileAccess.READ)
	for row in catalogue.records:
		var at=row.get("center",[5830.,15880.])
		buildings.append([row,source.get_position(),Vector2(at[0],at[1])])
		Pearl.skip(source,1+3*row.groups.size())
	assert(source.get_position()==source.get_length())

func follow(camera,delta):
	var eye=Vector2(camera.global_position.x,camera.global_position.z)
	if eye.distance_squared_to(Vector2(5826,16017))>3600.*3600. and live.is_empty():return
	var world=get_parent().get_parent()
	var distance_limit=maxf(1700.*world.horizon_scale,world.aerial_reach)
	var queue=[]
	for info in buildings:
		var key=int(info[0].id)
		var dist=eye.distance_to(info[2])
		var house=live.get(key)
		if dist>distance_limit+(90. if house else 0.):
			if house:
				house.queue_free()
				live.erase(key)
			continue
		var far=dist>(98. if house and not house.distant else 78.)
		if not house or far!=house.distant:queue.append([dist,key,far,info])
	if not queue.is_empty():
		if not stone:
			stone=ShaderMaterial.new()
			stone.shader=preload("res://shell/paint.gdshader")
			stone.set_shader_parameter("grain",world.fields[5])
		queue.sort_custom(func(a,b):return a[0]<b[0])
		var start=Time.get_ticks_usec()
		for job in queue:
			var parcel=Parcel.new()
			add_child(parcel)
			parcel.build(self,job[3],job[2])
			if live.has(job[1]):
				live[job[1]].hide()
				live[job[1]].queue_free()
			live[job[1]]=parcel
			if Time.get_ticks_usec()-start>4500:break
	clock+=delta
	var dark=smoothstep(5.4,7.2,absf(world.sky.hour-12.))
	for house in live.values():
		house.pearl.illuminate(dark)
		if house.distant:continue
		house.cam=camera
		house.pearl.advance(house,delta)
		if not house.shop_materials.is_empty():Shop.animate(house,clock)
