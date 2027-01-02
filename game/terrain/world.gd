extends Node3D
# World reference: metres, east +X, north -Z, Y up. No gameplay autoload changes.
const STEP := 6
const CELLS := 128
const FPS := 30
const MATS = preload("res://terrain/land.gdshader")
const SKY = preload("res://terrain/air.gdshader")
const DATA = "res://terrain/archipelago.bin"
var cam := Camera3D.new()
var fields = []
var wilds
var grids = []
var close_grid: ArrayMesh
const TALUS=preload("res://terrain/talus.gd")
var stones=[]
var relief_groups := []
var mats = []
var tiles = []
var bounds = []
var meta
var seconds := 0.
var manual := false
var driver
var walk = preload("res://terrain/footpath.gd").new(self)
var last := Vector3.INF
var dem: Image
var rivers: Image
var rock_top: Image
var oasis_b20_canyon_edge_clear:=false
var kasa_snow=preload("res://terrain/places/kasa_snow.gd").new()
var which := 0

func chunk(f):
	var raw = f.get_32()
	var stored = f.get_32()
	var bytes = f.get_buffer(stored).decompress(raw, FileAccess.COMPRESSION_DEFLATE)
	assert(bytes.size()==raw)
	return bytes

func grid(step_size, cells=CELLS, skirts=true):
	var mesh=ArrayMesh.new()
	var verts=PackedVector3Array()
	var indices=PackedInt32Array()
	var n=roundi(cells/float(step_size))
	var stride=n+1
	for z in range(n+1):
		for x in range(n+1):
			verts.push_back(Vector3(x*step_size*STEP,0,z*step_size*STEP))
			if x<n and z<n:
				var a=z*stride+x
				indices.append_array(PackedInt32Array([a,a+1,a+stride,a+stride,a+1,a+stride+1]))
	# Fill differences between adjacent resolutions below the surface.
	for edge in range(4 if skirts else 0):
		var start=verts.size()
		for i in range(n+1):
			var k=[i,n*stride+i,i*stride,i*stride+n][edge]
			verts.push_back(verts[k]-Vector3.UP*(step_size*12.0+15.0))
			if i<n:
				var b=start+i
				var m=k+(1 if edge<2 else stride)
				indices.append_array(PackedInt32Array([k,b,m,m,b,b+1]))
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=verts
	arrays[Mesh.ARRAY_INDEX]=indices
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh

func create_piece(pos,mesh,mode,box,group=null):
	var node=MeshInstance3D.new()
	node.mesh=mesh
	node.position=pos
	node.custom_aabb=box
	node.material_override=mats[mode]
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if group:group.add_child(node)
	else:add_child(node)
	if connected and mode in [3,4,5]:relief_groups.append([node,box.get_center(),box.size*.5])
	return node

func load_valley(f,light):
	for path in ["res://terrain/creek.gdshader","res://terrain/scrub.gdshader"]:
		var mat=ShaderMaterial.new()
		mat.shader=load(path)
		mat.set_shader_parameter("canyon_light",light)
		mat.set_shader_parameter("pigment",fields[5])
		mats.append(mat)
	for layer in [4,5]:
		var data=[]
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX]=chunk(f).to_vector3_array()
		data[Mesh.ARRAY_INDEX]=chunk(f).to_int32_array()
		data[Mesh.ARRAY_TEX_UV]=chunk(f).to_vector2_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		create_piece(Vector3.ZERO,mesh,layer,mesh.get_aabb())
	for variant in f.get_32():
		var data=[]
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX]=chunk(f).to_vector3_array()
		var rgba=chunk(f)
		var colors=PackedColorArray()
		for i in range(0,rgba.size(),4):
			colors.append(Color8(rgba[i],rgba[i+1],rgba[i+2],rgba[i+3]))
		data[Mesh.ARRAY_COLOR]=colors
		data[Mesh.ARRAY_INDEX]=chunk(f).to_int32_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
		for cell in f.get_32():
			var pool=MultiMesh.new()
			pool.transform_format=MultiMesh.TRANSFORM_3D
			pool.use_custom_data=true
			pool.mesh=mesh
			var rows=chunk(f).to_float32_array()
			pool.instance_count=rows.size()>>4
			pool.buffer=rows
			var node=MultiMeshInstance3D.new()
			node.multimesh=pool
			node.material_override=mats[6]
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			get_node("/root/Quality").distance(node,"scenery",0.,1600.)
			add_child(node)
	assert(f.get_position()==f.get_length())
	f.close()

var relief97: ImageTexture
var water97: ImageTexture
var connected := false
var sky
var utilities
var graded := false
var streams := []
var mai_batch2: Node3D
var cover
var previous_view := {}

func _exit_tree():
	# No stale ready snapshot survives this world instance's exit. Its exact
	# source pair is a child and grass tasks join on their existing exit path.
	mai_batch2_page_modes.clear()
	if DisplayServer.get_name()!="headless":
		RenderingServer.global_shader_parameter_set("leaf_eye_base",Vector3.ZERO)
		RenderingServer.global_shader_parameter_set("leaf_eye_residual",Vector3.ZERO)
	if not previous_view.is_empty():
		get_node("/root/Quality").release(get_viewport())
		for key in previous_view:get_viewport().set(key,previous_view[key])
		previous_view.clear()
var pages := {}
var loaded := {}
var levels97: Image
var patches := {}
var patch_meshes := []
var horizon_scale := 1.
var apron_scale := 1.

# Do not draw an entire 768 m square of water through the dry hillside.
# Every selected block keeps the original six-metre vertices, including the
# shared last row. The extra pixel covers linear sampling along both banks.
func river_meshes(b, pos, box, mesh):
	var page=Node3D.new()
	add_child(page)
	relief_groups.append([page,pos+box.get_center(),box.size*.5])
	var map_rect=Rect2i(Vector2i.ZERO,levels97.get_size())
	for z in range(0,CELLS,32):
		for x in range(0,CELLS,32):
			var area=Rect2i(int(b[0])+x-1,int(b[1])+z-1,35,35).intersection(map_rect)
			if area.has_area() and levels97.get_region(area).get_data().has(255):
				create_piece(pos+Vector3(x*STEP,0,z*STEP),mesh,1,
					AABB(box.position,Vector3(192,box.size.y,192)),page)

# Collision always uses the full metre grid. Keep its exact diagonal around
# the player, but let the frustum cull the rest in independent 96 m pieces.
var bore_seams = preload("res://terrain/tunnels/seams.gd").new()

