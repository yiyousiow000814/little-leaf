extends "res://town/district.gd"
## Xingchuan. Keep the decorations anchored to their surveyed frontage.

var signs:Array[StandardMaterial3D]=[]


# Keep the common day, weather, dusk and moon paths. At night the skyline
# stays teal under the dark blue zenith, even above the tower roofs.
class StarLight extends "res://look/style.gd":
	func at(hour:float) -> Array:
		var colors=super.at(hour)
		var t=fposmod(hour,24.)
		var night=smoothstep(18.8,20.,t)+1.-smoothstep(4.75,6.25,t)
		colors[0]=colors[0].lerp(Color("112448"),night)
		colors[1]=colors[1].lerp(Color("164263"),night)
		colors[2]=colors[2].lerp(Color("387f80"),night)
		colors[3]=colors[3].lerp(Color("436782"),night)
		colors[4]=colors[4].lerp(Color("233955"),night)
		colors[10]=colors[10].lerp(Color("397c92"),night)
		# Preserve the district's lower illumination on white walls and avoid
		# drowning lit shop signs in blue ambient light after sunset.
		colors[7]*=lerpf(.56,.38,night)
		colors[8]=colors[8].lerp(Color("8294c8"),night)
		colors[9]*=lerpf(.58,.39,night)
		colors[12]*=lerpf(.84,1.,night)
		return colors


func surface(key):
	if key=="StarDoorGlass":return super.surface("Pane5")
	if key in ["StarDoor","StarDetail"]:return super.surface("Walls")
	if key=="StarDetailWash":
		if not mats.has(key):
			var laundry=ShaderMaterial.new()
			laundry.shader=preload("res://town/star_wash.gdshader")
			mats[key]=laundry
		return mats[key]
	if key!="StarPane":return super.surface(key)
	if not mats.has(key):
		var glass=ShaderMaterial.new()
		glass.shader=preload("res://town/star_glass.gdshader")
		mats[key]=glass
	return mats[key]


func _process(dt):
	super._process(dt)
	if mats.has("StarDetailWash"):mats.StarDetailWash.set_shader_parameter("rain",sky.rain)
	if mats.has("StarPane"):
		mats.StarPane.set_shader_parameter("hour",sky.hour)
		mats.StarPane.set_shader_parameter("day",sky.day)


func _ready():
	super._ready()
	if subset:return
	if not OS.get_cmdline_user_args().has("--legacy-look"):
		daylight_style=StarLight.new()
		daylight_style.setup(sky,district)
	if FileAccess.file_exists(folder+"ornaments.json"):
		unpack_stream("ornaments",read_data("ornaments"))
	install_plaza()
	if FileAccess.file_exists(folder+"marks.json"):
		add_child(load("res://town/star_marks.gd").new())
	if ResourceLoader.exists("res://town/star_shows.gd"):
		add_child(load("res://town/star_shows.gd").new())


func prop(parent:Node3D, shape:PrimitiveMesh, at:Vector3, paint:StandardMaterial3D):
	var node=MeshInstance3D.new()
	node.mesh=shape
	node.position=at
	node.material_override=paint
	parent.add_child(node)
	return node


func dye(rgb:String):
	var paint=StandardMaterial3D.new()
	paint.albedo_color=Color(rgb)
	return paint


func drum(parent,at:Vector3,radius:float,depth:float,paint):
	var piece=CylinderMesh.new()
	piece.top_radius=radius
	piece.bottom_radius=radius
	piece.height=depth
	piece.radial_segments=40
	return prop(parent,piece,at,paint)


func grade(point:Vector2) -> float:
	var width=int(info.size[0])+1
	var x=int(round(point.x-info.origin[0]))
	var z=int(round(point.y-info.origin[1]))
	return height_samples[x+z*width]


func install_plaza():
	var data=read_data("plaza")
	var platform=Node3D.new()
	add_child(platform)
	var base=Vector2(data[0]["位置"][0],data[0]["位置"][1])
	platform.position=Vector3(base.x,grade(base),base.y)
	platform.rotation.y=PI/4.
	var walnut=dye("864c49")
	var rim=dye("d38568")
	var charcoal=dye("263542")
	var bulb=dye("ffe7c8")
	bulb.emission_enabled=true
	bulb.emission=Color("ffdfb0")
	bulb.emission_energy_multiplier=1.25
	drum(platform,Vector3(0,.12,0),2.35,.24,walnut)
	drum(platform,Vector3(0,.72,0),2.18,.96,walnut)
	drum(platform,Vector3(0,1.216,0),2.24,.066,rim)
	drum(platform,Vector3(0,.265,0),2.36,.05,rim)
	for i in 44:
		var a=TAU*i/44.
		var b=SphereMesh.new()
		b.radius=.045
		b.height=.09
		prop(platform,b,Vector3(sin(a)*2.184,1.07,cos(a)*2.184),bulb)
	for i in [-1.,1.]:
		var box=BoxMesh.new()
		box.size=Vector3(.46,1.05,.45)
		prop(platform,box,Vector3(i*1.85,1.77,.15),charcoal)
		for j in 2:
			drum(platform,Vector3(i*1.85,1.53+j*.46,.39),.146 if j else .192,.04,dye("495766")).rotation.x=PI/2.
		var fill=SpotLight3D.new()
		platform.add_child(fill)
		fill.position=Vector3(i*1.5,3.3,3.2)
		fill.look_at(platform.to_global(Vector3(0,2.2,0)),Vector3.UP)
		fill.spot_range=6.6
		fill.spot_angle=42
		fill.light_color=Color("ffe9d6")
		sky.register_light(fill,.42)
	var fp=FileAccess.open(folder+"plaza.bin",FileAccess.READ)
	var cache={}
	for row in data:
		if not row.has("image"):continue
		var id=row["图"]
		if not cache.has(id):
			fp.seek(int(row.image[0]))
			var image=Image.new()
			var status=image.load_png_from_buffer(fp.get_buffer(int(row.image[1])))
			assert(status==OK)
			image.generate_mipmaps()
			var paint=dye("ffffff")
			paint.albedo_texture=ImageTexture.create_from_image(_scene_quality.fit_texture(image))
			if row.has("位置"):
				paint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
				paint.albedo_color=Color(.86,.825,.81)
			paint.cull_mode=BaseMaterial3D.CULL_DISABLED
			paint.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
			paint.alpha_scissor_threshold=.42
			cache[id]=paint
		var sheet=QuadMesh.new()
		sheet.size=Vector2(row["宽"],row["顶"]-row["底"])
		var mid=(row["顶"]+row["底"])/2
		if row.has("位置"):
			var p=row["位置"]
			prop(self,sheet,Vector3(p[0],platform.position.y+mid,p[1]),cache[id]).rotation.y=PI/4.
		else:
			var a=row["两端"][0]
			var b=row["两端"][1]
			var p=Vector2((a[0]+b[0])*.5,(a[1]+b[1])*.5)
			var h=grade(p) if row.has("灯杆") else homes["4109"].position.y
			var panel=prop(self,sheet,Vector3(p.x,h+mid,p.y),cache[id])
			panel.rotation.y=atan2(a[1]-b[1],b[0]-a[0])
			if row.has("灯杆"):
				drum(panel,Vector3.UP*(sheet.size.y*.5),.027,sheet.size.x+.18,charcoal).rotation.z=PI/2.
