extends SceneTree

const Station=preload("res://terrain/places/terminal91.gd")
var world
var failures=0
const FLIGHTS={16.4:[.797847,.764832],26.7:[.795541,.766056],43.5:[.799340,.771180]}

func _initialize():
	call_deferred("run")

func at(u,v,h):
	return Station.ORIGIN+Station.RIGHT*u+Station.INWARD*v+Vector3.UP*h

func walk(label,route):
	var player=world.walk
	player.foot=at(route[0].x,route[0].y,route[0].z)
	player.refresh()
	await physics_frame
	await physics_frame
	var high=0.
	var worst=0.
	var n=0
	for leg in range(1,route.size()):
		var p=route[leg-1]
		var q=route[leg]
		var count=ceili(p.distance_to(q)/.086)
		# Do not sample a vertical riser exactly on the shared edge.
		if label.begins_with("west_stair") and absf(p.z-q.z)>2.:count=67
		for i in range(1,count+1):
			var s=p.lerp(q,float(i)/count)
			# Check the 25 treads, including the raised nosing, against
			# the flight profile in rail_halls.Hall.steps.
			if label.trim_suffix("_back").begins_with("steps_") and s.x>35.95 and s.x<45.55:
				var start=minf(p.z,q.z)
				s.z=lerpf(start,5.264832,ceilf((s.x-35.95)/.384)/25.)
			if label.begins_with("west_stair") and s.y< -3.941 and s.y> -8.74:
				s.z=2.865588*ceilf((-3.94-s.y)/.30)/16.
			var target=at(s.x,s.y,s.z)
			var stride=target-player.foot
			stride.y=0.
			var previous=player.foot.y
			world.get_node("places").entries.tick(player.foot+Vector3.UP*1.51,.04)
			if i%45==0:
				player.refresh()
				await physics_frame
				await physics_frame
			if not player.advance(stride):
				print("BLOCK ",label," ",s," foot ",player.foot," next ",player.ground(player.foot+stride))
				failures+=1
				return
			if label=="entry" and abs(s.y+3.5)<.043:
				var entries=world.get_node("places").entries
				var count_open=0
				for door in entries.leaves:
					var r=entries.leaves[door]
					if r[0].distance_to(player.foot)<4. and r[6]==1.:count_open+=1
				print("open leaves ",count_open)
				if count_open!=2:failures+=1
				for node in get_nodes_in_group("world_entry_leaf"):
					var box=node.global_transform*node.get_aabb()
					if box.grow(.05).has_point(player.foot+Vector3.UP):
						print("door still in passage ",box)
						failures+=1
			n+=1
			high=maxf(high,absf(player.foot.y-previous))
			worst=maxf(worst,absf(player.foot.y-target.y))
	print("WALK ",label," ",n," max_delta ",high," max_error ",worst)
	var discrete=label.trim_suffix("_back").begins_with("steps_")
	var limit=.16 if "steps" in label and not discrete else .035
	if high>.19 or worst>limit:
		print("profile mismatch ",label)
		failures+=1

func block(file):
	var size=file.get_32()
	return file.get_buffer(file.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)

func check_parking():
	var file=FileAccess.open("res://town/oldcity/town_traffic00.bin",FileAccess.READ)
	file.seek(1474923)
	var data=[block(file),block(file),block(file)]
	Station.kiosks(data)
	var lamps=preload("res://terrain/places/lamp_shifts.gd").new()
	var path="town/oldcity/town_traffic00.bin"
	lamps.apply_page(lamps.district_cuts,path,1474923,data)
	var first=5922 if "--district-lamp-baseline" in OS.get_cmdline_user_args() else 0
	if data[0].size()!=(7167+first)*12:
		print("unexpected vertex count after old lamp cuts ",data[0].size()/12)
		failures+=1
		return
	Station.replace_wheels(data)
	var pts=data[0].to_vector3_array()
	var worst=0.
	var size=Station.wheel_profile()[0].size()
	for car in 3:
		var start=first+car*(384+4*size)
		for wheel in 4:
			var gap=INF
			for i in size:
				var p=pts[start+384+wheel*size+i]-Station.ORIGIN
				gap=minf(gap,p.y-2.31+.0198*(p.dot(Station.RIGHT)+9.94))
			worst=maxf(worst,absf(gap))
	print("12 tyre contacts, max gap ",worst)
	if worst>.004:failures+=1
	var surface=FileAccess.open("res://terrain/places/terminal91.bin",FileAccess.READ)
	for vertex in block(surface).to_vector3_array():
		if not Station.FOOTPRINT.has_point(vertex):
			print("station mesh outside streaming bounds ",vertex)
			failures+=1
			break

func check_track_detail():
	var rails=world.get_node("rails")
	var groups=rails.oldtown
	var ties=0
	var gravel=0
	for page in rails.active.values():
		for part in page.get_children():
			if not part is MultiMeshInstance3D:continue
			var multi=part.multimesh
			if multi.mesh==groups.clips:ties+=multi.instance_count
			if multi.mesh==groups.gravel:gravel+=multi.instance_count
	print("Old Town rail seats ",ties," gravel runs ",gravel)
	if ties!=752 or gravel!=96:failures+=1