func patch_page(index:int, detailed:bool):
	var tile=tiles[index]
	if not detailed:
		if patches.has(index):
			for piece in patches[index]:
				piece.hide()
				piece.queue_free()
			patches.erase(index)
			tile.show()
		return
	if not patches.has(index):
		var parts=[]
		var box=tile.custom_aabb
		box.size=Vector3(96,box.size.y,96)
		for z in 8:
			for x in 8:
				var part=create_piece(tile.position+Vector3(x*96,0,z*96),patch_meshes[0],0,box)
				part.material_override=tile.material_override
				var bore = bore_seams.mesh(Vector2i(roundi(part.position.x),roundi(part.position.z)),patch_meshes[0])
				if bore:
					part.mesh=bore
					part.set_meta("bore",true)
				parts.append(part)
		patches[index]=parts
		tile.hide()
	for piece in patches[index]:
		if piece.has_meta("bore"):continue
		var d=Vector2(piece.position.x+48.-cam.position.x,piece.position.z+48.-cam.position.z).abs()
		var distance=(d-Vector2(48.,48.)).max(Vector2.ZERO).length()
		# Keep a complete 48 m refresh margin outside the detailed apron.
		# Each tier samples the same page including its terminal vertices.
		# The metre-grid height query remains independent of render stride.
		var tier=0 if distance<48.+104.*apron_scale else (1 if distance<48.+245.*apron_scale else 2)
		if compact_terrain:
			tier=0 if distance<56. else (1 if distance<100. else (2 if distance<234. else 3))
		if piece.mesh!=patch_meshes[tier]:piece.mesh=patch_meshes[tier]

var compact_terrain:=false

func terrain_quality(keys:Array):
	if not ("scenery" in keys or "horizon" in keys):return
	var q=get_node("/root/Quality")
	horizon_scale=q.reach("horizon",1.)
	apron_scale=q.reach("scenery",1.)
	compact_terrain=int(q.number("scenery","ground"))<2
	last=Vector3.INF
	if is_node_ready():update_lod(true)
const PAGES="res://terrain/atlas/"

func install_world():
	kasa_snow.install(mats[0])
	mats[1].set_shader_parameter("kasa_snow",mats[0].get_shader_parameter("kasa_snow"))
	var spec=JSON.parse_string(FileAccess.get_file_as_string(PAGES+"manifest.json"))
	meta.blob=spec.version
	for file in spec.pages:pages[file]=true
	var source=FileAccess.open(PAGES+"full.bin",FileAccess.READ)
	var masks={}
	for item in [["land",4668,2934,Image.FORMAT_RF],["lakes",4668,2934,Image.FORMAT_RF],
			["runoff",4668,2934,Image.FORMAT_RF],["inland",4668,2934,Image.FORMAT_R8],
			["dryland",9336,5868,Image.FORMAT_R8],["earth_tint",4668,2934,Image.FORMAT_RGB8],
			["ocean_tint",2334,1467,Image.FORMAT_RGB8]]:
		var img=Image.create_from_data(item[1],item[2],false,item[3],chunk(source))
		preload("res://terrain/power/dam/main.gd").water_grid(item[0],img)
		match item[0]:
			"land":
				dem=img
				relief97=ImageTexture.create_from_image(img)
				fields[0]=relief97
			"lakes":
				rivers=img
				water97=ImageTexture.create_from_image(img)
			"runoff":
				fields[1]=ImageTexture.create_from_image(img)
			"inland":
				levels97=img
				masks[item[0]]=ImageTexture.create_from_image(img)
			"earth_tint","ocean_tint":
				# Only these two layers carry colour. All terrain passes reuse
				# one fitted texture per layer, keeping survey data full size.
				masks[item[0]]=ImageTexture.create_from_image(get_node("/root/Quality").fit_texture(img))
			_:masks[item[0]]=ImageTexture.create_from_image(img)
	for i in 4:
		var material=mats[i]
		material.set_shader_parameter("connected",true)
		material.set_shader_parameter("ground",relief97)
		material.set_shader_parameter("runoff",fields[1])
		material.set_shader_parameter("receive_canopy",true)
		for key in masks:material.set_shader_parameter(key,masks[key])
	for b in meta.tiles:
		var region=Rect2i(int(b[0])-1,int(b[1])-1,131,131).intersection(Rect2i(0,0,4668,2934))
		b[4]=levels97.get_region(region).get_data().has(255)
	if graded:return
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-44,-63,0)
	sun.light_color=Color("fff2db")
	sun.light_energy=1.11
	# Keep finer shadow coverage on the near doorsills without reducing
	# the far terrain's shadow reach or adding another light.
	sun.directional_shadow_split_1=.055
	sun.directional_shadow_split_2=.167
	sun.directional_shadow_split_3=.405
	sun.shadow_normal_bias=.66
	sun.shadow_blur=1.35
	get_node("/root/Quality").sun(sun,152.)
	add_child(sun)

# Sparse, metre-sampled grass corrections under verified ground-floor boards.
var foundations := {}

func load_foundations():
	# Both layers store absolute offsets relative to the same 1 m tile.
	# Apply thresholds last, exactly as in the collision walk.
	foundations.clear()
	for path in ["rooms/soil","rooms/thresholds","rooms/crossing56","outland/grade","terraces/soil","rooms/sill_grade","places/station_grade","elder/soil","places/station_fill","places/oldcity_grade","places/star_ground","places/snow4626","places/platform_grade","places/platform_out_grade","places/halls_grade","tram/sills","depots/grade","places/steps_grade","places/park48_grade","places/yard48","places/kasa298_grade","places/luoyu_grade","places/qiaotou_grade","places/snowgate_grade","places/qiaotou_pads","places/luoyu_pads","places/wheat_pads","places/nanmai_pads","places/dukou_pads","places/huwei_pads","places/dongcha_pads","rooms/room_pads","tunnels/maple_grade","tunnels/ring_grade","tunnels/dong_grade"]:
		if not FileAccess.file_exists("res://terrain/"+path+".bin"):continue
		var grades=FileAccess.open("res://terrain/"+path+".bin",FileAccess.READ)
		while grades.get_position()<grades.get_length():
			var page=grades.get_buffer(16).get_string_from_ascii()
			if not foundations.has(page):
				foundations[page]=PackedByteArray()
			foundations[page].append_array(grades.get_buffer(grades.get_32()*8))

func connect_places():
	load_foundations()
	mai_batch2=preload("res://terrain/places/mai_batch2.gd").new()
	mai_batch2.name="MaiBatch2"
	add_child(mai_batch2)
	if not graded:
		var env=cam.environment
		env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color=Color("dbe7fb")
		env.ambient_light_energy=.68
		env.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	add_child(preload("res://town/grounding.gd").new())
	add_child(preload("res://terrain/places/sea_stop.gd").new())
	var oasis=preload("res://terrain/stations/oasis_world.gd").new()
	oasis.name="OasisStation"
	add_child(oasis)
	streams.append(oasis)
	var leaf_stop=preload("res://terrain/stations/finished.gd").new()
	leaf_stop.name="LeafStation"
	leaf_stop.here=Vector3(9333,65.1,7115)
	leaf_stop.file="res://terrain/stations/leaf/station.tscn"
	add_child(leaf_stop)
	streams.append(leaf_stop)
	var station=preload("res://town/station/stream.gd").new()
	station.name="station"
	add_child(station)
	streams.append(station)
	if preload("res://terrain/stations/trim.gd").enabled():
		var terminals=preload("res://terrain/stations/main.gd").new()
		terminals.name="StationSurvey"
		add_child(terminals)
		streams.append(terminals)
	var cherry=preload("res://terrain/sakura_stop/main.gd").new()
	cherry.name="SakuraStop"
	add_child(cherry)
	streams.append(cherry)
	for part in ["places","elder","forest97","meadows","trainbridges","roadbridges","rails","tram","boats","crossings","paving","tunnels","cape","cliffs","outland","depots","rooms","entries","terraces"]:
		var file="res://terrain/"+part+"/main.gd"
		if not ResourceLoader.exists(file):
			push_warning("Missing world part: "+file)
			continue
		var stream=load(file).new()
		stream.name=part
		if part=="crossings":stream.world_owns_lamps=graded
		add_child(stream)
		streams.append(stream)

	if ResourceLoader.exists("res://terrain/outland/ground.gd"):
		var landings=load("res://terrain/outland/ground.gd").new()
		landings.name="outland_ground"
		add_child(landings)
		if has_node("outland"):
			var outer=get_node("outland")
			outer.use_regional_homes()
			for key in outer.REGIONAL:landings.rows.erase(key)
		streams.append(landings)
	cover=preload("res://terrain/cover/ground.gd").new()
	add_child(cover)
	cover.setup(self)
	if has_node("crossings"):
		var props=preload("res://terrain/cover/props.gd").new()
		props.name="cover_props"
		add_child(props)
		streams.append(props)

