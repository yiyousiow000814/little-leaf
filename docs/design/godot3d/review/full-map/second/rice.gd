extends SceneTree
func _initialize():run.call_deferred()
const AT=Vector3(13654.78,84.692,7727.98)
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
	var fleet=w.get_node("boats")
	var walk=w.walk
	var tested=0
	for row in fleet.fleet:
		if row.model!=1:continue
		var sid=row.id
		w.cam.position=row.point+Vector3.UP*4.
		w.update_lod(true)
		for i in (32 if tested==0 else 6):await physics_frame
		if not fleet.afloat.has(sid):
			print("MISS ",sid)
			continue
		var hull=fleet.afloat[sid].root
		var loc=Vector3(2.325,.295,.025)
		var probe=hull.to_global(loc)
		var cast=PhysicsRayQueryParameters3D.create(probe+Vector3.UP*.9,probe-Vector3.UP*.3,8)
		var hit=w.get_world_3d().direct_space_state.intersect_ray(cast)
		var foot=hull.to_local(hit.position) if hit else Vector3.INF
		var spot=Vector3(.725,.295,.025)
		walk.enter(hull.to_global(spot)+Vector3.UP*walk.EYE)
		walk.refresh()
		await physics_frame
		walk.foot=hull.to_global(spot)
		walk.foot.y=walk.ground(walk.foot)
		var n=0
		for j in 40:
			var aim=hull.to_global(spot+Vector3.RIGHT*.04*(j+1))
			var delta=aim-walk.foot
			delta.y=0.
			if not walk.advance(delta):break
			n+=1
		print("RICE ",sid," ",foot," ",n," ",hull.to_local(walk.foot))
		walk.leave()
		w.cam.look_at_from_position(hull.to_global(Vector3(5.6,3.1,4.)),hull.to_global(Vector3(.65,.55,0)))
		w.cam.fov=63.
		w.update_lod(true)
		w.atmosphere(1.)
		for j in (20 if tested==0 else 4):await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(p+str(sid)+".jpg",.95)
		tested+=1
	w.queue_free()
	await process_frame
	quit()
