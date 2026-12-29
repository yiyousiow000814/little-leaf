extends SceneTree

func _initialize():
	var p = preload("res://terrain/places/main.gd")
	var tree = preload("res://look/grove_town.gd")
	var prune = preload("res://look/wild_stems.gd").new()
	var index = JSON.parse_string(p.block(FileAccess.open("res://terrain/places/index.bin",FileAccess.READ)).get_string_from_utf8())
	var file = FileAccess.open("res://terrain/places/atlas.bin",FileAccess.READ)
	var before := 0
	var after := 0
	var workshops := 0
	var palms := 0
	for slug in index[1]:
		for cell in index[1][slug][4]:
			if cell[6] != 3:continue
			file.seek(cell[7])
			var groups = JSON.parse_string(p.block(file).get_string_from_utf8())
			for arr in groups.values():before+=arr.size()
			var districts = {}
			districts[slug] = [null,0,1]
			prune.prune(groups,districts,0)
			for arr in groups.values():
				after+=arr.size()
				for row in arr:
					if tree.workshop(row[0],row[2],row[3]):workshops+=1
					if row[0]==6446.8 and row[2]==15128.5:palms+=1
	print("Suppressed ",before-after," workshops ",workshops," palms ",palms)
	quit(0 if before-after==3144 and workshops==17 and palms==1 else 1)
