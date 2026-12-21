extends RefCounted
## Compiled extension of the plane bundle. The owner holds one texture and
## one pick mask per page. No file reads, texture uploads or image reads in draw.
# Aggregate page area, including the live shift's oriented litter and
# expressions. The per-texture hardware ceiling remains 4096.
const MAX_PIXELS := 64 * 1024 * 1024
const LITTER_VIEWS := 256
const LITTER_DENSITY := 6.0
const LITTER_KINDS := ["banana","paper","bag","crumbs"]

static func litter_view(kind:String, angle:float) -> String:
	var index := posmod(roundi(angle*LITTER_VIEWS/TAU),LITTER_VIEWS)
	return "litter/"+kind+"/"+str(index)

const MAX_LAYERS := 16
const MAX_STEPS := 32768
# Narrow only the magnified filter footprint. Keep the linear transition
# centered on the same edge. UVs never move outside the original two taps.
# The two encodings must use different blend equations.
static func magnification_filter(premultiplied: bool) -> ShaderMaterial:
	var shader := Shader.new()
	var blend := "blend_premul_alpha" if premultiplied else "blend_mix"
	shader.code = """
shader_type canvas_item;
render_mode %s;
varying vec4 tint;
void vertex() { tint = COLOR; }
void fragment() {
	vec2 p = UV / TEXTURE_PIXEL_SIZE;
	vec2 width = clamp(fwidth(p), vec2(0.55), vec2(1.0));
	vec2 center = floor(p) + 0.5;
	vec2 delta = p - center;
	vec2 uv = center + sign(delta) * max(vec2(0.0), (abs(delta) - 0.5) / width + 0.5);
	COLOR = texture(TEXTURE, uv * TEXTURE_PIXEL_SIZE) * tint;
}
""" % blend
	var material := ShaderMaterial.new()
	material.shader = shader
	return material

# Saved orientations affect raised folds, so do not rotate a flattened crop.
static func litter_id(piece: Dictionary) -> String:
	return "dry/"+str(piece.kind)+"/"+var_to_bytes([float(piece.size),float(piece.angle)]).hex_encode()

var dining := {}
var cells := {}
var assets := {}
var pixels := 0
var steps := 0

class Cell:
	const RegionSprite = preload("res://scripts/rendering/atlas_sprite.gd")
	var texture: Texture2D
	var alpha: Image
	var hd_mask: BitMap
	var region: Rect2
	var bounds: Rect2
	var anchors: Dictionary

	func draw_hd(artist,at:Vector2):
		artist.art_draw_texture_rect_region(texture, Rect2(at+bounds.position,bounds.size),region,Color(1,1,1,artist.opacity))

	func bind_to(sprite: RegionSprite) -> void:
		sprite.bind_region(texture,region,bounds)

	func covers(local: Vector2) -> bool:
		return sample_alpha(local) >= .5

	func sample_alpha(local: Vector2) -> float:
		if not bounds.has_point(local):return 0.0
		var point := region.position + (local - bounds.position) * region.size / bounds.size
		if hd_mask!=null:return 1.0 if hd_mask.get_bitv(Vector2i(point)) else 0.0
		# Match clipped bilinear sampling in the shared picking transform.
		var uv := (point - Vector2(.5,.5)).clamp(region.position,region.end-Vector2.ONE)
		var base := uv.floor()
		var hi := (base + Vector2.ONE).min(region.end - Vector2.ONE)
		var weight := uv - base
		var top := lerpf(alpha.get_pixelv(Vector2i(base)).a,alpha.get_pixel(int(hi.x),int(base.y)).a,weight.x)
		var bottom := lerpf(alpha.get_pixel(int(base.x),int(hi.y)).a,alpha.get_pixelv(Vector2i(hi)).a,weight.x)
		return lerpf(top,bottom,weight.y)

class Clip:
	var frames := []
	var ends := PackedFloat64Array()
	var length := 0.0
	var clock: String

	func sample(value: float) -> Array:
		var t := clampf(value, 0, 1) * length if clock == "progress" else fposmod(value, length)
		return frames[mini(ends.bsearch(t, false), frames.size()-1)]

func add_cell(id: String, texture: Texture2D, alpha: Image, region: Rect2, pivot: Vector2, scale: float, anchors: Dictionary) -> bool:
	if id.is_empty() or cells.has(id) or texture == null or alpha == null:return false
	if not pivot.is_finite() or not is_finite(scale) or scale <= 0 or not region.is_finite():return false
	if not region.has_area() or Rect2(Rect2i(region)) != region:return false
	if texture.get_size() != Vector2(alpha.get_size()) or not Rect2(Vector2.ZERO, texture.get_size()).encloses(region):return false
	var cell := Cell.new()
	cell.texture = texture
	cell.alpha = alpha
	cell.region = region
	cell.bounds = Rect2(-pivot / scale, region.size / scale)
	if not cell.bounds.is_finite() or not cell.bounds.has_area():return false
	cell.anchors = {}
	for name in anchors:
		if not name is String or not anchors[name] is Vector2 or not anchors[name].is_finite():return false
		cell.anchors[name] = (anchors[name] - pivot) / scale
	cells[id] = cell
	return true

