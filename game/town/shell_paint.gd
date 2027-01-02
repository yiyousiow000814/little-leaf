extends RefCounted
## Shared material for the vertex-painted shell and transparent glazing banks.
const SHELL = preload("res://town/shell.gdshader")
static var glass: Shader

static func make(color: Color, rough: float, glow := Color.BLACK, energy := 0.) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	if color.a < 1.:
		if not glass:
			glass = Shader.new()
			glass.code = "#define PANE\n" + SHELL.code
		mat.shader = glass
	else:
		mat.shader = SHELL
	mat.set_shader_parameter("tint", color)
	mat.set_shader_parameter("surface_roughness", rough)
	mat.set_shader_parameter("light_color", glow)
	mat.set_shader_parameter("energy", energy)
	return mat
