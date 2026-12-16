extends RefCounted
## Static terrain belongs to one café. Uncovered views retain procedural geometry.
const Original = preload("res://scripts/rendering/cafe_background_cache.gd")

const RegionSprite = preload("res://scripts/rendering/atlas_sprite.gd")
var chunks: Node2D
var transforms := 0
var original
var canvas := RID()
var screen_canvas := RID()
var material := CanvasItemMaterial.new()
var pages: Array[Texture2D] = []
var extent: Rect2
var axes: Vector2
var parking: bool
var shown := false
# Expose the same cache state for tiled and procedurally expanded views.
var used: bool:
	get:return shown or (original != null and original.used)
var rebuilds: int:
	get:return attachments + (original.rebuilds if original != null else 0)
var attachments := 0
var source_path: String
var source_hash: String
var presented := 0
var rejected := 0
var size := Vector2.ZERO
var owner_id := 0


static func install(artist) -> void:
	var digest = ProjectSettings.get_setting("little_leaf/render/terrain_sha256","")
	if not digest is String or digest.is_empty():return
	artist.background_cache = select(artist,true,"res://terrain.bin",digest,Vector2(39,19.5))

static func select(artist, enabled: bool, path: String, digest: String, tile: Vector2):
	var existing = artist.background_cache
	if not enabled or not existing is Original or not path.begins_with("res://"):
		return existing
	if digest.length() != 64 or not FileAccess.file_exists(path) or FileAccess.get_sha256(path) != digest:
		return existing
	var file := FileAccess.open(path, FileAccess.READ)
	if not file:
		return existing
	# Trusted, version-bound offline bundle. No object deserialization.
	var data = file.get_var(false)
	var candidate = new()
	if not candidate._prepare(artist, data, tile):
		return existing
	candidate.source_path = path
	candidate.source_hash = digest
	candidate.original = existing
	existing.hide()
	return candidate


func _prepare(artist, data, tile: Vector2) -> bool:
	if not data is Array or data.size() != 4 or data[3] != tile:
		return false
	if not data[0] is Rect2 or not data[0].is_finite() or not data[0].has_area() or not data[1] is bool or data[1] != artist._parking_owned():
		return false
	if not data[2] is Array or data[2].size() != 2:
		return false
	var images = data[2][0]
	var tiles = data[2][1]
	if not images is Array or not tiles is Array or images.is_empty() or tiles.is_empty():
		return false
	if images.size() > 16 or tiles.size() > 1024 or tile.x <= 0 or tile.y <= 0:
		return false
	for bytes in images:
		var image := Image.new()
		if not bytes is PackedByteArray or bytes.size() < 24 or bytes.slice(0,8).hex_encode() != "89504e470d0a1a0a":
			return false
		var header := StreamPeerBuffer.new()
		header.big_endian = true
		header.data_array = bytes.slice(16,24)
		if header.get_u32() > 2048 or header.get_u32() > 2048 or image.load_png_from_buffer(bytes) != OK:
			return false
		if image.get_width() > 2048 or image.get_height() > 2048:
			return false
		pages.append(ImageTexture.create_from_image(image))
	var cores: Array[Rect2] = []
	for row in tiles:
		if not row is Array or row.size() != 2 or not row[0] is Vector2:
			return false
		var ref = row[1]
		if not ref is Array or ref.size() != 2 or not ref[0] is int or not ref[1] is Rect2:
			return false
		if ref[0] < 0 or ref[0] >= pages.size() or not ref[1].has_area():
			return false
		if not row[0].is_finite() or not ref[1].is_finite() or Rect2(Rect2i(ref[1])) != ref[1]:
			return false
		var core := Rect2(row[0],ref[1].size)
		if not data[0].encloses(core) or core.position != core.position.floor():return false
		for previous in cores:
			if core.intersects(previous):return false
		cores.append(core)
		if not Rect2(Vector2.ZERO, pages[ref[0]].get_size()).encloses(ref[1].grow(2)):
			return false
	extent = data[0]
	parking = data[1]
	axes = tile
	owner_id = artist.get_instance_id()
	material.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	screen_canvas = _item(artist, -2)
	chunks = Node2D.new()
	chunks.show_behind_parent = true
	chunks.hide()
	chunks.material = material
	artist.add_child(chunks)
	artist.move_child(chunks,0)
	canvas = chunks.get_canvas_item()
	attachments += 1
	for row in tiles:
		var region: Rect2 = row[1][1]
		var sprite := RegionSprite.new()
		sprite.use_parent_material = true
		# Keep world corners in the quad, not the transform. Factoring a
		# translated transform per tile changes fractional-zoom rounding.
		sprite.bind_region(pages[row[1][0]],region,Rect2(row[0],region.size),true)
		chunks.add_child(sprite)
	return true


