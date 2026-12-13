extends SceneTree
## Diagnostic only. Same imported bookshelf cells in both arms.
const Library = preload("res://scripts/rendering/asset_frames.gd")
const Static = preload("res://scripts/rendering/furniture_static_atlas.gd")
const Baked = preload("res://scripts/rendering/cafe_prebaked_atlas.gd")

class Host extends Node:
	var editing := false
	var wall_detail := false
	var model = CafeModel.new()
	var animation_time := 0.0
	func _floor_cell(_point):return Vector2i(0,0)

class Probe extends "res://scripts/rendering/asset_cafe.gd":
	var cpu := 0
	var pan := 0.0
	func _ready():
		set_process(false)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		furniture_art.cache_enabled = true
		furniture_art.expanded_parts_enabled = true
		persistent = true
		bundled = true
	func _draw():
		var start := Time.get_ticks_usec()
		canvas_stream.begin(self,true)
		if frame_library != null:_sync_frame_inventory()
		var entities := []
		for d in game.model.items:append_furniture_layers(entities,d,Vector2.ZERO)
		for index in painter_order(entities):
			var e: Dictionary = entities[index]
			var d: Dictionary = e.entry
			art_transform(Vector2(65 + 93*d.x + pan,110 + 113*d.z))
			if frame_library == null:
				_present_static_furniture("item",d,0,d.kind)
			else:
				assert(_frame_item(e))
		_finish_native_objects()
		cpu = Time.get_ticks_usec() - start

func _initialize():
	Engine.max_fps = 0
	_run.call_deferred()

func _run():
	var host := Host.new()
	var view := Probe.new()
	view.game = host
	host.model.items.clear()
	for i in 52:
		host.model.items.append({"id":i+1,"kind":"bookshelf","rot":i%4,"x":i%13,"z":i/13})
	var atlas = view.furniture_art.static_atlas
	assert(Baked.try_load(atlas,"furniture",atlas.size))
	var lib := Library.new()
	assert(lib.from_static(atlas,"bookshelf"))
	var mode := OS.get_cmdline_user_args()[0]
	if mode != "old":view.frame_library = lib
	root.add_child(host)
	root.add_child(view)
	var start := 0
	var frames := []
	var late := 0
	var cpu := []
	var visual := mode.begins_with("watch")
	if mode == "watch_old":view.frame_library = null
	for tick in (12 if visual else 650):
		if visual:
			view.pan = float(tick)*.25
			if tick == 4:
				host.model.items[0].rot = 1
				host.model._notify()
			if tick == 8:
				host.model.items.pop_front()
				host.model._notify()
		view.queue_redraw()
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		if visual:
			var image := root.get_texture().get_image()
			var digest := HashingContext.new()
			digest.start(HashingContext.HASH_SHA256)
			digest.update(image.get_data())
			print("HASH ",tick," ",digest.finish().hex_encode())
		elif tick >= 50:
			frames.append(now-start)
			if now-start > 14170:late += 1
			cpu.append(view.cpu)
		start = now
	if not visual:
		frames.sort()
		print("RESULT ",[(frames[299]+frames[300])*.5,frames[569],frames[593],late,float(cpu.reduce(func(a,b):return a+b))/cpu.size(),view.frame_builds,view.frame_binds,view.frame_sorts,view.get_child_count(),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED)])
	if mode == "new":assert(view.frame_binds==52 and view.frame_builds==52 and view.frame_sorts==1)
	view.free()
	host.free()
	quit()
