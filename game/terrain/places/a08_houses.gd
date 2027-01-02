extends Node3D
## A08: keep the supplier's complete scenes and their private material owner.
## Far-only instances use exactly the same author's far GLB and dress method.
# Full exact author source inventory (UID sidecars not runtime resources).
# This must not be preloaded: a partially absent package must retain the
# original owners rather than fail to parse the world scripts.
static var HouseDay:GDScript
const COMMON_FILES=[
	"res://maiqiu_houses/chimney_steam.tscn",
	"res://maiqiu_houses/day/anime_color.gdshaderinc",
	"res://maiqiu_houses/day/anime_color_room.gdshaderinc",
	"res://maiqiu_houses/day/clear.gdshader",
	"res://maiqiu_houses/day/coat_house.gdshaderinc",
	"res://maiqiu_houses/day/day.gd",
	"res://maiqiu_houses/day/leaf.gdshader",
	"res://maiqiu_houses/day/rail_shadow.gdshader",
	"res://maiqiu_houses/day/room.gdshader",
	"res://maiqiu_houses/day/steam.gdshader",
	"res://maiqiu_houses/day/surface.gdshader",
	"res://maiqiu_houses/day/sway.gdshader",
	"res://maiqiu_houses/day/颜色.gdshaderinc",
	"res://maiqiu_houses/house_day.gd",
	"res://maiqiu_houses/living.gd",
	"res://maiqiu_houses/swallows.gd",
]
const SOURCE_FILES={
	"11057":[
		"res://maiqiu_houses/house_11057/anvil.glb",
		"res://maiqiu_houses/house_11057/back_step.glb",
		"res://maiqiu_houses/house_11057/bench.glb",
		"res://maiqiu_houses/house_11057/collision.glb",
		"res://maiqiu_houses/house_11057/door_M1.glb",
		"res://maiqiu_houses/house_11057/door_M2.glb",
		"res://maiqiu_houses/house_11057/door_step.glb",
		"res://maiqiu_houses/house_11057/far.glb",
		"res://maiqiu_houses/house_11057/grindstone.glb",
		"res://maiqiu_houses/house_11057/house_11057.tscn",
		"res://maiqiu_houses/house_11057/house_body.glb",
		"res://maiqiu_houses/house_11057/house_roof.glb",
		"res://maiqiu_houses/house_11057/nut_blocks.glb",
		"res://maiqiu_houses/house_11057/old_plough.glb",
		"res://maiqiu_houses/house_11057/plough_shares.glb",
		"res://maiqiu_houses/house_11057/roof_shadow.glb",
		"res://maiqiu_houses/house_11057/tool_rack.glb",
		"res://maiqiu_houses/house_11057/wall_shadow.glb",
		"res://maiqiu_houses/house_11057/window_rooms.glb",
	],
	"11058":[
		"res://maiqiu_houses/house_11058/back_step.glb",
		"res://maiqiu_houses/house_11058/cold_frame.glb",
		"res://maiqiu_houses/house_11058/collision.glb",
		"res://maiqiu_houses/house_11058/door_M1.glb",
		"res://maiqiu_houses/house_11058/door_M1_down.glb",
		"res://maiqiu_houses/house_11058/door_M1_up.glb",
		"res://maiqiu_houses/house_11058/door_M2.glb",
		"res://maiqiu_houses/house_11058/door_step.glb",
		"res://maiqiu_houses/house_11058/far.glb",
		"res://maiqiu_houses/house_11058/front_steps.glb",
		"res://maiqiu_houses/house_11058/house_11058.tscn",
		"res://maiqiu_houses/house_11058/house_body.glb",
		"res://maiqiu_houses/house_11058/house_roof.glb",
		"res://maiqiu_houses/house_11058/pot_stand.glb",
		"res://maiqiu_houses/house_11058/roof_shadow.glb",
		"res://maiqiu_houses/house_11058/seed_rail.glb",
		"res://maiqiu_houses/house_11058/seed_sieves.glb",
		"res://maiqiu_houses/house_11058/stair_rail.glb",
		"res://maiqiu_houses/house_11058/wall_shadow.glb",
		"res://maiqiu_houses/house_11058/wall_vine.glb",
		"res://maiqiu_houses/house_11058/wheat_ring.glb",
		"res://maiqiu_houses/house_11058/window_rooms.glb",
	],
	"11059":[
		"res://maiqiu_houses/house_11059/back_step.glb",
		"res://maiqiu_houses/house_11059/bench.glb",
		"res://maiqiu_houses/house_11059/cart.glb",
		"res://maiqiu_houses/house_11059/collision.glb",
		"res://maiqiu_houses/house_11059/door_M1_down.glb",
		"res://maiqiu_houses/house_11059/door_M1_up.glb",
		"res://maiqiu_houses/house_11059/door_M2.glb",
		"res://maiqiu_houses/house_11059/door_M2_down.glb",
		"res://maiqiu_houses/house_11059/door_M2_up.glb",
		"res://maiqiu_houses/house_11059/door_lamp.glb",
		"res://maiqiu_houses/house_11059/egg_basket_1.glb",
		"res://maiqiu_houses/house_11059/egg_basket_2.glb",
		"res://maiqiu_houses/house_11059/far.glb",
		"res://maiqiu_houses/house_11059/front_steps.glb",
		"res://maiqiu_houses/house_11059/house_11059.tscn",
		"res://maiqiu_houses/house_11059/house_body.glb",
		"res://maiqiu_houses/house_11059/house_roof.glb",
		"res://maiqiu_houses/house_11059/pumpkins.glb",
		"res://maiqiu_houses/house_11059/rail_shadow.glb",
		"res://maiqiu_houses/house_11059/rain_barrel.glb",
		"res://maiqiu_houses/house_11059/roof_shadow.glb",
		"res://maiqiu_houses/house_11059/shop_sign.glb",
		"res://maiqiu_houses/house_11059/side_wall_left.glb",
		"res://maiqiu_houses/house_11059/side_wall_right.glb",
		"res://maiqiu_houses/house_11059/stair_rail.glb",
		"res://maiqiu_houses/house_11059/wall_shadow.glb",
		"res://maiqiu_houses/house_11059/wheat_sheaf.glb",
		"res://maiqiu_houses/house_11059/window_rooms.glb",
	],
	"11060":[
		"res://maiqiu_houses/house_11060/back_step.glb",
		"res://maiqiu_houses/house_11060/collision.glb",
		"res://maiqiu_houses/house_11060/door_M1.glb",
		"res://maiqiu_houses/house_11060/door_M1_down.glb",
		"res://maiqiu_houses/house_11060/door_M1_up.glb",
		"res://maiqiu_houses/house_11060/door_M2.glb",
		"res://maiqiu_houses/house_11060/door_lamp.glb",
		"res://maiqiu_houses/house_11060/door_step.glb",
		"res://maiqiu_houses/house_11060/far.glb",
		"res://maiqiu_houses/house_11060/front_steps.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_1.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_2.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_3.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_4.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_5.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_6.glb",
		"res://maiqiu_houses/house_11060/hang_yarn_7.glb",
		"res://maiqiu_houses/house_11060/house_11060.tscn",
		"res://maiqiu_houses/house_11060/house_body.glb",
		"res://maiqiu_houses/house_11060/house_roof.glb",
		"res://maiqiu_houses/house_11060/rail_shadow.glb",
		"res://maiqiu_houses/house_11060/rain_barrel.glb",
		"res://maiqiu_houses/house_11060/roof_shadow.glb",
		"res://maiqiu_houses/house_11060/spin_stool.glb",
		"res://maiqiu_houses/house_11060/spinning_wheel.glb",
		"res://maiqiu_houses/house_11060/stair_rail.glb",
		"res://maiqiu_houses/house_11060/wall_shadow.glb",
		"res://maiqiu_houses/house_11060/window_rooms.glb",
		"res://maiqiu_houses/house_11060/wool_basket.glb",
		"res://maiqiu_houses/house_11060/yarn_rack.glb",
	],
	"11061":[
		"res://maiqiu_houses/house_11061/back_step.glb",
		"res://maiqiu_houses/house_11061/bench.glb",
		"res://maiqiu_houses/house_11061/collision.glb",
		"res://maiqiu_houses/house_11061/door_M1.glb",
		"res://maiqiu_houses/house_11061/door_M1_down.glb",
		"res://maiqiu_houses/house_11061/door_M1_up.glb",
		"res://maiqiu_houses/house_11061/door_M2.glb",
		"res://maiqiu_houses/house_11061/door_lamp.glb",
		"res://maiqiu_houses/house_11061/door_step.glb",
		"res://maiqiu_houses/house_11061/egg_basket.glb",
		"res://maiqiu_houses/house_11061/far.glb",
		"res://maiqiu_houses/house_11061/feed_trough.glb",
		"res://maiqiu_houses/house_11061/hen_1.glb",
		"res://maiqiu_houses/house_11061/hen_2.glb",
		"res://maiqiu_houses/house_11061/hen_3.glb",
		"res://maiqiu_houses/house_11061/hen_4.glb",
		"res://maiqiu_houses/house_11061/hen_house.glb",
		"res://maiqiu_houses/house_11061/house_11061.tscn",
		"res://maiqiu_houses/house_11061/house_body.glb",
		"res://maiqiu_houses/house_11061/house_roof.glb",
		"res://maiqiu_houses/house_11061/peck_head_1.glb",
		"res://maiqiu_houses/house_11061/peck_head_2.glb",
		"res://maiqiu_houses/house_11061/peck_head_3.glb",
		"res://maiqiu_houses/house_11061/peck_head_4.glb",
		"res://maiqiu_houses/house_11061/roof_shadow.glb",
		"res://maiqiu_houses/house_11061/wall_shadow.glb",
		"res://maiqiu_houses/house_11061/wall_vine.glb",
		"res://maiqiu_houses/house_11061/window_rooms.glb",
	],
	"11062":[
		"res://maiqiu_houses/house_11062/back_step.glb",
		"res://maiqiu_houses/house_11062/collision.glb",
		"res://maiqiu_houses/house_11062/dog_ball.glb",
		"res://maiqiu_houses/house_11062/dog_house.glb",
		"res://maiqiu_houses/house_11062/dog_leash.glb",
		"res://maiqiu_houses/house_11062/door_M1_down.glb",
		"res://maiqiu_houses/house_11062/door_M1_up.glb",
		"res://maiqiu_houses/house_11062/door_M2.glb",
		"res://maiqiu_houses/house_11062/door_lamp.glb",
		"res://maiqiu_houses/house_11062/door_step.glb",
		"res://maiqiu_houses/house_11062/far.glb",
		"res://maiqiu_houses/house_11062/house_11062.tscn",
		"res://maiqiu_houses/house_11062/house_body.glb",
		"res://maiqiu_houses/house_11062/house_roof.glb",
		"res://maiqiu_houses/house_11062/nod_dog_head.glb",
		"res://maiqiu_houses/house_11062/roof_shadow.glb",
		"res://maiqiu_houses/house_11062/sitting_dog.glb",
		"res://maiqiu_houses/house_11062/two_bowls.glb",
		"res://maiqiu_houses/house_11062/wag_dog_tail.glb",
		"res://maiqiu_houses/house_11062/wall_shadow.glb",
		"res://maiqiu_houses/house_11062/window_rooms.glb",
	],
	"11063":[
		"res://maiqiu_houses/house_11063/back_step.glb",
		"res://maiqiu_houses/house_11063/collision.glb",
		"res://maiqiu_houses/house_11063/door_M1.glb",
		"res://maiqiu_houses/house_11063/door_M1_down.glb",
		"res://maiqiu_houses/house_11063/door_M1_up.glb",
		"res://maiqiu_houses/house_11063/door_M2.glb",
		"res://maiqiu_houses/house_11063/door_lamp.glb",
		"res://maiqiu_houses/house_11063/door_step.glb",
		"res://maiqiu_houses/house_11063/far.glb",
		"res://maiqiu_houses/house_11063/house_11063.tscn",
		"res://maiqiu_houses/house_11063/house_body.glb",
		"res://maiqiu_houses/house_11063/house_roof.glb",
		"res://maiqiu_houses/house_11063/iron_pot.glb",
		"res://maiqiu_houses/house_11063/roof_shadow.glb",
		"res://maiqiu_houses/house_11063/round_table.glb",
		"res://maiqiu_houses/house_11063/shop_sign.glb",
		"res://maiqiu_houses/house_11063/soup_bowl_1.glb",
		"res://maiqiu_houses/house_11063/soup_bowl_2.glb",
		"res://maiqiu_houses/house_11063/soup_bowl_3.glb",
		"res://maiqiu_houses/house_11063/spoon_jar.glb",
		"res://maiqiu_houses/house_11063/square_table.glb",
		"res://maiqiu_houses/house_11063/stool_1.glb",
		"res://maiqiu_houses/house_11063/stool_2.glb",
		"res://maiqiu_houses/house_11063/stool_3.glb",
		"res://maiqiu_houses/house_11063/stool_4.glb",
		"res://maiqiu_houses/house_11063/wall_shadow.glb",
		"res://maiqiu_houses/house_11063/window_rooms.glb",
		"res://maiqiu_houses/house_11063/wood_ladle.glb",
	],
	"11064":[
		"res://maiqiu_houses/house_11064/back_step.glb",
		"res://maiqiu_houses/house_11064/boots_broom.glb",
		"res://maiqiu_houses/house_11064/bread_peel.glb",
		"res://maiqiu_houses/house_11064/bread_table.glb",
		"res://maiqiu_houses/house_11064/collision.glb",
		"res://maiqiu_houses/house_11064/door_M1.glb",
		"res://maiqiu_houses/house_11064/door_M2.glb",
		"res://maiqiu_houses/house_11064/door_lamp.glb",
		"res://maiqiu_houses/house_11064/door_step.glb",
		"res://maiqiu_houses/house_11064/far.glb",
		"res://maiqiu_houses/house_11064/flour_sacks.glb",
		"res://maiqiu_houses/house_11064/flower_box_1.glb",
		"res://maiqiu_houses/house_11064/flower_box_2.glb",
		"res://maiqiu_houses/house_11064/house_11064.tscn",
		"res://maiqiu_houses/house_11064/house_body.glb",
		"res://maiqiu_houses/house_11064/house_roof.glb",
		"res://maiqiu_houses/house_11064/roof_shadow.glb",
		"res://maiqiu_houses/house_11064/wall_shadow.glb",
		"res://maiqiu_houses/house_11064/window_rooms.glb",
	],
	"11065":[
		"res://maiqiu_houses/house_11065/back_step.glb",
		"res://maiqiu_houses/house_11065/collision.glb",
		"res://maiqiu_houses/house_11065/door_M1.glb",
		"res://maiqiu_houses/house_11065/door_M1_down.glb",
		"res://maiqiu_houses/house_11065/door_M1_up.glb",
		"res://maiqiu_houses/house_11065/door_M2.glb",
		"res://maiqiu_houses/house_11065/door_step.glb",
		"res://maiqiu_houses/house_11065/far.glb",
		"res://maiqiu_houses/house_11065/flag_holder.glb",
		"res://maiqiu_houses/house_11065/flower_box.glb",
		"res://maiqiu_houses/house_11065/house_11065.tscn",
		"res://maiqiu_houses/house_11065/house_body.glb",
		"res://maiqiu_houses/house_11065/house_roof.glb",
		"res://maiqiu_houses/house_11065/low_step.glb",
		"res://maiqiu_houses/house_11065/old_signal.glb",
		"res://maiqiu_houses/house_11065/rail_clock.glb",
		"res://maiqiu_houses/house_11065/rail_lantern.glb",
		"res://maiqiu_houses/house_11065/roof_shadow.glb",
		"res://maiqiu_houses/house_11065/signal_arm.glb",
		"res://maiqiu_houses/house_11065/sleeper_bench.glb",
		"res://maiqiu_houses/house_11065/step_b.glb",
		"res://maiqiu_houses/house_11065/step_c.glb",
		"res://maiqiu_houses/house_11065/wall_shadow.glb",
		"res://maiqiu_houses/house_11065/wave_flag.glb",
		"res://maiqiu_houses/house_11065/window_rooms.glb",
	],
	"11067":[
		"res://maiqiu_houses/house_11067/back_step.glb",
		"res://maiqiu_houses/house_11067/bench.glb",
		"res://maiqiu_houses/house_11067/collision.glb",
		"res://maiqiu_houses/house_11067/door_M1.glb",
		"res://maiqiu_houses/house_11067/door_M2.glb",
		"res://maiqiu_houses/house_11067/door_lamp.glb",
		"res://maiqiu_houses/house_11067/door_step.glb",
		"res://maiqiu_houses/house_11067/drying_rack.glb",
		"res://maiqiu_houses/house_11067/eave_nails.glb",
		"res://maiqiu_houses/house_11067/far.glb",
		"res://maiqiu_houses/house_11067/garlic_basket.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_1.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_2.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_4.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_6.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_7.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_8.glb",
		"res://maiqiu_houses/house_11067/garlic_braid_9.glb",
		"res://maiqiu_houses/house_11067/house_11067.tscn",
		"res://maiqiu_houses/house_11067/house_body.glb",
		"res://maiqiu_houses/house_11067/house_roof.glb",
		"res://maiqiu_houses/house_11067/onion_braid_10.glb",
		"res://maiqiu_houses/house_11067/onion_braid_3.glb",
		"res://maiqiu_houses/house_11067/onion_braid_5.glb",
		"res://maiqiu_houses/house_11067/onion_braid_7.glb",
		"res://maiqiu_houses/house_11067/onion_braid_8.glb",
		"res://maiqiu_houses/house_11067/onion_braid_9.glb",
		"res://maiqiu_houses/house_11067/rain_barrel.glb",
		"res://maiqiu_houses/house_11067/rain_chain.glb",
		"res://maiqiu_houses/house_11067/right_nails.glb",
		"res://maiqiu_houses/house_11067/roof_shadow.glb",
		"res://maiqiu_houses/house_11067/wall_shadow.glb",
		"res://maiqiu_houses/house_11067/window_rooms.glb",
	],
	"13607":[
		"res://maiqiu_houses/house_13607/back_step.glb",
		"res://maiqiu_houses/house_13607/bench.glb",
		"res://maiqiu_houses/house_13607/collision.glb",
		"res://maiqiu_houses/house_13607/door_M1.glb",
		"res://maiqiu_houses/house_13607/door_M1_down.glb",
		"res://maiqiu_houses/house_13607/door_M1_up.glb",
		"res://maiqiu_houses/house_13607/door_M2.glb",
		"res://maiqiu_houses/house_13607/door_lamp.glb",
		"res://maiqiu_houses/house_13607/door_step.glb",
		"res://maiqiu_houses/house_13607/far.glb",
		"res://maiqiu_houses/house_13607/flower_box.glb",
		"res://maiqiu_houses/house_13607/flyer_body.glb",
		"res://maiqiu_houses/house_13607/flyer_wing_l.glb",
		"res://maiqiu_houses/house_13607/flyer_wing_r.glb",
		"res://maiqiu_houses/house_13607/house_13607.tscn",
		"res://maiqiu_houses/house_13607/house_body.glb",
		"res://maiqiu_houses/house_13607/house_roof.glb",
		"res://maiqiu_houses/house_13607/mud_tray.glb",
		"res://maiqiu_houses/house_13607/nest_board.glb",
		"res://maiqiu_houses/house_13607/rain_barrel.glb",
		"res://maiqiu_houses/house_13607/roof_shadow.glb",
		"res://maiqiu_houses/house_13607/swallow_nest.glb",
		"res://maiqiu_houses/house_13607/vane_swallow.glb",
		"res://maiqiu_houses/house_13607/wall_shadow.glb",
		"res://maiqiu_houses/house_13607/wall_vine.glb",
		"res://maiqiu_houses/house_13607/weathervane_pole.glb",
		"res://maiqiu_houses/house_13607/window_rooms.glb",
		"res://maiqiu_houses/house_13607/window_wedge.glb",
	],
}

