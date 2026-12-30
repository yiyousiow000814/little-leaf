extends SceneTree
## Connected-world audit for Cherry 37. No camera teleport in the walking test.
const POSES := {
	"south":[Vector3(-13.,1.7,-17.),Vector3(0,5.,5.)],
	"porch":[Vector3(-3.85,1.69,-3.05),Vector3(-.65,1.95,1.6)],
	"aisle":[Vector3(-1.1,1.69,.66),Vector3(.12,1.56,8.15)],
	"hall":[Vector3(6.96,1.7,3.2),Vector3(-2.,2.87,10.)],
	"east":[Vector3(22.,1.7,14.75),Vector3(15.4,1.82,14.4)],
	"study":[Vector3(-8.73,1.7,4.6),Vector3(-12.1,1.2,6.2)],
	"kitchen":[Vector3(13.8,1.7,14.46),Vector3(10.3,1.1,12.09)],
	"petals":[Vector3(6.9,1.7,14.74),Vector3(1.4,1.28,17.06)],
	"return":[Vector3(2.8,1.7,9.),Vector3(-1.1,1.85,1.6)]
}

func _initialize():
	call_deferred("audit")

func point(p: Vector3):
	return Vector3(21448.+p.x,59.+p.y,12320.-p.z)

func audit():
	var folder:=OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(folder)
	seed(765)
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	world.sky.hour=14.
	world.sky.rate=0.
	var places=world.get_node("places")
	var failed:=false
	for pose in POSES:
		var p=POSES[pose]
		world.cam.look_at_from_position(point(p[0]),point(p[1]))
		world.update_lod(true)
		for i in 600:
			world.atmosphere(4.)
			world.update_lod()
			await process_frame
			if i%15==14:
				places.focus(world.cam.global_position)
				if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
			if i==599:failed=true
		for i in 12:await RenderingServer.frame_post_draw
		var result:=root.get_texture().get_image().save_jpg(folder.path_join(pose+".jpg"),.94)
		print(pose," ",result)
		if result!=OK:failed=true
	quit(int(failed))
