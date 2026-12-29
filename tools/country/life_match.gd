extends SceneTree
# Coordinates are house-relative (right, inward, height).
const SHOTS={
	"Bench":["outland","20057",[-1.7,8.75,1.55],[-1.95,11.45,.725],60],
	"Water":["outland","1936",[-1.78,.63,1.5],[-3.43,-.95,.48],47],
	"Square":["wheat","11063",[1.1,2.55,1.58],[3.15,1.15,.70],52],
	"Round":["wheat","11063",[-1.39,2.33,1.59],[-3.075,1.225,.71],58],
	"Seat":["coast","3205",[-1.,1.07,1.47],[-2.85,1.22,.65],54],
	"BridgeA":["viaduct","11020",[.26,.92,1.65],[.03,3.45,.93],68],
	"BridgeB":["viaduct","11034",[.3,1.12,1.62],[-.6,3.2,.9],70],
	"Bed":["oasis","13510",[2.6,3.81,1.63],[2.9,1.47,.51],65],
	"Pump":["leaf","13347",[-2.4,2.45,1.65],[-2.4,6.1,.76],65],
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
	var rooms=world.get_node("rooms")
	for title in SHOTS:
		var args=OS.get_cmdline_user_args()
		if args.has("--pick") and not args.has(title):continue
		var item=SHOTS[title]
		var key=item[1]
		var fd=FileAccess.open("res://town/interior_data/"+item[0]+".bin",FileAccess.READ)
		var rows=JSON.parse_string(fd.get_buffer(fd.get_32()).get_string_from_utf8())
		var q=rows.filter(func(r):return r[0]==key)[0]
		var ax=Vector3(q[4],0,q[5]).normalized()
		var pose=Transform3D(Basis(ax,Vector3.UP,ax.cross(Vector3.UP)),Vector3(q[1],q[2],q[3]))
		world.cam.look_at_from_position(pose*local(item[2]),pose*local(item[3]))
		world.cam.fov=item[4]
		world.cam.near=.04
		world.update_lod(true)
		var ready=false
		for i in 220:
			await process_frame
			ready=layer.rooms.rooms.occupants.has(key) if item[0]=="outland" else (rooms.active.has(item[0]) and rooms.active[item[0]].occupants.has(key))
			if i>45 and ready and world.get_node("places").uploading.is_empty():break
		if not ready:
			push_error("Missing "+key)
			quit(1)
			return
		await RenderingServer.frame_post_draw
		if root.get_texture().get_image().save_jpg(out.path_join(title+".jpg"),.95)!=OK:
			quit(1)
			return
		print("Captured ",title," ",key)
	world.free()
	quit()