const PATH="res://maiqiu_houses/house_%s/"
const POSES={
	"11057":[Vector3(7450.71,71.00,8578.70),204.443],
	"11058":[Vector3(7417.10,72.10,8594.53),209.313],
	"11059":[Vector3(7405.74,71.70,8596.40),212.574],
	"11060":[Vector3(7397.07,71.30,8608.46),220.084],
	"11061":[Vector3(7383.45,70.20,8619.65),228.507],
	"11062":[Vector3(7372.59,70.10,8634.09),228.507],
	"11063":[Vector3(7359.19,67.60,8639.49),228.507],
	"11064":[Vector3(7350.44,67.60,8651.45),228.507],
	"11065":[Vector3(7316.42,68.90,8682.35),219.567],
	"11067":[Vector3(7458.61,71.30,8463.35),320.604],
	"13607":[Vector3(7643.64,69.40,8330.76),14.222],
}
# Never let a background geometry decoder initiate a source resource load.
# This dictionary is computed once on the main thread, before any legacy
# packet is queued, and remains immutable for the lifetime of the world.
static var _ready_ids:={}
static var _far_sources:={}
static var _preflight_done:=false
var active:={}
var near:={}
var pending:={}
var failed:={}
var light_dirty:=true
var last_light:=Vector4.INF
var last_aces:=true
var last_lamps:=-1.
var last_night:=false
var last_rain:=false

