extends SceneTree
const CASES=[["open",21657.,6211.,.355],["south",22122.,6142.,.245],["garden",22096.,6229.,.35],["outer",22341.,6298.,.075],["edge",22416.,6315.,0.],["margin",21933.,6274.,.66]]
var bad:=0
func _initialize():defer.call_deferred()
func defer():
	var world=load("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var places=world.get_node("places")
	var walk=world.walk
	var snow=world.kasa_snow
	assert(not snow.pixels.is_empty())
	for r in CASES:
		var x:float=r[1]
		var z:float=r[2]
		var eye:=Vector3(x,world.height_at(x,z)+1.51,z)
		walk.enter(eye)
		for t in 900:
			await process_frame
			if t>12 and not places.waiting_at(eye) and places.uploading.is_empty() and places.results.is_empty() and places.work.is_empty():break
		walk.refresh()
		for t in 3:await physics_frame
		var depth:float=snow.depth(x,z)
		print("DEPTH ",r[0]," (",x,", ",z,") ",depth," ground ",world.height_at(x,z))
		if absf(depth-r[3])>.001:bad+=1
		if r[0] not in ["edge","margin"]:
			walk.foot=Vector3(x-1.,world.height_at(x-1.,z),z)
			walk.foot.y=walk.ground(walk.foot)
			var done:=0
			var max_rise:=0.
			var max_dip:=0.
			for direction in [1.,-1.]:
				for j in 50:
					var prev:float=walk.foot.y
					if not walk.advance(Vector3(.04*direction,0.,0.)):break
					var floor_y:float=world.height_at(walk.foot.x,walk.foot.z)
					max_dip=maxf(max_dip,floor_y-walk.foot.y)
					max_rise=maxf(max_rise,absf(walk.foot.y-prev))
					done+=1
			print("TRIP ",r[0]," ",done,"/100 peak ",snappedf(max_rise,.0001)," sink ",snappedf(max_dip,.0001))
			if done!=100 or max_dip>.12:bad+=1
		walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	print("FAILURES ",bad)
	quit(1 if bad else 0)
