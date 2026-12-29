extends "res://terrain/world.gd"
var _scene_quality=preload("res://quality/access.gd").current()
const PAINT=preload("res://shell/paint.gdshader")
const TIDE=preload("res://shell/tide.gdshader")
var pearl=preload("res://shell/pearl.gd").new()
var survey=JSON.parse_string(FileAccess.get_file_as_string("res://shell/island.json"))
# Optional before add_child: {12125: {"door": [east, south], "base": metres, "angle": radians}}.
var relocations: Dictionary = {}
var relocation=preload("res://shell/relocation.gd").new()
var ground_finishes=[]
var room_lamps=[]
var street_lamps=[]
var lamp_eye:=Vector3.INF
var tide=ShaderMaterial.new()
var site:Image
var body=CharacterBody3D.new()
var walking=false
var spotlight=-1
var gallery=[]
var tests=[]
var natural_time=0.
var foliage:ShaderMaterial
var meadow:ShaderMaterial
var shop_materials=[]
var village=preload("res://shell/village.gd").new()
var mechanisms=[]
var pulleys=[]
var home_lights=[]
var room_doors=[]
var door_sets={}
var market_lights=[]
var atelier_lights=[]
var tray_angle=0.
var tray_goal=0.
var tray_cue=-1.
var workshop_audio
var market_audio
var flame_level=1.
func animate_shops(t):
	village.advance(self,t)
	if workshop_audio:workshop_audio.listen(cam.global_position,t,walking)
	if walking and market_audio:market_audio.listen(cam.global_position,t)
	for material in shop_materials:
		material.set_shader_parameter("seconds",t)
	for lamp in atelier_lights:
		if lamp[0].omni_range==4.25:
			flame_level=(.912+.061*sin(t*6.72)+.039*cos(t*11.47)+.031*sin(t*17.21))
			lamp[0].light_energy=lamp[1]*flame_level
	for pair in pulleys:
		var travel=smoothstep(.15,.84,.5-.5*cos(t*.57))
		pair[0].position=pair[1]*travel
	for spec in mechanisms:
		var item=spec[0]
		var pivot=spec[1]
		var yaw=spec[2]
		var axis=Vector3(cos(yaw),0,sin(yaw))
		var theta=t*.46
		if spec[3]=="carousel":
			axis=Vector3.UP
			theta=tray_angle
			if tray_cue>=0.:theta=smoothstep(tray_cue+.17,tray_cue+2.81,t)*PI/3.
		if spec[3].begins_with("wheel"):
			axis=Vector3(-sin(yaw),0,cos(yaw))
			theta=0. if spec[3]=="wheel2" else t*TAU*.75
		if spec[3].begins_with("drum"):theta=t*(.61 if spec[3]=="drum0" else .53)
		if spec[3] in ["left","right"]:
			axis=Vector3.UP
			var approach=minf(cam.global_position.distance_to(pivot),body.global_position.distance_to(pivot))
			theta=(1.-smoothstep(1.95,3.42,approach))*1.49*(1. if spec[3]=="left" else -1.)
		var spin=Basis(axis,theta)
		item.transform=Transform3D(spin,pivot-spin*pivot)
func shop_surface(item,retail):
	var parts=str(item.name).split("_")
	var site=retail.sites[parts[0]]
	var mode=parts[1]
	var m=ShaderMaterial.new()
	m.shader=preload("res://shell/shops.gdshader")
	m.set_shader_parameter("grain",fields[5])
	m.set_shader_parameter("base",Vector3(site[0][0],site[0][2],site[0][1]))
	m.set_shader_parameter("angle",site[1])
	m.set_shader_parameter("site_id",int(parts[0].trim_prefix("Shop").trim_prefix("Home")))
	m.set_shader_parameter("kind",["body","reed","lit","flag","beads","fire","pearl","nacre","coral","plank","hull","tiles","stucco","gravel","basalt","hood","punch","ember","tile","boards","cloth","paint","metal","ceramic","stone","mirror","wood","shade","numbers"].find("cloth" if mode.begins_with("hen") else mode))
	item.material_override=m
	if mode in ["lit","shade"]:item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if parts[0]=="Shop12108" and mode in ["lit","reedBeam"]:item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode=="stern":
		m.shader=preload("res://shell/stern.gdshader")
		m.set_shader_parameter("grain",fields[5])
		m.set_shader_parameter("base",Vector3(site[0][0],site[0][2],site[0][1]))
		m.set_shader_parameter("angle",site[1])
	if mode=="seaGlass":
		m.shader=preload("res://shell/clearglass.gdshader")
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode.begins_with("basket"):
		pulleys.append([item,Vector3(cos(site[1]),0,sin(site[1]))*(1.22 if mode=="basket0" else -.91)])
		item.extra_cull_margin=1.4
	if mode=="flag":
		if pearl:m.set_shader_parameter("flag_offset",2.505)
		# Thin translucent cloth cannot self-shadow reliably at street scale.
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode=="water":m.shader=preload("res://shell/rinse.gdshader")
	if mode=="fire":
		m.shader=preload("res://shell/charcoal.gdshader")
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		item.extra_cull_margin=.3
	if mode=="smoke":
		m.shader=preload("res://shell/plume.gdshader")
		if pearl:m.set_shader_parameter("outlet",site[0][2]+6.24)
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if mode in ["smoke","flag","lit","fire","water","ember","beads","punch","hood","nacre"]:shop_materials.append(m)
	if retail.parts.has(str(item.name)):
		var spec=retail.parts[str(item.name)]
		mechanisms.append([item,Vector3(spec[0][0],spec[0][2],spec[0][1]),spec[1],mode])
		item.extra_cull_margin=2.

func weather(t):
	animate_shops(t)
	for material in [foliage,meadow,tide]:
		if material:material.set_shader_parameter("seconds",t)
func lighting_file():
	return "res://shell/light.bin"

