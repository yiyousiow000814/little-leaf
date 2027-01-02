extends RefCounted
## Every lamp in lamp_styles.json ships. The switch keeps the old posts for comparison.
static func active_ids(districts := true) -> Dictionary:
	if "--lamp-baseline" in OS.get_cmdline_user_args():return {}
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/lamp_styles.json"))
	preload("res://terrain/places/village_survey.gd").styles(data)
	# The bend has the two-leaf arterial head. Use its surveyed emitter
	# as well as the taller casting so the halo stays on the glass.
	for uid in ["834","10560"]:
		if data.has(uid):data[uid][0]="小叶镇_大街_高"
	if districts and not "--district-lamp-baseline" in OS.get_cmdline_user_args():
		data.merge(JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/district_styles.json")))
	var selected := {}
	for id in data:
		selected[int(id)]=data[id]
	return selected
