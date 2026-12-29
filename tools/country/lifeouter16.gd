extends SceneTree
## Local (right, inward, height) camera and focus coordinates. Use the streamed world.
const SHOTS={
 "StepsA":["9881",[-3.13,4.29,1.57],[-2.93,5.1,.16],61],
 "StepsB":["9907",[-2.55,1.35,1.55],[-3.52,.98,.14],62],
 "StepsC":["9921",[-3.74,4.83,1.67],[-3.18,6.07,.21],58],
 "Lamps":["13840",[1.75,3.94,.88],[2.85,3.58,.73],63],
 "WeaveA":["9855",[-1.51,2.13,1.41],[-2.98,2.22,.13],54],
 "WeaveB":["9893",[-1.26,2.66,1.21],[-1.43,1.16,.14],54],
 "WeaveC":["9925",[-2.49,2.6,1.36],[-2.37,1.12,.1],53],
 "KettleA":["9881",[-2.6,1.19,1.59],[-3.81,.82,.85],54],
 "KettleB":["9907",[1.38,1.95,1.62],[1.72,.51,.92],45],
 "KettleC":["9921",[3.07,4.21,1.43],[4.39,3.93,.94],52],
}

func _initialize():call_deferred("capture")

func local(p):
	return Vector3(p[0],p[2],-p[1])

func capture():
	var out=OS.get_environment("CAFE_OUT")
	DirAccess.make_dir_recursive_absolute(out)
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var layer=world.get_node("outland")
	for title in SHOTS:
		var args=OS.get_cmdline_user_args()
		if args.has("--pick") and not args.has(title):continue
		var item=SHOTS[title]
		var key=item[0]
		var a=layer.anchors[key]
		var base=Vector3(a[0],a[1],a[2])
		var axis=Basis(Vector3.UP,-float(a[5]))
		var focus=base+axis*local(item[2])
		var eye=base+axis*local(item[1])
		world.cam.look_at_from_position(eye,focus)
		world.cam.fov=item[3] if item.size()>3 else 50
		world.cam.near=.035
		world.update_lod(true)
		for i in 120:
			await process_frame
			if i>25 and layer.active.has(key) and layer.tasks.is_empty() and world.get_node("places").uploading.is_empty():break
		if not layer.active.has(key) or (item[1][1]>0 and not layer.rooms.rooms.occupants.has(key)):
			push_error("Missing "+key)
			quit(1)
			return
		for n in (3 if args.has("--parallax") else 1):
			world.cam.look_at_from_position(eye+axis.x*([0.,.07,-.07][n]),focus)
			for j in 4:await process_frame
			await RenderingServer.frame_post_draw
			var path=out.path_join("Mark"+title+("" if n==0 else str(n))+".jpg")
			if root.get_texture().get_image().save_jpg(path,.95)!=OK:
				quit(1)
				return
		print("Captured ",title," ",key)
	world.free()
	quit()
