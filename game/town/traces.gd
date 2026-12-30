extends RefCounted

# Tiny household details share geometry. The only transforms here are local to
# the house, so placement survives a change to the street plan.
const DIR = "res://town/traces/"
# #740 0f106335a. This bank predates the distinction between working
# objects and optional narrative illustrations. Only instantiate the former.
# Authored furniture, contents and facilities are handled by furnish.gd.
enum { ENTRY, LINEN, COOK, TRADE, HOME }
const USEFUL = {
	"A/cloak":ENTRY, "F/boots":ENTRY, "F/brooms":ENTRY, "F/canes":ENTRY, "F/pack":ENTRY,
	"F/rainboots":ENTRY, "F/shoes":ENTRY, "F/slippers":ENTRY, "F/tall":ENTRY,
	"M/floor_basin":ENTRY, "M/floor_boots":ENTRY, "M/floor_broom":ENTRY, "M/floor_brushes":ENTRY,
	"M/floor_coats":ENTRY, "M/floor_gloves":ENTRY, "M/floor_hooks":ENTRY, "M/floor_hose":ENTRY,
	"M/floor_low":ENTRY, "M/floor_nine":ENTRY, "M/floor_pump":ENTRY, "M/floor_seven":ENTRY,
	"M/floor_slippers":ENTRY, "M/floor_sticks":ENTRY, "M/floor_three":ENTRY,
	"M/floor_umbrella":ENTRY, "M/floor_wallboots":ENTRY, "M/seat_boots":ENTRY,
	"M/storage_boots":ENTRY, "N/bamboo":ENTRY, "N/brolly":ENTRY, "N/shoes":ENTRY, "N/shovel":ENTRY,
	"W/coats":ENTRY, "W/hooks":ENTRY, "Y/boots":ENTRY, "Y/parasols":ENTRY, "Y/raincoat":ENTRY,
	"Y/schoolbag":ENTRY, "Y/shoes":ENTRY, "Y/umbrellabin":ENTRY,
	"A/linen":LINEN, "A/uniform":LINEN, "J/sunday":LINEN, "M/floor_aprons":LINEN,
	"M/seat_blanket":LINEN, "M/seat_coat":LINEN, "M/wall_l_towels":LINEN, "N/cloth":LINEN,
	"N/cloth2":LINEN, "W/aprons":LINEN, "W/gloves":LINEN, "W/towels":LINEN, "X/towels":LINEN,
	"Y/apron":LINEN, "Y/cloth":LINEN, "Y/mittens":LINEN, "Y/mittens4":LINEN, "Y/uniform":LINEN,
	"Y/wet":LINEN,
	"A/covered":COOK, "A/paste":COOK, "A/steamer":COOK, "A/turned":COOK, "J/basket":COOK,
	"J/kettle":COOK, "M/paste":COOK, "M/wall_w_cups":COOK, "M/wall_w_knives":COOK,
	"M/wall_w_ladles":COOK, "M/wall_w_spoons":COOK, "N/knives":COOK, "N/ladle":COOK,
	"N/spice":COOK, "N/spoonset":COOK, "N/stack":COOK, "N/thermos":COOK, "N/thermos2":COOK,
	"N/tray":COOK, "R/Y/kettles":COOK, "T/flourpot":COOK, "T/jars_spice":COOK, "T/oldpot":COOK,
	"X/kettle":COOK, "Y/bamboo":COOK, "Y/borrowed":COOK, "Y/cupshelf":COOK, "Y/handles":COOK,
	"Y/ladle":COOK,
	"A/cans":TRADE, "A/gear":TRADE, "A/herbs":TRADE, "A/lanterns":TRADE, "A/molds":TRADE,
	"M/floor_logs":TRADE, "M/scissors":TRADE, "M/storage_candles":TRADE, "M/storage_cheese":TRADE,
	"M/storage_clock":TRADE, "M/storage_dyes":TRADE, "M/storage_fabric":TRADE,
	"M/storage_lunch":TRADE, "M/storage_mugs":TRADE, "M/storage_nuts":TRADE, "M/storage_oil":TRADE,
	"M/storage_onion":TRADE, "M/storage_pickles":TRADE, "M/storage_scales":TRADE,
	"M/storage_sweets":TRADE, "M/storage_wicker":TRADE, "M/wall_c_herbs":TRADE,
	"M/wall_w_brush":TRADE, "M/wall_w_irons":TRADE, "M/wall_w_pump":TRADE, "N/goggles":TRADE,
	"N/hookset":TRADE, "N/oilcan":TRADE, "N/scissors":TRADE, "R/Y/candy":TRADE, "R/Y/drug":TRADE,
	"R/Y/sugar":TRADE, "R/Y/vacuum":TRADE, "X/bento":TRADE, "X/till":TRADE, "X/tools":TRADE,
	"Y/anvil":TRADE, "Y/brooms":TRADE, "Y/brushes":TRADE, "Y/drugbox":TRADE, "Y/hammer":TRADE,
	"Y/hoe":TRADE, "Y/paddle":TRADE, "Y/scissors":TRADE, "Y/shovel":TRADE, "Y/thermometer":TRADE,
	"A/brasslamp":HOME, "J/phone":HOME, "J/serve":HOME, "M/floor_lantern":HOME,
	"M/wall_g_blackout":HOME, "M/wall_g_curtain":HOME, "R/Y/heaters":HOME, "R/Y/incubator":HOME,
	"W/clock":HOME, "Y/blind":HOME, "Y/catbed":HOME, "Y/cistern":HOME, "Y/cradle":HOME,
	"Y/cradle2":HOME, "Y/lantern":HOME, "Y/nightlight":HOME,
}

