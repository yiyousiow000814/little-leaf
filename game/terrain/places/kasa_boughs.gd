extends RefCounted
## Preserve every surveyed transform, use the same LOD distances and leave
## the boles under the original collisions. District and country pages share
## the winter sets. Only a 150 m fringe can select a winter tree outside Kasa.
const BOUNDS:=Rect2(21534.,5970.,732.,690.)
const TYPES:={"pine":0,"fir":0,"windpine":0,"针叶树":0,"round":1,"lime":1,"阔叶树":1,
	"birch":2,"白桦":2,"sakura":3,"redmaple":3,"orange_t":3,"橙黄秋叶树":3}
const Read=preload("res://terrain/places/lookout.gd")
const BANK="res://terrain/places/kasa_boughs.bin"

static func stays(p:Vector2) -> bool:
	var distance:=p.distance_to(p.clamp(BOUNDS.position,BOUNDS.end))
	if distance<=0.:return true
	if distance>=150.:return false
	var threshold:=smoothstep(21.,148.,distance)
	return posmod(hash(p),10000)>=threshold*10000.

static func grove(groups:Dictionary):
	for kind in groups.keys():
		if not TYPES.has(kind) or groups[kind].is_empty():continue
		var sample:Array=groups[kind][0]
		if not BOUNDS.grow(320.).has_point(Vector2(sample[0],sample[2])):continue
		var live:=[]
		var winter:=[]
		for item in groups[kind]:
			var dst:=winter if stays(Vector2(item[0],item[2])) else live
			dst.append(item)
		if winter.is_empty():continue
		if live.is_empty():groups.erase(kind)
		else:groups[kind]=live
		var alias:="kasa_%d"%TYPES[kind]
		if not groups.has(alias):groups[alias]=[]
		groups[alias].append_array(winter)

static func fringe(host,key:int,groups:Array,floats:PackedFloat32Array) -> Array:
	# Reorder only the local 16-float records. Rooted understorey records
	# remain first in each sub-batch, as required by forest97._sprout.
	var start:=0
	var result:=[]
	var packed:=PackedFloat32Array()
	for group in groups:
		var base:=int(group[0])
		var species:String=host.species[base]
		var rows:=[PackedFloat32Array(),PackedFloat32Array()]
		var rooted:=[0,0]
		for i in int(group[1]):
			var slot:=int(TYPES.has(species) and stays(Vector2(floats[start+3],floats[start+11])))
			rows[slot].append_array(floats.slice(start,start+16))
			if group.size()>2 and i<int(group[2]):rooted[slot]+=1
			start+=16
		for which in 2:
			if rows[which].is_empty():continue
			result.append([base if which==0 else 100+TYPES[species],rows[which].size()>>4,rooted[which]])
			packed.append_array(rows[which])
	assert(packed.size()==floats.size())
	host.fringe_groups[key]=result
	return [result,packed]

static func model(cache:Dictionary,id:int,level:int,variant:int) -> ArrayMesh:
	var index:=(id*3+level)*4+variant
	var name:="caps%d"%index
	if cache.has(name):return cache[name]
	var file:=FileAccess.open(BANK,FileAccess.READ)
	if not cache.has("kasa_offsets"):
		var offsets:=PackedInt32Array()
		while file.get_position()<file.get_length():
			offsets.append(file.get_position())
			for block in 5:
				file.get_32()
				var length:=file.get_32()
				file.seek(file.get_position()+length)
		assert(offsets.size()==48)
		cache["kasa_offsets"]=offsets
		var paint:=ShaderMaterial.new()
		paint.shader=preload("res://terrain/places/kasa_boughs.gdshader")
		cache["kasa_paint"]=paint
	file.seek(cache["kasa_offsets"][index])
	var a:=[]
	a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX]=Read.block(file).to_vector3_array()
	a[Mesh.ARRAY_NORMAL]=Read.block(file).to_vector3_array()
	a[Mesh.ARRAY_COLOR]=Read.block(file).to_color_array()
	a[Mesh.ARRAY_TEX_UV]=Read.block(file).to_vector2_array()
	a[Mesh.ARRAY_INDEX]=Read.block(file).to_int32_array()
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
	mesh.surface_set_material(0,cache["kasa_paint"])
	cache[name]=mesh
	return mesh