func load_cars():
	var file=FileAccess.open("res://shell/cars.bin",FileAccess.READ)
	var models={}
	for model in JSON.parse_string(FileAccess.get_file_as_string("res://shell/cars.json")):
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=chunk(file).to_vector3_array()
		a[Mesh.ARRAY_NORMAL]=chunk(file).to_vector3_array()
		var raw=chunk(file)
		var colors=PackedColorArray()
		colors.resize(raw.size()>>2)
		for i in colors.size():colors[i]=Color8(raw[4*i],raw[4*i+1],raw[4*i+2],raw[4*i+3])
		a[Mesh.ARRAY_COLOR]=colors
		a[Mesh.ARRAY_INDEX]=chunk(file).to_int32_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		models[model]=mesh
	assert(file.get_position()==file.get_length())
	file.close()
	var paint=ShaderMaterial.new()
	paint.shader=preload("res://shell/cars.gdshader")
	for car in survey.cars:
		var vehicle=MeshInstance3D.new()
		vehicle.name="Car_"+car[0]
		vehicle.mesh=models[car[0]]
		vehicle.material_override=paint
		vehicle.position=Vector3(car[1],car[2],car[3])
		vehicle.rotation.y=-car[4]
		_scene_quality.distance(vehicle,"horizon",0.,370.)
		if car[0] in ["Cherry","Basil","Rosemary","Comet"]:
			vehicle.set_instance_shader_parameter("finish",Color(car[5]).srgb_to_linear())
		add_child(vehicle)

