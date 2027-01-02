extends "res://terrain/rooms/decor/mai.gd"
## Only these eight Luoyu households use the Road 20 finish book.
const IDS=["12309","12310","12311","12312","12313","12314","12315","12316"]
const LIBRARY="res://terrain/rooms/decor/luoyu_folds.bin"
var folds:FileAccess
var table:Dictionary
var base:int
var cold_us:=0
func _init():
	super("luoyu")
	folds=FileAccess.open(LIBRARY,FileAccess.READ)
	table=folds.get_var()
	base=folds.get_position()

func _near_item(key:String)->bool:
	return not key.begins_with("椅_") and super(key)

var fittings:Dictionary={}
func _quill_fitting(old:ArrayMesh,case:int)->ArrayMesh:
	if fittings.has(case):return fittings[case]
	# Keep all original shelves, ink pots and paper. Replace ONLY
	# the square-stick pens and the bundles, in local coordinates.
	var mesh:=ArrayMesh.new()
	var body:=old.surface_get_arrays(0)
	var tri:PackedInt32Array=body[Mesh.ARRAY_INDEX]
	assert(tri.size()==(584 if case==0 else 21204)*3)
	var keep=tri.slice(0,3*(212 if case==0 else 84))
	if case==0:keep.append_array(tri.slice(3*572))
	body[Mesh.ARRAY_INDEX]=keep
	var custom=old.surface_get_format(0)&(7<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,body,[],{},custom)
	mesh.surface_set_material(0,old.surface_get_material(0))
	var bytes=_read(manifest.quills[case])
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
	mesh.surface_set_material(1,mat)
	fittings[case]=mesh
	return mesh

func _dress(house,plan):
	var at={12310:Vector3(-3.6,0,-1.),12314:Vector3(2.88,0,-1.4),12315:Vector3(-.07,0,-.65)}
	var id=int(plan.id)
	if at.has(id):
		for child in house.get_children():
			if child is MeshInstance3D and child.position.distance_to(at[id])<.004:
				child.mesh=_quill_fitting(child.mesh,1 if id==12315 else 0)
				child.name="Quills"
				break
		assert(house.has_node("Quills"))
	# Shorten only the textiles, dried stems and bracket that intersect a new shelf.
	for p in plan.returns:
		for node in house.get_children():
			if node is MeshInstance3D and node.position.distance_to(Vector3(p[0],p[1],p[2]))<.003:
				node.scale.y=p[3]
				break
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
