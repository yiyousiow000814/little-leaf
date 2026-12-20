extends RefCounted

# Relative to the SFX slider at full proximity. Both handwritten lines share a level.
const LEVEL_DB = {"page":-4.0, "ink":-5.0, "flourish":-5.0, "ink_swish":-3.0, "ink_tap":-3.0}

# Use the current projection, including camera pan and the HUD inset. No extra
# listener node or per-guest players. Unpositioned UI cues bypass this path.
static func zoom_gain(art) -> float:
	if art == null or art._camera_max_zoom <= 0.0:return 0.0
	var full := minf(3.0, art._camera_max_zoom)
	return smoothstep(minf(1.45, full * .75), full, art.zoom)

static func gain(art, at:Vector2, height:float = 0.0) -> float:
	if at == Vector2.INF:return 1.0
	var zoom := zoom_gain(art)
	if zoom <= 0.0:return 0.0
	var view:Rect2 = art._camera_inspection_rect
	if art.game != null and art.game.editing:view = art._camera_safe_rect
	# During retained drawing (page and ink), pan temporarily lives in the
	# presentation transform. Between draws it is already in the iso origin.
	var point:Vector2 = art.get_global_transform_with_canvas() * (art.iso(at.x, at.y, height) + art._presentation_offset)
	if not view.has_point(point):return 0.0
	var offset := (point - view.get_center()).abs()
	# Fade at the edges even on a narrow phone. Limit the audible area on
	# ultrawide displays too, where several other tables can still be visible.
	var edge := offset / (view.size * .5)
	var radius := maxf(maxf(edge.x, edge.y), (offset / art.tile).length() / 4.5)
	return zoom * (1.0 - smoothstep(.38, .98, radius))

const DAYBOOK = {
	"bell": preload("res://assets/audio/sfx/daybook_bell.wav"),
	"coin": preload("res://assets/audio/sfx/daybook_purse.wav"),
	"page": preload("res://assets/audio/sfx/daybook_page.wav"),
	"ink": preload("res://assets/audio/sfx/daybook_ink.wav"),
	"flourish": preload("res://assets/audio/sfx/daybook_flourish.wav"),
	"ink_swish": preload("res://assets/audio/sfx/daybook_lower.wav"),
	"ink_tap": preload("res://assets/audio/sfx/daybook_upper.wav"),
}
const PLACE = preload("res://assets/audio/sfx/placement_volume_v02.wav")
const COIN_DROP = preload("res://assets/audio/sfx/SfxCoinDrop.mp3")
const COIN_PICKUP = preload("res://assets/audio/sfx/SfxCoinPickUp.mp3")

static func install(settings):
	settings.effects.merge(DAYBOOK, true)
	settings.effects["place"] = PLACE
	settings.effects["coin_drop"] = COIN_DROP
	settings.effects["coin_pickup"] = COIN_PICKUP
