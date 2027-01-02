extends SceneTree
## Compare the static layer-8 shape with visible triangles in both shipped
## scenes. Moving door panels are deliberately outside this shape.
const DECKS := preload("res://terrain/boats/decks.gd")

var body:Node3D
var visual := TriangleMesh.new()
var points := []
var contacts := []
var failures := 0

func _initialize():
	run.call_deferred()

func sample(section:String,x:float,y:float,z:float,axis:=Vector3.UP):
	points.append([section,Vector3(x,y,z),axis])

func prepare():
	for side in [-1.,1.]:
		for x in [-3.92,-2.72,-1.92,-.72,.08,1.28,2.13,3.15]:
			for z in [1.01,1.60]:sample("cushion",x,2.029,z*side)
		for x in [-3.32,-1.32,.68]:
			sample("table",x,2.308,1.69*side) # Clear of the small paper stack.
			sample("pedestal",x,1.93,1.28*side,Vector3.FORWARD*side)
		for x in [-4.365,-.325,1.715]:
			sample("aisle_pole",x,2.36,.625*side,Vector3.FORWARD*side)
		for i in 7:
			var x := -6.+1.457*i
			sample("aisle_beam",x,3.777,.04*side,Vector3.DOWN)
			sample("window_beam",x,3.71,1.88*side,Vector3.DOWN)
		for i in 4:sample("upper_bench",-4.45+1.25*i,4.46,1.35*side)
		sample("threshold",-5.78,1.56,2.35*side)
		sample("side_deck",-3.25,1.33,2.24*side)
		sample("foredeck",6.08,1.78,.89*side)
		sample("aft_deck",-8.15,1.38,1.03*side)
	for z in [.365,.98,1.60]:sample("entry_bench",-6.33,2.085,z)
	for i in 12:sample("stair",-8.85+.19*i+.12,1.673+.213*i,1.415)
	for i in 20:sample("cabin_floor",-5.59+i*.48,1.58,.23)
	for i in 14:sample("sun_deck",-6.32+i*.54,4.02,.29)
	sample("helm_floor",1.53,4.055,.09)
	sample("helm_beam",1.83,6.095,.09,Vector3.DOWN)
	sample("helm_seat",2.47,4.736,0)
	sample("helm",3.35,4.895,1.15)
	sample("chart_desk",1.42,4.85,-.75)
	sample("aft_rail",-8.92,2.11,.20,Vector3.RIGHT)
	sample("stair_rail",-8.868,2.28,.87,Vector3.LEFT)

func compare(space:PhysicsDirectSpaceState3D,angle:float,model:String):
	var errors := {}
	for row in points:
		var pos:Vector3=row[1]
		var v:Vector3=row[2]*.068
		var point=visual.intersect_segment(pos+v,pos-v)
		var hit=space.intersect_ray(PhysicsRayQueryParameters3D.create(
			body.to_global(pos+v),body.to_global(pos-v),8))
		if point==null or point.is_empty() or hit.is_empty():
			print("MISSING ",row," visual ",point," hit ",hit)
			failures+=1
			continue
		var contact:=body.to_local(hit.position)
		var gap:=contact.distance_to(point.position)
		if gap>.02:
			print("GAP ",row," visual ",point.position," physics ",contact," err ",gap)
			failures+=1
		errors[row[0]]=maxf(errors.get(row[0],0.),gap)
		contacts.append(model+","+"%s,%.3f,%.4f,%.4f,%.4f,%.6f"%[row[0],angle,pos.x,pos.y,pos.z,gap])
	print(model," angles=",angle," points=",points.size()," sections=",errors.size()," gaps=",failures)

func aisle(space:PhysicsDirectSpaceState3D):
	var q:=PhysicsShapeQueryParameters3D.new()
	var shape:=CapsuleShape3D.new()
	shape.radius=.28
	shape.height=1.94
	q.shape=shape
	q.collision_mask=8
	for side in [-1.,1.]:
		for i in 181:
			var p:=Vector3(-5.45+i*.05,1.58+.97+.01,.29*side)
			q.transform=body.global_transform*Transform3D(Basis.IDENTITY,p)
			if not space.intersect_shape(q,1).is_empty():
				print("OCCUPIED ",p)
				failures+=1

func survey():
	# Source-only measurements. These ribs remain visible on the current
	# model and the staircase cannot be reached around the first post.
	var bench:=visual.intersect_segment(Vector3(-5.79,1.77,1.88),Vector3(-6.33,1.77,1.88))
	print("inside_entry_m=%.4f"%[-5.25-bench.position.x])
	var behind:=Vector3(-8.89,2.11,.87)
	var rail:=visual.intersect_segment(behind,behind+Vector3.LEFT*.20)
	var post:=visual.intersect_segment(behind,behind+Vector3.RIGHT*.20)
	var aft:=visual.intersect_segment(Vector3(-8.88,1.5,1.415),Vector3(-8.88,1.2,1.415))
	var first:=visual.intersect_segment(Vector3(-8.73,1.8,1.415),Vector3(-8.73,1.6,1.415))
	var floor_point:=visual.intersect_segment(Vector3(1.83,4.1,.09),Vector3(1.83,3.99,.09))
	var overhead:=visual.intersect_segment(Vector3(1.83,6.,.09),Vector3(1.83,6.2,.09))
	print("stern_gap_m=%.4f rise_m=%.4f helm_clearance_m=%.4f"%[
		post.position.x-rail.position.x,first.position.y-aft.position.y,overhead.position.y-floor_point.position.y])

