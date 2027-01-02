extends RefCounted
## A12 v7 / #740: retire six specifically identified old fixture owners;
## including legacy gate 42; preserve every other face. Match exact original X/Z vertex triples after
## old survey Y adjustments and indexed cuts, before rendering or collision.
const BANK := "res://terrain/places/a12_fixtures.bin"
const COUNTS := {7228955: 6407, 21237359: 432}

static func retire(offset: int, geo: Array) -> int:
	if not COUNTS.has(offset) or geo.is_empty() or geo[0].is_empty(): return 0
	var file := FileAccess.open(BANK, FileAccess.READ)
	if file == null or file.get_buffer(4).get_string_from_ascii() != "A12F" or file.get_32() != 2:
		push_error("Recheck A12 exact fixture bank")
		return 0
	var index := {}
	for k in range(2):
		var key := file.get_32()
		var count := file.get_32()
		if not COUNTS.has(key) or count != COUNTS[key]:
			push_error("Recheck A12 exact fixture signature count")
			return 0
		if key != offset:
			file.seek(file.get_position() + count * 24)
			continue
		for j in range(count):
			var a := Vector2(file.get_float(), file.get_float())
			var b := Vector2(file.get_float(), file.get_float())
			var c := Vector2(file.get_float(), file.get_float())
			if not index.has(a): index[a] = {}
			if not index[a].has(b): index[a][b] = {}
			index[a][b][c] = true
		break
	if index.is_empty() or geo[0].size() % 36 or geo[1].size() != geo[0].size() or geo[2].size() * 3 != geo[0].size() * 4:
		push_error("Recheck A12 fixture geometry")
		return 0
	var points: PackedVector3Array = geo[0].to_vector3_array()
	var runs := PackedInt32Array()
	for i in range(0, points.size(), 3):
		var a := Vector2(points[i].x, points[i].z)
		if not index.has(a): continue
		var b := Vector2(points[i+1].x, points[i+1].z)
		if not index[a].has(b): continue
		var c := Vector2(points[i+2].x, points[i+2].z)
		if index[a][b].has(c):
			var face := i / 3
			if runs.size() > 0 and runs[-1] == face: runs[-1] += 1
			else:
				runs.append(face)
				runs.append(face + 1)
	var removed := 0
	for i in range(0, runs.size(), 2): removed += runs[i+1] - runs[i]
	if removed == 0: return 0
	# Slice the original packed channels together; no edits to surviving bytes.
	for channel in range(3):
		var stride := 48 if channel == 2 else 36
		var kept := PackedByteArray()
		var start := 0
		for i in range(0, runs.size(), 2):
			kept.append_array(geo[channel].slice(start, runs[i]*stride))
			start = runs[i+1]*stride
		kept.append_array(geo[channel].slice(start))
		geo[channel] = kept
	return removed
