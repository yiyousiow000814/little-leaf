extends "through_walk.gd"
## Run with the matching routes.json; normal walking round trip first.
var measurements:FileAccess

func visit():
	if not measurements:
		measurements=FileAccess.open(OS.get_cmdline_user_args()[0].path_join("shutters.csv"),FileAccess.WRITE)
		measurements.store_line("id,x,y,level,width,opening,clear_height,blocked_closed,blocked_open,jamb_hits,ground_min,ground_max")
	if not await super.visit():return false
	var count:=0
	var valid:=true
	for shutter in places.entries.leaves.keys():
		var state=places.entries.leaves[shutter]
		if state[5]!=2 or absf(state[0].x-subject.gates[0][0][0])>23. or absf(state[0].z-subject.gates[0][0][2])>23.:continue
		count+=1
		var centre: Vector3=state[0]
		var right: Vector3=state[1]
		var out: Vector3=right.cross(Vector3.UP)
		walker.foot=centre+out
		if not await load_near():return false
		places.entries.tick(centre+out*8.,1.)
		await physics_frame
		await physics_frame
		var closed:=sample(centre,right,out)
		places.entries.tick(centre+out,1.)
		await physics_frame
		await physics_frame
		var raised:=sample(centre,right,out)
		var jambs:=0
		for side in [-1.,1.]:
			if ray(centre+right*side*(state[3]*.5+.09)+Vector3.UP,out):jambs+=1
		var low:=INF
		var high:=-INF
		for j in range(-18,3):
			var h:float=walker.ground(centre-out*j*.5)
			low=minf(h,low)
			high=maxf(h,high)
		var details=[subject.id,centre.x,centre.z,centre.y,state[3],state[4],shutter.position.y-centre.y,closed,raised,jambs,low,high]
		print(details)
		measurements.store_csv_line(PackedStringArray(details))
		measurements.flush()
		valid=valid and high-low<.035 and closed==55 and raised==0 and jambs==2 and shutter.position.y-centre.y>3.5
		places.entries.tick(centre+out*8.,1.)
	if count!=3 or not valid:return reject("shutter_geometry",str(count))
	return true

func sample(centre:Vector3,right:Vector3,out:Vector3)->int:
	var blocked:=0
	for j in range(-5,6):
		for y in [.08,.85,1.65,2.5,3.5]:
			if ray(centre+right*(j*.25)+Vector3.UP*y,out):blocked+=1
	return blocked

func ray(location:Vector3,out:Vector3)->bool:
	var cast:=PhysicsRayQueryParameters3D.create(location+out*.56,location-out*.56,1|8|16)
	cast.hit_back_faces=true
	return not game.get_world_3d().direct_space_state.intersect_ray(cast).is_empty()
