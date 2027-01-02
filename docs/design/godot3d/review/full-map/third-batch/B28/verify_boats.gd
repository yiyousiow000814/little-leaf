extends SceneTree
const Old=preload("res://terrain/boats/decks_old.gd")
const New=preload("res://terrain/boats/decks.gd")
const Bank=preload("res://terrain/boats/collision_faces.gd")
const Rail=preload("res://terrain/boats/ferry_rail_faces.gd")
const STEP:=.295 # exact production terrain/footpath.gd
var rows:Array=[]
var failures:Array=[]
var shapes:Array=[]
var scenes:Array=[]
func _initialize():call_deferred("run")
func xyz(v:Vector3)->Array:return [v.x,v.y,v.z]
func check(label:String,pass_:bool,details:Variant=null):
	rows.append({"case":label,"pass":pass_,"details":details})
	if not pass_:failures.append(label)
func ray(node:Node3D,a:Vector3,b:Vector3,layer:int)->Dictionary:
	var q:=PhysicsRayQueryParameters3D.create(a+node.position,b+node.position,layer)
	q.hit_back_faces=true
	var result:=root.get_world_3d().direct_space_state.intersect_ray(q)
	if result.is_empty():return {}
	if not node.is_ancestor_of(result.collider):return {"wrong_body":str(result.collider)}
	return {"position":xyz(result.position-node.position),"normal":xyz(result.normal)}
func height(node:Node3D,p:Vector3,layer:int,up:=STEP,down:=.62)->Variant:
	var r:=ray(node,p+Vector3.UP*up,p-Vector3.UP*down,layer)
	return null if r.is_empty() or r.has("wrong_body") or absf(r.normal[1])<.48 else r.position[1]
func barrier(node:Node3D,p:Vector3)->bool:
	var shape:=CapsuleShape3D.new()
	shape.radius=.185;shape.height=1.27
	var q:=PhysicsShapeQueryParameters3D.new()
	q.shape=shape;q.collision_mask=1|8|16
	q.transform=Transform3D(Basis.IDENTITY,node.position+p+Vector3.UP*.966)
	return not root.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty()
func source_visual(id:int,node:Node3D)->int:
	var packed:PackedScene=load("res://terrain/boats/m%02d_0.scn"%id)
	var hull:Node3D=packed.instantiate()
	node.add_child(hull)
	var faces:=PackedVector3Array()
	for mesh in hull.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var mat:Material=mesh.mesh.surface_get_material(i)
			if mat is ShaderMaterial and mat.get_shader_parameter("kind")==2:continue
			var a:Array=mesh.mesh.surface_get_arrays(i)
			var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var local:Transform3D=node.global_transform.affine_inverse()*mesh.global_transform
			for k in ix:faces.append(local*v[k])
	var body:=StaticBody3D.new();body.collision_layer=16;body.collision_mask=0
	var sh:=ConcavePolygonShape3D.new();sh.set_faces(faces);sh.backface_collision=true
	var cs:=CollisionShape3D.new();cs.shape=sh;body.add_child(cs);node.add_child(body)
	hull.free()
	return faces.size()/3
func compare(a:Node3D,b:Node3D,c:Node3D,id:int,label:String,p:Vector3,q:Vector3,axis:int,tol:=.05):
	var before:=ray(a,p,q,8);var after:=ray(b,p,q,8);var real:=ray(c,p,q,16)
	var ok:bool=not after.is_empty() and not real.is_empty() and not after.has("wrong_body") and not real.has("wrong_body")
	var delta:Variant=null
	if ok:
		delta=absf(after.position[axis]-real.position[axis]);ok=delta<=tol
	check("%d %s"%[id,label],ok,{"old":before,"new":after,"actual_source":real,"delta":delta,"from":xyz(p),"to":xyz(q)})
