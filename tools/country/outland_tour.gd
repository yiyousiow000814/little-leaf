extends SceneTree
## Record the active Godot scene using the same walk and collision logic as G.
## Each stop is [seconds, right, inward, yaw right, pitch]. Angles in degrees.
const TAKES = {
"13677":[[0,1.78,-4.3,-7,4],[2.15,.92,-1.25,0,-5],[4.2,.91,1.33,-5,-10],[5.55,.97,1.57,47,-10],[7.3,1.,1.4,134,-6],[8.4,.92,.72,180,-5],[11.,.9,-2.45,187,1]],
"1932":[[0,-.7,-3.68,0,3],[1.4,-.69,-2.15,11,-4],[2.5,-.44,-1.31,14,-3],[3.45,0.,-.15,6,-2],[5.9,0.,3.2,-18,-8],[8.,0.,4.2,46,-6]],
"2511":[[0,0.,-2.4,0,29],[1.8,0.,-.68,0,0],[4.,0.,1.61,-22,-7],[6.,0.,1.7,38,1]],
"20057":[[0,2.55,-4.,-27,1],[2.3,2.49,-1.6,-1,-5],[4.5,2.5,.91,0,-11],[6.4,2.5,1.3,42,-4],[8.,2.5,1.35,-11,-6]],
"13642":[[0,0.,-2.8,0,3],[2.,0.,-.6,0,-4],[4.,0.,1.1,6,-9],[6.,0.,1.2,61,-12]],
"13201":[[0,0.,-2.8,-7,3],[2.,0.,-.6,0,-4],[4.,0.,1.1,5,-9],[6.,0.,1.1,-43,-12]]}
var world
var output=OS.get_environment("CAFE_OUT")
var shot := 0
var errors := 0
func _initialize():
	call_deferred("run")

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	var walk=world.walk
	var cape=world.get_node("outland")
	var args=OS.get_cmdline_user_args()
	var audit=args.has("--audit")
	var scout=args.has("--samples")
	var fps=30
	var tracking=FileAccess.open(output+"/tracking.csv",FileAccess.WRITE)
	tracking.store_line("house,frame,s,u,v,eye,error")
	for key in TAKES:
		if args.has("--one") and args[-1]!=key:continue
		var row=cape.anchors[key]
		var base=Vector3(row[0],row[1],row[2])
		var right=Vector3(cos(row[5]),0,sin(row[5]))
		var into=Vector3(right.z,0.,-right.x)
		var path=TAKES[key]
		var start=base+right*path[0][1]+into*path[0][2]
		world.cam.look_at_from_position(start+Vector3.UP*1.5,start+Vector3.UP*1.5+into)
		walk.enter(start+Vector3.UP*1.5)
		world.atmosphere(6.)
		for i in 130:
			await process_frame
		walk.refresh()
		await physics_frame
		await physics_frame
		for i in 12:walk.move(.06,Vector3.ZERO)
		var p=0
		var worst:=0.
		var previous:=Vector3.INF
		for i in int(path[-1][0]*fps):
			var t=float(i)/fps
			while p+2<path.size() and path[p+1][0]<t:p+=1
			var a=path[p]
			var b=path[p+1]
			var f=(t-a[0])/(b[0]-a[0])
			var out=[]
			for j in range(1,5):
				out.append(cubic_interpolate_in_time(a[j],b[j],path[maxi(p-1,0)][j],path[mini(p+2,path.size()-1)][j],f,b[0]-a[0],path[maxi(p-1,0)][0]-a[0],path[mini(p+2,path.size()-1)][0]-a[0]))
			var target=base+right*out[0]+into*out[1]
			var diff=target-walk.foot
			diff.y=0
			var velocity=Vector3.ZERO if i==0 else (target-previous)*fps
			previous=target
			walk.move(1./fps,(velocity+(diff-velocity/fps)*7.).limit_length(1.81))
			var local=cam.position-base
			var error=Vector2(local.dot(right)-out[0],local.dot(into)-out[1]).length()
			worst=maxf(worst,error)
			if error>.21:errors+=1
			tracking.store_csv_line([key,str(i),str(t),str(local.dot(right)),str(local.dot(into)),str(local.y),str(error)])
			cam.look_at(cam.position+into.rotated(Vector3.UP,-deg_to_rad(out[2]))+Vector3.UP*tan(deg_to_rad(out[3])))
			world.atmosphere(t+6.)
			await process_frame
			if not audit and (not scout or i%15==0):
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg(output+"/f%05d.jpg"%shot,.968)
				shot+=1
		print("Walk ",key," max drift ",worst," frames ",shot," blocked ",errors)
		walk.leave()
	tracking.close()
	world.queue_free()
	await process_frame
	await process_frame
	quit(1 if errors else 0)