func place_island():
	load_cars()
	var f=FileAccess.open("res://shell/island.bin",FileAccess.READ)
	var w=int(survey.size[0])
	var h=int(survey.size[1])
	var res=int(survey.resolution)
	var site_bytes=chunk(f)
	site=Image.create_from_data(w+1,h+1,false,Image.FORMAT_RF,site_bytes)
	var lots=Image.create_from_data(w*res,h*res,false,Image.FORMAT_RGB8,chunk(f))
	lots.generate_mipmaps()
	var mat=ShaderMaterial.new()
	mat.shader=PAINT
	mat.set_shader_parameter("grain",fields[5])
	var light_raw=FileAccess.get_file_as_bytes("res://shell/round_light.bin" if pearl else lighting_file()).decompress(w*h*98,FileAccess.COMPRESSION_DEFLATE)
	var sun_map=ImageTexture.create_from_image(Image.create_from_data(w*7,h*7,false,Image.FORMAT_RG8,light_raw))
	mat.set_shader_parameter("sun_map",sun_map)
	mat.set_shader_parameter("lots",ImageTexture.create_from_image(lots))
	mat.set_shader_parameter("heightmap",ImageTexture.create_from_image(site))
	foliage=mat.duplicate()
	foliage.set_shader_parameter("leaves",true)
	meadow=foliage.duplicate()
	meadow.set_shader_parameter("tuft",true)
	preload("res://shell/meadow.gd").plant(self,meadow)
	preload("res://shell/meadow.gd").sprays(self,foliage)
	var surf=mat.duplicate()
	surf.set_shader_parameter("ground",true)
	var roads=FileAccess.open("res://shell/streets.bin",FileAccess.READ)
	for channel in ["streets","signs"]:
		var raster=Image.create_from_data(4080,2688,false,Image.FORMAT_RGBA8 if channel=="streets" else Image.FORMAT_RG8,chunk(roads))
		raster.generate_mipmaps()
		surf.set_shader_parameter(channel,ImageTexture.create_from_image(raster))
	roads.close()
	var zebra=SurfaceTool.new()
	var paint_strips=mat.duplicate()
	paint_strips.set_shader_parameter("traffic_paint",true)
	zebra.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v in FileAccess.get_file_as_bytes("res://shell/markings.bin").to_vector3_array():
		zebra.set_color(Color("f3edcf"))
		zebra.add_vertex(v)
	zebra.generate_normals()
	var stripes=MeshInstance3D.new()
	stripes.mesh=zebra.commit()
	stripes.material_override=paint_strips
	stripes.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(stripes)
	surf.set_shader_parameter("stone_map",mats[0].get_shader_parameter("minerals"))
	var patch=PlaneMesh.new()
	patch.size=Vector2(w,h)
	patch.subdivide_width=w-1
	patch.subdivide_depth=h-1
	var loc=Vector3(survey.origin[0]+w*.5,0,survey.origin[1]+h*.5)
	var tile=MeshInstance3D.new()
	tile.mesh=patch
	tile.position=loc
	tile.material_override=surf
	tile.extra_cull_margin=60.
	add_child(tile)
	mats[0].set_shader_parameter("shell_island",true)
	for node in get_children():
		if node is MeshInstance3D and node.material_override==mats[2]:node.visible=false
	var sea=PlaneMesh.new()
	sea.size=Vector2(1770,1770)
	sea.subdivide_width=1049
	sea.subdivide_depth=1049
	tide.shader=TIDE
	tide.set_shader_parameter("grain",fields[5])
	tide.set_shader_parameter("sun_map",sun_map)
	tide.set_shader_parameter("bathymetry",fields[0])
	tide.set_shader_parameter("coast",fields[4])
	for x in range(-1,2):
		for z in range(-1,2):
			var ocean=MeshInstance3D.new()
			if x==0 and z==0:ocean.mesh=sea
			else:
				var sheet=PlaneMesh.new()
				sheet.size=Vector2(1770 if x==0 else 65000,1770 if z==0 else 65000)
				ocean.mesh=sheet
			ocean.position=loc+Vector3(x*33385.,0.,z*33385.)
			ocean.material_override=tide
			ocean.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(ocean)
	var floor_shape=HeightMapShape3D.new()
	floor_shape.map_width=w+1
	floor_shape.map_depth=h+1
	floor_shape.map_data=site_bytes.to_float32_array()
	add_static(floor_shape,loc)
	var retail=JSON.parse_string(FileAccess.get_file_as_string("res://shell/shops.json"))
	workshop_audio=preload("res://shell/workshop_audio.gd").new()
	add_child(workshop_audio)
	# Same source order as tools/shell/duo_sound.py: surf, fire, press, tumbler.
	for i in workshop_audio.get_child_count():
		var emitter=workshop_audio.get_child(i)
		emitter.position=relocation.world_point([2324,2324,2488,2488][i],emitter.position)
	var extra
	var cottages
	var faces
	var houses={"groups":[],"doors":{}}
	if pearl:
		retail.groups=[]
		faces=pearl.install(self,chunk(f).to_vector3_array(),mat)
		var pose=pearl.poses[12108]
		market_audio=preload("res://shell/market_audio.gd").new()
		market_audio.position=pose[0]
		market_audio.rotation.y=atan2(pose[2].x,pose[2].z)
		add_child(market_audio)
	else:
		relocation.update_metadata("shops",retail)
		var shop=retail.sites.Shop12108
		market_audio=preload("res://shell/market_audio.gd").new()
		market_audio.position=Vector3(shop[0][0],shop[0][2],shop[0][1])
		market_audio.rotation.y=-shop[1]
		add_child(market_audio)
		extra=FileAccess.open("res://shell/shops.bin",FileAccess.READ)
		# Repartition the transformed collisions into the existing physics cells.
		faces=relocation.collision("island",chunk(f).to_vector3_array())
		faces.append_array(relocation.collision("shops",chunk(extra).to_vector3_array()))
		houses=JSON.parse_string(FileAccess.get_file_as_string("res://shell/homes.json"))
		relocation.update_metadata("homes",houses)
		cottages=FileAccess.open("res://shell/homes.bin",FileAccess.READ)
		faces.append_array(relocation.collision("homes",chunk(cottages).to_vector3_array()))
		var lamps=retail.lights+houses.lights
		for lamp_index in lamps.size():
			var lamp=lamps[lamp_index]
			var light=OmniLight3D.new()
			light.light_color=Color(lamp[1])
			light.position=Vector3(lamp[0][0],lamp[0][2],lamp[0][1])
			light.omni_range=lamp[2]
			light.light_energy=2.5
			if lamp.size()==4:
				light.light_energy=lamp[3]
				_scene_quality.lamp(light,lamp[2]>3.,lamp[2]>3.)
				light.shadow_opacity=.76
				light.shadow_bias=.032
				light.light_size=.16
				light.omni_attenuation=1.09
				home_lights.append([light,light.light_energy])
			elif relocation.market_lamp(lamp_index):
				light.light_energy=1.58
				light.omni_attenuation=1.16
				_scene_quality.lamp(light,true,market_lights.is_empty())
				light.shadow_opacity=.69
				light.shadow_bias=.04
				light.omni_shadow_mode=OmniLight3D.SHADOW_CUBE
				light.light_size=.13
				light.light_color=Color("ffdfb4")
				market_lights.append(light)
			else:
				var hearth=lamp[1]=="ff8b35"
				light.light_energy=1.94 if hearth else 1.05
				light.light_size=.21
				light.omni_attenuation=1.05
				_scene_quality.lamp(light,hearth,hearth)
				light.shadow_bias=.045
				atelier_lights.append([light,light.light_energy])
			light.distance_fade_enabled=true
			light.distance_fade_begin=27.
			light.distance_fade_shadow=16. if market_lights.has(light) else 27.
			add_child(light)
	var cells={}
	for index in range(0,faces.size(),3):
		var pt=faces[index]
		var key=Vector2i(int(pt.x/12),int(pt.z/12))
		if not cells.has(key):cells[key]=PackedVector3Array()
		cells[key].append(pt)
		cells[key].append(faces[index+1])
		cells[key].append(faces[index+2])
	for key in cells:
		var obstacles=ConcavePolygonShape3D.new()
		obstacles.backface_collision=true
		obstacles.set_faces(cells[key])
		add_static(obstacles,Vector3.ZERO)
	var glazing=ShaderMaterial.new()
	glazing.shader=preload("res://shell/glass.gdshader")
	glazing.set_shader_parameter("grain",fields[5])
	var paving=surf.duplicate()
	paving.set_shader_parameter("raised",true)
	var verge=mat.duplicate()
	verge.set_shader_parameter("verge_fixture",true)
	var setts=mat.duplicate()
	setts.set_shader_parameter("cobble",true)
	var drives={}
	var walk_finish=paving.duplicate()
	walk_finish.set_shader_parameter("walk_surface",true)
	var old_yard=paving.duplicate()
	old_yard.set_shader_parameter("yard_id",0)
	var links=JSON.parse_string(FileAccess.get_file_as_string("res://shell/street_links.json"))
	for row in links.profiles:
		var drive=paving.duplicate()
		drive.set_shader_parameter("yard_id",int(row[0]))
		if row[0]>=6:
			drive.set_shader_parameter("back_edge",survey.back_edges[str(int(row[0]))])
		drive.set_shader_parameter("driveway",Vector4(row[1],row[2],cos(row[3]),sin(row[3])))
		drives["Drive"+str(int(row[0]))]=drive
	ground_finishes=[surf,paving,walk_finish,old_yard]+drives.values()
	var reed=ShaderMaterial.new()
	reed.shader=preload("res://shell/shops.gdshader")
	reed.set_shader_parameter("base",Vector3(5800,0,15800))
	reed.set_shader_parameter("kind",1)
	reed.set_shader_parameter("grain",fields[5])
	var house_finish=mat.duplicate()
	house_finish.set_shader_parameter("house",true)
	var panels=[]
	# Keep moving vertices close to their physical pivot. A world-space spin
	# at this distance from the map origin causes millimetre jitter.
	var pivots={}
	for key in houses.doors:
		var spec=houses.doors[key]
		pivots[key]=Vector3(spec.hinge[0],spec.hinge[2],spec.hinge[1])
		for roller in spec.get("rollers",[]):
			pivots[roller[0]]=Vector3(roller[1][0],roller[1][2],roller[1][1])
	for group in survey.groups+retail.groups+houses.groups:
		var source=extra if group[0].begins_with("Shop") else f
		if group[0].begins_with("Home"):source=cottages
		if pearl and pearl.removed.has(group[0]):
			for channel in 3:
				source.get_32()
				var size=source.get_32()
				source.seek(source.get_position()+size)
			continue
		var a=[]
		a.resize(Mesh.ARRAY_MAX)
		# ArrayMesh computes its culling bounds from the final vertex positions.
		var points=relocation.geometry(group[0],chunk(source).to_vector3_array(),false)
		if pivots.has(group[0]):
			points=Transform3D(Basis.IDENTITY,-pivots[group[0]])*points
		a[Mesh.ARRAY_VERTEX]=points
		a[Mesh.ARRAY_NORMAL]=relocation.geometry(group[0],chunk(source).to_vector3_array(),true)
		var color=chunk(source).to_float32_array()
		var cols=PackedColorArray()
		cols.resize(int(group[1])*3)
		for i in cols.size():cols[i]=Color(color[4*i],color[4*i+1],color[4*i+2])
		a[Mesh.ARRAY_COLOR]=cols
		if pearl:
			for slot in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
				a[slot]=pearl.adjust(group[0],a[slot],slot==Mesh.ARRAY_VERTEX)
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		if group[0].begins_with("Grove"):
			village.palms(self,mesh,group[0],foliage if group[0].begins_with("GroveLeaf") else mat)
			continue
		var item=MeshInstance3D.new()
		item.mesh=mesh
		item.name=group[0]
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		item.material_override=foliage if group[0].begins_with("Leaves") else mat
		if group[0].begins_with("Thatch_"):item.material_override=reed
		if group[0]=="ShellSand":
			item.material_override=mat.duplicate()
			item.material_override.set_shader_parameter("shell_sand",true)
		if group[0]=="ChimeLamps":
			village.glass=mat.duplicate()
			item.material_override=village.glass
		if group[0].begins_with("Breeze"):
			var pendant=mat.duplicate()
			pendant.set_shader_parameter("hanger",mesh.get_aabb().end.y)
			item.material_override=pendant
			item.extra_cull_margin=.24
			village.strings.append(pendant)
		if group[0].begins_with("H1") or group[0].begins_with("H2"):
			item.material_override=house_finish
		if group[0].begins_with("Setts"):item.material_override=setts
		if group[0].begins_with("Verge_"):item.material_override=verge
		if group[0].begins_with("WindowGlass"):
			item.material_override=glazing
			item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if group[0].begins_with("Lane_") or group[0].begins_with("Walk_") or group[0].begins_with("Drive"):
			if group[0].begins_with("Walk_"):
				item.material_override=walk_finish
			elif group[0].begins_with("Drive"):
				item.material_override=drives.get(group[0],old_yard)
			else:item.material_override=paving
		if group[0].begins_with("LeavesDetail"):
			_scene_quality.distance(item,"plants",0.,143.,6.)
		if group[0].begins_with("I"):
			_scene_quality.distance(item,"scenery",0.,52.,7.)
		if source==extra:shop_surface(item,retail)
		if source==cottages:
			shop_surface(item,houses)
			if houses.hens.has(group[0]):village.hen(item,houses.hens[group[0]])
			if pivots.has(group[0]):
				var material=item.material_override
				material.set_shader_parameter("base",material.get_shader_parameter("base")-pivots[group[0]])
			if houses.doors.has(group[0]):panels.append(item)
			if houses.get("families",{}).has(group[0].get_slice("_",0)) or group[0].ends_with("_body") or group[0].ends_with("_lit"):
				_scene_quality.distance(item,"scenery",0.,66.,6.)
		add_child(item)
	for panel in panels:add_room_door(panel,houses.doors[str(panel.name)])
	if not pearl:
		assert(extra.get_position()==extra.get_length())
		extra.close()
		assert(cottages.get_position()==cottages.get_length())
		cottages.close()
	assert(f.get_position()==f.get_length())
	f.close()
	var capsule=CapsuleShape3D.new()
	capsule.radius=.39
	capsule.height=1.95
	var col=CollisionShape3D.new()
	col.shape=capsule
	col.position.y=1.
	body.add_child(col)
	body.floor_snap_length=.36
	body.floor_max_angle=.83
	body.position=Vector3(5807,9,15864)
	add_child(body)
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-48.,-47.,0.)
	sun.light_color=Color("ffe3b6")
	sun.light_energy=1.62
	sun.shadow_enabled=true
	sun.shadow_bias=.038
	sun.shadow_normal_bias=.53
	sun.light_angular_distance=0.
	_scene_quality.sun(sun,66.)
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	add_child(sun)
	var env=cam.environment
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("e2eaff")
	env.ambient_light_energy=.524
	_scene_quality.air(env,true,true)
	env.ssao_radius=.8
	env.ssao_power=1.49
	env.ssao_intensity=2.2
	env.glow_intensity=.32
	env.glow_bloom=.022
	village.setup(self)
	if pearl:pearl.setup(self)
	room_lamps.append_array(market_lights)
	for entry in home_lights+atelier_lights:
		room_lamps.append(entry[0])
	if pearl:
		for entry in pearl.lamps:
			room_lamps.append(entry[0])
	_scene_quality.changed.connect(_island_quality)
	_island_quality([])
	print("Shell Island ",survey.homes.size()," buildings ",survey.groups.size()," batches")
