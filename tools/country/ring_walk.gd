extends SceneTree
## Check B41 walkways and carriageway in the actual world.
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
	return Vector3.INF

func route(title:String,line:Array,lift:float):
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
			if absf(world.walk.foot.y-(destination.y-1.0+lift))>.20:
				print("FAIL height ",title," ",i," ",world.walk.foot," at ",destination)
				failures+=1
				return
	print("PASS walk ",title," ",foot," to ",world.walk.foot)

func run():
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var east:bool="--dong" in OS.get_cmdline_user_args()
	var site:=Vector3(14750.,0.,6870.) if east else Vector3(4140.,0.,2860.)
	world.cam.look_at_from_position(site+Vector3.UP*190.,site+Vector3.BACK)
	world.update_lod(true)
	for j in 65:
		if j%5==0:world.update_lod()
		await process_frame
	await physics_frame
	space=world.get_world_3d().direct_space_state

	var tunnel=world.get_node("tunnels").get("dong" if east else "ring")
	if not tunnel or tunnel.global_position!=site:
		print("FAIL kit")
		quit(1)
		return
	var spec=JSON.parse_string(FileAccess.get_file_as_string(tunnel.scene_file_path.get_base_dir()+"/尺寸和位置.json"))
	for l in tunnel.find_children("*","Label3D",true,false):
		assert(l.global_position.distance_to(site)<320.)
	if east:
		assert(tunnel._fans.size()>0)
		var prev=tunnel._fans[0].basis
		for i in 6:await process_frame
		if tunnel._fans[0].basis==prev:
			print('FAIL rotation ',tunnel.is_processing(),tunnel.can_process())
			quit(1)
			return
		print('PASS rotation ',tunnel._fans.size())
	var points=spec["中线"]
	for offset in [0.,6.86,-6.86]:
		var line=[]
		for i in range(points.size()):
			var a=points[maxi(i-1,0)]
			var b=points[mini(i+1,points.size()-1)]
			var tangent=Vector2(b[0]-a[0],b[1]-a[1]).normalized()
			var p=points[i]
			line.append(Vector3(p[0]-tangent.y*offset,p[2]+1.,p[1]+tangent.x*offset))
		var lift=.14 if offset else 0.
		route(str(offset),line,lift)
		line.reverse()
		route("reverse "+str(offset),line,lift)
	for name in spec["洞口"]:
		var port=spec["洞口"][name]
		var start=Vector3(port["中心"][0],port["路面高"]+1.,port["中心"][1])
		var axis=Vector3(port["朝外"][0],0.,port["朝外"][1])
		for u in [-3.,0.,3.]:
			var line=[]
			for j in range(-2,12 if east else 16):
				var pt=start+axis*j+Vector3(axis.z,0.,-axis.x)*u
				# Follow the measured camber of each approach.
				var floor_point=floor_at(pt+Vector3.UP*2.)
				if not floor_point.is_finite():
					push_error("Road collision missing "+str(pt))
					quit(1)
					return
				pt.y=floor_point.y+1.
				line.append(pt)
			route(name+str(u),line,0.)
			line.reverse()
			route(name+" back "+str(u),line,0.)
	print("RING samples ",samples," failures ",failures)
	quit(1 if failures else 0)
