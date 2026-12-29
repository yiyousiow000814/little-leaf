extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var world = preload("res://terrain/elder/village.gd").new()
	root.add_child(world)
	var furniture = preload("res://terrain/elder/furnish.gd").new()
	root.add_child(furniture)
	var path = ProjectSettings.globalize_path("res://").path_join("../docs/design/godot3d/homes/rooms15/steps.json")
	var rows = JSON.parse_string(FileAccess.get_file_as_string(path))
	var body = CapsuleShape3D.new()
	body.radius = .29
	body.height = 1.56
	var probe = PhysicsShapeQueryParameters3D.new()
	probe.shape = body
	probe.collision_mask = 8
	var fail = 0
	var count = 0
	for row in rows:
		var p = row[1][0]
		var foot = Vector3(p[0],p[1],p[2])
		world.focus(foot)
		world.walk(foot)
		furniture.focus(foot)
		await physics_frame
		for point in row[1]:
			var here = Vector3(point[0],point[1],point[2])
			var y = world.floor_near(here)
			var query = PhysicsRayQueryParameters3D.create(here+Vector3.UP*.06,here+Vector3.UP*1.8,8)
			var hit = world.get_world_3d().direct_space_state.intersect_ray(query)
			probe.transform = Transform3D(Basis.IDENTITY,here+Vector3.UP*1.02)
			var obstacles = world.get_world_3d().direct_space_state.intersect_shape(probe,1)
			count += 1
			if y == null or absf(y-here.y)>.004 or not hit.is_empty() or not obstacles.is_empty():
				fail += 1
				if fail<20:print("BLOCK ",row[0]," ",here," ", y, " ",hit)
	assert(count==1134)
	print("STAIRS ",count," failures ", fail)
	quit(int(fail>0))
