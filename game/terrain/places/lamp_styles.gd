extends RefCounted
## Every lamp in lamp_styles.json ships. The switch keeps the old posts for comparison.
static func active_ids() -> Dictionary:
	if "--lamp-baseline" in OS.get_cmdline_user_args():return {}
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/lamp_styles.json"))
	preload("res://terrain/places/village_survey.gd").styles(data)
	var selected := {}
	for id in data:
		selected[int(id)]=data[id]
	return selected
