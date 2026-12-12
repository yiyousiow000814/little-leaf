extends SceneTree
## Export the original painter's ordered quads. No cropping at internal depth edges.
const Walls = preload("res://scripts/gameplay/cafe_walls.gd")
const Openings = preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Paint = preload("res://scripts/rendering/illustrated_openings.gd")

const Queries = preload("res://scripts/rendering/illustrated_wall_queries.gd")
const Starter = preload("res://scripts/gameplay/cafe_starter_preset.gd")

class WallStream extends Node2D:
	var game = {"model":{"built_walls":[]}}
	var group = []
	var textures = {}
	var index = {}
	var points_px = []
	var invalid = false

	func iso(x, z, height=0.0):
		return Vector2(39*(x-z), 19.5*(x+z)-height)

	func art_draw_colored_polygon(points, color, uvs=PackedVector2Array(), texture=null):
		var colors = PackedColorArray()
		colors.resize(points.size())
		colors.fill(color)
		art_draw_polygon(points, colors, uvs, texture)

	func art_draw_polygon(points, colors, uvs, texture):
		var key = ""
		if texture:
			var page = texture.get_image()
			var hash = HashingContext.new()
			hash.start(HashingContext.HASH_SHA256)
			hash.update(page.get_data())
			key = hash.finish().hex_encode()
			textures[key] = page
		if not uvs.is_empty() and not texture:
			push_error("Missing wall texture")
			invalid = true
		var quad = {"points":[], "uv":[], "tint":[], "texture":key}
		for p in points:
			if not index.has(p):
				index[p] = points_px.size()
				points_px.append([p.x,p.y])
			quad.points.append(index[p])
		for p in uvs:quad.uv.append([p.x, p.y])
		for c in colors:quad.tint.append([c.r, c.g, c.b, c.a])
		group.append(quad)

	func take():
		var rows = group
		group = []
		return rows

func _initialize():
	export_data.call_deferred()

func capture(view, walls, attachments):
	if Openings.installed_support_error(walls, attachments) != "":return {}
	view.game.model.built_walls = walls
	view.index = {}
	view.points_px = []
	var queries = Queries.new(walls, attachments)
	var entry_rows = []
	var mats = []
	var thresholds = []
	for opening in queries.apertures:
		Paint.entrance_mat(view, opening)
		mats.append_array(view.take())
		Paint.threshold(view, opening)
		thresholds.append_array(view.take())
		entry_rows.append_array(Paint.depth_entries(opening))
	for wall in walls:entry_rows.append_array(Paint.built_depth_entries(wall))
	var layers = []
	for piece in entry_rows:
		var row = {"type":piece.type, "depth":piece.depth, "id":piece.entry.id,
			"tie":str(piece.type)+str(piece.entry.id)}
		if piece.type == "opening_frame":
			Paint.casing(view, piece.entry, piece.part)
			row.part = piece.part
			row.kind = piece.entry.kind
			if piece.part == "middle":
				row.span = [piece.entry.frame_from,piece.entry.frame_to]
		else:
			Paint.built_preparation(view, piece, attachments, queries)
			Paint.draw_built_piece(view, piece, attachments)
			row.span = [piece.wall_t0,piece.wall_t1]
		row.quads = view.take()
		layers.append(row)
	return {"walls":walls,"attachments":attachments,"points":view.points_px,
		"mat":mats,"threshold":thresholds,"layers":layers}

func layouts(view):
	var data = {}
	for axis in ["x","z"]:
		for height in Walls.HEIGHTS:
			for material in Walls.MATERIALS:
				var wall = Walls.installed("wall:1", Walls.make(axis, 0, 0, height, material), 0, 0)
				data["solid-%s-%s-%s" % [axis,height,material]] = capture(view, [wall], [])
	var starter = Starter.structure()
	data["starter"] = capture(view, starter.walls, starter.attachments)
	for axis in ["x","z"]:
		var panel = Starter.structure()
		for wall in panel.walls:
			if wall.axis == axis and wall.x+wall.z == 2:
				var window = {"id":2, "wall_ids":[wall.id], "kind":"window", "offset":.5,
					"width":Openings.WIDTHS.window, "paid_cost":Openings.PRICES.window}
				panel.attachments.append(window)
				break
		if panel.attachments.size()!=2:return {}
		data["window-"+axis] = capture(view, panel.walls, panel.attachments)
	for row in data.values():
		if row.is_empty():return {}
	return data

