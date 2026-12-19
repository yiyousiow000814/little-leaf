extends RefCounted
## Cropped Blender passes, measured in 16x texels from the signed cell's top left.
## Bind once while loading. Existing clips retain their pivots, anchors and timing.
const ROOT := "res://assets/furniture/kitchen/"
const OFFSETS := {
	"t0-body":Vector2(11,3),
	"t0-pan":Vector2(9,13),
	"t0-handle":Vector2(16,5),
	"t0-lid":Vector2(14,16),
	"t0-dial":Vector2(7,4),
	"t1-body":Vector2(11,3),
	"t1-handle":Vector2(16,6),
	"t1-pan":Vector2(9,13),
	"t1-lid":Vector2(14,16),
	"t2-body":Vector2(11,3),
	"t2-handle":Vector2(6,7),
	"t2-pan":Vector2(9,13),
	"t2-lid":Vector2(14,16),
	"t3-body":Vector2(11,3),
	"t3-pan":Vector2(9,13),
	"t3-handle":Vector2(12,5),
	"t3-lid":Vector2(14,16),
	"t3-dial":Vector2(13,4),
	"Sink0full":Vector2(60,116),
	"Sink1body":Vector2(60,292),
	"Sink1tap":Vector2(524,109),
	"Sink2body":Vector2(60,292),
	"Sink2tap":Vector2(488,109),
	"Sink3full":Vector2(60,116),
	"Water0full":Vector2(12,59),
	"Water1body":Vector2(12,73),
	"Water1front":Vector2(96,73),
	"Water2body":Vector2(119,747),
	"Water2front":Vector2(12,74),
	"Water3full":Vector2(12,59),
	"Water2full":Vector2(12,74),
}

# Catalog controls get recycled between products. Share the immutable installed
# idle cells, without instantiating a station or loading files during drawing.
static var icons := {}

static func icon(artist, kind:String, turn:int) -> bool:
	if not icons.has(kind):return false
	for layer in icons[kind][posmod(turn,4)]:
		var cell=layer.cell
		artist.art_draw_texture_rect_region(cell.texture,cell.bounds,cell.region)
	return true

static func bind(cell, key:String) -> void:
	var source := load(ROOT+key+".png") as Texture2D
	var mask := load(ROOT+key+".res") as BitMap
	if not source or not mask or Vector2(mask.get_size())!=source.get_size():return
	var page := CanvasTexture.new()
	page.diffuse_texture=source
	page.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	cell.texture=page
	cell.hd_mask=mask
	cell.region=Rect2(Vector2.ZERO, source.get_size())
	cell.bounds=Rect2(cell.bounds.position+OFFSETS[key]/16.0,source.get_size()/16.0)
