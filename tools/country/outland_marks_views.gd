extends SceneTree
## Local (right, inward, height) camera and focus coordinates. Use the streamed world.
const SHOTS={
	"Ledger":["13625",[3.67,3.82,1.34],[3.765,3.22,.77],26],
	"Cutlery":["13670",[-.96,3.56,1.35],[-1.129,3.026,.776],27],
	"Pie":["13592",[-16.61,3.75,1.63],[-17.194,3.775,1.135],36],
	"Game":["13446",[-4.15,1.34,1.48],[-4.36,.65,.774],39],
	"Round":["13188",[-1.09,1.92,1.51],[-2.072,1.206,1.13],36],
	"Milk":["13287",[.38,1.32,.713],[.86,.69,.061],26],
	"Count":["13785",[-1.92,2.63,.89],[-2,1.515,.554],22],
	"Owl":["13219",[.15,2.27,2.85],[0,3.5,3.33],22],
	"Toys":["13460",[-8.55,4.1,6.55],[-8.48,5.17,6.19],18],
	"Trains":["13435",[-1.3,3.87,1.52],[.6,3.52,1.53],51],
	"Carillon":["13088",[.1,.73,1.91],[0,2.375,2.86],49],
	"Wrapped":["13164",[-1.82,3.52,1.51],[-2.988,3.56,1.53],38],
	"Tools":["13201",[-2.25,2.72,1.48],[-3.75,2.94,1.31]],
	"Wheat":["13642",[.05,3.19,1.45],[.37,0,1.36],16],
	"Nest":["13642",[-.6,4.61,1.81],[-.93,5.38,1.54]],
	"Flowers":["16643",[-.89,1.34,1.62],[-1.18,.31,1.63]],
	"Jars":["16704",[-.35,2.54,1.77],[-1.94,2.94,1.37]],
	"Palm":["13683",[.1,3.21,1.48],[.12,-.07,1.45],13],
	"Door":["13294",[-.17,-3.27,1.56],[0,0,1.34],19],
	"Bells":["9895",[1.25,-2.54,1.61],[1.82,-.5,2.55],37],
	"NewBoard":["13229",[.58,-3.42,1.54],[0,0,1.34],48],
	"Blanket":["13286",[1.55,6.12,1.33],[1.95,7.44,.57]],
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
