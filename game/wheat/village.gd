extends Node3D
var _scene_quality=preload("res://quality/access.gd").current()
## One metre per map unit. Each home owns its attachments and collider
## relative to its first surveyed part. Only stable IDs identify buildings.
@export var district:String=""
var folder:String
var village_wear = preload("res://terrain/places/wear.gd").new()
var tactile_fit = preload("res://terrain/places/street_fix.gd").new(true)
var info:Dictionary
var homes:Dictionary={}
var wheat_rooms
var wheat_entries = preload("res://wheat/entry_leaves.gd").new()
var mats:Dictionary={}
var cam:=Camera3D.new()
var sky=preload("res://kit/climate.gd").new()
var crops=preload("res://wheat/crops.gd").new()
var terrain:ImageTexture
var height_samples:PackedFloat32Array

# Altitude above the local triangle, including when the camera leaves a low
# street for a high plateau. Absolute sea level is not a camera distance.
func clearance() -> float:
	if height_samples.is_empty():return cam.position.y
	var width=int(info.size[0])
	var depth=int(info.size[1])
	var x=clampf(cam.position.x-info.origin[0],0.,width)
	var z=clampf(cam.position.z-info.origin[1],0.,depth)
	var i=mini(int(x),width-1)
	var j=mini(int(z),depth-1)
	var k=j*(width+1)+i
	var a=height_samples[k]
	var b=height_samples[k+1]
	var c=height_samples[k+width+1]
	var d=height_samples[k+width+2]
	var u=x-i
	var v=z-j
	return cam.position.y-(a+(b-a)*u+(c-a)*v+(a+d-b-c)*maxf(0.,u+v-1.))

var grain:=NoiseTexture2D.new()
var rotor:MeshInstance3D
var axle:Vector3
var shaft:Vector3
var preview:=false
var view_index=0

func block(fp:FileAccess):
	var n=fp.get_32()
	var count=fp.get_32()
	if n==0:
		fp.get_buffer(count)
		return PackedByteArray()
	var decoded=fp.get_buffer(count).decompress(n,FileAccess.COMPRESSION_DEFLATE)
	assert(decoded.size()==n)
	return decoded

func vec(v):
	return Vector3(v[0],v[1],v[2])

func surface(key):
	if mats.has(key):return mats[key]
	if key.begins_with("Panel_"):
		var spec=key.split("_")
		var tile=ShaderMaterial.new()
		tile.shader=preload("res://town/village_panels.gdshader")
		tile.set_shader_parameter("grain",grain)
		tile.set_shader_parameter("pitch",Vector2(float(spec[1]),float(spec[2]))*.001)
		tile.set_shader_parameter("joint",float(spec[3])*.001)
		var tint=Color(spec[4])
		tile.set_shader_parameter("mortar",Vector3(tint.r,tint.g,tint.b))
		mats[key]=tile
		return tile
	if key=="Glass":
		var glass=StandardMaterial3D.new()
		glass.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		glass.albedo_color=Color(.57,.81,.93,.29)
		glass.roughness=.17
		glass.cull_mode=BaseMaterial3D.CULL_DISABLED
		mats[key]=glass
		return glass
	var mode={"Land":0,"Cobbles":1,"Foot":1,"Walk":2,"Highway":3,"Roofs":4,"Shrubs":5,"Stone":6,"Timber":7,"Walls":8,"Windows":9,"PorchLight":10,"Water":11,"Straw":12}.get(key,13)
	var m=ShaderMaterial.new()
	m.shader=preload("res://wheat/morning.gdshader")
	m.set_shader_parameter("mode",mode)
	m.set_shader_parameter("noise_map",grain)
	m.set_shader_parameter("lots",terrain)
	m.set_shader_parameter("extent",Vector4(info.origin[0],info.origin[1],info.size[0],info.size[1]))
	if mode==9:sky.register_glass(m,1.28)
	if mode==10:sky.register_glass(m,2.5)
	if key=="Steam":m.shader=preload("res://wheat/steam.gdshader")
	mats[key]=m
	return m

func attach(parent,key,points,normals,colors=null,indices=null):
	var data=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=points
	data[Mesh.ARRAY_NORMAL]=normals
	data[Mesh.ARRAY_COLOR]=colors
	data[Mesh.ARRAY_INDEX]=indices
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	var node=MeshInstance3D.new()
	node.mesh=mesh
	node.name=key
	node.material_override=surface(key)
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	if key in ["Glass","Steam","Water","Land","Paint","Foot","Walk","Highway","Cobbles"]:
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node

func solid(parent,pts):
	if pts.is_empty():return
	var body=StaticBody3D.new()
	var c=CollisionShape3D.new()
	var shape=ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(pts)
	c.shape=shape
	body.add_child(c)
	parent.add_child(body)

