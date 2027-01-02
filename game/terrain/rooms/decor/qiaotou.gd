extends "res://terrain/rooms/decor/mai.gd"
## Only these ten Qiaotou households use the Road 21 finish book.
const IDS=["11735","11736","11737","11738","11739","11740","11741","11742","11743","11744"]
const LIBRARY="res://terrain/rooms/decor/qiaotou_folds.bin"
var folds:FileAccess
var table:Dictionary
var base:int
var cold_us:=0
func _init():
	super("qiaotou")
	folds=FileAccess.open(LIBRARY,FileAccess.READ)
	table=folds.get_var()
	base=folds.get_position()

func _near_item(key:String)->bool:
	return not key.begins_with("椅_") and super(key)

var fittings:Dictionary={}
func _local_piece(old:ArrayMesh,key:String)->ArrayMesh:
	if fittings.has(key):return fittings[key]
	var spec=manifest.craft[key]
	var mesh:=ArrayMesh.new()
	var body:=old.surface_get_arrays(0)
	var tri:PackedInt32Array=body[Mesh.ARRAY_INDEX]
	assert(tri.size()==int(spec[0])*3)
	var keep:=PackedInt32Array()
	for span in spec[1]:
		keep.append_array(tri.slice(3*int(span[0]),3*int(span[1])))
	if not keep.is_empty():
		body[Mesh.ARRAY_INDEX]=keep
		var custom=old.surface_get_format(0)&(7<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,body,[],{},custom)
		mesh.surface_set_material(0,old.surface_get_material(0))
	var bytes=_read(spec[2])
	var n:=int(bytes.size()/40)
	var attr=[]
	attr.resize(Mesh.ARRAY_MAX)
	attr[Mesh.ARRAY_VERTEX]=bytes.slice(0,12*n).to_vector3_array()
	attr[Mesh.ARRAY_NORMAL]=bytes.slice(12*n,24*n).to_vector3_array()
	attr[Mesh.ARRAY_COLOR]=bytes.slice(24*n).to_color_array()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,attr)
	var mat:=StandardMaterial3D.new()
	mat.roughness=.82
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=true
	mesh.surface_set_material(mesh.get_surface_count()-1,mat)
	fittings[key]=mesh
	return mesh

# The old village bundle omitted upper-storey drapes. Rebuild only
# those bars, then fit all new folds and matching hardware together.
func _dress(house,plan):
	for row in plan.fit:
		for node in house.get_children():
			if node is MeshInstance3D and node.position.distance_to(Vector3(row[1],row[2],row[3]))<.003:
				node.mesh=_local_piece(node.mesh,row[0])
				node.set_meta("detail",row[0])
				break
	for row in plan.returns:
		for node in house.get_children():
			if node is MeshInstance3D and node.position.distance_to(Vector3(row[0],row[1],row[2]))<.003:
				node.position.y=row[3]
				node.scale*=Vector3(row[4],row[4],1.)
				node.set_meta("return",true)
				break
	if not plan.extra.is_empty():
		var maker=preload("res://town/furnish.gd").new()
		for row in plan.extra:maker._panel(house,row)
	var replaced:=0
	for v in plan.replace:
		for node in house.get_children():
			if node is MeshInstance3D and node.position.distance_to(Vector3(v[0],v[1],v[2]))<.01:
				node.free()
				replaced+=1
				break
	assert(replaced==plan.replace.size())
	super(house,plan)

func _pleats(span:float,drop:float,inset:bool)->ArrayMesh:
	var key:=Vector3(span,drop,float(inset))
	if shapes.has(key):return shapes[key]
	var tick:=Time.get_ticks_usec()
	var p:Array=table[key]
	folds.seek(base+p[0])
	var arrays:Array=bytes_to_var(folds.get_buffer(p[1]).decompress(p[2],FileAccess.COMPRESSION_DEFLATE))
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.custom_aabb=mesh.get_aabb().grow(.09)
	shapes[key]=mesh
	cold_us+=Time.get_ticks_usec()-tick
	return mesh