func _init():name="A08Houses"

static func _present(path:String)->bool:
	# Godot exported source includes may be ordinary files rather than
	# stand-alone Resources. GLB/scene/script imports must be loadable.
	return ResourceLoader.exists(path) or (path.ends_with(".gdshaderinc") and FileAccess.file_exists(path))

static func _seal_ready()->Dictionary:
	_ready_ids.make_read_only()
	_preflight_done=true
	return _ready_ids

static func ready_snapshot()->Dictionary:
	if _preflight_done:return _ready_ids
	assert(OS.get_thread_caller_id()==OS.get_main_thread_id())
	for path in COMMON_FILES:
		if not _present(path):return _seal_ready()
	HouseDay=load("res://maiqiu_houses/house_day.gd") as GDScript
	if not HouseDay or not HouseDay.can_instantiate():return _seal_ready()
	for id in POSES:
		var complete:=true
		for path in SOURCE_FILES[id]:
			if not _present(path):
				complete=false
				break
		if not complete:continue
		var directory:String=PATH%id
		var scene:String=directory+"house_"+str(id)+".tscn"
		var far:String=directory+"far.glb"
		if not ResourceLoader.exists(scene,"PackedScene") or not ResourceLoader.exists(far,"PackedScene"):
			continue
		for dependency in ResourceLoader.get_dependencies(scene):
			var dep:String=dependency.get_slice("::",dependency.get_slice_count("::")-1)
			if not dep.begins_with("res://") or not ResourceLoader.exists(dep):
				complete=false
				break
		if not complete:continue
		var source=load(far) as PackedScene
		if not source:continue
		_far_sources[id]=source
		_ready_ids[id]=true
	return _seal_ready()

