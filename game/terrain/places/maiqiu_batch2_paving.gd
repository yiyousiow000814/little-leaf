extends RefCounted
## Second Wheat Hill batch, author A08/A12/A16. Exact original packet lineage.
## Load the immutable candidate bundle once before the places IO worker starts.
## Run only under the caller's shared A12/A16/A08 readiness snapshot. No global edits.
const DATA = "res://terrain/places/maiqiu_batch2_paving.bin"
var pages: Dictionary = {}
var valid: bool = false

func _init(path: String = DATA):
	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.is_empty():
		push_error("Maiqiu batch2 paving: missing source-locked data")
		return
	var decoded = JSON.parse_string(bytes.decompress_dynamic(-1, FileAccess.COMPRESSION_GZIP).get_string_from_utf8())
	if not decoded is Dictionary or decoded.get("format") != "maiqiu_batch2_exact_paving_v1":
		push_error("Maiqiu batch2 paving: invalid bundle")
		return
	pages = decoded.pages
	valid = true

func covers(source: String, offset: int) -> bool:
	var page = pages.get(str(offset))
	return valid and page != null and page.source == source

static func _fingerprint(raw: PackedByteArray, at: int, mode: String) -> PackedByteArray:
	if mode == "xyz":
		return raw.slice(at, at + 36)
	var result := PackedByteArray()
	for corner in 3:
		var cursor := at + corner * 12
		result.append_array(raw.slice(cursor, cursor + 4))
		result.append_array(raw.slice(cursor + 8, cursor + 12))
	return result

## Guard every addressed triangle in this exact stream before modifying a byte.
## Its index is the original raw ordinal mapped through exact source lane26 IDs
## and production mai_sample/slope/stone spans. Regrade can change Y but not XZ.
static func _matches(data: Array, widths: PackedInt32Array, count: int, rows: Array) -> bool:
	if data.size() != widths.size():
		return false
	for ch in widths.size():
		if data[ch].size() != count * widths[ch] * 3:
			return false
	var last := -1
	for row in rows:
		var i := int(row[0])
		if i <= last or i >= count:
			return false
		last = i
		if _fingerprint(data[0], i * 36, row[2]) != String(row[3]).hex_decode():
			return false
		for tri in row[4]:
			if tri.size() != 9:
				return false
	return true

## Interpolate only newly exposed boundary fragments. For exact original
## corners use verbatim original attribute bytes, including UV/UV2 and paint.
static func _vertex(raw: PackedByteArray, start: int, width: int, weights: Array, dest: PackedByteArray, normal: bool):
	for i in 3:
		if absf(float(weights[i]) - 1.0) < 0.0000000001 and absf(float(weights[(i+1)%3])) < 0.0000000001 and absf(float(weights[(i+2)%3])) < 0.0000000001:
			dest.append_array(raw.slice(start + i * width, start + (i + 1) * width))
			return
	var point := PackedFloat32Array()
	point.resize(width / 4)
	for k in point.size():
		var f := 0.0
		for i in 3:
			f += raw.decode_float(start + i * width + k * 4) * float(weights[i])
		point[k] = f
	if normal and point.size() == 3:
		var n := Vector3(point[0], point[1], point[2])
		if n.length_squared() > 0.000000001:
			n = n.normalized()
			point[0] = n.x
			point[1] = n.y
			point[2] = n.z
	dest.append_array(point.to_byte_array())

static func _cut(data: Array, widths: PackedInt32Array, count: int, rows: Array) -> bool:
	if not _matches(data, widths, count, rows):
		return false
	var output := []
	for ch in widths.size():
		var width := widths[ch]
		var step := width * 3
		var raw: PackedByteArray = data[ch]
		var dest := PackedByteArray()
		var cursor := 0
		for row in rows:
			var at := int(row[0]) * step
			dest.append_array(raw.slice(cursor, at))
			for tri in row[4]:
				for i in range(0,9,3):
					_vertex(raw, at, width, tri.slice(i,i+3), dest, ch == 1)
			cursor = at + step
		dest.append_array(raw.slice(cursor))
		output.append(dest)
	for ch in widths.size():
		data[ch] = output[ch]
	return true

## Immediately after current `hand_lane.take`, before other lane workers.
## That stage split original Maiqiu faces into a distinct UV/UV2 mesh. Do not
## skip it; preserve the original shader and both UV streams on retained faces.
func apply_lane(source: String, offset: int, meshes: Array, before: int) -> bool:
	if not covers(source, offset):
		return true
	var page: Dictionary = pages[str(offset)]
	if int(page.lane_input_faces) == 0:
		return true
	if meshes.size() != before + 1:
		push_error("Maiqiu batch2 paving: old lane extraction count changed %d" % offset)
		return false
	var panel: Array = meshes[before][0]
	var data := [panel[Mesh.ARRAY_VERTEX].to_byte_array(), panel[Mesh.ARRAY_NORMAL].to_byte_array(), panel[Mesh.ARRAY_COLOR].to_byte_array(), panel[Mesh.ARRAY_TEX_UV].to_byte_array(), panel[Mesh.ARRAY_TEX_UV2].to_byte_array()]
	if not _cut(data, PackedInt32Array([12,12,16,8,8]), int(page.lane_input_faces), page.lane):
		push_error("Maiqiu batch2 paving: original lane triangles changed %d" % offset)
		return false
	if data[0].is_empty():
		meshes.remove_at(before)
		return true
	panel[Mesh.ARRAY_VERTEX] = data[0].to_vector3_array()
	panel[Mesh.ARRAY_NORMAL] = data[1].to_vector3_array()
	panel[Mesh.ARRAY_COLOR] = data[2].to_color_array()
	panel[Mesh.ARRAY_TEX_UV] = data[3].to_vector2_array()
	panel[Mesh.ARRAY_TEX_UV2] = data[4].to_vector2_array()
	return true

## After mai_sample/slope/stone.remove_old (all existing fixed counts/spans),
## before forest/mai_paving/surface aggregation and collision construction.
func apply_late(source: String, offset: int, geo: Array) -> bool:
	if not covers(source, offset):
		return true
	var page: Dictionary = pages[str(offset)]
	if not _cut(geo, PackedInt32Array([12,12,16]), int(page.late_input_faces), page.late):
		push_error("Maiqiu batch2 paving: original late geometry/lineage changed %d" % offset)
		return false
	return true
