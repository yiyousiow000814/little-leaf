extends SceneTree
# Run headless with --fixed-fps 60. Only this instance receives the overrides.
const STREAMS = ["island", "shops", "homes"]
const TOL = .004 # Four millimetres at survey coordinates around 16 km.
var island
var sources = {}
var owners = {}
var origins = {}
var targets = {}
var rotations = {}
var spans = {}
var errors = 0
var checked_vertices = 0
var checked_groups = 0
var checked_lights = 0
var checked_collision = 0
var checked_cells = {}
var max_error = 0.

func _initialize():
	run.call_deferred()

func check(ok, label):
	if not ok:
		errors += 1
		if errors <= 16: push_error(str(label))

func vec(raw):
	return Vector3(raw[0],raw[2],raw[1])

func entry(d):
	return Vector3(d.door[0],d.base,d.door[1])

func expected(id, point):
	return targets[id] + rotations[id] * (point-origins[id])

func close_point(actual, wanted, label):
	var gap = actual.distance_to(wanted)
	max_error = maxf(max_error,gap)
	check(gap <= TOL, [label,actual,wanted,gap])

func prepare():
	for stream in STREAMS:
		var path = "res://shell/"+stream
		for file in [path+".json",path+"_owners.json",path+".bin"]:
			if not FileAccess.file_exists(file):
				push_error("Missing "+file)
				return false
		sources[stream] = JSON.parse_string(FileAccess.get_file_as_string(path+".json"))
		owners[stream] = JSON.parse_string(FileAccess.get_file_as_string(path+"_owners.json")).owners
	var ids = []
	for site in sources.homes.sites:
		ids.append(int(site.trim_prefix("Home")))
	check(ids.size()==65,"Expected all 65 homes")
	for site in sources.shops.sites:
		ids.append(int(site.trim_prefix("Shop")))
	check(ids.size()==68,"Expected three shops")
	ids.sort()
	var survey = {}
	for d in sources.island.homes:
		survey[int(d.id)] = d
	var overrides = {}
	for i in ids.size():
		var id = ids[i]
		var d = survey[id]
		var angle = -2.97 + i*.0873
		var target = Vector3(5510.5+38*(i%9),d.base+30.+i*.13,16002.25+38*floori(i/9.))
		origins[id] = entry(d)
		targets[id] = target
		rotations[id] = Basis(Vector3.UP,atan2(-d.vector[0],d.vector[1])-angle)
		overrides[id] = {"door":[target.x,target.z],"base":target.y,"angle":angle}
		for stream in (["island","homes"] if d.theme=="home" else ["shops"]):
			var owner = owners[stream].get(str(id))
			if not owner or owner.groups.is_empty():
				push_error("Missing ownership %s %d"%[stream,id])
				return false
			if stream!="island":
				check(owner.collision[1]>0 and owner.lights[1]>0,[id,"missing collision or lights"])
			for group in owner.groups:
				if not spans.has(group): spans[group] = []
				spans[group].append([id,int(owner.groups[group][0]),int(owner.groups[group][1])])
	island.relocations = overrides
	return errors==0

func compare(actual: PackedVector3Array, wanted: PackedVector3Array, label):
	if actual.size()!=wanted.size():
		check(false,[label,"vertex count",actual.size(),wanted.size()])
		return
	if actual==wanted: return
	var worst = 0.
	for i in actual.size():
		worst = maxf(worst,actual[i].distance_to(wanted[i]))
	max_error = maxf(max_error,worst)
	check(worst<=TOL,[label,"maximum error",worst])

func moved(id, raw: PackedVector3Array):
	var local = Transform3D(Basis.IDENTITY,-origins[id])*raw
	return Transform3D(rotations[id],targets[id])*local

func skip_chunk(f):
	f.get_32()
	var size = f.get_32()
	f.seek(f.get_position()+size)

