extends Node3D
const DIR="res://terrain/sleeper/"
const Lounge=preload("res://terrain/sleeper/lounge.gd")
const Cycle=preload("res://terrain/sleeper/cycle.gd")
const Finish=preload("res://terrain/sleeper/finish.gd")
var cycle=Cycle.new()
var rail=JSON.parse_string(FileAccess.get_file_as_string(DIR+"rail.json"))
var line=0
var spacing=22.
var parts={}
var last=-1
var portals=[]
var wheels=[]
var handles=[]
var panels=[]
var livery=ShaderMaterial.new()
var glass=ShaderMaterial.new()
var side=-1.
var count=6
var entries=[]
var anchor=0.
var door_x=9.5

func prepare(which):
	line=which
	spacing=22. if line==0 else 22.8
	count=6 if line==0 else 4
	door_x=9.5 if line==0 else 9.92
	anchor=-(count-1)*spacing*.5+(3.33 if line==1 else 0.)
	livery.shader=preload("res://terrain/sleeper/body.gdshader")
	glass.shader=preload("res://terrain/sleeper/glass.gdshader")
	for j in count:
		var holder=Node3D.new()
		add_child(holder)
		for sign_x in [-1,1]:
			if (j==0 and sign_x<0) or (j==count-1 and sign_x>0):continue
			var light=OmniLight3D.new()
			holder.add_child(light)
			light.position=Vector3(sign_x*door_x,1.89,-.56)
			light.light_color=Color("ffbd88")
			light.omni_range=2.83
			light.distance_fade_enabled=true
			light.distance_fade_begin=15.
			light.distance_fade_length=8.
			entries.append(light)

func height(x):
	var t=clampf(x+150.,0.,339.9999)
	return lerpf(rail[int(t)],rail[int(t)+1],t-int(t))

func closest(x):
	return clampi(roundi(x/spacing),0,count-1)

func gate_at(p):
	var j=closest(p.x)
	var x=p.x-j*spacing
	if (j==0 and x<0.) or (j==count-1 and x>0.):return false
	return absf(absf(x)-door_x)<.425

func load_piece(key):
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var err=doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR+key+".bin"),DIR,state)
	assert(err==OK)
	return doc.generate_scene(state)

