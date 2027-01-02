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
var hull
var ferry
func sail_view(id,a,b):
	await view(hull.to_global(a),hull.to_global(b))
	await snap(id)

func line(id,origin,target):
	var walk=w.walk
	var start=hull.to_global(origin)
	walk.enter(start+Vector3.UP*walk.EYE)
	walk.refresh()
	var m=ceili(Vector2(target.x-origin.x,target.z-origin.z).length()/.025)
	var bad=absf(walk.foot.y-start.y)>.25 or walk.barrier(walk.foot)
	var count=0
	var point=hull.to_local(walk.foot)
	var examined=point
	var backward=0
	if not bad:
		for j in range(1,m+1):
			examined=origin.lerp(target,float(j)/m)
			var step=hull.to_global(examined)-walk.foot
			step.y=0.
			if not walk.advance(step):break
			count+=1
	var last=hull.to_local(walk.foot)
	for j in range(count-1,-1,-1):
		var step=hull.to_global(origin.lerp(target,float(j)/m))-walk.foot
		step.y=0.
		if not walk.advance(step):break
		backward+=1
	print("CARGO ",id," start=",point," bad=",bad," count=",count,"/",m," last=",last," checked=",examined," reverse=",backward,"/",count)
	walk.leave()
func run():
	prepare()
	var focus=Vector3(11840,0,10226)
	await view(focus+Vector3(46,11,1),focus+Vector3(44,9,0))
	var ship=w.get_node("boats")
	var slot=ship.afloat[149]
	hull=slot.root
	print("SHIP ",slot.info.model," ",slot.lod," ",hull.global_transform)
	if slot.lod!=0:await end();return
	var yy=[5.38,8.10,10.85,13.60,16.35]
	for k in 4:
		var first=1.65 if k%2 else -1.65
		var last=-first
		var y0=yy[k]+(.16 if k else .02)
		var y1=yy[k+1]+.16
		var origin=Vector3(-46.62,lerpf(y0,y1,.05)+.025,lerpf(first,last,.05))
		var goal=Vector3(-46.62,y1-.01,last+(.55 if last>0. else -.55))
		await sail_view("flight"+str(k+1),origin+Vector3(0.,1.37,.38*first),goal)
		line(k+1,origin,goal)
		if k==3:
			await sail_view("landing",goal+Vector3(-.28,1.37,0),Vector3(-45.6,y1+.87,goal.z))
			line("4exit",goal,Vector3(-45.6,y1,goal.z))
	await end()
