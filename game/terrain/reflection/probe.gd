extends SceneTree
## Run with a separate profile and the headless renderer.
func _initialize():
	run.call_deferred()

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var check=world.get_node("WaterReflection")
	var quality=root.get_node("Quality")
	quality.level.water=2
	assert((world.cam.cull_mask&16384)==0)
	assert((world.cam.cull_mask&1)==1)
	var probes:=0
	var misses:=0
	var slope:=Vector3(10,-4,11).normalized()
	for target in check.berths:
		var p:Vector3=check.surface(target-15.*slope,slope)
		if absf(p.y-target.y)>.12:
			print("MISS ",target," picked ",p)
			misses+=1
		probes+=1
	print("PLANES ",probes-misses," / ",probes)
	assert(misses==0 and probes>0)
	for aim in [Vector3(7938.752,64.81046,7069.377),Vector3(23345.021,6.31456,13080.505),
		Vector3(22187.697,183.94739,6637.461),Vector3(9625.024,102.445595,9588.449)]:
		var closest:=INF
		for vessel:Vector3 in check.berths:
			closest=minf(closest,aim.distance_to(vessel))
		var eye:Vector3=aim+Vector3(3.,2.,3.)
		var sample:Vector3=check.surface(eye,eye.direction_to(aim))
		print('POND ',aim,' sample ',sample,' nearest vessel ',closest)
		assert(closest>168. and absf(sample.y-aim.y)<.12)
	var shots:=[Vector3(16609.43,0.,5451.73),Vector3(5631.82,73.24,5485.12),
		Vector3(11135.,0.,10234.),Vector3(23483.1,0.,12880.2)]
	for aim in shots:
		var eye:Vector3=aim+Vector3(14.,5.,9.)
		world.cam.look_at_from_position(eye,aim)
		world.update_lod(true)
		for j in 74:
			await process_frame
		assert(check.active)
		assert(check.mirror.cull_mask==16384)
		assert(check.mirror.get_viewport()!=world.cam.get_viewport())
		assert(absf(check.mirror.global_position.y+eye.y-2.*aim.y)<.025)
		assert(check.env.tonemap_mode==Environment.TONE_MAPPER_LINEAR)
		assert(check.view.size==Vector2i((root.get_visible_rect().size*.5).round()))
		var groups:={}
		for node in check.shore.held.values():
			var key="roof" if node.material_override==check.shore.walls else ("tree" if node is MultiMeshInstance3D else ("street" if node.material_override==check.shore.wood else "shore"))
			groups[key]=groups.get(key,0)+1
			assert(node.layers==16384)
			assert(node.material_override!=world.mats[1] and node.material_override!=world.mats[2])
		print("WATER ",aim," target ",check.anchor," mirror ",check.mirror.global_position," groups ",groups)
	quality.level.water=0
	await process_frame
	await process_frame
	assert(not check.active and check.shore.held.is_empty())
	assert(check.view.render_target_update_mode==SubViewport.UPDATE_DISABLED)
	print("OFF ",check.active," held ",check.shore.held.size()," update ",check.view.render_target_update_mode)
	world.queue_free()
	await process_frame
	quit()
