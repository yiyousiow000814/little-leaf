extends SceneTree
var w
var dst
var mode
var kit
var folder
var args
func _initialize():run.call_deferred()
func waitn(n):
	for i in n:await process_frame
func prepare():
	args=OS.get_cmdline_user_args()
	folder=args[0]
	mode=args[1]
	kit=args[2]
	dst=folder+"/"+mode+"-"+kit
	DirAccess.make_dir_recursive_absolute(dst)
	if mode not in ["stock","joint"]:quit(2);return
	seed(765)
	w=load("res://terrain/world.tscn").instantiate()
	root.add_child(w)
	w.set_process(false)
	w.manual=true
	w.cam.near=.045
	w.cam.fov=65
	w.sky.rate=0.
	w.sky.hour=14.
	w.sky.rain=0.
	w.sky.target_rain=0.
func view(a,b,h=14.):
	w.cam.look_at_from_position(a,b)
	w.sky.hour=h
	w.update_lod(true)
	w.sky.advance(0.)
	var p=w.get_node("places")
	var stable=0
	for i in 450:
		await process_frame
		w.update_lod()
		w.atmosphere(1.)
		if i%12==0:p.focus(w.cam.position)
		var ready=true
		for key in p.wanted:
			if not p.active.has(key):ready=false;break
		if ready:stable+=1
		else:stable=0
		if stable>=10:break
	if stable<10:print("TIMEOUT ",a)
func snap(id):
	await waitn(5)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(dst+"/"+id+".jpg",.96)
func end():
	w.queue_free()
	await waitn(5)
	quit()
var node
func sample():
	await waitn(30)
	var last=Time.get_ticks_usec()
	var rows=[]
	for i in 160:
		w.update_lod()
		w.atmosphere(1.)
		await RenderingServer.frame_post_draw
		var now=Time.get_ticks_usec()
		rows.append((now-last)/1000.)
		last=now
	var f=FileAccess.open(dst+"/frames.json",FileAccess.WRITE)
	f.store_string(JSON.stringify(rows))
	f.close()
	print("CHECK BENCH ",RenderingServer.get_video_adapter_name()," ",root.size," ",root.get_node("Quality").preset()," fps ",160000./rows.reduce(func(a,b):return a+b))
func shot(key,offset,aim,h=14.):
	await view(node.to_global(offset),node.to_global(aim),h)
	await snap(key)
	if mode!="stock": print("CHECK ",key," tier ",node.tier," lamps ",node.lamps," bodies ",node.find_children("*","AnimatableBody3D",true,false).size()," shapes ",node.find_children("*","CollisionShape3D",true,false).size())
func seek(reg):
	for n in w.find_children("*","Node3D",true,false):
		if n.get_meta("fleet_model","")!="car_"+kit:continue
		if n.global_position.distance_to(reg)<.25:return n
	return null
func anim(d,tgt):
	for i in 270:
		await physics_frame
		d.tick(1./60,Vector3.ZERO,false)
		if d.phase==tgt:return true
	return false
