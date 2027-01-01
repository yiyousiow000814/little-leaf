extends SceneTree
## Check both banks and three track alignments in the actual world.
var world
var failures:=0
var samples:=0
var space:PhysicsDirectSpaceState3D
func _initialize():
	run.call_deferred()

func floor_at(at:Vector3)->Vector3:
	var ray:=PhysicsRayQueryParameters3D.create(at,at-Vector3.UP*10.,1|8)
	var hit=space.intersect_ray(ray)
	if hit:return hit.position
	# The first metres of the supplied paths cross the unmeshed world DEM.
	return Vector3(at.x,world.height_at(at.x,at.z),at.z) if at.y==26. else Vector3.INF

func route(title:String,line:Array,rail:bool):
	var foot:Vector3=floor_at(line[0])
	if not foot.is_finite():
		print("FAIL start ",title,line[0])
		failures+=1
		return
	world.walk.foot=foot
	for i in range(1,line.size()):
		var a:Vector3=line[i-1]
		var b:Vector3=line[i]
		var n:=ceili(a.distance_to(b)/.09)
		for j in range(1,n+1):
			var destination:=a.lerp(b,float(j)/n)
			var step:Vector3=(destination-world.walk.foot).slide(Vector3.UP)
			var before:Vector3=world.walk.foot
			if not world.walk.advance(step) or absf(world.walk.foot.y-before.y)>.30:
				print("FAIL walk ",title," ",i," ",before," to ",destination)
				failures+=1
				return
			samples+=1
			# #740 lay.py: the walkable bed is 55 cm below the railhead.
			if rail and absf(world.walk.foot.y-(destination.y-1.5-.55))>.12:
				print("FAIL track ",title," ",i," ",world.walk.foot," at ",destination)
				failures+=1
				return
	print("PASS walk ",title," ",foot," to ",world.walk.foot)

func run():
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.look_at_from_position(Vector3(25020.,28.,7221.),Vector3(25020.,17.,7210.))
	world.update_lod(true)
	for j in 65:
		if j%5==0:world.update_lod()
		await process_frame
	await physics_frame
	space=world.get_world_3d().direct_space_state
	var shell=world.get_node("tunnels")
	var scene=shell.crossing
	if not scene or scene.global_position!=Vector3(25020.,0.,7210.) or not scene.has_node("碰撞"):
		print("FAIL assembly")
		quit(1)
		return
	var spec=JSON.parse_string(FileAccess.get_file_as_string("res://枫林隧道28/尺寸和位置.json"))
	for i in 2:
		var line=[]
		for a in spec["小路"][i]:
			line.append(Vector3(a[0],26.,a[1]))
		line=line.slice(1,line.size()-1)
		route("bank "+str(i),line,false)
		line.reverse()
		route("bank reverse "+str(i),line,false)
	for key in spec["轨道中线"]:
		var line=[]
		for a in spec["轨道中线"][key]:
			line.append(Vector3(a[0],a[2]+1.5,a[1]))
		line=line.slice(2,line.size()-3)
		route(key,line,true)
		line.reverse()
		route(key+" reverse",line,true)
	for key in ["东岸洞口","西岸洞口"]:
		var site=spec[key]
		var p=site["中心"]
		var u=site["朝外"]
		var dir:=Vector3(u[0],0.,u[1])
		for t in [-4.,0.,4.]:
			var start:=floor_at(Vector3(p[0],21.,p[1])-dir*2.5+dir.cross(Vector3.UP)*t)
			world.walk.foot=start
			for j in 100:
				if not world.walk.advance(dir*.05):break
			var travel:float=world.walk.foot.distance_to(start)
			print("stop ",key," ",t," ",travel)
			if not is_finite(travel) or travel>3. or travel<.2:failures+=1
	print("walk samples ",samples," failures ",failures)
	world.queue_free()
	await process_frame
	quit(failures)
