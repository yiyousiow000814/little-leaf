extends SceneTree
var island
var errors=0
var origin
var right
var front
func _initialize():
	island=load("res://shell/island.tscn").instantiate()
	start.call_deferred()

func pos(x,v):
	return origin+right*x-front*v

func start():
	root.add_child(island)
	island.set_process(false)
	await physics_frame
	await physics_frame
	var q=PhysicsShapeQueryParameters3D.new()
	q.shape=CapsuleShape3D.new()
	q.shape.radius=.5 if "--wide" in OS.get_cmdline_user_args() else island.body.get_child(0).shape.radius
	q.shape.height=island.body.get_child(0).shape.height
	q.exclude=[island.body.get_rid()]
	for key in ["grill","button"]:
		var plan=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../tools/shell/plans/"+key+".json")))
		var m=plan["地图位置"]
		origin=Vector3(m["门面正中"][0],m["一楼地面海拔"],m["门面正中"][1])
		right=Vector3(m["往右一米"][0],0,m["往右一米"][1]).normalized()
		front=right.cross(Vector3.UP)
		var r=2 if key=="grill" else 1
		var grid={}
		var sites={}
		for i in range(-62*r,106 if key=="button" else 61*r):
			for j in range(-23*r,101*r if key=="grill" else 81):
				q.transform=Transform3D(Basis.IDENTITY,pos(i*.1/r,j*.1/r)+Vector3.UP*(q.shape.height*.5+.046))
				if island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():grid[Vector2i(i,j)]=1
		var queue=[Vector2i.ZERO]
		while queue.size():
			var p=queue.pop_back()
			if sites.has(p) or not grid.has(p):continue
			sites[p]=1
			for a in [Vector2i.RIGHT,Vector2i.LEFT,Vector2i.UP,Vector2i.DOWN]:
				var n=p+a
				if grid.has(n) and not sites.has(n):queue.append(n)
		for item in plan.items:
			var rect=Rect2(item.u,item.v,item.w,item.d)
			var best=INF
			var point
			for p in sites:
				var v=Vector2(p)*.1/r
				if item.v>0 and v.y<.32:continue
				if key=="grill" and item.v>0 and v.distance_to(Vector2(0,5))>4.58:continue
				if key=="button" and item.v>0 and item.u<5 and (abs(v.x)>5.42 or v.y>7.68):continue
				var d=v.distance_to(v.clamp(rect.position,rect.end))
				if d<best:
					best=d
					point=v
			if best>.85:errors+=1
			print(key," ",item.name," ",point," ",best)
		for p in ([Vector2i(0,73),Vector2i(0,65),Vector2i(0,35),Vector2i(-32,56),Vector2i(38,53)] if key=="grill" else [Vector2i(55,49),Vector2i(86,45),Vector2i(-39,56),Vector2i(12,53)]):
			p=p*r
			var near=Vector2i.ZERO
			for w in sites:
				if w.distance_to(p)<near.distance_to(p):near=w
			print("POINT ",p," ",sites.has(p)," nearest ",near)
			if not sites.has(p):errors+=1
		if key=="button":
			# Walk the central route, checking both leaf tips as the camera approaches.
			var clearance=INF
			for step in range(131):
				var at=pos(0,-4.+step*.05)
				island.body.position=at
				island.cam.position=at+Vector3.UP*1.625
				island.animate_shops(step/30.)
				for spec in island.mechanisms:
					if spec[3] not in ["left","right"]:continue
					var hinge=spec[1]
					var inner=spec[0].transform*(hinge+right*(1.16 if spec[3]=="left" else -1.16))
					clearance=minf(clearance,at.distance_to(Geometry3D.get_closest_point_to_segment(at,hinge,inner)))
			print("Leaf centerline clearance ",clearance)
			if clearance<.61:errors+=1
			island.walking=true
			island.body.position=pos(-1.6,3.09)
			island.cam.position=island.body.position+Vector3.UP*1.625
			var action=InputEventKey.new()
			action.pressed=true
			action.keycode=KEY_E
			island._unhandled_input(action)
			island.tray_angle=island.tray_goal
			island.animate_shops(1.2)
			for spec in island.mechanisms:
				if spec[3]=="carousel":
					print("Tray angle ",rad_to_deg(island.tray_goal)," drift ",(spec[0].transform*spec[1]).distance_to(spec[1]))
					if abs(island.tray_goal-PI/6.)>.001 or (spec[0].transform*spec[1]).distance_to(spec[1])>.004:errors+=1
			island.walking=false
			island.animate_shops(1.21)
		island.body.position=pos(0,-1.31)+Vector3.UP*.084
		for n in range(98):
			island.body.velocity=-front*1.74+Vector3.DOWN*2.
			island.body.move_and_slide()
			await physics_frame
		var delta=island.body.position-origin
		print(key," walked in ",-front.dot(delta)," rise ",delta.y)
		if -front.dot(delta)<.81 or abs(delta.y)>.18:errors+=1
	print("FAIL ",errors)
	quit(1 if errors else 0)