func run():
	check_parking()
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.look_at_from_position(at(.1,-11,1.51),at(.1,0,1.51))
	world.update_lod(true)
	for i in range(180):
		if i%6==0:world.update_lod()
		await process_frame
	check_track_detail()
	var paths={
		"entry":[Vector3(.1,-11,0),Vector3(.1,11.25,0)],
		"side":[Vector3(25.1,-8.4,0),Vector3(25.1,11.9,0)],
		"rear_steps":[Vector3(.1,10.,0),Vector3(.1,13.,0.),Vector3(.1,14.8,.9),Vector3(.1,16.,.9)],
		"rear_ramp":[Vector3(5.,12.,0),Vector3(6.76,12.,0),Vector3(6.76,13.,0),Vector3(6.76,13.8,.022),Vector3(17.3,13.8,.9),Vector3(19.,13.8,.8384)],
		"inner_west":[Vector3(-15.,9.5,0),Vector3(-15.,12.,0),Vector3(-4.,12.,0)],
		"inner_east":[Vector3(15.,9.5,0),Vector3(15.,12.,0),Vector3(4.,12.,0)],
		"outer_east":[Vector3(25.1,11.,0),Vector3(25.1,12.75,0),Vector3(22.,12.75,0),Vector3(22.,12.,0),Vector3(15.,12.,0)],
		"outer_west":[Vector3(-25.,11.,0),Vector3(-25.,12.75,0),Vector3(-22.,12.75,0),Vector3(-22.,12.,0),Vector3(-15.,12.,0)],
		"tickets":[Vector3(-7.,-5.,0),Vector3(11.,-5.,0)],
		"west":[Vector3(-35.,-5.8,0),Vector3(-6.,-5.8,0)],
		"east":[Vector3(7.,-5.8,0),Vector3(35.,-5.8,0)],
		"plaza":[Vector3(-8.,-10.,0),Vector3(36.,-10.,0)],
		"steps":[Vector3(2.05,-16.4,1.44),Vector3(2.05,-15.27,1.44),Vector3(2.05,-12.55,0),Vector3(2.05,-9.,0)],
		"ramp":[Vector3(2.05,-15.91,1.44),Vector3(7,-15.91,1.44),Vector3(7,-14,1.44),Vector3(8,-14,1.44),Vector3(28,-14,0),Vector3(29,-14,0),Vector3(29,-10,0)]
	}
	paths["bridge"]=[Vector3(47.65,14.,5.265),Vector3(47.65,47.,5.265)]
	for lane in FLIGHTS:
		var h=FLIGHTS[lane]
		paths["steps_%s"%lane]=[Vector3(29.,lane,h[0]),Vector3(35.95,lane,h[1]),Vector3(45.55,lane,5.265),Vector3(47.65,lane,5.265)]
	paths["island"]=[Vector3(-22.,26.7,1.003),Vector3(-6.8,26.7,.937),Vector3(29.,26.7,.796)]
	# Independently sampled edge of the footpath, including the runout.
	# Walk beside the parked cars in bays 2 through 4.
	var bays=[[-35.02,-22.46,3.3071],[-28.72,-21.8138,2.967],[-24.22,-21.3875,2.7388],
		[-19.72,-21.007,2.4991],[-17.02,-20.7788,2.3379],[-12.52,-20.4237,2.0733]]
	for bay in bays:
		var x=bay[0]
		var level=2.31-.0198*(x+9.94)
		var path=[Vector3(x,bay[1]-.35,bay[2])]
		for k in range(10,-1,-1):
			var t=k*.1
			path.append(Vector3(x,lerpf(-15.63,bay[1],t),lerpf(level,bay[2],t*(.94+.18*t-.12*t*t))))
		path.append(Vector3(x,-10.,level))
		paths["bay_%s"%x]=path
	paths["lower_walk"]=[Vector3(-35.,-5.,0),Vector3(-7.,-5.,0)]
	paths["west_stair"]=[Vector3(-37.35,-3.32,0),Vector3(-39.18,-3.32,0),Vector3(-39.18,-3.94,0),
		Vector3(-39.18,-8.74,2.865588),Vector3(-39.18,-9.59,2.865588),Vector3(-37.48,-9.59,2.855292)]
	paths["east_turn"]=[Vector3(36.,-8.,0),Vector3(40.84,-8.,-.02),Vector3(40.84,-10.34,.042),Vector3(41.4,-13.55,.12),Vector3(41.4,-14.45,.206),Vector3(41.4,-14.95,.28)]
	paths["east_path"]=[Vector3(41.4,-13.55,.12),Vector3(41.48,-12.34,.068),Vector3(41.52,-10.34,.042),Vector3(42.,-8.13,-.022),Vector3(42.45,-5.128,-.35),Vector3(42.45,-3.75,-.51),Vector3(42.45,-2.88,-.67)]
	# Walk the boarding strips on either side of the platform furniture.
	for v in [16.97,23.64,29.73,41.01,46.65]:
		paths["boarding_%s"%v]=[Vector3(-40.,v,1.083),Vector3(20.,v,.818)]
	for k in paths:
		await walk(k,paths[k])
		paths[k].reverse()
		await walk(k+"_back",paths[k])
	var entries=world.get_node("places").entries
	var checked=0
	for door in entries.leaves:
		var info=entries.leaves[door]
		if info[0].distance_to(Station.ORIGIN)>36. or absf(info[0].y-88.3)>.02:continue
		entries.tick(at(0.,-80.,1.51),1.)
		var mesh=door.get_child(0)
		if (mesh.global_transform*mesh.get_aabb()).get_center().distance_to(info[0])>3.5:failures+=1
		entries.tick(info[0]+Vector3.UP,1.)
		if info[6]<.99:failures+=1
		checked+=1
	print("checked leaves ",checked)
	# Six sliding pairs. The rear arch has no leaves.
	if checked!=12:failures+=1
	print("FAILURES ",failures)
	world.queue_free()
	for i in 4:await process_frame
	quit(1 if failures else 0)
