extends RefCounted
## Surveyed assemblies own whole, disjoint triangle spans after the original
## wear and district patches. Footpath builds collision from this same mesh.
var index := {}
var district_cuts := {}

func _init():
	var active: Dictionary = preload("res://terrain/places/lamp_styles.gd").active_ids(false)
	var rows: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/lamp_shifts.json"))
	for path in rows:
		var chunks := {}
		for key in rows[path]:
			var batch: Array = rows[path][key]
			for row in batch[1]:
				var d: Array = row[3]
				row[3] = null if d.is_empty() or active.has(int(row[2])) else Vector3(d[0], d[1], d[2])
			chunks[int(key)] = batch
		index[path] = chunks

	# Most of the replaced poles never moved. Add their cuts only to the
	# selected streets. Preserve ascending order when a page also has moves.
	if active.is_empty():
		return
	# These faces are numbered after the original lamp, signal and station edits.
	# Keep their numbering separate so a new style never shifts a signal cut.
	var live: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/district_cuts.json"))
	if "--district-lamp-baseline" in OS.get_cmdline_user_args():live.clear()
	for path in live:
		var pages := {}
		for key in live[path]:
			var batch = live[path][key]
			for span in batch[1]:span[3] = null
			pages[int(key)] = batch
		district_cuts[path] = pages
	var extra: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/lamp_shifts_styles.json"))
	preload("res://terrain/places/village_survey.gd").cuts(extra)
	for path in extra:
		for key in extra[path]:
			var cut: Array = extra[path][key]
			var spans: Array = []
			for row in cut[1]:
				if active.has(int(row[2])):
					spans.append([row[0], row[1], row[2], null])
			if spans.is_empty():
				continue
			var chunks: Dictionary = index.get_or_add(path, {})
			var batch: Array = chunks.get_or_add(int(key), [cut[0], []])
			batch[1].append_array(spans)
			batch[1].sort_custom(func(a, b): return a[0] < b[0])

func apply(path: String, offset: int, geometry: Array) -> void:
	apply_page(index,path,offset,geometry)

func apply_page(table: Dictionary, path: String, offset: int, geometry: Array):
	if not table.has(path):
		return
	var batch = table[path].get(offset)
	if batch == null:
		return
	if geometry[0].size() != int(batch[0])*36:
		push_error("Rebuild lamp_shifts.py for %s / %s" % [path, offset])
		return
	# Cut from the tail so deletions never renumber pending spans.
	var spans: Array = batch[1]
	for j in range(spans.size()-1, -1, -1):
		var row: Array = spans[j]
		var start := int(row[0])
		var end := start + int(row[1])
		if row[3] == null:
			for c in 3:
				var stride := 48 if c == 2 else 36
				var channel: PackedByteArray = geometry[c]
				geometry[c] = channel.slice(0, start*stride) + channel.slice(end*stride)
			continue
		var shift: Vector3 = row[3]
		var positions: PackedByteArray = geometry[0]
		for pos in range(start*36, end*36, 12):
			positions.encode_float(pos, positions.decode_float(pos)+shift.x)
			positions.encode_float(pos+4, positions.decode_float(pos+4)+shift.y)
			positions.encode_float(pos+8, positions.decode_float(pos+8)+shift.z)