func earth(fp):
	var w=int(info.size[0])
	var h=int(info.size[1])
	var ys=block(fp).to_float32_array()
	height_samples=ys
	var albedo=Image.create_from_data(w*5,h*5,false,Image.FORMAT_RGB8,block(fp))
	terrain=ImageTexture.create_from_image(_scene_quality.fit_texture(albedo))
	var wheat=block(fp).to_vector3_array()
	var grass=block(fp).to_vector3_array()
	crops.plant(wheat,grass,info.trees)
	crops.rows(info.get("crop_rows",{}))
	crops.weather(Vector2(.85,.53),0.)
	var vertices=PackedVector3Array()
	var normals=PackedVector3Array()
	var ix=PackedInt32Array()
	vertices.resize(ys.size())
	normals.resize(ys.size())
	ix.resize(w*h*6)
	var stride=w+1
	for j in h+1:
		for i in w+1:
			var a=j*stride+i
			vertices[a]=Vector3(info.origin[0]+i,ys[a],info.origin[1]+j)
			var b=a+stride
			normals[a]=Vector3(ys[maxi(a-1,0)]-ys[mini(ys.size()-1,a+1)],2.,ys[maxi(0,a-stride)]-ys[mini(ys.size()-1,b)]).normalized()
			if j<h and i<w:
				var q=6*(j*w+i)
				ix[q]=a
				ix[q+1]=a+1
				ix[q+2]=b
				ix[q+3]=b
				ix[q+4]=a+1
				ix[q+5]=b+1
	attach(self,"Land",vertices,normals,null,ix)
	preload("res://town/wild_margin.gd").attach(self, surface("Land"))
	var ground=StaticBody3D.new()
	var shape=HeightMapShape3D.new()
	shape.map_width=stride
	shape.map_depth=h+1
	shape.map_data=ys
	var cs=CollisionShape3D.new()
	cs.shape=shape
	ground.add_child(cs)
	ground.position=Vector3(info.origin[0]+w*.5,0.,info.origin[1]+h*.5)
	add_child(ground)

func load_stream(stream):
	var fp=FileAccess.open(folder+stream+".bin",FileAccess.READ)
	if stream=="village":earth(fp)
	var faces=block(fp).to_vector3_array()
	if stream=="homes":
		for id in info.anchors:
			var a=info.anchors[id]
			var node=homes[id]
			solid(node, node.transform.affine_inverse()*faces.slice(int(a[3]),int(a[3]+a[4])))
	else:solid(self,faces)
	for row in info[stream]:
		var bits=row[0].split("#")
		var owner=self if bits.size()==1 else homes[bits[1]]
		var original_offset = fp.get_position()
		var v=block(fp).to_vector3_array()
		var n=block(fp).to_vector3_array()
		if bits[0] == "Walk":
			var moved = tactile_fit.mark(folder + stream + ".bin", original_offset, v, n)
			if moved:
				v = moved[0]
				n = moved[1]
		var colors=block(fp).to_color_array()
		if stream=="homes":
			var patch=village_wear.preview(folder+"homes.bin",original_offset,v,n,colors)
			if patch:
				v=patch[0]
				n=patch[1]
				colors=patch[2]
		if owner!=self:v=owner.transform.affine_inverse()*v
		if bits[0]=="Rotor":
			axle=Vector3(info.axle[0],info.axle[2],info.axle[1])-owner.position
			shaft=vec(info.axis).normalized()
			v=Transform3D(Basis.IDENTITY,-axle)*v
			rotor=attach(owner,bits[0],v,n,colors)
			rotor.position=axle
		else:attach(owner,bits[0],v,n,colors)
	assert(fp.get_position()==fp.get_length())

func place(id:int,anchor:Vector3,angle:float):
	var key=str(id)
	assert(homes.has(key))
	homes[key].transform=Transform3D(Basis(Vector3.UP,info.anchors[key][5]-angle),anchor)

func _soil_detail(_keys:Array):
	for label in ["Land","Cobbles","Foot","Walk","Highway"]:
		if mats.has(label):mats[label].set_shader_parameter("ground_layers",_scene_quality.number("scenery","ground"))

