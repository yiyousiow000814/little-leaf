extends SceneTree
var out=OS.get_environment("CAFE_OUT")
var views={
 "closed":[24500.12,17.1,13460.6,24500.,16.64,13456.6],
 "near":[24499.9,17.068,13458.2,24500.,16.64,13456.6],
 "turn":[24499.9,17.068,13458.2,24500.,16.64,13456.6],
 "open":[24499.9,17.068,13458.2,24500.,16.64,13456.6],
 "corner":[24498.4,16.97,13459.6,24500.,16.43,13456.6],
 "front":[24514.,20.,13475.1,24500.,27.8,13453.],
}
func _initialize():call_deferred("run")
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.near=.08
	world.cam.far=5500
	world.cam.fov=67
	var previous=Vector3.INF
	for key in views:
		var p=views[key]
		var eye=Vector3(p[0],p[1],p[2])
		world.cam.look_at_from_position(eye,Vector3(p[3],p[4],p[5]))
		world.update_lod(true)
		var places=world.get_node("places")
		var limit=100 if previous.distance_to(eye)>125 else 10
		for j in limit+600:
			world.atmosphere(2.)
			world.update_lod()
			await process_frame
			if j>=limit and places.wanted.size()<=places.active.size():break
		if key=="near" or key=="closed":places.entries.tick(Vector3.ZERO,2.)
		if key=="turn":
			places.entries.tick(Vector3.ZERO,2.)
			places.entries.tick(eye,.204)
		if key=="open":places.entries.tick(eye,1.)
		for leaf in places.entries.leaves:
			if leaf.name=="Entry_13383":print(key, " angle: ",leaf.rotation_degrees.y," pivot: ",leaf.position)
		await process_frame
		await RenderingServer.frame_post_draw
		var file=out.path_join(key+".jpg")
		print("Entry ",file," ",places.active.size(),"/",places.wanted.size())
		root.get_texture().get_image().save_jpg(file,.95)
		previous=eye
	world.queue_free()
	for i in 3:await process_frame
	quit()
