extends RefCounted
## A single owner for shared-world survey overlaps. Independent district scenes
## still load their own stands when neighbouring regions are not present.
var excluded := {}
var _station_stems := {}
const CLOUD_SIGNAL_TREE := Vector2(14219.5,3308.8)

func _init():
	var station = JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for point in station["拿掉的旧树"]:
		_station_stems[Vector2i(roundi(point[0]*10.),roundi(point[1]*10.))] = true
	var rows = JSON.parse_string(FileAccess.get_file_as_string("res://look/wild_stems.json"))
	for region in rows:
		var keys := {}
		for key in rows[region]:
			keys[int(key)] = true
		excluded[region] = keys

func prune(groups: Dictionary, districts: Dictionary, cell: int):
	for region in districts:
		var d = districts[region]
		if cell < d[1] or cell >= d[2]:
			continue
		if excluded.has(region):
			var skipped: Dictionary = excluded[region]
			for species in groups.keys():
				var kept := []
				for r in groups[species]:
					var x := roundi(r[0]*10.)
					var z := roundi(r[2]*10.)
					if absf(r[0]*10.-x) > .01 or absf(r[2]*10.-z) > .01 or not skipped.has(x*1000000+z):
						kept.append(r)
				if kept.is_empty():
					groups.erase(species)
				else:
					groups[species] = kept
		# Keep the windward street tree in its grate. Preserve the stand's
		# original variant for its neighbour when its first tree is split off.
		if region=="cloud" and groups.has("windleaf"):
			var stand: Array = groups["windleaf"]
			for row in stand:
				if Vector2(row[0],row[2]).distance_squared_to(CLOUD_SIGNAL_TREE)>.0001:continue
				var remaining := stand.duplicate()
				remaining.erase(row)
				var tall: Array = row.duplicate()
				tall[4] += 2.45
				groups.erase("windleaf")
				groups["windleaf_clear"] = [tall]
				if not remaining.is_empty():groups["windleaf_adjacent"] = remaining
				break
		return

# Filter after selecting the stand's variant. Three legacy stand leaders are
# among these trees; removing them earlier would change neighbouring crowns.
func without_station_stems(rows: Array, districts: Dictionary, cell: int) -> Array:
	var district = districts.get("leaf")
	if district == null or cell < district[1] or cell >= district[2]:
		return rows
	var kept := []
	for r in rows:
		# street.json rounds to decimetres; two atlas centres differ by 1-2 cm.
		var key := Vector2i(roundi(r[0]*10.),roundi(r[2]*10.))
		if not _station_stems.has(key) or absf(r[0]-key.x*.1)>.021 or absf(r[2]-key.y*.1)>.021:
			kept.append(r)
	return kept
