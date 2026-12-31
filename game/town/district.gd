extends "res://wheat/village.gd"

var plumes = preload("res://town/plume.gd").new()
var daylight_style
var elevation:ImageTexture
var bay_crossing
var grove_script="res://town/coast_grove.gd"
var town_grove=""
var lamps=[]
var pools=[]
var meadow=preload("res://town/meadow.gd").new()
var trail_points=[]
var trail_lights=[]
var last=Vector3.INF
var waterwheel:MeshInstance3D
var bearing:Vector3
var subset=false
var tin_flaps=[]
var weak_lamps=[]
var loose_shade:MeshInstance3D
var clock_time=0.
var rotors=[]
var semaphores=[]
var bay_boats=[]
var tide_seconds=0.
var last_arm_hour=-1.
var woven:ShaderMaterial
var regional:bool
var land_materials:Array[ShaderMaterial]=[]
var turf_meshes:Array[MeshInstance3D]=[]
var sill_lamps:Array[MeshInstance3D]=[]

func activate_turf():
	# Only build a collision surface once a walker is near that roof. Attach
	# beneath the mesh so moving the building moves its walkable lawn too.
	var walker=get_tree().get_first_node_in_group("player")
	if not walker is Node3D:return
	for i in range(turf_meshes.size()-1,-1,-1):
		var patch=turf_meshes[i]
		if walker.global_position.distance_squared_to(patch.global_position)>1600.:continue
		var top=patch.mesh.get_faces()
		# Each skylight is cut through both skins. Include the glazed covers
		# in the same local shape, so an actor cannot fall into the shaft.
		var glass=patch.get_parent().get_node_or_null("Windows")
		if glass:top.append_array(glass.mesh.get_faces())
		solid(patch,top)
		turf_meshes.remove_at(i)


func dim_lamps():
	for row in weak_lamps:
		# Two different slow interruptions. Glass and pool share one envelope.
		var cycle=fposmod(clock_time+row.offset,row.period)
		var strength=.62-.604*smoothstep(.1,.65,cycle)*(1.-smoothstep(.86,1.64,cycle))
		var dark=smoothstep(.12,.62,clampf(1.-sky.day+.18*sky.dusk+.19*sky.rain,0.,1.))
		var power=strength*dark
		var ember=0.
		match row.mode:
			"cracked":power=.78*dark
			"salt":power=.39*dark
			"sand":power=.58*dark
			"warmup":
				var warm=smoothstep(18.53,19.32,sky.hour) if sky.hour>12. else 1.
				ember=1.-warm
				row.light.light_color=Color("c53318").lerp(Color("ffbb70"),warm)
				power=dark*lerpf(.091,.84,warm)
			"oil":
				var flutter=sin(clock_time*5.4+.65*sin(clock_time*3.))+sin(clock_time*8.8)*.42
				row.light.position=row.home+Vector3(.042*flutter,.048*flutter,0.)
				row.light.light_color=Color("ffa052")
				power=dark*(.68+.14*flutter)
			"wind":
				var angle=clock_time*.74+.59*sin(clock_time*1.25)+.19*sin(clock_time*2.15)
				if loose_shade:loose_shade.rotation.y=angle
				row.light.position=row.home+Vector3(-.37*cos(angle),0.,.37*sin(angle))
				power=dark*.76
		if regional and mats.has(row.mat):mats[row.mat].set_shader_parameter("ember",ember)
		row.light.light_energy=power*4.1
		row.light.visible=power>.01 and row.get("near",true)
		if mats.has(row.mat):mats[row.mat].set_shader_parameter("glow",2.5*power)

var month=4
var hands=[]
var beacons=[]
func falling(trees):
	if trees.is_empty() or month!=4:return
	var petal=QuadMesh.new()
	var m=ShaderMaterial.new()
	m.shader=preload("res://town/reg_petals.gdshader")
	petal.material=m
	var rng=RandomNumberGenerator.new()
	rng.seed=4617
	var batch=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.mesh=petal
	batch.instance_count=trees.size()*14
	for i in batch.instance_count:
		var p=trees[i/14]
		var point=Vector3(p[0]+rng.randf_range(-.71,.71)*p[5],p[2]+p[4]*.66,p[1]+rng.randf_range(-.71,.71)*p[5])
		var b=Basis(Vector3.UP,rng.randf_range(-PI,PI)).scaled(Vector3(.044,p[4]*.0088,.043))
		batch.set_instance_transform(i,Transform3D(b,point))
	var patch=MultiMeshInstance3D.new()
	patch.multimesh=batch
	patch.extra_cull_margin=7.
	_scene_quality.scatter(patch)
	patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(patch)

func clock_faces(owner,part,v,n,c,faces):
	for face in faces:
		var pivot=vec(face)-owner.position
		var axis=Vector3(face[3],0.,face[5])
		var vertices=PackedVector3Array()
		var normals=PackedVector3Array()
		var colors=PackedColorArray()
		for i in v.size():
			if (v[i]-pivot).length_squared()<5.:
				vertices.append(v[i]-pivot)
				normals.append(n[i])
				colors.append(c[i])
		if vertices.is_empty():continue # Another building owns this clock.
		assert(vertices.size()==9)
		var needle=attach(owner,part,vertices,normals,colors)
		needle.position=pivot
		hands.append([needle,axis,12. if part=="HourHand" else 1.])