func add_static(shape,at):
	var solid=StaticBody3D.new()
	var col=CollisionShape3D.new()
	col.shape=shape
	solid.position=at
	solid.add_child(col)
	add_child(solid)

func front(d,outside,level=1.65,side=0.):
	return [d.door[0]+outside*d.vector[0]+side*d.vector[1],d.base+level,d.door[1]+outside*d.vector[1]-side*d.vector[0]]

func _island_quality(_keys:Array):
	for mat in ground_finishes:
		mat.set_shader_parameter("ground_layers",_scene_quality.number("scenery","ground"))
	var steps:=roundi(15.*float(_scene_quality.number("water","size")))
	tide.set_shader_parameter("reflection_steps",steps)
	tide.set_shader_parameter("reflection_stride",pow(1.239,15./maxi(1,steps)))
	lamp_eye=Vector3.INF
	_update_lamps()

# Preserve the glow of every fixture. Only the nearest lamps cast light.
func _update_lamps():
	var eye:=cam.global_position
	if lamp_eye.is_finite() and (_scene_quality.amount("lamps")>=1. or lamp_eye.distance_squared_to(eye)<.25):return
	lamp_eye=eye
	var fraction:float=_scene_quality.amount("lamps")
	for group in [room_lamps,street_lamps,village.lamps]:
		if fraction>=1.:
			for lamp in group:lamp.visible=true
			continue
		var near_lamps=[]
		for lamp in group:
			if lamp.global_position.distance_to(eye)<=lamp.distance_fade_begin+lamp.distance_fade_length:
				near_lamps.append(lamp)
			else:lamp.visible=false
		near_lamps.sort_custom(func(a,b):return a.global_position.distance_squared_to(eye)<b.global_position.distance_squared_to(eye))
		var limit:=ceili(fraction*near_lamps.size())
		for i in near_lamps.size():near_lamps[i].visible=i<limit

