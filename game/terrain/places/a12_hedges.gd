extends RefCounted
## A12 original old hedge owner identities, with exact pre-existing stock
## corridor replacement lineage. Before the corridor the original 8462
## ordered X/Z keys own these faces; after it precisely 251 keys are replaced.
## Do not accept either form interchangeably at the same stage.
const BANK := "res://terrain/places/a12_hedges.bin"
const OFFSET := 11943514
const COUNT := 8462
const REMAPPED := 251
const BANK_SHA256 := "9c10ef94d1d07fd7e91114969afb6e734e45d02773b131564b90a6ec1e85e262"

static func _add(index:Dictionary,tri:PackedVector2Array,id:int)->bool:
	var a:=tri[0];var b:=tri[1];var c:=tri[2]
	if not index.has(a):index[a]={}
	if not index[a].has(b):index[a][b]={}
	if index[a][b].has(c):return false
	index[a][b][c]=id
	return true

static func _id(index:Dictionary,a:Vector2,b:Vector2,c:Vector2)->int:
	if not index.has(a) or not index[a].has(b):return -1
	return index[a][b].get(c,-1)

static func _freeze(index:Dictionary)->void:
	for a in index:
		for b in index[a]:index[a][b].make_read_only()
		index[a].make_read_only()
	index.make_read_only()

static func _read_tri(file:FileAccess)->PackedVector2Array:
	var tri:=PackedVector2Array()
	for k in 3:tri.append(Vector2(file.get_float(),file.get_float()))
	return tri

# Main-thread atomic preflight. The immutable worker snapshot carries two
# separate source stages; the stock hedge and late trim use only live keys.
static func prepare()->Dictionary:
	if FileAccess.get_sha256(BANK)!=BANK_SHA256:return {}
	var file:=FileAccess.open(BANK,FileAccess.READ)
	if file==null or file.get_length()!=16+COUNT*24+REMAPPED*48:return {}
	if file.get_buffer(4).get_string_from_ascii()!="A12R" or file.get_32()!=OFFSET or file.get_32()!=COUNT or file.get_32()!=REMAPPED:return {}
	var raw:Dictionary={}
	var live_rows:Array[PackedVector2Array]=[]
	for i in COUNT:
		var tri:=_read_tri(file)
		if not _add(raw,tri,i):return {}
		live_rows.append(tri)
	var changed:Dictionary={}
	for i in REMAPPED:
		var source:=_read_tri(file);var target:=_read_tri(file)
		var id:=_id(raw,source[0],source[1],source[2])
		if id<0 or changed.has(id) or _id(raw,target[0],target[1],target[2])>=0:return {}
		changed[id]=true
		live_rows[id]=target
	var live:Dictionary={}
	for i in COUNT:
		if not _add(live,live_rows[i],i):return {}
	_freeze(raw);_freeze(live);changed.make_read_only()
	var result:Dictionary={"raw":raw,"live":live,"changed":changed}
	result.make_read_only()
	return result

static func _lookup(v:PackedVector3Array,i:int,index:Dictionary)->int:
	var a:=Vector2(v[i].x,v[i].z)
	if not index.has(a):return -1
	var b:=Vector2(v[i+1].x,v[i+1].z)
	if not index[a].has(b):return -1
	var c:=Vector2(v[i+2].x,v[i+2].z)
	return index[a][b].get(c,-1)

static func matches(v:PackedVector3Array,i:int,prepared:Dictionary)->bool:
	return not prepared.is_empty() and _lookup(v,i,prepared["live"])>=0

static func matches_raw(v:PackedVector3Array,i:int,prepared:Dictionary)->bool:
	return not prepared.is_empty() and _lookup(v,i,prepared["raw"])>=0

# Exact full-packet qualification: every target identity appears once, no
# cross-stage 251 alternates. The production corridor additionally verifies
# all of its 396 ordered three-channel source/replacement records directly.
static func _verify(geo:Array,prepared:Dictionary,post:bool)->bool:
	if prepared.is_empty() or geo.size()!=3 or geo[0].size()%36 or geo[1].size()!=geo[0].size() or geo[2].size()*3!=geo[0].size()*4:return false
	var index:Dictionary=prepared["live" if post else "raw"]
	var other:Dictionary=prepared["raw" if post else "live"]
	var changed:Dictionary=prepared["changed"]
	var seen:=PackedByteArray();seen.resize(COUNT)
	var found:=0
	var v:PackedVector3Array=geo[0].to_vector3_array()
	for i in range(0,v.size(),3):
		var id:=_lookup(v,i,index)
		if id>=0:
			if seen[id]!=0:return false
			seen[id]=1;found+=1
		elif changed.has(_lookup(v,i,other)):return false
	return found==COUNT

static func verify_raw(geo:Array,prepared:Dictionary)->bool:
	return _verify(geo,prepared,false)

static func verify_post_corridor(geo:Array,prepared:Dictionary)->bool:
	return _verify(geo,prepared,true)

# After stock indexed cuts and both card passes; preserve all remaining
# vertex, normal and colour bytes exactly in source order.
static func retire(geo:Array,prepared:Dictionary)->int:
	if prepared.is_empty() or geo.size()!=3 or geo[0].size()%36 or geo[1].size()!=geo[0].size() or geo[2].size()*3!=geo[0].size()*4:return -1
	var index:Dictionary=prepared["live"]
	var v:PackedVector3Array=geo[0].to_vector3_array()
	var runs:=PackedInt32Array()
	for i in range(0,v.size(),3):
		if _lookup(v,i,index)<0:continue
		var face:=i/3
		if runs.size()>0 and runs[-1]==face:runs[-1]+=1
		else:runs.append(face);runs.append(face+1)
	var removed:=0
	for i in range(0,runs.size(),2):removed+=runs[i+1]-runs[i]
	if removed==0:return 0
	for channel in 3:
		var stride:=48 if channel==2 else 36
		var kept:=PackedByteArray()
		var start:=0
		for i in range(0,runs.size(),2):
			kept.append_array(geo[channel].slice(start,runs[i]*stride))
			start=runs[i+1]*stride
		kept.append_array(geo[channel].slice(start))
		geo[channel]=kept
	return removed
