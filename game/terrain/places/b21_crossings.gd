extends RefCounted
## The 12 accepted source-authored crossings from B21, applied to the existing
## street visual/physics packets. Original stream offsets stay unchanged.
## The immutable overlay is loaded once; unrelated packets never decompress it.
const FILE := "res://terrain/places/b21_crossings.bin"
var _index: Dictionary
var _data: PackedByteArray

func _init(path := FILE):
	var f := FileAccess.open(path, FileAccess.READ)
	if not f:
		push_error("B21 crossing bank is missing")
		return
	_index = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	_data = f.get_buffer(f.get_length() - f.get_position())

func covers(path: String, offset: int) -> bool:
	return _index.has(path) and _index[path].has(str(offset))

func patch(path: String, offset: int, geo: Array) -> Array:
	if not covers(path, offset):
		return geo
	var row: Array = _index[path][str(offset)]
	var count := int(row[0])
	if geo[0].size() != 36*count or geo[1].size() != 36*count or geo[2].size() != 48*count:
		push_error("B21 crossing packet size changed: %s / %d" % [path, offset])
		return geo
	# Verify source identity before editing indexed faces. Adding-only packets
	# verify the entire original positions and colours.
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	var drops: Array = row[2] if not row[2].is_empty() else [[0,count]]
	for channel in [0,2]:
		var stride := 36 if channel == 0 else 48
		for span in drops:
			h.update(geo[channel].slice(int(span[0])*stride, int(span[1])*stride))
	if h.finish().hex_encode() != row[3]:
		push_error("B21 crossing source faces changed: %s / %d" % [path, offset])
		return geo
	var start := int(row[5])
	var raw := PackedByteArray()
	if int(row[4]) > 0:
		raw = _data.slice(start, start+int(row[6])).decompress(int(row[7]), FileAccess.COMPRESSION_DEFLATE)
		if raw.size() != 120*int(row[4]):
			push_error("B21 crossing replacement packet has malformed data")
			return geo
	var cursor := 0
	for channel in 3:
		var stride := 48 if channel == 2 else 36
		var result := PackedByteArray()
		for run in row[1]:
			result.append_array(geo[channel].slice(int(run[0])*stride, int(run[1])*stride))
		var end := cursor+int(row[4])*stride
		result.append_array(raw.slice(cursor,end))
		geo[channel] = result
		cursor = end
	return geo