func apertures(space:PhysicsDirectSpaceState3D):
	var q:=PhysicsShapeQueryParameters3D.new()
	var shape:=BoxShape3D.new()
	q.shape=shape
	q.collision_mask=8
	# A small tolerance inside the four finished openings checks that the
	# static collision leaves each moving door's passage unobstructed.
	for opening in [
		[Vector3(-5.79,2.59,-2.),Vector3(1.06,2.,.08)],
		[Vector3(-5.79,2.59,2.),Vector3(1.06,2.,.08)],
		[Vector3(-6.60,2.59,-.92),Vector3(.08,2.,.93)],
		[Vector3(1.12,5.0375,0.),Vector3(.08,1.945,.86)]]:
		shape.size=opening[1]
		q.transform=body.global_transform*Transform3D(Basis.IDENTITY,opening[0])
		if not space.intersect_shape(q,1).is_empty():
			print("DOOR FRAME CONTACT ",opening[0])
			failures+=1

func coach():
	for side in [-1.,1.]:
		for z in [1.02,1.56]:sample("flip_up",-6.3,1.97,z*side)
		sample("swivel",3.10,1.943,1.32*side)
		sample("sill",-5.33,1.45,2.43*side)
		for point in [[-3.00,.105],[-2.45,.161],[-1.89,.16],[-1.30,.12],[-.76,.04],
				[-.21,-.065],[.36,-.13],[.90,-.16],[1.47,-.15],[2.,-.08]]:
			sample("woven_bench",point[0],1.933,point[1]+side*.33)
		for i in 12:sample("coach_floor",-5.4+.65*i,1.48,1.25*side)
	sample("pilot",4.15,2.06,0.)
	sample("back_deck",-7.8,1.45,-.42)

func liner():
	for i in 14:sample("companionway",-9.38+i*.232,2.829+i*.209,2.66)
	for i in 19:sample("hold_floor",-12.8+i*.88,2.62,.78)
	for i in 10:sample("lounge_beam",-9.30+15.1*i/9.,7.805,.59,Vector3.DOWN)
	for x in [-4.75,-2.83,-1.55,.33]:
		for z in [1.74,2.59]:sample("sofa",x,6.004,z)
	for side in [-1.,1.]:
		for x in [2.55,4.30]:
			for z in [1.45,2.55]:
				sample("armchair",x,6.006,side*(z if x<3. else z-.1))
	for x in [-8.20,-7.30,-6.40]:sample("stool",x,6.296,-1.18)
	sample("bar",-7.2,6.57,-1.66)
	sample("platform",-3.15,5.885,-1.44)
	sample("lounge_counter",6.17,6.085,.22)
	sample("wheelhouse",3.,10.74,.18)
	sample("lounge_sill",-9.65,5.50,-3.67)
	sample("landing",-6.204,5.519,2.66)
	sample("quarterdeck",-14.5,2.596,.21)

func run():
	for model in ["共用_小渡轮","星川_水上巴士","共用_渡轮"]:
		var names:=["m16_0","cabin"]
		match model:
			"星川_水上巴士":names=["m05_0","m05_room"]
			"共用_渡轮":names=["m20_0","m20_room"]
		var faces:=PackedVector3Array()
		for path in names:
			var scene=load("res://terrain/boats/"+path+".scn").instantiate()
			var mesh:MeshInstance3D=scene.get_node("船身")
			faces.append_array(mesh.transform*mesh.mesh.get_faces())
			scene.free()
		visual=TriangleMesh.new()
		assert(visual.create_from_faces(faces))
		points.clear()
		match model:
			"共用_小渡轮":
				prepare()
				survey()
			"星川_水上巴士":coach()
			"共用_渡轮":liner()
		body=Node3D.new()
		root.add_child(body)
		DECKS.attach(body,model)
		body.position=Vector3(24591,72.744,10710)
		for angle in [0.,.053]:
			body.rotation=Vector3(angle,1.42,-angle)
			await physics_frame
			await physics_frame
			compare(root.world_3d.direct_space_state,angle,model)
			if model=="共用_小渡轮":
				aisle(root.world_3d.direct_space_state)
				apertures(root.world_3d.direct_space_state)
		body.free()
	if not OS.get_environment("DECK_REPORT").is_empty() and failures==0:
		var f:=FileAccess.open(OS.get_environment("DECK_REPORT"),FileAccess.WRITE)
		f.store_line("model,section,angle_rad,x,y,z,gap_m")
		for line in contacts:f.store_line(line)
		f.close()
	print("contacts=",contacts.size()," aisle=724 apertures=8 failures=",failures)
	quit(1 if failures else 0)
