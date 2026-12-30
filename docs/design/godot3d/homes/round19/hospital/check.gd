extends SceneTree

class Atlas:
	extends Node3D
	func height_at(_x,_z):return -500.

func _initialize():
	call_deferred("run")

func run():
	var world:=Atlas.new()
	root.add_child(world)
	var interiors:=preload("res://town/interiors.gd").new()
	interiors.setup(world,"star")
	var plan=interiors.index.filter(func(q):return q[0]=="2350")[0]
	interiors._bind(plan,world)
	var house:Node3D=interiors.occupants["2350"]
	var gates=house.get_node("Hospital")
	var walker=preload("res://terrain/footpath.gd").new(world)
	# Include the same boxes that foot navigation would add on approach.
	var keep:={}
	for item in house.get_children():
		if item is MeshInstance3D:
			if item.position.distance_to(Vector3(5.4,0,-19.97))<.001:
				print("Rack extents ",item.transform*item.get_aabb()," world centre ",item.global_position)
			walker.foot=item.global_transform*item.get_aabb().get_center()
			walker._nearby(item,keep,true)
	print("Furniture colliders ",keep.size())
	var counts:=[0,0,0,0]
	var clear:=[0,0,0,0]
	await physics_frame
	await physics_frame
	for row in gates.openings:
		var pos:Vector3=house.to_global(row[0].origin)
		counts[row[2]]+=1
		if walker.barrier(pos)==(row[2]<2):clear[row[2]]+=1
	print("closed/total ",clear,"/",counts)
	var visits:=0
	for entry in gates.levels:
		for d in entry[1]:
			for side in [-1.,1.]:
				var ok:=true
				for i in 49:
					var depth:float=side*(2.4-.1*i)
					gates.tick(d.center*Vector3(0,1.51,depth),1./30.)
					if absf(depth)<.5 and d.swing<.999:ok=false
				for i in 20:gates.tick(d.center*Vector3(0,1.51,-3.5*side),1./30.)
				if ok and d.swing<.001:visits+=1
	print("Bidirectional approaches ",visits,"/690")
	var total:=0
	for entry in gates.levels:
		for d in entry[1]:
			d.swing=1.
			gates.swing(d)
			total+=1
	await physics_frame
	await physics_frame
	var passed:=0
	for row in gates.openings:
		if row[2]==1:continue
		var blocked:=false
		for offset in [-.22,-.11,0.,.11,.22]:
			var center:Vector3=house.to_global(row[0]*Vector3(0,0,offset))
			var ground:float=walker.ground(center)
			if absf(ground-center.y)>.06 or walker.barrier(center):blocked=true
		if row[2]==3:
			for lane in [-1.,-.675,0.,.675,1.]:
				for i in 10:
					var point:Vector3=house.to_global(row[0]*Vector3(lane,0,-signf(row[0].origin.x)*.1*i))
					if absf(walker.ground(point)-point.y)>.06 or walker.barrier(point):blocked=true
		if not blocked:passed+=1
		else:print("blocked ",row)
	print("Open ",passed,"/",counts[0]+counts[2]+counts[3]," moving ",total)
	world.queue_free()
	await process_frame
	quit(0 if counts==[345,27,73,18] and counts==clear and passed==436 and visits==690 else 1)
