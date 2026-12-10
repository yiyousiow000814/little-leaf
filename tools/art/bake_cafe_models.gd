extends SceneTree
## Offline only. Render editable café models into existing atlas cells.
const Furniture = preload("res://scripts/rendering/furniture_static_atlas.gd")
const Kitchen = preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const Dining = preload("res://scripts/gameplay/dining_placement.gd")
const PPU := 39.0 * sqrt(2.0)
const HEIGHT_UNIT := PPU * sqrt(0.75)
const LOCAL := 34.0 / 39.0
const CHAIR := 25.0 / 39.0
const WOOD := "ad754e"
const WOOD_DARK := "704a36"
const HONEY := "d09a66"
const CREAM := "dfcfaa"
const ENAMEL := "708c75"
const METAL := "aebdb3"
const BRASS := "be9351"
const INK := "4d554c"
const PARTS := ["table_body","chair_seat","chair_back","counter","stove_base","beverage_base",
	"beverage_machine","sink","bookshelf","lamp","plant","bench_back","bench_seat","rug","register","register_screen"]
const REGISTER_BOUNDS := Rect2(-43,-49,86,71)
const REGISTER_SCREEN_BOUNDS := Rect2(-18,-48,36,27)
var output: String
var viewport: SubViewport
var camera: Camera3D
var model: Node3D
var variant: Node3D
var materials: Dictionary = {}

func _initialize() -> void:
	_bake.call_deferred()

func _at(x: float, z: float, h: float) -> Vector3:
	return Vector3(x, h / HEIGHT_UNIT, z)

func _material(color: String) -> StandardMaterial3D:
	if not materials.has(color):
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(color)
		m.roughness = 0.74
		m.cull_mode = BaseMaterial3D.CULL_DISABLED
		materials[color] = m
	return materials[color]

func _piece(label: String, mesh: Mesh, at: Vector3, color: String) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = label
	node.mesh = mesh
	node.material_override = _material(color)
	model.add_child(node, true)
	node.owner = model
	node.position = at
	return node

func _axis(i: int, value: float) -> Vector3:
	var point := Vector3.ZERO
	point[i] = value
	return point

func _corner(mesh: SurfaceTool, outer: Vector3, inner: Vector3, bevel: float, point: Vector3) -> void:
	var center := point.clamp(-inner, inner)
	var normal := (point - center).normalized()
	mesh.set_normal(normal)
	mesh.add_vertex((center + bevel * normal).clamp(-outer, outer))

func _box(label: String, x: float, z: float, lo: float, hi: float, w: float,
		d: float, color: String, radius := .027) -> MeshInstance3D:
	var bounds := Vector3(w, (hi-lo)/HEIGHT_UNIT, d)
	var outer := bounds * .5
	var bevel := minf(radius, minf(outer.x,minf(outer.y,outer.z))*.94)
	var inner := outer - Vector3.ONE * bevel
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Six shared rounded surfaces, with two straight spans and a narrow bevel.
	for axis in 3:
		var j := (axis+1)%3
		var k := (axis+2)%3
		var span_u := [-outer[j], -outer[j]+bevel*.28, -inner[j], inner[j], outer[j]-bevel*.28, outer[j]]
		var span_v := [-outer[k], -outer[k]+bevel*.28, -inner[k], inner[k], outer[k]-bevel*.28, outer[k]]
		for face in [-1.0,1.0]:
			var side := _axis(axis, outer[axis]*face)
			for u in 5:
				for v in 5:
					var a := side + _axis(j,span_u[u]) + _axis(k,span_v[v])
					var b := side + _axis(j,span_u[u+1]) + _axis(k,span_v[v])
					var c := side + _axis(j,span_u[u+1]) + _axis(k,span_v[v+1])
					var d1 := side + _axis(j,span_u[u]) + _axis(k,span_v[v+1])
					for vertex in [a,b,c,a,c,d1] if face<0 else [a,c,b,a,d1,c]:
						_corner(mesh,outer,inner,bevel,vertex)
	return _piece(label,mesh.commit(),_at(x,z,(lo+hi)*.5),color)

