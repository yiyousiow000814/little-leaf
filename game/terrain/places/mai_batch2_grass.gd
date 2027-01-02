extends RefCounted
## Exact newly authored grass eligibility/stock paint plus gate63 ramp mask.
## Only the old paint's rejected seeds may consume these paint tuples.
## Shared once on the main thread before install_valid; read-only thereafter.
const SCRIPT_PATH := "res://terrain/places/mai_batch2_grass.gd"
const DATA := "res://terrain/places/mai_batch2_grass.bin"
const DATA_SHA256 := "8310def3e0df9d060722daf5052736891a007f8ec2138ab118eed4d66890473b"
const HEADER := 36
const SIZE := 6506016
static var _shared:RefCounted
static var _attempted := false
var v9:=preload("res://terrain/places/mai_v9_roots.gd").new()
var _raw := PackedByteArray()
var _w:int
var _h:int
var _ox:float
var _oz:float
static func shared() -> RefCounted:
	if _attempted:return _shared
	_attempted=true
	var script:Script=load(SCRIPT_PATH)
	var candidate=script.new()
	if candidate._load_exact():_shared=candidate
	return _shared
func _load_exact() -> bool:
	if not FileAccess.file_exists(DATA) or FileAccess.get_sha256(DATA)!=DATA_SHA256:
		push_error("Maiqiu authored grass data hash mismatch")
		return false
	var bytes:=FileAccess.get_file_as_bytes(DATA)
	if bytes.size()<8 or bytes.decode_u32(0)!=SIZE:
		push_error("Maiqiu authored grass data length mismatch")
		return false
	_raw=bytes.slice(4).decompress(SIZE,FileAccess.COMPRESSION_DEFLATE)
	if _raw.size()!=SIZE or _raw.slice(0,4).get_string_from_ascii()!="MQG3":
		push_error("Maiqiu authored grass data header mismatch")
		return false
	_w=_raw.decode_u32(4)
	_h=_raw.decode_u32(8)
	_ox=_raw.decode_double(12)
	_oz=_raw.decode_double(20)
	if _w!=1317 or _h!=1235 or _raw.decode_u32(28)!=259789 or _raw.decode_u32(32)!=100 or HEADER+_w*_h*4!=SIZE:
		push_error("Maiqiu authored grass cell count mismatch")
		return false
	return v9.load_data()
# Little-endian raw original stock paint RGBA. Zero means keep old logic;
# R=255 means exact gate63 ramp (including original blade spread) exclusion.
# All other nonzero entries are exact single-material grass class 1 or 7.
func paint_at(x:float,z:float)->int:
	var i:=floori((x-_ox)*2.)
	var j:=floori((z-_oz)*2.)
	if i<0 or j<0 or i>=_w or j>=_h:return 0
	return _raw.decode_u32(HEADER+4*(j*_w+i))
