extends SceneTree

# Run with --path game --script ../tools/town/probe_viaduct.gd
# Optional -- --film captures a 30 fps daylight / homecoming / evening review.
func _initialize():
	check.call_deferred()

func check():
	var town=load("res://town/viaduct.tscn").instantiate()
	root.add_child(town)
	town.preview=true
	town.sky.rate=0.
	await process_frame
	assert(town.homes.size()==291 and town.hands.size()==4)
	assert(town.weak_lamps.size()==1 and town.semaphores.size()==174)
	var stuck=town.homes["10979"].get_node("Semaphore")
	var pivots={}
	for arm in town.semaphores:pivots[arm[0]]=arm[0].position
	var prior=0
	for hour in [12.,17.6,18.2,19.2,23.8,.2,5.,9.]:
		town.sky.hour=hour
		await process_frame
		await process_frame
		assert(stuck.basis.is_equal_approx(Basis.IDENTITY))
		var down=0
		for arm in town.semaphores:
			assert(arm[0].position.is_equal_approx(pivots[arm[0]]))
			if (arm[0].basis*arm[1].cross(Vector3.UP)).y<-.85:down+=1
		print(hour," lowered ",down)
		if hour in [17.6,18.2]:assert(down>prior and down<174)
		elif hour in [12.,9.]:assert(down==0)
		else:assert(down==174)
		prior=down
	if OS.get_cmdline_user_args().has("--film"):
		var dest=OS.get_environment("CAFE_OUT").path_join("Film")
		DirAccess.make_dir_recursive_absolute(dest)
		var index=0
		for shot in [["Aerial",75,14.3,14.3,23.],["Transfer",90,14.7,14.7,3.],["Freight",75,14.9,14.9,4.],
				["Main",75,15.1,15.1,4.],["Cart",60,15.5,15.5,.91],
				["Diner",60,15.7,15.7,1.2],["Chains",60,15.9,15.9,.89],["Tracks",75,16.,16.,6.],["Platform",75,16.9,16.9,5.],["RooftopsDusk",90,17.,17.5,4.],
				["SignalDusk",90,17.5,18.,.37],["WestDusk",75,18.,18.4,2.],["BridgeNight",90,18.4,19.8,9.]]:
			town.frame(shot[0])
			if shot[0]=="SignalDusk":
				var mast=town.homes["10982"].get_node("Semaphore").global_position
				town.cam.look_at_from_position(mast+Vector3(4.,-.53,-4.33),mast+Vector3(0,-.604,0))
			var start=town.cam.position
			for i in shot[1]:
				var t=smoothstep(0.,1.,float(i)/(shot[1]-1))
				town.sky.hour=lerpf(shot[2],shot[3],t)
				town.sky.advance(0.)
				town.clock_time=index/30.
				town.cam.position=start-town.cam.basis.z*shot[4]*t
				if i==0:
					for warm in 5:await RenderingServer.frame_post_draw
				await RenderingServer.frame_post_draw
				var file=dest.path_join("%04d.jpg"%index)
				if root.get_texture().get_image().save_jpg(file,.946)!=OK:
					quit(1)
					return
				index+=1
		print("Captured ",index)
	print("VIADUCT OK")
	quit()