func _ready():
	folder="res://wheat/"+(district+"/" if district!="" else "")
	info=JSON.parse_string(FileAccess.get_file_as_string(folder+"village.json"))
	var noise=FastNoiseLite.new()
	noise.frequency=.21
	grain.noise=noise
	grain.seamless=true
	_scene_quality.screen(get_viewport())
	add_child(cam)
	cam.near=.17
	cam.far=1600.
	add_child(sky)
	sky.setup(cam)
	_scene_quality.sun(sky.sun,125.)
	sky.sun.light_angular_distance=0.
	sky.sun.shadow_bias=.018
	sky.sun.shadow_normal_bias=.28
	sky.sun.directional_shadow_pancake_size=64.
	sky.env.tonemap_exposure=.725
	sky.env.ssao_radius=1.45
	sky.env.ssao_intensity=2.64
	_scene_quality.air(sky.env,false,true)
	sky.process_priority=-1
	add_child(crops)
	for id in info.anchors:
		var home=Node3D.new()
		home.position=vec(info.anchors[id])
		home.name="Home_"+id
		homes[id]=home
		add_child(home)
	load_stream("village")
	load_stream("homes")
	_scene_quality.changed.connect(_soil_detail)
	_soil_detail([])
	if info.has("entries"):
		wheat_entries.setup(self)
		wheat_rooms=preload("res://town/interiors.gd").new()
		wheat_rooms.setup(self,"wheat" if district=="" else district)
	for p in info.lights:
		var lamp=OmniLight3D.new()
		lamp.position=vec(p)
		lamp.light_color=Color("ffcf8a")
		lamp.omni_range=8.8
		add_child(lamp)
		sky.register_light(lamp,3.8)
	frame("Mill" if district=="" else "Main")
	var args=OS.get_cmdline_user_args()
	preview=args.has("--photos") or args.has("--tour")
	if args.has("--tour"):tour()
	elif preview:photos()

func frame(key):
	var v=info.shots[key]
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL if key=="Survey" else Camera3D.PROJECTION_PERSPECTIVE
	cam.size=info.size[1]+8.
	cam.look_at_from_position(vec(v[0]),vec(v[1]),Vector3.FORWARD if key=="Survey" else Vector3.UP)
	cam.fov={"Village":57.,"Mill":58.,"Lane":58.}.get(key,61.)
	sky.hour=20.2 if key=="Night" else 15.63
	sky.advance(0.)

func photos():
	var target=OS.get_environment("CAFE_OUT").path_join("Views")
	DirAccess.make_dir_recursive_absolute(target)
	for i in 10:await RenderingServer.frame_post_draw
	for key in info.shots:
		frame(key)
		for i in 7:await RenderingServer.frame_post_draw
		var err=get_viewport().get_texture().get_image().save_jpg(target.path_join(key+".jpg"),.967)
		print(key," ",err)
	get_tree().quit()

func tour():
	var target=OS.get_environment("CAFE_OUT").path_join("Tour")
	DirAccess.make_dir_recursive_absolute(target)
	for i in 10:await RenderingServer.frame_post_draw
	var index=0
	var sequence=[["Village",105,25.],["Main",95,2.2],["Shop",80,.85],["Stop",72,1.85],
		["Diner",77,1.],["Repair",75,1.65],["Rail",81,2.],["Tracks",79,3.5],
		["Allotment",85,2.1],["School",83,1.5],["Park",68,1.7],["Bend",90,4.],
		["Lane",105,2.9],["Mill",118,1.2],["Night",90,1.]]
	if district!="":
		sequence=[]
		for key in info.shots:
			if key!="Survey":sequence.append([key,90,1.4])
	for item in sequence:
		frame(item[0])
		var start=cam.position
		for t in item[1]:
			var u=smoothstep(0.,1.,t/float(item[1]-1))
			cam.position=start-cam.basis.z*item[2]*u
			await RenderingServer.frame_post_draw
			if get_viewport().get_texture().get_image().save_jpg(target.path_join("%04d.jpg"%index),.948)!=OK:
				get_tree().quit(1)
				return
			index+=1
	print("TOUR ",index)
	get_tree().quit()

func _process(dt):
	sky.env.ambient_light_energy=lerpf(.14,.29,sky.day)
	var aerial=smoothstep(45.,180.,clearance())
	_scene_quality.sun(sky.sun,lerpf(125.,780.,aerial))
	sky.env.fog_density=lerpf(.00054,.000035,aerial)
	if rotor:rotor.rotate(shaft,dt*.24)
	if wheat_rooms:
		wheat_rooms.focus(cam.position)
		wheat_entries.focus(cam.position,dt)
	if preview:return
	var d=Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),int(Input.is_key_pressed(KEY_SPACE))-int(Input.is_key_pressed(KEY_CTRL)),int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	cam.position+=cam.basis*d.normalized()*dt*(33. if Input.is_key_pressed(KEY_SHIFT) else 5.)

func _input(e):
	if preview:return
	if e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		cam.rotation.y-=e.relative.x*.003
		cam.rotation.x=clampf(cam.rotation.x-e.relative.y*.003,-1.52,1.52)
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_T:sky.rate=.52 if sky.rate==0. else 0.
			KEY_N:sky.hour=20. if sky.day>.5 else 15.
			KEY_TAB:
				view_index=(view_index+1)%info.shots.size()
				frame(info.shots.keys()[view_index])
