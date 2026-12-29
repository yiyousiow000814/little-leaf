extends SceneTree
# Use with --headless for all anchors. Add -- --views in Forward+ for photos.
func _initialize():
	run.call_deferred()

func run():
	var pictures=OS.get_cmdline_user_args().has("--views")
	var world
	var cape
	if pictures:
		world=load("res://terrain/world.tscn").instantiate()
		root.add_child(world)
		world.set_process(false)
		cape=world.get_node_or_null("cape")
		if not cape:
			cape=preload("res://terrain/cape/main.gd").new()
			world.add_child(cape)
			world.streams.append(cape)
	else:
		cape=preload("res://terrain/cape/main.gd").new()
		root.add_child(cape)
	var module=cape.rooms
	var indoor=module.rooms
	var models=0
	if not pictures:
		for r in indoor.index:
			var id=r[0]
			var eye=Vector3(r[1]+r[5],r[2]+1.52,r[3]-r[4])
			module.focus(eye)
			var home=indoor.occupants.get(id)
			if home==null or not indoor.furniture.homes.has(id) or home.global_position.distance_to(Vector3(r[1],r[2],r[3]))>.01:
				push_error("Skipped "+id)
				quit(1)
				return
			for item in home.get_children():
				if item is MeshInstance3D:
					if item.mesh==null or item.mesh.get_surface_count()==0:
						push_error("Empty "+id)
						quit(1)
						return
					models+=1
			await process_frame
		module.focus(Vector3.ZERO)
		print("Cape ",indoor.index.size()," houses with ",models," models. Unloaded ",indoor.occupants.size(), " left.")
		quit(0 if models==1883 and indoor.index.size()==92 and indoor.occupants.is_empty() else 1)
		return
	var shots=[
		["12177",.98,.65,1.53,-.48,3.74,1.29],
		["12229",-1.89,.66,1.51,.68,3.31,1.15],
		["2021",-.1,1.01,4.76,-.06,12.46,4.54],
		["2166",-2.28,1.25,1.61,-5.07,5.95,1.23],
		["2299",-1.41,.76,1.6,-1.48,4.96,1.21],
		["2308",-.64,.87,1.55,-.72,5.,1.7],
		["2308_loft",.31,1.01,4.79,-.35,4.73,3.58],
		["2467",-.71,.67,1.54,0.,3.72,1.06],
		["12183",0.,.79,1.51,-.36,4.96,1.07],
		["12186",-.74,.86,1.57,.07,5.34,1.25],
		["17242",0.,.38,1.47,-.08,2.,1.16],
	]
	var folder=OS.get_environment("CAPE_OUT")
	DirAccess.make_dir_recursive_absolute(folder)
	for shot in shots:
		var key=shot[0].get_slice("_",0)
		var a=cape.anchors[key]
		var base=Vector3(a[0],a[1],a[2])
		var right=Vector3(cos(a[5]),0,sin(a[5]))
		var into=Vector3(right.z,0.,-right.x)
		world.cam.look_at_from_position(base+shot[1]*right+shot[2]*into+shot[3]*Vector3.UP,
			base+shot[4]*right+shot[5]*into+shot[6]*Vector3.UP)
		world.cam.near=.063
		world.cam.fov=69.
		world.update_lod(true)
		world.atmosphere(5.)
		for i in 240:
			await process_frame
			if i>=7 and cape.active.has(key):break
		assert(indoor.occupants.has(key))
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(folder.path_join(shot[0]+".jpg"),.95)
		print("Shot ",shot[0])
	world.queue_free()
	await process_frame
	await process_frame
	quit()
