extends "res://terrain/stream_quality.gd"
## Outer railway and road tunnel shells. Coordinates are absolute metres.
const BASE := "res://terrain/tunnels/"
const ACTIVATE := 680.0
const KEEP := 820.0
var blocks: Array = []
var active := {}
var stone := ShaderMaterial.new()
var source: FileAccess
var maple:Node3D
var crossing:Node3D
var approaches:Dictionary
const RIVER:=Vector3(25020.,0.,7210.)

func river(eye:Vector3):
	var gap:=eye.distance_to(RIVER)
	var world=get_parent()
	var air:=flight_radius()
	if air>0. and Vector2(eye.x-RIVER.x,eye.z-RIVER.z).length()<air+125.:gap=0.
	if gap<maxf(1250.,1100.*horizon_scale) and not crossing:
		crossing=load("res://枫林隧道28/枫林隧道28.tscn").instantiate()
		crossing.position=RIVER
		add_child(crossing)
		preload("res://look/grove.gd").fallen_maples(crossing)
	elif gap>maxf(1410.,1260.*horizon_scale) and crossing:
		crossing.queue_free()
		crossing=null
	else:return
	if world.get("mats")==null:return
	world.mats[0].set_shader_parameter("maple_river",crossing!=null)
	for i in world.loaded:
		world.tiles[i].material_override.set_shader_parameter("maple_river",crossing!=null)

const LOOP := Vector3(4140.,0.,2860.)
var ring: Node3D
var ring_light := Vector4.INF

const EAST := Vector3(14750.,0.,6870.)
var dong: Node3D

func road_kit(eye: Vector3,scene:Node3D,site:Vector3,kit:String,prefix:String)->Node3D:
	var gap := Vector2(eye.x-site.x,eye.z-site.z).length()
	var reach := maxf(1580.,flight_radius()+210.)
	if gap<reach and not scene:
		scene=load("res://公路隧道/"+kit+"/隧道.tscn").instantiate()
		var cn:=SystemFont.new()
		cn.font_names=PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC","PingFang SC"])
		scene.set("名牌的字体",cn)
		# The kit aims its nameplates in global space during _ready.
		# Place the assembled scene only after those transforms are set.
		scene.position=Vector3.ZERO
		add_child(scene)
		scene.position=site
		scene.get_node("碰撞").collision_layer=8
		scene.get_node("碰撞").collision_mask=0
		# Road spans own their own collision. Join the gaps from the
		# spans to the supplied portal floor with the trimmed road faces.
		var deck:=ConcavePolygonShape3D.new()
		deck.backface_collision=true
		deck.set_faces(FileAccess.get_file_as_bytes(BASE+prefix+"_walk.bin").to_vector3_array())
		var shape:=CollisionShape3D.new()
		shape.shape=deck
		shape.position=-site
		scene.get_node("碰撞").add_child(shape)
		ring_light=Vector4.INF
	elif gap>reach+155. and scene:
		scene.queue_free()
		scene=null
	return scene

func road_tunnels(eye:Vector3):
	var old_ring:=ring
	var old_dong:=dong
	ring=road_kit(eye,ring,LOOP,"环林公路_2739","ring")
	dong=road_kit(eye,dong,EAST,"东望公路_140","dong")
	if ring==old_ring and dong==old_dong:return
	var world=get_parent()
	if world.get("mats")==null:return
	for i in world.loaded:
		var mat=world.tiles[i].material_override
		mat.set_shader_parameter("ring_road",ring!=null)
		mat.set_shader_parameter("dong_road",dong!=null)
	world.mats[0].set_shader_parameter("ring_road",ring!=null)
	world.mats[3].set_shader_parameter("dong_road",dong!=null)

var walkways = preload("res://terrain/tunnels/walk.gd").new()


