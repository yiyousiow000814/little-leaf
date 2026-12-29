extends SceneTree
## godot --headless --path game --script <absolute-path>/doorway_walk.gd -- TEMP [district ...]
## Reuses the production terrain sampler, footpath and indoor collision builder.
const Interiors = preload("res://town/interiors.gd")
const BATCH := 28
class TestWorld extends "res://terrain/world.gd":
	func _ready():
		set_process(false)
		add_child(cam)
		connected = true
		dem = Image.create_from_data(4668,2934,false,Image.FORMAT_RF,chunk(FileAccess.open(PAGES+"full.bin",FileAccess.READ)))
		load_foundations()

	func select_pages(rows):
		loaded.clear()
		tiles.clear()
		var pages_here := {}
		for row in rows:
			for dx in [-3.,3.]:
				for dz in [-3.,3.]:
					var key := Vector2i(floori((row[1]+dx-3)/768.),floori((row[3]+dz-3)/768.))
					pages_here[key] = true
		for key in pages_here:
			var id = "%d_%d.bin"%[key.x,key.y]
			if not FileAccess.file_exists(PAGES+id):
				continue
			var src=FileAccess.open(PAGES+id,FileAccess.READ)
			var lift=Image.create_from_data(769,769,false,Image.FORMAT_RF,chunk(src))
			if foundations.has(id):
				var values:PackedByteArray=foundations[id]
				for k in range(0,values.size(),8):
					var index=values.decode_u32(k)
					lift.set_pixel(index%769,floori(index/769.),Color(values.decode_float(k+4),0,0))
			loaded[tiles.size()]=lift
			tiles.append({"position":Vector3(key.x*768+3,0,key.y*768+3)})

var scene: TestWorld
var walk
var passed := 0
var examined := 0
var target: String
var retry := false
var trace_items := false

func _initialize():
	call_deferred("run")

func run():
	scene=TestWorld.new()
	root.add_child(scene)
	walk=scene.walk
	var args=OS.get_cmdline_user_args()
	target=args[0]
	var districts=args.slice(1)
	if districts.has("--trace-furniture"):
		trace_items=true
		districts.remove_at(districts.find("--trace-furniture"))
	if districts.has("--failed"):
		retry=true
		districts.remove_at(districts.find("--failed"))
	if not districts:
		for name in DirAccess.get_files_at(target):
			if name.ends_with(".geo"):
				districts.append(name.get_basename())
	for slug in districts:
		await region(slug)
	print("Measured ",examined," entryways, ",passed," round trips")
	scene.free()
	quit()

func region(slug):
	var start=Time.get_ticks_msec()
	var world=Node3D.new()
	scene.add_child(world)
	var fp=FileAccess.open(target.path_join(slug+".geo"),FileAccess.READ)
	var info=JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())
	scene.select_pages(info[0])
	if FileAccess.file_exists("res://terrain/places/stoops.json"):
		load("res://terrain/places/stoops.gd").new().mount(world,slug)
	if slug=="breeze" and ResourceLoader.exists("res://terrain/places/pier.gd"):
		load("res://terrain/places/pier.gd").new().mount(world,slug)
	var homes={}
	for row in info[0]:
		if not homes.has(row[0]):
			homes[row[0]]=[]
		homes[row[0]].append(row)
	while fp.get_position()<fp.get_length():
		var layer=fp.get_32()
		var vertices=fp.get_buffer(fp.get_32()).to_vector3_array()
		var body=StaticBody3D.new()
		body.collision_layer=8
		body.set_meta("source",["shell","street","yard"][layer])
		var shape=ConcavePolygonShape3D.new()
		shape.backface_collision=true
		shape.set_faces(vertices)
		var collision=CollisionShape3D.new()
		collision.shape=shape
		body.add_child(collision)
		world.add_child(body)
	if slug=="qiaotou":
		var doors=preload("res://terrain/entries/main.gd").new()
		world.add_child(doors)
		doors.focus(Vector3(7759,78,5033))
	var rooms=Interiors.new()
	rooms.setup(world,slug)
	var prior=[]
	var failed={}
	if retry:
		for corrections in ["res://terrain/places/stoops.json",target.path_join("recheck.json")]:
			if FileAccess.file_exists(corrections):
				var changes=JSON.parse_string(FileAccess.get_file_as_string(corrections))
				for row in changes.get(slug,[]):
					failed[str(row[0] if row is Array else row)] = true
		var prev=FileAccess.open(target.path_join(slug+".rows"),FileAccess.READ)
		while prev.get_position()<prev.get_length():
			var line=prev.get_line()
			var r=JSON.parse_string(line)
			if r[2]!="pass":
				failed[r[1]]=true
			prior.append([r[1],line])
		prev.close()
	var plans=[]
	for row in rooms.index:
		if homes.has(row[0]):plans.append(row)
	var file=target.path_join(slug+".rows")
	var output=FileAccess.open(file+".part",FileAccess.WRITE)
	for item in prior:
		if not failed.has(item[0]):
			output.store_line(item[1])
	for key in info[1]:
		output.store_line(JSON.stringify([slug,key,"missing"]))
	var before=passed
	var old=examined
	for i in range(0,plans.size(),BATCH):
		var current=plans.slice(i,i+BATCH)
		# Keep neighbours in the same physics batch as the full run. A
		# nearby room or furnishing can obstruct the gate under review.
		if retry and not current.any(func(p):return failed.has(p[0])):
			continue
		var group=Node3D.new()
		world.add_child(group)
		var keep={}
		for plan in current:
			rooms._bind(plan,group)
			var house=rooms.occupants[plan[0]]
			for gate in homes[plan[0]]:
				walk.foot=Vector3(gate[1],gate[2],gate[3])
				for child in house.get_children():
					walk._nearby(child,keep,true)
					if trace_items and child is MeshInstance3D and walk.attached.has(child.get_instance_id()):
						var key=rooms.furniture.cache.find_key(child.mesh)
						walk.attached[child.get_instance_id()].set_meta("item",[plan[0],key,child.position,child.global_position,child.get_aabb()])
		await physics_frame
		for plan in current:
			if retry and not failed.has(plan[0]):continue
			for gate in homes[plan[0]]:
				measure(output,slug,gate)
		output.flush()
		group.free()
		rooms.occupants.clear()
		rooms.layers.clear()
		rooms.hinges.clear()
		walk.attached.clear()
	print(slug," entries ",examined-old," round trips ",passed-before," missing ",info[1].size()," ms ",Time.get_ticks_msec()-start)
	output.close()
	var err=DirAccess.rename_absolute(file+".part",file)
	if err!=OK:
		push_error("Result rename failed: "+file)
		quit(1)
	world.free()