func check_stream(stream):
	# Compare every owned vertex to the original binary, independent of the
	# runtime relocation implementation. Doors are evaluated fully closed.
	var f = FileAccess.open("res://shell/"+stream+".bin",FileAccess.READ)
	if stream=="island":
		skip_chunk(f)
		skip_chunk(f)
	var faces = island.chunk(f).to_vector3_array()
	for key in owners[stream]:
		var id = int(key)
		if not targets.has(id): continue
		var span = owners[stream][key].collision
		var start = int(span[0])
		var end = start+int(span[1])
		check(start%3==0 and end%3==0 and end<=faces.size(),[stream,"collision",id])
		var shifted = moved(id,faces.slice(start,end))
		for i in shifted.size(): faces[start+i] = shifted[i]
		checked_collision += shifted.size()
	# Reproduce static-body batching after applying the expected transform.
	# Include all untouched triangles so stale copies at old sites fail too.
	for i in range(0,faces.size(),3):
		var cell = Vector2i(int(faces[i].x/12),int(faces[i].z/12))
		if not checked_cells.has(cell): checked_cells[cell] = PackedVector3Array()
		checked_cells[cell].append(faces[i])
		checked_cells[cell].append(faces[i+1])
		checked_cells[cell].append(faces[i+2])
	for descriptor in sources[stream].groups:
		var key = descriptor[0]
		if not spans.has(key):
			for _j in 3: skip_chunk(f)
			continue
		var raw = island.chunk(f).to_vector3_array()
		skip_chunk(f)
		skip_chunk(f)
		var node = island.get_node_or_null(NodePath(key))
		if not node or not node is MeshInstance3D:
			check(false,["missing mesh",key])
			continue
		var actual = node.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		check(actual.size()==raw.size(),[key,"mesh size"])
		if sources.homes.doors.has(key) or "_roller" in key:
			actual = node.global_transform*actual
		for row in spans[key]:
			var id = row[0]
			var start = row[1]
			var end = start+row[2]
			check(start%3==0 and end%3==0 and end<=raw.size(),[key,id,"span"])
			compare(actual.slice(start,end),moved(id,raw.slice(start,end)),[id,key])
			checked_vertices += row[2]
			checked_groups += 1
	check(f.get_position()==f.get_length(),stream+" binary was not consumed")
	f.close()

func check_world():
	var lamps = []
	for node in island.get_children():
		if node is OmniLight3D and not island.village.lamps.has(node):
			lamps.append(node)
		if node is StaticBody3D and node.get_child_count() and node.get_child(0) is CollisionShape3D:
			var shape = node.get_child(0).shape
			if not shape is ConcavePolygonShape3D: continue
			var actual = shape.get_faces()
			var cell = Vector2i(int(actual[0].x/12),int(actual[0].z/12))
			if checked_cells.has(cell):
				compare(actual,checked_cells[cell],["static collision",cell])
				checked_cells.erase(cell)
			else:
				check(false,["unexpected static collision",cell])
	check(checked_cells.is_empty(),["missing static collision cells",checked_cells.size()])
	var offset = 0
	for stream in ["shops","homes"]:
		for key in owners[stream]:
			var span = owners[stream][key].lights
			for i in range(int(span[0]),int(span[0]+span[1])):
				var lamp = lamps[offset+i]
				close_point(lamp.global_position,expected(int(key),vec(sources[stream].lights[i][0])),[key,"light",i])
				check(island.market_lights.has(lamp)==(key=="12108"),[key,"light type",i])
				checked_lights += 1
		offset += sources[stream].lights.size()
	check(offset==lamps.size() and checked_lights==offset,"light coverage")
	for d in island.survey.homes:
		var id = int(d.id)
		if not targets.has(id): continue
		close_point(entry(d),targets[id],[id,"sill"])
		var angle = island.relocations[id].angle
		close_point(Vector3(d.vector[0],0,d.vector[1]),Vector3(-sin(angle),0,cos(angle)),[id,"facing"])

