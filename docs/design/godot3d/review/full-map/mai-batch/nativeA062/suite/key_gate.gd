extends "v7.gd"
func send_k(mask,down=true,repeat=false):
	var e=InputEventKey.new()
	e.keycode=KEY_K
	e.pressed=down
	e.echo=repeat
	e.shift_pressed=bool(mask&1)
	e.ctrl_pressed=bool(mask&2)
	e.alt_pressed=bool(mask&4)
	e.meta_pressed=bool(mask&8)
	root.push_input(e)
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	if not await ready_at(Vector3(7224.99,61.16,8531.83)):quit(2);return
	for n in world.find_children("*","Node3D",true,false):
		if n.has_method("near_gate") and n.has_method("is_open") and n.get("gates")!=null and n.gates.size()==53:yard=n;break
	if yard==null:quit(2);return
	var gate=yard.gates[0]
	var axis=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
	if not await ready_at(gate.at-axis*.68):quit(2);return
	print("GATE ",gate.at," foot ",walk.foot," near ",yard.near_gate(walk.foot))
	if yard.near_gate(walk.foot)!=0 or yard.is_open(0):quit(2);return
	for j in 16:
		var mask=(j+1)%16
		var before=yard.is_open(0)
		send_k(mask)
		await process_frame
		var after=yard.is_open(0)
		send_k(mask,true,true)
		await process_frame
		var held=yard.is_open(0)
		send_k(mask,false)
		await process_frame
		var end=yard.is_open(0)
		print("KEY ",mask," ",before," ",after," ",held," ",end)
		if (before!=after)!=(mask==0) or after!=held or held!=end:fail(mask,"incorrect response")
		if before!=end:await create_timer(1.1).timeout
	send_k(0)
	send_k(0,false)
	await create_timer(1.1).timeout
	if yard.is_open(0):fail(0,"not closed")
	for leaf in gate.leaves:
		if not leaf[0].basis.is_equal_approx(leaf[1]):fail(0,"hinge not closed")
	print("FINAL K failures ",fails.size())
	walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	quit(0 if fails.is_empty() else 1)
