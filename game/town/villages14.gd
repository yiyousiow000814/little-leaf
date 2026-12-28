extends "res://town/district.gd"

func surface(key):
	if not key.begins_with("Panel_"):
		return super.surface(key)
	if not mats.has(key):
		var specification = key.split("_")
		var tile = ShaderMaterial.new()
		tile.shader = preload("res://town/village_panels.gdshader")
		tile.set_shader_parameter("grain",grain)
		tile.set_shader_parameter("pitch",Vector2(float(specification[1]),float(specification[2]))*.001)
		tile.set_shader_parameter("joint",float(specification[3])*.001)
		var tint = Color(specification[4])
		tile.set_shader_parameter("mortar",Vector3(tint.r,tint.g,tint.b))
		mats[key] = tile
	return mats[key]