func _item(artist, index: int) -> RID:
	var item := RenderingServer.canvas_item_create()
	RenderingServer.canvas_item_set_visible(item, false)
	RenderingServer.canvas_item_set_draw_behind_parent(item, true)
	RenderingServer.canvas_item_set_parent(item, artist.get_canvas_item())
	RenderingServer.canvas_item_set_draw_index(item, index)
	return item


func update(artist, landed_origin = null, presentation_offset = Vector2.ZERO) -> bool:
	# _exit_tree releases both the canvas and decoded pages. The same
	# artist can re-enter without a second _ready call.
	if not canvas.is_valid() and artist.get_instance_id() == owner_id and artist._parking_owned() == parking:
		if FileAccess.get_sha256(source_path) == source_hash:
			var file := FileAccess.open(source_path, FileAccess.READ)
			if file and not _prepare(artist, file.get_var(false), axes):
				pages.clear()
	var scale: float = artist.tile.x / axes.x
	var transform := Transform2D(0, Vector2.ONE * scale, 0, artist.origin + presentation_offset)
	var view: Rect2 = artist.get_viewport_rect()
	if (
		not is_instance_valid(chunks) or not canvas.is_valid() or artist.get_instance_id() != owner_id
		or artist._parking_owned() != parking or artist.opacity != 1.0
		or not artist.use_batched_ground or not artist.use_grass_mesh
		or artist.material != null or artist.use_parent_material or artist.self_modulate != Color.WHITE
		or artist.clip_children != CanvasItem.CLIP_CHILDREN_DISABLED or artist.y_sort_enabled
		or artist.light_mask != 1 or artist.visibility_layer != 1
		or artist.get_global_transform_with_canvas() != Transform2D.IDENTITY
		or artist._art_transform != Transform2D(0, presentation_offset)
		or scale <= 0 or not artist.tile.is_equal_approx(axes * scale)
		or not extent.encloses(transform.affine_inverse() * view)
	):
		hide()
		rejected += 1
		return original.update(artist, landed_origin, presentation_offset)
	if not shown:
		original.hide()
		chunks.show()
		RenderingServer.canvas_item_set_visible(screen_canvas, true)
		shown = true
	if size != view.size:
		size = view.size
		RenderingServer.canvas_item_clear(screen_canvas)
		RenderingServer.canvas_item_add_rect(screen_canvas, Rect2(Vector2.ZERO, size), Color("c6d5ad"))
	if chunks.transform != transform:
		chunks.transform = transform
		transforms += 1
	presented += 1
	return true


func hide():
	if shown:
		if is_instance_valid(chunks):chunks.hide()
		RenderingServer.canvas_item_set_visible(screen_canvas, false)
		shown = false
	if original:
		original.hide()


func release():
	hide()
	if canvas.is_valid():
		if is_instance_valid(chunks):chunks.queue_free()
		RenderingServer.free_rid(screen_canvas)
		canvas = RID()
		screen_canvas = RID()
	chunks = null
	size = Vector2.ZERO
	pages.clear()
	if original:
		original.release()


func _notification(what):
	if what == NOTIFICATION_PREDELETE and canvas.is_valid():
		if is_instance_valid(chunks):chunks.queue_free()
		RenderingServer.free_rid(screen_canvas)
