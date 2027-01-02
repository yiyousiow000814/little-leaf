extends RefCounted
## Source-owner data for the explicit #740 Maiqiu joint response, 7c39c1fe.
## Run only while baking after the original indexed cuts. A triangle split by
## an earlier edit keeps its original owner ID; already retired IDs are absent.
## Do not infer ownership from coordinates. The assembler must verify each
## original source packet before using this final-stage helper.
const FILE := "res://terrain/places/mai_author_legacy.json"
const DATA_SHA256 := "9914a3119e32df7ab2fe11e74a6f399876507febe24742c0172b0090697c7997"
const BASE := "aafa68981f34"
const COUNTS := [1149529,466888,267827,87096,75283]

static func _row_valid(row, width:int, count:int)->bool:
	if not row is Array or row.size()!=width:return false
	for value in row:
		if not (value is float or value is int) or not is_finite(float(value)):return false
	var a:=int(row[0]);var b:=int(row[1])
	return float(a)==row[0] and float(b)==row[1] and a>=0 and a<b and b<=count

# Preserve the exact author JSON, then compile dense index-addressed actions.
# No lookup or rounding by world position; no overlapping duplicate operations.
static func prepare()->Dictionary:
	if FileAccess.get_sha256(FILE)!=DATA_SHA256:return {}
	var data=JSON.parse_string(FileAccess.get_file_as_string(FILE))
	if not data is Dictionary or data.get("基准")!=BASE or not data.get("段") is Dictionary or data["段"].size()!=11:return {}
	var pages:Dictionary={}
	var totals:=[0,0,0,0,0]
	for text_key in data["段"]:
		var spec:Dictionary=data["段"][text_key]
		var source:String=spec.get("文件","")
		if source not in ["wheat/village.bin","terrain/places/junctions.bin"] or not String(text_key).is_valid_int():return {}
		var offset:=int(text_key);var count:=int(spec.get("三角面",-1));var sha:String=spec.get("顶点sha256","")
		if offset<0 or count<=0 or count!=spec.get("三角面") or sha.length()!=64:return {}
		var deletes:=PackedByteArray();deletes.resize(count)
		var moves:=PackedInt32Array();moves.resize(count);moves.fill(-1)
		var slants:=PackedInt32Array();slants.resize(count);slants.fill(-1)
		var move_rows:Array=[];var slant_rows:Array=[]
		var raw_counts:=[0,0,0,0]
		for row in spec.get("拿掉",[]):
			if not _row_valid(row,2,count):return {}
			for i in range(int(row[0]),int(row[1])):
				if deletes[i]!=0:return {}
				deletes[i]=1;raw_counts[0]+=1
		for row in spec.get("搬",[]):
			if not _row_valid(row,5,count):return {}
			var v:Array=row.slice(2);v.make_read_only();var at:=move_rows.size();move_rows.append(v)
			for i in range(int(row[0]),int(row[1])):
				if deletes[i]!=0 or moves[i]>=0:return {}
				moves[i]=at;raw_counts[1]+=1
		for row in spec.get("斜搬",[]):
			if not _row_valid(row,7,count):return {}
			var v:Array=row.slice(2);v.make_read_only();var at:=slant_rows.size();slant_rows.append(v)
			for i in range(int(row[0]),int(row[1])):
				if deletes[i]!=0 or slants[i]>=0:return {}
				slants[i]=at;raw_counts[2]+=1
				if moves[i]>=0:raw_counts[3]+=1
		move_rows.make_read_only();slant_rows.make_read_only();raw_counts.make_read_only()
		var page:Dictionary={"source":source,"offset":offset,"count":count,"sha":sha,"deletes":deletes,"moves":moves,"slants":slants,"move_rows":move_rows,"slant_rows":slant_rows,"raw_counts":raw_counts}
		page.make_read_only();pages[source+":"+str(offset)]=page
		totals[0]+=count
		for k in 4:totals[k+1]+=raw_counts[k]
	if pages.size()!=11 or totals!=COUNTS:return {}
	pages.make_read_only();return pages

static func verify_source(source:String,offset:int,raw_pos:PackedByteArray,prepared:Dictionary)->bool:
	var page:Dictionary=prepared.get(source+":"+str(offset),{})
	if page.is_empty() or raw_pos.size()!=page.count*36:return false
	var check:=HashingContext.new()
	if check.start(HashingContext.HASH_SHA256)!=OK:return false
	if check.update(raw_pos)!=OK:return false
	return check.finish().hex_encode()==page.sha

# A negative ID is permitted ONLY for an independently proved synthetic
# non-target fragment. If a replacement derives from a targeted source owner,
# supply the actual parent raw ID instead. Any other negative/out-of-range ID
# is a hard fault. The caller owns the lineage proof, not this data helper.
static func action_for(source:String,offset:int,id:int,prepared:Dictionary)->Dictionary:
	var page:Dictionary=prepared.get(source+":"+str(offset),{})
	if page.is_empty() or id< -1 or id>=page.count:return {"ok":false}
	if id==-1:return {"ok":true,"delete":false,"move":[],"slant":[]}
	var m:int=page.moves[id];var s:int=page.slants[id]
	return {"ok":true,"delete":page.deletes[id]!=0,"move":page.move_rows[m] if m>=0 else [],"slant":page.slant_rows[s] if s>=0 else []}

