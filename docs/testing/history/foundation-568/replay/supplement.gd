extends SceneTree
## Offline #557 inputs. No game scene, player profile, live policy or replacement renderer.
const Dining = preload("res://scripts/gameplay/cafe_dining_sets.gd")
const Placement = preload("res://scripts/gameplay/dining_placement.gd")
const Atlas = preload("res://scripts/rendering/furniture_static_atlas.gd")
const Tablet = preload("res://scripts/rendering/waiter_tablet_art.gd")
const Checkout = preload("res://scripts/rendering/cafe_checkout_art.gd")
const SCALE = 18
const PAD = 2

class Station extends Node:
	var staff_states = []
	var model = {"customers":[]}
	var editing = false
	var service_guests = {1:{"drink_owner":"beverage","drink_station_id":1,"guest":{"id":1},"token":1}}
	var floor_tasks = {"messes":{},"geometry":preload("res://scripts/rendering/cafe_floor_geometry.gd").new()}
	var wall_detail = false

	func setup(state):
		staff_states = [{"job_kind":"take_payment", "station_id":1, "art_action":"taking_payment"}] if state == "paying" else []
		model.customers = [{"paid":true, "checkout_register_id":1, "phase":"leaving", "elapsed":0.0}] if state == "recent" else []

class Lid extends "res://scripts/rendering/illustrated_furniture.gd":
	# The vessel painter already knows the lid geometry. Suppress only its pot.
	func stove_pan():
		pass

class Artist extends "res://scripts/rendering/illustrated_cafe.gd":
	var request = {}
	var pivot_px = Vector2.ZERO

	func _ready():
		set_process(false)
		origin = Vector2.ZERO
		use_screen_culling = false
		use_retained_car_geometry = false
		use_retained_geometry = false
		use_native_object_nodes = false
		use_cached_heads = false
		use_cached_moving_art = false
		furniture_art.cache_enabled = false

	func _table_guest_direction(_table_id:int) -> Vector2:
		return Vector2(Dining.DIRECTIONS[request.turn])

	func _draw():
		if request.is_empty():return
		art_transform(pivot_px, 0, Vector2.ONE * request.scale)
		match request.asset:
			"effect:guest_world_bubble":
				bubble(Vector2.ZERO, request.symbol)
			"tool:order_pad":
				_action_prop(Vector2.ZERO,Vector2.ZERO,"taking_order",0.5,"none","notepad")
			"tool:broom","tool:mop":
				var axis = Vector2(request.axis[0],request.axis[1])
				var tool_pose = {"axis":axis,"shaft_top":Vector2.ZERO,"brush":Vector2.ZERO}
				_draw_floor_tools(Vector2.ZERO,tool_pose,"mopping" if request.asset=="tool:mop" else "brush","none")
			"utensil:dining_spoon":
				var spec = {"hand":Vector2.ZERO,"tip":Vector2(8,0),"presence":1.0,
					"loaded":request.bite>=0,"bite":maxi(request.bite,0),"use_near":true}
				DirectionalCharacter.DiningPose.draw(self,Vector2.ZERO,spec,"ffffff","ffffff")
			"effect:burner_flame":
				furniture_art.draw_stove_heat(self,Vector2.ZERO,request.turn,request.seconds)
			"effect:sink_foam","effect:sink_water_stream":
				var wash = preload("res://scripts/rendering/cafe_sink_wash_art.gd")
				var state = wash.geometry(request.turn,request.seconds,1)
				if request.slot=="foam":wash.draw_foam(self,state)
				else:wash.draw_water(self,{"water":true},state)
				for k in ["outlet","water_contact","center","scrub"]:
					request[k] = [state[k].x,state[k].y]
			"effect:floor_spill":
				var spill = {"floor_target":Vector2.ZERO,"spill_target":Vector2.ZERO,"floor_spill":true}
				spill.mess_shape = FloorMessArt.Geometry._build(spill,request.seed,1.0)
				FloorMessArt.draw(self,spill)
			"effect:juice_fill_stream":
				_station_payloads(1,"beverage",request.turn)
			_:
				if request.has("tree_id"):
					if request.shape=="oak":_tree(Vector2.ZERO,request.factor)
					else:Neighborhood.greenery.draw_tree(self,Vector2.ZERO,request.factor,request.shape)
				else:Neighborhood.greenery.draw_pocket(self,Vector2.ZERO,request.pocket)

