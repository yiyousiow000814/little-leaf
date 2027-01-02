extends SceneTree
func _initialize():run.call_deferred()
const AT=Vector3(25540.5,12.36,10495)
func run():
	var p=OS.get_cmdline_user_args()[0]
	if FileAccess.file_exists(p+".zip"):
		if not ProjectSettings.load_resource_pack(p+".zip",true):quit(2);return
	var w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.rate=0.
	w.sky.hour=15.
	root.get_node("Quality").use_preset("high",false)
	w.cam.fov=62.
	w.cam.near=.047
	var walk=w.walk
	walk.enter(AT+Vector3.UP*1.7)
	for i in 85:await process_frame
	walk.move(.016,Vector3.ZERO)
	for k in 3:await physics_frame
	for i in 3:
		var c=AT+Vector3.RIGHT*(i-1)*4.5
		for j in 2:
			w.sky.hour=14. if j==0 else 20.
			w.cam.look_at_from_position(c+Vector3(1.55,1.70,2.6),c+Vector3.UP*.52)
			w.cam.fov=65.
			w.update_lod(true)
			w.atmosphere(1.)
			for k in 28:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(p+"eye"+str(i)+str(j)+".jpg",.96)
		for axis in [Vector3.RIGHT,Vector3.BACK]:
			for s in [-1,1]:
				var start=c-axis*s*1.65
				walk.foot=start
				walk.refresh()
				await physics_frame
				walk.foot.y=walk.ground(start)
				var y=walk.foot.y
				for k in 66:
					var aim=start+axis*s*(k+1)*.05
					aim.y=walk.foot.y
					if not walk.advance(aim-walk.foot):
						print("STOP ",i," ",axis," ",s," ",k," ",walk.foot)
						break
					if k==32:print("CENTER ",i," ",walk.foot," rise ",walk.foot.y-y)
					if k==65:print("THROUGH ",i," ",s," ",axis)
		var ray=PhysicsRayQueryParameters3D.create(c+Vector3.UP*2,c-Vector3.UP*2,0xffffffff)
		var hit=w.get_world_3d().direct_space_state.intersect_ray(ray)
		print("SHAPE ",i," ",[hit.position,hit.collider.get_path(),hit.collider.collision_layer] if hit else "-")
	walk.leave()
	w.queue_free()
	await process_frame
	quit()
