extends SceneTree
## godot --headless --path game --script res://terrain/power/dam/check.gd
const Dam := preload("res://terrain/power/dam/main.gd")
var foundations := {}
var mats := [null,ShaderMaterial.new()]
var sky := {"day":1.,"rain":0.}
var failures := 0
var dam
var samples := 0
var largest := 0.
var space:PhysicsDirectSpaceState3D
var body:=PhysicsShapeQueryParameters3D.new()

func _initialize():
	_run.call_deferred()

func get_world_3d():
	return root.world_3d

func height_at(_x:float,_z:float):
	# Deliberately fail the step if a ray drops through to ordinary terrain.
	return -1000.

func check(ok:bool, message:String):
	if ok:return
	if failures<12:push_error(message)
	failures+=1

func _run():
	dam=Dam.new()
	root.add_child(dam)
	dam.setup(self)
	var eye:=Vector3(9073.53,69.90,4387.54)
	dam.tick(eye,0.)
	check(dam.modified==6574,"survey grades")
	check(dam.mats.size()==17,"material coverage")
	check(dam.lights.size()==36,"inset lamps")
	for key in Dam.MATERIALS:
		var mesh=dam.active.get_node("dam_"+key)
		check(mesh.get_aabb().grow(100.).has_point(Dam.ORIGIN),"invalid model placement "+key)
		check(mesh.material_override.shader!=null,"missing shader "+key)
	for key in ["lake","river"]:
		var node=dam.active.get_node(key)
		check(node.material_override==mats[1],"surface mismatch "+key)
	sky.day=0.
	dam.tick(eye,2.1)
	check(dam.mats.glow.get_shader_parameter("power")>1.,"night lenses")
	check(dam.mats.fall.get_shader_parameter("t")==2.1,"running cascade")
	check(dam.lights.any(func(l):return l.visible),"night lights")
	var b:=CapsuleShape3D.new()
	b.radius=.185
	b.height=1.27
	body.shape=b
	body.collision_mask=8
	await physics_frame
	await physics_frame
	space=root.world_3d.direct_space_state
	var paths:Array=Dam.read_data("walks.json")
	var approach:Array=Dam.read_data("approach.json")
	var branch:=[]
	for node in approach:branch.append([node[0],node[2]+.03,node[1]])
	branch.append([9047.7861,66.2925,4391.5288])
	paths.append(branch)
	paths.append([paths[1][-1],[9062.917,68.17,4388.133]])
	paths.append([paths[1][-2],paths[2][0]])
	paths.append_array(Dam.read_data("joins.json"))
	var spawn=Dam.floor_near(eye-Vector3.UP*1.51)
	check(spawn!=null and absf(spawn-68.2)<.1,"crest spawn")
	check(Dam.floor_near(eye-Vector3.UP*12.)==null,"do not pull visitors up from below")
	for path in paths:
		var before:=failures
		_walk(path)
		path.reverse()
		_walk(path)
		print("walk ",path.size()," knots, failures ",failures-before)
	var index=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/crossings/index.json"))
	var range0:Array=index.pages["35_17"]
	var packed=FileAccess.open("res://terrain/crossings/pages.bin",FileAccess.READ)
	packed.seek(range0[0])
	var items=JSON.parse_string(packed.get_buffer(range0[1]).get_string_from_utf8())
	var count:=func(data):
		var size:=0
		for list in data.values():size+=list.size()
		return size
	var n:int=count.call(items)
	Dam.remove_legacy(items)
	check(count.call(items)==n-13,"six gates, six lamps and disused waymarker")
	dam.tick(Vector3.ZERO,10.)
	check(dam.active==null,"retire streamed dam")
	await process_frame
	dam.free()
	print("Dam samples=",samples," max step=",largest," failures=",failures)
	quit(int(failures>0))

func _walk(path:Array):
	var player=preload("res://terrain/footpath.gd").new(self)
	var previous:Variant=null
	for i in range(path.size()-1):
		var a:=Vector3(path[i][0],path[i][1],path[i][2])
		var b:=Vector3(path[i+1][0],path[i+1][1],path[i+1][2])
		var n:=ceili(a.distance_to(b)/.085)
		for j in n+int(i==path.size()-2):
			var p:=a.lerp(b,j/float(n))
			var query:=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.32,p-Vector3.UP*.65,8)
			var hit:=space.intersect_ray(query)
			samples+=1
			if hit.is_empty():
				check(false,"missing walk face "+str(p))
				continue
			var at:Vector3=hit.position
			body.transform=Transform3D(Basis.IDENTITY,at+Vector3.UP*.966)
			check(space.intersect_shape(body,1).is_empty(),"blocked "+str(at))
			if previous==null:
				player.foot=at
			else:
				check(player.advance(Vector3(p.x-player.foot.x,0.,p.z-player.foot.z)),"step rejected "+str(at))
				var rise:=absf(at.y-previous)
				largest=maxf(largest,rise)
				check(rise<.295,"large step "+str([at,rise]))
			previous=at.y
