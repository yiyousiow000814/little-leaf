extends RefCounted
## Temporary shapes on the existing cloth. Retain all spars, rigging and hulls.
## No material change, and no per-frame mesh uploads.
const RECORDS="res://kit/thunder/rigging.json"
var cloth:Array=[]
var rotors:Array=[]
var faces:=0


func _vector(a:Array) -> Vector3:
	return Vector3(a[0],a[1],a[2])


func _bind(node:MeshInstance3D,base:Array,closed:PackedVector3Array):
	var shape=[]
	shape.resize(Mesh.ARRAY_MAX)
	shape[Mesh.ARRAY_VERTEX]=closed
	shape[Mesh.ARRAY_NORMAL]=base[Mesh.ARRAY_NORMAL]
	shape[Mesh.ARRAY_TANGENT]=base[Mesh.ARRAY_TANGENT]
	var mesh=ArrayMesh.new()
	mesh.blend_shape_mode=Mesh.BLEND_SHAPE_MODE_NORMALIZED
	mesh.add_blend_shape(&"Reef")
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,base,[shape])
	cloth.append([node,node.mesh])
	node.mesh=mesh


func _sails(host,parts:Array):
	var remaining=parts.duplicate()
	for node in host.get_children():
		if not node is MeshInstance3D or node.material_override!=host.mats.get("Paint"):continue
		var n=node.mesh.surface_get_array_len(0)
		for part in remaining:
			if part.size!=n:continue
			var base=node.mesh.surface_get_arrays(0)
			var vertices:PackedVector3Array=base[Mesh.ARRAY_VERTEX]
			if vertices[0].distance_to(_vector(part.first))>.005:continue
			var closed=vertices.duplicate()
			for span in part.cloth:
				var a=_vector(span[2])
				var b=_vector(span[3])
				for i in range(span[0],span[0]+span[1]):
					var seam=Geometry3D.get_closest_point_to_segment(vertices[i],a,b)
					var offset=vertices[i]-seam
					var depth=offset.length()
					var size=maxf(.1,a.distance_to(b))
					var normal=(b-a).cross(offset).normalized()
					# Gather into a rounded bundle, avoiding coplanar faces at
					# the foot. Shared cloth vertices get the same displacement.
					var fold=1.-exp(-3.5*depth/size)
					var radius=clampf(size*.033,.13,.34)
					closed[i]=seam+radius*(offset.normalized()*fold+normal*.34*sin(2.*PI*fold))
				faces+=int(span[1]/3.)
			_bind(node,base,closed)
			remaining.erase(part)
			break
	if not remaining.is_empty():
		push_error("Harbour rigging changed. Re-run tools/town/check_rigging.py.")


func _rotor(blade:MeshInstance3D,axis:Vector3):
	# reg_props.mill: each of four cloth panels is two triangles. Their
	# straight foot runs along the timber arm. Fold only linen onto it.
	var base=blade.mesh.surface_get_arrays(0)
	var vertices:PackedVector3Array=base[Mesh.ARRAY_VERTEX]
	var colors:PackedColorArray=base[Mesh.ARRAY_COLOR]
	var closed=vertices.duplicate()
	var panels=0
	for i in range(0,closed.size()-5,3):
		var c=colors[i]
		if c.g<.61 or vertices[i]!=vertices[i+3] or vertices[i+2]!=vertices[i+4]:continue
		if absf(vertices[i].dot(axis))>.01 or absf(vertices[i+5].dot(axis))>.01:continue
		if absf(absf(vertices[i+1].dot(axis))-.092)>.01:continue
		closed[i+1]=vertices[i].lerp(vertices[i+1],.14)
		closed[i+2]=vertices[i+5].lerp(vertices[i+2],.14)
		closed[i+4]=closed[i+2]
		panels+=1
	if panels>0:_bind(blade,base,closed)
	return panels


func install(host):
	var rows=JSON.parse_string(FileAccess.get_file_as_string(RECORDS))
	var district=host.get("district")
	if rows.has(district):_sails(host,rows[district])
	if host.get("rotors")!=null:
		for assembly in host.rotors:
			if assembly[0].name=="Sails_Water":continue
			rotors.append([assembly,assembly[2],_rotor(assembly[0],assembly[1])])


func furl(amount:float):
	for row in cloth:
		if is_instance_valid(row[0]):row[0].set_blend_shape_value(0,amount)
	for row in rotors:row[0][2]=row[1]*(1.-amount)


func restore():
	for row in cloth:
		if is_instance_valid(row[0]):row[0].mesh=row[1]
	for row in rotors:row[0][2]=row[1]
	rotors.clear()
	cloth.clear()
	faces=0
