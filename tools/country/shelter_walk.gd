extends SceneTree
## From repo root, set CAFE_OUT to the output folder and run
## godot --path game --script ../tools/country/shelter_walk.gd -- --quality=best
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	if dir.is_empty():dir=OS.get_user_data_dir()
	var failed:=false
	var views=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../docs/design/godot3d/courses/shelter/floor_poses.json").simplify_path()))
	if not views:
		quit(1)
		return
	root.size=Vector2i(480,300)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	var cam=world.cam
	cam.near=.041
	var first=true
	for key in views:
		root.size=Vector2i(384,240)
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		cam.fov=row[6]
		cam.look_at_from_position(eye,target)
		world.atmosphere(1.)
		world.update_lod(true)
		world.walk.foot=eye-Vector3.UP*1.7
		for j in (70 if first else 26):
			if j%6==0:world.update_lod()
			await process_frame
		first=false
		root.size=Vector2i(880,550)
		for j in 7:await process_frame
		await RenderingServer.frame_post_draw
		print(key," ",cam.position," to ",target," distance ",cam.position.distance_to(target))
		root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.97)
	var forward:=Vector3(.0432,0,-.9991).normalized()
	var start:=Vector3(6742.503,2.1,15270.802)+forward*3.79+Vector3(-.25,0,-.0108)
	world.walk.foot=start
	world.walk.refresh()
	for j in 4:await physics_frame
	for dx in [0.,-.40,.42]:
		world.walk.foot=start+Vector3(dx,0,0)
		for direction in [1.,-1.]:
			var heights:=[]
			for j in 80:
				if not world.walk.advance(forward*.05*direction):
					var probe=world.walk.probe
					for hit in world.get_world_3d().direct_space_state.intersect_shape(probe,8):
						var c=hit.collider
						print("HIT ",c.get_path()," ",c.get_parent().name," ",hit)
						if c.get_parent() is MeshInstance3D:print("BOUNDS ",c.get_parent().get_aabb())
					failed=true
					print("BLOCK ",j," ",world.walk.foot, " next ",world.walk.ground(world.walk.foot+forward*.05*direction))
					break
				if j%4==0:heights.append(snappedf(world.walk.foot.y,.01))
			if absf(world.walk.foot.y-(3.29 if direction>0 else 2.10))>.09:failed=true
			print("walk ",direction,heights)
	world.queue_free()
	for i in 4:await process_frame
	quit(1 if failed else 0)