func reflections():
	if not mats.has("Tide"):return
	if float(_scene_quality.number("water","size"))<=0.:
		mats.Tide.set_shader_parameter("count",0)
		return
	var positions=PackedVector3Array()
	if district=="fogport" and not beacons.is_empty():
		var hues=PackedVector3Array()
		var reach=beacons.filter(func(b):return b[0].distance_squared_to(cam.position)<110000.)
		reach.sort_custom(func(a,b):return a[0].distance_squared_to(cam.position)<b[0].distance_squared_to(cam.position))
		for i in mini(16,reach.size()):
			positions.append(reach[i][0])
			hues.append(reach[i][1])
		mats.Tide.set_shader_parameter("count",positions.size())
		mats.Tide.set_shader_parameter("beacon_trails",true)
		positions.resize(16)
		hues.resize(16)
		mats.Tide.set_shader_parameter("hues",hues)
		mats.Tide.set_shader_parameter("lamps",positions)
		return
	var close=lamps.filter(func(p):return p.y<10. and p.distance_squared_to(cam.position)<260100.)
	close.sort_custom(func(a,b):return a.distance_squared_to(cam.position)<b.distance_squared_to(cam.position))
	for i in mini(16,close.size()):positions.append(close[i])
	mats.Tide.set_shader_parameter("count",positions.size())
	positions.resize(16)
	mats.Tide.set_shader_parameter("lamps",positions)


func spring_fog(plumes):
	var styles=[]
	for i in 3:
		var mist=ShaderMaterial.new()
		mist.shader=preload("res://town/spring_mist.gdshader")
		mist.set_shader_parameter("grain",grain)
		mist.set_shader_parameter("kind",i)
		sky.receivers.append(mist)
		var quad=QuadMesh.new()
		quad.material=mist
		quad.size=[Vector2(2.8,4.3),Vector2(7.,5.6),Vector2(31.,6.8)][i]
		styles.append(quad)
	for p in plumes:
		var o=MeshInstance3D.new()
		o.mesh=styles[int(p[3])]
		o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		o.position=Vector3(p[0],p[1]+o.mesh.size.y*.30,p[2])
		o.extra_cull_margin=o.mesh.size.x*.51
		add_child(o)


