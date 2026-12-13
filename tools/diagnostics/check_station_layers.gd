extends SceneTree
## Drive the live dispatch with a small synthetic clock and the exported pages.
const View = preload("res://scripts/rendering/asset_cafe.gd")
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const Baked = preload("res://scripts/rendering/cafe_prebaked_atlas.gd")

class Host extends Node:
	const Model = preload("res://scripts/core/cafe_model.gd")
	var model := CafeModel.new()
	var editing := false
	var paused := false
	var staff_states := []
	var service_guests := {}
	var floor_tasks := {"messes":{}}
	var dishwashing := {"dishes":{}}
	var animation_time := 0.0

func _initialize():
	_run.call_deferred()

func _run():
	var view := View.new()
	var host := Host.new()
	view.game = host
	var atlas = view.furniture_art.static_atlas
	assert(Baked.try_load(atlas,"furniture",atlas.size))
	var pack = FileAccess.open("res://traffic.bin",FileAccess.READ).get_var(false)
	view.frame_library = Frames.new()
	assert(view.frame_library.load_pack(pack,true))
	view._prepare_kitchen()
	assert(view.kitchen_ready)
	var stove := {"kind":"stove","id":11,"rot":0,"x":0,"z":0}
	var sink := {"kind":"sink","id":12,"rot":0,"x":1,"z":0}
	var beverage := {"kind":"beverage","id":13,"rot":0,"x":2,"z":0}
	host.model.items.clear()
	host.model.items.append_array([stove,sink,beverage])
	host.service_guests[1] = {"meal_station_id":11,"plate_owner":"kitchen","drink_owner":"beverage","drink_station_id":13,"guest":{"id":1},"token":1}
	var cook := {"job_kind":"cook","job_step":1,"station_id":11,"job_guest_id":1,"job_elapsed":1.0}
	var waiter := {"job_kind":"drink","job_token":1,"art_guest_id":1,"art_target_id":13,"art_action":"preparing_drink","art_phase":.3}
	host.staff_states = [cook,waiter]
	view._drawing_guest_rows = {}
	view.cooking_motion_strength = 1.0
	var base
	var prior_jet
	var prior_cup
	var prior_steam
	var prior_plate
	var builds := 0
	for i in 80:
		var turn := i/20
		cook.job_elapsed = 1.0+float(i)*.05
		waiter.art_phase = .2+.03*(i%20)
		view.canvas_stream.begin(view,true)
		view._drawing_sink_rows = {12:{"ids":[1,2],"drops":[],"washers":[],"wash":{"worker":{"job_dish_id":1},"seconds":.05+(i%20)*.2,"water":true}}}
		for entry in [stove,sink,beverage]:
			entry.rot = turn
			assert(view._frame_item({"type":"item","entry":entry}))
		assert(view._frame_item({"type":"beverage_foreground","entry":beverage}))
		view._finish_native_objects()
		var boiler = view.residents[["station",11,"base/stove_base"]]
		var heat = view.residents[["station",11,"heat"]].appearance[1]
		var cup = view.residents[["station",13,"cup/0"]].appearance[1]
		var steam = view.residents[["station",11,"vapor01"]].transform
		var plate = view.residents[["station",12,"plate2"]].transform
		assert(view.residents[["station",12,"dirty1"]].appearance[2].material != null)
		assert(view.residents[["station",11,"pot"]].visible and view.residents[["station",11,"lid"]].visible)
		if i == 0:base = boiler
		assert(boiler == base and boiler.appearance[1].texture == atlas.texture)
		if i % 20 == 0:
			prior_jet = heat
			prior_cup = cup
			prior_steam = steam
			prior_plate = plate
		if i % 20 == 10:
			assert(prior_jet != heat and prior_cup != cup)
			assert(prior_steam != steam and prior_plate != plate)
			builds = view.frame_builds
		if i % 20 == 11:assert(view.frame_builds == builds)
	host.service_guests[1].plate_owner = "station"
	host.service_guests[1].plate_target_id = 11
	host.staff_states.clear()
	view._drawing_stove_outputs = null
	view.canvas_stream.begin(view,true)
	assert(view._frame_item({"type":"item","entry":stove}))
	view._finish_native_objects()
	assert(view.residents[["station",11,"output"]].visible)
	assert(not view.residents[["station",11,"pot"]].visible)
	assert(not view.residents[["station",13,"cup/0"]].visible)
	assert(view.frame_fallbacks.is_empty() and view.frame_legacy.is_empty())
	view.free()
	host.free()
	print("STATION LAYERS PASS")
	quit()
