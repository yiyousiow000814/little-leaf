extends RefCounted
## 白天屋外的光和画面，只有这一份。数字从「统一画面/交接_白天/参数_白天.json」来，要改改那一份再重出。
const DAY := {
	"lit_k": Vector3(1.26, 1.1, 0.86),
	"q_sun": 0.84,
	"shade_sky": Vector3(0.385, 0.45, 0.51),
	"shade_low": Vector3(0.68, 0.62, 0.55),
	"q_up": 1.19,
	"q_edge": Vector2(0.05, 0.95),
	"q_line": 1.0,
	"q_joint": 0.55,
	"q_rim": 0.22,
	"q_wood": 1.0,
	"q_haze": 0.22,
	"q_hz": Vector2(170.0, 300.0),
	"q_detail": 0.5,
	"q_fade": 0.8,
	"q_leaf": 0.6,
	"q_sat": 0.66,
	"q_eave": 0.5,
	"q_side": 0.9,
	"q_gold": 1.0,
	"q_air": 0.095,
	"shade_side": Vector3(0.74, 0.68, 0.62),
	"q_hazec": Vector3(0.56, 0.69, 0.76),
	"q_jfade": Vector2(9, 26),
}
const RAIL := 0.8  # 栏杆影子多深

static func fill(mat: ShaderMaterial, now := DAY) -> void:
	for k in now:
		mat.set_shader_parameter(k, now[k])