func _oval(label: String, x: float, z: float, lo: float, hi: float, r: float,
		color: String, taper := 1.0, depth := 1.0) -> MeshInstance3D:
	var mesh := CylinderMesh.new()
	mesh.top_radius = r
	mesh.bottom_radius = r*taper
	mesh.height = (hi-lo)/HEIGHT_UNIT
	mesh.radial_segments = 56
	mesh.rings = 0
	var node := _piece(label,mesh,_at(x,z,(lo+hi)*.5),color)
	node.scale.z = depth
	return node

func _soft(label: String, x: float, z: float, h: float, w: float,
		d: float, tall: float, color: String, tilt := 0.0) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radial_segments = 32
	mesh.rings = 16
	var node := _piece(label,mesh,_at(x,z,h),color)
	node.scale = Vector3(w,tall/HEIGHT_UNIT,d)
	node.rotation.z = tilt
	return node

func _rod(label: String, p: Vector3, q: Vector3, radius: float,
		color: String, taper := 1.0) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius*taper
	mesh.height = p.distance_to(q)
	mesh.radial_segments = 22
	mesh.rings = 0
	var node := _piece(label,mesh,(p+q)*.5,color)
	node.quaternion = Quaternion(Vector3.UP,(q-p).normalized())

func _rim(label: String, center: Vector2, heights: Array, radii: Array, color: String) -> void:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in range(heights.size()-1):
		for j in 64:
			var p := Vector2.from_angle(j*TAU/64)
			var q := Vector2.from_angle((j+1)*TAU/64)
			var prev: Vector2 = radii[i]
			var next: Vector2 = radii[i+1]
			var a := _at(center.x+p.x*prev.x,center.y+p.y*prev.y,heights[i])
			var b := _at(center.x+q.x*prev.x,center.y+q.y*prev.y,heights[i])
			var c := _at(center.x+q.x*next.x,center.y+q.y*next.y,heights[i+1])
			var d := _at(center.x+p.x*next.x,center.y+p.y*next.y,heights[i+1])
			for vertex in [a,c,b,a,d,c]:
				mesh.add_vertex(vertex)
	mesh.generate_normals()
	_piece(label,mesh.commit(),Vector3.ZERO,color)

func _bent(label: String, p: Vector3, q: Vector3, r: Vector3, s: Vector3, radius: float, color: String, taper := 1.0) -> void:
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	for step in 18:
		for side in 12:
			for corner in [[step,side],[step+1,side],[step+1,side+1],[step,side],[step+1,side+1],[step,side+1]]:
				var t: float = corner[0]/18.0
				var u := 1.0-t
				var tangent := (u*u*(q-p)+2.0*u*t*(r-q)+t*t*(s-r)).normalized()
				var right := tangent.cross(Vector3.BACK).normalized()
				if right.length_squared()<.01:right = tangent.cross(Vector3.RIGHT).normalized()
				var up := right.cross(tangent)
				var angle: float = corner[1]*TAU/12.0
				var normal := cos(angle)*right + sin(angle)*up
				var center := u*u*u*p+3.0*u*u*t*q+3.0*u*t*t*r+t*t*t*s
				mesh.set_normal(normal)
				mesh.add_vertex(center+normal*radius*lerpf(taper,1.0,t))
	_piece(label,mesh.commit(),Vector3.ZERO,color)

func _table() -> void:
	# Preserve the dining surface height and four support contacts.
	var height: float = Dining.table_height(33)
	for x in [-.25,.25]:
		for z in [-.25,.25]:
			_bent("Cabriole_leg",_at(x*1.14,z*1.14,0),_at(x*.49,z*.49,9),_at(x*1.34,z*1.34,16),_at(x,z,24),.048,WOOD_DARK,.52)
			_oval("Foot_sabot",x*1.14,z*1.14,.1,1.55,.029,BRASS,.92)
	for sign_value in [-1.0,1.0]:
		_bent("Arched_stretcher",_at(-.19,sign_value*.19,7),_at(-.06,sign_value*.22,11),
			_at(.06,sign_value*.22,11),_at(.19,sign_value*.19,7),.019,WOOD,.72)
	_oval("Round_apron",0,0,height-6.2,height-2.4,.391,WOOD_DARK,.92,.89)
	_oval("Ogee_lower_edge",0,0,height-3.0,height-1.2,.444,WOOD,.955,.89)
	_oval("Roundover",0,0,height-1.55,height-.45,.455,HONEY,.984,.89)
	_oval("Breadboard_top",0,0,height-.55,height,.446,"bb8353",1.017,.89)
	_rim("Maple_inlay_band",Vector2.ZERO,[height+.019,height+.02],
		[Vector2(.403,.36),Vector2(.406,.362)],"d7a676")
	# Inlaid stave gaps stop before the roundover.
	for x in [-.22,-.07,.09,.24]:
		var limit := sqrt(.426*.426 - x*x)*.89
		_box("Inlaid_join",x,0,height+.01,height+.035,.0032,limit*2.0,WOOD)

