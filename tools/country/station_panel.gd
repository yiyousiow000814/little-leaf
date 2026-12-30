extends SceneTree

# Godot --headless --path game --script ../tools/country/station_panel.gd -- <#740 站前街第一段/程序>
# Locate the actual triangles once when the source pack changes. The front is
# indexed in authored order. Every LOD must still isolate a whole panel.
func _initialize() -> void:
	var dir := OS.get_cmdline_user_args()[0]
	var homes: Array = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("twelve.json")))
	var style: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("style.json")))
	var rows := PackedStringArray()
	for home in homes:
		var id := str(int(home["编号"]))
		var facade: Dictionary = home["外观"]
		var door: Dictionary = facade["门"].filter(func(w): return w["面"] == "S")[0]
		var window: Dictionary = facade["窗"].filter(func(w): return w["面"] == "S" and w["层"] == 1)[0]
		assert(door["宽"] == 1.05 and door["高"] == 2.20)
		var x := float(door["中"])
		var side := -1 if window["中"] > x else 1
		var rest := int(style[id].get("门开", 0))
		var row := [x, side, rest, _locate(id + "_front", x, side, rest)]
		if not rest:
			row.append(_locate(id + "_glass", x, side, rest))
		rows.append('\t"%s": %s,' % [id, str(row)])
	assert(rows.size() == 12)
	var output := FileAccess.open("res://town/station/panel_data.gd", FileAccess.WRITE)
	output.store_string("# Generated with tools/country/station_panel.gd. Centre, hinge side, rest angle, wood and optional glazing.\nconst PANELS = {\n" + "\n".join(rows) + "\n}\n")
	output.close()
	quit()

func _locate(key: String, x: float, side: int, rest: int) -> Array:
	var mesh: ArrayMesh = load("res://town/station/meshes/" + key + ".res")
	var s: Dictionary = mesh.get("_surfaces")[0]
	var v: PackedVector3Array = mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var pivot := Vector3(x + side * .519, 0, -.105)
	var inv := Basis(Vector3.UP, deg_to_rad(side * rest))
	var selected := PackedByteArray()
	selected.resize(v.size())
	# Reverse exactly facade.py's TD; padding is for packed position quantization.
	for i in v.size():
		var q := inv * (v[i] - pivot) + pivot
		if absf(q.x - x) <= .51935 and q.y >= .0396 and q.y <= 2.1905 and q.z >= -.108 and q.z <= -.007:
			selected[i] = 1
	var lo := selected.find(1)
	var hi := selected.rfind(1) + 1
	assert(lo >= 0 and selected.count(1) == hi - lo)
	var data := [v.size(), s.index_count, lo, hi]
	var full := _span(s.index_data, selected)
	assert(full[1] - full[0] == (6 if key.ends_with("_glass") else 8100))
	data.append(full)
	var lods: Array = s.get("lods", [])
	for level in range(1, lods.size(), 2):
		data.append(_span(lods[level], selected))
	return data

func _span(raw: PackedByteArray, selected: PackedByteArray) -> Array:
	var wide := selected.size() > 65536
	var stride := 4 if wide else 2
	var first := -1
	var end := 0
	for i in raw.size() / stride:
		var k := raw.decode_u32(i * 4) if wide else raw.decode_u16(i * 2)
		if not selected[k]:
			continue
		if first == -1:
			first = i
		else:
			assert(i == end)
		end = i + 1
	if end == 0:
		return []
	assert(first % 3 == 0 and end % 3 == 0)
	return [first, end]
