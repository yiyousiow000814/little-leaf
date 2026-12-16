extends SceneTree
## Run offline against the #567 exporter output. Preserve indexed shared
## vertices across depth boundaries. Batch only consecutive untextured faces.
const Paint = preload("res://scripts/rendering/illustrated_openings.gd")
const Queries = preload("res://scripts/rendering/illustrated_wall_queries.gd")

# The #567 table is indexed in projected pixels. Recover the original
# iso() operands offline, checking every used index against that table.
# Runtime must add the camera origin before subtracting vertical height.
class Positions extends RefCounted:
	var game = {"model": {"built_walls": []}}
	var raw := {}
	var ambiguous := false

	func iso(x, z, h = 0.0):
		var pixel := Vector2(39 * (x - z), 19.5 * (x + z) - h)
		var values := PackedFloat64Array([x, z, h])
		if raw.has(pixel) and raw[pixel] != values:
			ambiguous = true
		raw[pixel] = values
		return pixel

	func art_draw_polygon(_points, _colors, _uv, _texture):
		pass

	func collect(walls, attachments):
		game.model.built_walls = walls
		var queries = Queries.new(walls, attachments)
		for wall in walls:
			for piece in Paint.built_depth_entries(wall):
				Paint.built_preparation(self, piece, attachments, queries)
				Paint.draw_built_piece(self, piece, attachments)

func _initialize():
	var args = OS.get_cmdline_user_args()
	if args.size() not in [3,4,5] or FileAccess.file_exists(args[2]):
		printerr("Expected wall directory, steam file or -, and fresh output")
		quit(2)
		return
	var data = JSON.parse_string(FileAccess.get_file_as_string(args[0].path_join("walls.json")))
	var steam = "" if args[1] == "-" else FileAccess.get_sha256(args[1])
	if data == null or data.tile != [39.0, 19.5] or (args[1] != "-" and steam.length() != 64):
		quit(2)
		return
	var result = {"format":2, "tile":Vector2(39,19.5), "pages":{}, "layouts":[], "steam":steam}
	for key in data.textures:
		var page = data.textures[key]
		var source = args[0].path_join(page.file)
		if page.file != key + ".png" or FileAccess.get_sha256(source) != page.sha256:
			quit(2)
			return
		result.pages[key] = FileAccess.get_file_as_bytes(source)
	for label in data.ordinary:
		var source = data.ordinary[label]
		var points := PackedVector2Array()
		for point in source.points:
			points.append(Vector2(point[0],point[1]))
		var layout = {"name":label, "points":points, "walls":source.walls, "attachments":source.attachments, "entries":{}}
		var input := Positions.new()
		input.collect(source.walls, source.attachments)
		if input.ambiguous:
			printerr("Conflicting source positions ", label)
			quit(2)
			return
		layout.coordinates = []
		for point in points:
			layout.coordinates.append(input.raw.get(point))
		for wall in source.walls:
			layout.entries[wall.id] = [null,null,null,null]
		for i in source.layers.size():
			var row = source.layers[i]
			if row.type != "built_wall":
				continue
			var span = Vector2(row.span[0],row.span[1])
			var slot = int(span.x * 4)
			if not layout.entries.has(row.id) or slot < 0 or slot >= 4 or span != Vector2(slot,slot+1)/4 or layout.entries[row.id][slot] != null:
				quit(2)
				return
			var batches = []
			for quad in row.quads:
				var textured = quad.texture != ""
				if quad.points.size()!=4 or quad.tint.size()!=4 or quad.uv.size()!=(4 if textured else 0) or (textured and not result.pages.has(quad.texture)):
					quit(2)
					return
				if textured or batches.is_empty() or batches.back().texture != "":
					batches.append({"texture":quad.texture,"triangles":PackedInt32Array(),"indices":PackedInt32Array(),"colors":PackedColorArray(),"uv":PackedVector2Array()})
				var batch = batches.back()
				var offset = batch.indices.size()
				var vertices := PackedVector2Array()
				for index in quad.points:
					if index != int(index) or index < 0 or index >= points.size():
						quit(2)
						return
					if layout.coordinates[int(index)] == null:
						printerr("Unresolved point ",label," ",points[int(index)])
						quit(2)
						return
					vertices.append(points[int(index)])
					batch.indices.append(int(index))
				for c in quad.tint:
					batch.colors.append(Color(c[0],c[1],c[2],c[3]))
				for uv in quad.uv:
					batch.uv.append(Vector2(uv[0],uv[1]))
				if not textured:
					var triangles := Geometry2D.triangulate_polygon(vertices)
					if triangles.size() != 6:
						quit(2)
						return
					for j in triangles:
						batch.triangles.append(offset+j)
			layout.entries[row.id][slot] = {"index":i,"depth":row.depth,"span":span,"batches":batches}
		for slices in layout.entries.values():
			if slices.has(null):
				quit(2)
				return
		result.layouts.append(layout)
	if args.size() >= 4:
		var manifest = JSON.parse_string(FileAccess.get_file_as_string(args[3].path_join("parts.json")))
		if not manifest or manifest.alpha != "premultiplied" or manifest.scale != 18 or manifest.gutter != 2:
			quit(2)
			return
		result.sprites = {}
		var names = ["ring"]
		for side in ["front", "back"]:
			names.append_array(["case-"+side+"-empty", "case-"+side+"-stowed", "strap-"+side, "tablet-"+side])
		for turn in 4:
			for phase in ["idle","paying","recent"]:
				names.append("register-%s-%s" % [turn,phase])
		for folder in args.slice(3):
			var sheet = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("parts.json")))
			if not sheet or sheet.alpha != "premultiplied" or sheet.scale != 18 or sheet.gutter != 2:
				quit(2)
				return
			for key in sheet.parts:
				if key not in names and not key.begins_with("shirt-") and not key.begins_with("apron-"):
					continue
				var part = sheet.parts[key]
				var path = folder.path_join(key + ".png")
				if result.sprites.has(key) or part.file != key + ".png" or FileAccess.get_sha256(path) != part.sha256:
					quit(2)
					return
				result.sprites[key] = {"size":Vector2i(part.mask[1],part.mask[2]), "pivot":Vector2(part.pivot[0],part.pivot[1]), "png":FileAccess.get_file_as_bytes(path), "scale":720.0 if key == "ring" else 18.0}
		for key in names:
			if not result.sprites.has(key):
				quit(2)
				return
		if OS.get_environment("LITTLE_LEAF_PACK_PAGES") == "1":
			var packer = load("res://sprite_pages.gd")
			if not packer or not packer.pack_layers(result):
				quit(2)
				return
	var output = FileAccess.open(args[2], FileAccess.WRITE)
	if not output:
		quit(2)
		return
	output.store_var(result,false)
	output.close()
	print("Compiled ",result.layouts.size()," layouts ",FileAccess.get_sha256(args[2]))
	quit()