func _chair(back: bool, bench := false) -> void:
	var s := CHAIR if not bench else LOCAL
	var width := .71 if not bench else .87
	var depth := .69 if not bench else .55
	var seat := 18.0 if not bench else 19.0
	if back:
		var rail := .28*s if not bench else .25*s
		var edge := width*s*.46
		_bent("Continuous_bentwood_hoop",_at(-edge,rail,seat-1),_at(-edge*1.6,rail+.025,42),
			_at(edge*1.6,rail+.025,42),_at(edge,rail,seat-1),.027,WOOD,.86)
		_bent("Inside_crest_inlay",_at(-edge*.91,rail-.01,27),_at(-edge*.66,rail+.018,36),
			_at(edge*.66,rail+.018,36),_at(edge*.91,rail-.01,27),.013,"d9a372",.88)
		for x in [-.17,.17]:
			_bent("Shaped_spindle",_at(x*s,rail,seat),_at(x*s*.50,rail-.024,23),
				_at(x*s*.68,rail+.054,28),_at(x*s,rail+.026,34),.013,HONEY,.80)
		return
	for x in [-.28,.28] if not bench else [-.34,.34]:
		for z in [-.28,.28] if not bench else [-.21,.21]:
			_rod("Tapered_leg",_at(x*s*1.10,z*s*1.10,0),_at(x*s,z*s,seat-2),.024,WOOD_DARK,.66)
	_box("Steam_bent_seat_frame",0,0,seat-4.4,seat-1,width*s,depth*s,WOOD,.045)
	_box("Corded_upholstery_edge",0,0,seat-2.2,seat-1.1,width*s*.90,depth*s*.89,"8e513f",.047)
	_soft("Tailored_velvet_cushion",0,-.006,seat-1.38,width*s*.88,depth*s*.87,2.84,"ab6c58")

func _cabinet(height: float, color := ENAMEL, top := CREAM, open_top := false) -> void:
	_box("Recessed_plinth",0,0,0,2.4,.89,.89,WOOD_DARK,.02)
	_box("Cabinet_carcass",0,0,2, 11.5 if open_top else height-2.0,.97,.97,color,.025)
	if open_top:
		for sign_value in [-1.0,1.0]:
			_box("Under_basin_end",sign_value*.433,0,11.3,height-1,.108,.97,color,.02)
			_box("Under_basin_rail",0,sign_value*.433,11.3,height-1,.97,.108,color,.02)
	for x in [-.235,.235]:
		_box("Raised_door_panel",x,.494,4,height-4,.412,.036,color,.014)
		_box("Shaker_inset",x,.514,6,height-6,.333,.014,"b7bc9a" if color==ENAMEL else "bf9566",.007)
		for seam in [-.109,-.055,0,.055,.109]:
			_box("Milled_panel_bead",x+seam,.523,6.2,height-6.2,.007,.006,color,.002)
		_rod("Brass_pull",_at(x-.048,.531,height-7),_at(x+.048,.531,height-7),.012,BRASS)
	if not open_top:
		_box("Rounded_counter_slab",0,0,height-2.3,height,.996,.996,top,.028)

func _range() -> void:
	_cabinet(20.0,"76958a",CREAM)
	_box("Enameled_hob",0,0,20,22,.976,.97,"e5e7d6",.024)
	_oval("Cast_iron_burner",0,0,22,22.7,.271,INK,.98)
	_oval("Bronze_burner_cap",0,0,22.75,23.1,.161,BRASS)
	for p in [Vector2(.215,0),Vector2(-.215,0),Vector2(0,-.215),Vector2(0,.215)]:
		_box("Pan_support",p.x,p.y,22.9,25,.104,.104,INK,.015)

