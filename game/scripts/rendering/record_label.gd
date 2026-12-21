extends RefCounted
## One shared turntable animation, following the existing music transport.
## Swapping the label on a retained canvas texture leaves the cabinet untouched.
const COUNT := 36
var installed := false
var frames: Array[Texture2D] = []
var label := CanvasTexture.new()
var current := 0

func sync(items: Array):
	installed = items.any(func(item): return item.kind == "record_player")
	if not installed:
		label.diffuse_texture = null
		frames.clear()
		current = 0
	elif frames.is_empty():
		for index in COUNT:
			frames.append(load("res://assets/furniture/vinyl/Label%02d.png" % index))
		label.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		label.diffuse_texture = frames[0]

func advance(player):
	if not is_instance_valid(player) or not player.playing or player.stream_paused or not player.has_stream_playback():return
	# 33 1/3 RPM, twenty distinct frames per second.
	var next := posmod(roundi(player.get_playback_position()*20.0), COUNT)
	if next != current:
		current = next
		label.diffuse_texture = frames[current]

func draw(artist, at: Vector2, rotation: int):
	if not installed:return
	# Centre of the spindle in Blender, projected on the same 78 x 39 tile.
	var offset := Vector2(-.059,.017).rotated(-rotation*PI/2)
	var centre := at + Vector2(39*(offset.x+offset.y),19.5*(offset.x-offset.y)-.865*39*sqrt(1.5))
	artist.art_draw_texture_rect_region(label, Rect2(centre-Vector2(8,4),Vector2(16,8)), Rect2(0,0,256,128), Color(1,1,1,artist.opacity))