func _ready():
	_scene_quality.screen(get_viewport())
	var args=OS.get_cmdline_user_args()
	if args.has("--legacy-houses"):
		pearl=null
	else:
		pearl.prepare(self)
	if not relocation.prepare(survey,relocations,args):
		get_tree().quit(1)
		return
	for d in survey.homes:
		gallery.append([2,front(d,6.4,2.51),front(d,0,2.2),front(d,3.45),front(d,-2.,1.46)])
		tests.append([2,front(d,2.),front(d,-3.,1.44),front(d,-min(1.38,d.depth)),front(d,-3.5,1.46)])
	itinerary=ROUTE.duplicate(true)
	for k in [2023,2324,2488,12108,2473,12117,12136]:
		for d in survey.homes:
			if d.id==k:
				itinerary.append([5,front(d,3.5 if k==2488 else 5.3,1.79),front(d,-4.,1.52),front(d,-1.97,1.68),front(d,-5.,1.48,1.09)])
			if d.id==2023 and k==2023:
				itinerary.append([5,[5808.38,11.3,15892.91],[5800.25,8.91,15887.21],[5806.64,11.2,15888.16],[5800.99,8.82,15889.04]])
	itinerary.append([6,[5711,44,15998],[5830,4,15910],[5644,137,16036],[5827,2,15993]])
	if args.has("--lagoon"):
		itinerary=[ROUTE[0], ROUTE[2],
			[6,[5886,2.8,15760],[5862,2.3,15761],[5878,2.1,15769],[5863,2.3,15760]],
			ROUTE[4],ROUTE[6]]
		for address in [2324,12108,12118,12156,12137,12141,12127]:
			for d in survey.homes:
				if d.id!=address:continue
				itinerary.append([5,front(d,8.,3.15,-3.2),front(d,-.58,2.34),front(d,6.1,2.07,2.4),front(d,-.43,1.85)])
				if address in [2324,12118,12127]:
					itinerary.append([5,front(d,2.33,1.7),front(d,-3.,1.65),front(d,-1.92,1.69),front(d,-4.96,1.45,-1.)])
		itinerary.append_array([ROUTE[7],ROUTE[8],[5,[5650,3.75,16139],[5661,1.8,16143],[5657,2.41,16141],[5671,1.52,16143]],ROUTE[9],
			[6,[5847,3.7,16250],[5827,.1,16246],[5836,2.3,16243],[5822,.3,16242]],ROUTE[10],
			[6,[5730,47,16000],[5820,4,15927],[5644,157,16067],[5828,2,15976]]])
	if args.has("--lane"):
		itinerary=[[6,[5854,27,15806],[5833,3,15816],[5840,21,15795],[5829,3,15815]]]
		for d in survey.homes:
			if int(d.id) in [12162,12166]:
				itinerary.append([5,front(d,6.4,2.7,-1.9),front(d,0.,2.08),front(d,4.3,1.85,1.73),front(d,0.,1.64)])
	if args.has("--ground"):
		itinerary=[
			[5,[5802,40,15951],[5800,6,15908],[5787,21,15931],[5805,6,15907]],
			[6,[5790,8.33,15911],[5806,7.53,15908],[5802,8.16,15908],[5815,7.53,15906]],
			[5,[5858,16,15865],[5848,4,15835],[5854,9.23,15851],[5847,5,15825]],
			[5,[5849,6,15834],[5837,3.1,15801],[5847,4.87,15823],[5841,3.0,15801]],
			[5,[5844,7.1,15811],[5853,2.1,15799],[5845,4.6,15804],[5854,2,15799]],
			[5,[5774,11,15911],[5764,7.98,15896],[5770,8.5,15906],[5763,8.54,15896]],
			[5,[5756,7,15883],[5749,4,15872],[5752,5,15879],[5749,4.96,15872]]]
		for address in [12118,12156,12137]:
			for d in survey.homes:
				if d.id==address:
					itinerary.append([5,front(d,7.2,2.35,-3.),front(d,.2,1.72),front(d,4.37,1.71,1.91),front(d,0.,1.35)])
		itinerary.append_array([ROUTE[7],ROUTE[8],ROUTE[10]])
	if args.has("--facades"):
		itinerary=[[5,[5756,7,15883],[5749,4,15872],[5752,5,15879],[5749,4.96,15872]]]
		for address in [12156,12137,12127,12118,12162,12166,12155,12167]:
			for d in survey.homes:
				if d.id==address:
					itinerary.append([5,front(d,6.,2.28,-3.),front(d,0.,1.83),front(d,3.1,1.62,2.73),front(d,0.,1.68,2.)])
	if args.has("--lanes"):
		itinerary=[
			[5,[5793,8.16,15913],[5804,6.49,15908],[5800,7.22,15911],[5810,6.57,15908]],
			[5,[5838,4.3,15813],[5845,2.7,15808],[5844,3.6,15812],[5851,2.81,15806]],
			[5,[5847,3.85,15805],[5843,2.25,15809],[5843,3.31,15804],[5838,2.15,15807]],
			[5,[5802,8.3,15904],[5810,6.1,15910],[5807,7.8,15903],[5817,6.25,15906]]]
	if args.has("--tour-shops"):
		itinerary=[
			[5,[5793,8.16,15913],[5804,6.49,15908],[5800,7.22,15911],[5810,6.57,15908]],
			[5,[5800,7.68,15910.54],[5804,6.29,15908],[5803,7.83,15909.92],[5805,6.47,15905]],
			[5,[5847,3.85,15805],[5843,2.25,15809],[5843,3.31,15804],[5838,2.15,15807]],
			[5,[5756,7,15883],[5749,4,15872],[5752,5,15879],[5749,4.96,15872]]]
		for address in [12156,12137,12118,12162,12166]:
			for d in survey.homes:
				if d.id==address:
					itinerary.append([5,front(d,6.,2.28,-3.),front(d,0.,1.83),front(d,3.1,1.62,2.73),front(d,0.,1.68,2.)])
		itinerary.append([5,[5838,4.3,15813],[5845,2.7,15808],[5844,3.6,15812],[5851,2.81,15806]])
	if args.has("--fronts"):itinerary=gallery
	if args.has("--catalog") or args.has("--duo-film"):
		itinerary=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SHELL_VIEWS")))
		if not itinerary is Array or itinerary.is_empty():
			push_error("Invalid shot list: "+OS.get_environment("SHELL_VIEWS"))
			get_tree().quit(1)
			return
	if args.has("--duo-film"):
		var start_time=0.
		for shot in itinerary:
			shot[0]=int(shot[0])
			if shot.size()>7 and shot[7]=="turn":tray_cue=start_time
			start_time+=shot[0]
	if args.has("--doors"):
		itinerary=tests
		var label=Label.new()
		label.name="Number"
		label.add_theme_font_size_override("font_size",19)
		label.add_theme_constant_override("outline_size",6)
		label.add_theme_color_override("font_outline_color",Color("383229"))
		label.position=Vector2(14,12)
		add_child(label)
	super._ready()
	if not args.has("--before"):place_island()
	show_view(0.,true)
	if args.has("--crossings"):
		set_process(false)
		check_crossings.call_deferred()
	elif args.has("--check"):
		set_process(false)
		check_doors.call_deferred()

