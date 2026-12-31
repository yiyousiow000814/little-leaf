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
		for i in range(1,count+1):
			var s=p.lerp(q,float(i)/count)
			# Check the 25 treads, including the raised nosing, against
			# the flight profile in rail_halls.Hall.steps.
			if label.trim_suffix("_back").begins_with("steps_") and s.x>35.95 and s.x<45.55:
				var start=minf(p.z,q.z)
				s.z=lerpf(start,5.264832,ceilf((s.x-35.95)/.384)/25.)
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

func run():
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.look_at_from_position(at(.1,-11,1.51),at(.1,0,1.51))
	world.update_lod(true)
	for i in range(180):
		if i%6==0:world.update_lod()
		await process_frame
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