class Playback extends Node2D:
	var layout = {}
	var pages = {}
	var original = true
	var game = {"model":{"built_walls":[]}}

	func iso(x,z,height=0.0):
		return Vector2(39*(x-z),19.5*(x+z)-height)

	func replay(quads):
		for q in quads:
			var xy = PackedVector2Array()
			var uv = PackedVector2Array()
			var tint = PackedColorArray()
			for i in q.points:
				var p = layout.points[int(i)]
				xy.append(Vector2(p[0],p[1]))
			for p in q.uv:uv.append(Vector2(p[0],p[1]))
			for c in q.tint:tint.append(Color(c[0],c[1],c[2],c[3]))
			draw_polygon(xy,tint,uv,pages.get(q.texture))

	func _draw():
		if layout.is_empty():return
		game.model.built_walls = layout.walls
		var rows = []
		if original:
			var queries = Queries.new(layout.walls,layout.attachments)
			for opening in queries.apertures:Paint.entrance_mat(self, opening)
			for opening in queries.apertures:
				Paint.threshold(self, opening)
				rows.append_array(Paint.depth_entries(opening))
			for wall in layout.walls:rows.append_array(Paint.built_depth_entries(wall))
			for row in rows:row.tie = str(row.type)+str(row.entry.get("id",0))
		else:
			replay(layout.mat)
			replay(layout.threshold)
			rows = layout.layers.duplicate()
		rows.sort_custom(func(a,b):
			return a.depth < b.depth if not is_equal_approx(a.depth,b.depth) else a.tie < b.tie)
		for row in rows:
			if not original:replay(row.quads)
			elif row.type=="opening_frame":Paint.casing(self,row.entry,row.part)
			else:Paint.draw_built_piece(self,row,layout.attachments)

func verify(out, data):
	var readback = JSON.parse_string(FileAccess.get_file_as_string(out.path_join("walls.pending")))
	if readback == null:return false
	var panel = SubViewport.new()
	panel.size = Vector2i(1800,1350)
	panel.transparent_bg = true
	panel.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(panel)
	var display = Playback.new()
	panel.add_child(display)
	for key in readback.textures:
		var img = Image.load_from_file(out.path_join(readback.textures[key].file))
		display.pages[key] = ImageTexture.create_from_image(img)
	for name in data.ordinary:
		var solid = name.begins_with("solid")
		display.position = Vector2(900,830) if solid else Vector2(920,246)
		display.scale = Vector2.ONE*(5.25 if solid else 1.25)
		var source
		for original in [true,false]:
			display.original = original
			display.layout = data.ordinary[name] if original else readback.ordinary[name]
			display.queue_redraw()
			panel.render_target_update_mode = SubViewport.UPDATE_ONCE
			await RenderingServer.frame_post_draw
			var rendered = panel.get_texture().get_image()
			if not rendered.get_used_rect().has_area() or not Rect2i(Vector2i.ZERO,panel.size).encloses(rendered.get_used_rect().grow(2)):
				printerr("Missing or clipped ",name)
				return false
			if original:source = rendered
			elif source.get_data()!=rendered.get_data():
				printerr("Wall replay changed ",name)
				return false
			elif not solid and rendered.save_png(out.path_join(name+".png")) != OK:return false
	return true

func export_data():
	var out = OS.get_environment("LEAF_PARTS_DIR")
	var revision = OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if DisplayServer.get_name()=="headless" or not out.is_absolute_path() or DirAccess.dir_exists_absolute(out) or revision.length()!=40 or not revision.is_valid_hex_number():
		quit(2)
		return
	if DirAccess.make_dir_recursive_absolute(out) != OK:
		quit(2)
		return
	var view = WallStream.new()
	root.add_child(view)
	var data = {"revision":revision, "engine":Engine.get_version_info().string, "tile":[39,19.5], "textures":{}, "ordinary":layouts(view)}
	if view.invalid or data.ordinary.is_empty():
		quit(1)
		return
	for key in view.textures:
		var file = key+".png"
		var path = out.path_join(file)
		var img = view.textures[key]
		if img.save_png(path) != OK or Image.load_from_file(path).get_data()!=img.get_data():
			quit(1)
			return
		data.textures[key] = {"file":file, "sha256":FileAccess.get_sha256(path)}
	var output = FileAccess.open(out.path_join("walls.pending"), FileAccess.WRITE)
	if not output:
		quit(1)
		return
	output.store_string(JSON.stringify(data,"",true,true))
	output.close()
	if not await verify(out,data):
		quit(1)
		return
	if DirAccess.rename_absolute(out.path_join("walls.pending"), out.path_join("walls.json")) != OK:
		quit(1)
		return
	print("WALL_PLANES ",data.ordinary.size()," ",data.textures.size())
	quit()
