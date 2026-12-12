extends SceneTree
## Observe production packing and occupied alpha, without drawing a substitute.
const Atlas = preload("res://scripts/rendering/furniture_static_atlas.gd")
const PNG = "res://assets/cache/furniture-atlas.png"

func rect(r):
	return [r.position.x, r.position.y, r.size.x, r.size.y]

func _init():
	var atlas = Atlas.new()
	var image = Image.new()
	if image.load_png_from_buffer(FileAccess.get_file_as_bytes(PNG)) != OK:
		quit(2)
		return
	var cells = {}
	for key in atlas.regions:
		var region = atlas.regions[key]
		var occupied = []
		if region.has_area() and Rect2(Vector2.ZERO, Vector2(image.get_size())).encloses(region):
			occupied = rect(image.get_region(Rect2i(region)).get_used_rect())
		cells[key] = [rect(region), occupied]
	var report = {
		"source_revision": OS.get_environment("GEOMETRY_QA_SOURCE_REVISION"),
		"sha256": FileAccess.get_sha256(PNG),
		"size": [image.get_width(), image.get_height()],
		"layout": [atlas.size.x, atlas.size.y],
		"cells": cells,
	}
	print("FURNITURE_REGIONS ", JSON.stringify(report, "", true, true))
	quit()
