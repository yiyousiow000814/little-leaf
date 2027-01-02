extends SceneTree
# Feed in the same Star district exterior batch as doorway_walk.gd.
class TestWorld extends "res://terrain/world.gd":
	func _ready():
		set_process(false)
		add_child(cam)
		connected=true
		dem=Image.create_from_data(4668,2934,false,Image.FORMAT_RF,chunk(FileAccess.open(PAGES+"full.bin",FileAccess.READ)))
		load_foundations()

	func select_pages(rows):
		loaded.clear()
		tiles.clear()
		var pages_here := {}
		for row in rows:
			for dx in [-3.,3.]:
				for dz in [-3.,3.]:
					var key := Vector2i(floori((row[1]+dx-3)/768.),floori((row[3]+dz-3)/768.))
					pages_here[key] = true
		for key in pages_here:
			var id = "%d_%d.bin"%[key.x,key.y]
			if not FileAccess.file_exists(PAGES+id):
				continue
			var src=FileAccess.open(PAGES+id,FileAccess.READ)
			var lift=Image.create_from_data(769,769,false,Image.FORMAT_RF,chunk(src))
			if foundations.has(id):
				var values:PackedByteArray=foundations[id]
				for k in range(0,values.size(),8):
					var index=values.decode_u32(k)
					lift.set_pixel(index%769,floori(index/769.),Color(values.decode_float(k+4),0,0))
			loaded[tiles.size()]=lift
			tiles.append({"position":Vector3(key.x*768+3,0,key.y*768+3)})

var world:TestWorld
var walk
var rooms
func _initialize():
	Engine.physics_ticks_per_second=240
	call_deferred("run")
func pos(u,v,y):
	return Vector3(25732.+.0004*u+v,12.8+y,10350.+u-.0004*v)
func segment(u,v,a,b,y):
	var n=ceili(Vector2(u-a,v-b).length()/.011)
	for i in n:
		var t=(i+1.)/n
		var end=pos(lerpf(u,a,t),lerpf(v,b,t),y)
		end.y=walk.foot.y
		if not walk.advance(end-walk.foot):
			walk.barrier(end)
			var hit=world.get_world_3d().direct_space_state.intersect_shape(walk.probe,1)
			print("blocked ",end," local ",lerpf(u,a,t)," ",lerpf(v,b,t)," ",walk.ground(end), " ",hit[0].collider.get_path() if hit else "grade")
			return false
	return true
func run():
	world=TestWorld.new()
	root.add_child(world)
	walk=world.walk
	var fp=FileAccess.open(OS.get_cmdline_user_args()[0].path_join("star.geo"),FileAccess.READ)
	world.select_pages(JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())[0])
	while fp.get_position()<fp.get_length():
		var layer=fp.get_32()
		var vertices=fp.get_buffer(fp.get_32()).to_vector3_array()
		var body=StaticBody3D.new()
		body.collision_layer=8
		var shape=ConcavePolygonShape3D.new()
		shape.backface_collision=true
		shape.set_faces(vertices)
		var collision=CollisionShape3D.new()
		collision.shape=shape
		body.add_child(collision)
		world.add_child(body)
	rooms=preload("res://town/interiors.gd").new()
	rooms.setup(world,"star")
	for plan in rooms.index:
		if plan[0] in ["13307","1330702"]:rooms._bind(plan,world)
	await physics_frame
	var ok=get_nodes_in_group("station_cars").size()==2
	for car in get_nodes_in_group("station_cars"):
		var u=car.position.x
		for site in [pos(30,5,0),pos(u,13,0),pos(u,18,26)]:
			walk.foot=site
			for house in rooms.occupants.values():
				for child in house.get_children():walk._nearby(child,{},true)
		await physics_frame
		walk.foot=pos(30,-1.1,0)
		walk.foot.y=walk.ground(walk.foot)
		if not segment(30,-1.1,30,11.26,0) or not segment(30,11.26,u,11.26,0) or not segment(u,11.26,u,14.71,0):
			ok=false
			continue
		for stop in [1,0]:
			if stop==0:
				car.ride(walk,.05)
				if not segment(u,20.,u,16.30,26):
					ok=false
					break
			for j in 500:
				car.ride(walk,.04)
				await physics_frame
				if walk.barrier(walk.foot):
					print("obstruction inside lift ",u," ",walk.foot)
					ok=false
					break
				if car.station==stop and not car.aboard and car.aperture>=1.:break
			if absf(walk.foot.y-(12.8+26*stop))>.06:
				print("bad level ",walk.foot)
				ok=false
				break
			if stop==1:
				if not segment(u,14.71,u,20,26):
					ok=false
					break
			else:
				if not segment(u,16.30,u,11.26,0) or not segment(u,11.26,30,11.26,0) or not segment(30,11.26,30,-1.1,0):
					ok=false
					break
			print("exit ",u," ",stop," ",walk.foot)
	print("Station round trips ",ok)
	world.free()
	quit(0 if ok else 1)
