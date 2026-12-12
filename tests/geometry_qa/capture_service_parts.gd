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
	var editing = true
	var wall_detail = false

	func setup(state):
		staff_states = [{"job_kind":"take_payment", "station_id":1, "art_action":"taking_payment"}] if state == "paying" else []
		model.customers = [{"paid":true, "checkout_register_id":1, "phase":"leaving", "elapsed":0.0}] if state == "recent" else []

class ServiceSample extends Node:
	var editing = false
	var wall_detail = false
	var service_guests = {1:{"drink_owner":"beverage","drink_station_id":1,"guest":{"id":1},"token":1}}
	var floor_tasks = {"messes":{},"geometry":preload("res://scripts/rendering/cafe_floor_geometry.gd").new()}
	var staff_states = []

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

	func _draw_scene_part():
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

	func _draw():
		if request.is_empty():return
		art_transform(pivot_px, 0, Vector2.ONE * request.scale)
		if request.get("scene_part", false):
			_draw_scene_part()
			return
		var t = Tablet.new()
		t.enabled = true
		t.back = request.get("back", false)
		t.ordering = request.get("ordering", false)
		var dc = directional_character
		dc.a = self
		dc.origin = Vector2.ZERO
		dc.back = t.back
		if request.has("debris"):
			FloorMessArt._draw_dry_piece(self, {"kind":request.debris, "center":Vector2.ZERO,
				"angle":request.angle, "size":request.size_units}, 1.0)
			return
		if request.has("variant"):
			if request.slot == "table":
				item("table", Vector2.ZERO, request.turn, 0, request.variant)
			elif request.seat == "bench":
				furniture_art.draw_bench_part(self, Vector2.ZERO, request.turn, request.slot == "back")
			else:
				_chair(Vector2.ZERO, request.turn, request.slot == "back", Dining.style_for_variant(request.variant))
			return
		match request.asset:
			"vehicle:road_car":
				Neighborhood.draw_car(self, Vector2.ZERO, request.direction, request.color)
			"vehicle:street_bus":
				Neighborhood.draw_bus(self, Vector2.ZERO)
			"furniture:bin":
				if request.slot == "payload":_trash(Vector2.ZERO)
				else:_bin_body_legacy(Vector2.ZERO, 0)
			"effect:staff_ground_ring":
				art_transform(pivot_px, 0, Vector2.ONE * SCALE * request.radius)
				StaffGroundRing.paint(self)
			"apparel:torso_shirt":
				dc.draw_torso(request.species, request.shirt)
			"apparel:staff_apron":
				dc.draw_apparel(request.species, true)
			"apparel:shoe":
				dc.shoe(Vector2.ZERO, request.near, Vector2.RIGHT)
			"species:0", "species:1", "species:2":
				if request.get("slot","")=="guest_tail":
					dc.draw_apparel(request.species, false)
					return
				dc.blink = request.blink
				dc.chef_hat = request.toque
				dc.head(request.species, dc.FUR[request.species])
			"tool:dustpan":
				var pose = DirectionalCharacter.CleaningPose.carried_pan(Vector2.ZERO, t.back, 0.0, false)
				_dustpan(pose.pan, pose.hand, pose.axis, request.loaded)
			"apparel:tablet_case": t.draw_case(self, Vector2.ZERO)
			"apparel:tablet_strap": t.draw_strap(self, Vector2.ZERO)
			"tool:waiter_tablet":
				# Canonical grip. Apply the live solver's tablet_transform once.
				t.tablet_transform = Transform2D.IDENTITY
				t.draw_tablet(self, Vector2.ZERO)
			"furniture:beverage":
				furniture_art.draw_beverage_foreground(self, Vector2.ZERO, request.turn)
			"furniture:register":
				furniture_art.draw_item(self, "register", Vector2.ZERO, request.turn, 1)
			"container:stove_pan_lid":
				Lid.new().draw_stove_vessel(self, Vector2.ZERO, 0)
			"container:drinking_tumbler": _cup(Vector2.ZERO, request.filled, false)
			"container:serving_cover": _covered_plate(Vector2.ZERO)
			"container:service_plate": _plate(Vector2.ZERO, -1.0, request.dirty)
			"food:plated_meal": _plate(Vector2.ZERO, 1.0, false)
			"tool:cleaning_cloth":
				_action_prop(Vector2.ZERO, Vector2.ZERO, "wiping", 0.0, "none", "cloth")
			_:
				furniture_art.draw_static_part(self, request.part, Vector2.ZERO, request.turn)

