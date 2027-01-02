extends SceneTree
# Full candidate only. No replacement gate nodes and no direct set_open.
var world
var walk
var yard
var dst
var fails=[]
func _initialize():run.call_deferred()
func fail(id,why):
	fails.append([id,why])
	print("FAIL ",id," ",why)
func input_k(echo=false,pressed=true,shift=false):
	var e=InputEventKey.new()
	e.keycode=KEY_K
	e.pressed=pressed
	e.echo=echo
	e.shift_pressed=shift
	root.push_input(e)
func ready_at(at):
	if walk.enabled:walk.leave()
	world.cam.position=at+Vector3.UP*walk.EYE
	world.update_lod(true)
	var stable=0
	var places=world.get_node("places")
	for i in 850:
		await process_frame
		world.update_lod()
		var done=true
		for key in places.wanted:
			if not places.active.has(key):done=false;break
		stable=stable+1 if done else 0
		if stable>=18:break
	if stable<18:fail(at,"stream timeout");return false
	walk.enter(at+Vector3.UP*walk.EYE)
	for i in 26:
		await physics_frame
		walk.move(1./60,Vector3.ZERO)
	walk.refresh()
	await physics_frame
	walk.foot=at
	walk.foot.y=walk.ground(at)
	return true
func across(id,at,axis,side,span,expect):
	var start=at-axis*side*span
	var count=roundi(2*span/.04)
	walk.foot=start
	walk.foot.y=walk.ground(start)
	var hi=0.
	var accepted=0
	var denied=""
	for j in range(1,count+1):
		var step=start+axis*side*.04*j-walk.foot
		step.y=0.
		var before=walk.foot.y
		if not walk.advance(step):
			var point=walk.foot+step
			point.y=walk.ground(point)
			denied="height" if absf(point.y-before)>walk.STEP+.002 else "body"
			print("STOP ",id," ",side," ",j," ",point," ",denied)
			break
		accepted+=1
		hi=maxf(hi,absf(walk.foot.y-before))
	var ok=(accepted==count) if expect else (denied=="body")
	print("ROUTE ",id," ",side," ",expect," ",accepted,"/",count," ",hi," ",denied)
	if not ok:fail(id,"crossing error, inspect STOP")
func probe_one(id):
	var gate=yard.gates[id]
	var axis=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
	var start=gate.at-axis*.68
	if not await ready_at(start):return
	var automatic=id in [20,21]
	if not automatic:
		if yard.is_open(id) or yard.near_gate(walk.foot)!=id:
			fail(id,"starting state");return
		for side in [1,-1]:across(id,gate.at,axis,side,.68,false)
		walk.foot=start
		walk.foot.y=walk.ground(start)
		input_k()
		input_k(true)
		input_k(false,false)
	else:
		await create_timer(1.35).timeout
		input_k()
		input_k(false,false)
	await create_timer(1.05).timeout
	await physics_frame
	if not yard.is_open(id):fail(id,"open state")
	for leaf in gate.leaves:
		var expected=leaf[1]*Basis(Vector3.UP,leaf[2])
		if not leaf[0].basis.is_equal_approx(expected):fail(id,"hinge angle")
	for side in [1,-1]:across(id,gate.at,axis,side,.68,true)
	if id in [59,63]:
		traces(id,gate,axis)
		if id==59:
			for side in [1,-1]:
				for offset in [-.30,0.,.30]:
					across(id,gate.at+axis*.8+axis.cross(Vector3.UP)*offset,axis,side,1.48,true)
	if not automatic:
		walk.foot=start
		walk.foot.y=walk.ground(start)
		input_k()
		input_k(false,false)
		await create_timer(1.05).timeout
		await physics_frame
		if yard.is_open(id):fail(id,"closing state")
		for leaf in gate.leaves:
			if not leaf[0].basis.is_equal_approx(leaf[1]):fail(id,"closed angle")
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	var old=Vector3(7224.99,61.16,8531.83)
	var axis=Vector3(-.143485,0,.989653)
	if not await ready_at(old-axis*.68):quit(2);return
	for n in world.find_children("*","Node3D",true,false):
		if n.has_method("near_gate") and n.has_method("is_open") and n.get("gates")!=null:
			if n.gates.size()==53:yard=n;break
	if yard==null:push_error("missing 53-gate mount");quit(2);return
	var plan=JSON.parse_string(FileAccess.get_file_as_string(dst+"/expected.json"))
	if yard.gates.size()!=plan.size() or yard.gates.has(42):quit(2);return
	for r in plan:
		var id=int(r[0])
		if not yard.gates.has(id) or yard.gates[id].leaves.size()!=r[1]:
			fail(id,"leaf count");quit(2);return
	for side in [1,-1]:across(42,old,axis,side,.68,false)
	for r in plan:await probe_one(int(r[0]))
	var test=yard.gates[0]
	if await ready_at(test.at+Vector3(.5,0,0)):
		print("MODIFIER nearest ",yard.near_gate(walk.foot)," before ",yard.is_open(0))
		input_k(false,true,true)
		input_k(false,false,true)
		print("MODIFIER after ",yard.is_open(0))
		if yard.is_open(0):fail(0,"shift+K activated gate")
	print("FINAL failures ",fails)
	walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit(0 if fails.is_empty() else 1)
func traces(id,gate,dir):
	var side=dir.cross(Vector3.UP)
	var space=world.get_world_3d().direct_space_state
	var f=FileAccess.open(dst+"/"+str(id)+".jsonl",FileAccess.WRITE)
	for u in [-.3,0.,.3]:
		for k in range(-32,56):
			var v=gate.at+dir*(k*.04)+side*u
			var ray=PhysicsRayQueryParameters3D.create(v+Vector3.UP*1.5,v-Vector3.UP*1.5,9)
			ray.hit_back_faces=true
			var all=[]
			var excluded:Array[RID]=[]
			for i in 16:
				ray.exclude=excluded
				var h=space.intersect_ray(ray)
				if not h:break
				all.append([names(h),h.position.y,h.normal.y])
				excluded.append(h.rid)
			f.store_line(JSON.stringify([u,k,v.x,v.z,all]))
	f.close()
func names(h):
	if h.is_empty():return "none"
	return str(h.collider.get_path())+"#"+str(h.get("face_index",-1))
