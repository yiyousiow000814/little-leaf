extends Node3D
## 云影水坝. The supplied .res files already carry world-space vertices.
const DIR := "res://terrain/power/dam/"
const ORIGIN := Vector3(9092.,60.,4400.)
const PAGE := "11_5.bin"
const MATERIALS := ["stone","rock","steps","dress","pave","iron","lampframe","path","gate","copper","slate","pipe","wood","glow","glass","fall","pool"]
const PAINT := {
	"iron":["3d4a4c","4d5a58",.25,0],"lampframe":["3d4a4c","4d5a58",.2,0],
	"gate":["2f6a72","3c7a7c",.32,0],"copper":["5f9c8c","86b8a4",.22,1],
	"slate":["515a68","636b77",.15,0],"pipe":["7d8c8c","93a09a",.35,0],"wood":["7d573c","92694a",.05,0]
}
const TINT := {
	"stone":Vector3(.95,.965,1.),"dress":Vector3(.95,.955,.97),"steps":Vector3(.92,.94,.96),
	"rock":Vector3(.74,.76,.76),"path":Vector3(1.02,.92,.76),"pave":Vector3(.98,.96,.93)
}
var host
var mats := {}
var textures := {}
var lights := []
var active : Node3D
var quality := preload("res://quality/access.gd").current()
var modified := 0
var last_dark := -1.

# A first-person camera can be placed directly on the crest before the
# physics server has registered the page. Never move someone below the deck.
static func floor_near(foot:Vector3):
	if foot.x<8994. or foot.x>9183. or foot.z<4370. or foot.z>4441.:return null
	var faces:=FileAccess.get_file_as_bytes(DIR+"treads.bin").to_vector3_array()
	var best:=1.15
	var result=null
	for j in range(0,faces.size(),3):
		var p=Geometry3D.ray_intersects_triangle(foot+Vector3.UP*1.2,Vector3.DOWN,faces[j],faces[j+1],faces[j+2])
		if p and absf(p.y-foot.y)<best:
			best=absf(p.y-foot.y)
			result=p.y
	return result

static func read_data(file:String):
	return JSON.parse_string(FileAccess.get_file_as_string(DIR+file))

# Apply before converting the three separate world images to textures.
# Do not overwrite the rest of the runoff layer with the lake image.
static func water_grid(key:String, image:Image):
	if key not in ["inland","runoff","lakes"]:return
	for point in read_data("water_grid.json"):
		var value:float=point[2] if key=="inland" else point[3]
		image.set_pixel(point[0],point[1],Color(value,0.,0.))

static func remove_legacy(data:Dictionary):
	var old:Array=read_data("old.json")
	for key in ["damgate","lamp","signpost"]:
		if not data.has(key):continue
		var keep := []
		for p in data[key]:
			var match_old := false
			for o in old:
				if absf(p[0]-o[0])<1.2 and absf(p[2]-o[1])<1.2:
					match_old=true
					break
			if not match_old:keep.append(p)
		if keep.is_empty():data.erase(key)
		else:data[key]=keep

static func replaces(coord:Vector2i)->bool:
	return coord in [Vector2i(93,45),Vector2i(94,45),Vector2i(95,45),Vector2i(94,46),Vector2i(95,46)]

func setup(world):
	host=world
	# The survey stores absolute finished heights. Convert once to 1 m offsets
	# against the coarse DEM, not a second offset on top of the existing lift.
	var patch:=FileAccess.get_file_as_bytes(DIR+"grade.bin")
	if not host.foundations.has(PAGE):host.foundations[PAGE]=PackedByteArray()
	host.foundations[PAGE].append_array(patch)
	modified=patch.size()/8

func _texture(key:String):
	if not textures.has(key):
		var image=Image.load_from_file(DIR+"material/"+key+".png")
		image=quality.fit_texture(image)
		if not image.has_mipmaps():image.generate_mipmaps()
		textures[key]=ImageTexture.create_from_image(image)
	return textures[key]

func _material(key:String)->ShaderMaterial:
	var kind:="stone" if TINT.has(key) else ("metal" if PAINT.has(key) else key)
	var mat:=ShaderMaterial.new()
	mat.shader=load(DIR+"material/"+kind+".gdshader")
	if kind=="stone":
		var base:="dress" if key in ["rock","steps","path"] else key
		for channel in ["col","nor"]:mat.set_shader_parameter(channel,_texture(base+"_"+channel))
		mat.set_shader_parameter("size",{"stone":6.,"pave":4.}.get(key,2.))
		mat.set_shader_parameter("tint",TINT[key])
		if key in ["dress","steps"]:mat.set_shader_parameter("bump",.45)
	elif kind=="metal":
		var c:Array=PAINT[key]
		mat.set_shader_parameter("paint",Color(c[0]))
		mat.set_shader_parameter("paint2",Color(c[1]))
		mat.set_shader_parameter("shine",c[2])
		mat.set_shader_parameter("kind",float(c[3]))
	mats[key]=mat
	return mat