func run():
	prepare()
	var sites=[Vector3(25794.,30.689,6592.4),Vector3(24557.35,28.31133,6492.05),Vector3(24610.46,27.709,6516.33)] if kit=="feng" else [Vector3(26292.91,22.409,12540.3),Vector3(26303.33,22.589,12522.39),Vector3(26283.52,22.159,12574.63),Vector3(26256.18,21.359,12530.45),Vector3(26331.38,23.649,12531.41)]
	var successful=0
	for center in sites:
		await view(center+Vector3(3,2,-4),center+Vector3.UP,20.)
		node=seek(center)
		if not node:print("FAIL missing ",center);continue
		var key=str(node.registration)
		if mode=="joint" and key in ["3100","8984"]:
			await shot("day",Vector3(3.7,2.05,-4.4),Vector3(0,.84,0))
			node.visible=false
			await snap("hidden")
			node.visible=true
			await snap("restored")
			print("TRIGGER ",key," ",node.global_transform)
			var from=node.global_position+Vector3.UP*.76
			var near=RenderingServer.instances_cull_aabb(AABB(from-Vector3(1.7,1.04,2.5),Vector3(3.4,2.08,5)),w.get_world_3d().scenario)
			for id in near:
				var obj=instance_from_id(id)
				if obj is MeshInstance3D and not node.is_ancestor_of(obj) and obj.is_visible_in_tree():
					var bounds=obj.global_transform*obj.get_aabb()
					if bounds.intersects(AABB(from-Vector3(.85,.56,1.5),Vector3(1.7,1.12,3))):print("OVERLAP ",obj.get_path()," ",bounds)
			await view(center+Vector3(3,2,-4),center+Vector3.UP,20.)
		var d=w.driver
		w.walk.enter(d.stand(node)+Vector3.UP*w.walk.EYE)
		for i in 32:
			await physics_frame
			w.walk.move(1./60,Vector3.ZERO)
		if d.nearby()!=node:print("FAIL access ",key);w.walk.leave();continue
		d.action()
		if not d.active():
			var foot=d.stand(node)
			foot.y=w.walk.ground(foot)
			print("DENIED ",key," barrier=",w.walk.barrier(foot)," delta=",foot.y-node.global_position.y," stand=",foot)
			var probe=d.probe
			var saved_size=probe.shape.size
			var dims=d.SIZES[node.origin_kit]
			probe.shape.size=Vector3(dims.w,dims.y-.28,1.24)
			var hinge=node.assembler.v3(node.kit["数"]["件"]["门_右"]["轴心"])
			probe.transform=node.global_transform.translated_local(Vector3((dims.x+dims.w)*.5,.14+dims.y*.5,hinge.z+.55))
			for hit in w.get_world_3d().direct_space_state.intersect_shape(probe,5):
				print("SWEEP ",key," ",hit.collider.get_path()," shape ",hit.shape)
			probe.shape.size=saved_size
			await shot(key+"_denied",Vector3(3.9,3.9,1.4),Vector3(0,.45,.3),20.)
			w.walk.leave();continue
		for i in 25:
			await physics_frame
			d.tick(1./60,Vector3.ZERO,false)
		await snap(key+"_entry")
		if not await anim(d,3):print("FAIL board ",key);break
		await snap(key+"_start")
		var start=node.global_position
		for i in 61:
			await physics_frame
			d.tick(1./60,Vector3.FORWARD,false)
		for i in 30:
			await physics_frame
			d.tick(1./60,Vector3.ZERO,true)
		await snap(key+"_moved")
		print("CHECK NIGHT ",key," moved ",start.distance_to(node.global_position)," tier ",node.tier," lamps ",node.lamps," eye ",w.cam.position)
		await shot(key+"_front",Vector3(2.4,1.44,-4.5),Vector3(0,.65,0),20.)
		d.action()
		for i in 25:
			await physics_frame
			d.tick(1./60,Vector3.ZERO,false)
		await shot(key+"_dash",Vector3(.31,1.25,.48),Vector3(.16,.96,-.65),20.)
		if not await anim(d,0):print("FAIL alight ",key);break
		w.walk.leave()
		var old=-1
		var misses=0
		for i in 121:
			var dist=4.+(60.-absf(i-60.))*.75
			var aim=node.global_position+Vector3.UP*.8
			w.cam.look_at_from_position(aim+Vector3(.38,.27,-.885).normalized()*dist,aim)
			await process_frame
			await RenderingServer.frame_post_draw
			var v=node.kit["材质"][0].get_shader_parameter("lamps")
			if not v or v.x<.95:misses+=1
			if old!=node.tier:
				old=node.tier
				print("CHECK TIER ",key," ",i," ",dist," ",old," ",v)
				root.get_texture().get_image().save_jpg(dst+"/"+key+"_range_"+str(i)+".jpg",.95)
		print("RESULT LAMP ",key," misses ",misses," /121")
		successful+=1
		if successful>=3:break
	await end()
