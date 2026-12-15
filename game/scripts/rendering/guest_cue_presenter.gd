extends "res://scripts/rendering/illustrated_cafe.gd"

## World-only guest cues. Each SVG contains the entire bubble including its tail.
## Keep the owner's existing anchor, upright transform, depth and retained slot.
const CUES := {
	"passage_blocked": preload("res://assets/ui/guest_cues/passage_blocked.svg"),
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


func _draw_street_people(show_service: bool, scenery_trees: Array = []):
	super._draw_street_people(show_service, scenery_trees)
	if not show_service:
		return
	var visitor = game.model.blocked_queue_head()
	if visitor == null:
		return
	# A single status in the street layer, before the shell is drawn.
	var ground := Vector2(visitor.x, visitor.z)
	if not StreetPedestrians.screen_bounds(ground, origin, tile).intersects(render_view_rect()):
		return
	var key := "guest_%s" % visitor.id
	var pose: Dictionary = motion.sample(key)
	var moving := float(pose.blend) > .02
	var heading: Vector2 = pose.heading if moving else visitor.heading
	var facing: Dictionary = character_facings.get(key, {})
	pose.mirror = facing.get("mirror", -1.0 if heading.x - heading.y < -.01 else 1.0)
	pose.view_back = facing.get("back", heading.x + heading.y < 0)
	character_appearance.apply_actor(visitor, pose)
	var anchor := _character_bubble_anchor(int(visitor.id), false, moving, pose)
	art_transform(iso(ground.x, ground.y), 0, Vector2.ONE * ui_scale * zoom * (1.55 if game.wall_detail else 1.0))
	_draw_world_bubble(anchor, "passage_blocked")
	art_transform(Vector2.ZERO)
