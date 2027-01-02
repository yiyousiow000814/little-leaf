extends "res://terrain/stream_quality.gd"
## #740 B12, flat platforms. Keep station coordinates local to the rail datum.
const DIR="res://terrain/sakura_stop/"
const ORIGIN=Vector3(21448,45.70,13106)
const LAMPS=[[-59.5,.8,-7.05],[15.4,.8,-7.05],[30.,.8,-7.05],[55.,.8,-7.05],
	[-59.5,.8,7.05],[6.5,.8,7.05],[25.,.8,7.05],[55.,.8,7.05]]
var group:Node3D
var body:StaticBody3D
var hands=[]
var lights=[]
var papers=[]
var station_coats: Array[ShaderMaterial]=[]
var material_sky_state: Array=[]
var bulbs=[]
var hour=-100.

func _stream(eye):
	var distance=eye.distance_to(ORIGIN)
	if distance>maxf(1000.,flight_radius()+500.):
		if group:
			group.queue_free()
			group=null
			hands.clear()
			lights.clear()
			papers.clear()
			station_coats.clear()
			material_sky_state.clear()
			bulbs.clear()
		return
	if group:return
	group=Node3D.new()
	add_child(group)
	group.position=ORIGIN
	for name_part in ["track","hall","deck_n","deck_s","fence_n","fence_s","canopy_n","canopy_s","bridge","steps_n","steps_s","props_n","props_s"]:
		group.add_child(model(name_part))
	for i in range(1,9):
		var stones=model("gravel"+str(i))
		for piece in stones.find_children("*","MeshInstance3D",true,false):
			piece.visibility_range_end=40.
			piece.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		group.add_child(stones)
	var lamp=model("lamp")
	for j in LAMPS.size():
		var at=Vector3(LAMPS[j][0],LAMPS[j][1],LAMPS[j][2])
		var post=lamp.duplicate() if j else lamp
		group.add_child(post)
		post.position=at
		if at.z>0:post.rotation.y=PI
		glow(at+Vector3(0,3.52,-signf(at.z)*.06),3.85,12.6)
	for side in [-1.,1.]:
		for k in 5:
			var x=(-46.26 if side<0 else -41.18)+k*10.16
			glow(Vector3(x,elevation(x,side*5.4)+2.47,side*(5.25 if side<0 else 5.6)),1.18,7.)
	for z in [-5.6,0.,5.6]:glow(Vector3(46.8,8.,z),1.2,5.2)
	tactile()
	scatter()
	faces()
	solids()
	hour=-100.
	_process(0.)

func model(key):
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var err=doc.append_from_buffer(FileAccess.get_file_as_bytes(DIR+key+".bin"),DIR,state)
	assert(err==OK)
	var node=doc.generate_scene(state)
	for m in node.find_children("*","MeshInstance3D",true,false):
		for s in m.mesh.get_surface_count():
			var mat=m.mesh.surface_get_material(s)
			if not mat:continue
			var kind=mat.resource_name
			if key=="lamp":
				m.mesh.surface_set_material(s,lamp_surface(kind))
				continue
			if kind=="lamp_paper" or kind.begins_with("光_"):
				# Keep the existing lamp emission and roughness. Only convert the
				# authored linear vertex albedo to the renderer's output space.
				var paper:=ShaderMaterial.new()
				paper.shader=preload("res://terrain/sakura_stop/paper.gdshader")
				m.mesh.surface_set_material(s,paper)
				papers.append(paper)
			elif kind=="glass":
				mat.vertex_color_use_as_albedo=true
				mat.vertex_color_is_srgb=false
				mat.metallic=0.
				mat.roughness=.12
				mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
				mat.albedo_color=Color(1,1,1,.46)
				mat.metallic_specular=.8
			else:
				var coat:=ShaderMaterial.new()
				coat.shader=preload("res://terrain/sakura_stop/station_material.gdshader")
				coat.set_shader_parameter("shade_sky",Vector3(.68,.69,1.))
				coat.set_shader_parameter("shade_low",Vector3(.80,.78,.90))
				coat.set_shader_parameter("lit_k",Vector3(.97,.94,.86))
				# Follow the author's tex_on contract: textured GLBs only.
				# Untextured stone/paint uses the shader's default white factor.
				if mat.albedo_texture:
					coat.set_shader_parameter("tex",mat.albedo_texture)
					coat.set_shader_parameter("tex_on",true)
				m.mesh.surface_set_material(s,coat)
				station_coats.append(coat)
	return node