# High flights see the graded terrain long after street details unload.
# Keep the elevation and town tint, never request distant grass masks.
var aerial_pages:Dictionary={}
var aerial_reach:=0.
var aerial_height:=0.
# Immutable exact Maiqiu survey data. The source-scene adapter preflights it
# before mounting either new ground scene; no other region can activate it.
var mai_batch2_terrain=preload("res://terrain/places/mai_batch2_terrain.gd").new()
var mai_batch2_page_modes := {}
const MaiBasement := preload("res://terrain/places/mai_basement_cut.gd")
const MaiBasementLand := preload("res://terrain/land_mai_basement.gdshader")
const LandMaterialTransfer := preload("res://terrain/places/b20_variants.gd")
var mai_basement = MaiBasement.new()
var mai_basement_page := -1
var mai_basement_visual:MeshInstance3D
var mai_basement_material:ShaderMaterial

# Exact author basement cut belongs only to the active source terrain page.
# Restore the original shader on the same page material before releasing the
# replacement node. Cover, old near patches and live sky updates share it.
func _release_mai_basement(index:int):
	if mai_basement_page!=index:return
	if is_instance_valid(mai_basement_material) and mai_basement_material.shader==MaiBasementLand:
		mai_basement_material.set_shader_parameter("mai_basement_cut",false)
		LandMaterialTransfer.retaining_material(mai_basement_material,MATS)
	if is_instance_valid(mai_basement_visual):
		mai_basement_visual.hide()
		mai_basement_visual.queue_free()
	mai_basement_visual=null
	mai_basement_material=null
	mai_basement_page=-1
	mai_basement.clear()

func _prepare_mai_basement(index:int,origin:Vector2i,material:ShaderMaterial,lift:Image):
	if origin!=MaiBasement.PAGE:return
	# Never replace the shared world bed, any water/other regional material,
	# or a receiver variant. refresh_page provides this page's private duplicate.
	if material in mats or material.shader!=MATS or tiles[index].material_override!=material:
		push_error("Maiqiu 11051 basement requires its original private page material; retain old ground")
		return
	if not mai_basement.configure(origin,dem,lift):
		push_error("Maiqiu 11051 basement exact terrain cap failed; retain old ground")
		return
	mai_basement_page=index
	mai_basement_material=material
	LandMaterialTransfer.retaining_material(material,MaiBasementLand)
	material.set_shader_parameter("mai_basement_quad",MaiBasement.quad_local())
	material.set_shader_parameter("mai_basement_cut",true)

# Follow the actual visible old terrain mesh, not a guessed camera tier.
# The cached clipped replacement contains only the authored polygon.
func _sync_mai_basement(index:int):
	if mai_basement_page!=index:return
	var stride:=0
	if patches.has(index):
		for part in patches[index]:
			if Vector2i(part.position.x,part.position.z)!=MaiBasement.PATCH:continue
			if part.has_meta("bore"):stride=1 # original bore mesh changes skirts only
			else:
				var tier:=patch_meshes.find(part.mesh)
				if tier>=0:stride=[1,2,4,8][tier]
			break
	else:
		var actual=tiles[index].mesh
		if actual==close_grid:stride=2
		else:
			var tier:=grids.find(actual)
			if tier>=0:stride=6*(1<<tier)
	var local_mesh:ArrayMesh=mai_basement.mesh(stride)
	if local_mesh==null or tiles[index].material_override!=mai_basement_material or mai_basement_material.shader!=MaiBasementLand:
		push_error("Maiqiu 11051 basement visible terrain LOD unknown; retain old ground")
		_release_mai_basement(index)
		return
	if not is_instance_valid(mai_basement_visual):
		mai_basement_visual=create_piece(Vector3(MaiBasement.ORIGIN.x,0.,MaiBasement.ORIGIN.y),local_mesh,0,local_mesh.get_aabb())
		mai_basement_visual.name="MaiqiuBasement11051"
		mai_basement_visual.material_override=mai_basement_material
	elif mai_basement_visual.mesh!=local_mesh:
		mai_basement_visual.mesh=local_mesh
		mai_basement_visual.custom_aabb=local_mesh.get_aabb()