func check_doors():
	check(island.room_doors.size()==sources.homes.doors.size(),"door count")
	for door in island.room_doors:
		var key = str(door.item.name)
		var id = int(key.get_slice("_",0).trim_prefix("Home"))
		var spec = sources.homes.doors[key]
		close_point(door.pivot,expected(id,vec(spec.hinge)),key+" hinge")
		close_point(door.center,expected(id,vec(spec.center)),key+" center")
		close_point(door.focus,expected(id,vec(spec.get("focus",spec.center))),key+" focus")
		for f in [1.,.5,0.]:
			island.pose_door(door,f,false)
			var axis = rotations[id]*Vector3(cos(spec.yaw),0,sin(spec.yaw))
			var pin = expected(id,vec(spec.hinge))+axis*spec.travel*f
			var center = pin + Basis(Vector3.UP,spec.turn*f)*rotations[id]*(vec(spec.center)-vec(spec.hinge))
			close_point(door.solid.global_position,center,key+" collision")
			close_point(door.item.global_position,pin,key+" panel")
		door.goal = 0.

func walk():
	var id = 12104
	var door = island.door_sets["Home12104_doorFront"][0]
	var angle = island.relocations[id].angle
	var out = Vector3(-sin(angle),0,cos(angle))
	var start = targets[id]
	var body = island.body
	var space = island.get_world_3d().direct_space_state
	var ray = PhysicsRayQueryParameters3D.new()
	ray.exclude = [body.get_rid()]
	var player = PhysicsShapeQueryParameters3D.new()
	player.exclude = [body.get_rid()]
	player.shape = body.get_child(0).shape
	player.transform = Transform3D(Basis.IDENTITY,start+Vector3.UP*1.13)
	body.position = start+out*1.11+Vector3.UP*.07
	island.cam.position = body.position+Vector3.UP*1.6
	island.cam.look_at(door.focus)
	await physics_frame
	# The centreline passes between the paired panels. Test each actual
	# panel and the player's clearance through the centre of the opening.
	var leaves = island.door_sets["Home12104_doorFront"]
	for leaf in leaves:
		ray.from = leaf.center+out*.9
		ray.to = leaf.center-out*.9
		var hit = space.intersect_ray(ray)
		check(not hit.is_empty() and hit.collider==leaf.solid,[leaf.item.name,"closed leaf"])
	check(not space.intersect_shape(player,1).is_empty(),"12104 closed door did not block")
	check(island.use_room_door() and door.goal==1.,"12104 use door")
	for _i in 70: island.step_room_doors(1./60.)
	await physics_frame
	check(door.amount==1. and space.intersect_shape(player,1).is_empty(),"12104 open door blocked")
	for direction in [-1.,1.]:
		for _step in 80:
			body.velocity = direction*out*2.6+Vector3.DOWN*2.
			body.move_and_slide()
			await physics_frame
			if (body.position-start).dot(out)*direction>=1.02: break
		var travel = (body.position-start).dot(out)*direction
		print("12104 threshold ",direction," progress ",travel," height ",body.position.y-start.y," grounded ",body.is_on_floor())
		check(travel>=1.02 and absf(body.position.y-start.y)<.25 and body.is_on_floor(),"12104 walk")
	# The original entrance must be clear of the closed leaves and static walls.
	ray.from = origins[id]+Vector3.UP*1.2
	ray.to = ray.from+Vector3.UP*2.4
	check(space.intersect_ray(ray).is_empty(),"12104 old ceiling")

func run():
	island = load("res://shell/island.tscn").instantiate()
	if not prepare():
		quit(1)
		return
	root.add_child(island)
	island.set_process(false)
	island.set_physics_process(false)
	await physics_frame
	await physics_frame
	check_doors()
	for stream in STREAMS:
		check_stream(stream)
	check_world()
	await walk()
	print("RELOCATION %d IDs, %d spans, %d vertices, %d collision vertices, %d lights, %d leaves, %.6f m max error, %d failures" %
		[targets.size(),checked_groups,checked_vertices,checked_collision,checked_lights,island.room_doors.size(),max_error,errors])
	quit(1 if errors else 0)
