extends SceneTree
func _initialize():run.call_deferred()
const AT=Vector3(9056.,64.0339,7131.)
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
	var tr=Transform3D(Basis(Vector3.UP,-.05),AT)
	walk.enter(tr*Vector3(0,1.7,-9.))
	walk.refresh()
	await physics_frame
	for j in 95:await process_frame
	var views=[Vector3(3,2,-24),Vector3(-22,11,-14),Vector3(0,2,-9),Vector3(0,1.6,-1.2),Vector3(0,14,-19),Vector3(19,14,0),Vector3(0,14,19),Vector3(-19,14,0),Vector3(3,2,-24),Vector3(0,30,-210)]
	for i in views.size():
		w.sky.hour=10.25 if i<8 else 20.6
		var aim=Vector3(0,8,0)
		if i==2:aim=Vector3(0,1.65,-4)
		if i==3:aim=Vector3(0,1.7,2)
		if i>=4 and i<=7:aim=Vector3(0,15,0)
		w.cam.look_at_from_position(tr*views[i],tr*aim)
		w.cam.fov=55. if i!=9 else 16.
		w.update_lod(true)
		w.atmosphere(1.)
		for j in 32:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(p+str(i)+".jpg",.961)
	if p.ends_with("New"):
		var b=w.get_node("clock_tower")
		var t=b.tower
		print("TOWER ",t.global_position," square ",t.get_node("Square").visible)
		var count=0
		for k in b.SQUARE_SHAPES:
			if t.get_node("Collision/"+k).disabled:count+=1
		print("SQUARE ",count)
		for offset in [-.36,.36]:
			for s in [1,-1]:
				var start=Vector3(offset,.012,-5.06-1.77*s)
				walk.enter(tr*start+Vector3.UP*walk.EYE)
				walk.refresh()
				await physics_frame
				for j in 54:await physics_frame
				print("DOORS ",b.door_progress," ",t.get_node("Tower/door_left").rotation.y," ",t.get_node("Tower/door_right").rotation.y)
				for j in 88:
					var aim=tr*(start+Vector3.BACK*.04*s*(j+1))
					aim.y=walk.foot.y
					if not walk.advance(aim-walk.foot):
						print("STOP ",offset," ",s," ",j," ",t.to_local(walk.foot))
						break
					w.cam.position=walk.foot+Vector3.UP*walk.EYE
					if j==87:print("PASS ",offset," ",s," ",t.to_local(walk.foot))
				walk.leave()
		w.cam.position=tr*Vector3(0,1.7,-10)
		for j in 55:await physics_frame
		print("CLOSED ",b.door_progress)
		var col=t.get_node("Collision/TowerWallsFloorsStairs")
		var f=FileAccess.open(p+".stairs",FileAccess.WRITE)
		for v in col.shape.get_faces():f.store_line(str(v))
		f.close()
	w.queue_free()
	await process_frame
	quit()