func _dispenser() -> void:
	var x := .08*LOCAL
	var z := -.13*LOCAL
	_box("Porcelain_drink_base",x,z,20,26,.406,.324,ENAMEL,.043)
	_box("Amber_reservoir",x,z,26,44,.345,.277,"d8aa58",.048)
	_box("Reservoir_top_band",x,z,40.9,44.3,.364,.3,"efcf83",.035)
	_box("Cast_lid",x,z,44.0,46,.412,.331,"637d73",.045)
	_oval("Lid_vent",x,z,46,47,.055,BRASS)
	_rod("Brass_tap",_at(.17*LOCAL,.054*LOCAL,34),_at(.17*LOCAL,.235*LOCAL,34),.019,BRASS)
	_rod("Downward_nozzle",_at(.17*LOCAL,.235*LOCAL,34),_at(.17*LOCAL,.25*LOCAL,30.4),.017,BRASS)
	_rod("Tap_handle",_at(.17*LOCAL,.085*LOCAL,35),_at(.17*LOCAL,.085*LOCAL,39),.018,INK)
	_soft("Tap_grip",.17*LOCAL,.085*LOCAL,39,.043,.043,2.6,"9eb29c")

func _sink() -> void:
	_cabinet(20.0,ENAMEL,CREAM,true)
	var center := Kitchen.SINK_BASIN_CENTER*LOCAL
	var outer := Kitchen.SINK_BASIN_OUTER*LOCAL
	var inner := Kitchen.SINK_BASIN_INNER*LOCAL
	# Connect the cell perimeter to the elliptical rim. The original
	# opening, water/payload mask and dish support remain at their anchors.
	var slab := SurfaceTool.new()
	slab.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 128:
		var strip := []
		for i in [j,j+1]:
			var dir := Vector2.from_angle(i*TAU/128)
			var edge := center + dir*minf((.496-center.x*signf(dir.x))/maxf(absf(dir.x),.0001),(.496-center.y*signf(dir.y))/maxf(absf(dir.y),.0001))
			strip.append([_at(edge.x,edge.y,20.15),_at(center.x+dir.x*outer.x,center.y+dir.y*outer.y,20.15)])
		for point in [strip[0][0],strip[1][0],strip[0][1],strip[1][0],strip[1][1],strip[0][1]]:
			slab.set_normal(Vector3.UP)
			slab.add_vertex(point)
	_piece("Solid_draining_counter",slab.commit(),Vector3.ZERO,CREAM)
	_rim("Rolled_basin_rim",center,[20.2,21.15,21.2,20.6],[outer*1.05,outer,inner,inner*.99],METAL)
	_rim("Enamel_bowl",center,[12.5,15.0,20.8],[inner*.72,inner*.86,inner],"789b91")
	_oval("Basin_floor",center.x,center.y,12.4,12.65,inner.x*.74,"6c8b81",1,inner.y/inner.x)
	_oval("Drain",center.x,center.y,12.7,12.84,.042,INK)
	var tap := Kitchen.SINK_TAP_BACK*LOCAL
	var outlet := Kitchen.SINK_TAP_OUTLET_Z*LOCAL
	_oval("Tap_deck_plate",0,tap,20,21.2,.07,METAL)
	var previous := _at(0,tap,20.7)
	for i in 17:
		var t := i/16.0
		var next := _at(0,lerpf(tap,outlet,t),lerpf(22,Kitchen.height(Kitchen.SINK_TAP_OUTLET_HEIGHT),t)+sin(t*PI)*13.5)
		_rod("Gooseneck_fitting",previous,next,.019,BRASS)
		_soft("Gooseneck_join",next.x,next.z,next.y*HEIGHT_UNIT,.037,.037,1.8,BRASS)
		previous = next

func _shelf() -> void:
	_box("Dovetail_left",-.29,0,1,60,.068,.40,WOOD)
	_box("Dovetail_right",.29,0,1,60,.068,.40,WOOD)
	_box("Recessed_back",0,-.19,4,60,.571,.052,WOOD_DARK)
	_box("Crown",0,0,59,62,.67,.446,HONEY)
	for height in [5.0,29.0]:
		_box("Shelf_board",0,0,height-1,height+1,.65,.415,WOOD)
		var shades := ["e7c99a","8ca188","b77966","cabf93","9f9b78"]
		for i in 5:
			_box("Clothbound_book",-.222+i*.105,.066,height+1,height+15+i%3*2,.073,.193,shades[i],.009)
			_box("Gold_spine_banding",-.222+i*.105,.165,height+4,height+5,.064,.012,CREAM,.004)
	_oval("Bud_vase",-.12,-.04,62,69,.061,ENAMEL,.62)
	_rod("Dried_stem",_at(-.12,-.04,68),_at(-.14,-.035,73),.009,"7d855b")