var bank: FileAccess
var spans: Dictionary
var plans: Dictionary
var mounts: Dictionary
var cache: Dictionary
var material: StandardMaterial3D
var area = ""

func _mesh(kind: String) -> ArrayMesh:
	if cache.has(kind):
		return cache[kind]
	var span = spans[kind]
	bank.seek(int(span[0]))
	var raw = bank.get_buffer(int(span[1])).decompress(int(span[2]), FileAccess.COMPRESSION_DEFLATE)
	var arrays = []
	arrays.resize(Mesh.ARRAY_MAX)
	var n = int(span[3])
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0,12*n).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = raw.slice(12*n,24*n).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(24*n).to_color_array()
	var part = ArrayMesh.new()
	part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	part.surface_set_material(0,material)
	cache[kind] = part
	return part

func _load_district(district: String):
	if bank == null:
		bank = FileAccess.open(DIR+"marks.bin", FileAccess.READ)
		if FileAccess.file_exists(DIR+"mounts.bin"):
			var weights := FileAccess.open(DIR+"mounts.bin", FileAccess.READ)
			var size := weights.get_32()
			var packed := weights.get_buffer(weights.get_length()-4)
			mounts = JSON.parse_string(packed.decompress(size,FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
		spans = JSON.parse_string(FileAccess.get_file_as_string(DIR+"marks.json"))
		material = StandardMaterial3D.new()
		material.vertex_color_use_as_albedo = true
		material.vertex_color_is_srgb = true
		material.roughness = .79
		material.cull_mode = BaseMaterial3D.CULL_DISABLED
	if area != district:
		plans = JSON.parse_string(FileAccess.get_file_as_string(DIR+district+".json"))
		# #740 cd169154f. The station twelve no longer instantiate the
		# optional story illustrations, including their moving grip marks.
		# Do this upstream of both paths, without editing the furnished rooms.
		if district == "leaf":
			for key in preload("res://terrain/rooms/decor/station.gd").STREET:
				plans.erase(key)
		area = district

func place(parent: Node3D, district: String, id: String):
	_load_district(district)
	var items: Array = plans.get(id, [])
	var shifts: Array = mounts.get(district,{}).get(id,[])
	for i in items.size():
		var row: Array = items[i]
		if district=="leaf" and preload("res://town/station_rooms.gd").in_shop(id,row[2],row[3]):continue
		# Keep the original index. Placement corrections refer to the raw rows.
		if not USEFUL.has(row[0]):
			continue
		var part = MeshInstance3D.new()
		part.mesh = _mesh(row[0])
		part.position = Vector3(row[1],row[2],row[3])
		part.rotation.y = row[4]
		for fix in shifts:
			if int(fix[0]) == i and fix[1] == row[0]:
				part.position += Vector3.UP*float(fix[3])-part.basis.z*float(fix[2])
				if fix.size() == 6:
					part.position += Vector3(fix[4],0.,fix[5])
				break
		preload("res://quality/access.gd").current().distance(part,"scenery",0.,16.)
		# Full-size additions need a contact shadow. Skip shadows for
		# thin pieces against the wall to avoid dark outlines.
		var extent: Vector3 = part.mesh.get_aabb().size
		if extent.y < .18 or minf(extent.x,extent.z) < .095:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(part)