static func owns(id)->bool:return ready_snapshot().has(str(id))

func _discard(node:Node3D):
	# Supplier sway materials are unique per instantiated mesh and registered
	# by instance ID in the supplier static material dictionary. Release
	# only those exact per-instance entries, never shared coat/room materials.
	for mesh in node.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var mat=mesh.get_surface_override_material(i)
			if mat==null:continue
			var key:="sway%d"%mat.get_instance_id()
			if HouseDay._made.get(key)==mat:HouseDay._made.erase(key)
	node.visible=false
	remove_child(node)
	node.free()

func _hold(id:String,reason:String):
	# An installed world has already retired old owner packets. Never
	# silently accept a failed near collider, or restore stock piecemeal.
	# Preserve the previous exact far/near node and notify the single owner.
	if failed.has(id):return
	failed[id]=true
	var message:="A08 #"+id+": "+reason
	push_error(message)
	var places=get_parent()
	var world=places.get_parent() if is_instance_valid(places) else null
	if is_instance_valid(world):
		var batch=world.get("mai_batch2")
		if is_instance_valid(batch) and batch.has_method("reject_entries"):
			batch.reject_entries(message)

func _place(id:String,node:Node3D):
	node.position=POSES[id][0]
	node.rotation_degrees.y=POSES[id][1]