func _lamp() -> void:
	_oval("Weighted_ceramic_base",0,0,0,2.1,.153,"7b9a8a",1.07)
	_oval("Foot_banding",0,0,1.7,3.2,.117,BRASS)
	_rod("Brass_stem",_at(0,0,2),_at(0,0,59),.022,BRASS)
	_oval("Linen_shade",0,0,53,70,.119,"f0dbab",1.79)
	for i in 12:
		var o := Vector2.from_angle(i*TAU/12)
		_rod("Stitched_shade_seam",_at(o.x*.214,o.y*.214,53),_at(o.x*.12,o.y*.12,70),.0048,"ceb289")
	_oval("Shade_binding",0,0,52.8,53.65,.216,"bd9b73",.99)
	_oval("Finial",0,0,70,72,.043,BRASS)

func _plant() -> void:
	_oval("Terracotta_pot",0,0,0,13,.134,"bf865f",.68)
	_oval("Terracotta_rim",0,0,12.8,16,.147,"db9c72",.96)
	_oval("Potting_soil",0,0,15.75,16.05,.126,"77624b")
	_rod("Main_stem",_at(0,0,16),_at(0,0,60),.019,"6c8b61")
	for i in 7:
		var angle := i*2.399
		var length := .18 - i*.012
		var o := Vector2.from_angle(angle)*length
		var h := 25.0 + i*5.7
		_rod("Leaf_stem",_at(0,0,h-2),_at(o.x,o.y,h+3),.009,"84a16b")
		var leaf := _soft("Broad_leaf",o.x,o.y,h+4,.248,.115,4.3,["799b70","9ab27f","6c966f"][i%3],.28)
		leaf.rotation.y = -angle

func _rug() -> void:
	_box("Bound_edge",0,0,.03,.72,.77,.61,"7c6b56",.006)
	_box("Woven_border",0,0,.70,.95,.739,.581,"bb8a67",.004)
	_box("Sage_weave",0,0,.94,1.01,.657,.495,"97a180",.002)
	for x in [-.19,0.0,.19]:
		for z in [-.11,.11]:
			for i in 4:
				var edge := Vector2.from_angle(TAU*i/4.0) * .024
				_oval("Embroidered_petals",x+edge.x,z+edge.y,1.007,1.04,.018,"e9d4ab")
			_oval("Embroidered_center",x,z,1.02,1.05,.014,"be8a5e")

func _register() -> void:
	_cabinet(26.0,"9e8967")
	_box("Cast_register_base",0,-.10*LOCAL,26,30,.43*LOCAL,.38*LOCAL,"78998e",.036)
	_box("Cashier_inlay",0,-.47*LOCAL,26,27,.22*LOCAL,.08*LOCAL,"b8c6a3",.016)
	_box("Customer_inlay",0,.48*LOCAL,26,28,.22*LOCAL,.12*LOCAL,"c8b287",.022)
	_oval("Cashier_contact",0,-.48*LOCAL,26.9,27.04,.026,BRASS,1,.52)
	_oval("Customer_contact",0,.51*LOCAL,28,28.23,.033,ENAMEL,1,.52)
	for x in [-.085,0.0,.085]:
		for z in [-.22,-.15]:
			_box("Porcelain_key",x*LOCAL,z*LOCAL,30,30.36,.045,.034,CREAM,.004)

func _register_screen() -> void:
	_box("Rounded_glass_terminal",0,.035*LOCAL,30,36,.34*LOCAL,.102*LOCAL,"668a7c",.025)
	_box("Beveled_bezel",0,-.020,31,35.3,.268*LOCAL,.021,"526d60",.009)
	_box("Customer_display",0,.080,31.4,34.65,.208*LOCAL,.018,"a9bab0",.008)
	_box("Cashier_display",0,-.035,31.55,34.84,.214*LOCAL,.018,"b2c698",.008)
	_box("Display_tick_a",-.026,-.047,33.26,33.59,.079,.003,"678a74",.001)
	_box("Display_tick_b",.056,-.047,32.17,32.48,.037,.003,"678a74",.001)

