extends SceneTree
func _initialize():run.call_deferred()
func run():
	var pack=OS.get_cmdline_user_args()[0]
	if not ProjectSettings.load_resource_pack(pack,true):quit(2);return
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.cam.position=Vector3(7405.52,73.2,8587.52)
	world.update_lod(true)
	for j in 25:await physics_frame
	var sample=world.get_node("entries/wheat/Stone11090")
	var shop=sample.get_node("House11059")
	var yard=sample.get_node("整平_麦丘村")
	var walk=world.walk
	var path=[Vector3(-2.12,-1.26,.84),Vector3(1.06,-.02,.84),Vector3(1.06,-.02,.45)]
	var errors=0
	for reverse in [false,true]:
		walk.enter(shop.to_global(path.front())+Vector3.UP*walk.EYE)
		walk.refresh()
		await physics_frame
		walk.foot=shop.to_global(path.front())
		walk.foot.y=walk.ground(walk.foot)
		var count=0
		var climbed=0
		for k in range(1,path.size()):
			var a=path[k-1]
			var b=path[k]
			var steps=ceili(a.distance_to(b)/.035)
			for step in range(1,steps+1):
				var aim=shop.to_global(a.lerp(b,float(step)/steps))
				var delta=aim-walk.foot
				delta.y=0.
				var old=walk.foot.y
				if not walk.advance(delta):
					print("A08 stop ",shop.to_local(walk.foot))
					errors+=1
					break
				if absf(walk.foot.y-old)>.1:climbed+=1
				count+=1
			if walk.foot.distance_to(shop.to_global(b))>.23:
				errors+=1
				break
		print("A08 steps ",reverse," ",count," rises ",climbed," end ",shop.to_local(walk.foot))
		path.reverse()
		walk.leave()
	var blocked=[]
	var tested=0
	var v6=yard.gates.size()==54
	var locked=[] if v6 else [0,1,6,7,42,49,60,61]
	for id in yard.gates:
		if id not in locked:yard.set_open(id,true,0.)
	for id in yard.gates:
		if id in locked:continue
		var gate=yard.gates[id]
		var dir=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
		world.cam.position=gate.at+Vector3.UP*walk.EYE
		world.update_lod(true)
		for j in 4:await physics_frame
		tested+=1
		var failures=[]
		for signum in [1,-1]:
			var step=dir*signum*.04
			walk.enter(gate.at-dir*signum*.68+Vector3.UP*walk.EYE)
			walk.refresh()
			await physics_frame
			walk.foot=gate.at-dir*signum*.68
			walk.foot.y=walk.ground(walk.foot)
			var start=walk.foot
			for j in 34:
				if walk.advance(step):continue
				var colliders=[]
				var dest=walk.foot+step
				dest.y=walk.ground(dest)
				if walk.barrier(dest):
					for hit in world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3):
						colliders.append(str(hit.collider.get_path()))
				print("A12 blocked ",id," dir ",signum," step ",j," from ",start," rise ",dest.y-walk.foot.y," by ",colliders)
				failures.append(signum)
				break
			walk.leave()
		if not failures.is_empty():blocked.append(id)
		if failures.is_empty() and id not in [42,43,55]:continue
		# Scan each approach from -1.20 m to +2 m. A missing ray is not
		# necessarily a void. The player then uses the game's height map.
		var side=dir.cross(Vector3.UP)
		for u in [-.3,0.,.3]:
			var row=""
			for k in range(-30,51):
				var v=gate.at+dir*(k*.04)+side*u
				var ray=PhysicsRayQueryParameters3D.create(v+Vector3.UP*1.2,v-Vector3.UP*1.2,9)
				var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
				row+="." if not h else ("P" if h.collider.name=="人行道" else "Y")
			print("PROBE ",id," ",u," ",row)
		for s in [-1,1]:
			world.cam.look_at_from_position(gate.at+s*dir*3.5+Vector3.UP*2.8,gate.at)
			world.sky.hour=16.
			world.sky.rate=0.
			world.update_lod(true)
			world.atmosphere(1.)
			for i in 24:await process_frame
			await RenderingServer.frame_post_draw
			var file=pack.get_base_dir()+"/g"+str(id)+"_"+str(s)+".jpg"
			if root.get_texture().get_image().save_jpg(file,.97)!=OK:errors+=1
	if tested!=54 or yard.gates.size()!=(54 if v6 else 62):errors+=1
	print("A12 ",tested," open, blocked ",blocked.size()," ",blocked)
	world.queue_free()
	await process_frame
	quit(1 if errors or not blocked.is_empty() else 0)
