extends RefCounted
## Willow bench and canopy share a 480 x 400 projection at 3x density.
## Common sampling is asset-local; current-source native validation is pending.
const CanvasDraw = preload("res://scripts/rendering/cafe_canvas_draw.gd")
const BACK = preload("res://assets/exterior/bus_stop_c/C-back.png")
const FRONT = preload("res://assets/exterior/bus_stop_c/C-front.png")
const BACK_ID = "c27e0067c04456f10b7eb5c8b0e1308151a7b33cd06a241f5fc44e812dc5121c"
const FRONT_ID = "bcd991f53e59ee86cfb1328340cc9d454b44ea7ccad1727bee60f49c3f488979"
const BACK_MATERIAL = preload("res://assets/exterior/bus_stop_c/common-back.tres")
const SAMPLING_ID = "post-sample-whole-front-v1"
const CANVAS = Vector2(384, 320)
const PIVOT = Vector2(192, 195.2)
const Landmarks = preload("res://scripts/rendering/cafe_camera_landmarks.gd")
const ANCHOR = Landmarks.SHELTER_CENTER

static func draw(artist, front: bool) -> bool:
	# Projection-only test artists keep the original procedural painter fallback.
	if not artist.has_method("art_draw_texture_rect_region") and not artist.has_method("draw_texture_rect_region"):
		return false
	var scale: float = artist.tile.x / 39.0 * Landmarks.SHELTER_SCALE
	if scale <= 0.0:
		return false
	var texture: Texture2D = FRONT if front else BACK
	var rect = Rect2(artist.iso(ANCHOR.x, ANCHOR.y) - PIVOT * scale, CANVAS * scale)
	var draw_target = artist.get("native_draw_target") if artist is Node2D else null
	var cursor: int = draw_target.shape_cursor if draw_target != null else -1
	CanvasDraw.draw_texture_rect_region(artist, texture, rect, Rect2(Vector2.ZERO, texture.get_size()), artist.col(Color.WHITE))
	if not front and draw_target != null and draw_target.shape_cursor == cursor + 1:
		var shape = draw_target.shapes[cursor]
		if shape.draw_method == &"draw_texture_rect_region" and shape.draw_arguments[0] == BACK:
			# configure() already resets materials when the retained slot is reused.
			# Rebind only on appearance redraw, never an unchanged material each frame.
			if shape.material != BACK_MATERIAL:
				shape.material = BACK_MATERIAL
	return true