func _swap(id:String,node:Node3D,full:bool):
	# Hide the prior representation before activating the replacement;
	# both complete the same main-thread call, never a rendered frame.
	if active.has(id):
		var old:Node3D=active[id]
		_discard(old)
	add_child(node)
	active[id]=node
	near[id]=full
	light_dirty=true

func _far(id:String)->bool:
	var source=_far_sources.get(id) as PackedScene
	if not source:
		_hold(id,"missing original far PackedScene")
		return false
	# Reuse the original script with empty near holders, not a reconstructed
	# facade or a copied shader. It assigns the authored far coat itself.
	var house=HouseDay.new()
	house.name="A08Far"+id
	house.world_position=POSES[id][0]
	house.world_rotation_y=POSES[id][1]
	_place(id,house)
	for label in ["Outside","window_rooms","roof_shadow","wall_shadow"]:
		var holder:=Node3D.new()
		holder.name=label
		house.add_child(holder)
	var far=source.instantiate()
	if not is_instance_valid(far):
		house.free()
		_hold(id,"original far PackedScene instantiate failed")
		return false
	far.name="far"
	house.add_child(far)
	_swap(id,house,false)
	# This is also the temporary visible fallback during a near request.
	# Only a full author scene owns a mutually exclusive 90m near range.
	for mesh in far.find_children("*","MeshInstance3D",true,false):
		mesh.visibility_range_begin=0.
		mesh.visibility_range_begin_margin=0.
	return true