func market_view(cutaway:bool, light_stage:int):
	for child in get_children():
		if child.name in ["Shop12108_reed","Shop12108_reedBeam","Shop12108_lit","Shop12108_shade","Shop12108_basket0","Shop12108_basket1"]:
			child.visible=not cutaway
		if child is DirectionalLight3D:
			child.light_energy=[1.62,.124,.8][light_stage]
			child.light_color=[Color("ffe3b6"),Color("83a5ef"),Color("ffb477")][light_stage]
	cam.environment.ambient_light_energy=[.524,.135,.32][light_stage]
	cam.environment.ambient_light_color=[Color("e2eaff"),Color("8eb0ff"),Color("d1bbcc")][light_stage]
	cam.environment.background_energy_multiplier=[1.,.19,.78][light_stage]
	cam.environment.sky.sky_material.set_shader_parameter("evening",float(light_stage))
	for light in market_lights:
		light.light_color=[Color("ffdfb4"),Color("ffb966"),Color("ffcd83")][light_stage]
		light.light_energy=[1.58,1.09,1.42][light_stage]
func atelier_view(cutaway:bool,stage:int):
	market_view(false,stage)
	for c in get_children():
		if c.name.begins_with("Shop2324_") or c.name.begins_with("Shop2488_"):
			if c.name.get_slice("_",1) in ["roof","reed","hood","lit","shade","smoke","pearl"]:
				c.visible=not cutaway
	for entry in atelier_lights:
		entry[0].light_energy=entry[1]*[1.,1.68,1.29][stage]*(flame_level if entry[0].omni_range==4.25 else 1.)
	for m in shop_materials:m.set_shader_parameter("dusk",[0.,1.,.48][stage])

func capture(scout):
	if not OS.get_cmdline_user_args().has("--catalog"):
		await super.capture(scout)
		return
	for i in range(itinerary.size()):
		show_view(float(i),true)
		if OS.get_cmdline_user_args().has("--duo"):
			atelier_view(i in [4,20],1 if i in [5,21,50] else (2 if i in [15,31] else 0))
		if OS.get_cmdline_user_args().has("--market"):
			market_view(i in [4,60],1 if i in [5,84] else (2 if i==11 else 0))
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var shot=get_viewport().get_texture().get_image()
		if shot.save_jpg(OS.get_environment("CAFE_OUT")+"/s%05d.jpg"%i,.956 if (OS.get_cmdline_user_args().has("--market") or OS.get_cmdline_user_args().has("--duo")) else .897)!=OK:
			get_tree().quit(1)
			return
	print("Catalog ",itinerary.size())
	get_tree().quit()

func show_view(t,force=false):
	super.show_view(t,force)
	if itinerary==tests:get_node("Number").text="#%d"%int(survey.homes[which].id)
	cam.near=.06 if cam.position.y<25 else .45
	cam.fov=lerpf(76.,54.,smoothstep(10.,22.,cam.position.y))
	if OS.get_cmdline_user_args().has("--catalog") or OS.get_cmdline_user_args().has("--duo-film"):
		var shot=itinerary[which]
		if OS.get_cmdline_user_args().has("--duo-film"):
			cam.fov=shot[5]
			atelier_view(false,int(shot[6]))
		elif OS.get_cmdline_user_args().has("--homes"):
			var cut=shot[6]==3
			for door in room_doors:
				var fraction=shot[8] if shot.size()>8 else 1.
				if door.paired:fraction=shot[9] if shot.size()>9 else 1.
				if door.amount!=fraction:pose_door(door,fraction,false)
			var stage=0 if cut else int(shot[6])
			atelier_view(false,stage)
			for lamp in home_lights:
				lamp[0].light_energy=lamp[1]*[1.,.86,1.04][stage]
				lamp[0].light_color=[Color("ffe1b7"),Color("ffbc7a"),Color("ffcf94")][stage]
			for node in get_children():
				if node.name in ["Thatch_H12102","Thatch_H12109","Thatch_H12157"] or (node.name.begins_with("Home") and (node.name.ends_with("_rafters") or node.name.ends_with("_shade") or node.name.ends_with("_lit"))):
					node.visible=not cut
			if cut:
				cam.set_orthogonal(shot[5],.05,2500.)
			else:
				cam.set_perspective(shot[5],.04,2500.)
		elif shot.size()>6:
			cam.set_orthogonal(shot[6],shot[7],2500.)
		else:
			cam.fov=shot[5]
	if tide.shader:weather(t)
