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
func run():
	prepare()
	var list=[Vector2(24581,6630),Vector2(25280,6915),Vector2(24140,6646),Vector2(24845,6601)] if kit=="feng" else [Vector2(11088,10310),Vector2(10528,10193),Vector2(10064,10188),Vector2(11150,10450)]
	for xy in list:
		var eye=Vector3(xy.x,w.height_at(xy.x,xy.y,true)+3.,xy.y)
		await view(eye,eye+Vector3.FORWARD)
		var n=0
		for v in get_nodes_in_group("leaf_drivable"):
			if v.origin_kit==kit:
				if n<10:print("CAR ",v.global_position," ",v.registration," ",v.tier)
				n+=1
		print("SITE ",eye," count ",n)
		if n>1:break
	await end()
