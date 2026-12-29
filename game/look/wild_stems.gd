extends RefCounted
## A single owner for shared-world survey overlaps. Independent district scenes
## still load their own stands when neighbouring regions are not present.
var excluded := {}

func _init():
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
		return
