extends SceneTree
# Coordinates are house-relative (right, inward, height).
func _initialize():call_deferred("capture")

func local(p):
	return Vector3(p[0],p[2],-p[1])

func capture():
	var out=OS.get_environment("CAFE_OUT")
	DirAccess.make_dir_recursive_absolute(out)
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var shots=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_basename()+"_views.json"))
	var rooms=world.get_node("rooms")
	for title in shots:
		var args=OS.get_cmdline_user_args()
		if args.has("--pick") and not args.has(title):continue
		var item=shots[title]
		var key=item[1]
		var fd=FileAccess.open("res://town/interior_data/"+item[0]+".bin",FileAccess.READ)
		var rows=JSON.parse_string(fd.get_buffer(fd.get_32()).get_string_from_utf8())
		var q=rows.filter(func(r):return r[0]==key)[0]
		var ax=Vector3(q[4],0,q[5]).normalized()
		var pose=Transform3D(Basis(ax,Vector3.UP,ax.cross(Vector3.UP)),Vector3(q[1],q[2],q[3]))
		world.cam.look_at_from_position(pose*local(item[2]),pose*local(item[3]))
		world.cam.fov=item[4]
		world.cam.near=.04
		world.sky.rain=1. if title.begins_with("Rain") else 0.
		world.sky.target_rain=world.sky.rain
		world.update_lod(true)
		var ready=false
		for i in 220:
			await process_frame
			ready=(rooms.active.has(item[0]) and rooms.active[item[0]].occupants.has(key))
			if i>27 and ready and world.get_node("places").uploading.is_empty():break
		if not ready:
			push_error("Missing "+key)
			quit(1)
			return
		if args.has("--baseline"):
			var model=rooms.active[item[0]].occupants[key].get_node_or_null("HerbGarlands")
			if model:model.hide()
			for i in 8:await process_frame
		await RenderingServer.frame_post_draw
		if root.get_texture().get_image().save_jpg(out.path_join(title+".jpg"),.95)!=OK:
			quit(1)
			return
		if not args.has("--baseline"):
			var prop=rooms.active[item[0]].occupants[key].get_node_or_null("HerbGarlands")
			if not prop or prop.get_meta("count")<3 or not prop.is_visible_in_tree():
				push_error("Missing prop "+title)
				quit(1)
				return
			print("Captured ",title," ",prop.get_meta("count")," ",prop.mesh.get_faces().size()/3)
	world.free()
	quit()
