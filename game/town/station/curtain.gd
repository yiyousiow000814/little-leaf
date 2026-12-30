extends RefCounted

## The two panels are the authored upstairs façade mesh, in its gathered pose.
## Encode travel in UV2.y once. Colour/lighting, rest vertices and folds stay put.
const TOP := 1.5
const DROP := 1.66
const OUTER := .53
const BAR := Vector3(0.,1.514,-.285)
var shared_mesh: ArrayMesh
var windows := {}
var materials: Dictionary
var moving := {}
var next_vertex := 0

func install(node: MeshInstance3D, key: String, shared: Dictionary) -> void:
	if shared_mesh==null:
		shared_mesh=_prepare(node.mesh)
		materials=shared
	node.mesh=shared_mesh
	windows[key]=node

func request(key: String, parameter: String, amount: float) -> bool:
	var node: MeshInstance3D = windows.get(key)
	if not is_instance_valid(node):return false
	# Only a changed window needs a separate material, without allocating
	# global instance-uniform slots for all the windows along the street.
	var id: String = "panel:"+key
	if not materials.has(id):
		materials[id]=node.material_override.duplicate()
		node.material_override=materials[id]
	var material: ShaderMaterial = materials[id]
	var index := id+parameter
	var current := float(material.get_shader_parameter(parameter))
	if moving.has(index):moving[index].kill()
	if is_equal_approx(current,amount):
		_done(index,id,node)
		return true
	var tween := node.create_tween()
	moving[index]=tween
	var seconds := 1.0 if parameter=="gathered" else .45
	tween.tween_method(_apply.bind(material,parameter),current,amount,seconds*absf(current-amount)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	tween.tween_callback(_done.bind(index,id,node))
	return true

func _done(index: String, id: String, node: MeshInstance3D) -> void:
	moving.erase(index)
	if moving.has(id+"gathered") or moving.has(id+"vent"):return
	var mat: ShaderMaterial=materials[id]
	if mat.get_shader_parameter("gathered")==1. and mat.get_shader_parameter("vent")==0.:
		node.material_override=materials["cloth"]
		materials.erase(id)

func _apply(amount: float, material: ShaderMaterial, parameter: String) -> void:
	material.set_shader_parameter(parameter,amount)

func _prepare(src: Mesh) -> ArrayMesh:
	var arrays:=src.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var channels:=PackedVector2Array()
	# Use actual row extents, not a rectangular approximation: widths differ
	# and the inner edges curve towards the hem on each half.
	var ends: Dictionary={}
	for p in verts:
		var k:=Vector2(signf(p.x),p.y)
		ends[k]=minf(ends.get(k,OUTER),absf(p.x))
	assert(ends.size()==24)
	for p in verts:
		var width:float=OUTER-ends[Vector2(signf(p.x),p.y)]
		var u:=clampf((OUTER-absf(p.x))/width,0.,1.)
		channels.append(Vector2(clampf((TOP-p.y)/DROP,0.,1.),signf(p.x)*OUTER*(1.-u)-p.x))
	arrays[Mesh.ARRAY_TEX_UV2]=channels
	var s:=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pole:=CylinderMesh.new()
	pole.height=1.104
	pole.top_radius=.007
	pole.bottom_radius=.007
	pole.radial_segments=10
	pole.rings=0
	var ring:=TorusMesh.new()
	ring.inner_radius=.015
	ring.outer_radius=.021
	ring.rings=8
	ring.ring_segments=4
	var axis:=Basis(Vector3.BACK,PI*.5)
	_part(s,pole,Transform3D(axis,BAR),0.,Color("78563ece"))
	for side in [-1.,1.]:
		var width:float=OUTER-ends[Vector2(side,TOP)]
		for j in 7:
			# Pick an actual fold at the rod depth, not a free space
			# between folds, and follow its UV2 travel exactly.
			var u:=0.
			var best:=INF
			for p in verts:
				if p.y!=TOP or signf(p.x)!=side:continue
				var t:float=(OUTER-absf(p.x))/width
				var score:=absf(t-(j+.45)/7.)+10.*absf(p.z-BAR.z)
				if score<best:
					u=t
					best=score
			var x:float=side*(OUTER-u*width)
			var travel:float=side*(OUTER-u*OUTER)-x
			_part(s,ring,Transform3D(axis,BAR+Vector3.RIGHT*x),travel,Color("c5a071e8"))
	var hardware=s.commit_to_arrays()
	var offset:=verts.size()
	var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	for i in hardware[Mesh.ARRAY_INDEX]:indices.append(offset+i)
	arrays[Mesh.ARRAY_INDEX]=indices
	arrays[Mesh.ARRAY_TANGENT]=null
	for channel in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_COLOR]:
		arrays[channel].append_array(hardware[channel])
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.custom_aabb=mesh.get_aabb().grow(.11)
	return mesh

func _part(st: SurfaceTool, part: PrimitiveMesh, tr: Transform3D, travel: float, color: Color):
	var geometry:=part.get_mesh_arrays()
	var offset:=next_vertex
	next_vertex+=geometry[Mesh.ARRAY_VERTEX].size()
	for i in geometry[Mesh.ARRAY_VERTEX].size():
		st.set_color(color)
		st.set_uv(Vector2(-1.,-1.))
		st.set_uv2(Vector2(0.,travel))
		st.set_normal(tr.basis*geometry[Mesh.ARRAY_NORMAL][i])
		st.add_vertex(tr*geometry[Mesh.ARRAY_VERTEX][i])
	for j in geometry[Mesh.ARRAY_INDEX]:st.add_index(offset+j)
