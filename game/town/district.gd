extends "res://wheat/village.gd"

var elevation:ImageTexture
var lamps=[]
var pools=[]
var last=Vector3.INF
var waterwheel:MeshInstance3D
var bearing:Vector3
var subset=false

func surface(key):
	if mats.has(key):return mats[key]
	var modes={"Asphalt":0,"Paving":1,"Herringbone":2,"Sidewalk":3,"Path":4}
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
		mat.set_shader_parameter("grain",grain)
		mats[key]=mat
		return mat
	if key in ["Leaves","Vegetation","Shrubs"]:
		var foliage=ShaderMaterial.new()
		foliage.shader=preload("res://town/green.gdshader")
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
	terrain=ImageTexture.create_from_image(lots)
	var height=Image.create_from_data(w+1,h+1,false,Image.FORMAT_RF,block(fp))
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://town/ground.gdshader")
	mat.set_shader_parameter("lots",terrain)
	mat.set_shader_parameter("sand",district=="oasis")
	elevation=ImageTexture.create_from_image(height)
	mat.set_shader_parameter("dem",elevation)
	mat.set_shader_parameter("grain",grain)
	mat.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],w,h))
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
			patch.custom_aabb=AABB(Vector3(-span.x*.5,-250,-span.y*.5),Vector3(span.x,800,span.y))
			patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(patch)

func unpack_stream(key,meta):
	for i in meta.streams.size():
		var fp=FileAccess.open(folder+key+("%02d.bin"%i),FileAccess.READ)
		for row in meta.streams[i]:
			var id=int(row[1])
			var part=str(row[0])
			var v=block(fp).to_vector3_array()
			var n=block(fp).to_vector3_array()
			var c=block(fp).to_color_array()
			var idx=block(fp).to_int32_array()
			var owner=self
			if id:
				owner=homes[str(id)]
				v=owner.transform.affine_inverse()*v
			if part=="MillWheel":
				var hub=vec(meta.wheel.center)
				bearing=vec(meta.wheel.axis).normalized()
				v=Transform3D(Basis.IDENTITY,-hub)*v
				waterwheel=attach(owner,part,v,n,c)
				waterwheel.position=hub
				continue
			var o=attach(owner,part,v,n,c if c.size() else null,idx if idx.size() else null)
			if part in ["Asphalt","Sidewalk","Path","Paving","Marking","Herringbone","Drain"]:
				o.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		assert(fp.get_position()==fp.get_length())

func grove(trees):
	var fruit=load("res://town/oasis_fruit.gd").new() if district=="oasis" else null
	var cells={}
	for row in trees:
		var k=str(row[3])
		var pos=Vector3(row[0],row[2]-.035,row[1])
		var variant=posmod(hash(pos),4)
		var index="%s-%d-%d-%d"%[k,variant,floori(pos.x/125.),floori(pos.z/125.)]
		if not cells.has(index):cells[index]=[k,variant,[]]
		cells[index][2].append([pos,row[4],row[5]])
	for group in cells.values():
		var k={"redmaple":"orange_t","fruit":"fr_apple","old":"round","young":"round","linden":"round"}.get(group[0],group[0])
		for lod in 2:
			var model=fruit.model(crops,k,group[1],lod==1) if k in ["date","pomegranate"] else crops._tree_mesh(k,group[1],lod==1)
			var batch=MultiMesh.new()
			batch.transform_format=MultiMesh.TRANSFORM_3D
			batch.mesh=model
			batch.use_colors=true
			batch.instance_count=group[2].size()
			for i in batch.instance_count:
				var r=group[2][i]
				var basis=Basis(Vector3.UP,(hash(r[0])%360)*.0174533).scaled(Vector3(r[2],r[1]/max(.1,model.get_aabb().end.y),r[2]))
				batch.set_instance_transform(i,Transform3D(basis,r[0]))
				batch.set_instance_color(i,Color("dee8c8").lerp(Color.WHITE,posmod(hash(r[0]),97)/96.))
			var patch=MultiMeshInstance3D.new()
			patch.multimesh=batch
			patch.visibility_range_begin=164. if lod else 0.
			patch.visibility_range_end=0. if lod else 164.
			patch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			add_child(patch)

func nearby():
	if cam.position.distance_squared_to(last)<9.:return
	last=cam.position
	var closest=[]
	for a in lamps:
		if a.distance_squared_to(last)<2601.:closest.append(a)
	closest.sort_custom(func(a,b):return a.distance_squared_to(last)<b.distance_squared_to(last))
	for i in pools.size():
		pools[i].visible=i<closest.size()
		if pools[i].visible:pools[i].position=closest[i]

func _ready():
	folder="res://town/"+district+"/"
	info=read_data("earth")
	info.shots=read_data("views")
	var noise=FastNoiseLite.new()
	noise.frequency=.21
	grain.noise=noise
	grain.seamless=true
	get_viewport().msaa_3d=Viewport.MSAA_4X
	add_child(cam)
	cam.near=.23
	cam.far=4600.
	add_child(sky)
	sky.setup(cam)
	sky.sun.directional_shadow_max_distance=125.
	sky.sun.light_angular_distance=0.
	sky.sun.shadow_bias=.018
	sky.sun.shadow_normal_bias=.28
	sky.sun.directional_shadow_pancake_size=72.
	sky.env.tonemap_exposure=.72
	sky.env.ssao_radius=1.45
	sky.env.ssao_intensity=2.64
	sky.env.glow_enabled=false
	sky.process_priority=-1
	add_child(crops)
	land()
	unpack_stream("earth",info)
	var args=OS.get_cmdline_user_args()
	subset=args.has("--base-only")
	for key in ["streets","town_traffic","houses","yards","leaves","fixtures"]:
		if subset and key=="houses":break
		var metadata=read_data(key)
		if key=="houses":
			info.anchors=metadata.anchors
			for id in info.anchors:
				var home=Node3D.new()
				home.position=vec(info.anchors[id])
				home.name="Building_"+id
				homes[id]=home
				add_child(home)
		if key=="leaves":
			grove(metadata.trees)
			crops.weather(Vector2(.85,.53),0.)
		if key=="town_traffic":
			for item in metadata.lamps:lamps.append(Vector3(item[0],item[2],item[1]))
			for i in 16:
				var lamp=OmniLight3D.new()
				lamp.light_color=Color("ffcc88")
				lamp.omni_range=9.4
				add_child(lamp)
				sky.register_light(lamp,4.1)
				pools.append(lamp)
		unpack_stream(key,metadata)
		print(key," ",metadata.faces)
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
	if key=="Lights":
		sky.hour=18.8
		sky.advance(0.)
	cam.near=2. if cam.position.y>150. else .17
	nearby()

func _process(dt):
	super._process(dt)
	if waterwheel:waterwheel.rotate(bearing,dt*.22)
	if not preview:nearby()