static func _fail(reason:String)->Dictionary:
	return {"ok":false,"reason":reason}

# Caller has already verified the original source packet, and propagated raw
# identities through the complete original stock pipeline. Widths are per
# vertex: raw XYZ/normal/RGBA or their actual UV/UV2 extension. Process at the
# final bake stage, never on an already-transformed final snapshot.
static func apply(source:String,offset:int,geo:Array,raw_ids:PackedInt32Array,prepared:Dictionary,widths:PackedInt32Array=PackedInt32Array([12,12,16]))->Dictionary:
	var page:Dictionary=prepared.get(source+":"+str(offset),{})
	if page.is_empty():return _fail("unknown author source/offset")
	if widths!=PackedInt32Array([12,12,16]) and widths!=PackedInt32Array([12,12,16,8,8]):return _fail("unexpected channel widths")
	if geo.size()!=widths.size():return _fail("channel count")
	var count:=raw_ids.size()
	for k in widths.size():
		if not geo[k] is PackedByteArray or geo[k].size()!=count*widths[k]*3:return _fail("channel length")
	var delete_flags:PackedByteArray=page.deletes
	var move_index:PackedInt32Array=page.moves
	var slant_index:PackedInt32Array=page.slants
	var seen:=PackedByteArray();seen.resize(page.count)
	var raw_seen:=[0,0,0,0];var live:=[0,0,0,0];var generated:=0
	var keep_runs:=PackedInt32Array();var start:=0
	for i in count:
		var id:=raw_ids[i]
		if id< -1 or id>=page.count:return _fail("raw ordinal outside exact source")
		if id==-1:
			generated+=1
			continue
		var drop:=delete_flags[id]!=0;var move:=move_index[id]>=0;var slant:=slant_index[id]>=0
		if seen[id]==0:
			seen[id]=1;raw_seen[0]+=1
			if drop:raw_seen[1]+=1
			if move:raw_seen[2]+=1
			if slant:raw_seen[3]+=1
		if drop:
			live[0]+=1
			if start<i:keep_runs.append(start);keep_runs.append(i)
			start=i+1
		else:
			if move:live[1]+=1
			if slant:live[2]+=1
			if move and slant:live[3]+=1
	if start<count:keep_runs.append(start);keep_runs.append(count)
	var result:Array=[]
	for k in widths.size():
		var stride:=widths[k]*3;var channel:=PackedByteArray()
		for i in range(0,keep_runs.size(),2):channel.append_array(geo[k].slice(keep_runs[i]*stride,keep_runs[i+1]*stride))
		result.append(channel)
	var ids:=PackedInt32Array()
	for i in range(0,keep_runs.size(),2):ids.append_array(raw_ids.slice(keep_runs[i],keep_runs[i+1]))
	var positions:PackedByteArray=result[0]
	for face in ids.size():
		var id:=ids[face]
		if id<0:continue
		var m:=move_index[id];var s:=slant_index[id]
		if m<0 and s<0:continue
		var rigid:Array=page.move_rows[m] if m>=0 else []
		var shear:Array=page.slant_rows[s] if s>=0 else []
		for k in 3:
			var at:=face*36+k*12
			# Author order: rigid translation first, store the resulting float32
			# vertex, then raise Y by the stated affine expression at that X/Z.
			if m>=0:
				for c in 3:
					var delta:float=rigid[c]
					if delta!=0.:positions.encode_float(at+c*4,positions.decode_float(at+c*4)+delta)
			if s>=0:
				var x:=positions.decode_float(at);var z:=positions.decode_float(at+8)
				var dy:float=shear[2]*(x-shear[0])+shear[3]*(z-shear[1])+shear[4]
				if dy!=0.:positions.encode_float(at+4,positions.decode_float(at+4)+dy)
	result[0]=positions
	# Normals, color, UV and UV2 are deliberately copied verbatim. The author
	# only supplies a vertex-Y shear, not a new lighting/material instruction.
	var stats:Dictionary={"input_faces":count,"output_faces":ids.size(),"generated_passthrough":generated,"deleted_live":live[0],"moved_live":live[1],"slanted_live":live[2],"both_live":live[3],"unique_raw_seen":raw_seen[0],"unique_raw_deleted":raw_seen[1],"unique_raw_moved":raw_seen[2],"unique_raw_slanted":raw_seen[3],"deleted_raw_already_absent":page.raw_counts[0]-raw_seen[1],"moved_raw_absent":page.raw_counts[1]-raw_seen[2],"slanted_raw_absent":page.raw_counts[2]-raw_seen[3]}
	return {"ok":true,"geo":result,"raw_ids":ids,"stats":stats}
