extends "v7.gd"
func one(id,at,h,rain,storm):
	var sk=world.sky
	sk.hour=h
	if not storm:
		sk.target_rain=rain
		sk.rain=rain
	else:
		storm.manual=true
		storm.seek(260.)
	var label=str(id)+"-"+str(int(h))+"-"+("storm" if storm else ("clear" if rain==0. else "rain"))
	var eye=at+Vector3(0,5,10)
	for pitch in [false,true]:
		world.cam.look_at_from_position(eye,at+(Vector3.UP*11.0 if pitch else Vector3.ZERO))
		world.update_lod(true)
		world.atmosphere(0.)
		await create_timer(.82).timeout
		await RenderingServer.frame_post_draw
		var img=root.get_texture().get_image()
		var key=label+("-up" if pitch else "")
		var ec=img.save_png(dst+"/"+key+".png")
		var params={}
		for prop in ["front","storm_time","rain","cloud_detail","palette","bank","daylight","gain","top_col","mid_col","rim_col","amount","flash","bolt"]:
			var v=sk.sky_mat.get_shader_parameter(prop)
			params[prop]=str(v)
		print("SKY ",key," ",ec," cam ",eye," fov ",world.cam.fov," hour ",sk.hour," rain ",sk.rain," mode ",sk.weather.mode if sk.weather else "no"," active ",is_instance_valid(sk.weather.storm) and sk.weather.storm._raining if sk.weather else false," exposure ",sk.env.tonemap_exposure," sun ",sk.sun.light_energy," shader ",sk.sky_mat.shader.resource_path," ",JSON.stringify(params))

func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	var pts={20:Vector3(7271.44,63.36,8525.08),21:Vector3(7283.03,63.73,8510.92)}
	for id in pts:
		await ready_at(pts[id])
		walk.leave()
		for h in [14.,20.]:
			for rain in [1.,0.]:
				await one(id,pts[id],h,rain,null)
	var cal=world.sky.weather
	if cal:
		cal.mode="storm"
		cal.volume=0.
		cal.advance(world,14.,0.)
		if is_instance_valid(cal.storm):
			for id in pts:
				await one(id,pts[id],14.,1.,cal.storm)
			cal.storm.stop()
			cal.mode="auto"
	if "after" in dst:
		yard=world.mai_batch2.a12_scene
		var gate=yard.gates[1]
		var axis=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
		await ready_at(gate.at+axis*.68)
		if not yard.is_open(1):
			input_k()
			input_k(false,false)
			await create_timer(1.1).timeout
		for n in [16,17,18,19,20]:
			walk.foot=gate.at+axis*n*.04
			walk.foot.y=walk.ground(walk.foot)
			for side in [-1,1]:
				var steps=0
				for j in range(n*2):
					if not walk.advance(axis*side*.04):break
					steps+=1
				var p=walk.foot
				var hit=world.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p+Vector3.UP*.08,p-Vector3.UP*.08,9))
				print("CONTINUOUS ",n," ",side," ",steps,"/",2*n," ",p," ",names(hit)," ",hit.get("normal"))
		walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	quit()
