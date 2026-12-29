extends SceneTree
## Headless G-walk regression in the streamed world. See doorway/passages.md.
var world
var output=OS.get_environment("CAFE_OUT")
var errors := 0
func _initialize():
	call_deferred("run")

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	var walk=world.walk
	var fps=30
	if output.is_empty() or not DirAccess.dir_exists_absolute(output):
		push_error("Set CAFE_OUT to an existing test directory")
		quit(1)
		return
	var tracking=FileAccess.open(output+"/tracking.csv",FileAccess.WRITE)
	tracking.store_line("house,frame,s,u,v,eye,error")
	var takes={}
	var doors={}
	for id in ["16","5794","11285","11385","15049","15546"]:takes[id]=[[0,.02,-2.2,1,2],[1.45,0,-.83,0,-4],[3.3,0,.94,0,-8],[4.95,0,1.1,39,-10],[6.85,0,1.09,-37,-8]]
	var file=FileAccess.open(ProjectSettings.globalize_path("res://../docs/design/godot3d/homes/doorway/entrances.csv"), FileAccess.READ)
	while not file.eof_reached():
		var r=file.get_csv_line()
		if r.size()<11 or not r[1] in takes or doors.has(r[1]) or r[2]!="pass":continue
		doors[r[1]]=[float(r[5]),float(r[6]),float(r[7]),0,0,atan2(float(r[9]),float(r[8]))]
	for key in takes:
		if not doors.has(key):
			push_error("Missing registered doorway: "+key)
			errors+=1
			continue
		var row=doors[key]
		var base=Vector3(row[0],row[1],row[2])
		var right=Vector3(cos(row[5]),0,sin(row[5]))
		var into=Vector3(right.z,0.,-right.x)
		var path=takes[key]
		if key=="15049":path[0][2]=-1.04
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

		print("Walk ",key," max drift ",worst," blocked ",errors)
		walk.leave()
	tracking.close()
	world.queue_free()
	await process_frame
	await process_frame
	quit(1 if errors else 0)
