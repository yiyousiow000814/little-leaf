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
var hull
var ferry
func sail_view(id,a,b):
	await view(hull.to_global(a),hull.to_global(b))
	await snap(id)
func path(id,a,b,want=true):
	var start=hull.to_global(a)
	var walk=w.walk
	walk.enter(start+Vector3.UP*walk.EYE)
	walk.refresh()
	var point=hull.to_local(walk.foot)
	var n=ceili(a.distance_to(b)/.04)
	var passed=0
	var high=0.
	var bad=absf(point.y-a.y)>.25 or walk.barrier(walk.foot)
	if not bad:
		for j in range(1,n+1):
			var step=hull.to_global(a.lerp(b,float(j)/n))-walk.foot
			step.y=0.
			var old=walk.foot.y
			if not walk.advance(step):break
			high=maxf(high,absf(walk.foot.y-old))
			passed+=1
	print("CHECK WALK ",id," start ",point," bad=",bad," steps ",passed,"/",n," local ",hull.to_local(walk.foot)," high ",high," ok=",not bad and ((passed==n)==want))
	walk.leave()
func both(id,a,b):
	path(id,a,b)
	path(id+"-back",b,a)
func toggle(i,at,aim):
	var eye=hull.to_global(at)
	w.cam.look_at_from_position(eye,hull.to_global(aim))
	var hit=ferry.toggle(eye,eye.direction_to(hull.to_global(aim)))
	for j in (255 if i==2 else 55):await physics_frame
	print("CHECK CONTROL ",i," ",hit," phase ",ferry.doors[i].phase)
func run():
	prepare()
	var focus=Vector3(11130.6,0,10331)
	await view(focus+Vector3(-12,6,.3),focus+Vector3.UP*5)
	var ship=w.get_node("boats")
	var slot=ship.afloat[225]
	hull=slot.root
	ferry=slot.cabin
	print("CHECK HULL ",slot.info.model," ",hull.global_position," room ",is_instance_valid(ferry.cabin))
	await sail_view("rampon",Vector3(-20.7,4.45,0),Vector3(-12,3.6,0))
	await sail_view("deck",Vector3(-12,4.13,-1),Vector3(5,3.,0))
	await sail_view("stairs",Vector3(-11.1,4.13,2.66),Vector3(-7,5.26,2.66))
	await sail_view("room",Vector3(-8.94,7.06,.6),Vector3(4,6.58,0))
	await sail_view("bow",Vector3(7.18,7.04,-1),Vector3(9.6,5.83,0))
	await sail_view("bridge",Vector3(-1.7,10.23,-4.23),Vector3(3.4,8.96,-2.7))
	await sail_view("other",Vector3(-1.7,10.23,4.23),Vector3(3.4,8.96,2.7))
	both("ramp",Vector3(-20.06,2.84,0),Vector3(-14,2.596,0))
	both("deck",Vector3(-14,2.596,0),Vector3(5,2.62,-.85))
	both("stairs",Vector3(-10.,2.62,2.66),Vector3(-5.96,5.55,2.66))
	path("mid-rail",Vector3(7.27,5.5,0),Vector3(9.,5.50,0),false)
	for s in [-1.,1.]:
		path("bridge"+str(s),Vector3(0,8.16,s*3.),Vector3(1.95,8.16,s*3.),false)
	for i in 2:
		var c=ferry.doors[i].centre
		var side=signf(c.z)
		print("CHECK DOOR ",i," ",c)
		var a=Vector3(-9.63,5.55,side*2.03)
		var b=Vector3(-9.63,5.5,side*3.71)
		path("closed"+str(i),a,b,false)
		await toggle(i,a+Vector3.UP*1.51,c)
		await snap("door"+str(i))
		both("open"+str(i),a,b)
		await toggle(i,a+Vector3.UP*1.51,c)
		path("reclosed"+str(i),a,b,false)
	var table=Vector3(5,2.62,-.85)
	var eye=hull.to_global(table+Vector3(-2.,1.51,0))
	w.cam.look_at_from_position(eye,hull.to_global(table))
	print("CHECK SPIN ",ferry.toggle(eye,eye.direction_to(hull.to_global(table))))
	for i in 370:await physics_frame
	print("CHECK ANGLE ",ferry.spin," target ",ferry.goal)
	await snap("turn")
	await toggle(2,Vector3(-15.66,4.1,0),Vector3(-16.74,3.25,0))
	await snap("up")
	path("raised",Vector3(-15.7,2.596,0),Vector3(-18.,2.8,0),false)
	await toggle(2,Vector3(-15.66,4.1,0),Vector3(-16.74,4.,0))
	both("lowered",Vector3(-20.06,2.84,0),Vector3(-14,2.596,0))
	await sail_view("whole",Vector3(-26.,18.,-29.),Vector3(-1,5,0))
	print("RESULT PROXY ",ferry.proxy.visible," cabin ",is_instance_valid(ferry.cabin))
	await end()