func surface(key):
	if mats.has(key):return mats[key]
	if daylight_style and key in ["Glass","Pane5"]:
		mats[key]=daylight_style.glass()
		return mats[key]
	var modes={"Asphalt":0,"Paving":1,"Herringbone":2,"Sidewalk":3,"Path":4,"ShellStone":5,"Pebble":6,"PebbleWide":7,"TideStone":8,"Shipboard":9,"SandRoad":10,"SnowDrift":10,"OldPavers":11}
	if district=="snow" and key=="WetSetts":
		var wet=ShaderMaterial.new()
		wet.shader=preload("res://town/wetsetts.gdshader")
		wet.set_shader_parameter("grain",grain)
		mats[key]=wet
		return wet
	if district=="sylvan" and key in ["ElderBark","ElderLeaves","ElderGlow","ElfTrail","ElfFern","ElfPool","ElfCascade","ElfGlimmer","ElfWeir"]:
		var m=ShaderMaterial.new()
		var water=["ElfPool","ElfCascade","ElfGlimmer","ElfWeir"]
		m.shader=preload("res://town/elf_water.gdshader") if key in water else preload("res://town/elder.gdshader")
		m.set_shader_parameter("mode",water.find(key) if key in water else ["ElderBark","ElderLeaves","ElderGlow","ElfTrail","ElfFern"].find(key))
		m.set_shader_parameter("grain",grain)
		if key in water:
			m.set_shader_parameter("elevation",elevation)
			m.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],info.size[0],info.size[1]))
		sky.receivers.append(m)
		mats[key]=m
		return m
	if key in ["CloudBank","SaltMirror","Rink","ChimneyMist"]:
		var vapor=ShaderMaterial.new()
		vapor.shader=preload("res://town/reg_air.gdshader")
		vapor.set_shader_parameter("grain",grain)
		vapor.set_shader_parameter("mode",["CloudBank","SaltMirror","Rink","ChimneyMist"].find(key))
		sky.receivers.append(vapor)
		mats[key]=vapor
		return vapor
	if key in ["ArcadeGlass","Pane5"]:
		var roof=StandardMaterial3D.new()
		roof.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		roof.cull_mode=BaseMaterial3D.CULL_DISABLED
		roof.albedo_color=Color(.66,.88,.97,.32)
		roof.roughness=.29
		mats[key]=roof
		return roof
	if key=="Foothills":
		var edge=ShaderMaterial.new()
		edge.shader=preload("res://town/reg_edge.gdshader")
		edge.set_shader_parameter("grain",grain)
		edge.set_shader_parameter("forest",district=="sylvan")
		mats[key]=edge
		return edge
	if key=="UpperSlope":
		var hill=ShaderMaterial.new()
		hill.shader=preload("res://town/ground.gdshader")
		_register_ground(hill)
		hill.set_shader_parameter("upper_slope",true)
		hill.set_shader_parameter("dem",elevation)
		hill.set_shader_parameter("grain",grain)
		hill.set_shader_parameter("lots",terrain)
		hill.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],info.size[0],info.size[1]))
		mats[key]=hill
		return hill
	if key=="Calcite":
		var chalk=ShaderMaterial.new()
		chalk.shader=preload("res://town/calcite.gdshader")
		chalk.set_shader_parameter("grain",grain)
		mats[key]=chalk
		return chalk
	if district=="onsen" and key in ["Water","HotPool"]:
		var spring=ShaderMaterial.new()
		spring.shader=preload("res://town/mineral.gdshader")
		spring.set_shader_parameter("grain",grain)
		spring.set_shader_parameter("still",key=="HotPool")
		spring.set_shader_parameter("elevation",elevation)
		spring.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],info.size[0],info.size[1]))
		sky.receivers.append(spring)
		mats[key]=spring
		return spring
	if key=="RiceMirror":
		var rice=ShaderMaterial.new()
		rice.shader=preload("res://town/paddy.gdshader")
		rice.set_shader_parameter("grain",grain)
		sky.receivers.append(rice)
		mats[key]=rice
		return rice
	if key=="Tide" or (key=="Water" and (district=="coast" or regional)):
		var sea=ShaderMaterial.new()
		sea.shader=preload("res://town/tide.gdshader")
		if regional and key=="Tide":sea.shader=preload("res://town/lagoon.gdshader")
		sea.set_shader_parameter("grain",grain)
		sea.set_shader_parameter("inland",key=="Water")
		if key=="Water" and district in ["maple","crane","kasa"]:sea.set_shader_parameter("canal",true)
		sea.set_shader_parameter("elevation",elevation)
		sea.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],info.size[0],info.size[1]))
		sky.receivers.append(sea)
		mats[key]=sea
		return sea
	if (district=="coast" or regional) and key not in ["Glass","Water","Leaves","Vegetation","Shrubs","Steam"] and not modes.has(key):
		var painted=ShaderMaterial.new()
		painted.shader=preload("res://town/painted.gdshader")
		painted.set_shader_parameter("grain",grain)
		if daylight_style:
			painted.set_shader_parameter("graded",true)
			daylight_style.bounce_targets.append(painted)
		var finish={"Thatch":17,"GrassSeed":16,"LivingRoof":13,"Sedge":14,"RicePaper":15,"StationPane":12,"Linen":11,"BeaconBrick":8,"BeaconGlass":9,"Copper":10,"RiverSilk":5,"RiverSilkDrop":6,"Stone":1,"Timber":2,"Windows":3,"signallight":3,"PorchLight":4,"lampglass":4,"LampWeakA":4,"LampWeakB":4}.get(key,0)
		painted.set_shader_parameter("finish",finish)
		if key=="Roofs" and district not in ["brine","cloud","kiln","sandpost","snow","breeze","heron","moss","windgrass","coconut","pans"]:painted.set_shader_parameter("finish",7)
		if key in ["Walls","Stone","Timber","Linen","BeaconBrick","BeaconGlass"]:
			painted.set_shader_parameter("street_detail",true)
		if district=="viaduct" and finish==3:painted.set_shader_parameter("rail_town",true)
		if district=="sheaves" and finish==15:painted.set_shader_parameter("quay",true)
		if finish==15:sky.register_glass(painted,1.04)
		if finish==12:sky.register_glass(painted,.87)
		if finish==9:sky.register_glass(painted,1.22)
		if finish==3:sky.register_glass(painted,1.13)
		if finish==4 and not key.begins_with("LampWeak"):sky.register_glass(painted,2.35)
		mats[key]=painted
		return painted
	if district=="oasis" and key=="Water":
		var pond=ShaderMaterial.new()
		pond.shader=preload("res://town/water.gdshader")
		pond.set_shader_parameter("grain",grain)
		pond.set_shader_parameter("elevation",elevation)
		pond.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],info.size[0],info.size[1]))
		mats[key]=pond
		return pond
	if district=="oasis" and key in ["Walls","Mud","Adobe","Sand"]:
		var clay=ShaderMaterial.new()
		clay.shader=preload("res://town/clay.gdshader")
		clay.set_shader_parameter("grain",grain)
		mats[key]=clay
		return clay
	if modes.has(key):
		var mat=ShaderMaterial.new()
		mat.shader=preload("res://town/road.gdshader")
		mat.set_shader_parameter("mode",modes[key])
		if daylight_style:mat.set_shader_parameter("graded",true)
		if district=="onsen" and key=="TideStone":mat.set_shader_parameter("wet_stone",true)
		mat.set_shader_parameter("grain",grain)
		mats[key]=mat
		return mat
	if key in ["Leaves","Vegetation","Shrubs"]:
		var foliage=ShaderMaterial.new()
		foliage.shader=preload("res://town/green.gdshader")
		if daylight_style:foliage.set_shader_parameter("graded",true)
		mats[key]=foliage
		return foliage
	return super.surface({"Kerb":"Stone","lampglass":"PorchLight","signallight":"Windows"}.get(key,key))

func read_data(key):
	return JSON.parse_string(FileAccess.get_file_as_string(folder+key+".json"))