func interior(key,i):
	var cabin=load_piece(key)
	var seats=Lounge.CHAIRS.get(key.left(3),[])
	var finishes={}
	var sky=Color(.86,.91,.97) if line==1 else Color(.66,.56,.76)
	var ground=Color(.86,.79,.70) if line==1 else Color(.42,.28,.38)
	Finish.装(cabin,line==1,sky,ground,i)
	var edge=8.45 if line==0 else 8.70
	for node in cabin.find_children("*","MeshInstance3D",true,false):
		# Remove the previous vestibule triangles, including their depth and shadows.
		var mesh=ArrayMesh.new()
		var old=node.mesh
		var materials=[]
		for s in old.get_surface_count():
			var arrays=old.surface_get_arrays(s)
			var vertices=arrays[Mesh.ARRAY_VERTEX]
			var indices=arrays[Mesh.ARRAY_INDEX]
			if indices==null:indices=PackedInt32Array(range(vertices.size()))
			var keep=PackedInt32Array()
			var left=i not in [0,6]
			var right=i not in [5,9]
			for k in range(0,indices.size(),3):
				var a=vertices[indices[k]]
				var b=vertices[indices[k+1]]
				var c=vertices[indices[k+2]]
				var x=node.position.x+(a.x+b.x+c.x)/3.
				if (left and x< -edge) or (right and x>edge):continue
				keep.append(indices[k])
				keep.append(indices[k+1])
				keep.append(indices[k+2])
			if keep.is_empty():continue
			arrays[Mesh.ARRAY_INDEX]=keep
			var surface=old.surface_get_material(s)
			var mat=node.get_surface_override_material(s)
			if not seats.is_empty() and surface and node.name=="固定":
				var fabric=surface.resource_name.trim_prefix("p_").get_slice(".",0)
				if fabric in ["brass","velP","velT","walz"]:finishes[fabric]=mat
				if key.ends_with("_near") and fabric in ["velP","velT"]:
					if Lounge.soften(arrays,seats,fabric,mesh,materials,mat):continue
			# Settle only the undersides of the twelve floor cushions onto
			# the .36 m tatami. Preserve seat height, piping and pillows.
			if i==7 and surface and node.name=="固定" and surface.resource_name.trim_prefix("p_").get_slice(".",0) in ["sea","sun","coral","linen"]:
				for j in vertices.size():
					var p=vertices[j]
					if p.y>.36 and p.y<.411 and fposmod(p.x+7.65,4.29)<3.4:
						vertices[j].y-=minf(p.y-.358,.009)*smoothstep(.0,.031,.411-p.y)
				arrays[Mesh.ARRAY_VERTEX]=vertices
			if key.ends_with("_near") and node.name=="固定" and surface:
				var metal=surface.resource_name.trim_prefix("p_").get_slice(".",0)
				if i==2 and metal in ["cu","steel"]:
					var cookware=Lounge.cookware(arrays,metal=="cu")
					if cookware:
						mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,cookware)
						mesh.surface_set_name(mesh.get_surface_count()-1,"Cookware_"+metal)
						materials.append(mat)
				elif (i==9 and metal=="stl") or (i==1 and metal=="steel"):
					arrays=preload("res://terrain/sleeper/rounded.gd").refine(arrays,true)
					vertices=arrays[Mesh.ARRAY_VERTEX]
			# Separate the curved safety panels from the tableware on the same GLB surface.
			if i==0 and surface and surface.resource_name.trim_prefix("p_").get_slice(".",0)=="gls":
				var pane=PackedInt32Array()
				var cups=PackedInt32Array()
				for k in range(0,keep.size(),3):
					var target=pane if vertices[keep[k]].x < -8. else cups
					target.append_array(keep.slice(k,k+3))
				if not pane.is_empty():
					arrays[Mesh.ARRAY_INDEX]=pane
					mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
					var clear=mat.duplicate()
					clear.albedo_color=Color(.84,.96,.98,.055)
					clear.metallic_specular=.17
					clear.roughness=.16
					materials.append(clear)
					if cups.is_empty():continue
					arrays[Mesh.ARRAY_INDEX]=cups
			if line==1 and key.ends_with("_near") and surface and surface.resource_name.trim_prefix("p_").get_slice(".",0)=="leaf":
				arrays=preload("res://terrain/sleeper/alcove_plant.gd").refine(arrays,node.position,node.name.begins_with("动_叶子"),i==7)
			if line==1 and key.ends_with("_near") and surface and surface.resource_name.get_slice(".",0) in ["p_ashy","ashy"]:
				var ribs=preload("res://terrain/sleeper/ash_ribs.gd").refine(arrays)
				if ribs:
					mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,ribs)
					var wood=mat.duplicate()
					wood.set_shader_parameter("rib",true)
					materials.append(wood)
					if arrays[Mesh.ARRAY_INDEX].is_empty():continue
			if line==0:
				for j in vertices.size():
					var z=vertices[j].z+node.position.z
					var u=maxf(0.,absf(z)-.43)/1.28
					var limit=1.99+1.068*sqrt(maxf(0.,1.-u*u))
					# Compress the upper lining progressively; never flatten
					# successive layers into coincident triangles.
					var knee=limit-.145
					var rise=vertices[j].y+node.position.y-knee
					if rise>0.:
						vertices[j].y=knee+.145*rise/(rise+.145)-node.position.y
				arrays[Mesh.ARRAY_VERTEX]=vertices
			if line==1 and key.ends_with("_near") and surface and surface.resource_name.get_slice(".",0) in (["p_paper","p_cop","paper","cop"] if i==7 else ["p_paper","paper"]):
				arrays=preload("res://terrain/sleeper/rounded.gd").refine(arrays)
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
			materials.append(node.get_surface_override_material(s))
		if materials.is_empty():
			node.free()
			continue
		node.mesh=mesh
		for k in materials.size():node.set_surface_override_material(k,materials[k])
	if not seats.is_empty():Lounge.support(cabin,seats,finishes,key.ends_with("_near"))
	if i==0:Lounge.console(cabin,finishes["walz"])
	return cabin

