extends SceneTree
## Verify the per-palette finish against the real room and furniture banks.
const Station = preload("res://terrain/rooms/decor/station.gd")
const Furnish = preload("res://town/furnish.gd")

func _initialize():
	call_deferred("test")


func test():
	for entry in ProjectSettings.get_property_list():
		var setting=String(entry.name)
		if "shader" in setting and "buffer_size" in setting:
			print(setting," ",ProjectSettings.get_setting(setting))
	var station=Station.new()
	var furniture=Furnish.new()
	var houses=0
	var surfaces=0
	var overrides=0
	var replacements=0
	var failures=0
	for id in Station.STREET:
		var house=Node3D.new()
		root.add_child(house)
		furniture.place(house,"leaf",id)
		station.polish(house,id)
		var seen=0
		for node in house.get_children():
			if not (node is MeshInstance3D and node.has_meta("station_source")):continue
			for index in node.mesh.get_surface_count():
				var mat=node.get_active_material(index)
				if not mat is ShaderMaterial or not mat.shader:continue
				if not mat.shader.code.contains("uniform bool station_boards"):
					replacements+=1
					continue
				if not mat.get_shader_parameter("station_boards"):failures+=1
				seen+=1
		if seen>0:houses+=1
		surfaces+=seen
		house.free()
	for original in station.board_paints:
		var finished=station.board_paints[original]
		if original.get_shader_parameter("station_boards") or not finished.get_shader_parameter("station_boards"):
			failures+=1
		if finished.shader!=original.shader:failures+=1
		for key in ["pbr","prints","pipe_height","pipe_extension"]:
			if finished.get_shader_parameter(key)!=original.get_shader_parameter(key):
				failures+=1
				push_error("Changed "+key)
		if original not in furniture.paints:overrides+=1
	for paint in furniture.paints:
		if paint.get_shader_parameter("station_boards") or not station.board_paints.has(paint):
			failures+=1
	print("Planned houses ",Station.STREET.size(),", houses with retained furniture ",houses,", finished surfaces ",surfaces,", custom surfaces ",replacements)
	print("Original palette ",furniture.paints.size(),", station variants ",station.board_paints.size(),", extra pipe finishes ",overrides,", failures ",failures)
	if surfaces<=0 or failures!=0 or furniture.paints.size()!=2:
		push_error("Station finish verification failed")
		quit(1)
		return
	quit()
