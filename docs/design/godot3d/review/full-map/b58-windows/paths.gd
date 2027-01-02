extends SceneTree
var w
var rooms
var dst
var mode
var cases
func _initialize():run.call_deferred()
func wait_frames(n):
	for i in n:await process_frame
func place(t,at,aim):
	w.cam.look_at_from_position(t*at,t*aim)
	w.update_lod(true)
	w.atmosphere(1.)
func snap(id,view):
	await wait_frames(6)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(dst+"/"+id+"_"+view+".jpg",.96)
func current(k,id):
	if not rooms.active.has(k):return null
	var local=rooms.active[k]
	return local.occupants.get(id)
func chair(h,chair_row):
	var pt=Vector3(chair_row[1],chair_row[2],chair_row[3])
	var yaw=deg_to_rad(chair_row[4]) if chair_row.size()>5 else chair_row[4]
	var bodies=[]
	for b in h.find_children("*","StaticBody3D",true,false):
		if b.collision_layer!=16:continue
		var pose=h.global_transform.affine_inverse()*b.global_transform
		if pose.origin.distance_to(pt)>.012:continue
		var diff=pose.basis.z.normalized().angle_to(Basis(Vector3.UP,yaw).z)
		var hit=false
		if b.get_child_count()>0 and b.get_child(0) is CollisionShape3D:
			var query=PhysicsPointQueryParameters3D.new()
			query.position=b.get_child(0).global_position
			query.collision_mask=16
			for match_hit in w.get_world_3d().direct_space_state.intersect_point(query):
				if match_hit.collider==b:hit=true
		bodies.append([diff,hit])
	return bodies
func checkroom(h,k,id,passnum):
	var local=rooms.active[k]
	var dec=local.decor
	var plan=dec.manifest.plans[id]
	var tv=plan.items.filter(func(a):return "电视" in a[0])
	var key=cases[id][2 if mode=="after" else 5][0]
	var expected=dec.models.get(key,[])
	var meshes=[]
	var group=h.get_node("ParkRoad")
	for node in group.find_children("*","MultiMeshInstance3D",true,false):
		if node.multimesh.mesh in expected:meshes.append(node.multimesh.instance_count)
	var turns=[]
	for row in cases[id][4]:turns.append(chair(h,row))
	print("ROOM ",id," ",passnum," TV ",tv.map(func(a):return a[0])," parts ",meshes.size(),"/",expected.size()," unique ",not meshes.is_empty() and meshes.all(func(v):return v==1)," chairs ",turns," lights ",plan.lights.size()," near ",group.has_node("Near"))
func drive(start,finish):
	var walk=w.walk
	walk.foot=start
	walk.foot.y=walk.ground(start)
	var delta=finish-start
	var n=ceili(delta.length()/.04)
	for j in n+1:
		var pt=start+delta*j/n
		pt.y=walk.foot.y
		var support=w.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(pt+Vector3.UP*.295,pt-Vector3.UP*.62,9))
		if support.is_empty() or absf(support.normal.y)<=.48:return "no_floor_"+str(j)
		if not walk.advance(pt-walk.foot):return "stop_"+str(j)
	return "pass"