var output: String
var metadata = {}
var occluded = []
var masks: FileAccess

func _initialize():
	run.call_deferred()

func requests(artist):
	var parts = {}
	for symbol in ["…","!","angry"]:
		parts["bubble-%d"%parts.size()] = {"asset":"effect:guest_world_bubble","symbol":symbol}
	parts["legacy-pad"] = {"asset":"tool:order_pad","slot":"legacy_not_tablet"}
	for bite in [-1,0,1,2,3]:
		parts["spoon-%d"%bite] = {"asset":"utensil:dining_spoon","bite":bite,"anchor":"hand","tip":[8,0],"grip":"white"}
	for i in 8:
		var axis = Vector2.RIGHT.rotated(i*TAU/8)
		for tool in ["broom","mop"]:
			parts["%s-%d"%[tool,i]] = {"asset":"tool:"+tool,"axis":[axis.x,axis.y],"anchor":"brush","shaft":false}
	for turn in 4:
		for op in ["water","foam"]:
			parts["%s-%d"%[op,turn]] = {"asset":"effect:sink_"+("water_stream" if op=="water" else "foam"),"turn":turn,"slot":op,"seconds":2.0}
		parts["flame-%d"%turn] = {"asset":"effect:burner_flame","turn":turn,"seconds":0.0,"slot":"before_pan"}
		if turn in [0,3]:
			parts["pour-%d"%turn] = {"asset":"effect:juice_fill_stream","turn":turn,"phase":0.5,"includes":"cup"}
	parts["spill"] = {"asset":"effect:floor_spill","seed":47}
	var variants = ["fan","shrub","fern","flowers"]
	for i in 4:
		parts[variants[i]] = {"asset":"scenery:planting_"+variants[i],"pocket":i}
	for tree in preload("res://scripts/world/exterior_environment.gd").TREES:
		parts[tree.id] = {"asset":"tree:"+tree.id,"tree_id":tree.id,"shape":tree.variant,
			"factor":tree.scale,"ground":[tree.ground.x,tree.ground.y],"occlusion":tree.occlusion}
	return parts

func save_part(key, item, image, pivot):
	var bounds = image.get_used_rect()
	var rect = bounds.grow(PAD)
	if not bounds.has_area() or not Rect2i(Vector2i.ZERO, image.get_size()).encloses(rect):
		printerr("Empty or clipped part ", key)
		return false
	var crop = image.get_region(rect)
	var file = key+".png"
	if crop.save_png(output.path_join(file)) != OK:return false
	var bytes = crop.get_data()
	var alpha = PackedByteArray()
	alpha.resize(rect.size.x * rect.size.y)
	for i in alpha.size():
		var at = 4*i
		var value = bytes[at+3]
		if maxi(bytes[at], maxi(bytes[at+1], bytes[at+2])) > value:
			printerr("Expected premultiplied pixels ", key, " ", i)
			return false
		alpha[i] = value
	var offset = Vector2(pivot) - Vector2(rect.position)
	var entry = item.duplicate()
	entry.merge({"file":file, "sha256":FileAccess.get_sha256(output.path_join(file)),
		"pivot":[offset.x, offset.y], "mask":[masks.get_position(), rect.size.x, rect.size.y]})
	metadata[key] = entry
	masks.store_buffer(alpha)
	return masks.get_error() == OK