func land():
	var fp=FileAccess.open(folder+"ground.bin",FileAccess.READ)
	var w=int(info.size[0])
	var h=int(info.size[1])
	var lots=Image.create_from_data(w*2,h*2,false,Image.FORMAT_RGB8,block(fp))
	lots.generate_mipmaps()
	terrain=ImageTexture.create_from_image(_scene_quality.fit_texture(lots))
	var samples=block(fp)
	if district == "sheaves":
		bay_crossing = preload("res://town/sheaves_crossing.gd").new()
		bay_crossing.apply(self, samples)
	height_samples=samples.to_float32_array()
	var height=Image.create_from_data(w+1,h+1,false,Image.FORMAT_RF,samples)
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://town/ground.gdshader")
	_register_ground(mat)
	mat.set_shader_parameter("lots",terrain)
	if daylight_style:mat.set_shader_parameter("graded",true)
	mat.set_shader_parameter("sand",district=="oasis")
	mat.set_shader_parameter("canyon",district=="kiln")
	mat.set_shader_parameter("snow_country",district in ["snow","snowgate","kasa","resin"])
	elevation=ImageTexture.create_from_image(height)
	mat.set_shader_parameter("dem",elevation)
	mat.set_shader_parameter("grain",grain)
	mat.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],w,h))
	if district in ["leaf","oasis"]:preload("res://town/wild_margin.gd").attach(self,mat)
	if district=="sylvan":mat.set_shader_parameter("forest",true)
	var patches={}
	for y in range(0,h,128):
		for x in range(0,w,128):
			var span=Vector2i(min(128,w-x),min(128,h-y))
			if not patches.has(span):
				var p=PlaneMesh.new()
				p.size=span
				p.subdivide_width=span.x-1
				p.subdivide_depth=span.y-1
				p.material=mat
				patches[span]=p
			var patch=MeshInstance3D.new()
			patch.mesh=patches[span]
			patch.position=Vector3(info.origin[0]+x+span.x*.5,0.,info.origin[1]+y+span.y*.5)
			patch.custom_aabb=AABB(Vector3(-span.x*.5,-250,-span.y*.5),Vector3(span.x,1350,span.y))
			patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(patch)

func unpack_stream(key,meta):
	for i in meta.streams.size():
		var fp=FileAccess.open(folder+key+("%02d.bin"%i),FileAccess.READ)
		for row in meta.streams[i]:
			var id=int(row[1])
			var part=str(row[0])
			var stream_start = fp.get_position()
			var v=block(fp).to_vector3_array()
			var n=block(fp).to_vector3_array()
			var c=block(fp).to_color_array()
			var idx=block(fp).to_int32_array()
			if district=="star" and key=="yards" and i==0 and stream_start==6083447:
				preload("res://town/star_plaza.gd").lower_sill(v)
			if key in ["houses","town_traffic"]:
				var adjusted=village_wear.preview(folder+key+("%02d.bin"%i),stream_start,v,n,c)
				if adjusted:
					v=adjusted[0]
					n=adjusted[1]
					c=adjusted[2]
			if part == "Marking" or (district == "onsen" and part in ["traffic", "lampglass"]) or (district == "crane" and part in ["Pebble", "Paving", "Stone", "Timber", "traffic"]):
				var moved = tactile_fit.mark(folder + key + ("%02d.bin" % i), stream_start, v, n)
				if moved:
					v = moved[0]
					n = moved[1]
			if bay_crossing:
				var shared = bay_crossing.read(self, key + ("%02d" % i), stream_start)
				if shared:
					v = shared[0]
					n = shared[1]
					c = shared[2]
			if part=="RiverCrown":
				if town_grove:continue
				part="Shrubs"
			var owner=self
			if id:
				owner=homes[str(0 if id==-1 else id)]
				v=owner.transform.affine_inverse()*v
			if part in ["GrassSeed","RiceSeed"]:
				meadow.sow(self,v,c,surface("GrassSeed"),part=="RiceSeed")
				continue
			if part=="MinuteHand" or part=="HourHand":
				clock_faces(owner,part,v,n,c,meta.clocks)
				continue
			if month!=4 and district=="cherry":
				if part=="Petal":continue
				if part=="Blossom":c.fill(Color("80ac68"))
			if part=="Semaphore":
				var signal_data=meta.arms[str(id)]
				var pivot=vec(signal_data)-owner.position
				var arm=attach(owner,part,Transform3D(Basis.IDENTITY,-pivot)*v,n,c,idx if idx.size() else null)
				arm.position=pivot
				if not signal_data[7]:
					semaphores.append([arm,Vector3(signal_data[3],0,signal_data[5]),signal_data[6],-1.])
				continue
			if part=="LooseShade":
				var axis=weak_lamps[0].home
				v=Transform3D(Basis.IDENTITY,-axis)*v
				loose_shade=attach(owner,part,v,n,c,idx if idx.size() else null)
				loose_shade.position=axis
				continue
			if part=="HingeTin":
				var pivot=Vector3(0,3.47,0)
				var angle=info.anchors[str(id)][5]
				v=Transform3D(Basis.IDENTITY,-pivot)*v
				var tin=attach(owner,part,v,n,c)
				tin.position=pivot
				tin_flaps.append([tin,Vector3(cos(angle),0,sin(angle))])
				continue
			if part.begins_with("Sails_"):
				var rotor_data=meta.rotors[part]
				var hub=vec(rotor_data)
				v=Transform3D(Basis.IDENTITY,-hub)*v
				var blades=attach(owner,part,v,n,c)
				blades.position=hub
				rotors.append([blades,Vector3(rotor_data[3],0.,rotor_data[4]),rotor_data[5]])
				continue
			if part=="MillWheel":
				var hub=vec(meta.wheel.center)
				bearing=vec(meta.wheel.axis).normalized()
				v=Transform3D(Basis.IDENTITY,-hub)*v
				waterwheel=attach(owner,part,v,n,c)
				waterwheel.position=hub
				continue
			var o=attach(owner,part,v,n,c if c.size() else null,idx if idx.size() else null)
			if district=="antler" and part=="LivingRoof" and meta.get("turf",{}).has(str(id)):
				turf_meshes.append(o)
			if district=="antler" and part=="PorchLight" and meta.get("turf",{}).has(str(id)):
				sill_lamps.append(o)
			if part=="BayBoat":bay_boats.append([o,id*.77])
			if district=="sheaves" and (id or part=="Paint"):o.layers=1|16384
			if part in ["ElfWeir","ElfTrail","ElfPool","ElfCascade","ElfGlimmer","ElderLeaves","ElderGlow","RiceMirror","ArcadeGlass","CloudBank","SaltMirror","Rink","WetSetts","SandRoad","OldPavers","Asphalt","Sidewalk","Path","Paving","Marking","Herringbone","Drain","Tide","ShellStone","Pebble","PebbleWide","TideStone","Shipboard"]:
				o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		assert(fp.get_position()==fp.get_length())

