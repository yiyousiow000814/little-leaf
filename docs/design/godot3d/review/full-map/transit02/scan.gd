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
func scan():
	var walk=w.walk
	var ok=[]
	for i in range(39):
		var x=-10.01+i*.02
		var a=Vector3(x,5.55,1.61)
		var b=Vector3(x,5.5,3.74)
		for j in 2:
			var start=a if j==0 else b
			var goal=b if j==0 else a
			walk.enter(hull.to_global(start)+Vector3.UP*walk.EYE)
			walk.refresh()
			var count=0
			if not walk.barrier(walk.foot):
				for k in range(1,61):
					var delta=hull.to_global(start.lerp(goal,k/60.))-walk.foot
					delta.y=0.
					if not walk.advance(delta):break
					count+=1
			walk.leave()
			if count==60:ok.append([x,j])
	print("CHECK SCAN ",ok)
func run():
	prepare()
	var focus=Vector3(11130.6,0,10331)
	await view(focus+Vector3(-10,7,1.4),focus+Vector3(-10,6.4,3.3))
	var slot=w.get_node("boats").afloat[225]
	hull=slot.root
	ferry=slot.cabin
	var a=Vector3(-9.79,5.55,1.66)
	var b=Vector3(-9.79,5.5,3.72)
	path("closed",a,b,false)
	scan()
	await toggle(1,a+Vector3.UP*1.51,ferry.doors[1].centre)
	await sail_view("between",Vector3(-9.80,7.04,1.16),Vector3(-9.66,6.3,3.55))
	scan()
	both("open",a,b)
	await toggle(1,a+Vector3.UP*1.51,ferry.doors[1].centre)
	path("closedagain",a,b,false)
	await sail_view("upper",Vector3(-1.3,9.55,-3.02),Vector3(1.45,8.75,-3.02))
	await sail_view("upper2",Vector3(-1.3,9.55,3.02),Vector3(1.45,8.75,3.02))
	await end()
