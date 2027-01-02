extends "v7.gd"

# Local constant offsets only. Require continuous deck under both outer edges.
func support(p):
	var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.22,p-Vector3.UP*.22,9)
	var h=world.get_world_3d().direct_space_state.intersect_ray(q)
	return not h.is_empty() and str(h.collider.get_path()).contains("/Pavement/") and abs(h.position.y-p.y)<.13

func test(center,tangent,shift,side,span):
	var normal=tangent.cross(Vector3.UP)
	var start=center+normal*shift-tangent*side*span
	var ray=PhysicsRayQueryParameters3D.create(start+Vector3.UP*1.6,start-Vector3.UP*1.6,9)
	var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
	if h.is_empty() or not str(h.collider.get_path()).contains("/Pavement/"):return "start"
	walk.foot=h.position
	if walk.barrier(walk.foot):return "occupied"
	for i in range(roundi(span*50.)+1):
		if i>0 and not walk.advance((start+tangent*side*.04*i-walk.foot).slide(Vector3.UP)):return "block"
		for delta in [-.185,0.,.185]:
			if not support(walk.foot+normal*delta):return "edge"
	return "clear"

func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	var routes=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[1]))
	for row in JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[2])):
		if OS.get_cmdline_user_args().size()>3 and row[0]!="沿街_3":continue
		var center=Vector3(row[1],row[2],row[3])
		var points=routes[row[0]]
		var tangent=Vector3.ZERO
		var best=INF
		for i in range(1,points.size()):
			var a=Vector3(points[i-1][0],center.y,points[i-1][1])
			var b=Vector3(points[i][0],center.y,points[i][1])
			var dist=Geometry3D.get_closest_point_to_segment(center,a,b).distance_to(center)
			if dist<best:
				best=dist
				tangent=(b-a).normalized()
		if not await ready_at(center):quit(2);return
		var span=1.6 if OS.get_cmdline_user_args().size()>3 else 5.
		var wins=[]
		var kinds={}
		for i in range(-14,15):
			var shift=i*.1
			var reason=test(center,tangent,shift,1,span)
			if reason=="clear":reason=test(center,tangent,shift,-1,span)
			if reason=="clear":wins.append(shift)
			kinds[reason]=kinds.get(reason,0)+1
		print("BYPASS ",row[0]," ",center," tangent ",tangent," offsets ",wins," counts ",kinds)
	walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	quit()