func grove(trees):
	var options=OS.get_cmdline_user_args()
	if not options.has("--legacy-look") and not options.has("--legacy-leaves"):
		if district=="coast":grove_script="res://look/grove.gd"
		if district!="coast":town_grove="res://look/grove_town.gd"
	if daylight_style or town_grove or grove_script=="res://look/grove.gd":
		tree_exiting.connect(preload("res://look/grove.gd").release, CONNECT_ONE_SHOT)
	var seaside=load(grove_script).new() if district=="coast" else null
	var flowering=district in ["maple","crane","cherry","fogport"]
	if regional or town_grove:
		seaside=load(town_grove).new() if town_grove else preload("res://town/spring_grove.gd").new() if flowering else load("res://town/reg_grove.gd").new()
		if district=="sylvan" and not town_grove:seaside=preload("res://town/elf_grove.gd").new()
		seaside.month=month
	var fruit=load("res://town/oasis_fruit.gd").new() if district=="oasis" else null
	var desert=preload("res://town/reg_grove.gd").new() if district=="oasis" else null
	var spring: ShaderMaterial
	if flowering and month==4:
		spring=ShaderMaterial.new()
		spring.shader=preload("res://town/spring.gdshader")
		spring.set_shader_parameter("grain",grain)
	var cells={}
	for row in trees:
		var k=str(row[3])
		if preload("res://look/grove_town.gd").workshop(row[0],row[1],row[5]):continue
		var pos=Vector3(row[0],row[2]-.035,row[1])
		var variant=posmod(hash(pos),4)
		var index="%s-%d-%d-%d"%[k,variant,floori(pos.x/125.),floori(pos.z/125.)]
		if not cells.has(index):cells[index]=[k,variant,[]]
		cells[index][2].append([pos,row[4],row[5]])
	for group in cells.values():
		var k={"redmaple":"orange_t","fruit":"fr_apple","old":"round","young":"round","linden":"round"}.get(group[0],group[0])
		for lod in 2:
			var model: ArrayMesh
			if seaside:
				model=seaside.model(crops,group[0],group[1],lod==1)
			elif desert and k=="acacia":
				model=desert.model(crops,k,group[1],lod==1)
			elif fruit and k in ["date","pomegranate"]:
				model=fruit.model(crops,k,group[1],lod==1)
			else:
				model=crops._tree_mesh(k,group[1],lod==1)
			var batch=MultiMesh.new()
			batch.transform_format=MultiMesh.TRANSFORM_3D
			batch.mesh=model
			batch.use_colors=true
			batch.instance_count=group[2].size()
			for i in batch.instance_count:
				var r=group[2][i]
				var basis=Basis(Vector3.UP,0. if k in ["windpine","windleaf","cloudtree"] else (hash(r[0])%360)*.0174533).scaled(Vector3(r[2],r[1]/max(.1,model.get_aabb().end.y),r[2]))
				batch.set_instance_transform(i,Transform3D(basis,r[0]))
				batch.set_instance_color(i,Color("dee8c8").lerp(Color.WHITE,posmod(hash(r[0]),97)/96.))
			var patch=MultiMeshInstance3D.new()
			patch.multimesh=batch
			if spring and k=="sakura" and not town_grove:patch.material_override=spring
			_scene_quality.distance(patch,"scenery",164. if lod else 0.,0. if lod else 164.)
			patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			add_child(patch)

func _register_ground(mat:ShaderMaterial):
	land_materials.append(mat)
	mat.set_shader_parameter("ground_layers",_scene_quality.number("scenery","ground"))

func _town_settings(keys:Array):
	if "scenery" in keys:
		for mat in land_materials:
			mat.set_shader_parameter("ground_layers",_scene_quality.number("scenery","ground"))
	if "water" in keys and reflected_eye:reflect_quay()
	if "lamps" in keys or "water" in keys:
		last=Vector3.INF
		nearby()
		dim_lamps()

# Emitting bulbs, shopfronts and their opening schedules are independent
# of the nearest real light sources illuminating the scene.
func trim_lights(active:Array):
	var allowed=ceili(active.size()*_scene_quality.amount("lamps"))
	if allowed>=active.size():return
	var eye=cam.global_position
	active.sort_custom(func(a,b):return a.global_position.distance_squared_to(eye)<b.global_position.distance_squared_to(eye))
	for i in range(allowed,active.size()):active[i].visible=false