func _clip(source: Dictionary) -> Clip:
	if source.get("clock") not in ["progress","seconds","stride"] or not source.get("steps") is Array:return null
	var clip := Clip.new()
	clip.clock = source.clock
	for step in source.steps:
		steps += 1
		if steps > MAX_STEPS or not step is Dictionary or not step.get("duration") is float:return null
		if not is_finite(step.duration) or step.duration <= 0 or not step.get("layers") is Array:return null
		clip.length += step.duration
		if not is_finite(clip.length) or step.layers.is_empty() or step.layers.size() > MAX_LAYERS:return null
		var layers := []
		var seen := {}
		for layer in step.layers:
			if not layer is Dictionary or not layer.get("slot") is String or layer.slot.is_empty():return null
			if seen.has(layer.slot) or not cells.has(layer.get("cell")):return null
			seen[layer.slot] = true
			var plane = layer.get("plane","body")
			if plane not in ["body","reach","foreground"]:return null
			if layer.slot == "body" and plane != "body":return null
			var cell: Cell = cells[layer.cell]
			var attach = layer.get("attach","")
			if attach not in ["","reach","carry"] or (attach != "" and not cell.anchors.has(attach)):return null
			layers.append({"slot":layer.slot,"cell":cell,"plane":plane,"attach":attach})
		if not seen.has("body"):return null
		clip.frames.append(layers)
		clip.ends.append(clip.length)
	return clip if clip.length > 0 else null

func add_asset(source: Dictionary) -> bool:
	var id = source.get("id")
	if not id is String or id.is_empty() or assets.has(id) or not source.get("version") is int or source.version < 1:return false
	if not source.get("footprint") is Vector2i or source.footprint.x < 1 or source.footprint.y < 1:return false
	if not source.get("directions") is Array or source.directions.size() != 4:return false
	var directions := []
	for direction in source.directions:
		if not direction is Dictionary or not direction.has("idle"):return false
		var clips := {}
		for name in direction:
			if not name is String or not direction[name] is Dictionary:return false
			var clip := _clip(direction[name])
			if clip == null:return false
			clips[name] = clip
		directions.append(clips)
	assets[id] = {"version":source.version,"footprint":source.footprint,"directions":directions}
	return true

# A second pack may extend a live library. Stage only the dictionaries.
# Failed decodes must leave the first pack and its resource budget intact.
func load_pack(pack: Dictionary, traffic_only := false) -> bool:
	return _install(pack, traffic_only, [])


# CPU-owned immutable pages can be decoded ahead of time. Only the owning
# thread installs them into a bank or creates textures. Never read extra keys
# in a serialized pack as predecoded images.
class DecodedPage:
	var rgba: Image
	var alpha: Image


static func page_size(png: PackedByteArray) -> Vector2i:
	if png.size() < 24 or png.slice(0,8).hex_encode() != "89504e470d0a1a0a":
		return Vector2i.ZERO
	var header := StreamPeerBuffer.new()
	header.big_endian = true
	header.data_array = png.slice(16,24)
	var width := header.get_u32()
	var height := header.get_u32()
	if width < 1 or height < 1 or width > 4096 or height > 4096:
		return Vector2i.ZERO
	return Vector2i(width,height)


static func decode_rgba(png: PackedByteArray, size: Vector2i) -> Image:
	var image := Image.new()
	if image.load_png_from_buffer(png) != OK or image.get_size() != size:
		return null
	image.convert(Image.FORMAT_RGBA8)
	return image


func install_decoded(pack: Dictionary, decoded: Array[DecodedPage]) -> bool:
	if decoded.is_empty() or OS.get_thread_caller_id() != OS.get_main_thread_id():
		return false
	return _install(pack, false, decoded)


func _install(pack: Dictionary, traffic_only: bool, decoded: Array[DecodedPage]) -> bool:
	var previous := [cells,assets,dining,pixels,steps]
	cells = cells.duplicate()
	assets = assets.duplicate()
	dining = dining.duplicate()
	if _append_pack(pack,traffic_only,decoded):return true
	cells = previous[0]
	assets = previous[1]
	dining = previous[2]
	pixels = previous[3]
	steps = previous[4]
	return false

