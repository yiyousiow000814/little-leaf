extends RefCounted
## Final, offline-baked exact Maiqiu source streams. A page owns its raw
## original packet, original lane UV/UV2 stream and original final material
## bucket. Nothing is fitted or moved at runtime; rendering and collision
## consume the same final arrays.
const MANIFEST := "res://terrain/places/mai_joint_snapshot.json"
const BANK := "res://terrain/places/mai_joint_snapshot.bin"
const FORMAT := "mai_joint_snapshot_v1"
const SOURCES := {
	4657422:"wheat/village.bin", 5008170:"wheat/village.bin",
	5577270:"wheat/village.bin", 5676131:"wheat/village.bin",
	5714268:"wheat/village.bin", 5735881:"wheat/village.bin",
	6514775:"terrain/places/junctions.bin", 7010570:"terrain/places/junctions.bin",
	7228955:"wheat/village.bin", 11943514:"wheat/village.bin", 21237359:"wheat/village.bin",
}
var pages:Dictionary={}
var valid:=false

static func sha(data:PackedByteArray)->String:
	var h:=HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	if not data.is_empty():h.update(data)
	return h.finish().hex_encode()

func prepare(expected_manifest_sha:String)->bool:
	valid=false
	pages={}
	if expected_manifest_sha.is_empty() or FileAccess.get_sha256(MANIFEST)!=expected_manifest_sha:return false
	var parsed=JSON.parse_string(FileAccess.get_file_as_string(MANIFEST))
	if not parsed is Dictionary or parsed.get("format")!=FORMAT:return false
	if not parsed.get("pages") is Dictionary or parsed.pages.size()!=SOURCES.size():return false
	if not parsed.get("inputs") is Dictionary or parsed.inputs.is_empty():return false
	if FileAccess.get_sha256(BANK)!=str(parsed.get("bank_sha256","")):return false
	var bank:=FileAccess.open(BANK,FileAccess.READ)
	if bank==null or bank.get_buffer(4).get_string_from_ascii()!="MJ01":return false
	if bank.get_length()!=int(parsed.get("bank_bytes",0)):return false
	for path:String in parsed.inputs:
		if FileAccess.get_sha256(path)!=str(parsed.inputs[path]):return false
	var prev:=4
	for key in parsed.pages:
		var page:Dictionary=parsed.pages[key]
		var off:=int(key)
		if not SOURCES.has(off) or page.get("source")!=SOURCES[off]:return false
		if int(page.get("address",-1))!=prev or int(page.get("bytes",0))<=0:return false
		if not _meta_stream(page.get("geometry",[]),PackedInt32Array([12,12,16])):return false
		if not page.get("lane",[]) is Array:return false
		if not page.lane.is_empty() and not _meta_stream(page.lane,PackedInt32Array([12,12,16,8,8])):return false
		prev+=int(page.bytes)
		if prev>bank.get_length():return false
	if prev!=bank.get_length():return false
	pages=parsed.pages
	pages.make_read_only()
	valid=true
	return true

static func _meta_stream(data:Array,widths:PackedInt32Array)->bool:
	if data.size()!=widths.size():return false
	var count:=-1
	for i in data.size():
		var row:Dictionary=data[i]
		var raw:=int(row.get("raw",-1))
		if raw<0 or raw%(widths[i]*3)!=0:return false
		var nr:=raw/(widths[i]*3)
		if count<0:count=nr
		elif count!=nr:return false
		if String(row.get("sha256","")).length()!=64:return false
	return true

func covers(source:String,offset:int)->bool:
	return SOURCES.get(offset,"")==source

func read(source:String,offset:int)->Dictionary:
	if not valid or not covers(source,offset):return {}
	var page:Dictionary=pages.get(str(offset),{})
	if page.is_empty():return {}
	var f:=FileAccess.open(BANK,FileAccess.READ)
	if f==null:return {}
	f.seek(int(page.address))
	var geometry:=_read_stream(f,page.geometry)
	if geometry.size()!=3:return {}
	var lane:Array=[]
	if not page.lane.is_empty():
		lane=_read_stream(f,page.lane)
		if lane.size()!=5:return {}
	if f.get_position()!=int(page.address)+int(page.bytes):return {}
	return {"geometry":geometry,"lane":lane}

static func _read_stream(f:FileAccess,meta:Array)->Array:
	var out:=[]
	for row:Dictionary in meta:
		var n:=f.get_32()
		var z:=f.get_32()
		if n!=int(row.raw) or z>f.get_length()-f.get_position():return []
		var bytes:=f.get_buffer(z)
		var raw:=bytes.decompress(n,FileAccess.COMPRESSION_DEFLATE) if n>0 else PackedByteArray()
		if raw.size()!=n or sha(raw)!=row.sha256:return []
		out.append(raw)
	return out
