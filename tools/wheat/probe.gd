extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var args=OS.get_cmdline_user_args()
	var village=load(args[0] if args.size() else "res://wheat/village.tscn").instantiate()
	root.add_child(village)
	await physics_frame
	await physics_frame
	var failures=[]
	var tested=0
	for key in village.homes:
		var root_node=village.homes[key]
		var a=village.info.anchors[key]
		var start=root_node.transform
		var before={}
		for child in root_node.get_children():
			before[child]=child.global_transform
		if before.is_empty():failures.append(key)
		var destination=start.origin+Vector3(33.,12.,-5.)
		village.place(int(key),destination,a[5]+.75)
		for child in before:
			var wanted=destination+Basis(Vector3.UP,-.75)*(before[child].origin-start.origin)
			if child.global_position.distance_to(wanted)>.002:failures.append(key)
			tested+=1
		village.place(int(key),start.origin,a[5])
		if not start.is_equal_approx(root_node.transform):failures.append(key)
	if village.homes.size()!=village.info.anchors.size() or village.sky.lights.size()!=village.info.lights.size():failures.append("inventory")
	for key in ["Night","Main"]:
		village.frame(key)
		var lit=key=="Night"
		if village.sky.lights[0][0].visible!=lit:failures.append(key)
		if (village.mats["Windows"].get_shader_parameter("glow")>0.)!=lit:failures.append(key)
	print(village.info.place, " ",village.homes.size()," buildings, ",tested," children, failures ",failures)
	quit(0 if failures.is_empty() else 1)
