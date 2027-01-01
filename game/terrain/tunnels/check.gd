extends SceneTree
## Run headless with --script res://terrain/tunnels/check.gd.

func _initialize() -> void:
	if "--views" in OS.get_cmdline_user_args():
		_review.call_deferred()
	else:
		_test.call_deferred()


func _test() -> void:
	var shell := preload("res://terrain/tunnels/main.gd").new()
	root.add_child(shell)
	var persistent=shell.lighting.pool
	if shell.get_child_count()!=persistent.size():
		quit(1)
		return
	var seen := {}
	var cuts: Array = JSON.parse_string(FileAccess.get_file_as_string(shell.BASE + "cuts.json"))
	var routes: Array = JSON.parse_string(FileAccess.get_file_as_string(shell.BASE + "bore.json"))
	var taps := 0
	var vertices := 0
	var samples := cuts.duplicate()
	for route in routes:
		for i in range(0, route.size(), 64):
			samples.append(route[i])
	for s in samples:
		var eye := Vector3(s[0], s[2]+2.2, s[1])
		shell.focus(eye)
		if shell.active.is_empty():
			push_error("Missing tunnel at %s" % eye)
			quit(1)
			return
		for i in shell.active:
			if seen.has(i):
				continue
			var mesh: Mesh = shell.active[i].mesh
			if mesh.get_surface_count() != 1 or mesh.surface_get_array_len(0) != int(shell.blocks[i][2]):
				push_error("Broken tunnel block %d" % i)
				quit(1)
				return
			vertices += mesh.surface_get_array_len(0)
			seen[i] = true
		taps += 1
		if taps % 8 == 0:
			await process_frame
	shell.focus(Vector3(0, 6000, 0))
	await process_frame
	print("Portals ", cuts.size(), " shells ", routes.size(), " samples ", taps,
			" loaded blocks ", seen.size(), "/", shell.blocks.size(),
			" triangles ", vertices / 3, " left (excluding pooled lights) ",shell.get_child_count()-persistent.size())
	for lamp in persistent:
		if not is_instance_valid(lamp) or lamp.get_parent()!=shell or lamp.visible:
			quit(1)
			return
	if shell.get_child_count() != persistent.size() or seen.size() != shell.blocks.size() or shell.crossing!=null:
		quit(1)
		return
	var ok := await _check_floors(routes)
	quit(0 if ok else 1)


func _check_floors(routes: Array) -> bool:
	# Isolate the tunnel floor from the overlying terrain and road meshes.
	var shell := Node3D.new()
	root.add_child(shell)
	var walk=preload("res://terrain/tunnels/walk.gd").new()
	var ray := PhysicsRayQueryParameters3D.new()
	ray.collision_mask=8
	ray.hit_back_faces=true
	var mouths := [Vector2(22008,12289),Vector2(23372,6784),Vector2(11581,4023),Vector2(22521,7311)]
	var count := 0
	var worst := 0.
	for points in routes:
		var mouth := Vector2(roundf(points[0][0]),roundf(points[0][1]))
		if mouth not in mouths:continue
		mouths.erase(mouth)
		for i in range(1,points.size()-1):
			var p: Array=points[i]
			var at := Vector3(p[0],p[2],p[1])
			walk.focus(shell,at)
			ray.from=at+Vector3.UP
			ray.to=at-Vector3.UP
			await physics_frame
			var hit := shell.get_world_3d().direct_space_state.intersect_ray(ray)
			if hit.is_empty():
				push_error("Missing tunnel floor at %s" % at)
				return false
			worst=maxf(worst,absf(hit.position.y-at.y))
			count+=1
	print("Tunnel floor probes ",count," max vertical offset ",worst)
	return mouths.is_empty() and worst<.05


func _review() -> void:
	var stage = load("res://terrain/world.tscn").instantiate()
	root.add_child(stage)
	stage.set_process(false)
	var cam: Camera3D = stage.cam
	cam.near = 0.18
	var cuts: Array = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/cuts.json"))
	for index in [6, 16, 94, cuts.size()-1, 48, 54, 8, 15, 4, 9, 0, 32, 42, 45, 7, -6, -94]:
		var s: Array = cuts[absi(index)]
		var portal := Vector3(s[0], s[2], s[1])
		var axis := Vector3(s[3], 0.0, s[4])
		var away := maxf(12.0, s[5] * 1.75)
		if index < 0:
			away = -4.0
			portal += Vector3(-axis.z,0,axis.x)*(6.6 if index == -94 else 0.0)
		var cam_pos := portal+axis*away+Vector3.UP*(2.2 if index < 46 else 3.8)
		cam.fov = 62
		cam.look_at_from_position(cam_pos,portal+Vector3.UP*3.2-axis*(28.0 if index<0 else 0.0))
		stage.update_lod(true)
		stage.atmosphere(0.)
		for i in 4:
			await RenderingServer.frame_post_draw
		var path := OS.get_environment("TUNNEL_DIR").path_join("mouth_%d.jpg" % index)
		root.get_texture().get_image().save_jpg(path,.95)
		print(path)
	stage.queue_free()
	await process_frame
	await process_frame
	quit()