func _full(id:String,source:PackedScene)->bool:
	if not source:
		_hold(id,"missing original complete PackedScene")
		return false
	var house=source.instantiate()
	if not is_instance_valid(house):
		_hold(id,"original complete house instantiate failed")
		return false
	if house.world_position.distance_to(POSES[id][0])>.001 or absf(house.world_rotation_y-POSES[id][1])>.001:
		house.free()
		_hold(id,"author world pose mismatch")
		return false
	_place(id,house)
	_swap(id,house,true)
	# The supplied physical collision layer is converted exactly as for
	# existing imported 11082/11090. Door positions and initial half-open
	# leaves stay authored; no door is opened until interiors are supplied.
	for body in house.find_children("*","CollisionObject3D",true,false):
		body.collision_layer=8
		body.collision_mask=0
	return true

func _release(id:String):
	if active.has(id):
		var old:Node3D=active[id]
		_discard(old)
		active.erase(id)
		near.erase(id)

func _request(id:String,distance:float):
	if failed.has(id):return
	var scene:=""+(PATH%id)+"house_"+id+".tscn"
	if not pending.has(id):
		var err=ResourceLoader.load_threaded_request(scene,"PackedScene",false)
		if err!=OK:
			if distance<=HouseDay.NEAR_END:_full(id,load(scene))
			else:_hold(id,"threaded original scene request rejected (%d)"%err)
			return
		pending[id]=scene
	var status=ResourceLoader.load_threaded_get_status(scene)
	if status==ResourceLoader.THREAD_LOAD_LOADED or (status==ResourceLoader.THREAD_LOAD_IN_PROGRESS and distance<=HouseDay.NEAR_END):
		# A cold spawn or teleport into the authored close range must have
		# its actual walkable collision now, not an empty proxy.
		var packed=ResourceLoader.load_threaded_get(scene) as PackedScene
		pending.erase(id)
		_full(id,packed)
	elif status==ResourceLoader.THREAD_LOAD_FAILED or status==ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		pending.erase(id)
		_hold(id,"threaded original complete house load failed (%d)"%status)

