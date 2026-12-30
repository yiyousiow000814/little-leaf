extends RefCounted
## Only Station Street is released. The second model is for the requested
## Night Market performance comparison. Both layers share the same switch.
static func active_ids() -> Dictionary:
	if "--lamp-baseline" in OS.get_cmdline_user_args():return {}
	var include_star := "--lamp-star-preview" in OS.get_cmdline_user_args()
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/lamp_styles.json"))
	var selected := {}
	for id in data:
		if include_star or data[id][0].begins_with("小叶镇_大街_"):
			selected[int(id)]=data[id]
	return selected