func refresh_page(i,nearby,relief_only=false):
	var tile=tiles[i]
	var id="%d_%d.bin"%[roundi((tile.position.x-3.)/768.),roundi((tile.position.z-3.)/768.)]
	var origin=Vector2i(tile.position.x,tile.position.z)
	var mai_snapshot=mai_batch2_terrain.snapshot(origin) if pages.has(id) and is_instance_valid(mai_batch2) and mai_batch2.is_ready() else null
	var mai_rebind:bool=loaded.has(i) and mai_batch2_page_modes.get(i)!=mai_snapshot
	if loaded.has(i) and (aerial_pages.has(i)!=relief_only or mai_rebind):
		_release_mai_basement(i)
		cover.release(origin)
		tile.material_override=mats[0]
		loaded.erase(i)
		aerial_pages.erase(i)
		if mai_batch2_page_modes.erase(i) and is_instance_valid(mai_batch2):mai_batch2.note_ground_page(i,false)
	if not nearby or (not pages.has(id) and (relief_only or not cover.pages.has(id))):
		_release_mai_basement(i)
		aerial_pages.erase(i)
		if loaded.erase(i):
			tile.material_override=mats[0]
			cover.release(origin)
			if mai_batch2_page_modes.erase(i) and is_instance_valid(mai_batch2):mai_batch2.note_ground_page(i,false)
		return false
	if not loaded.has(i):
		var mat=mats[0].duplicate(false)
		var tint:Image
		var mai_grass_lift:Image
		if not pages.has(id):
			loaded[i]=null
			cover.bind(id,origin,mat,null,null)
			tile.material_override=mat
			return false
		var src=FileAccess.open(PAGES+id,FileAccess.READ)
		mat.set_shader_parameter("fine_page",true)
		var surveys:=PackedVector4Array()
		var area:=Rect2(Vector2(origin),Vector2(768,768)).grow(21.)
		for region:Rect2 in get_node("places").regions.values():
			if area.intersects(region):
				surveys.append(Vector4(region.position.x,region.position.y,region.end.x,region.end.y))
		assert(surveys.size()<=8)
		mat.set_shader_parameter("survey_count",mini(surveys.size(),8))
		surveys.resize(8)
		mat.set_shader_parameter("survey_bounds",surveys)
		mat.set_shader_parameter("corner",Vector2(tile.position.x,tile.position.z))
		for item in [["lift",Image.FORMAT_RF],["local_tint",Image.FORMAT_RGBA8],["tunnel_cut",Image.FORMAT_R8]]:
			var im=Image.create_from_data(769,769,false,item[1],chunk(src))
			if item[0]=="lift":
				if foundations.has(id):
					var values:PackedByteArray=foundations[id]
					for k in range(0,values.size(),8):
						var index=values.decode_u32(k)
						im.set_pixel(index%769,floori(index/769.),Color(values.decode_float(k+4),0,0))
				if id=="12_12.bin":preload("res://terrain/places/terminal91.gd").grade(self,origin,im)
				if id=="7_11.bin":preload("res://terrain/places/nanmai_shop.gd").grade(self,origin,im)
				preload("res://terrain/stations/trim.gd").grade(self,origin,im)
				preload("res://terrain/places/porch.gd").grade(self,origin,im)
				preload("res://terrain/places/cloud_ward.gd").grade(self,origin,im)
				preload("res://terrain/places/restaurant864.gd").grade(self,origin,im)
				preload("res://terrain/places/wheat_rear.gd").grade(self,origin,im)
				preload("res://terrain/places/ferry_yard.gd").grade(self,origin,im)
				preload("res://terrain/stations/oasis_world.gd").grade(self,origin,im)
				preload("res://terrain/sakura_stop/replace.gd").grade(self,origin,im)
				if mai_snapshot:
					# Keep the pre-cap lift for original grass seeds outside the
					# author's root-height samples; only the specified soil is cut.
					if not relief_only:mai_grass_lift=im.duplicate()
					var applied:int=mai_snapshot.apply_caps(origin,dem,im)
					if applied>0:
						mai_batch2_page_modes[i]=mai_snapshot
						mai_batch2.note_ground_page(i,true)
					else:
						mai_snapshot=null
						mai_grass_lift=null
				loaded[i]=im
			if item[0]=="tunnel_cut" and id=="5_3.bin":
				var mask=FileAccess.get_file_as_bytes("res://terrain/tunnels/ring_cut.bin")
				var clip=ImageTexture.create_from_image(Image.create_from_data(480,360,false,Image.FORMAT_R8,mask))
				mat.set_shader_parameter("ring_mask",clip)
				mat.set_shader_parameter("ring_road",mats[0].get_shader_parameter("ring_road"))
			if item[0]=="tunnel_cut" and id in ["18_8.bin","19_8.bin","18_9.bin","19_9.bin"]:
				var clip=mats[3].get_shader_parameter("dong_mask")
				if not clip:
					var mask=FileAccess.get_file_as_bytes("res://terrain/tunnels/dong_cut.bin")
					clip=ImageTexture.create_from_image(Image.create_from_data(960,320,false,Image.FORMAT_R8,mask))
					mats[3].set_shader_parameter("dong_mask",clip)
				mat.set_shader_parameter("dong_mask",clip)
				mat.set_shader_parameter("dong_road",mats[3].get_shader_parameter("dong_road"))
			if item[0]=="local_tint":
				# Shell stores paving indices in the RGB slots. Keep the biome
				# underneath its streets and the full authored elevation grid.
				var island:Rect2=get_node("places").regions.get("shell",Rect2())
				if island.has_area() and area.intersects(island):
					var mask=Rect2i(island.grow(20))
					mask.position-=origin
					im.fill_rect(mask.intersection(Rect2i(0,0,769,769)),Color.TRANSPARENT)
				tint=im
			mat.set_shader_parameter(item[0],ImageTexture.create_from_image(im))
		if relief_only:aerial_pages[i]=true
		else:
			cover.bind(id,origin,mat,mai_grass_lift if mai_grass_lift else loaded[i],tint,mai_snapshot)
			# Fine surveyed bed only, after its source height, color and
			# cover have been bound. Distant/other terrain is unaffected.
			if connected and sky and sky.world_lamps:sky.world_lamps.bind_b20_land(mat,Rect2(Vector2(origin),Vector2(768,768)))
		tile.material_override=mat
		if mai_snapshot and origin==MaiBasement.PAGE and mai_batch2_page_modes.has(i):
			_prepare_mai_basement(i,origin,mat,loaded[i])
		# Existing near pieces cache their material independently. Refresh only
		# those whose Maiqiu readiness changed, without replacing the meshes.
		if mai_rebind and patches.has(i):
			for piece in patches[i]:piece.material_override=mat
	return pages.has(id)

