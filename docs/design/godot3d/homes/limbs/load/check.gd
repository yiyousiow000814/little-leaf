extends SceneTree
const B2:=Vector3(2724.,706.,4109.)
const G10:=Vector3(3421.,644.,3799.)
var world
var tree

func _initialize():
	run.call_deferred()

func verify(preset:String,point:Vector3,hour:float):
	world.cam.global_position=point
	root.get_node("Quality").use_preset(preset,false)
	tree.focus(point)
	var b=tree.boughs
	world.sky.hour=hour
	world.sky.advance(0.)
	var frames:=0
	var peak:=0
	while frames<650:
		await process_frame
		frames+=1
		peak=maxi(peak,b.last_installed)
		assert(peak<=2 and b.visible!=tree.lod.fallback[0].visible)
		assert(tree.village.detailed==b.visible)
		if b.visible and b.remaining==0 and frames>=2:break
	assert(frames<650)
	assert(b.visible and b.pieces.size()==231)
	assert(b.find_children("*","CollisionObject3D",true,false).is_empty())
	assert(b.mats.size()==8)
	for m in b.mats.values():
		assert(m in world.sky.receivers)
		assert(is_equal_approx(m.get_shader_parameter("daylight"),world.sky.day))
		assert(is_equal_approx(m.get_shader_parameter("dusk"),world.sky.dusk))
	for key in ["ElderBough","ElderSpray","ElderFoliage"]:
		assert(b.mats[key].get_shader_parameter("bark_map" if key=="ElderBough" else "spray_map")!=null)
	var counts:=[0,0,0]
	var triangles:=0
	var instances:=0
	for p in b.pieces:
		assert(p.made.size()==1 and p.made[p.now].is_visible_in_tree())
		counts[p.now]+=1
		triangles+=int(p.b["三角"][p.now])
		for n in p.made[p.now].get_children():
			if n is MultiMeshInstance3D:
				var drawn:int=n.multimesh.visible_instance_count
				if n.visible:instances+=drawn if drawn>=0 else n.multimesh.instance_count
	print("VIEW ",point," ",preset," hour=",hour," switch=",b.thresholds," frames=",frames," peak=",peak," pages=",counts," static_triangles=",triangles," leaf_instances=",instances," daylight=",world.sky.day)

func run():
	world=load("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	tree=world.get_node("elder")
	await verify("high",B2,13.)
	await verify("low",B2,18.)
	await verify("medium",G10,21.)
	await verify("best",G10,7.)
	var refs=tree.boughs.mats.values()
	for distance in [6500.,21500.]:
		world.cam.global_position=Vector3(distance+2970.,840.,3870.)
		tree.focus(world.cam.global_position)
		if tree.boughs:assert(not tree.boughs.visible)
		for j in 3:await process_frame
		if distance<7000.:
			assert(not tree.boughs.loaded and tree.boughs.pieces.is_empty())
			assert(tree.lod.fallback[0].visible)
		else:
			assert(tree.boughs==null)
			for mat in refs:assert(not world.sky.receivers.has(mat))
	print("RELEASE pages=0 registered_materials=0")
	await verify("high",G10,12.)
	world.queue_free()
	for i in 6:await process_frame
	print("LOAD_OK")
	quit()