func glow(at,power,radius):
	var light=OmniLight3D.new()
	light.light_color=Color("ffdaa4")
	light.omni_range=radius
	light.distance_fade_enabled=true
	light.distance_fade_begin=30.
	light.distance_fade_length=12.
	group.add_child(light)
	light.position=at
	lights.append([light,power])

func _process(_dt):
	if not group:return
	var sky=get_parent().sky
	# Follow the very same time/weather inputs as the existing tree shader.
	# This is station-only; the world environment and shared shaders stay intact.
	var state:Array=[sky.env.tonemap_exposure,sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES,sky.wheat_fill(),sky.wheat_sun()]
	if material_sky_state!=state:
		material_sky_state=state
		for coat in station_coats:
			coat.set_shader_parameter("exposure",state[0])
			coat.set_shader_parameter("aces",state[1])
			coat.set_shader_parameter("day_sky",state[2])
			coat.set_shader_parameter("sun_k",state[3])
	var time=sky.hour
	if absf(hour-time)<.0005:return
	hour=time
	var night=1.-smoothstep(-.09,.17,sin((hour-6.)*PI/12.))
	for b in bulbs:b.set_shader_parameter("lit",night)
	for p in papers:p.set_shader_parameter("glow_energy",night*1.35)
	for l in lights:
		l[0].visible=night>.001
		l[0].light_energy=night*l[1]
	for h in hands:h[0].rotation.x=-h[2]*hour*TAU/h[1]

func elevation(_x,_z):
	return .8

func tactile():
	var tile=model("tactile")
	var mesh=tile.find_children("*","MeshInstance3D",true,false)[0].mesh
	tile.free()
	for side in [-1.,1.]:
		for batch in 11:
			var dots=MultiMesh.new()
			dots.transform_format=MultiMesh.TRANSFORM_3D
			dots.mesh=mesh
			dots.instance_count=mini(40,432-batch*40)
			for i in dots.instance_count:
				var x=-64.69+(batch*40+i)*.30
				var basis=Basis.IDENTITY if side>0 else Basis(Vector3.UP,PI)
				dots.set_instance_transform(i,Transform3D(basis,Vector3(x+(.30 if side<0 else 0.),.811,0)))
			var m=MultiMeshInstance3D.new()
			m.multimesh=dots
			quality.distance(m,"scenery",0.,25.)
			group.add_child(m)

func faces():
	var cn=SystemFont.new()
	cn.font_names=PackedStringArray(["Microsoft YaHei","Noto Sans CJK SC","PingFang SC"])
	var en=FontFile.new()
	en.load_dynamic_font("res://assets/fonts/Nunito-ExtraBold.ttf")
	for info in [[-56.5,2.42,-7.15],[19.,2.42,-7.15],[-56.5,2.42,7.15],[12.,2.42,7.15],[34.,2.42,7.15]]:
		for side in [-1,1]:
			for english in [true,false]:
				var title=Label3D.new()
				title.text="Sakura Station" if english else "樱花车站"
				title.font=en if english else cn
				title.font_size=64
				title.outline_size=0
				title.pixel_size=.00233 if english else .0052
				title.modulate=Color("563c31")
				title.double_sided=false
				title.position=Vector3(info[0],info[1]+(-.191 if english else .092),info[2]+.035*side)
				title.rotation.y=0. if side>0 else PI
				group.add_child(title)
	for centre in [Vector3(-.54,3.28,-5.25),Vector3(-15.78,3.28,5.6)]:
		for side in [-1,1]:
			for period in [12,1]:
				var pivot=Node3D.new()
				group.add_child(pivot)
				pivot.position=centre+Vector3.RIGHT*side*(.074 if period==12 else .079)
				var hand=MeshInstance3D.new()
				var length=.15 if period==12 else .22
				hand.mesh=BoxMesh.new()
				hand.mesh.size=Vector3(.004,length,.022 if period==12 else .013)
				hand.position.y=length*.5
				hand.material_override=StandardMaterial3D.new()
				hand.material_override.albedo_color=Color("382e2a")
				pivot.add_child(hand)
				hands.append([pivot,period,side])