func advance_route(node:Node3D,start:Vector3,target:Vector3)->Dictionary:
	var p:=start
	var count:=ceili(Vector2(target.x-start.x,target.z-start.z).length()/.025)
	var maxstep:=0.
	for i in range(1,count+1):
		var xz:=start.lerp(target,float(i)/count)
		var d:=Vector3(xz.x,p.y,xz.z)
		var y:Variant=height(node,d,8)
		if y==null:return {"pass":false,"reason":"no production centre-ray floor","sample":i,"point":xyz(d)}
		var rise:=absf(y-p.y)
		if rise>STEP+.002:return {"pass":false,"reason":"STEP limit","sample":i,"point":xyz(d),"y":y,"delta":rise}
		maxstep=maxf(maxstep,rise)
		d.y=y
		if barrier(node,d):return {"pass":false,"reason":"production capsule blocked","sample":i,"point":xyz(d),"previous":xyz(p)}
		p=d
	return {"pass":true,"samples":count,"max_step":maxstep,"end":xyz(p)}
func run():
	var catalog:Array=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/boats/catalog.json"))
	# Verify actual PackedScene model, shader, count and source pivot presence.
	for i in catalog.size():
		var n:int=3+(1 if i in [5,16,20] else 0)
		for j in n:
			var file:String="m%02d_%d.scn"%[i,j] if j<3 else ("cabin.scn" if i==16 else "m%02d_room.scn"%i)
			var pack:PackedScene=load("res://terrain/boats/"+file)
			if not pack:check("PackedScene "+file,false);continue
			var inst:Node3D=pack.instantiate()
			var cnt:=0;var materials_ok:=true;var names:Array=[]
			for m in inst.find_children("*","MeshInstance3D",true,false):
				names.append(str(m.name))
				for k in m.mesh.get_surface_count():
					cnt+=m.mesh.surface_get_array_index_len(k)/3
					var mt:ShaderMaterial=m.mesh.surface_get_material(k)
					var sh:String=mt.shader.resource_path
					if sh.ends_with("hull.gdshader"):
						materials_ok=materials_ok and mt.get_shader_parameter("kind")==2
					elif not sh.ends_with("b28_cabins_hull_back.gdshader") and not sh.ends_with("b28_cabins_glass_back.gdshader"):
						materials_ok=false
			var expected:int=catalog[i]["近中远面数"][j] if j<3 else {5: 13876,16:101652,20:184388}[i]
			# Interior counts are checked against exact independently measured
			# catalog source in the bake, supplied separately below.
			scenes.append({"id":i,"scene":file,"triangles":cnt,"kind_ok":materials_ok,"nodes":names})
			check("PackedScene "+file,materials_ok and (cnt==expected),{"triangles":cnt,"expected_exterior":expected if j<3 else null})
			inst.free()
			pack=null
		var a:=Node3D.new();var b:=Node3D.new();root.add_child(a);root.add_child(b)
		b.position.x=200.
		Old.attach(a,catalog[i]["船"]);New.attach(b,catalog[i]["船"])
		var old:PackedVector3Array=a.get_node("DeckPhysics").get_child(0).shape.get_faces()
		var new:PackedVector3Array=b.get_node("DeckPhysics").get_child(0).shape.get_faces()
		var changed:=i in [6,16,17,18,19,21]
		check("Collision unchanged id %d"%i,old==new if not changed else old!=new,{"old":old.size()/3,"new":new.size()/3})
		if not changed or i==16:
			a.free();b.free();continue
		var c:=Node3D.new();root.add_child(c);c.position.x=400.
		source_visual(i,c)
		for k in 3:await physics_frame
		match i:
			6:
				var winch:=ray(b,Vector3(2.35,2.,.32),Vector3(2.35,.88,.32),8)
				check("ice winch requested top 1.70",not winch.is_empty() and absf(winch.position[1]-1.70)<.001,winch)
				compare(a,b,c,i,"cabin exterior",Vector3(-3.35,1.9,1.4),Vector3(-3.35,1.9,.65),2)
			17:
				compare(a,b,c,i,"rear fitting",Vector3(-3.2,2.4,-.6),Vector3(-2.1,2.4,-.6),0)
				compare(a,b,c,i,"closed side wall",Vector3(-.75,1.40,2.5),Vector3(-.75,1.40,1.4),2)
			18:
				for r in [[-4.04,0.,1.45,"engine hatch"],[-3.45,0.,1.385,"aft seat"],[-3.02,1.18,1.60,"stretcher"],[2.015,0.,1.617,"front compartment"],[-2.50,-.85,.976,"clear aisle"]]:
					var pt:=Vector3(r[0],r[2],r[1])
					compare(a,b,c,i,r[3],pt+Vector3.UP*.295,pt-Vector3.UP*.62,1)
				compare(a,b,c,i,"closed rear door",Vector3(-2.0,1.9,.1),Vector3(-1.3,1.9,.1),0)
			19:
				compare(a,b,c,i,"stern hose",Vector3(-4.3,1.88,-.8),Vector3(-3.2,1.88,-.8),0)
				compare(a,b,c,i,"closed side wall",Vector3(-1.25,1.7,2.5),Vector3(-1.25,1.7,1.4),2)
			21:
				compare(a,b,c,i,"4th level support",Vector3(-45.8,14.025,7.3),Vector3(-45.8,13.11,7.3),1)
				compare(a,b,c,i,"old invisible wall removed",Vector3(-43.,9.,8.4),Vector3(-43.,9.,4.5),2)
				var yy:=[5.38,8.10,10.85,13.60,16.35]
				for k in 4:
					var first:float=1.65 if k%2 else -1.65
					var last:float=-first
					var y0:float=yy[k]+(.16 if k else .02)
					var y1:float=yy[k+1]+.16
					for j in 10:
						var z:float=lerpf(first,last,(j+.5)/10.)
						var y:float=lerpf(y0,y1,(j+.5)/10.)+.025
						var p:=Vector3(-46.62,y,z)
						compare(a,b,c,i,"flight %d actual tread %d"%[k+1,j+1],p+Vector3.UP*.09,p-Vector3.UP*.09,1,.05 if k==0 and j==0 else .002)
					var p:=Vector3(-46.62,lerpf(y0,y1,.05)+.025,lerpf(first,last,.05))
					var goal:=Vector3(-46.62,y1-.01,last+(.55 if last>0. else -.55))
					var climb:=advance_route(b,p,goal)
					if not climb.pass and climb.has("point"):
						var blocked:=Vector3(climb.point[0],climb.point[1],climb.point[2])
						climb["actual_source_capsule_blocked"]=barrier(c,blocked)
						if climb.has("previous"):
							var prev:=Vector3(climb.previous[0],climb.previous[1],climb.previous[2])
							climb["retreat"]=advance_route(b,prev,p)
					check("cargo climb flight %d"%[k+1],climb.pass,climb)
					if climb.pass:
						var last_foot:=Vector3(climb.end[0],climb.end[1],climb.end[2])
						var exit_:=advance_route(b,last_foot,Vector3(-45.6,y1,last_foot.z))
						if not exit_.pass and exit_.has("point"):
							var blocked:=Vector3(exit_.point[0],exit_.point[1],exit_.point[2])
							exit_["actual_source_capsule_blocked"]=barrier(c,blocked)
							if exit_.has("previous"):
								var prev:=Vector3(exit_.previous[0],exit_.previous[1],exit_.previous[2])
								exit_["retreat"]=advance_route(b,prev,last_foot)
						check("cargo flight %d landing to walkway"%[k+1],exit_.pass,exit_)
						var back:=advance_route(b,last_foot,p)
						check("cargo descend flight %d"%[k+1],back.pass,back)
				for y in [8.26,11.01,13.76]:
					for x in [-45.8,-42.,-39.,-35.]:
						for z in [-7.30,7.30]:
							var p:=Vector3(x,y,z)
							compare(a,b,c,i,"walkway %.2f %.1f %.1f"%[y,x,z],p+Vector3.UP*.08,p-Vector3.UP*.08,1,.002)
		a.free();b.free();c.free()
		for k in 2:await physics_frame
	var oldrail:PackedVector3Array=preload("res://terrain/boats/ferry_rail_faces_old.gd").faces("共用_渡轮")
	check("Accepted large ferry rail source array unchanged",oldrail==Rail.faces("共用_渡轮") and oldrail.size()/3==344)
	check("Small ferry source rails",Rail.faces("共用_小渡轮").size()/3==136)
	FileAccess.open("res://third_boat_native.json",FileAccess.WRITE).store_string(JSON.stringify({"tests":rows,"scenes":scenes,"failures":failures},"  "))
	print("B28 tests ",rows.size()-failures.size(),"/",rows.size()," scenes ",scenes.size()," failures ",failures)
	quit(0 if failures.is_empty() else 1)
