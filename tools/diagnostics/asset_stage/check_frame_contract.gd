extends SceneTree
## Data and ownership checks only. Never display proxy character art.
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const View = preload("res://scripts/rendering/asset_cafe.gd")
const Static = preload("res://scripts/rendering/furniture_static_atlas.gd")
const Baked = preload("res://scripts/rendering/cafe_prebaked_atlas.gd")

class Host extends Node:
	var model = CafeModel.new()
	var editing := true
	var wall_detail := false
	var service_guests := {}
	var staff_states := []
	var animation_time := 0.0
	var dishwashing := {"dishes":{}}
	var illustration
	func _floor_cell(_at):return Vector2i.ZERO

class Lot extends RefCounted:
	const MAX_WIDTH = 3
	const MAX_DEPTH = 2
	var revision := 0
	var style := "warm_oak"
	func is_floor_owned(pos):return pos.x != 2
	func floor_style_at(pos):return style if pos.y == 0 else ""

func _check_floor():
	var lot := Lot.new()
	var ground := View.PaletteFloor.new()
	ground.prepare(lot)
	var page = ground.cell.texture
	var surface = ground.surface
	assert(ground.floor_cells.size() == 2 and ground.floor_mesh == null)
	assert(ground.cell.alpha.get_pixel(2,0).a == 0 and ground.cell.alpha.get_pixel(0,1).a == 0)
	assert(ground.cell.alpha.get_pixel(0,0).is_equal_approx(Color("edd5ab")))
	lot.revision += 1
	ground.prepare(lot)
	assert(ground.cell.texture == page and ground.floor_rebuilds == 1)
	lot.style = "sage_tile"
	lot.revision += 1
	ground.prepare(lot)
	assert(ground.cell.texture != page and ground.surface == surface)
	assert(ground.cell.alpha.get_pixel(0,0).is_equal_approx(Color("cbd7ba")))
	lot.style = ""
	lot.revision += 1
	ground.prepare(lot)
	assert(ground.floor_cells.is_empty() and ground.floor_rebuilds == 3)

func _initialize():
	_checks.call_deferred()

func _check_prefix_picker(cell, opaque:Vector2, gap:Vector2):
	var picker = View.SpritePicker.new()
	var node = preload("res://scripts/rendering/cafe_native_draw_node.gd").new()
	root.add_child(node)
	node.paint_revision = 12
	node.painted_revision = 12
	var at = Transform2D(.25,Vector2(-2,2),0,Vector2(150,180))
	var args = [cell.texture,cell.bounds,cell.region,Color.WHITE,false,true]
	var images = {cell.texture:cell.alpha}
	node.set_meta(&"atlas_prefix",[node.draw_count,[[at,args]]])
	var world = node.get_global_transform_with_canvas()*at
	assert(picker._node_hit(node,world*opaque,1.0,images)==picker.HIT)
	assert(picker._node_hit(node,world*gap,1.0,images)==picker.CLEAR)
	assert(picker._node_hit(node,world*opaque,0.0,images)==picker.CLEAR)
	node.painted_revision -= 1
	assert(picker._node_hit(node,world*opaque,1.0,images)==picker.UNKNOWN)
	node.painted_revision += 1
	node.draw_count += 1
	assert(picker._node_hit(node,world*opaque,1.0,images)==picker.CLEAR)
	node.free()