func _pool_lights(group:Array, points:Array):
	var allowed=ceili(mini(group.size(),points.size())*_scene_quality.amount("lamps"))
	for i in group.size():
		var source:Light3D=group[i]
		source.set_meta("town_pool_active",i<allowed)
		source.visible=i<allowed and source.light_energy>.01
		if i<allowed:source.position=points[i]

var rooms
func nearby():
	if rooms:rooms.focus(cam.global_position)
	if cam.position.distance_squared_to(last)<9.:return
	last=cam.position
	reflections()
	var closest=[]
	for a in lamps:
		if a.distance_squared_to(last)<2601.:closest.append(a)
	closest.sort_custom(func(a,b):return a.distance_squared_to(last)<b.distance_squared_to(last))
	if district=="onsen" and mats.has("Water"):
		var glow=PackedVector3Array()
		for i in mini(8,closest.size()):glow.append(closest[i])
		mats.Water.set_shader_parameter("count",glow.size() if float(_scene_quality.number("water","size"))>0. else 0)
		glow.resize(8)
		mats.Water.set_shader_parameter("lamps",glow)
	_pool_lights(pools,closest)
	if not weak_lamps.is_empty():
		var ranked=weak_lamps.duplicate()
		ranked.sort_custom(func(a,b):return a.home.distance_squared_to(last)<b.home.distance_squared_to(last))
		var count=ceili(ranked.size()*_scene_quality.amount("lamps"))
		for i in ranked.size():ranked[i].near=i<count

	if not trail_lights.is_empty():
		var points=trail_points.duplicate()
		for lamp in sill_lamps:
			if lamp.global_position.distance_squared_to(last)<8100.:
				points.append(lamp.to_global(lamp.get_aabb().get_center())-Vector3.UP*.044)
		points.sort_custom(func(a,b):return a.distance_squared_to(last)<b.distance_squared_to(last))
		_pool_lights(trail_lights,points.filter(func(point):return last.distance_squared_to(point)<4900.))

func forest_light():
	var light=MeshInstance3D.new()
	var quad=QuadMesh.new()
	quad.size=Vector2(2,2)
	var haze=ShaderMaterial.new()
	haze.shader=preload("res://town/elf_light.gdshader")
	haze.render_priority=91
	haze.set_shader_parameter("grain",grain)
	sky.receivers.append(haze)
	quad.material=haze
	light.mesh=quad
	light.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	light.extra_cull_margin=9000.
	cam.add_child(light)