func refresh(where):
	if last==where:return
	last=where
	portals.clear()
	wheels.clear()
	handles.clear()
	panels.clear()
	for piece in parts.values():piece.hide()
	for j in count:
		var code=str(line+1)+"_"+str(j+1)
		var diff=absi(j-where)
		var body="body"+code+("_near" if diff<=1 else "_far")
		var cabin=code+"_"+["near","mid","far"][mini(diff,2)]
		if not parts.has(body):
			parts[body]=load_piece(body)
			if line==0 and j in [0,5]:Lounge.open_end(parts[body],-1. if j==0 else 1.)
			get_child(j).add_child(parts[body])
		if not parts.has(cabin):
			parts[cabin]=interior(cabin,j+line*6)
			get_child(j).add_child(parts[cabin])
		parts[body].show()
		parts[cabin].show()
		handles.append_array(parts[cabin].find_children("动_房门*","Node3D",true,false))
		for node in parts[body].find_children("*","MeshInstance3D",true,false):
			var id=String(node.name)
			node.material_override=glass if id.begins_with("玻璃") else livery
			if id.begins_with("动_轮"):wheels.append(node)
			if id.begins_with("动_门_") or id.begins_with("玻璃门_"):
				var code_end=id.right(3)
				portals.append([node,1. if code_end.ends_with("B") else -1.,-1. if code_end[1]=="1" else 1.])
			if id.begins_with("动_踏板_"):panels.append([node,-1. if id.ends_with("1") else 1.])

# Scenic boarding uses the existing rail tops at 3 m intervals. Distances
# cover the full consist and the same 74 m braking envelope as the station.
var shore:=PackedVector3Array()

func along(x:float)->Vector3:
	var u=x/3.+48.
	var k=floori(u)
	assert(k>=0 and k+1<shore.size())
	return shore[k].lerp(shore[k+1],u-k)

func on_board(x:float)->Transform3D:
	if shore.is_empty():
		var a=height(x-7.6)
		var b=height(x+7.6)
		return Transform3D(Basis(Vector3.BACK,atan((b-a)/15.2)),Vector3(x,(a+b)*.5+1.12,0.))
	var first=along(x-7.6)
	var last_axle=along(x+7.6)
	var forward=(last_axle-first).normalized()
	var lateral=forward.cross(Vector3.UP).normalized()
	return Transform3D(Basis(forward,lateral.cross(forward),lateral),(first+last_axle)*.5+Vector3.UP*1.12)

func sync():
	for j in count:
		var carriage=get_child(j)
		var x=anchor+j*spacing-cycle.distance
		carriage.transform=on_board(x)
	for light in entries:light.light_energy=.62+cycle.slide*1.22
	for wheel in wheels:wheel.rotation.z=cycle.distance/.43
	for leaf in portals:
		leaf[0].position=Vector3(leaf[1]*.60*cycle.slide,0.,side*cycle.outward) if leaf[2]==side else Vector3.ZERO
	for pad in panels:
		pad[0].position.z=side*.385*cycle.step if pad[1]==side else 0.
	var lit=(1. if cycle.warning() else 0.) if cycle.phase==Cycle.RING else (.67 if cycle.phase in [1,2,3,4,5,7,8,9,10] else 0.)
	livery.set_shader_parameter("lamps",Vector4(.6,.5,.55,lit))