func _ready() -> void:
	blocks = JSON.parse_string(FileAccess.get_file_as_string(BASE + "blocks.json"))
	# Last block is the former siding bore. Keep the upstream part
	# of the loop bore up to the supplied west section at x=24986.
	assert(blocks.size()==82 and blocks[81][3]>24984.)
	blocks.pop_back()
	var river_pages=FileAccess.open(BASE+"maple_bore.bin",FileAccess.READ)
	while river_pages.get_position()<river_pages.get_length():
		var page=river_pages.get_32()
		var size=river_pages.get_32()
		assert(size>0 and size%120==0)
		blocks[page][2]=size/40
		approaches[blocks[page][0]]=river_pages.get_buffer(river_pages.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	blocks[29][6]=24986.
	var loop_pages=FileAccess.open(BASE+"ring_shell.bin",FileAccess.READ)
	while loop_pages.get_position()<loop_pages.get_length():
		var page=loop_pages.get_32()
		var size=loop_pages.get_32()
		blocks[page][2]=size/40
		approaches[blocks[page][0]]=loop_pages.get_buffer(loop_pages.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	# B43 owns the entirety of both old tunnel pages, no other bore.
	assert(blocks[17][0]==1236840 and blocks[18][0]==1267534)
	blocks.remove_at(18)
	blocks.remove_at(17)
	source = FileAccess.open(BASE + "stone.bin", FileAccess.READ)
	assert(source != null)
	stone.shader = preload("res://terrain/tunnels/lining.gdshader")
	lighting.load_map(self)
	lighting.bind(stone)
	var rail=get_node_or_null("../rails")
	if rail:
		lighting.bind(rail.track)
		lighting.bind(rail.enclosed)
	var places=get_node_or_null("../places")
	if places:lighting.bind(places.bores.asphalt)
	var road=get_node_or_null("../paving")
	if road:lighting.bind(road.material)
	var bridges=get_node_or_null("../roadbridges")
	if bridges:lighting.bind(bridges.highway)
	_towers.call_deferred()

# The car towers stream beside the other world parts.
func _towers():
	var world:=get_parent()
	if world.get("streams")==null or world.has_node("parking"):return
	var towers:Node3D=load("res://terrain/parking/main.gd").new()
	towers.name="parking"
	world.add_child(towers)
	world.streams.append(towers)
	# A camera that never moves would not ask for it again.
	var camera=world.get("cam")
	if camera:towers.focus(camera.global_position)

var lighting=preload("res://terrain/tunnels/lamps.gd").new()

# The supplied hillsides wear the ground of the page they sit in, so their
# edge has no seam. Pages swap their material while streaming: follow them.
const GROUND_LIVE := ["clock_s","aerial","chart_active","lightdir","sun_share","world_tint","world_mist","world_density"]
var hill_pages := {}

func hillsides():
	var world=get_parent()
	if world.get("mats")==null or not (ring or dong):
		hill_pages.clear()
		return
	for entry in [[ring,LOOP],[dong,EAST]]:
		var kit:Node3D=entry[0]
		if not kit:continue
		var pages := {}
		for i in world.loaded:
			var tile:Node3D=world.tiles[i]
			if absf(tile.position.x+384.-entry[1].x)>1152. or absf(tile.position.z+384.-entry[1].z)>1152.:continue
			pages["%d_%d"%[roundi((tile.position.x-3.)/768.),roundi((tile.position.z-3.)/768.)]]=tile.material_override
		var seen=hill_pages.get(kit.get_instance_id(),{})
		if seen!=pages or kit.get("山坡材质").is_empty():
			hill_pages[kit.get_instance_id()]=pages
			kit.call("接地面",pages,world.mats[0])
		for mat:ShaderMaterial in kit.get("山坡材质"):
			for key in GROUND_LIVE:
				mat.set_shader_parameter(key,world.mats[0].get_shader_parameter(key))

func _process(_dt:float):
	hillsides()
	var sky=get_parent().get("sky")
	if sky and sky.has_method("wheat_night"):lighting.exposure(sky.wheat_night())
	if (ring or dong) and sky and sky.has_method("wheat_sun"):
		var sun:Vector3=sky.wheat_sun()*(1.-sky.wheat_night())
		var state:=Vector4(sky.hour,sky.rain,sky.dusk,sky.env.tonemap_exposure)
		if state!=ring_light:
			ring_light=state
			for kit in [ring,dong]:
				if not kit:continue
				kit.set("天光",Vector3.ONE.lerp(Vector3(.15,.22,.43),sky.wheat_night()))
				kit.set("太阳",sun)
				kit.set("曝光",state.w)


func _stream(eye: Vector3) -> void:
	if source == null:
		return
	river(eye)
	road_tunnels(eye)
	lighting.focus(eye)
	lighting.shields(self,eye)
	walkways.focus(self,eye)
	var hall_range:=eye.distance_to(Vector3(24820,17,7219))
	if hall_range<365. and not maple:
		maple=preload("res://terrain/tunnels/maple.gd").new()
		add_child(maple)
	elif hall_range>450. and maple:
		maple.queue_free()
		maple=null
	var keep_sq := pow(KEEP * horizon_scale, 2)
	var activate_sq := pow(ACTIVATE * horizon_scale, 2)
	for i in blocks.size():
		var b: Array = blocks[i]
		var foot := eye.clamp(Vector3(b[3], b[4], b[5]), Vector3(b[6], b[7], b[8]))
		var range_sq := eye.distance_squared_to(foot)
		if active.has(i):
			if range_sq > keep_sq:
				active[i].queue_free()
				active.erase(i)
		elif range_sq < activate_sq:
			active[i] = _instance(b)


func _instance(b: Array) -> MeshInstance3D:
	source.seek(int(b[0]))
	var n := int(b[2])
	var raw:PackedByteArray = approaches[b[0]] if approaches.has(b[0]) else source.get_buffer(int(b[1])).decompress(n * 40, FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size() == n * 40)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0, n * 12).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = raw.slice(n * 12, n * 24).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(n * 24).to_color_array()
	# The curved 1992 approach slopes away from the invert on its outside
	# edge. Lower the full-span buried slab, keeping the walls unchanged.
	if b[3]<23372. and b[6]>23372. and b[5]<6784. and b[8]>6784.:
		var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for j in range(0,n,3):
			var first=vertices[j]
			if first.y<71.4 or first.y>72.6 or abs(first.z-6782.)>9.:continue
			if maxf(abs(vertices[j+1].x-first.x),abs(vertices[j+2].x-first.x))<11.:continue
			for k in range(j,j+3):
				vertices[k].y-=.64*(1.-smoothstep(71.66,71.84,vertices[k].y))
		arrays[Mesh.ARRAY_VERTEX]=vertices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var shell := MeshInstance3D.new()
	shell.mesh = mesh
	shell.material_override = stone
	add_child(shell)
	if b[3]<22002. and b[6]>22002. and b[5]<12312. and b[8]>12312.:
		var info = JSON.parse_string(FileAccess.get_file_as_string(BASE+"apron.json"))
		var extra := []
		extra.resize(Mesh.ARRAY_MAX)
		extra[Mesh.ARRAY_VERTEX]=PackedFloat32Array(info[0]).to_byte_array().to_vector3_array()
		extra[Mesh.ARRAY_NORMAL]=PackedFloat32Array(info[1]).to_byte_array().to_vector3_array()
		extra[Mesh.ARRAY_COLOR]=PackedFloat32Array(info[2]).to_byte_array().to_color_array()
		var surface := MeshInstance3D.new()
		surface.mesh=ArrayMesh.new()
		surface.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,extra)
		surface.material_override=stone
		shell.add_child(surface)
		var road := []
		road.resize(Mesh.ARRAY_MAX)
		road[Mesh.ARRAY_VERTEX]=PackedFloat32Array(info[3]).to_byte_array().to_vector3_array()
		road[Mesh.ARRAY_TEX_UV]=PackedFloat32Array(info[4]).to_byte_array().to_vector2_array()
		var asphalt := MeshInstance3D.new()
		asphalt.mesh=ArrayMesh.new()
		asphalt.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,road)
		var paint := ShaderMaterial.new()
		paint.shader=preload("res://terrain/paving/stone.gdshader")
		lighting.bind(paint)
		shell.tree_exiting.connect(func():lighting.surfaces.erase(paint))
		asphalt.material_override=paint
		shell.add_child(asphalt)
	return shell
