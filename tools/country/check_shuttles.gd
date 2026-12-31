extends SceneTree
var world
var walk
var bus
var pose:Transform3D

func _initialize():call_deferred("run")

# Feet follow each tread separately. Probe the full shoulder and head
# width up to 1.96 m, above the risers, in addition to the walking capsule.
var clearance=PhysicsShapeQueryParameters3D.new()
func tall():
	clearance.transform=Transform3D(pose.basis,walk.foot+pose.basis.y*1.28)
	return world.get_world_3d().direct_space_state.intersect_shape(clearance,1).is_empty()

func traverse(x,z,check_height=true):
	var target=pose*Vector3(x,0.,z)
	var dist=Vector2(target.x-walk.foot.x,target.z-walk.foot.z).length()
	var start=walk.foot
	var steps=ceili(dist/.035)
	for i in range(1,steps+1):
		var diff=start.lerp(target,float(i)/steps)-walk.foot
		diff.y=0.
		if not walk.advance(diff):
			print("BLOCK ",pose.affine_inverse()*walk.foot," ground ",walk.ground(walk.foot+diff)-walk.foot.y)
			return false
		if check_height and not tall():
			print("HEAD OR SHOULDER ",pose.affine_inverse()*walk.foot)
			return false
	return true

func free_volume(at:Vector3, size:Vector3):
	var probe=PhysicsShapeQueryParameters3D.new()
	probe.shape=BoxShape3D.new()
	probe.shape.size=size
	probe.transform=Transform3D(Basis.IDENTITY,at)
	probe.collision_mask=8
	return world.get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty()

func sit_clear(seat):
	var hip=Vector3(seat[0],seat[1],seat[2])
	var ahead=Vector3(seat[4] if seat.size()>4 else 0.,0.,seat[3])
	# Measure the cushion itself. A matching list of sit points alone can
	# hide raised seats or wheel covers poking through the upholstery.
	for depth in [.035,.12]:
		var at=hip+ahead*depth
		var ray=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.09,at-Vector3.UP*.1,8)
		var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit.is_empty() or absf(hit.position.y-hip.y)>.003:return false
	var side=absf(ahead.x)>.5
	var head=Vector3(.22,.43,.28) if side else Vector3(.28,.43,.22)
	var legs=Vector3(.61,.221,.36) if side else Vector3(.36,.221,.61)
	# One metre seated height, and no barrier across the knee line for
	# the first 90 cm ahead. The head stays forward of the seat back.
	return free_volume(hip+Vector3.UP*.785+ahead*.062,head) and free_volume(hip+ahead*.595+Vector3.UP*.095,legs)

func run():
	clearance.shape=BoxShape3D.new()
	clearance.shape.size=Vector3(.60,1.36,.44)
	clearance.collision_mask=8|16|1
	world=Node3D.new()
	root.add_child(world)
	var floor_body=StaticBody3D.new()
	var base=CollisionShape3D.new()
	base.shape=BoxShape3D.new()
	base.shape.size=Vector3(20,.1,20)
	base.position.y=-.05
	floor_body.add_child(base)
	world.add_child(floor_body)
	walk=preload("res://terrain/footpath.gd").new(world)
	var fleet=preload("res://terrain/fleet/road.gd").new()
	var failed=[]
	var seats=0
	var gates=0
	var n=0
	for key in fleet.records:
		if not key.begins_with("b_"):continue
		n+=1
		var data=fleet.records[key]
		var car=fleet.mount(world,key,Transform3D.IDENTITY,219)
		var bounds=car.get_aabb()
		for j in 3:assert(absf(bounds.size[j]-data.dimensions[j])<.001)
		walk.foot=Vector3.ZERO
		walk._nearby(car,{})
		bus=walk.attached[car.get_instance_id()]
		pose=bus.global_transform
		await physics_frame
		await physics_frame
		var ok=true
		for h in [1.45,1.96]:
			if bus.grip_at(Vector3(-.29,.517,data.gates[-1][0]),h)==null or bus.grip_at(Vector3(-1.9,0.,0.),h)!=null:
				print(key," invalid pole reach ",h)
				ok=false
			for loop in data.grips:
				var p=Vector3(.14*signf(loop[0]),.517,loop[2])
				if bus.grip_at(p,h)==null:
					print(key," unreachable grip ",loop,h)
					ok=false
		for pair in data.gates:
			var z=(pair[0]+pair[1])*.5
			if pair[0]<-1.:z+=.093
			walk.foot=Vector3(-1.87,0.,z)
			if not walk.barrier(Vector3(-data.dimensions[0]*.44,.28,z)):
				print(key," bad shut door")
				ok=false
			for i in 12:bus.approach(walk.foot,.08)
			await physics_frame
			await physics_frame
			if not traverse(-.102,z) or not traverse(0.,z):
				print(key," failed door ",z)
				ok=false
			else:gates+=1
			for seat in data.seats:
				if not traverse(0.,seat[2]) or not traverse(signf(seat[0])*.088,seat[2],false):
					print(key," blocked seat ",seat)
					ok=false
					break
				var chosen=bus.closest(walk.foot)
				if chosen!=seat:
					print(key," wrong seat ",seat)
					ok=false
				if pair==data.gates[0]:
					if absf(seat[1]-data.seats[0][1])>.001 or not sit_clear(seat):
						print("FIT ",key," ",seat)
						ok=false
					seats+=1
				if not traverse(0.,seat[2],false):ok=false
			if not traverse(0.,z) or not traverse(-1.87,z):
				print(key," exit ",z)
				ok=false
			for i in 30:bus.approach(Vector3(-5.,0.,z),.08)
			await physics_frame
		if not ok:failed.append(key)
		walk.attached.clear()
		car.free()
		await physics_frame
	print("TESTED ",n," vehicles ",gates," doors ",seats," seats. Failed ",failed)
	world.free()
	quit(0 if failed.is_empty() and n==16 else 1)
