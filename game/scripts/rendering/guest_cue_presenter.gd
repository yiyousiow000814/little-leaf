extends "res://scripts/rendering/illustrated_cafe.gd"

## World-only guest cue motifs on the same vector bubble as ordering.
## Keep the owner's existing anchor, upright transform, depth and retained slot.
const CUES := {
	"passage_blocked": preload("res://assets/ui/guest_cues/prefiltered/passage_blocked.res"),
	"meal_delay_notice": preload("res://assets/ui/guest_cues/prefiltered/meal_delay_notice.res"),
	"meal_abandoned": preload("res://assets/ui/guest_cues/prefiltered/meal_abandoned.res"),
	"dirty_table": preload("res://assets/ui/guest_cues/prefiltered/dirty_table.res"),
	"dirty_table_wait": preload("res://assets/ui/guest_cues/prefiltered/dirty_table_wait.res"),
}

# Only cue motifs need mip prefiltering. World and shell retain their filter.
var _cue_textures: Dictionary = {}

func _sampled_cue(words: String, source: Texture2D) -> CanvasTexture:
	var sampled: CanvasTexture = _cue_textures.get(words)
	if sampled == null:
		sampled = CanvasTexture.new()
		sampled.diffuse_texture = source
		sampled.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		_cue_textures[words] = sampled
	return sampled


func bubble(p: Vector2, words: String) -> void:
	var cue: Texture2D = CUES.get(words)
	if cue == null:
		super.bubble(p, words)
		return
	# The base painter owns the native cream body and tail; the SVG is ink only.
	# Keep the barricade at its native size and leave room around its corners.
	_draw_cue_background(p, 3.0 if words == "passage_blocked" else 0.0)
	var source_size := cue.get_size()
	cue = _sampled_cue(words, cue)
	art_draw_texture_rect_region(cue, Rect2(p - Vector2(16, 16), Vector2(32, 32)),
		Rect2(Vector2.ZERO, source_size), col(Color.WHITE))


func _draw_cue_background(p: Vector2, padding := 0.0) -> void:
	var tail := p + Vector2(-padding, padding)
	ellipse(p, Vector2(13, 10) + Vector2.ONE * padding, "fff6d9")
	poly([tail + Vector2(-11, 4), tail + Vector2(-7, 8), tail + Vector2(-16, 12)], "fff6d9")


func _draw_street_people(show_service: bool, scenery_trees: Array = [], parking = null):
	super._draw_street_people(show_service, scenery_trees, parking)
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
	var anchor := _character_bubble_anchor(int(visitor.id), false, moving, pose)
	# Public arrivals always queue west of the cafe, from either end of
	# the street. Aim the upright tail at the outer ear, not the doorway.
	# Evaluate the rim at the cue's upper-right screen x, not the visitor's feet.
	var world_scale: float = ui_scale * zoom * (1.55 if game.wall_detail else 1.0)
	var foot := iso(ground.x, ground.y)
	var west := WallGeometry.SHELL_BACK
	var rim_z: float = ground.y + west - ground.x - anchor.x * world_scale / float(tile.x)
	var rim := iso(west, rim_z, WallGeometry.HEIGHT_PIXELS.full)
	# The rim climbs to the right: clear the oval's lower-right edge and its AA.
	anchor.y = minf(anchor.y - 15.0, (rim.y - foot.y) / world_scale - 16.0)
	art_transform(foot, 0, Vector2.ONE * world_scale)
	_draw_world_bubble(anchor, "passage_blocked")
	art_transform(Vector2.ZERO)

