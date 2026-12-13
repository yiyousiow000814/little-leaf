extends Sprite2D
## One retained atlas region. Terrain has reconciled neighbouring texels.
## Standalone layers clip their filter footprint to their own source region.

func _init():
	centered = false
	region_enabled = true
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR

func bind_region(page: Texture2D, region: Rect2, bounds: Rect2, continuous := false) -> void:
	if texture != page:texture = page
	if region_rect != region:region_rect = region
	if region_filter_clip_enabled == continuous:region_filter_clip_enabled = not continuous
	var ratio := bounds.size / region.size
	if scale != ratio:scale = ratio
	var origin := bounds.position / ratio
	if offset != origin:offset = origin