func obstruction(at):
	walk.barrier(at)
	var hits=scene.get_world_3d().direct_space_state.intersect_shape(walk.probe,3)
	var names=PackedStringArray()
	for hit in hits:
		var node=hit.collider
		var source=node.get_meta("source","furniture" if node.collision_layer==16 else "room")
		if node.has_meta("item"):
			print("Furniture ",node.get_meta("item")," contact ",at)
		if not names.has(source):names.append(source)
	return "+".join(names)

func path(door,right,forward,route):
	var start=door+right*route[0].x+forward*route[0].y
	walk.foot=start
	walk.foot.y=walk.ground(start)
	var initial=walk.foot.y
	if walk.barrier(walk.foot):
		return ["start",route[0].y,initial,initial,obstruction(walk.foot)]
	for returning in [false,true]:
		var previous=route[0] if not returning else route.back()
		for j in range(1,route.size()):
			var goal=route[j] if not returning else route[route.size()-j-1]
			var steps=ceili(previous.distance_to(goal)/.05)
			for i in range(1,steps+1):
				var uv=previous.lerp(goal,float(i)/steps)
				var destination=door+right*uv.x+forward*uv.y
				destination.y=walk.foot.y
				if not walk.advance(destination-walk.foot):
					destination.y=walk.ground(destination)
					var grade=absf(destination.y-walk.foot.y)>walk.STEP+.002
					var state=("out_" if returning else "in_")+("grade" if grade else "blocked")
					return [state,uv.y,walk.foot.y,destination.y,obstruction(destination)]
			previous=goal
		if not returning and absf(walk.foot.y-door.y)>.61:
			return ["floor",.8,walk.foot.y,door.y,""]
	return ["pass",.8,initial,walk.foot.y,""]

func measure(out,slug,gate):
	var door=Vector3(gate[1],gate[2],gate[3])
	var right=Vector3(gate[4],0,gate[5]).normalized()
	var forward=Vector3(right.z,0,-right.x)
	var side=clampf(gate[6]*.5-.24,0,.32)
	var best=[]
	var score=-5.
	var offset=0.
	var role=gate[8] if gate.size()>8 else "door"
	var routes=[]
	if role=="porch":
		for dx in [0.,side,-side]:
			routes.append(["side",dx,[Vector2(gate[9],gate[10]),Vector2(dx,gate[10]),Vector2(dx,.8)]])
	else:
		for dx in [0.,side,-side]:
			routes.append(["straight",dx,[Vector2(dx,-1.1),Vector2(dx,.8)]])
		# A gate post or pot can occupy a perfectly straight approach.
		# Start to the side and turn in front of the actual opening.
		for dx in [-1.,1.]:
			routes.append(["turn",dx,[Vector2(dx,-1.1),Vector2(0,-.49),Vector2(0,.8)]])
			if gate[6]>1.6:
				var u=dx*minf(1.4,gate[6]*.5-.25)
				routes.append(["wide",u,[Vector2(u,-1.1),Vector2(u,.8)]])
	# Try from the bottom of an exterior flight if a short approach
	# starts under its top landing rather than on a walkable tread.
	if role!="porch":
		routes.append(["stairs",0.,[Vector2(0,-2.9),Vector2(0,.8)]])
		# A narrow alley may offer a lateral approach while the house or
		# fence across it obstructs the perpendicular line. Walk around
		# the gatepost, and turn inside without cutting the door frame.
		for sign_x in [-1., 1.]:
			for dx in [0., side * sign_x, -side * sign_x]:
				var at: float = dx
				var start := Vector2(1.34 * sign_x, -.64)
				routes.append(["alley",at,[start,Vector2(at + .32 * sign_x,-.61),Vector2(at,-.35),Vector2(at,.8)]])
			for dx in [side * sign_x,0.]:
				var at: float = dx
				var bend := Vector2(at + .49 * sign_x,.8)
				routes.append(["hall",at,[Vector2(at,-1.1),Vector2(at,.29),bend]])
				routes.append(["hall",at,[Vector2(at,-1.1),Vector2(at,.29),Vector2(at - .49 * sign_x,.8)]])
			if side > .12:
				var at: float = sign_x * side * .52
				routes.append(["offset",at,[Vector2(at,-1.1),Vector2(at,.8)]])
	var picked=""
	for option in routes:
		var result=path(door,right,forward,option[2])
		var rank=10. if result[0]=="pass" else 5. if result[0].begins_with("out_") else result[1]
		if rank>score:
			best=result
			score=rank
			offset=option[1]
			picked=option[0]
		if best[0]=="pass":
			passed+=1
			break
	examined+=1
	out.store_line(JSON.stringify([slug,gate[0],best[0],door.x,door.y,door.z,right.x,right.z,gate[6],offset,best[1],best[2],best[3],best[4],role,picked,gate[7]]))
