extends "v7.gd"
func layers(label,a,b):
	var ids:Array[RID]=[]
	var ray=PhysicsRayQueryParameters3D.create(a,b,9)
	ray.hit_back_faces=true
	for i in 8:
		ray.exclude=ids
		var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
		if h.is_empty():break
		ids.append(h.rid)
		print("TOUCH ",label," ",i," hit ",h.position," normal ",h.normal," ",names(h))
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	for p in [Vector3(7317.647,68.90,8681.327), Vector3(7466.978,69.58547,8490.479),Vector3(7465.735,69.5873,8488.223), Vector3(7478.72,72.53,8457.6)]:
		if not await ready_at(p):continue
		if p.x<7400:
			world.get_node("places").direct_a08.active["11065"].set_open("M1",true)
			await create_timer(1.).timeout
			for d in [-.03,-.01,0.,.01,.03]:
				var pt=p+Vector3(-.637,0,-.771)*d
				layers("11065 "+str(d),pt+Vector3.UP*.3,pt-Vector3.UP)
		elif p.x<7470:
			layers("street6",p+Vector3.UP,p-Vector3.UP)
		else:
			world.cam.fov=65.
			world.cam.look_at_from_position(p,Vector3(7474.28,72.1,8453.27))
			world.atmosphere(0.)
			await create_timer(.7).timeout
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(dst+"/grass.jpg",.97)
			for uv in [Vector2(.535,.80),Vector2(.631,.806),Vector2(.5,.85)]:
				var pt=Vector2(root.size)*uv
				var eye=world.cam.project_ray_origin(pt)
				layers("11096 "+str(uv),eye,eye+world.cam.project_ray_normal(pt)*22.)
	walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	quit()