func _ready():
	if OS.get_cmdline_user_args().has("--coast"):itinerary=COAST
	if OS.get_cmdline_user_args().has("--valley"):itinerary=VALLEY
	if OS.get_cmdline_user_args().has("--canyon"):itinerary=CANYON
	if OS.get_cmdline_user_args().has("--rim"):itinerary=RIM
	if OS.get_cmdline_user_args().has("--wall"):itinerary=WALL
	if OS.get_cmdline_user_args().has("--detail"):itinerary=DETAIL
	if OS.get_cmdline_user_args().has("--survey"):
		itinerary=[TOUR[0],TOUR[2],DETAIL[0],DETAIL[1],DETAIL[2],DETAIL[3],THE_WOODS[0],TOUR[4],THE_WOODS[1],THE_WOODS[2],DETAIL[7],DETAIL[5],DETAIL[8],COAST[8],DETAIL[10],THE_WOODS[3],DETAIL[11],COAST[10],TOUR[-1]]
	var f=FileAccess.open(DATA,FileAccess.READ)
	meta=JSON.parse_string(chunk(f).get_string_from_utf8())
	for i in 5:
		var im=Image.create_from_data(int(meta.width),int(meta.rows),false,Image.FORMAT_RF if i<2 else Image.FORMAT_RGBA8,chunk(f))
		if i==0:dem=im
		if i==1:rivers=im
		fields.append(ImageTexture.create_from_image(im))
	f.close()
	var rng=RandomNumberGenerator.new()
	rng.seed=740
	var vals=PackedByteArray()
	vals.resize(512*512)
	for i in vals.size():vals[i]=rng.randi()&255
	var grain=Image.create_from_data(512,512,false,Image.FORMAT_L8,vals)
	grain.generate_mipmaps()
	fields.append(ImageTexture.create_from_image(grain))
	var raw=FileAccess.get_file_as_bytes("res://terrain/minerals.bin")
	assert(raw.size()==1024*1024*4)
	var relief=Image.create_from_data(1024,1024,false,Image.FORMAT_RGBA8,raw)
	relief.generate_mipmaps()
	var relief_map=ImageTexture.create_from_image(relief)
	var bank_bytes=FileAccess.get_file_as_bytes("res://terrain/banks.bin").decompress(
		2*dem.get_width()*dem.get_height(),FileAccess.COMPRESSION_DEFLATE)
	var bank_map=ImageTexture.create_from_image(Image.create_from_data(
		dem.get_width(),dem.get_height(),false,Image.FORMAT_RG8,bank_bytes))
	var gorge=FileAccess.open("res://terrain/canyon.bin",FileAccess.READ)
	var beds_raw:PackedByteArray=chunk(gorge)
	# Verify the two southern edge rows of the actual source atlas once,
	# while the CPU bytes are already in hand; no later GPU readback.
	oasis_b20_canyon_edge_clear=beds_raw.size()==1572*660*4
	if oasis_b20_canyon_edge_clear:
		for k in range(1572*658*4,1572*660*4,4):
			if beds_raw[k]!=0:oasis_b20_canyon_edge_clear=false;break
	var beds=ImageTexture.create_from_image(Image.create_from_data(1572,660,false,Image.FORMAT_RGBA8,beds_raw))
	beds_raw=PackedByteArray()
	var light=ImageTexture.create_from_image(Image.create_from_data(3584,1824,false,Image.FORMAT_RH,chunk(gorge)))
	var contact=ImageTexture.create_from_image(Image.create_from_data(1572,660,false,Image.FORMAT_R8,chunk(gorge)))
	rock_top=Image.create_from_data(1572,660,false,Image.FORMAT_RH,chunk(gorge))
	var rim=ImageTexture.create_from_image(Image.create_from_data(1572,660,false,Image.FORMAT_RGBA8,chunk(gorge)))
	var wash=FileAccess.open("res://terrain/valley.bin",FileAccess.READ)
	var valley=ImageTexture.create_from_image(Image.create_from_data(1572,660,false,Image.FORMAT_RGBA8,chunk(wash)))
	var roots=Image.create_from_data(4716,1980,false,Image.FORMAT_R8,chunk(wash))
	roots.generate_mipmaps()
	var contact_detail=ImageTexture.create_from_image(roots)
	for i in 5:
		var mat=ShaderMaterial.new()
		mat.set_shader_parameter("contact_detail",contact_detail)
		mat.set_shader_parameter("valley",valley)
		mat.shader=MATS
		mat.set_shader_parameter("canyon_map",beds)
		mat.set_shader_parameter("canyon_light",light)
		mat.set_shader_parameter("canyon_contact",contact)
		mat.set_shader_parameter("canyon_rim",rim)
		mat.set_shader_parameter("minerals",relief_map)
		mat.set_shader_parameter("banks",bank_map)
		mat.set_shader_parameter("layer",i)
		for j in 6:mat.set_shader_parameter(["ground","runoff","zones","shape_map","coast","pigment"][j],fields[j])
		mats.append(mat)
	connected=scene_file_path=="res://terrain/world.tscn" and not OS.get_cmdline_user_args().has("--legacy-terrain")
	graded=connected and not OS.get_cmdline_user_args().has("--legacy-look")
	if connected:install_world()
	elif scene_file_path=="res://terrain/world.tscn":
		wilds=preload("res://terrain/groves.gd").new()
		wilds.load_data(self)
	var strata=ArrayMesh.new()
	var buffers=[]
	buffers.resize(Mesh.ARRAY_MAX)
	buffers[Mesh.ARRAY_VERTEX]=chunk(gorge).to_vector3_array()
	buffers[Mesh.ARRAY_INDEX]=chunk(gorge).to_int32_array()
	mats[3].set_shader_parameter("wall_count",chunk(gorge).decode_u32(0))
	buffers[Mesh.ARRAY_NORMAL]=chunk(gorge).to_vector3_array()
	gorge.close()
	strata.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,buffers)
	create_piece(Vector3.ZERO,strata,3,strata.get_aabb())
	load_valley(wash,light)
	for s in [1,2,4,8,16]:grids.append(grid(s))
	close_grid=grid(1./3.)
	var water_patch
	if connected:
		water_patch=grid(1.,32,false)
		for stride in [1.,2.,4.,8.]:patch_meshes.append(grid(stride/STEP,16))
		terrain_quality(["scenery"])
		get_node("/root/Quality").changed.connect(terrain_quality)
	for b in meta.tiles:
		var pos=Vector3(b[0]*STEP+3.,0,b[1]*STEP+3.)
		var box=AABB(Vector3(0,b[2]-125,0),Vector3(768,b[3]-b[2]+142,768))
		var tile=create_piece(pos,grids[3],0,box)
		tiles.append(tile)
		bounds.append(pos+Vector3(384,(b[2]+b[3])*.5,384))
		if b[4]:
			# Narrow channels keep their original samples even with far terrain.
			if connected:river_meshes(b,pos,box,water_patch)
			else:create_piece(pos,grids[0],1,box)
	var rock=TALUS.stone()
	for spec in [[71,1.45,.39],[73,4.3,1.02],[77,11.5,3.26],[49,16.,10.2]]:
		if connected:break # Legacy talus was scattered without transport clearances.
		var pool=TALUS.new()
		pool.configure(mats[0],TALUS.ledge() if spec[2]>5. else rock,spec[0],spec[1],spec[2])
		add_child(pool)
		stones.append(pool)
	var sea=PlaneMesh.new()
	sea.size=Vector2(140000,140000)
	create_piece(Vector3(14004,0,8802),sea,2,sea.get_aabb().grow(1))
	if not graded:
		var env=Environment.new()
		env.background_mode=Environment.BG_SKY
		env.sky=Sky.new()
		var cloud=ShaderMaterial.new()
		cloud.shader=SKY
		cloud.set_shader_parameter("pigment",fields[5])
		env.sky.sky_material=cloud
		cam.environment=env
	add_child(cam)
	cam.current=true
	if connected:connect_places()
	if graded:
		sky=preload("res://terrain/worldlight.gd").new()
		add_child(sky)
		sky.install(self,get_node("places"))
		var night=preload("res://terrain/night/main.gd").new()
		night.name="night"
		add_child(night)
		night.setup(self)
		if has_node("outland"):get_node("outland").doors.schedule=sky
	if connected:
		utilities=preload("res://terrain/power/units.gd").new()
		utilities.name="utilities"
		add_child(utilities)
		utilities.setup(self)
		var display=preload("res://terrain/leafcar/street.gd").new()
		display.name="LeafCar"
		add_child(display)
		display.setup(self)
		driver=display.driver
		var mirror=preload("res://terrain/reflection/main.gd").new()
		mirror.name="WaterReflection"
		add_child(mirror)
		mirror.setup(self)
	cam.far=64000.
	cam.near=1.6
	var viewport := get_viewport()
	for key in ["use_taa","msaa_3d","scaling_3d_scale","scaling_3d_mode","anisotropic_filtering_level","mesh_lod_threshold","positional_shadow_atlas_size"]:
		previous_view[key]=viewport.get(key)
	get_node("/root/Quality").screen(viewport)
	if connected:preload("res://terrain/rooms/decor/park.gd").prepare_glass(self)
	print("Archipelago ", meta.blob," tiles ",tiles.size()," grid ",meta.width,"x",meta.rows)
	show_view(0.,true)
	var args=OS.get_cmdline_user_args()
	if args.has("--walk") and connected:
		var point := Vector3(4270.3,9.38,11785.24)
		cam.look_at_from_position(point,Vector3(4263.886,9.29,11784.418))
		if args.has("--sakura-stop"):
			point=Vector3(21399.5,48.13,13110.6)
			cam.look_at_from_position(point,Vector3(21446,47.3,13108.6))
		if has_node("StationSurvey"):
			var target=Vector3(9319.4,66.85,7115.)
			point=Vector3(9319.4,65.104+walk.EYE,7145.2)
			if args.has("--forest-platform"):
				point=Vector3(3966.,72.91+walk.EYE,7810.76)
				target=Vector3(3976.,75.7,7812.3)
			elif args.has("--coast-platform"):
				point=Vector3(6142.6,20.404+walk.EYE,10817.2)
				target=Vector3(6144.2,22.35,10842.1)
			cam.look_at_from_position(point,target)
		if args.has("--maple-bus"):
			point=Vector3(24800.87,24.806,7159.85)
			cam.look_at_from_position(point,Vector3(24798.32,24.52,7159.83))
		if args.has("--leaf-car"):
			point=Vector3(8953.54,62.54,7098.08)
			cam.look_at_from_position(point,Vector3(8954.,62.08,7096.6))
		walk.enter(point)
		if args.has("--sakura-stop") or has_node("StationSurvey") or args.has("--maple-bus"):
			walk.foot=point-Vector3.UP*walk.EYE
			walk.spawn_retry=0.
			cam.position=point
	elif args.has("--map"):
		atlas.call_deferred()
	elif args.has("--scout") or args.has("--film"):
		set_process(false)
		capture.call_deferred(args.has("--scout"))