const ROUTE=[
 [5,[5688,476,16482],[5820,1,15968],[5701,331,16369],[5828,0,15973]],
 [5,[6105,18,16156],[6041,1,16070],[6137,8,16044],[6065,2,15978]],
 [5,[5797,6,15730],[5864,2,15774],[5821,6,15748],[5866,3,15788]],
 [5,[5729,18,15744],[5799,2,15841],[5754,12,15772],[5801,5,15845]],
 [5,[5871,64,15733],[5850,4,15867],[5923,38,15776],[5876,4,15862]],
 [5,[5942,19,15932],[5878,7,15898],[5927,17,15940],[5858,7,15895]],
 [5,[5797,28,15939],[5806,10,15886],[5779,20,15929],[5804,10,15889]],
 [5,[5722,31,15966],[5756,6,15883],[5752,22,15965],[5774,7,15875]],
 [5,[5684,14,16103],[5740,5,16164],[5635,17,16150],[5721,3,16211]],
 [5,[5634,1.46,16158],[5646,.1,16150],[5647,1.83,16153],[5658,.0,16149]],
 [5,[5951,9,16281],[5877,2,16206],[5889,5,16272],[5807,1,16206]]
]


func enter(index):
	var d=survey.homes[index]
	body.position=Vector3(front(d,1.64,0.07)[0],d.base+.07,front(d,1.64)[2])
	body.velocity=Vector3.ZERO
	cam.rotation=Vector3(0,atan2(d.vector[0],d.vector[1]),0)
	cam.near=.055
	cam.fov=76.
	walking=true
	manual=true
	spotlight=index

func check_crossings():
	await get_tree().physics_frame
	var errors=[]
	var bars=JSON.parse_string(FileAccess.get_file_as_string("res://shell/crossings.json"))
	for bar in bars:
		for sign_dir in [1.,-1.]:
			var dir=Vector3(cos(bar[2]),0,sin(bar[2]))*sign_dir
			var span=bar[3]*.367+1.26
			var origin=Vector3(bar[0],0,bar[1])-span*dir
			origin.y=site.get_pixel(roundi(origin.x-survey.origin[0]),roundi(origin.z-survey.origin[1])).r+.46
			body.position=origin
			for n in range(38):
				body.velocity=Vector3.DOWN*2.
				body.move_and_slide()
				if body.is_on_floor():break
			var landed=body.is_on_floor()
			for n in range(298):
				body.velocity=dir*2.6+Vector3.DOWN*2.
				body.move_and_slide()
				if (body.position-origin).dot(dir)>=span*2:break
			var travel=(body.position-origin).dot(dir)
			if not landed or travel<span*2 or not body.is_on_floor():
				errors.append([bar[0],sign_dir,travel])
	print("CROSSINGS ",bars.size()*2-errors.size(),"/",bars.size()*2," ",errors)
	get_tree().quit(0 if errors.is_empty() else 1)

func check_doors():
	await get_tree().physics_frame
	var failures=[]
	for i in survey.homes.size():
		var d=survey.homes[i]
		var facing=Vector3(-d.vector[0],0,-d.vector[1])
		var start=Vector3(d.door[0],d.base,d.door[1])
		var span=min(1.34,d.depth)
		var hits=[]
		for j in range(17):
			var q=PhysicsShapeQueryParameters3D.new()
			q.shape=body.get_child(0).shape
			q.exclude=[body.get_rid()]
			q.transform=Transform3D(Basis.IDENTITY,start+facing*lerp(-1.64,span,j/16.)+Vector3.UP*1.126)
			if not get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():hits.append(j)
		if hits:
			failures.append(d.id)
			print("BLOCK ",d.id," ",hits)
	print("DOOR TEST ",76-failures.size(),"/76 ",failures)
	var stuck=[]
	for i in survey.homes.size():
		var d=survey.homes[i]
		var facing=Vector3(-d.vector[0],0,-d.vector[1])
		var origin=Vector3(d.door[0],d.base,d.door[1])
		body.position=origin-facing*1.64+Vector3.UP*.07
		await get_tree().physics_frame
		var success=true
		for sign_dir in [1.,-1.]:
			var reached=false
			for step in range(110):
				body.velocity=facing*2.6*sign_dir+Vector3.DOWN*2.
				body.move_and_slide()
				var travel=(body.position-origin).dot(facing)
				if travel*sign_dir>=min(d.depth*.91,1.29) and abs(body.position.y-d.base)<.35:
					reached=true
					break
			if not reached:
				print("STUCK ",d.id," ",sign_dir," ",body.position-origin)
				success=false
				break
		if not success:stuck.append(d.id)
	print("WALK TEST ",76-stuck.size(),"/76 ",stuck)
	for d in survey.homes:
		if int(d.id) not in [12162,12166]:continue
		# Verify a clear line along the public pavement, past the stoop and bench.
		var lanes=[]
		for spacing in [1.4,1.8,2.2,2.6,3.,3.4]:
			# Walk a full 7.2 m on the cooked surface instead of probing the
			# original bare heightfield under the raised sidewalk.
			var q=front(d,spacing,0.,-3.6)
			var start=Vector3(q[0],d.base+.235,q[2])
			var direction=Vector3(d.vector[1],0,-d.vector[0])
			body.position=start
			for step in range(25):
				body.velocity=Vector3.DOWN*2.
				body.move_and_slide()
				if body.is_on_floor():break
			var clear=body.is_on_floor()
			for step in range(185):
				body.velocity=direction*2.6+Vector3.DOWN*2.
				body.move_and_slide()
				var delta=body.position-start
				if abs(delta.dot(Vector3(d.vector[0],0,d.vector[1])))>.158 or abs(delta.y)>.95:
					clear=false
					break
				if delta.dot(direction)>=7.16:break
			if clear and (body.position-start).dot(direction)>=7.16:lanes.append(spacing)
		if lanes.is_empty():failures.append(d.id)
		print("SIDE ",int(d.id)," clear offsets in metres ",lanes)
	get_tree().quit(0 if failures.is_empty() and stuck.is_empty() else 1)