func run():
	output = OS.get_environment("LEAF_PARTS_DIR")
	var revision = OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if DisplayServer.get_name() == "headless" or not output.is_absolute_path() or revision.length() != 40 or not revision.is_valid_hex_number():
		printerr("Use a graphics device, absolute LEAF_PARTS_DIR and full source revision.")
		quit(2)
		return
	if DirAccess.dir_exists_absolute(output) or DirAccess.make_dir_recursive_absolute(output) != OK:
		printerr("Provide a new export directory.")
		quit(2)
		return
	var stream = output.path_join("coverage.a8")
	masks = FileAccess.open(stream, FileAccess.WRITE)
	if not masks:
		quit(2)
		return
	var viewport = SubViewport.new()
	viewport.disable_3d = true
	viewport.transparent_bg = true
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(viewport)
	var station = Station.new()
	root.add_child(station)
	var artist = Artist.new()
	viewport.add_child(artist)
	var sprite = Sprite2D.new()
	sprite.centered = false
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	sprite.material = CanvasItemMaterial.new()
	sprite.material.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	viewport.add_child(sprite)
	var tasks = requests(artist)
	if tasks.is_empty():
		printerr("Invalid appearance demand")
		quit(1)
		return
	for key in tasks:
		var item = tasks[key]
		# Keep the full bus within a 4096 texture without splitting its outline.
		item.scale = 12 if item.asset == "vehicle:street_bus" else SCALE
		var area = Rect2(-20, -38, 40, 52)
		artist.game = null
		if item.has("tree_id"):
			area = Rect2(-95,-190,190,215)
		elif item.has("pocket"):
			area = Rect2(-50,-58,100,80)
		elif item.asset == "effect:floor_spill":
			area = Rect2(-60,-44,120,88)
			artist.game = station
		elif item.asset == "effect:juice_fill_stream":
			station.staff_states = [{"art_target_id":1,"art_action":"preparing_drink","art_guest_id":1,"job_token":1,"art_phase":item.phase}]
			artist.game = station
		elif item.has("turn"):
			area = Rect2(-42,-64,84,88)
		sprite.hide()
		artist.show()
		artist.request = item
		artist.pivot_px = -area.position * item.scale
		viewport.size = Vector2i(area.size * item.scale)
		artist.queue_redraw()
		viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var image = viewport.get_texture().get_image()
		if image == null or image.get_format() != Image.FORMAT_RGBA8:
			quit(1)
			return
		# Back-facing controls are omitted by the original painter and atlas.
		if item.get("part") == "stove_controls" and item.turn in [1, 2]:
			if image.get_used_rect().has_area():
				printerr("Unexpected back-facing control ", key)
				quit(1)
				return
			occluded.append(item.crop)
			continue
		if not save_part(key, item, image, artist.pivot_px):
			printerr("Export failed at ", key)
			quit(1)
			return
		# Reopen the actual PNG and check reconstruction at the source density.
		# Reuse the original viewport, including all pixels beyond the crop.
		var restored = Image.load_from_file(output.path_join(metadata[key].file))
		if restored == null:
			quit(1)
			return
		artist.hide()
		# Exact texel reconstruction for the large bus. Linear sampling on
		# this non-power-of-two crop needs separate presentation qualification.
		sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if item.asset == "vehicle:street_bus" else CanvasItem.TEXTURE_FILTER_LINEAR
		metadata[key].replay_filter = "nearest" if item.asset == "vehicle:street_bus" else "linear"
		sprite.texture = ImageTexture.create_from_image(restored)
		sprite.position = artist.pivot_px - Vector2(metadata[key].pivot[0], metadata[key].pivot[1])
		sprite.show()
		viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		var replay = viewport.get_texture().get_image()
		if replay.get_data() != image.get_data():
			printerr("Source-density replay mismatch at ", key)
			quit(1)
			return
	masks.close()
	var steam = []
	artist.furniture_art._prepare_stove_steam_meshes()
	for mesh in artist.furniture_art._stove_steam_meshes:
		var name = "steam-%d.res" % steam.size()
		var path = output.path_join(name)
		if ResourceSaver.save(mesh, path) != OK:
			quit(1)
			return
		steam.append({"asset":"effect:stove_steam", "file":name, "sha256":FileAccess.get_sha256(path)})
	var floors = {}
	for style in preload("res://scripts/core/cafe_model.gd").FLOOR_STYLES:
		var colors = preload("res://scripts/rendering/illustrated_ground.gd").floor_palette(style)
		floors["floor:"+style] = {"parity":[colors[0].to_html(), colors[1].to_html()],
			"line":preload("res://scripts/rendering/illustrated_ground.gd").floor_line(style).to_html()}
	var manifest = {"floors":floors, "revision":revision, "engine":Engine.get_version_info().string,
		"scale":SCALE, "gutter":PAD, "alpha":"premultiplied", "coverage_sha256":FileAccess.get_sha256(stream),
		"parts":metadata, "occluded":occluded, "steam":steam}
	var json = FileAccess.open(output.path_join("parts.json"), FileAccess.WRITE)
	if not json:
		quit(1)
		return
	json.store_string(JSON.stringify(manifest, "\t", true, true))
	json.close()
	print("SERVICE_PARTS ", metadata.size(), " sprites, ", steam.size(), " steam meshes")
	quit()