func _water():
	var pieces:Dictionary=read_data("water.json")
	for key in pieces:
		var verts:=PackedVector3Array()
		var uv:=PackedVector2Array()
		for point in pieces[key]:
			verts.append(Vector3(point[0]-ORIGIN.x,point[1],point[2]-ORIGIN.z))
			uv.append(Vector2(0.,2.))
		var a:=[]
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX]=verts
		a[Mesh.ARRAY_TEX_UV]=uv
		var mesh:=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
		var node:=MeshInstance3D.new()
		node.name=key
		node.mesh=mesh
		node.material_override=host.mats[1]
		node.position=Vector3(ORIGIN.x,0.,ORIGIN.z)
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		active.add_child(node)

# The surveyed earth sits 50 cm below the naked end caps. A short stone
# apron on each bank reaches the existing level grass without moving it.
func _aprons():
	var surface:=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_color(Color(1.,1.,1.,0.))
	for row in read_data("aprons.json"):
		var corners:=PackedVector3Array()
		for p in row:corners.append(Vector3(p[0],p[1],p[2]))
		for i in range(1,4):
			var a:=corners[i]
			var b:=corners[(i+1)%4]
			var face:=[a,b,b-Vector3.UP*.69,a-Vector3.UP*.69]
			_quad(surface,face,Vector3.UP.cross(b-a).normalized())
		_quad(surface,corners,Vector3.UP)
	var apron:=MeshInstance3D.new()
	apron.name="BankConnections"
	apron.mesh=surface.commit()
	apron.material_override=mats.pave
	active.add_child(apron)

func _quad(surface:SurfaceTool,face,normal:Vector3):
	var u:float=face[0].distance_to(face[1])
	var v:float=face[0].distance_to(face[3])
	var uv:=[Vector2.ZERO,Vector2(u,0.),Vector2(u,v),Vector2(0.,v)]
	surface.set_normal(normal)
	for index in [0,1,2,0,2,3]:
		surface.set_uv(uv[index])
		surface.add_vertex(face[index])

func _collision():
	var body:=StaticBody3D.new()
	body.name="Walk"
	body.collision_layer=8
	body.collision_mask=0
	active.add_child(body)
	var surface:=ConcavePolygonShape3D.new()
	surface.backface_collision=true
	surface.set_faces(FileAccess.get_file_as_bytes(DIR+"treads.bin").to_vector3_array())
	var deck:=CollisionShape3D.new()
	deck.shape=surface
	body.add_child(deck)
	for wall in read_data("walls.json"):
		var box:=BoxShape3D.new()
		box.size=Vector3(wall[3],wall[4],wall[5])
		var node:=CollisionShape3D.new()
		node.shape=box
		node.position=Vector3(wall[0],wall[1],wall[2])
		node.rotation.y=wall[6]
		body.add_child(node)

func _open():
	active=Node3D.new()
	active.name="Yunying"
	add_child(active)
	for key in MATERIALS:
		var node:=MeshInstance3D.new()
		node.name="dam_"+key
		node.mesh=load(DIR+"models/"+key+".res")
		node.material_override=_material(key)
		node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if key in ["fall","pool","glow"] else GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		active.add_child(node)
	_aprons()
	_water()
	_collision()
	for p in read_data("lamps.json"):
		var lamp:=OmniLight3D.new()
		lamp.position=Vector3(p[0],p[1],p[2])
		lamp.omni_range=3.6
		lamp.light_color=Color("ffd298")
		lamp.visible=false
		active.add_child(lamp)
		quality.lamp(lamp,false)
		lights.append(lamp)

func tick(eye:Vector3,t:float):
	var range_m:=eye.distance_to(ORIGIN)
	var reach:float=quality.reach("horizon",1650.)
	if not active:
		if range_m>reach:return
		_open()
	elif range_m>reach+190.:
		active.queue_free()
		active=null
		lights.clear()
		mats.clear()
		textures.clear()
		last_dark=-1.
		return
	for key in ["fall","pool"]:mats[key].set_shader_parameter("t",t)
	var dark:float=clampf(1.-host.sky.day+.16*host.sky.rain,0.,1.) if host.sky else 0.
	if absf(dark-last_dark)>.001:
		last_dark=dark
		mats.glow.set_shader_parameter("power",lerpf(.39,1.45,dark))
		mats.glass.set_shader_parameter("night",dark)
		for key in mats:
			mats[key].set_shader_parameter("fill",lerpf(.76,.11,dark))
			mats[key].set_shader_parameter("sky_c",Vector3(.6,.66,.86).lerp(Vector3(.18,.27,.49),dark))
			mats[key].set_shader_parameter("ground_c",Vector3(.72,.64,.59).lerp(Vector3(.19,.22,.29),dark))
	var fraction:float=quality.amount("lamps")
	for i in lights.size():
		var lamp:Light3D=lights[i]
		var amount:=dark*(1.-smoothstep(27.,48.,eye.distance_to(lamp.position)))
		lamp.visible=amount>.01 and float((i*3)%4)*.25<fraction
		if lamp.visible:lamp.light_energy=amount*.85
