extends RefCounted
## Original poles, boxes, visors and dark lenses are baked into the traffic
## batch. The original lit faces were already excluded by the world atlas.
var index := {}

# [indexed length, alternate length, offset of the original signal triangles].
# Lamp styles change a few packets before the signals are removed. In three
# packets the omitted fixtures straddle the signals, so the shift is NOT
# the difference in lengths. See signal8_moves.py for face-by-face checks.
var offsets: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/signal_offsets.json"))

func _init():
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/signal_moves.json"))
	for path in data.cuts:
		var page := {}
		for key in data.cuts[path]:
			page[int(key)] = data.cuts[path][key]
		index[path] = page

# Fully styled Leaf lamps remove more triangles than the original survey.
# Partial and unstyled variants still use the original table. Only two
# extra 80-face posts precede the first signal in packet 1739608.
# Three additional styled packets consist entirely of the original signal
# spans after lamp removal. Byte-matched to raw triangle starts 320, 0, 480.
const LEAF_STYLED={
	# Matched every surviving signal span against the original vertex bytes.
	1414505:[2160,1760,0],1684320:[1360,560,0],2135867:[702,142,-240],
	2173081:[4182,2418,-1440],2230284:[464,384,0],
	1249856:[902,342,0],1266440:[604,284,0],1321243:[1344,400,0],
	1739608:[2024,1544,-160],1898860:[1084,284,0],1998697:[734,254,0],
	1971975:[1280,480,0],2114347:[844,368,-160]}

# These two Star batches start with exactly 400 signal faces. Styled
# lamp cuts (5 and 3 complete posts respectively) all follow them.
const STAR_STYLED={2687776:[2368,1078,0],2715457:[1620,846,0]}

func resolve(path: String, offset: int, faces: int) -> Array:
	var batch = index[path].get(offset)
	if batch == null:
		return []
	if faces != int(batch[0]):
		var delta: Array = offsets.get(path,{}).get(str(offset),[])
		if path=="town/leaf/town_traffic00.bin" and LEAF_STYLED.has(offset) and faces==LEAF_STYLED[offset][1]:
			delta=LEAF_STYLED[offset]
		if path=="town/star/town_traffic00.bin" and STAR_STYLED.has(offset) and faces==STAR_STYLED[offset][1]:
			delta=STAR_STYLED[offset]
		if not delta.is_empty() and int(batch[0]) == int(delta[0]) and faces == int(delta[1]):
			batch = batch.duplicate(true)
			batch[0] = faces
			for span in batch[1]:
				span[0] += int(delta[2])
	return batch

func apply(path: String, offset: int, geometry: Array) -> void:
	var batch := resolve(path,offset,geometry[0].size()/36)
	if batch.is_empty():
		return
	if geometry[0].size() != int(batch[0])*36:
		push_error("Rebuild signal_moves.py for %s / %s" % [path,offset])
		return
	for c in 3:
		var stride := 48 if c==2 else 36
		var bytes: PackedByteArray = geometry[c]
		var kept := PackedByteArray()
		var start := 0
		for span in batch[1]:
			var at := int(span[0])*stride
			if start<at:
				kept.append_array(bytes.slice(start,at))
			start = at + int(span[1])*stride
		if start<bytes.size():
			kept.append_array(bytes.slice(start))
		geometry[c] = kept