func _ready():
	for option in OS.get_cmdline_user_args():
		if option.begins_with("--month="):month=clampi(int(option.get_slice("=",1)),1,12)
	regional=district not in ["leaf","oasis","coast"]
	folder="res://town/"+district+"/"
	info=read_data("earth")
	info.shots=read_data("views")
	if regional and not OS.get_cmdline_user_args().has("--survey"):
		# Public tour stops are reviewed angles. Keep diagnostic probes available separately.
		var tours=JSON.parse_string(FileAccess.get_file_as_string("res://town/itinerary.json"))
		var stops={}
		for key in tours.get(district,[]):
			if info.shots.has(key):stops[key]=info.shots[key]
		if not stops.is_empty():info.shots=stops
	var noise=FastNoiseLite.new()
	noise.frequency=.21
	grain.noise=noise
	grain.seamless=true
	_scene_quality.screen(get_viewport())
	_scene_quality.changed.connect(_town_settings)
	add_child(cam)
	cam.near=.23
	cam.far=4600.
	add_child(sky)
	sky.setup(cam)
	_scene_quality.sun(sky.sun,125.)
	sky.sun.light_angular_distance=0.
	sky.sun.shadow_bias=.018
	sky.sun.shadow_normal_bias=.28
	sky.sun.directional_shadow_pancake_size=72.
	sky.env.tonemap_exposure=.72
	sky.env.ssao_radius=1.45
	sky.env.ssao_intensity=2.64
	_scene_quality.air(sky.env,district=="coast" or regional,true)
	sky.process_priority=-1
	if district in ["coast","cherry","snow","fogport","oldcity","maple"] and not OS.get_cmdline_user_args().has("--legacy-look"):
		daylight_style=preload("res://look/style.gd").new()
		daylight_style.setup(sky,district)
	add_child(crops)
	land()
	if district=="sylvan":forest_light()
	unpack_stream("earth",info)
	var args=OS.get_cmdline_user_args()
	subset=args.has("--base-only")
	for key in ["streets","town_traffic","houses","yards","leaves","fixtures"]:
		if subset and key=="houses":break
		if key=="houses" and info.get("ground_only",false):continue
		var metadata=read_data(key)
		if key=="fixtures" and district=="onsen":
			spring_fog(metadata.vapor)
			for p in metadata.lanterns:lamps.append(Vector3(p[0],p[1],p[2]))
		if key=="fixtures" and district=="antler":
			for item in metadata.low_lights:trail_points.append(Vector3(item[0],item[2],item[1]))
			for i in mini(16,trail_points.size()):
				var beam=SpotLight3D.new()
				beam.rotation.x=-PI/2.
				beam.spot_range=2.65
				beam.spot_angle=74.
				beam.light_color=Color("ffda99")
				add_child(beam)
				beam.set_meta("town_pool_active",false)
				sky.register_light(beam,1.68)
				trail_lights.append(beam)
		if key=="houses":
			info.anchors=metadata.anchors
			if district=="antler":
				load("res://town/antler_lamps.gd").install(self,metadata.get("antler_lamps",[]))
				for p in metadata.get("tower_lights",[]):trail_points.append(Vector3(p[0],p[2],p[1]))
			for light in metadata.get("canal_lights",[]):
				var tint=Color(light[3])
				beacons.append([Vector3(light[0],light[2],light[1]),Vector3(tint.r,tint.g,tint.b)])
			for id in info.anchors:
				var home=Node3D.new()
				home.position=vec(info.anchors[id])
				home.name="Building_"+id
				homes[id]=home
				add_child(home)
			if district=="antler" and homes.has("336"):
				preload("res://town/deer_step.gd").install(homes["336"])
			if district in ["snow","kasa"]:
				for row in metadata.get("chimneys",[]):
					var home=homes[str(int(row[0]))]
					plumes.mount(home,plumes.outlet(district,row)-home.position)
			elif metadata.get("chimneys",[]).size():
				var sheet=QuadMesh.new()
				sheet.size=Vector2(2.2,3.8)
				sheet.material=surface("ChimneyMist")
				for row in metadata.chimneys:
					var owner=homes[str(int(row[0]))]
					var smoke=MeshInstance3D.new()
					smoke.mesh=sheet
					smoke.position=Vector3(row[1],row[3]+1.84,row[2])-owner.position
					smoke.rotation=Vector3(PI,.4,0.)
					smoke.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					owner.add_child(smoke)
			if metadata.get("shutters",[]).size():
				woven=ShaderMaterial.new()
				woven.shader=preload("res://town/weave.gdshader")
				sky.register_glass(woven,1.44)
				preload("res://town/louvres.gd").new().build(homes,metadata.shutters,woven)
		if key=="leaves":
			for item in metadata.get("lamps",[]):lamps.append(Vector3(item[0],item[2],item[1]))
			grove(metadata.trees)
			if town_grove and metadata.has("river_tips"):
				preload("res://look/grove_town.gd").river(self,metadata.river_tips)
			if district=="cherry":falling(metadata.street_sakura)
			crops.weather(Vector2(.85,.53),0.)
		if key=="town_traffic":
			for item in metadata.get("wear",[]):
				if item.state not in ["weakA","weakB"]:continue
				var light=OmniLight3D.new()
				light.light_color=Color("ffbf7c")
				light.omni_range=8.2
				light.position=Vector3(item.x,item.h,item.y)
				add_child(light)
				var a=item.state=="weakA"
				_scene_quality.lamp(light,false)
				weak_lamps.append({"light":light,"mode":item.get("mode","fault"),"home":light.position,"mat":"LampWeakA" if a else "LampWeakB","period":12.6 if a else 17.1,"offset":0. if a else 6.7})
			for index in metadata.lamps.size():
				var point:Vector3=village_wear.place_lamp(district,index,metadata.lamps[index])
				if district=="onsen" and Vector2(point.x,point.z).distance_to(Vector2(23071.5,7026.5))<.01:
					point+=Vector3(1.13,.18951,.47)
				lamps.append(point)
			for i in 16:
				var lamp=OmniLight3D.new()
				lamp.light_color=Color("ffcc88")
				lamp.omni_range=9.4
				add_child(lamp)
				lamp.set_meta("town_pool_active",false)
				sky.register_light(lamp,4.1)
				pools.append(lamp)
		unpack_stream(key,metadata)
		print(key," ",metadata.faces)
	if district=="sheaves" and mats.has("Tide"):make_reflection()
	if district=="coast" and daylight_style and not args.has("--plain-lane"):
		preload("res://look/street.gd").new().build(self)
	if not subset and FileAccess.file_exists("res://town/interior_data/"+district+".bin"):
		rooms=load("res://town/interiors.gd").new()
		rooms.setup(self,district)
	frame("Boulevard" if info.shots.has("Boulevard") else info.shots.keys()[0])
	preview=args.has("--photos") or args.has("--tour")
	if preview:
		if args.has("--tour"):tour()
		else:photos()

func frame(key):
	super.frame(key)
	if key=="StreetNight":
		sky.hour=19.05
		sky.advance(0.)
	if district=="oasis" and key not in ["Night","StreetNight"]:
		sky.hour=16.56 if key not in ["Dusk","Shade"] else 17.43
		sky.advance(0.)
	if district=="coast":
		if key in ["Weak","WeakLow"]:clock_time=.76 if key=="WeakLow" else 2.9
		sky.hour=20.1 if key in ["Night","Weak","WeakLow","StreetNight","SeaLights","RustNight"] else (9.65 if key in ["Ice","Tiles","Market","Pier","Tower","Beach","Mended"] else 14.45)
		sky.advance(0.)
		dim_lamps()
	if regional:
		if district in ["maple","crane","cherry","fogport"]:
			cam.fov=44. if key in ["Stakes","Harbour","Tide","Roofline","HillDusk","Birds"] else 55.
		sky.hour=20.05 if key.ends_with("Night") else (17.69 if key.ends_with("Dusk") else 14.21)
		if key.ends_with("Dawn"):sky.hour=6.67
		sky.advance(0.)
	if key=="Lights":
		sky.hour=18.8
		sky.advance(0.)
	cam.near=lerpf(.14,2.,smoothstep(58.,176.,clearance()))
	nearby()

var reflected_eye: Camera3D

