extends SceneTree
## Use only with --headless, on the complete world scene.
var world
var places

func _initialize():
	run.call_deferred()

func survey(route:Array, title:String):
	var foot=world.walk
	foot.enter(route[0]+Vector3.UP*foot.EYE)
	for i in 110:await process_frame
	foot.refresh()
	for i in 2:await physics_frame
	var start:Vector3=route[0]
	var launch=PhysicsRayQueryParameters3D.create(start+Vector3.UP*.18,start-Vector3.UP*.17,1|8)
	var hit=world.get_world_3d().direct_space_state.intersect_ray(launch)
	if hit.is_empty() or foot.barrier(hit.position):
		print("FAIL spawn ",title)
		return false
	foot.foot=hit.position
	var reverse=route.duplicate()
	reverse.reverse()
	route.append_array(reverse.slice(1))
	var error=0.
	var length=0.
	var steps=0
	for i in range(1,route.size()):
		var part:float=route[i].distance_to(route[i-1])
		var n:=ceili(part/.118)
		for j in range(1,n+1):
			var goal:Vector3=route[i-1].lerp(route[i],float(j)/n)
			var step:Vector3=goal-foot.foot
			step.y=0.
			if not foot.advance(step):
				print("FAIL ",title," index ",i," at ",foot.foot," target ",goal," floor ",foot.ground(goal)," blocked ",foot.barrier(goal))
				foot.leave()
				return false
			error=maxf(error,absf(foot.foot.y-goal.y))
			length+=step.length()
			steps+=1
			if steps%24==0:
				world.cam.global_position=foot.foot+Vector3.UP*foot.EYE
				foot.refresh()
				await physics_frame
	print("PASS ",title," steps ",steps," length ",length," maximum height error ",error)
	foot.leave()
	return true

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	places=world.get_node("places")
	var bridge=[Vector3(25681.6,20.,12055.),Vector3(25684.4,20.,12036.1),Vector3(25685.,20.,12027.4),Vector3(25685.2,20.,12024.6),Vector3(25684.8,20.,12020.9)]
	var a=await survey(bridge,"south")
	print("MOAT ",world.get_meta("moat_cells",[]))
	assert(world.get_meta("moat_cells",[]).size()==7)
	for i in range(1,14):
		assert(world.has_node("Spillway%d"%i))
	var source=FileAccess.open("res://terrain/places/moat48.bin",FileAccess.READ)
	var layout=JSON.parse_string(places.block(source).get_string_from_utf8())
	var patched=0
	var stream=FileAccess.open("res://town/crane/yards00.bin",FileAccess.READ)
	for key in layout.adjust:
		stream.seek(int(key))
		var old=places.block(stream)
		var fresh=[old.duplicate()]
		load("res://terrain/places/moat48.gd").notch(int(key),fresh)
		for idx in layout.adjust[key][1]:
			var slot=int(idx)*12+4
			assert(absf(old.decode_float(slot)-fresh[0].decode_float(slot)-.384)<.00001)
			patched+=1
	print("STONE adjusted ",patched," vertices in ",layout.adjust.size()," sections")
	var path=[]
	for p in JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("MOAT_TEST")+"/鹿鸣原/鹿影塔/鹿影塔.json"))["坡"]["中线"]:path.append(Vector3(p[0],p[2],p[1]))
	# Leave the outer rail in place and take the opening at 85 degrees.
	path.resize(path.size()-1)
	path.append(Vector3(26320.26,59.443,9238.95))
	var b=await survey(path,"deer")
	var lights
	for node in places.stoops.active["antler"].get_children():
		if node.has_method("update_lamps"):lights=node
	assert(lights and lights.points.size()==90)
	var hits:=0
	for at in lights.points:
		lights.update_lamps(at,23.)
		var closest=lights.pool[0]
		if closest.visible and closest.global_position.distance_to(at)<.01 and closest.global_basis.z.y>.99:hits+=1
	print("LIGHTS ",hits," / ",lights.points.size()," pool ",lights.pool.size())
	lights.update_lamps(path[-1],12.)
	for spot in lights.pool:assert(not spot.visible)
	assert(hits==90)
	world.cam.global_position=bridge[0]+Vector3.UP*2.
	world.update_lod(true)
	for i in 8:await process_frame
	assert(not is_instance_valid(lights))
	print("UNLOADED antler lamps")
	world.queue_free()
	await process_frame
	quit(0 if a and b else 1)