var output: String
var metadata = {}
var occluded = []
var masks: FileAccess

func _initialize():
	run.call_deferred()

func scene_requests():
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
	for part in parts.values():part.scene_part = true
	return parts

func requests(artist):
	var selection = OS.get_environment("LEAF_PARTS_SET")
	if selection == "scene":return scene_requests()
	if selection not in ["", "appearance"]:return {}
	var parts = {}
	# #557 can supply the same appearance requests it recorded in service.
	var demand = OS.get_environment("LEAF_BAKE_REQUESTS")
	if not demand.is_empty():
		var rows = JSON.parse_string(demand)
		if not rows is Array:return {}
		for row in rows:
			if not row is Array or row.is_empty():return {}
			if selection.is_empty() and row[0] != "body":continue
			if row.size() != 4 or typeof(row[1]) not in [TYPE_FLOAT, TYPE_INT] or not row[2] is bool:return {}
			if row[1] != int(row[1]) or int(row[1]) not in [0, 1, 2]:return {}
			if row[0] == "wear":
				if not row[3] is bool:return {}
				var suffix = "%d-%s" % [int(row[1]), "back" if row[2] else "front"]
				if row[3]:
					parts["apron-"+suffix] = {"asset":"apparel:staff_apron", "back":row[2], "species":int(row[1])}
				elif row[2]:
					parts["tail-"+suffix] = {"asset":"species:"+str(int(row[1])), "slot":"guest_tail", "back":true, "species":int(row[1])}
				# The original front guest pass draws nothing.
				continue
			if row[0] != "body":return {}
			if not row[3] is String or row[3].length() != 6 or not Color.html_is_valid(row[3]) or not row[3].is_valid_hex_number():return {}
			var key = "shirt-%d-%s-%s" % [int(row[1]), "back" if row[2] else "front", row[3]]
			parts[key] = {"asset":"apparel:torso_shirt", "species":int(row[1]), "back":row[2], "shirt":row[3]}
	if selection == "appearance":return parts
	for back in [false, true]:
		var side = "back" if back else "front"
		# Preserve original species-dependent tail and ear occlusion.
		for species in 3:
			var suffix = "%d-%s" % [species, side]
			parts["apron-"+suffix] = {"asset":"apparel:staff_apron", "back":back, "species":species}
			for blink in ([false] if back else [false, true]):
				for toque in [false, true]:
					var key = "head-"+suffix+("-closed" if blink else "-open")+("-chef" if toque else "")
					parts[key] = {"asset":"species:"+str(species), "species":species, "back":back, "blink":blink, "toque":toque}
		var case_pass = "before_body" if back else "after_strap"
		parts["strap-"+side] = {"asset":"apparel:tablet_strap", "back":back, "slot":"after_apparel"}
		parts["tablet-"+side] = {"asset":"tool:waiter_tablet", "back":back, "ordering":true, "slot":"before_case", "anchor":"tablet_transform"}
		for ordering in [false, true]:
			var state = "empty" if ordering else "stowed"
			parts["case-"+side+"-"+state] = {"asset":"apparel:tablet_case", "back":back, "ordering":ordering, "slot":case_pass}
		for loaded in [false, true]:
			var pan = "pan-"+side+("-loaded" if loaded else "-empty")
			parts[pan] = {"asset":"tool:dustpan", "back":back, "loaded":loaded, "anchor":"travel_hand"}
	for turn in 4:
		var layout = Placement.layout(Vector2(Dining.DIRECTIONS[turn]))
		for product in Dining.PRODUCTS:
			var variant = Dining.variant_for_product(product)
			for slot in ["table", "seat", "back"]:
				var name = "%s-%d-%s" % [variant, turn, slot]
				var layer = {"asset":"dining:"+product, "turn":turn, "variant":variant,
					"slot":slot, "seat":Dining.VARIANTS[variant].seat}
				if slot == "table":
					for anchor in ["plate", "cup", "vase"]:
						layer[anchor] = [layout[anchor].x, layout[anchor].y]
				parts[name] = layer
		if turn in [1, 2]:
			parts["foreground-%d" % turn] = {"asset":"furniture:beverage", "turn":turn, "slot":"beverage_foreground"}
		for state in ["idle", "paying", "recent"]:
			parts["register-%d-%s" % [turn, state]] = {"asset":"furniture:register", "turn":turn, "state":state, "slot":"item"}
	parts["shoe-near"] = {"asset":"apparel:shoe", "near":true}
	parts["shoe-far"] = {"asset":"apparel:shoe", "near":false}
	parts["ring"] = {"asset":"effect:staff_ground_ring", "radius":40, "slot":"ground"}
	parts["lid"] = {"asset":"container:stove_pan_lid", "slot":"after_pan"}
	parts["cup-empty"] = {"asset":"container:drinking_tumbler", "filled":false, "anchor":"bottom"}
	parts["cup-filled"] = {"asset":"container:drinking_tumbler", "filled":true, "anchor":"bottom"}
	parts["meal"] = {"asset":"food:plated_meal"}
	parts["covered"] = {"asset":"container:serving_cover"}
	parts["plate"] = {"asset":"container:service_plate", "dirty":false}
	parts["dirty"] = {"asset":"container:service_plate", "dirty":true}
	parts["cloth"] = {"asset":"tool:cleaning_cloth", "anchor":"wiping_pose.hand"}
	for part in Atlas.PARTS:
		for turn in Atlas.rotations_for(part):
			var key = Atlas.key(part, turn)
			parts[key.replace("/", "-")] = {"asset":"atlas-part:"+part, "part":part, "turn":turn, "crop":key}
	parts["bin"] = {"asset":"furniture:bin", "slot":"item"}
	parts["bin-trash"] = {"asset":"furniture:bin", "slot":"payload", "offset":[0,-25]}
	# Local samples only. Rotating the screen image would rotate its height axis too.
	for kind in ["banana", "bag", "paper", "crumbs"]:
		parts["debris-"+kind] = {"asset":"debris:"+kind, "debris":kind, "angle":0.0, "size_units":1.0}
	for car in artist.road_traffic.cars:
		var key = "car-%d-%s" % [car.direction, car.color]
		parts[key] = {"asset":"vehicle:road_car", "direction":car.direction, "color":car.color}
	parts["bus"] = {"asset":"vehicle:street_bus"}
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
	var sample = ServiceSample.new()
	root.add_child(sample)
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
			artist.game = sample
		elif item.asset == "effect:juice_fill_stream":
			sample.staff_states = [{"art_target_id":1,"art_action":"preparing_drink","art_guest_id":1,"job_token":1,"art_phase":item.phase}]
			artist.game = sample
		elif item.get("scene_part", false) and item.has("turn"):
			area = Rect2(-42,-64,84,88)
		elif item.has("debris"):
			area = Rect2(-44, -40, 88, 72)
		elif item.has("variant"):
			area = Rect2(-42, -65, 84, 88)
		elif item.has("species"):
			area = Rect2(-28, -81, 56, 88)
		elif item.asset == "vehicle:road_car":
			area = Rect2(-80, -80, 160, 128)
		elif item.asset == "vehicle:street_bus":
			area = Rect2(-150, -140, 300, 220)
		elif item.asset == "furniture:beverage":
			area = Rect2(-35, -64, 70, 72)
		elif item.asset == "effect:staff_ground_ring":
			area = Rect2(-42, -42, 84, 84)
		elif item.asset == "container:stove_pan_lid":
			area = Rect2(-24, -48, 48, 56)
		elif item.has("part"):
			area = Atlas.bounds(item.part).grow(4)
		elif item.asset == "furniture:register":
			station.setup(item.state)
			artist.game = station
			item.visual = Checkout.register_visual_state(artist, 1)
			area = Rect2(-46, -52, 92, 78)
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
	var floors = {}
	if OS.get_environment("LEAF_PARTS_SET") != "appearance":
		artist.furniture_art._prepare_stove_steam_meshes()
		for mesh in artist.furniture_art._stove_steam_meshes:
			var name = "steam-%d.res" % steam.size()
			var path = output.path_join(name)
			if ResourceSaver.save(mesh, path) != OK:
				quit(1)
				return
			steam.append({"asset":"effect:stove_steam", "file":name, "sha256":FileAccess.get_sha256(path)})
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