func add_room_door(item,spec):
	var pivot=Vector3(spec.hinge[0],spec.hinge[2],spec.hinge[1])
	var center=Vector3(spec.center[0],spec.center[2],spec.center[1])
	var solid=AnimatableBody3D.new()
	solid.sync_to_physics=false
	var panel=CollisionShape3D.new()
	panel.shape=BoxShape3D.new()
	panel.shape.size=Vector3(spec.width,spec.get("height",2.06),spec.get("depth",.064))
	solid.add_child(panel)
	add_child(solid)
	var door={"item":item,"solid":solid,"pivot":pivot,"center":center,"yaw":spec.yaw,
		"wheels":[],"turn":spec.turn,"travel":spec.travel,"width":spec.width,"amount":1.0,"goal":1.0}
	door.paired=spec.has("pair")
	door.inward=spec.get("inward",false)
	door.focus=center
	if door.paired:door.focus=Vector3(spec.focus[0],spec.focus[2],spec.focus[1])
	var group_id=spec.get("pair",str(item.name))
	if not door_sets.has(group_id):door_sets[group_id]=[]
	door_sets[group_id].append(door)
	room_doors.append(door)
	for roller in spec.get("rollers",[]):
		var wheel=get_node(roller[0])
		var axis=Vector3(-sin(spec.yaw),0,cos(spec.yaw))
		var pin=Vector3(roller[1][0],roller[1][2],roller[1][1])
		door.wheels.append([wheel,axis,pin,roller[2]])
	pose_door(door,1.,false)

func pose_door(door,fraction,check_player=true,preview=false):
	var k=smoothstep(0.,1.,fraction)
	var rot=Basis(Vector3.UP,door.turn*k)
	var offset=Vector3(cos(door.yaw),0,sin(door.yaw))*door.travel*k
	var delta_pose=Transform3D(rot,door.pivot+offset)
	var hit_pose=delta_pose*Transform3D(Basis(Vector3.UP,-door.yaw),door.center-door.pivot)
	if check_player:
		var local=hit_pose.affine_inverse()*(body.position+Vector3.UP)
		var nearest=Vector2(clampf(local.x,-door.width*.5,door.width*.5),0.)
		if abs(local.y)<2. and nearest.distance_to(Vector2(local.x,local.z))<.46:return false
	if preview:return true
	door.item.transform=delta_pose
	for wheel in door.wheels:
		var spin=Basis(wheel[1],-door.travel*k/wheel[3])
		wheel[0].transform=Transform3D(spin,wheel[2]+offset)
	door.solid.transform=hit_pose
	door.amount=fraction
	return true

func use_room_door():
	var target=null
	var best=1.95
	for leaves in door_sets.values():
		var focus=leaves[0].focus
		var to=focus-(body.position+Vector3.UP)
		if to.length()>best or to.normalized().dot(-cam.global_basis.z)<.28:continue
		var sight=PhysicsRayQueryParameters3D.create(body.position+Vector3.UP*1.38,focus)
		var exclude:Array[RID]=[body.get_rid()]
		for door in leaves:exclude.append(door.solid.get_rid())
		sight.exclude=exclude
		if not get_world_3d().direct_space_state.intersect_ray(sight).is_empty():continue
		target=leaves
		best=to.length()
	if target==null:return false
	for door in target:door.goal=1.-door.goal
	return true

func step_room_doors(delta):
	for leaves in door_sets.values():
		var first=leaves[0]
		if first.goal==first.amount:continue
		var next=move_toward(first.amount,first.goal,delta*(.98 if first.paired else 1.45))
		# Test both swept panels before moving either leaf.
		var blocked=false
		for door in leaves:
			if not pose_door(door,next,true,true):
				blocked=true
				break
		for door in leaves:
			if blocked:door.goal=1.-door.goal
			else:pose_door(door,next,false)

func _unhandled_input(e):
	if e is InputEventKey and e.pressed and not e.echo:
		if pearl and e.keycode==KEY_N:pearl.hour=12. if pearl.hour>18 else 21.
		if walking and e.keycode==KEY_E:
			if use_room_door():return
			for part in mechanisms:
				if part[3]=="carousel" and body.position.distance_to(part[1])<2.16:
					tray_goal+=PI/6.
					return
		if e.keycode==KEY_F or (walking and e.keycode==KEY_TAB):
			enter(posmod(spotlight+(-1 if e.shift_pressed else 1),76))
			return
		if e.keycode==KEY_SPACE or e.keycode==KEY_HOME:walking=false
	super._unhandled_input(e)

func _physics_process(delta):
	if not walking:return
	step_room_doors(delta)
	tray_angle=lerpf(tray_angle,tray_goal,1.-exp(-delta*5.))
	var direction=Vector3(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),0.,float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
	direction=direction.limit_length().rotated(Vector3.UP,cam.rotation.y)
	body.velocity=direction*(5.2 if Input.is_key_pressed(KEY_SHIFT) else 2.6)+Vector3.DOWN*2.
	body.move_and_slide()
	cam.position=body.position+Vector3.UP*1.625
func _process(delta):
	if tide.shader:_update_lamps()
	if pearl:pearl.advance(self,delta)
	if not walking:super._process(delta)
	if manual:
		natural_time+=delta
		weather(natural_time)
		update_lod()
