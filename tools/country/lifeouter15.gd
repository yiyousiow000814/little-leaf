extends SceneTree
## Local (right, inward, height) camera and focus coordinates. Use the streamed world.
const SHOTS={
 "StepsA":["9881",[-3.13,4.29,1.57],[-2.93,5.1,.16],61],
 "StepsB":["9907",[-2.55,1.35,1.55],[-3.52,.98,.14],62],
 "StepsC":["9921",[-3.74,4.83,1.67],[-3.18,6.07,.21],58],
 "Tray":["13514",[1.41,7.96,.58],[1.88,7.94,.2],72],
 "SeatA":["13254",[2.15,1.11,1.18],[3.46,1.29,.49],57],
 "SeatB":["13288",[4.88,2.47,1.23],[4.88,1.53,.48],56],
 "Iron":["13317",[-15.42,5.03,1.55],[-16.70,5.36,1.52],36],
 "Staves":["13163",[.66,2.02,1.21],[.95,.32,.71],47],
 "Stone":["13293",[-.49,3.53,.35],[-1.98,3.8,.14],47],
 "Cups":["13105",[-.83,3.69,.76],[-1.64,4.17,.18],44],
 "Gloves":["16592",[-.96,2.08,1.58],[-3.68,3.74,1.54],51],
 "GlovesNear":["16592",[-2.41,2.99,1.42],[-3.74,3.02,1.54],42],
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
