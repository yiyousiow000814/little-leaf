extends SceneTree
## Board each lift from the lower landing through its actual moving doors.
func _initialize():
	call_deferred("run")

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.position=Vector3(14275,87.5,8205)
	world.update_lod(true)
	var station=world.get_node("OasisStation").station
	var walk=world.walk
	walk.enabled=true
	var successes=0
	Engine.time_scale=4.
	for i in range(1,4):
		var lift=station.get_node("电梯_%d"%i)
		walk.foot=lift.get_node("厅门口_0/盒").global_position-Vector3.UP
		for j in 90:
			await physics_frame
			if lift.gap>=1.:break
		if lift.gap<1.:
			print("did not open ",i," ",walk.foot)
			continue
		var goal=lift.global_position
		var direction=(goal-walk.foot).normalized()
		for j in 43:
			await physics_frame
			if not walk.advance(direction*.05):break
		if walk.foot.distance_to(goal)>.12:
			print("entry blocked ",i," ",walk.foot," ",goal)
			continue
		for j in 210:
			await physics_frame
			var y=walk.ground(walk.foot)
			if absf(y-walk.foot.y)<walk.STEP:walk.foot.y=y
			if lift.level==1 and lift.gap>=1.:break
		print("lift ",i," ",walk.foot," ",lift.level," ",lift.gap)
		if lift.level==1 and lift.gap>=1. and absf(walk.foot.y-goal.y-lift.rise)<.02:successes+=1
	Engine.time_scale=1.
	world.queue_free()
	for i in 4:await process_frame
	quit(0 if successes==3 else 1)