func lamp_surface(kind):
	var mat=ShaderMaterial.new()
	match kind:
		"光_伞":
			mat.shader=preload("res://terrain/sakura_stop/glow2.gdshader")
			var noise=FastNoiseLite.new()
			noise.frequency=.03
			var fibre=noise.get_seamless_image(128,128)
			fibre.generate_mipmaps()
			mat.set_shader_parameter("kind",10)
			mat.set_shader_parameter("fibre",ImageTexture.create_from_image(fibre))
		"光_芯":
			mat.shader=preload("res://terrain/sakura_stop/light.gdshader")
			mat.set_shader_parameter("hue",Color("ffe9bf"))
			mat.set_shader_parameter("power",1.9)
		_:
			mat.shader=preload("res://terrain/sakura_stop/stuff.gdshader")
			var props={"铜":[2,"c79a55","7a5430","ffc27a","b7b0dc"],"石":[5,"a39f9c","6d6a72","ffb870","8f98d8"],
				"竹":[10,"b99a52","6f5a34","ffb860","8f9ae0"],"木漆":[3,"5a3430","2c1c20","ffb088","7f8ad8"],
				"漆朱":[7,"c4453a","702832","ffb088","8fa8e8"]}[kind]
			mat.set_shader_parameter("kind",props[0])
			for j in 4:mat.set_shader_parameter(["base","dark","wash","sky"][j],Color(props[j+1]))
	bulbs.append(mat)
	return mat

# The meadow petal's curved lip, with the tip split for cherry blossom.
func scatter():
	var s=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var vertices=[Vector3.ZERO,Vector3(.019,.002,-.009),Vector3(.028,.005,-.004),Vector3(.024,.004,0.),Vector3(.028,.005,.004),Vector3(.019,.002,.009),Vector3(.014,.001,0.)]
	for j in 6:
		for k in [6,(j+1)%6,j]:
			s.set_normal(Vector3.UP)
			s.add_vertex(vertices[k])
	var mesh=s.commit()
	var tint=StandardMaterial3D.new()
	tint.albedo_color=Color("ffcdde")
	tint.cull_mode=BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0,tint)
	var rng=RandomNumberGenerator.new()
	rng.seed=740
	for side in [-1.,1.]:
		for bin_id in 5:
			var multi=MultiMesh.new()
			multi.mesh=mesh
			multi.transform_format=MultiMesh.TRANSFORM_3D
			multi.instance_count=248
			for j in 248:
				var x=-64.+25.6*bin_id+rng.randf_range(.1,25.5)
				var z=side*(7.33-3.98*pow(rng.randf(),6.))
				var p=Vector3(x,elevation(x,z)+.013,z)
				multi.set_instance_transform(j,Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*rng.randf_range(.8,1.3)),p))
			var petals=MultiMeshInstance3D.new()
			petals.multimesh=multi
			quality.distance(petals,"plants",0.,20.)
			petals.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			group.add_child(petals)

func box(centre,size):
	var part=CollisionShape3D.new()
	part.shape=BoxShape3D.new()
	part.shape.size=size
	part.position=centre
	body.add_child(part)

func solids():
	body=StaticBody3D.new()
	body.collision_layer=1
	group.add_child(body)
	for side in [-1.,1.]:
		box(Vector3(.1,.68,side*4.8),Vector3(129.8,.24,5.8))
		for x in [-64.62,64.82]:
			box(Vector3(x,elevation(x,4.)+.54,side*5.),Vector3(.12,1.1,5.38))
		for span in ([[-64.6,-13.25],[13.25,64.78]] if side<0 else [[-64.6,64.78]]):
			var length=span[1]-span[0]
			box(Vector3(span[0]+length*.5,1.5,7.54*side),Vector3(length,3.,.12))
		for i in 32:
			var x=34.99+i*.283+(1. if i>=16 else 0.)
			var top=.8+(i+1)*5.39/32.
			box(Vector3(x+.1415,top-.065,side*6.2),Vector3(.283,.13,1.96))
		box(Vector3(40.,3.43,side*6.2),Vector3(1.,.13,1.96))
		for z in [5.23,7.17]:
			box(Vector3(40.,3.6,z*side),Vector3(10.,7.2,.088))
		for x in ([-46.26,-31.02,-25.94,-10.70,24.50] if side<0 else [-41.18,-25.94,-20.86,-5.62,22.5]):
			var z=-5.25 if side<0 else 5.60
			box(Vector3(x,elevation(x,z)+.39,z),Vector3(2.4,.78,.68))
		box(Vector3(46.8,6.72,side*7.20),Vector3(3.72,1.09,.10))
	box(Vector3(46.8,6.086,0.),Vector3(3.64,.208,14.48))
	box(Vector3(48.55,6.72,0.),Vector3(.11,1.1,14.4))
	box(Vector3(45.04,6.72,0.),Vector3(.1,1.1,10.4))
	for side in [-1.,1.]:
		box(Vector3(7.29*side,2.,-7.),Vector3(11.43,2.45,.12))
		box(Vector3(13.*side,2.,-13.5),Vector3(.14,2.45,13.))
	for post in LAMPS:box(Vector3(post[0],post[1]+1.,post[2]),Vector3(.20,2.,.20))
