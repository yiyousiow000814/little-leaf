extends "res://scripts/rendering/illustrated_cafe.gd"
## Shared Retro art for shop thumbnails, placement ghosts and retained dining cells.
const FrameLibrary = preload("res://scripts/rendering/asset_frames.gd")
const DENSITY := 16.0

class Layer extends FrameLibrary.Cell:
	var mask: BitMap

	func _init(source: Texture2D, silhouette: BitMap, pivot: Vector2):
		var page := CanvasTexture.new()
		page.diffuse_texture = source
		page.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		texture = page
		mask = silhouette
		region = Rect2(Vector2.ZERO, source.get_size())
		bounds = Rect2(-pivot, region.size / DENSITY)

	func covers(local: Vector2) -> bool:
		return bounds.has_point(local) and mask.get_bitv(Vector2i((local - bounds.position) * DENSITY))

	func paint(artist, at: Vector2):
		artist.art_draw_texture_rect_region(texture, Rect2(at + bounds.position, bounds.size),
				region, Color(1, 1, 1, artist.opacity))

# Separate CPU masks exclude the translucent ground shadows. No texture readback.
static var table := Layer.new(preload("res://assets/furniture/retro/MintHD.png"),
		preload("res://assets/furniture/retro/MintHD.res"), Vector2(40, 50))
static var seats := [
	Layer.new(preload("res://assets/furniture/retro/Seat0HD.png"), preload("res://assets/furniture/retro/Seat0HD.res"), Vector2(24, 46)),
	Layer.new(preload("res://assets/furniture/retro/Seat1HD.png"), preload("res://assets/furniture/retro/Seat1HD.res"), Vector2(24, 46)),
	Layer.new(preload("res://assets/furniture/retro/Seat2HD.png"), preload("res://assets/furniture/retro/Seat2HD.res"), Vector2(24, 46)),
	Layer.new(preload("res://assets/furniture/retro/Seat3HD.png"), preload("res://assets/furniture/retro/Seat3HD.res"), Vector2(24, 46)),
]
static var backs := [
	Layer.new(preload("res://assets/furniture/retro/Back0HD.png"), preload("res://assets/furniture/retro/Back0HD.res"), Vector2(24, 46)),
	Layer.new(preload("res://assets/furniture/retro/Back1HD.png"), preload("res://assets/furniture/retro/Back1HD.res"), Vector2(24, 46)),
	Layer.new(preload("res://assets/furniture/retro/Back2HD.png"), preload("res://assets/furniture/retro/Back2HD.res"), Vector2(24, 46)),
	Layer.new(preload("res://assets/furniture/retro/Back3HD.png"), preload("res://assets/furniture/retro/Back3HD.res"), Vector2(24, 46)),
]

static func layer(kind: String, rear: bool, turn: int) -> Layer:
	if kind == "table":return table
	return (backs if rear else seats)[posmod(turn, 4)]

func item(kind: String, at: Vector2, turn: int, id: int, variant: String = ""):
	if kind == "table" and variant == "retro_single":
		table.paint(self, at)
	else:
		super.item(kind, at, turn, id, variant)

func _chair(at: Vector2, turn: int, rear: bool, style: String = "basic"):
	if style == "retro":
		layer("chair", rear, turn).paint(self, at)
	else:
		super._chair(at, turn, rear, style)
