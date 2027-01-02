extends SceneTree
const Driver = preload("res://traffic/left_traffic.gd")

func _initialize() -> void:
	var driver = Driver.new()
	driver.load_map()
	var total := 0
	var shared := 0
	var driven := 0
	for id in driver.blocked:
		assert(not driver.enter(id,false,1))
	for id in driver.roads:
		var forward = driver.lane(id,false)
		var backward = driver.lane(id,true)
		assert(forward.size() >= 2 and backward.size() >= 2)
		var travel = forward[1] - forward[0]
		assert(travel.cross(backward[-1] - forward[0]) > 0.0, id)
		assert(driver.enter(id,false,1))
		assert(driver.enter(id,false,2))
		driver.leave(id,1)
		assert(driver.enter(id,true,3) != bool(driver.roads[id].shared))
		driver.leave(id,2)
		assert(driver.enter(id,true,3))
		driver.leave(id,3)
		assert(driver.claims.is_empty())
		if driver.roads[id].shared:
			shared += 1
		total += 1
		for reverse in [false,true]:
			var points = backward if reverse else forward
			var path = driver.track(id,reverse)
			var length := path.get_baked_length()
			assert(length >= 4.0,id)
			var pose = [points[0].x,points[0].y,(points[1]-points[0]).angle()]
			var speed := 0.0
			var stop := length-1.5
			for tick in int(length*12+150):
				var current := Vector2(pose[0],pose[1])
				var s := path.get_closest_offset(current)
				var goal := path.sample_baked(minf(s+1.45,length))
				speed = Driver.approach(speed,3.6,stop-s,1./30.)
				Driver.advance(pose,speed/30.,Driver.steering(pose,goal,2.1),2.1)
				assert(current.distance_to(path.sample_baked(s)) < .46,id)
				if tick>4 and speed==0.0:
					assert(abs(stop-s-1.2)<.25,id)
					driven += 1
					break
			assert(speed==0.0,id)
	assert(driven == 2*total)
	print("Checked ",total," segments including ",shared," alternating. Full link drives ",driven)
	quit()