func reflect_quay():
	if not reflected_eye or not cam:return
	var vp=reflected_eye.get_viewport()
	var span=get_viewport().get_visible_rect().size
	var width=roundi(736.*float(_scene_quality.number("water","size")))
	if width>0:vp.size=Vector2i(width,maxi(1,roundi(width*span.y/maxf(1.,span.x))))
	var strength=(1.-smoothstep(95.,148.,cam.position.y))*smoothstep(14645.,14735.,cam.position.z)
	var active=width>0 and strength>0. and cam.projection==Camera3D.PROJECTION_PERSPECTIVE
	vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS if active else SubViewport.UPDATE_DISABLED
	mats.Tide.set_shader_parameter("bay",strength if active else 0.)
	if not active:return
	reflected_eye.fov=cam.fov
	var flip=Vector3(1,-1,1)
	reflected_eye.global_position=cam.global_position*flip
	reflected_eye.global_basis=Basis(cam.global_basis.x*flip,-cam.global_basis.y*flip,cam.global_basis.z*flip)

func make_reflection():
	# Only boat frames, boats and homes. Water never samples its own viewport.
	var vp=SubViewport.new()
	vp.world_3d=get_viewport().world_3d
	vp.transparent_bg=true
	vp.positional_shadow_atlas_size=0 # quality: ok - offscreen boat reflection has no positional lights.
	add_child(vp)
	reflected_eye=Camera3D.new()
	reflected_eye.cull_mask=16384
	reflected_eye.far=502.
	vp.add_child(reflected_eye)
	reflected_eye.current=true
	mats.Tide.set_shader_parameter("huts",vp.get_texture())

func _process(dt):
	super._process(dt)
	if not turf_meshes.is_empty():activate_turf()
	if reflected_eye:reflect_quay()
	if not preview and not bay_boats.is_empty():
		tide_seconds+=dt
		for boat in bay_boats:
			boat[0].position.y=.04*sin(tide_seconds*1.62+boat[1])
	var altitude=clearance()
	cam.near=lerpf(.14,2.,smoothstep(58.,176.,altitude))
	if not semaphores.is_empty() and sky.hour!=last_arm_hour:
		last_arm_hour=sky.hour
		for arm in semaphores:
			var start=arm[2] if sky.hour>12. else arm[2]-11.4
			var down=smoothstep(start,start+.057,sky.hour)
			if sky.hour<=12.:down=1.-down
			var angle=down*1.169
			if is_equal_approx(arm[3],angle):continue
			arm[0].basis=Basis(arm[1],angle)
			arm[3]=angle
	for hand in hands:
		var hour=sky.hour+7./60. if district=="fogport" else sky.hour
		hand[0].basis=Basis(hand[1],-TAU*hour/hand[2])
	if woven:woven.set_shader_parameter("opening",smoothstep(.17,.94,sky.day))
	for assembly in rotors:
		assembly[0].rotate(assembly[1],dt*assembly[2])
	if district=="coast" or regional:
		if not preview or OS.get_cmdline_user_args().has('--tour'):clock_time+=dt
		dim_lamps()
		sky.env.ambient_light_color=Color("8ca7ee").lerp(Color("e0e9ff"),sky.day)
		sky.env.ambient_light_energy=lerpf(.265,.434,sky.day)
		sky.env.ssao_intensity=1.34
		var mist=lerpf(.00094,.00032,smoothstep(13.,52.,altitude))
		if district in ["antler","sheaves","kasa"]:mist+=.0015*(1.-smoothstep(.3,2.1,abs(sky.hour-6.6)))
		if district=="fogport":mist+=.00186*(1.-smoothstep(16.,34.,altitude))*(1.-smoothstep(.36,.64,sky.day))
		sky.env.fog_density=lerpf(mist,.000051,smoothstep(58.,150.,altitude))
		sky.env.tonemap_exposure=lerpf(1.04,.66,sky.day)
		sky.sun.light_energy*=.87
		sky.env.glow_intensity=.31
		if district=="sylvan":
			var high=smoothstep(160.,680.,altitude)
			var far=smoothstep(600.,1400.,cam.position.distance_to(Vector3(2970,100,3870)))
			sky.env.fog_density=lerpf(.00134,.000054,max(high,far))
			sky.env.fog_light_color=Color("214477").lerp(Color("8ad9ca"),sky.day)
			sky.env.fog_sky_affect=.28
			sky.env.ambient_light_color=Color("63afe5").lerp(Color("a3dfdc"),sky.day)
			sky.env.ambient_light_energy=lerpf(.32,.6,sky.day)
			sky.env.glow_intensity=.73
			if mats.has("ElfTrail"):
				var player=get_tree().get_first_node_in_group("player")
				if player is Node3D:mats.ElfTrail.set_shader_parameter("visitor",player.global_position)
				else:mats.ElfTrail.set_shader_parameter("visitor",Vector3(0.,-500.,0.))
			sky.env.tonemap_exposure=lerpf(.98,.635,sky.day)
			cam.far=8700.
	if daylight_style:daylight_style.apply(sky,altitude)
	for flap in tin_flaps:
		var gust=.5+.32*sin(clock_time*1.61)+.18*cos(clock_time*2.49)
		var lift=clampf(.034+.482*gust*gust+.042*sky.rain,0.,.56)
		flap[0].basis=Basis(flap[1],lift)
	if waterwheel:waterwheel.rotate(bearing,dt*.22)
	if not preview:nearby()
