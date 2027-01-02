extends RefCounted
## Local stair cuts and the house move use the same offsets for streamed
## shells, hinges and interiors. The source archive is shared with village QA.
const SHIFT = preload("res://terrain/places/ferry_yard.gd").SHIFT
static var file := FileAccess.get_file_as_bytes("res://terrain/places/dukou_halls.bin")
static var begin := 4 + file.decode_u32(0)
static var header: Dictionary = JSON.parse_string(file.slice(4,begin).get_string_from_utf8())

static func blob(record: Array) -> PackedByteArray:
	var i := begin + int(record[0])
	return file.slice(i, i + int(record[1])).decompress(int(record[2]), FileAccess.COMPRESSION_DEFLATE)

static func shell(key: int, geo: Array, edges: Array):
	if header.move.has(float(key)):
		for part in [geo,edges]:
			if part.is_empty():continue
			var v = part[0].to_vector3_array()
			for j in v.size():v[j] += SHIFT
			part[0] = v.to_byte_array()
	elif header.shell.has(str(key)):
		var cuts = header.shell[str(key)]
		for i in 3:geo[i] = blob(cuts[i])
		edges.clear()

static func entries(doors: Dictionary):
	for d in doors["11202"]:
		d[0] += SHIFT.x
		d[2] += SHIFT.z
	for id in header.cases:
		doors[id][0][1] -= header.cases[id][0]
