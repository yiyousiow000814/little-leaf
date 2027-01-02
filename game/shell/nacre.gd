extends RefCounted
## One procedural mosaic per window. The window and both pools of light must
## share the same seed and opening frame, in mesh coordinates before relocation.

const SHELL = preload("res://shell/nacre.gdshader")
const KINDS = {"outer":0, "nacre":1, "glass":2, "day":3, "night":4, "floor":5}
static var _projection: Shader


static func make(kind: String, church: bool, seed_id: int) -> ShaderMaterial:
	assert(KINDS.has(kind), "Unknown shell finish "+kind)
	var mat := ShaderMaterial.new()
	if kind=="day" or kind=="night":
		# Keep ALPHA and the additive render state out of every solid surface.
		if not _projection:
			_projection = Shader.new()
			_projection.code = "#define LIGHT_PATCH\n" + SHELL.code
		mat.shader = _projection
	else:
		mat.shader = SHELL
	mat.set_shader_parameter("finish", KINDS[kind])
	mat.set_shader_parameter("church", church)
	mat.set_shader_parameter("phase", posmod(seed_id*137,997)/997.)
	return mat


static func frame(mat: ShaderMaterial, foot: Vector3, right: Vector3, outwards: Vector3,
		size: Vector2, reach: float = 0.) -> void:
	# Foot is the bottom centre of the full opening, not the door leaf.
	# For a church ceiling or floor use the centre and full axes of the nave.
	mat.set_shader_parameter("foot", foot)
	mat.set_shader_parameter("side", Vector3(right.x,0.,right.z).normalized())
	mat.set_shader_parameter("outside", Vector3(outwards.x,0.,outwards.z).normalized())
	mat.set_shader_parameter("span", size.max(Vector2(.1,.1)))
	if reach>0.:
		mat.set_shader_parameter("reach", reach)