func _build(part: String) -> void:
	match part:
		"table_body": _table()
		"chair_seat": _chair(false)
		"chair_back": _chair(true)
		"bench_seat": _chair(false,true)
		"bench_back": _chair(true,true)
		"counter": _cabinet(20,"b48a61")
		"stove_base": _range()
		"beverage_base":
			_cabinet(20)
			_box("Drip_mat",.17*LOCAL,.26*LOCAL,20,21,.27*LOCAL,.22*LOCAL,METAL)
		"beverage_machine": _dispenser()
		"sink": _sink()
		"bookshelf": _shelf()
		"lamp": _lamp()
		"plant": _plant()
		"rug": _rug()
		"register": _register()
		"register_screen": _register_screen()

func _setup_stage() -> void:
	viewport = SubViewport.new()
	viewport.own_world_3d = true
	viewport.transparent_bg = true
	viewport.msaa_3d = Viewport.MSAA_4X
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(viewport)
	var environment := WorldEnvironment.new()
	environment.environment = Environment.new()
	environment.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.environment.ambient_light_color = Color("e5e8d9")
	environment.environment.ambient_light_energy = .66
	viewport.add_child(environment)
	var key := DirectionalLight3D.new()
	key.light_color = Color("ffe5bd")
	key.light_energy = .76
	key.rotation_degrees = Vector3(-55,35,0)
	viewport.add_child(key)
	var fill := DirectionalLight3D.new()
	fill.light_color = Color("deebf0")
	fill.light_energy = .22
	fill.rotation_degrees = Vector3(-21,-130,0)
	viewport.add_child(fill)
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	viewport.add_child(camera)
	var normal := Vector3(sqrt(.375),.5,sqrt(.375))
	camera.look_at_from_position(normal*8,Vector3.ZERO)
	camera.current = true

func _render(bounds: Rect2, rotation: int) -> Image:
	var size := Vector2i(bounds.size*Furniture.BAKE_SCALE)
	viewport.size = size
	camera.size = bounds.size.y / PPU
	var target := bounds.get_center()
	camera.h_offset = target.x / PPU
	camera.v_offset = -target.y / PPU
	var expected := -bounds.position*Furniture.BAKE_SCALE
	var projected := camera.unproject_position(Vector3.ZERO)
	if projected.distance_to(expected)>.05:
		push_error("Atlas anchor mismatch %s expected %s" % [projected,expected])
		return null
	variant.rotation.y = -rotation*PI*.5
	viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	await process_frame
	return viewport.get_texture().get_image()

func _bake() -> void:
	output = OS.get_environment("CAFE_BAKE_OUT")
	if output.is_empty() or not DirAccess.dir_exists_absolute(output):
		push_error("CAFE_BAKE_OUT must name an existing output directory.")
		quit(2)
		return
	var cells := {}
	var atlas := Furniture.new()
	for key in atlas.regions:
		var rect: Rect2 = atlas.regions[key]
		cells[key.replace("/","-")] = [int(rect.position.x),int(rect.position.y),int(rect.size.x),int(rect.size.y)]
	var layout := FileAccess.open(output.path_join("layout.json"),FileAccess.WRITE)
	if layout==null:
		quit(2)
		return
	layout.store_string(JSON.stringify(cells))
	layout.close()
	_setup_stage()
	for part in PARTS:
		model = Node3D.new()
		model.name = part.capitalize().replace(" ","")
		_build(part)
		var scene := PackedScene.new()
		var file := output.path_join(part+".scn")
		if scene.pack(model)!=OK or ResourceSaver.save(scene,file)!=OK:
			model.free()
			quit(2)
			return
		model.free()
		var saved := ResourceLoader.load(file,"PackedScene",ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
		variant = saved.instantiate()
		viewport.add_child(variant)
		var bounds := REGISTER_BOUNDS if part=="register" else (REGISTER_SCREEN_BOUNDS if part=="register_screen" else Furniture.bounds(part))
		var turns: Array = range(4) if part.begins_with("register") else Furniture.rotations_for(part)
		for rotation in turns:
			var sprite := await _render(bounds,rotation)
			if sprite==null or sprite.save_png(output.path_join("%s-%d.png" % [part,rotation]))!=OK:
				quit(2)
				return
		variant.free()
	print("Baked %d editable models into calibrated sprite cells." % PARTS.size())
	quit()
