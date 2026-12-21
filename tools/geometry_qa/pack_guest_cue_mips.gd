extends SceneTree

# Run from pinned Godot 4.6.3 with exact original assets, in a disposable game.
# pass --ll-generate-cue-mips; without it validate already-built resources only.
# Standalone edge-limited builder: no shipping presenter overlay needed.
const CUES := {
	"passage_blocked": preload("res://assets/ui/guest_cues/passage_blocked.svg"),
	"meal_delay_notice": preload("res://assets/ui/guest_cues/meal_delay_notice.svg"),
	"meal_abandoned": preload("res://assets/ui/guest_cues/meal_abandoned.svg"),
	"dirty_table": preload("res://assets/ui/guest_cues/dirty_table.svg"),
	"dirty_table_wait": preload("res://assets/ui/guest_cues/dirty_table_wait.svg"),
}
const SOURCE_DIGESTS := {"passage_blocked":"9114fe26bb9701f2ba60b026079275c4681007529c63a46e06bb8dfb378db081","meal_delay_notice":"5ba055e605adbf6faac336e1f6b22aea6e14eb65c71726094903c43f585820c3","meal_abandoned":"68509ce5ad7d2632cc135d107cd31039e02b9c291ee47deb6a6213c02fd69039","dirty_table":"ec01a7cc15522ce6158d6ffad15db2cfcb9ce0be0c10dad5ed8fd1af9a0e716d","dirty_table_wait":"024f22ed8c57451396d6049aa2940016fde7b9a92b16eda4da0ec1ce7030151e"}
const OUT := "res://assets/ui/guest_cues/prefiltered"

const _CUE_MOTIF_MIPS := [3, 4]

# Limited premultiplied sharpening, only at the two normal-play mip levels.
# Each channel stays within its 3×3 prefiltered neighborhood (no overshoot).
# Clamp rgb back under alpha to avoid creating matte-colored fringes.
static func _cue_edge_contrast(input: PackedByteArray, edge: int) -> PackedByteArray:
	var result := input.duplicate()
	for y in range(1, edge - 1):
		for x in range(1, edge - 1):
			var index := (y * edge + x) * 4
			for channel in [3, 0, 1, 2]:
				var k: int = index + int(channel)
				var mid: int = input[k]
				var low := mid
				var high := mid
				var sum := 0
				for yy in range(-1, 2):
					for xx in range(-1, 2):
						if xx == 0 and yy == 0:
							continue
						var q: int = input[k + (yy * edge + xx) * 4]
						low = mini(low, q)
						high = maxi(high, q)
						sum += q
				var strength: float = .45 if channel == 3 else 1.12
				var fused := clampi(roundi(float(mid) + strength * (float(mid) - float(sum) * .125)), low, high)
				result[k] = fused if channel == 3 else mini(fused, int(result[index + 3]))
	return result


static func _retune_cue_mip_image(image: Image) -> Image:
	if image == null or image.get_format() != Image.FORMAT_RGBA8 or not image.has_mipmaps():
		return null
	var size := image.get_size()
	if size != Vector2i(384, 384):
		return null
	var data := image.get_data()
	var base := Image.create_from_data(size.x, size.y, false, Image.FORMAT_RGBA8,
		data.slice(0, image.get_mipmap_offset(1)))
	base.premultiply_alpha()
	for level in _CUE_MOTIF_MIPS:
		var edge: int = size.x >> int(level)
		var filtered := base.duplicate() as Image
		filtered.resize(edge, edge, Image.INTERPOLATE_LANCZOS)
		var pixels := _cue_edge_contrast(filtered.get_data(), edge)
		var offset := image.get_mipmap_offset(int(level))
		for i in range(0, pixels.size(), 4):
			var alpha: int = pixels[i + 3]
			for channel in range(3):
				if alpha == 0:
					# Preserve the importer's color under fully transparent texels.
					pixels[i + channel] = data[offset + i + channel]
				else:
					pixels[i + channel] = mini(255, roundi(float(pixels[i + channel]) * 255.0 / float(alpha)))
			for channel in range(4):
				data[offset + i + channel] = pixels[i + channel]
	return Image.create_from_data(size.x, size.y, true, Image.FORMAT_RGBA8, data)


func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var v := Engine.get_version_info()
	if v.major != 4 or v.minor != 6 or v.patch != 3 or not "saveguard" in OS.get_user_data_dir():
		printerr("CUE_PACK_REQUIRES_PINNED_GODOT_AND_DISPOSABLE_PROFILE")
		quit(2)
		return
	var generate := "--ll-generate-cue-mips" in OS.get_cmdline_user_args()
	var dir := ProjectSettings.globalize_path(OUT)
	if generate and not DirAccess.dir_exists_absolute(dir) and DirAccess.make_dir_recursive_absolute(dir) != OK:
		quit(2)
		return
	var failures := 0
	for key in CUES:
		var svg := "res://assets/ui/guest_cues/" + str(key) + ".svg"
		if FileAccess.get_sha256(svg) != SOURCE_DIGESTS[key]:
			printerr("CUE_PACK_WRONG_ORIGINAL ", key)
			failures += 1
			continue
		var source: Texture2D = CUES[key]
		var previous := source.get_image()
		var improved := _retune_cue_mip_image(previous)
		var path := OUT.path_join(key + ".res")
		if improved == null or previous == null or improved.get_mipmap_count() != previous.get_mipmap_count():
			printerr("CUE_PACK_BAD_SOURCE ", key)
			failures += 1
			continue
		if generate:
			if ResourceSaver.save(ImageTexture.create_from_image(improved), path, ResourceSaver.FLAG_COMPRESS) != OK:
				printerr("CUE_PACK_WRITE_FAILED ", key)
				failures += 1
				continue
		var packed := ResourceLoader.load(path, "ImageTexture", ResourceLoader.CACHE_MODE_IGNORE) as ImageTexture
		if packed == null or packed.get_size() != source.get_size():
			printerr("CUE_PACK_LOAD_FAILED ", key)
			failures += 1
			continue
		var verify := packed.get_image()
		if verify == null or verify.get_mipmap_count() != improved.get_mipmap_count() or verify.get_format() != improved.get_format() or verify.get_data() != improved.get_data():
			printerr("CUE_PACK_DECODE_DIFF ", key)
			failures += 1
			continue
		var original_bytes := previous.get_data()
		var new_bytes := verify.get_data()
		var levels: Array[int] = []
		for level in range(0, previous.get_mipmap_count() + 1):
			var lo := previous.get_mipmap_offset(level)
			var hi := previous.get_mipmap_offset(level + 1) if level < previous.get_mipmap_count() else original_bytes.size()
			if original_bytes.slice(lo, hi) != new_bytes.slice(lo, hi):
				levels.append(level)
		if levels != [3, 4]:
			printerr("CUE_PACK_LEVEL_DIFF ", key, " = ", levels)
			failures += 1
			continue
		print("CUE_PACK ", key, " ", packed.get_size(), " altered_mips=", levels, " file_sha256=", FileAccess.get_sha256(path))
	print("CUE_PACK_FAILURES ", failures)
	quit(int(failures > 0))