func follow_house(id:String,eye:Vector3,scenery_scale:float,horizon_scale:float,flight:float):
	if not ready_snapshot().has(id):return
	var delta:Vector3=eye-POSES[id][0]
	var distance=delta.length()
	var close=maxf(160.*scenery_scale,HouseDay.NEAR_END)
	var visible=distance<=1700.*horizon_scale or (flight>0. and Vector2(delta.x,delta.z).length()<flight)
	var wanted=visible and distance<=close+(45.*scenery_scale if near.get(id,false) else 0.)
	if not visible:
		_release(id)
	elif not active.has(id) and not failed.has(id):
		_far(id)
	elif not wanted and near.get(id,false):
		_far(id)
	if wanted and not near.get(id,false):_request(id,distance)
	elif pending.has(id):
		var scene:String=pending[id]
		var status=ResourceLoader.load_threaded_get_status(scene)
		if status==ResourceLoader.THREAD_LOAD_LOADED:
			ResourceLoader.load_threaded_get(scene)
			pending.erase(id)
		elif status==ResourceLoader.THREAD_LOAD_FAILED or status==ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			pending.erase(id)
			_hold(id,"pending original complete house load failed (%d)"%status)

func follow(eye:Vector3,world,scenery_scale:float,horizon_scale:float,flight:float):
	for id in ready_snapshot():follow_house(id,eye,scenery_scale,horizon_scale,flight)
	var sky=world.get("sky")
	if not is_instance_valid(sky) or active.is_empty():return
	var light:=Vector4(sky.env.tonemap_exposure,sky.wheat_night(),sky.dusk,sky.rain)
	var lamps:float=sky.wheat_lamps()
	var night:bool=sky.hour>=20. or sky.hour<5.
	var wet:bool=sky.rain>0.
	var aces:bool=sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES
	if light_dirty or light!=last_light or aces!=last_aces:
		last_light=light
		last_aces=aces
		HouseDay.set_light(light.x,aces,sky.wheat_fill(),sky.wheat_sun())
	if light_dirty or lamps!=last_lamps or night!=last_night or wet!=last_rain:
		last_lamps=lamps
		last_night=night
		last_rain=wet
		for id in active:
			if not near.get(id,false):continue
			var house=active[id]
			house.set_lamps(lamps)
			var living=house.get_node_or_null("Outside/living")
			if living:living.set_night(night)
			var alive=house.get_node_or_null("Outside/alive")
			if alive:alive.set_night(night or wet)
	light_dirty=false
