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
		for cycle in 2:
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
			checkroom(h,k,id,cycle)
			if cycle==0:
				await snap(id,"day")
				var alt=aim+front*1.75+front.cross(Vector3.UP)*.65+Vector3.UP*.6
				place(t,alt,aim)
				await snap(id,"angle")
				if data[5]!=row:
					var old=data[5]
					var target=Vector3(old[1],old[2]+.68,old[3])
					place(t,target+Basis(Vector3.UP,deg_to_rad(old[4])).z*1.95+Vector3.UP*.57,target)
					await snap(id,"original")
			else:
				w.sky.hour=20.
				place(t,eye,aim)
				await wait_frames(10)
				await snap(id,"night")
			walk.leave()
			var far=eye+Vector3(65,58,55)
			place(t,far,aim)
			await wait_frames(6)
			print("UNLOAD ",id," ",cycle," ",current(k,id)==null," ",not is_instance_valid(h))
	w.queue_free()
	await process_frame
	quit()
