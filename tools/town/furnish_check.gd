extends SceneTree
# godot --headless --path game --script ../tools/town/furnish_check.gd

func _initialize():
	var setpieces = preload("res://town/furnish.gd").new()
	var regions = JSON.parse_string(FileAccess.get_file_as_string(setpieces.DIR+"regions.json"))
	var households := 0
	var furniture := 0
	var panels := 0
	var outdoor := 0
	var seen := {}
	for district in regions:
		setpieces._load_plan(district)
		var probe = Node3D.new()
		setpieces.place(probe,district,setpieces.homes.keys()[0])
		probe.free()
		var houses = FileAccess.open("res://town/interior_data/"+district+".bin",FileAccess.READ)
		var plans: int = setpieces.homes.size()
		assert(houses!=null,district+" missing interiors")
		if houses:
			var table = JSON.parse_string(houses.get_buffer(houses.get_32()).get_string_from_utf8())
			var expected = {}
			for house in table:
				expected[house[0]] = true
			for id in setpieces.homes:
				if district=="cape" and id.ends_with("_yard"):
					assert(expected.has(id.trim_suffix("_yard")),id+" missing parent house")
					plans-=1
			assert(expected.size()==plans,district+" interior count")
			assert(setpieces.homes.has_all(expected.keys()),district+" interior IDs")
		households += plans
		var local_keys := {}
		for id in setpieces.homes:
			var raw = setpieces._read(setpieces.plans,setpieces.homes[id])
			var layout = JSON.parse_string(raw.get_string_from_utf8())
			for prop in layout[0]:
				assert(prop.size()==5 or prop.size()==9)
				assert(setpieces.models.has(prop[0]))
				assert(Vector3(prop[1],prop[2],prop[3]).is_finite())
				if prop.size() == 9:
					assert(prop[5] > 0 and prop[6] > 0)
				local_keys[prop[0]] = true
			for curtain in layout[1]:
				assert(curtain[4] > 0. and curtain[5] > 0.)
			if id.ends_with("_yard"):
				outdoor += layout[0].size()
			else:
				furniture += layout[0].size()
			panels += layout[1].size()
		var material_ids = {}
		for id in regions[district]:
			material_ids[int(id)] = true
		for key in local_keys:
			for id in setpieces.models[key][6]:
				assert(material_ids.has(int(id)),key+" missing regional material")
			var model = setpieces.model(key)
			assert(model.get_aabb().is_finite() and model.get_aabb().has_volume(),key)
			seen[key] = true
		print(district," houses ",plans," distinct models ",local_keys.size())
	print("Homes ",households," GLB instances ",furniture," outside ",outdoor," curtains ",panels," distinct models ",seen.size())
	quit()
