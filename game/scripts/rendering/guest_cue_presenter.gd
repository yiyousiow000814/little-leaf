extends "res://scripts/rendering/illustrated_cafe.gd"

## World-only guest cues. Each SVG contains the entire bubble including its tail.
## Keep the owner's existing anchor, upright transform, depth and retained slot.
const CUES := {
	"meal_delay_notice": preload("res://assets/ui/guest_cues/meal_delay_notice.svg"),
	"meal_abandoned": preload("res://assets/ui/guest_cues/meal_abandoned.svg"),
}

func bubble(p: Vector2, words: String) -> void:
	var cue: Texture2D = CUES.get(words)
	if cue == null:
		super.bubble(p, words)
		return
	art_draw_texture_rect_region(cue, Rect2(p - Vector2(24, 16), Vector2(32, 32)),
		Rect2(Vector2.ZERO, cue.get_size()), col(Color.WHITE))
