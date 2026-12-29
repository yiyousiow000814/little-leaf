extends SceneTree
func _initialize():call_deferred("run")
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	for point in [Vector3(8412,1.6,6778),Vector3(8412,76,6778),Vector3(15170,50,6814),Vector3(26800,50,8741)]:
		var eye=point+Vector3.UP*world.height_at(point.x,point.z,true)
		world.cam.look_at_from_position(eye,eye+Vector3(30,-point.y,-30))
		world.update_lod(true)
		eye.y=point.y+world.height_at(point.x,point.z,true)
		world.cam.position=eye
		for i in 500:
			world.atmosphere(4.)
			world.update_lod()
			await process_frame
			if i>120 and world.cover.tufts.settled():break
		if point.y<2.:
			var costs:=PackedInt64Array()
			var before:=Time.get_ticks_usec()
			for j in 300:
				world.atmosphere(4.+j*.016)
				world.update_lod()
				await process_frame
				var now:=Time.get_ticks_usec()
				costs.append(now-before)
				before=now
			costs.sort()
			var total:=0.
			for n in costs:total+=n
			print("Ground ",world.cover.detail," FPS ",snappedf(300000000./total,.1)," p95 ms ",costs[284]*.001," max ms ",costs[-1]*.001)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(OS.get_environment("CAFE_OUT")+"/"+str(int(point.x))+"-"+str(int(point.y))+".png")
		print(eye," loaded ",world.cover.images.size()," settled ",world.cover.tufts.settled())
		if world.cover.detail!=2:break
	world.free()
	quit()