# Supply the original camera translation. Recovering it by inverting
# the view transform loses precision very far from the map origin.
func render_eye(remainder:=Vector3.ZERO):
	if not cam.is_inside_tree() or DisplayServer.get_name()=="headless":return
	RenderingServer.global_shader_parameter_set("leaf_eye_base",cam.global_position)
	RenderingServer.global_shader_parameter_set("leaf_eye_residual",remainder)

func update_lod(force=false):
	render_eye(walk.remainder if walk.enabled else Vector3.ZERO)
	if wilds:wilds.follow(cam.position)
	if not force and cam.position.distance_to(last)<48.:
		if cover:cover.follow(cam.global_position)
		return
	last=cam.position
	if connected:
		aerial_height=maxf(0.,cam.position.y-height_at(cam.position.x,cam.position.z,true))
		# Town and country trees must overlap before the last ground tier
		# disappears. Cap fine terrain streaming even on the full world view.
		var band=maxf(1360.*smoothstep(180.,355.,aerial_height),(aerial_height-180.)*1.52)
		aerial_reach=minf(3100.,band)*horizon_scale
	# Ground-level and airborne connected views both preflight the complete
	# authored pair before the first page refresh. No aerial-only condition.
	if connected and is_instance_valid(mai_batch2):
		var places=get_node_or_null("places")
		if places:mai_batch2.prepare(places,cam.global_position)
	# Beyond the street haze the base relief is still drawn. Omit only
	# the superimposed canyon detail and water inside distant inland tiles.
	# Restore everything on ascent, in ungraded views and for map export.
	if connected and graded:
		var limit:=maxf(6100.,7400.*horizon_scale)
		for row in relief_groups:
			var gap:Vector3=(cam.position-row[1]).abs()-row[2]
			row[0].visible=aerial_height>65. or gap.max(Vector3.ZERO).length()<limit
	for pool in stones:pool.visible=cam.position.y<1380.
	for i in tiles.size():
		var d=cam.position.distance_to(bounds[i])/horizon_scale
		var idx=0 if d<1360. else (1 if d<3072. else (2 if d<6250. else 3))
		if meta.tiles[i][4] and not connected:
			idx=0 if d<4400. else mini(2,idx)
		if connected and compact_terrain and aerial_height<180. and d>1600.:
			idx+=1
		var choice=grids[idx]
		if idx==0 and not meta.tiles[i][5]:
			var reach=(cam.position-bounds[i]).abs()-Vector3(384,(meta.tiles[i][3]-meta.tiles[i][2])*.5,384)
			var radius=398.
			if Rect2(13950,6240,1572,660).intersects(Rect2(tiles[i].position.x,tiles[i].position.z,768,768)):
				radius=820.
			if reach.max(Vector3.ZERO).length()<radius:choice=close_grid
		if connected:
			var reach2=(cam.position-bounds[i]).abs()-Vector3(384,(meta.tiles[i][3]-meta.tiles[i][2])*.5+70,384)
			var near_surface=reach2.max(Vector3.ZERO).length()<453.
			var overhead=not near_surface and aerial_reach>0. and Vector2(maxf(0.,reach2.x),maxf(0.,reach2.z)).length()<aerial_reach
			var fine=refresh_page(i,near_surface or overhead,overhead)
			if fine and overhead:choice=close_grid
			if near_surface or patches.has(i):patch_page(i,fine and near_surface)
		if tiles[i].mesh!=choice:tiles[i].mesh=choice
		_sync_mai_basement(i)
	for branch in streams:branch.focus(cam.global_position)
	if connected and is_instance_valid(mai_batch2):
		var places=get_node_or_null("places")
		if places:mai_batch2.finish(places,loaded)
	if cover:cover.follow(cam.global_position)
	if sky:sky.advance(0.)
	if force and utilities:utilities.follow()

func atmosphere(t):
	if wilds:
		for layer in wilds.under:
			layer.visible=cam.position.y<590.
	var factor=smoothstep(1150.,7500.,cam.position.y)
	for index in loaded:
		tiles[index].material_override.set_shader_parameter("clock_s",t)
	for m in mats:
		m.set_shader_parameter("clock_s",t)
		m.set_shader_parameter("aerial",factor)

