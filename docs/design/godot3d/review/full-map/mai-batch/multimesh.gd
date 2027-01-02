extends SceneTree
func _initialize():run.call_deferred()
func run():
	var args=OS.get_cmdline_user_args()
	if args.size()>0 and args[0]!="-" and not ProjectSettings.load_resource_pack(args[0],true):quit(2);return
	print("BACKEND ",RenderingServer.get_video_adapter_name())
	var gate_count=int(args[1]) if args.size()>1 else 54
	var scene=load("res://整平/麦丘村/整平.tscn")
	if not scene:quit(2);return
	var cam=Camera3D.new()
	root.add_child(cam)
	cam.look_at_from_position(Vector3(7405,78,8583),Vector3(7406,71,8595))
	var issues=0
	for iteration in 2:
		var y=scene.instantiate()
		root.add_child(y)
		for j in 6:await process_frame
		var pairs=0
		var count=0
		var identical=0
		var expected=0
		var actual=0
		for far in y.get_children():
			if not far is MultiMeshInstance3D or far.visibility_range_begin!=y.树篱近看:continue
			var near_node=y.get_child(far.get_index()-1)
			if not near_node is MultiMeshInstance3D:issues+=1;continue
			var far_mm=far.multimesh
			var near_mm=near_node.multimesh
			pairs+=1
			count+=far_mm.instance_count
			var a=near_mm.buffer
			var b=far_mm.buffer
			expected+=16*near_mm.instance_count
			actual+=b.size()
			if far_mm.instance_count==near_mm.instance_count and a.size()==near_mm.instance_count*16 and a==b and near_node.position==far.position:
				identical+=1
			else:issues+=1
		print("PAIR ",iteration," gates ",y.gates.size()," groups ",pairs," instances ",count," matched ",identical," floats ",actual," expected ",expected)
		if pairs!=134 or y.gates.size()!=gate_count:issues+=1
		y.queue_free()
		for j in 5:await process_frame
	quit(0 if not issues else 1)
