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
	if mode!="stock" and node.get("tier")!=null: print("CHECK ",key," tier ",node.tier," lamps ",node.lamps," bodies ",node.find_children("*","AnimatableBody3D",true,false).size()," shapes ",node.find_children("*","CollisionShape3D",true,false).size())
func seek(reg):
	for n in w.find_children("*","Node3D",true,false):
		if n.get_meta("fleet_model","")!="car_"+kit:continue
		if Vector2(n.global_position.x-reg.x,n.global_position.z-reg.z).length()<.3:return n
	return null
func anim(d,tgt):
	for i in 270:
		await physics_frame
		var last=d.phase
		d.tick(1./60,Vector3.ZERO,false)
		if last!=d.phase:print("PHASE ",last," -> ",d.phase)
		if d.phase==tgt:return true
	return false
func run():
	prepare()
	var center=Vector3(24557.35,28.31133,6492.05) if kit=="feng" else Vector3(11091.5,1.547,10217.9)
	if args.size()>3:center=Vector3(float(args[3]),float(args[4]),float(args[5]))
	if center.y< -100.:center.y=w.height_at(center.x,center.z,true)
	await view(center+Vector3(2,4,-4),center)
	var near=[]
	for n in w.find_children("*","Node3D",true,false):
		if n.get_meta("fleet_model","")!="car_"+kit:continue
		near.append({"pos":str(n.global_position),"dist":n.global_position.distance_to(center),"reg":n.get("registration"),"paint":n.get("palette")})
	near.sort_custom(func(a,b):return a.dist<b.dist)
	print("SITES ",JSON.stringify(near.slice(0,16)))
	node=seek(center)
	if not node:print("FAIL missing ",center);await end();return
	print("CHECK SITE ",node.global_transform," driver ",w.driver!=null)
	await shot("front",Vector3(3.7,2.05,-4.4),Vector3(0,.84,0))

	await shot("rear",Vector3(-3,2.5,4.8),Vector3(0,.7,0))
	await shot("bay",Vector3(0,8,-1),Vector3.ZERO)
	await shot("far",Vector3(19,21,-36),Vector3.ZERO)
	await shot("night",Vector3(3.7,2.05,-4.4),Vector3(0,.84,0),20.)
	for dist in [5.,8.,15.,39.,39.9,40.1,41.,60.,41.,40.1,39.9,38.,42.,38.,42.,38.]:
		var eye=node.global_position+Vector3(.41,.33,-.74).normalized()*dist
		await view(eye,node.global_position+Vector3.UP*.89,20.)
		await waitn(4)
		print("LOD ",dist," ",node.get("tier")," ",node.get("lamps"))
		if dist in [39.9,40.1,15.]:await snap("edge"+str(dist))
	if kit=="feng" and absf(center.x-24557.35)<.01:
		await view(Vector3(24562.99972,30.80481,6492.05219),Vector3(24557.35,29.31133,6492.05))
		await snap("tree")
	if mode=="stock":await end();return
	await shot("baseline",Vector3(3.6,1.8,-2.8),Vector3(0,.8,.15))
	node.goal=Vector4(1,1,0,0)
	await waitn(4)
	for i in 55:await physics_frame
	await shot("open",Vector3(3.6,1.8,-2.8),Vector3(0,.8,.15))
	for tag in ["门_左","门_右"]:
		var part=node.parts[tag]
		var body=part.find_children("*","AnimatableBody3D",true,false)
		print("CHECK HINGE ",tag," ",part.rotation_degrees.y," bodies ",body.size()," layer ",body[0].collision_layer," error ",part.global_position.distance_to(body[0].global_position))
	await shot("seat",Vector3(1.67,1.37,.76),Vector3(0,1.,-.3))
	node.goal=Vector4.ONE
	for i in 56:await physics_frame
	print("WINDOWS ",node.openings)
	await shot("window",Vector3(-2.8,1.45,-.8),Vector3(0,.84,-.2))
	node.goal=Vector4.ZERO
	for i in 56:await physics_frame
	print("CHECK CLOSE ",node.openings)
	var d=w.driver
	var pt=d.stand(node)
	w.walk.enter(pt+Vector3.UP*w.walk.EYE)
	for i in 30:
		await physics_frame
		w.walk.move(1./60,Vector3.ZERO)
	var same=d.nearby()==node
	print("CHECK STAND ",pt," foot ",w.walk.foot," near ",same)
	if not same:await end();return
	d.action()
	if d.phase==0:print("FAIL denied ",d.denied);await end();return
	if not await anim(d,3):print("FAIL boarding ",d.phase);await end();return
	await snap("drive")
	print("CHECK BOARD ",d.phase," ",node.openings)
	var at=node.global_position
	for i in 36:
		await physics_frame
		d.tick(1./60,Vector3(.15 if i<12 else (-.15 if i<24 else 0.),0,-1),false)
	for i in 26:
		await physics_frame
		d.tick(1./60,Vector3.ZERO,true)
	var delta=node.global_position.distance_to(at)
	print("CHECK ROLL ",delta," ",d.speed)
	d.action()
	var gone=await anim(d,0)
	print("RESULT EXIT ",gone," phase ",d.phase," gap ",d.stand(node).distance_to(w.walk.foot)," denied ",d.denied," travel ",delta," tier ",node.tier)
	await snap("exit")
	await end()
