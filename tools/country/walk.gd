extends SceneTree
## Record the active Godot scene using the same walk and collision logic as G.
## Each stop is [seconds, right, inward, yaw right, pitch]. Angles in degrees.
const TAKES = {
"12177":[
[0,1.42,-6.1,-5,6],[2.6,.99,-2.42,0,-3],[5.1,1.,.92,-24,-7],
[6.7,-.64,1.51,-13,-12],[8.4,-1.18,2.93,30,-10],
[10.9,-1.33,3.85,47,-13],[12.5,-1.33,3.86,98,-11],
[14.,-1.3,3.79,143,-11],[16.,-1.11,2.66,155,-11],
[16.7,-1.25,1.9,137,-9],[17.35,-.67,1.41,122,-9],[18.95,1.,.89,166,-4],[19.75,.97,.07,180,-4],[22.6,1.13,-3.85,189,1]],
"2308":[
[0,-1.62,-6.85,8,5],[3.,-.66,-3.,0,-1],[6.,-.65,.85,-14,-8],
[7.6,-2.,2.1,9,-10],[10.,-2.55,4.85,28,-18],[12.,-3.68,6.47,-22,-4],
[13.4,-4.42,7.58,0,9],[15.95,-4.42,10.46,37,5],[16.85,-4.36,10.9,91,-7],
[18.,-3.19,10.9,155,0],[19.,-3.075,10.39,179,12],[21.55,-3.075,7.99,167,3],
[24.5,-2.37,5.1,111,-29],[26.,-2.38,5.1,73,-10]],
"12186":[
[0,-1.42,-5.2,5,3],[2.6,-.8,-2.04,1,-5],[4.85,-.8,.81,2,-10],
[6.9,-2.06,2.65,24,-13],[9.,-2.07,4.63,73,-17],[10.6,-.54,4.94,132,-17],
[12.,.96,5.,161,-14],[13.1,1.81,4.72,172,-8],[14.5,1.82,3.51,201,-12],[16.,1.82,3.51,244,-14]],
"411":[
[0,-.13,-2.88,1,1],[2.,0.,-1.55,0,-5],[4.,0.,.71,0,-9],
[5.2,0.,1.74,12,-6],[7.,.12,1.95,62,-9],[9.,.1,1.44,150,-8],[10.,0.,.96,180,-6],[13.,0.,-2.65,180,1]],
"2076":[
[0,.32,-4.45,-4,4],[2.,0.,-1.9,0.,-5],[4.,0.,.68,0,-9],
[5.,-.34,1.52,0,-7],[6.95,-.67,2.58,-22,-10],[8.3,-.58,2.52,17,4],
[9.6,-.26,1.8,63,7],[11.1,0.,1.36,155,-6],[12.1,0.,.92,180,-6],
[15.5,0.,-3.22,180,1],[17.4,0.,-3.62,78,0],[19.,0.,-4.1,1.,3]]}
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
	var cape=world.get_node("cape")
	var args=OS.get_cmdline_user_args()
	var audit=args.has("--audit")
	var scout=args.has("--samples")
	var fps=30
	var tracking=FileAccess.open(output+"/tracking.csv",FileAccess.WRITE)
	tracking.store_line("house,frame,s,u,v,eye,error")
	for key in TAKES:
		if args.has("--one") and args[-1]!=key:continue
		var row=[7307.16,63.57,8453.4,0,0,atan2(-.575,.8182)] if key=="2076" else cape.anchors.get(key,[])
		if key=="411":row=[9061.49,64.,7131.27,0,0,atan2(-.9988,.05)]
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
