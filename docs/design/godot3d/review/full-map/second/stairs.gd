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
	for i in 3:
		w.sky.hour=14. if i==0 else 20.5
		var off=[Vector3(8,10,18),Vector3(8,10,18),Vector3(-8,17,-19)][i]
		w.cam.look_at_from_position(tr*off,tr*Vector3.UP*10.)
		w.cam.fov=64.
		w.update_lod(true)
		w.atmosphere(1.)
		for j in 24:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(p+"extra"+str(i)+".jpg",.96)
	if p.ends_with("New"):
		var t=w.get_node("clock_tower").tower
		var path=[Vector3(-2.62,.012,-2.2)]
		for level in 3:
			var h=2.1+level*4.2 if level<2 else 10.512
			var top=4.2+level*4.2 if level<2 else 12.8
			path.append_array([Vector3(-2.62,h,2.23),Vector3(-3.74,h,2.23),Vector3(-3.74,top,-2.28),Vector3(-2.62,top,-2.28)])
		for reverse in [false,true]:
			walk.enter(tr*path.front()+Vector3.UP*walk.EYE)
			walk.refresh()
			await physics_frame
			walk.foot=tr*path.front()
			walk.foot.y=walk.ground(walk.foot)
			var passed=true
			var n=0
			for k in range(1,path.size()):
				var steps=ceili(path[k].distance_to(path[k-1])/.04)
				for j in steps:
					var aim=tr*path[k-1].lerp(path[k],float(j+1)/steps)
					aim.y=walk.foot.y
					if not walk.advance(aim-walk.foot):
						print("STOP ",reverse," ",k," ",j," ",t.to_local(walk.foot))
						passed=false
						break
					n+=1
				if not passed:break
			print("STAIRS ",reverse," ",n," ",t.to_local(walk.foot))
			walk.leave()
			path.reverse()
	w.queue_free()
	await process_frame
	quit()
