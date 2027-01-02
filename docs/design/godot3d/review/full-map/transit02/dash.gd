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
	if mode!="stock" and not ProjectSettings.load_resource_pack(folder+"/"+kit+".zip",true):quit(2);return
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
	var center=Vector3(11091.5,1.547,10217.9)
	await view(center+Vector3(3,2,-4),center+Vector3.UP,20.)
	node=seek(center)
	if not node:print("FAIL missing");await end();return
	var d=w.driver
	var pt=d.stand(node)
	w.walk.enter(pt+Vector3.UP*w.walk.EYE)
	for i in 32:
		await physics_frame
		w.walk.move(1./60,Vector3.ZERO)
	d.action()
	if not d.active() or not await anim(d,3):print("FAIL board");await end();return
	await shot("shut",Vector3(.31,1.25,.48),Vector3(.16,.96,-.65),20.)
	d.action()
	for i in 51:
		await physics_frame
		d.tick(1./60,Vector3.ZERO,false)
	await shot("lit",Vector3(.31,1.25,.48),Vector3(.16,.96,-.65),20.)
	var ok=await anim(d,0)
	print("RESULT OFF ",ok," ",node.lamps)
	await end()
