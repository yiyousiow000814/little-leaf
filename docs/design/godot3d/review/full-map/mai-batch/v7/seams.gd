extends "v7.gd"
# Keep the camera exactly over the sampled foot. Map spawn uses the DEM even inside a room.
func cross(label,frame,span,shift,side,stride):
	var dir=frame.basis.z.normalized()*side
	var origin=frame.origin+frame.basis.x.normalized()*shift-dir*span
	walk.foot=origin
	walk.foot.y=walk.ground(origin)
	var n=ceili(2*span/stride)
	var missing=0
	for i in range(1,n+1):
		var delta=origin+dir*(2*span*i/n)-walk.foot
		delta.y=0.
		if not walk.advance(delta):
			var p=walk.foot+delta
			var landing=walk.ground(p)
			var hit=world.get_world_3d().direct_space_state.intersect_ray(walk.cast)
			print("SEAM ",label," ",shift," ",side," ",stride," ",i,"/",n," ",p," delta ",landing-p.y," floor ",names(hit))
			return false
		var ray=PhysicsRayQueryParameters3D.create(walk.foot+Vector3.UP*.07,walk.foot-Vector3.UP*.07,9)
		if world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty():missing+=1
	print("WALK ",label," ",shift," ",side," ",stride," ",n," gaps ",missing)
	return true
func visit(label,frame,span,owner,key,inside):
	var at=frame*Vector3(0,0,span)
	await ready_at(at)
	var from_dem=world.cam.position
	world.cam.position=walk.foot+Vector3.UP*walk.EYE
	await create_timer(.9).timeout
	await physics_frame
	var open=owner.open[key] if inside else owner.is_open(key)
	print("EYE ",label," spawn ",from_dem," footEye ",world.cam.position," expected ",at+Vector3.UP*walk.EYE," open ",open)
	for shift in ([-.15,0.,.15] if not inside else [0.]):
		for side in [-1,1]:
			for stride in ([.02,.035,.06] if not inside else [.035]):
				cross(label,frame,span,shift,side,stride)
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	await ready_at(Vector3(7311.487,68.,8658.735))
	var a=world.get_node("entries").active.wheat[0].get_node("A18Rooms")
	await stair(a)
	for r in a.inner:
		await visit(r[0]+"-"+r[1],r[2],.45,a.rooms.inside[r[0]],r[1],true)
	for r in a.portals:
		await visit(r[0][0],r[1],.65,a.slope,r[0][0],false)
	for v in [["M1",.08,-.165],["M2",2.15,-8.635]]:
		var frame=a.sample.global_transform*Transform3D(Basis.IDENTITY,Vector3(v[1],0,v[2]))
		await visit("11082-"+v[0],frame,.65,a.sample,v[0],false)
	walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	quit()
func stair(a):
	var ramp=a.rooms.inside["11051"].find_child("楼梯斜板",true,false)
	var span=ramp.shape.size
	var top=ramp.global_transform*Vector3(-span.x*.49,span.y*.5,0)
	var floor_at=ramp.global_transform*Vector3(span.x*.49,span.y*.5,0)
	await ready_at(floor_at)
	var dir=(floor_at-top).slide(Vector3.UP).normalized()
	var side=dir.cross(Vector3.UP)
	var cam=world.cam
	var n=0
	for pt in [top+Vector3.UP*1.51,floor_at-dir*.65+Vector3.UP*1.99,floor_at-side*1.05+Vector3.UP*1.24]:
		cam.fov=61.
		cam.look_at_from_position(pt,floor_at+Vector3.UP*.82+dir*(.0 if n==0 else .58))
		world.update_lod(true)
		world.atmosphere(0.)
		await create_timer(.88).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(dst+"/stair"+str(n)+".jpg",.97)
		if n==0:
			var at=Vector2(root.size)*Vector2(.505,.531)
			var eye=cam.project_ray_origin(at)
			var tip=eye+cam.project_ray_normal(at)*12.
			var ray=PhysicsRayQueryParameters3D.create(eye,tip,25)
			ray.hit_back_faces=true
			var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
			print("GREEN ray ",names(hit)," ",hit.get("position")," ",eye," ",tip)
		n+=1
	for k in [-.15,0.,.15]:
		var f=floor_at+side*k
		for j in range(0,29,2):
			var p=f+dir*.05*j
			p.y=walk.ground(p)
			walk.barrier(p)
			print("STAIR ",k," ",j," ",p," DEM ",world.height_at(p.x,p.z)," bodies ",world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3).map(names))
