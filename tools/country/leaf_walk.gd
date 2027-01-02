extends SceneTree
## Walk the two supplied through lifts, including thresholds on both landings.
func _initialize():
	call_deferred("run")

func line(walk,goal):
	for j in 4900:
		var delta=goal-walk.foot
		delta.y=0.
		if delta.length()<.022:return absf(walk.foot.y-goal.y)<.1
		if not walk.advance(delta.limit_length(.04)):
			var pt=walk.foot+delta.limit_length(.04)
			print("ground ",walk.ground(pt)," barrier ",walk.barrier(pt))
			for hit in walk.world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3):print(hit.collider.get_path()," ",hit.shape)
			print("blocked at ",walk.foot," toward ",goal)
			return false
	return false

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.position=Vector3(9333,71,7115)
	world.update_lod(true)
	for j in 70:
		if j%5==0:world.update_lod()
		await process_frame
	var station=world.get_node("LeafStation").station
	var walk=world.walk
	walk.enabled=true
	var successes=0
	Engine.time_scale=4.
	for i in [1,2]:
		var lift=station.get_node("电梯_%d"%i)
		for floor in [0,1]:
			var start=lift.get_node("厅门口_%d/CollisionShape3D"%floor).global_position-Vector3.UP
			var end=lift.get_node("厅门口_%d/CollisionShape3D"%(1-floor)).global_position-Vector3.UP
			var cabin=lift.global_position+Vector3.UP*floor*lift.rise
			print("lift ",i," ",start," ",cabin," ",end)
			walk.foot=start
			for j in 115:
				await physics_frame
				if lift.level==floor and lift.gap>=1.:break
			if lift.gap<1. or not line(walk,cabin):break
			for j in 300:
				await physics_frame
				var y=walk.ground(walk.foot)
				if absf(y-walk.foot.y)<walk.STEP:walk.foot.y=y
				if lift.level!=floor and lift.gap>=1.:break
			await physics_frame
			print("arrival ",walk.foot," ",lift.level," ",lift.gap)
			if lift.level==floor or lift.gap<1. or not line(walk,end):break
			successes+=1
	var routes=[
		[Vector3(9301,70.1,7115),Vector3(9301,70.1,7108),Vector3(9307.3,70.1,7108),Vector3(9307.3,70.1,7127.2),Vector3(9301,70.1,7127.2),Vector3(9301,70.1,7115)],
		[Vector3(9294.7,70.1,7115),Vector3(9299.4,70.1,7115),Vector3(9300,70.1,7111),Vector3(9305,70.1,7109.55),Vector3(9312,70.1,7109.55),Vector3(9326,70.1,7111),Vector3(9345,70.1,7111),Vector3(9355,70.1,7109),Vector3(9368,70.236,7109)],
		[Vector3(9313.2,70.1,7115),Vector3(9313.2,65.1,7129)],
		[Vector3(9333.27,70.1,7115),Vector3(9333.27,65.25,7129)],
		[Vector3(9316,65.1,7160),Vector3(9316,70.3,7172),Vector3(9333.83,70.3,7172),Vector3(9333.83,65.25,7186)],
		[Vector3(9319.4,65.1,7062),Vector3(9319.4,65.1,7179)],
		[Vector3(9329,65.25,7062),Vector3(9329,65.13,7202)]]
	for route in routes:
		for direction in 2:
			walk.foot=route[0]
			walk.refresh()
			await physics_frame
			if route[0].x<9300:
				for z in [7083,7099,7115,7125,7148]:
					var h=[]
					for x in [9295.3,9295.7,9296.1]:
						h.append(snappedf(walk.ground(Vector3(x,70.1,z)),.001))
					print("pave ",z," ",h)
					for y in h:
						if absf(y-70.1)>.01:successes-=1
			var passed=true
			for target in route.slice(1):
				if not line(walk,target):
					passed=false
					break
			print("path ",route[0]," ",passed," ",walk.foot)
			if passed:successes+=1
			route.reverse()
	# A single unrestricted crossing would also let the walker pass through
	# walls. Probe closed gates, the ticket counter and the platform ends.
	var stops=[
		[9295.1,70.1,7111.5],[9302.16,70.1,7097.8],[9309.85,70.1,7110.27],
		[9366.,70.1,7105.1],[9366.,70.1,7112.9],[9340.,70.1,7115.96],
		[9318.,65.1,7060.65],[9330.,65.25,7060.65],[9319.,65.1,7180.65],
		[9330.,65.1,7203.95]]
	for pt in stops:
		if not walk.barrier(Vector3(pt[0],pt[1],pt[2])):
			print("open ",pt)
			successes-=1
	Engine.time_scale=1.
	world.queue_free()
	for i in 4:await process_frame
	quit(0 if successes==4+2*routes.size() else 1)
