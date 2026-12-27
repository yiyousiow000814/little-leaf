extends SceneTree
var island
var q=PhysicsShapeQueryParameters3D.new()
var sites={}
var right
var front
var origin
func _initialize():
	island=load("res://shell/island.tscn").instantiate()
	start.call_deferred()
func position_at(x,v):
	return origin+right*x-front*v
func start():
	var site=JSON.parse_string(FileAccess.get_file_as_string("res://shell/shops.json")).sites.Shop12108
	origin=Vector3(site[0][0],site[0][2],site[0][1])
	right=Vector3(cos(site[1]),0,sin(site[1]))
	front=right.cross(Vector3.UP)
	root.add_child(island)
	island.set_process(false)
	await physics_frame
	await physics_frame
	q.shape=CapsuleShape3D.new()
	q.shape.radius=.50
	q.shape.height=1.96
	q.exclude=[island.body.get_rid()]
	var grid={}
	for i in range(-48,49):
		for j in range(-19,82):
			q.transform=Transform3D(Basis.IDENTITY,position_at(i*.1,j*.1+.05)+Vector3.UP*1.056)
			if island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():grid[Vector2i(i,j)]=1
	var queue=[Vector2i(0,0)]
	assert(grid.has(queue[0]))
	while queue.size():
		var p=queue.pop_back()
		if sites.has(p):continue
		sites[p]=1
		for a in [Vector2i.RIGHT,Vector2i.LEFT,Vector2i.UP,Vector2i.DOWN]:
			if grid.has(p+a):queue.append(p+a)
	var items=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../tools/shell/plans/grocery.json"))).items
	var failures=0
	for item in items:
		var rect=Rect2(item.u,item.v,item.w,item.d)
		var best=INF
		var point
		for p in sites:
			var pos=Vector2(p)*.1+Vector2(0,.05)
			if pos.y<.34 and item.v>0.:continue
			var dist=pos.distance_to(pos.clamp(rect.position,rect.end))
			if dist<best:
				best=dist
				point=pos
		if best>.85:failures+=1
		print(item.name," ",point," ",best)
	# Reach the attendant and rear exit on the open sides.
	for t in [Vector2i(0,62),Vector2i(30,81),Vector2i(-16,41),Vector2i(15,31)]:
		print("ACCESS ",t, " ",sites.has(t))
		if not sites.has(t):failures+=1
	# Real character capsule, from the front to the back of the counter.
	island.body.position=position_at(0,-1.3)+Vector3.UP*.096
	for dest in [Vector2(0,.81),Vector2(1.56,2.56),Vector2(1.52,3.75),Vector2(1.85,4.91),Vector2(1.53,6.94),Vector2(0,6.94),Vector2(0,6.09)]:
		var distance=INF
		for step in range(132):
			var delta=position_at(dest.x,dest.y)-island.body.position
			delta.y=0.
			distance=delta.length()
			if distance<.04:break
			island.body.velocity=delta.normalized()*1.8+Vector3.DOWN*2.
			island.body.move_and_slide()
			await physics_frame
		print("COUNTER ",dest," ",distance)
		if distance>.05:failures+=1
	for sign_dir in [1.,-1.]:
		island.body.position=position_at(3.,8.15-sign_dir*1.01)+Vector3.UP*.054
		for n in range(76):
			island.cam.position=island.body.position+Vector3.UP*1.625
			island.weather(.016*n)
			island.body.velocity=-front*sign_dir*2.13+Vector3.DOWN*2.
			island.body.move_and_slide()
			await physics_frame
		var extent=-(island.body.position-origin).dot(front)
		print("REAR ",sign_dir," ",extent)
		if (extent-8.15)*sign_dir<.82:failures+=1
	print("GRID ",sites.size()," FAIL ",failures)
	quit(1 if failures else 0)
