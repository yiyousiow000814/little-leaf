extends SceneTree
## Stream the actual world. Use --headless to exercise only the physical
## prisms and walk queries. With a display also save matched viewpoints.
func _initialize():
	run.call_deferred()

func check_site(game,row):
	var body = game.get_node("terraces").active[int(row[0])]
	var probes := 0
	for strip in row[6]:
		var step = strip[7]
		var x = (strip[0]+strip[1])*.5
		var depth = (strip[3]+strip[4])*.5
		var first = depth-(int(strip[5])-1)*step
		var center = body.to_global(Vector3(x,0,first-.48))
		if absf(game.walk.ground(center)-center.y)>.015:
			push_error("Coping level failed "+str(row[0]))
			return -1
		var railing = body.to_global(Vector3(x,0,first-.06))
		if not game.walk.barrier(railing):
			push_error("Railing missed by walk capsule "+str(row[0]))
			return -1
		# Exercise the same small walk increments used in first person.
		# The capsule should move along the cap then stop at the rail.
		game.walk.foot=center
		var stepped=0
		for j in 12:
			if not game.walk.advance(body.global_basis.z*.045):break
			stepped+=1
		if stepped==0 or stepped==12 or body.to_local(game.walk.foot).z>=first-.06:
			push_error("Rail walk "+str([row[0],x,stepped]))
			return -1
		probes+=3
		for k in int(strip[5]):
			var z = depth-(int(strip[5])-k-1)*step
			var y = -strip[6]*(k+.5)
			var query = PhysicsRayQueryParameters3D.create(
					body.to_global(Vector3(x,y,z+.38)),
					body.to_global(Vector3(x,y,z-.06)),8)
			var hit=game.get_world_3d().direct_space_state.intersect_ray(query)
			if hit.get("collider")!=body or absf(body.to_local(hit.position).z-z)>.05:
				push_error("Facing mismatch "+str([row[0],x,y,z,hit]))
				return -1
			probes+=1
	return probes

func run():
	var game=load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var out=OS.get_environment("CAFE_OUT")
	var capture=DisplayServer.get_name()!="headless"
	var reverse=OS.get_cmdline_user_args().has("--reverse")
	var total=0
	var failed=0
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json")):
		var c=Vector3(row[1],row[2]-1.87,row[3])
		var u=Vector3(row[4],0,row[5])
		var offset=u*19.+Vector3.UP*5.+u.cross(Vector3.UP)*7.
		if int(row[0])==2301:offset=u*12.1+Vector3.UP*4.8-u.cross(Vector3.UP)*.7
		if int(row[0])==8256:offset=u*10.8+Vector3.UP*6.1+u.cross(Vector3.UP)*1.
		if reverse:
			offset=u*15.+Vector3.UP*7.-u.cross(Vector3.UP)*6.
		game.cam.look_at_from_position(c+offset,c)
		game.cam.near=.18
		game.cam.fov=55.
		game.update_lod(true)
		await physics_frame
		await physics_frame
		var count=check_site(game,row)
		if count<0:failed+=1
		else:total+=count
		print("Terrace ",row[0]," probes ",count)
		if capture:
			for k in 280:
				await RenderingServer.frame_post_draw
				var places=game.get_node("places")
				if k>14 and k%6==0 and places.active.size()==places.wanted.size():break
			root.get_texture().get_image().save_jpg(out.path_join(str(int(row[0]))+".jpg"),.93)
	print("Physical checks ",total," failed sites ",failed)
	game.queue_free()
	await process_frame
	quit(int(failed>0))