# Equal vertical/horizontal scale in both the atlas and the free flight.
# Each take contains duration and camera and target endpoints.
const COAST=[
 [5,[5750,720,16740],[5810,0,16015],[5790,498,16519],[5820,0,16074]],
 [5,[5860,60,16323],[5910,0,16212],[6010,29,16246],[6040,0,16145]],
 [5,[6130,20,16070],[6050,2,15946],[6107,11,15992],[6030,2,15918]],
 [5,[6951,3.4,15182],[6970,.55,15148],[6980,3.5,15170],[7014,.65,15141]],
 [5,[5881,32,11271],[5768,1,11145],[5974,18,11203],[5861,2,11128]],
 [5,[11524,78,10144],[11750,7,9917],[11602,40,10046],[11808,5,9966]],
 [5,[11183,131,187],[10850,19,490],[11016,87,198],[10792,18,460]],
 [5,[16533,82,3430],[16243,30,3618],[16443,49,3557],[16249,24,3635]],
 [5,[21752,106,4956],[22085,22,5065],[21880,51,4860],[22121,16,5027]],
 [5,[27392,68,12494],[27143,1,12430],[27314,28,12591],[27072,3,12544]],
 [5,[22658,12,14834],[22521,0,14723],[22538,7,14822],[22444,1,14731]],
 [5,[5411,225,16302],[5831,0,15949],[5260,474,16240],[5815,0,15981]]
]
const VALLEY=[
 [5,[13940,193,6815],[14340,88,6594],[14090,137,6760],[14350,92,6590]],
 [5,[14013,95,6672],[14100,78,6663],[14090,91,6669],[14175,79,6640]],
 [5,[14165,87,6647],[14258,79,6613],[14223,85,6628],[14307,80,6596]],
 [5,[14325,94,6592],[14590,110,6540],[14418,89,6570],[14590,108,6540]],
 [5,[14417,87,6575],[14485,81,6549],[14457,86,6558],[14515,83,6540]],
 [5,[14518,102,6550],[14690,130,6432],[14565,110,6555],[14695,116,6450]],
 [5,[14572,92,6564],[14654,84,6559],[14635,90,6564],[14712,85,6537]],
 [5,[14720,100,6545],[14885,125,6606],[14812,94,6530],[14885,115,6606]],
 [5,[14852,98,6540],[14911,85,6613],[14892,94,6595],[14941,87,6657]],
 [5,[15010,104,6696],[15170,131,6780],[15095,99,6744],[15170,131,6780]],
 [5,[15107,95,6751],[15156,92,6784],[15163,98,6782],[15210,97,6781]],
 [5,[15206,104,6777],[15260,99,6754],[15260,110,6755],[15308,111,6722]],
 [5,[14991,248,6880],[14602,106,6535],[14804,309,6810],[14598,98,6530]]
]
const WALL=[
 [5,[14804,309,6810],[14598,98,6530],[14754,258,6809],[14602,110,6584]],
 [5,[14430,137,6580],[14344,99,6520],[14366,116,6601],[14316,99,6540]],
 [5,[14572,182,6506],[14559,140,6360],[14665,169,6516],[14670,138,6348]],
 [5,[14650,159,6490],[14880,100,6400],[14745,140,6455],[14910,129,6400]],
 [5,[14804,309,6810],[14598,98,6530],[14618,282,6890],[14604,122,6620]]
]
const RIM=[
 [5,[14804,309,6810],[14598,98,6530],[14754,258,6809],[14602,110,6584]],
 [5,[14795,192,6748],[14668,152,6711],[14700,196,6772],[14612,144,6697]],
 [5,[14507,170,6742],[14600,150,6699],[14590,188,6754],[14698,158,6723]],
 [5,[14600,183,6609],[14538,123,6706],[14735,184,6640],[14685,152,6736]],
 [5,[14804,309,6810],[14598,98,6530],[14618,282,6890],[14604,122,6620]]
]
const CANYON=[
 [5,[14200,425,6870],[14730,88,6535],[14380,344,6790],[14730,88,6535]],
 [5,[14325,94,6592],[14590,110,6540],[14418,89,6570],[14590,108,6540]],
 [5,[14518,102,6550],[14690,130,6432],[14565,110,6555],[14695,116,6450]],
 [5,[14650,159,6490],[14880,100,6400],[14745,140,6455],[14910,129,6400]],
 [5,[14720,100,6545],[14885,125,6606],[14812,94,6530],[14885,115,6606]],
 [5,[15010,104,6696],[15170,131,6780],[15095,99,6744],[15170,131,6780]],
 [5,[14991,248,6880],[14602,106,6535],[14804,309,6810],[14598,98,6530]]
]
const TOUR=[
 [5,[14004,27300,8810],[14004,0,8802],[14004,25900,8810],[14004,0,8802]],
 [6,[8380,8300,15500],[8630,195,6310],[9140,7250,14150],[8930,190,6010]],
 [6,[12760,1205,3720],[14340,867,2380],[13540,1160,3400],[14570,837,2420]],
 [6,[9440,900,4460],[8830,320,3340],[8980,615,4250],[9020,275,3430]],
 [6,[4990,651,5850],[5990,196,4890],[5380,440,5430],[6220,200,4910]],
 [6,[7800,1000,8700],[9300,54,6300],[8570,636,7890],[9300,62,6540]],
 [6,[12650,820,7980],[14200,121,7160],[13570,534,7770],[14330,106,7190]],
 [6,[8010,564,11810],[6700,13,11190],[7140,342,11620],[6100,35,11040]],
 [6,[21430,5900,14960],[23700,110,9290],[22440,5280,13900],[23920,110,9000]],
 [6,[22400,1010,8500],[21890,320,6630],[21900,810,7830],[21820,350,6300]],
 [6,[21990,671,14190],[23070,35,14500],[22500,412,14370],[23570,31,14510]],
 [6,[7770,797,16060],[6610,32,15130],[7240,374,15560],[6520,21,14810]],
 [5,[15130,18200,20670],[14000,0,9010],[14850,21850,19390],[14000,0,8910]]
]
const DETAIL=[
 [4,[14200,766,2650],[14673,956,2433],[14370,793,2550],[14686,955,2450]],
 [4,[12980,188,3530],[13197,189,3141],[13145,236,3310],[13269,240,3021]],
 [4,[8940,90,4110],[8900,83,3470],[9000,76,3980],[8930,86,3450]],
 [4,[9360,55,7600],[9570,36,7540],[9500,50,7550],[9740,39,7580]],
 [4,[9810,111,5820],[9920,103,5720],[9880,108,5800],[9970,104,5670]],
 [4,[14650,159,6490],[14880,100,6400],[14745,140,6455],[14910,129,6400]],
 [4,[14700,198,7520],[14910,173,7600],[14840,213,7560],[15070,225,7680]],
 [4,[14100,132,7540],[14245,84,7420],[14160,103,7490],[14285,84,7370]],
 [4,[22500,461,6150],[23000,565,5790],[22630,485,6040],[23020,590,5760]],
 [4,[26700,60,10390],[26750,35,10140],[26875,48,10340],[26800,33,10160]],
 [4,[22000,171,13820],[22383,192,14019],[22100,189,13840],[22380,203,14020]],
 [4,[6220,30,14980],[6400,23,14860],[6340,46,14960],[6530,17,14880]]
]
var itinerary=TOUR
const THE_WOODS=[
 [4,[9810,118,5820],[9920,103,5720],[9880,118,5800],[9970,104,5670]],
 [5,[2835,140,4108],[3010,92,3820],[2915,128,4016],[3090,96,3780]],
 [5,[6450,256,4380],[6613,180,4020],[6565,244,4280],[6770,178,3985]],
 [5,[21133,86,12640],[21303,54,12401],[21216,79,12547],[21336,57,12350]]
]
func show_view(t,force=false):
	var at=fposmod(t,float(length_seconds()))
	var idx=0
	while idx<itinerary.size()-1 and at>=itinerary[idx][0]:
		at-=itinerary[idx][0]
		idx+=1
	var shot=itinerary[idx]
	var points=[]
	for i in range(1,5):
		var v=shot[i]
		points.append(Vector3(v[0],v[1],v[2]))
	var u=at/shot[0]
	cam.fov=49. if itinerary==RIM or itinerary==WALL else (42. if idx==0 else (49. if idx==itinerary.size()-1 else 60.))
	cam.look_at_from_position(points[0].lerp(points[2],u),points[1].lerp(points[3],u))
	cam.near=clampf(cam.position.y*.002,1.,40.)
	update_lod(force or idx!=which)
	which=idx
	atmosphere(t)

func length_seconds():
	var dur=0
	for s in itinerary:dur+=s[0]
	return dur

