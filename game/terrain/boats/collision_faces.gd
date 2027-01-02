extends RefCounted
## Exact selected near-LOD exterior support/fitting triangles, generated from
## the authored GLBs. De-duplicated by coordinate, never scanned at runtime.
const SOURCE := "res://terrain/boats/collision_faces.bin"
const HASH := "654a4bc65afeaa179bfbdb065332fe881f6283d39f9fb2a63968b2dd912848a6"
const IDS := {"极光湾_冰海渔船":6,"共用_拖船":17,"共用_救援船":18,"共用_消防船":19,"共用_货轮":21}
const COUNTS := {6: 594, 17: 1235, 18: 1048, 19: 714, 21: 4276}
static var _cache:Dictionary={}
static var _checked:=false
static func faces(model:String)->PackedVector3Array:
	if not IDS.has(model):return PackedVector3Array()
	if not _checked:
		_checked=true
		if not _load():push_error("B28 collision bank invalid; preserving original deck collision")
	return _cache.get(IDS[model],PackedVector3Array())
static func _load()->bool:
	if FileAccess.get_sha256(SOURCE)!=HASH:return false
	var f:=FileAccess.open(SOURCE,FileAccess.READ)
	if f==null or f.get_buffer(4).get_string_from_ascii()!="B28C":return false
	if f.get_32()!=1 or f.get_32()!=COUNTS.size():return false
	var staged:Dictionary={}
	for _i in COUNTS.size():
		var id:=f.get_32()
		var count:=f.get_32()
		if not COUNTS.has(id) or count!=COUNTS[id] or staged.has(id) or f.get_position()+count*36>f.get_length():return false
		var verts:=PackedVector3Array()
		verts.resize(count*3)
		for j in verts.size():
			verts[j]=Vector3(f.get_float(),f.get_float(),f.get_float())
			if not verts[j].is_finite():return false
		staged[id]=verts
	if f.get_position()!=f.get_length():return false
	_cache=staged
	return true
