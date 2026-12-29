extends SceneTree
## Stream every exterior, test each doorway both ways and reproduce street views.
func _initialize():
	call_deferred("capture" if OS.get_cmdline_user_args().has("--capture") else "test")

func test():
	var layer = preload("res://terrain/cape/main.gd").new()
	root.add_child(layer)
	layer.focus(Vector3(4265,14,11736))
	for i in 800:
		await process_frame
		if layer.active.size() == 92:
			break
	var doors = layer.doors
	var count := 0
	var panels := 0
	for id in doors.gates:
		for gate in doors.gates[id]:
			var center: Node3D = gate[0]
			var row = gate[1]
			var normal = center.basis.z
			var base = center.position + Vector3.UP*1.58
			for side in [-1.,1.]:
				for tick in 240:
					var metres = side * (6.-tick*.05)
					doors.advance(base+normal*metres,1./30.)
					if absf(metres) <= .6 and gate[2] < 1.:
						push_error("Late opening "+id)
						quit(1)
						return
					if tick == 120:
						for leaf in center.get_children():
							if row[6] == "lift":
								assert(leaf.position.y > row[5])
							else:
								assert(absf(leaf.rotation.y) > 1.56)
				for tick in 130:
					doors.advance(base-normal*side*6.,1./30.)
				assert(gate[2] == 0.)
			count += 1
			panels += center.get_child_count()
	assert(count == 203 and panels == 213)
	layer.focus(Vector3.ZERO)
	await process_frame
	assert(doors.gates.is_empty())
	print(count," entrances, ",panels," moving panels, both approaches and unload passed")
	quit()

func capture():
	var path = OS.get_environment("CAPE_OUT")
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var layer = world.get_node("cape")
	for spec in [["12177",0],["12186",0],["2308",0],["2308",1],["12178",2]]:
		var key = spec[0]
		var row = layer.plans[key][spec[1]]
		var center = Vector3(row[0],row[1]+1.58,row[2])
		var front = Vector3(-sin(row[3]),0,cos(row[3]))
		for d in [5.1,1.95,-.55]:
			var eye = center+front*d
			world.cam.look_at_from_position(eye,eye-front*4.-Vector3.UP*.58)
			world.cam.near = .035
			world.cam.fov = 72.
			world.update_lod(true)
			world.atmosphere(5.)
			for tick in 300:
				await process_frame
				if tick < 16 or not layer.doors.gates.has(key):
					continue
				var gate = layer.doors.gates[key][spec[1]]
				if (d>4. and gate[2]==0.) or (d<4. and gate[2]==1.):
					break
			await RenderingServer.frame_post_draw
			var name_key = "%s_%s_%d.jpg" % [key,spec[1],roundi(d*100)]
			assert(root.get_texture().get_image().save_jpg(path.path_join(name_key),.94)==OK)
			print(name_key)
	world.queue_free()
	await process_frame
	quit()