func capture(scout):
	var out=OS.get_environment("CAFE_OUT")
	var frames=[]
	var i=0
	for s in itinerary:
		var n=s[0]*FPS
		if scout:frames.append_array([i,i+int(n/2),i+n-1])
		else:frames.append_array(range(i,i+n))
		i+=n
	for num in frames:
		show_view(float(num)/FPS)
		await RenderingServer.frame_post_draw
		var img=get_viewport().get_texture().get_image()
		if img.save_jpg(out+("/s" if scout else "/f")+("%05d.jpg"%num),.957)!=OK:
			get_tree().quit(1)
			return
		if num%150==0:print("frame ",num)
	print("captured ",frames.size()," of ",i," ",get_viewport().size)
	get_tree().quit()

func atlas():
	# A dedicated offscreen target avoids Windows clamping captures to the monitor.
	var target=SubViewport.new()
	target.size=Vector2i(4624,2912)
	target.msaa_3d=Viewport.MSAA_2X # quality: ok Fixed offline map export, never shown in game.
	target.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	add_child(target)
	var map_cam=cam.duplicate()
	target.add_child(map_cam)
	map_cam.current=true
	for i in patches.keys():patch_page(i,false)
	for tile in tiles:tile.mesh=grids[0]
	if mai_basement_page>=0:_sync_mai_basement(mai_basement_page)
	for row in relief_groups:row[0].show()
	map_cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	map_cam.keep_aspect=Camera3D.KEEP_WIDTH
	map_cam.size=28900.
	map_cam.look_at_from_position(Vector3(14004,21000,8802), Vector3(14004,0,8802),Vector3.FORWARD)
	await RenderingServer.frame_post_draw
	var file=OS.get_environment("CAFE_OUT")+"/Little-Leaf-World.png"
	get_tree().quit(target.get_texture().get_image().save_png(file))

func height_at(x:float,z:float,include_surface=false):
	# Source pixel centres are offset three metres. Match the near mesh diagonal.
	var u=clampf((x-3.)/6.,0,dem.get_width()-1.0001)
	var v=clampf((z-3.)/6.,0,dem.get_height()-1.0001)
	var i=floori(u)
	var j=floori(v)
	var a=u-i
	var b=v-j
	var y=-120.
	for im in [dem,rivers] if include_surface else [dem]:
		var ht=im.get_pixel(i+1,j).r*minf(a,1.-b)+im.get_pixel(i,j+1).r*minf(b,1.-a)
		if a+b<=1.:ht+=im.get_pixel(i,j).r*(1.-a-b)
		else:ht+=im.get_pixel(i+1,j+1).r*(a+b-1.)
		if connected:
			ht=lerpf(lerpf(im.get_pixel(i,j).r,im.get_pixel(i+1,j).r,a),lerpf(im.get_pixel(i,j+1).r,im.get_pixel(i+1,j+1).r,a),b)
			if im==dem:
				for index in loaded:
					if loaded[index]==null:continue
					var offset=Vector2(x-tiles[index].position.x,z-tiles[index].position.z)
					if Rect2(0,0,768,768).has_point(offset):
						var u0 := floori(offset.x)
						var v0 := floori(offset.y)
						var lift:Image=loaded[index]
						ht+=lerpf(lerpf(lift.get_pixel(u0,v0).r,lift.get_pixel(u0+1,v0).r,offset.x-u0),
							lerpf(lift.get_pixel(u0,v0+1).r,lift.get_pixel(u0+1,v0+1).r,offset.x-u0),offset.y-v0)
						if index==mai_basement_page:ht=MaiBasement.cap_height(ht,x,z)
						break
				if x>21384. and x<22416. and z>5820. and z<6810.:ht+=kasa_snow.depth(x,z)
		y=maxf(y,ht)
	if include_surface and x>=13950 and x<15522 and z>=6240 and z<6900:
		y=maxf(y,rock_top.get_pixel(floori(x-13950),floori(z-6240)).r)
	return y

func _unhandled_input(event):
	if driver and walk.enabled:
		if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_E:
			driver.action()
			return
		if driver.active() and not event.is_action_pressed("ui_cancel"):return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode==KEY_K and not (event.shift_pressed or event.ctrl_pressed or event.alt_pressed or event.meta_pressed) and walk.enabled and not (driver and driver.active()):
			# K is the approved yard gate action; existing vehicle E is unchanged.
			if walk.sitting==null and walk.holding==null and walk.seat_motion>=1.0 and is_instance_valid(mai_batch2):
				if mai_batch2.try_toggle_gate(walk.foot+walk.remainder):
					get_viewport().set_input_as_handled()
					return
		if event.keycode==KEY_J and walk.enabled:
			var panels=preload("res://terrain/places/mai_shutters.gd").aimed(self)
			if panels:panels.toggle()
		if event.keycode==KEY_F and walk.enabled:walk.toggle_seat()
		if event.keycode==KEY_H and walk.enabled:walk.toggle_grip()
		if event.keycode==KEY_G and connected:
			if walk.enabled:
				walk.leave()
			else:
				update_lod(true)
				var pos=cam.position
				cam.rotation.x=clampf(cam.rotation.x,-.27,.27)
				walk.enter(pos)
		if event.keycode in [KEY_SPACE,KEY_HOME,KEY_TAB] and walk.enabled:
			walk.leave()
		if event.keycode==KEY_SPACE:manual=not manual
		if event.keycode==KEY_HOME:
			seconds=0.
			manual=false
		if event.keycode==KEY_ESCAPE:get_tree().quit()
		if event.keycode==KEY_TAB:
			seconds=0.
			for i in (which+1)%itinerary.size():seconds+=itinerary[i][0]
			show_view(seconds,true)
	if event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		manual=true
		cam.rotation.y-=event.relative.x*.004
		cam.rotation.x=clampf(cam.rotation.x-event.relative.y*.004,-1.5703,1.5703)

var ambient_seconds:=0.0
func _process(delta):
	if not manual:
		seconds+=delta
		ambient_seconds=seconds
		show_view(seconds)
		return
	var input=Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),0,int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	if walk.enabled and driver and driver.active():
		driver.tick(delta,input,Input.is_key_pressed(KEY_SPACE))
		ambient_seconds+=delta
		atmosphere(ambient_seconds)
		return
	if walk.enabled:
		if driver:driver.denied=maxf(0.,driver.denied-delta)
		var speed_m := 2.5 if Input.is_key_pressed(KEY_SHIFT) else 1.48
		walk.move(delta,Basis(Vector3.UP,cam.rotation.y)*input.limit_length()*speed_m)
		ambient_seconds+=delta
		atmosphere(ambient_seconds)
		return
	var speed=600. if Input.is_key_pressed(KEY_SHIFT) else 70.
	input=cam.basis*input+Vector3.UP*(int(Input.is_key_pressed(KEY_E))-int(Input.is_key_pressed(KEY_Q)))
	cam.position+=input.limit_length()*speed*delta
	cam.position.x=clampf(cam.position.x,-700.,28708.)
	cam.position.z=clampf(cam.position.z,-700.,18304.)
	cam.position.y=clampf(cam.position.y,height_at(cam.position.x,cam.position.z,true)+4.,30500.)
	cam.near=clampf(cam.position.y*.002,.3,40.)
	update_lod()
	ambient_seconds+=delta
	atmosphere(ambient_seconds)
