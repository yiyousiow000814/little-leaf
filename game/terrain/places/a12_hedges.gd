extends RefCounted
## Exact supplemental old hedge owners from #740 A12, original wheat map
## line ordinals 28, 46, 47, 54. Existing A08 target faces are excluded.
## Keep old indexed cuts and generated leaf RNG; match only ordered X/Z
## triples, unchanged by the original survey height adjustments.
const BANK := "res://terrain/places/a12_hedges.bin"
const OFFSET := 11943514
const COUNT := 8462
const BANK_SHA256 := "575ff3080f8dc3eb84425c4211a9b6c2f53e72f279c1e7c7a37e15668fe6edd9"

# One main-thread source preflight. The worker receives immutable data.
static func prepare()->Dictionary:
	if FileAccess.get_sha256(BANK) != BANK_SHA256:return {}
	var file := FileAccess.open(BANK,FileAccess.READ)
	if file == null or file.get_length() != 12+COUNT*24:return {}
	if file.get_buffer(4).get_string_from_ascii() != "A12H" or file.get_32() != OFFSET or file.get_32() != COUNT:return {}
	var firsts:={}
	for j in COUNT:
		var a:=Vector2(file.get_float(),file.get_float())
		var b:=Vector2(file.get_float(),file.get_float())
		var c:=Vector2(file.get_float(),file.get_float())
		if not firsts.has(a):firsts[a]={}
		if not firsts[a].has(b):firsts[a][b]={}
		if firsts[a][b].has(c):return {}
		firsts[a][b][c]=true
	for a in firsts:
		for b in firsts[a]:firsts[a][b].make_read_only()
		firsts[a].make_read_only()
	firsts.make_read_only()
	return firsts

static func matches(v:PackedVector3Array,i:int,prepared:Dictionary)->bool:
	var a:=Vector2(v[i].x,v[i].z)
	if not prepared.has(a):return false
	var b:=Vector2(v[i+1].x,v[i+1].z)
	if not prepared[a].has(b):return false
	var c:=Vector2(v[i+2].x,v[i+2].z)
	return prepared[a][b].has(c)

# Run once, after every existing indexed removal and both card passes.
# Preserve every retained position, normal and color byte in source order.
static func retire(geo:Array,prepared:Dictionary)->int:
	if prepared.is_empty() or geo.size()!=3 or geo[0].size()%36 or geo[1].size()!=geo[0].size() or geo[2].size()*3!=geo[0].size()*4:return -1
	var v:PackedVector3Array=geo[0].to_vector3_array()
	var runs:=PackedInt32Array()
	for i in range(0,v.size(),3):
		if not matches(v,i,prepared):continue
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
