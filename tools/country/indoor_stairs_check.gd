extends SceneTree

func _initialize():
	call_deferred("_run")

func _run():
	var file := FileAccess.open("res://town/stair_fixes.bin",FileAccess.READ)
	var index: Dictionary = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	var districts := {}
	for key in index:
		districts[key.get_slice("/",0)] = true
	var count := 0
	for slug in districts:
		var site := Node3D.new()
		root.add_child(site)
		var area = preload("res://town/interiors.gd").new()
		area.setup(site, slug)
		for plan in area.index:
			var key: String = slug + "/" + plan[0]
			if not key in index:
				continue
			var patch: Array = index[key]
			if area._payload(plan).size() != int(patch[2]) or int(plan[10]) != int(patch[3]) or int(plan[9]) != int(patch[4]):
				push_error("Outdated stair correction for "+key)
				quit(1)
				return
			area._bind(plan,site)
			var house: Node3D = area.occupants[plan[0]]
			if house.find_children("*","CollisionShape3D",true,false).is_empty():
				push_error("No collision for "+key)
				quit(1)
				return
			count += 1
			house.free()
		site.free()
	print("STAIR_REVIEW loaded=",count," corrected=",index.size())
	quit(0 if count == index.size() and count > 0 else 1)