func _checks():
	_check_floor()
	var atlas := Static.new()
	assert(Baked.try_load(atlas,"furniture",atlas.size))
	var lib := Frames.new()
	assert(lib.from_static(atlas,"bookshelf"))
	var view := View.new()
	var host := Host.new()
	view.game = host
	host.illustration = view
	view.frame_library = lib
	host.model.items.clear()
	var entry := {"kind":"bookshelf","x":0,"z":0,"id":21,"rot":0}
	host.model.items.append(entry)
	view._sync_frame_inventory()
	var cell = view.frame_inventory[21].idle[0].cell
	assert(cell.texture == atlas.texture and cell.bounds == atlas.bounds("bookshelf"))
	var opaque := Vector2.INF
	var gap := Vector2.INF
	for y in range(-79,15):
		for x in range(-25,25):
			var p := Vector2(x,y)
			if cell.covers(p):opaque = p
			else:gap = p
	assert(opaque.is_finite() and gap.is_finite())
	_check_prefix_picker(cell,opaque,gap)
	var center = view.iso(.5,.5)
	assert(view.frame_pick(center+opaque)==21)
	assert(view.frame_pick(center+gap)==-1)
	entry.rot = 2
	host.model._notify()
	view._sync_frame_inventory()
	assert(view.frame_inventory[21].idle[0].cell != cell)
	host.model.items.clear()
	host.model._notify()
	assert(view.frame_pick(center+opaque)==-1)
	# Use real decoded atlas bytes only to exercise the data path, outside
	# the scene tree. No rig, painted sprite, generated artwork or game save.
	var image = atlas.texture.get_image().get_region(Rect2i(cell.region))
	var region := Rect2(Vector2.ZERO,image.get_size())
	var spec := {"region":region,"pivot":Vector2(5,9),"pixels_per_unit":2.0,"anchors":{"reach":Vector2(7,5)}}
	var page := {"png":image.save_png_to_buffer(),"cells":{"a":spec,"b":spec}}
	var steps := []
	for id in ["a","b"]:
		steps.append({"duration":.5,"layers":[{"slot":"body","cell":id},{"slot":"coat","cell":id},{"slot":"paw","plane":"reach","attach":"reach","cell":id}]})
	var clip := {"clock":"progress","steps":steps}
	var direction := {"idle":clip,"eating/art_shirt=test":clip}
	var definition := {"id":"test","version":1,"footprint":Vector2i.ONE,"directions":[direction,direction,direction,direction]}
	var pack := {"format":1,"pages":[page],"assets":[definition]}
	var test := Frames.new()
	assert(test.load_pack(pack))
	assert(test.cells.a.texture==test.cells.b.texture and test.cells.a.anchors.reach==Vector2(1,-2))
	var seq = test.assets.test.directions[0].idle
	assert(seq.sample(.499)[0].cell == test.cells.a and seq.sample(.5)[1].cell == test.cells.b)
	assert(seq.sample(1.0)[2].cell == test.cells.b)
	var bad = definition.duplicate(true)
	bad.directions.pop_back()
	assert(not Frames.new().load_pack({"format":1,"pages":[page],"assets":[bad]}))
	spec.region.position.x = -1
	assert(not Frames.new().load_pack(pack))
	view.frame_library = test
	assert(view.character_appearance.register_species("test",2,Color.WHITE,Color.BLACK))
	var actor := {"id":12,"art_species":"test","art_shirt":"test"}
	var entity := {"entry":actor,"type":"guest","hide_reach":true}
	var pose := {"view_back":true,"mirror":-1.0,"seat_mix":0.0}
	view.character_appearance.apply_actor(actor,pose)
	view._art_transform = Transform2D(0,Vector2(-2,2),0,Vector2(150,100))
	var target := Vector2(7,8)
	for tick in 1200:
		target.x = 7 + tick % 9
		pose.mirror = -1.0 if tick % 2 else 1.0
		pose.view_back = tick % 4 >= 2
		view._art_transform = Transform2D(0,Vector2(2 * pose.mirror,2),0,Vector2(150,100))
		view.canvas_stream.begin(view,true)
		entity.hide_reach = true
		entity.reach_overlay = false
		var phase := float(tick % 4)*.25
		assert(view._frame_actor(entity,pose,"eating",false,false,"none",phase,target))
		assert(view.canvas_stream.cursor == 2)
		entity.hide_reach = false
		entity.reach_overlay = true
		assert(view._frame_actor(entity,pose,"eating",false,false,"none",phase,target))
		assert(view.canvas_stream.cursor == 3)
		var hand = view.residents[["guest",12,"paw"]]
		assert(hand.transform * Vector2(1,-2) == view._art_transform * target)
		assert(view.residents[["guest",12,"body"]].transform.determinant() > 0)
		view._finish_native_objects()
	assert(view.frame_builds == 3 and view.frame_binds == 1800 and view.cast.is_empty() and view.shoe_count==0)
	# An authored character does not need a compatibility species descriptor.
	var authored = pose.duplicate()
	authored.erase("appearance")
	view.canvas_stream.begin(view,true)
	entity.reach_overlay = false
	assert(view._frame_actor(entity,authored,"eating",false,false,"none",.5,target))
	assert(view.canvas_stream.cursor == 3)
	view._finish_native_objects()
	assert(not view._frame_actor(entity,pose,"washing",false,false,"none",.5,target))
	actor.art_hat = "missing"
	assert(not view._frame_actor(entity,pose,"eating",false,false,"none",.5,target))
	for tick in 62:
		view.canvas_stream.begin(view,true)
		view._finish_native_objects()
	view._release_absent()
	assert(view.residents.is_empty())
	host.editing = false
	var row := {"idle":seq.sample(0.0),"clips":{"cup":seq,"ready":seq,"dishes_1":seq,"washing_1":seq}}
	var stove := {"kind":"stove","id":11}
	var sink := {"kind":"sink","id":12}
	var beverage := {"kind":"beverage","id":13}
	host.service_guests[1] = {"plate_owner":"station","plate_target_id":11,"drink_owner":"station","drink_target_id":13}
	assert(view._station_layers(stove,row)[0].cell == test.cells.a)
	assert(view._station_layers(beverage,row)[0].cell == test.cells.b)
	host.dishwashing.dishes[1] = {"id":1,"sink_id":12}
	view._drawing_guest_rows = {}
	assert(view._station_layers(sink,row)[0].cell == test.cells.a)
	host.staff_states.append({"art_action":"washing","station_id":12,"role":"cleaner","job_kind":"wash","art_phase":.75})
	view._drawing_sink_rows = null
	assert(view._station_layers(sink,row)[0].cell == test.cells.b)
	host.staff_states.append({"art_action":"dropping_dishes","art_target_id":12})
	view._drawing_sink_rows = null
	assert(view._station_layers(sink,row).is_empty())
	row.clips.erase("ready")
	assert(view._station_layers(stove,row).is_empty())
	view.free()
	host.free()
	print("FRAME CONTRACT PASS")
	quit()
