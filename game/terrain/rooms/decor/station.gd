extends RefCounted
## Only the reviewed Station Street upper floors. All positions below are in
## the original piece's local axes. No world coordinates, no layout changes.
const STREET = ["17655","17654","17653","17652","17651","17657",
	"17656","17448","17449","17450","17451","17452"]
const SHADER = preload("res://terrain/rooms/decor/station.gdshader")
const DYES = {
	"quiltA":["6e9978","f7eddb","6e9978"],"quiltB":["7c9bb7","f7eddb","c76950"],
	"quiltC":["efdfc2","f7eddb","deb052"],
	"coatsA":["c96a4f","e0ac50","e0a493"],"coatsB":["6e9a77","7d9bb8","efe2c0"],
	"coatsC":["c96a4f","e0ac50","e0a493"],
	"stoveA":["9abeb0","dfe7d9","8ead9c"],"stoveB":["d49375","eadfc3","deb979"],
	"stoveC":["afc5d3","efeada","98b1bd"]
}
var retained = {}
var additions = {}
var materials = {}
var curtain: ArrayMesh

func _piece(kind: String) -> ArrayMesh:
	if additions.has(kind):return additions[kind]
	var bank=FileAccess.open("res://terrain/rooms/decor/station.bin",FileAccess.READ)
	var manifest=JSON.parse_string(bank.get_buffer(bank.get_32()).get_string_from_utf8())
	var row=manifest[kind]
	bank.seek(bank.get_position()+int(row[0]))
	var raw=bank.get_buffer(int(row[1])).decompress(int(row[2]),FileAccess.COMPRESSION_DEFLATE)
	var n=int(row[3])
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=raw.slice(0,12*n).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL]=raw.slice(12*n,24*n).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR]=raw.slice(24*n,40*n).to_color_array()
	arrays[Mesh.ARRAY_INDEX]=raw.slice(40*n).to_int32_array()
	var result=ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	additions[kind]=result
	return result

func _finish(key: String):
	if materials.has(key):return materials[key]
	var mat=ShaderMaterial.new()
	mat.shader=SHADER
	if key.begins_with("quilt"):mat.set_shader_parameter("pattern",["quiltA","quiltB","quiltC"].find(key))
	if DYES.has(key):
		for i in 3:
			mat.set_shader_parameter("dye"+str(i),Color(DYES[key][i]))
	materials[key]=mat
	return mat

# Preserve the original textured shoe bench, flue and its height override,
# stool, legs, lower shelf and glass lantern. Keep source geometry and
# materials immutable since other streets use the same cached mesh.
func _keep(kind: String, p: Vector3, slot: int) -> bool:
	if kind=="coats":return p.y<.35 and slot in [31,49,55]
	if kind=="stove":return p.y>1.84 and p.z<-.05 and slot==6597
	if kind=="quilt":
		if slot==1363:return absf(p.y-.42)>.0001 and absf(p.y-.505)>.0001
		return slot in [1572,1660,1717]
	if kind=="swing":return slot==7089
	return slot in [31,1208,1209]

func _base(key: String, kind: String, source: ArrayMesh):
	if retained.has(key):return retained[key]
	var base=ArrayMesh.new()
	for s in source.get_surface_count():
		var arr=source.surface_get_arrays(s)
		var idx=arr[Mesh.ARRAY_INDEX]
		var kept=PackedInt32Array()
		for i in range(0,idx.size(),3):
			var k=idx[i]
			if _keep(kind,arr[Mesh.ARRAY_VERTEX][k],roundi(arr[Mesh.ARRAY_TEX_UV2][k].x)):
				kept.append(idx[i])
				kept.append(idx[i+1])
				kept.append(idx[i+2])
		assert(not kept.is_empty())
		arr[Mesh.ARRAY_INDEX]=kept
		base.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr,[],{},source.surface_get_format(s))
		base.surface_set_material(s,source.surface_get_material(s))
	base.custom_aabb=source.get_aabb()
	retained[key]=base
	return base

# Gather the fabric at the rail and carry its folds through both the
# stitched band and a turned lower hem. Scale remains set by the window.
func _gather():
	if curtain:return curtain
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profile=[0.,.012,.036,.13,.38,.71,.79,.8,.81,.94,.98,.996,1.]
	var steps=profile.size()
	for i in 81:
		var u=i/80.
		for y in profile:
			var phase=8.*PI*u+.38*y*sin(7.*u)+.23*sin(u*10.)
			var lift=.008*y*y*(1.+sin(phase))
			var depth=(.016*sin(phase)+.003*sin(2.*phase))*(.8+.2*y)+.005*y
			if y in [.012,.8,.996]:depth+=.003
			st.set_uv(Vector2(u,y))
			st.add_vertex(Vector3((u-.5)*(.9+.1*y),-y+lift,depth))
	for i in 80:
		for j in steps-1:
			var k=i*steps+j
			for off in [0,steps,1,1,steps,steps+1]:st.add_index(k+off)
	st.generate_normals()
	curtain=st.commit()
	return curtain

# The headboard passes under several windows. Stop both halves of the
# curtain at the same height, just above the post caps or the worktop.
func _hem(house: Node3D, rail: Node3D):
	var drop=rail.get_child(1).scale.y
	for part in house.get_children():
		if not part.has_meta("station_source"):continue
		var key:String=part.get_meta("station_source")
		var rim:AABB
		if key.begins_with("双人床_"):
			rim=AABB(Vector3(-.79,0,-1.04),Vector3(1.58,1.145,.155))
		elif key=="工作台_iron@叶":
			rim=AABB(Vector3(-.9,0,-.42),Vector3(1.8,1.10,.73))
		else:continue
		if part.position.y>rail.position.y:continue
		for i in range(1,rail.get_child_count()):
			var cloth=rail.get_child(i)
			var extent=(part.transform.affine_inverse()*rail.transform*cloth.transform)*cloth.mesh.get_aabb()
			if rim.grow(.028).intersects(extent):
				drop=minf(drop,rail.position.y-part.position.y-rim.end.y-.034)
	if drop>.1:
		for i in range(1,rail.get_child_count()):rail.get_child(i).scale.y=drop

func polish(house: Node3D, id: String):
	if id not in STREET:return
	for node in house.get_children():
		if node is Node3D and node.position.y>3. and node.get_child_count()>=2 and node.get_child(0) is MeshInstance3D and node.get_child(0).mesh is CylinderMesh:
			for i in range(1,node.get_child_count()):
				var cloth=node.get_child(i)
				if cloth.material_override is ShaderMaterial and cloth.material_override.get_shader_parameter("mode")==4:
					cloth.mesh=_gather()
					cloth.material_override.set_shader_parameter("sewn",true)
			_hem(house,node)
		if not node.has_meta("station_source") or node.position.y<3.:continue
		var key:String=node.get_meta("station_source")
		var kind=""
		if key.begins_with("挂衣钩和鞋_"):kind="coats"
		elif key.begins_with("瓷砖炉_"):kind="stove"
		elif key=="秋千椅_C@叶":kind="swing"
		elif key.begins_with("双人床_"):kind="quilt"
		elif key=="工作台_iron@叶":kind="bench"
		else:continue
		node.mesh=_base(key,kind,node.mesh)
		var detail=MeshInstance3D.new()
		detail.name="Station_"+kind
		detail.mesh=_piece(kind)
		detail.material_override=_finish(kind+key.get_slice("_",1).left(1))
		node.add_child(detail)