func inspect(h,k,id,eye,aim):
	var walk=w.walk
	var t=h.global_transform
	var local=rooms.active[k]
	var floor_y=3.2 if id=="17607" else 0.
	var data=cases[id]
	var area=data[3]
	var rect=Rect2(area[0],-area[3],area[2]-area[0],area[3]-area[1])
	var count=0
	for leaf in local.hinges[id]:
		var pin=leaf.get_parent()
		var pivot=pin.to_global(Vector3(.47,0,0))
		var pt=h.to_local(pivot)
		if absf(pt.y-floor_y)>.18 or not rect.grow(.36).has_point(Vector2(pt.x,pt.z)):continue
		var axis=pin.global_basis.z.normalized()
		var start=pivot-axis*.45
		var end=pivot+axis*.45
		walk.foot=start
		w.cam.position=start+Vector3.UP*walk.EYE
		for j in 9:
			walk.move(.05,Vector3.ZERO)
			await physics_frame
		w.cam.position=start+Vector3.UP*walk.EYE
		for j in 150:
			await process_frame
			if leaf.get_meta("swing")>.98:break
		print("DOOR ",id," ",pt," swing=",leaf.get_meta("swing")," ",drive(start,end)," ",drive(end,start))
		count+=1
	print("HINGES ",id," ",count)
	for row in data[4]:
		var c=t*Vector3(row[1],row[2],row[3])
		walk.foot=c+Vector3.RIGHT
		w.cam.position=walk.foot+Vector3.UP*walk.EYE
		for j in 8:
			walk.move(.05,Vector3.ZERO)
			await physics_frame
		var free=0
		var pos=Vector3.ZERO
		for i in 16:
			var axis=Vector3.RIGHT.rotated(Vector3.UP,i*PI/8.)
			if drive(c+axis*1.16,c+axis*.83)=="pass":
				free+=1
				pos=c+axis*1.16
		print("CHAIR ",id," ",row[0]," approaches ",free,"/16")
		if free>0:
			w.cam.look_at_from_position(pos+Vector3.UP*1.34,c+Vector3.UP*.51)
			await snap(id,"seat"+str(data[4].find(row)))
	var row=data[2]
	var front=Basis(Vector3.UP,deg_to_rad(row[4])).z
	var center=t*Vector3(row[1],floor_y,row[3])
	var axis=t.basis*front
	walk.foot=center+axis
	w.cam.position=walk.foot+Vector3.UP*walk.EYE
	for j in 8:
		walk.move(.05,Vector3.ZERO)
		await physics_frame
	print("TVWALK ",id," ",drive(center+axis*1.15,center+axis*.64)," ",drive(center+axis*.64,center+axis*1.15))
	if id=="11738":
		for mesh in h.find_children("*","MeshInstance3D",true,false):
			var box=(h.global_transform.affine_inverse()*mesh.global_transform)*mesh.get_aabb()
			if box.end.y>1.28 and box.position.y<2.25 and box.end.z>-.7 and box.position.z<-.3 and box.position.x<-.4 and box.end.x> -1.7:print("CLOCK ",box)
		var meshes=local.decor.models.get(row[0],[])
		for mesh in meshes:
			print("SCREEN ",Transform3D(Basis(Vector3.UP,deg_to_rad(row[4])),Vector3(row[1],row[2],row[3]))*mesh.get_aabb())
	if id=="456" and mode=="after":
		var group=h.get_node("ParkRoad")
		var detail=group.get_node("Near")
		var plan=local.decor.manifest.plans[id]
		var tv=plan.items.filter(func(a):return "电视" in a[0])[0]
		var key=tv[0]
		place(t,eye,aim)
		for state in 7:
			tv[0]=key.split("#")[0]+"#screen_"+str(state)
			detail.free()
			detail=Node3D.new()
			detail.name="Near"
			group.add_child(detail)
			local.decor._items(detail,plan,true)
			await snap(id,"test"+str(state))
		tv[0]=key
func run():
	var args=OS.get_cmdline_user_args()
	mode=args[1]
	dst=args[0]+"/"+mode
	DirAccess.make_dir_recursive_absolute(dst)
	cases=JSON.parse_string(FileAccess.get_file_as_string(args[0]+"/cases.json"))
	if mode=="after" and not ProjectSettings.load_resource_pack(args[0]+"/after.zip",true):quit(2);return
	w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.rate=0.
	w.sky.hour=14.
	rooms=w.get_node("rooms")
	var walk=w.walk
	print("SIZE ",root.size)
	for id in cases:
		if args.size()>2 and not id in args.slice(2):continue
		var data=cases[id]
		var k=data[0]
		var a=data[1]
		var ax=Vector3(a[3],0,a[4]).normalized()
		var t=Transform3D(Basis(ax,Vector3.UP,ax.cross(Vector3.UP)),Vector3(a[0],a[1],a[2]))
		var row=data[2]
		var front=Basis(Vector3.UP,deg_to_rad(row[4])).z
		var aim=Vector3(row[1],row[2]+(.36 if row[0].begins_with("墙") else .82),row[3])
		var eye=aim+front*2.05+Vector3.UP*.48
		w.sky.hour=14.
		print("START ",id," ",t.origin)
		if data[3]==null:continue
		for cycle in 1:
			place(t,eye,aim)
			for j in 240:
				await process_frame
				if current(k,id)!=null:break
			var h=current(k,id)
			if h==null:
				print("MISSING ",id)
				break
			t=h.global_transform
			walk.enter(t*eye)
			walk.spawn_retry=0.
			w.cam.fov=67.
			place(t,eye,aim)
			await wait_frames(14)
			for j in 8:
				walk.move(.05,Vector3.ZERO)
				await physics_frame
			place(t,eye,aim)
			await wait_frames(6)
			await inspect(h,k,id,eye,aim)
			walk.leave()
	w.queue_free()
	await process_frame
	quit()
