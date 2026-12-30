extends SceneTree
var out=OS.get_environment("CAFE_OUT")
var views={
 "middle":[3558,33,10490,3540,34,10469],
 "underside":[3483,26,10483,3468,27,10480],
 "pier":[3664,53,10288,3674,58,10287],
 "a64":[3481,27.8,10479,3483,28.8,10476],
 "a65":[3476,26.8,10478.3,3474.4,27.5,10474.4],
 "a69":[3419,26.8,10477,3416,24.5,10474],
 "a70":[3414,26,10482.9,3410,26,10480.5],
 "a81":[3464.1,30.8,10486,3464.5,29.1,10488],
 "a82":[3458.4,30.5,10483,3458.7,31.2,10486.1],
 "wall":[3454,24.9,10467.5,3439,25,10478],
 "edge":[3455,29.9,10484,3458,31,10486.5],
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
	var seen:={}
	var previous=Vector3.INF
	for key in views:
		var p=views[key]
		var eye=Vector3(p[0],p[1],p[2])
		world.cam.look_at_from_position(eye,Vector3(p[3],p[4],p[5]))
		world.update_lod(true)
		var places=world.get_node("places")
		var limit=80 if previous.distance_to(eye)>125 else 10
		for j in limit+200:
			world.update_lod()
			await process_frame
			if j>=limit and places.wanted.size()<=places.active.size():break
		await RenderingServer.frame_post_draw
		for inst in world.get_node("roadbridges").get_children():
			if str(inst.name).begins_with("路西湾"):
				seen[inst.name]=true
		var file=out.path_join(key+".jpg")
		print("West Bay ",file," ",places.active.size(),"/",places.wanted.size())
		root.get_texture().get_image().save_jpg(file,.95)
		previous=eye
	world.queue_free()
	for i in 3:await process_frame
	print("West Bay complete groups ",seen.size())
	quit(0 if seen.size()==21 else 1)
