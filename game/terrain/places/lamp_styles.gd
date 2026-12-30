extends RefCounted
## Keep the old comparison switch for the rest of the food street.
## Only the four map points inside the 88 m night sample ship by default.
const FOOD_SAMPLE := [1,2,3,11289]
static func active_ids() -> Dictionary:
	if "--lamp-baseline" in OS.get_cmdline_user_args():return {}
	var include_star := "--lamp-star-preview" in OS.get_cmdline_user_args()
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/lamp_styles.json"))
	var selected := {}
	for id in data:
		if include_star or int(id) in FOOD_SAMPLE or not data[id][0].begins_with("星川_步行街_"):
			selected[int(id)]=data[id]
	return selected