func _append_pack(pack: Dictionary, traffic_only: bool, decoded: Array[DecodedPage]) -> bool:
	if pack.get("format") != 1 or not pack.get("pages") is Array or not pack.get("assets") is Array:return false
	if pack.pages.is_empty() or pack.pages.size() > 64 or pack.assets.is_empty() != traffic_only:return false
	if not decoded.is_empty() and decoded.size() != pack.pages.size():return false
	for page_index in pack.pages.size():
		var page = pack.pages[page_index]
		if not page is Dictionary or not page.get("png") is PackedByteArray or not page.get("cells") is Dictionary:return false
		var size := page_size(page.png)
		if size == Vector2i.ZERO:return false
		pixels += size.x * size.y
		if pixels > MAX_PIXELS:return false
		var image: Image
		var texture: ImageTexture
		if decoded.is_empty():
			image = decode_rgba(page.png, size)
			if image == null:return false
			texture = ImageTexture.create_from_image(image)
			image.convert(Image.FORMAT_LA8)
		else:
			var ready: DecodedPage = decoded[page_index]
			if ready == null or ready.rgba == null or ready.alpha == null:return false
			if ready.rgba.get_size() != size or ready.alpha.get_size() != size:return false
			if ready.rgba.get_format() != Image.FORMAT_RGBA8 or ready.alpha.get_format() != Image.FORMAT_LA8:return false
			texture = ImageTexture.create_from_image(ready.rgba)
			image = ready.alpha
		if page.cells.is_empty():return false
		for id in page.cells:
			if traffic_only and (not id is String or (id != "ring" and not id.begins_with("rig/") and not id.begins_with("dining/") and not id.begins_with("car/"))):return false
			var c = page.cells[id]
			if not id is String or not c is Dictionary or not c.get("region") is Rect2 or not c.get("pivot") is Vector2:return false
			if not c.get("pixels_per_unit") is float or not c.get("anchors",{}) is Dictionary:return false
			if not add_cell(id,texture,image,c.region,c.pivot,c.pixels_per_unit,c.get("anchors",{})):return false
	if traffic_only:
		var parts = pack.get("dining",{})
		if not parts is Dictionary:return false
		for key in parts:
			if not key is Array or key.size()!=6 or key[0] not in ["item","chair_back"] or key[1] not in ["table","chair"]:return false
			if not key[2] is int or not key[3] is String or not key[4] is String or not key[5] is Vector2 or not key[5].is_finite():return false
			var id = parts[key]
			if not id is String or not id.begins_with("dining/") or not cells.has(id) or dining.has(key):return false
			dining[key] = cells[id]
	for source in pack.assets:
		if not source is Dictionary or not add_asset(source):return false
	return true

# Projected tile-centre pivots in logical pixels. Axisymmetric pieces
# share one bake. Chair rails stay independent for guest occlusion.
const OAK = {
	"table_body":["Table",Vector2(40,50)], "plant":["Plant",Vector2(26,81)],
	"lamp":["Lamp",Vector2(20,90)], "chair_seat":["Seat",Vector2(24,31)],
	"chair_back":["Back",Vector2(24,47)], "bookshelf":["Shelf",Vector2(40,84)],
	"record_player":["Deck",Vector2(43,62)]
}
const RECORD_PLAYER_BOUNDS := Rect2(-43,-62,86,86)

# The cushion in oak.py is centred behind its pivot. Bring both baked
# layers under the hips without moving the rig or the table contacts.
const OAK_CHAIR_REST := .05
static var oak_frames := {}
static func oak(part:String,turn:int=0) -> Cell:
	var index := posmod(turn,4) if part in ["bookshelf","record_player","chair_seat","chair_back"] else 0
	if not oak_frames.has(part):oak_frames[part]={}
	if not oak_frames[part].has(index):
		var folder: String = {"bookshelf":"bookcase","record_player":"vinyl"}.get(part,"oak")
		var key := "res://assets/furniture/%s/%s%d"%[folder,OAK[part][0],index]
		var cell := Cell.new()
		var page := CanvasTexture.new()
		page.diffuse_texture = load(key+".png")
		page.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		cell.texture = page
		cell.region = Rect2(Vector2.ZERO,page.diffuse_texture.get_size())
		cell.bounds = Rect2(-OAK[part][1],cell.region.size/16.0)
		if part in ["chair_back","chair_seat"]:
			var forward=Vector2.UP.rotated(index*PI/2)
			cell.bounds.position-=Vector2((forward.x-forward.y)*39,(forward.x+forward.y)*19.5)*OAK_CHAIR_REST
		cell.hd_mask = load(key+".res")
		cell.anchors = {}
		oak_frames[part][index] = cell
	return oak_frames[part][index]

func from_static(atlas, part: String) -> bool:
	if not atlas.is_ready() or not atlas.PART_BOUNDS.has(part) or assets.has(part):return false
	var alpha = atlas.hit_alpha_for(atlas.texture)
	# Single-view pieces share one cell among all four placement directions.
	var previous := cells
	cells = cells.duplicate()
	for turn in atlas.rotations_for(part):
		var key: String = atlas.key(part,turn)
		if OAK.has(part):
			cells[key]=oak(part,turn)
			continue
		if not atlas.regions.has(key) or not add_cell(key,atlas.texture,alpha,atlas.regions[key],-atlas.bounds(part).position * atlas.BAKE_SCALE,atlas.BAKE_SCALE,{}):
			cells = previous
			return false
	var dirs := []
	for turn in 4:
		var key: String = atlas.key(part,turn)
		dirs.append({"idle":{"clock":"progress","steps":[{"duration":1.0,"layers":[{"slot":"body","cell":key}]}]}})
	var previous_steps := steps
	if add_asset({"id":part,"version":1,"footprint":Vector2i.ONE,"directions":dirs}):return true
	steps = previous_steps
	cells = previous
	return false
