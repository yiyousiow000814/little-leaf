extends Node3D
## Shared by the standalone city and the atlas's streaming sign bank.
const folder="res://town/star/"
var scene
var _scene_quality
var lights=[]
var bulb=StandardMaterial3D.new()
var built=false
var complete=false
var platform:Node3D
var data:Array
var centre:Vector2

func _ready():
	name="StarPlaza"
	scene=get_parent().scene
	_scene_quality=get_parent().quality
	data=JSON.parse_string(FileAccess.get_file_as_string(folder+"plaza.json"))
	centre=Vector2(data[0]["位置"][0],data[0]["位置"][1])
	_process(0.)

func _process(_dt):
	var eye=scene.cam.global_position
	var distance=Vector2(eye.x,eye.z).distance_to(centre)
	if not built:
		if distance>240.:return
		built=true
		install_plaza()
	var night=1.-scene.sky.day
	bulb.emission_energy_multiplier=.12+1.12*night
	for light in lights:
		light.light_energy=.27*night*(1.-smoothstep(44.,66.,distance))
		light.visible=light.light_energy>.01 and _scene_quality.amount("lamps")>0.

func prop(parent:Node3D, shape:Mesh, at:Vector3, paint:StandardMaterial3D):
	var node=MeshInstance3D.new()
	node.mesh=shape
	node.position=at
	node.material_override=paint
	_scene_quality.distance(node,"scenery",0.,150.,12.)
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
	if scene.has_method("height_at"):return scene.height_at(point.x,point.y,true)
	var info=scene.info
	var width=int(info.size[0])+1
	var x=int(round(point.x-info.origin[0]))
	var z=int(round(point.y-info.origin[1]))
	return scene.height_samples[x+z*width]


func install_plaza():
	platform=Node3D.new()
	add_child(platform)
	var base=Vector2(data[0]["位置"][0],data[0]["位置"][1])
	platform.position=Vector3(base.x,grade(base),base.y)
	platform.rotation.y=PI/4.
	var stand=StaticBody3D.new()
	stand.collision_layer=8
	stand.collision_mask=0
	var shape=CollisionShape3D.new()
	shape.shape=CylinderShape3D.new()
	shape.shape.height=data[0]["顶"]
	var radius: float=data[0]["直径"]*.5
	shape.shape.radius=radius
	shape.position.y=shape.shape.height*.5
	stand.add_child(shape)
	platform.add_child(stand)
	var walnut=dye("864c49")
	var rim=dye("d38568")
	var charcoal=dye("263542")
	bulb.albedo_color=Color("ffe7c8")
	bulb.emission_enabled=true
	bulb.emission=Color("ffdfb0")
	bulb.emission_energy_multiplier=1.25
	drum(platform,Vector3(0,.075,0),radius,.33,walnut)
	drum(platform,Vector3(0,.72,0),radius-.17,.96,walnut)
	drum(platform,Vector3(0,1.216,0),radius-.11,.066,rim)
	drum(platform,Vector3(0,.265,0),radius,.05,rim)
	for i in 44:
		var a=TAU*i/44.
		var b=SphereMesh.new()
		b.radial_segments=10
		b.rings=5
		b.radius=.045
		b.height=.09
		prop(platform,b,Vector3(sin(a)*(radius-.166),1.07,cos(a)*(radius-.166)),bulb)
	for i in [-1.,1.]:
		# Compact rear fill cabinets, outside the brace footprint.
		var speaker=block(platform,Vector3(.42,.67,.33),Vector3(i*1.10,1.584,-.754),charcoal)
		speaker.rotation.y=i*.24
		var bezel=dye("cb9d79")
		var cone=dye("495766")
		for j in 2:
			var y=.167 if j else -.117
			var r=.104 if j else .163
			drum(speaker,Vector3(0,y,.169),r,.014,bezel).rotation.x=PI/2.
			drum(speaker,Vector3(0,y,.179),r-.013,.016,cone).rotation.x=PI/2.
			drum(speaker,Vector3(0,y,.19),r*.41,.012,charcoal).rotation.x=PI/2.
		var fill=SpotLight3D.new()
		platform.add_child(fill)
		fill.position=Vector3(i*1.5,3.3,3.2)
		fill.look_at(platform.to_global(Vector3(0,2.2,0)),Vector3.UP)
		fill.spot_range=6.6
		fill.spot_angle=42
		fill.light_color=Color("ffe9d6")
		_scene_quality.lamp(fill,false)
		lights.append(fill)
	var fp=FileAccess.open(folder+"plaza.bin",FileAccess.READ)
	var cache={}
	var floor_y=13.9 # surveyed ground floor of 4109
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
				paint.albedo_color=Color(.58,.55,.53)
				paint.emission_enabled=true
				paint.emission_operator=BaseMaterial3D.EMISSION_OP_MULTIPLY
				paint.emission_texture=paint.albedo_texture
				paint.emission=Color("fff9ed")
				paint.emission_energy_multiplier=.56
				paint.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			else:
				if not row.has("灯杆"):paint.albedo_color=Color(.87,.87,.87)
				paint.cull_mode=BaseMaterial3D.CULL_DISABLED
				paint.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				paint.alpha_scissor_threshold=.42
			cache[id]=paint
			# Decode at most one new sheet per frame while approaching.
			await get_tree().process_frame
		var size=Vector2(row["宽"],row["顶"]-row["底"])
		var mid=(row["顶"]+row["底"])/2
		if row.has("位置"):
			var p=row["位置"]
			var at=Vector3(p[0],platform.position.y+mid,p[1])
			fp.seek(int(row.backing[0]))
			var relief=fp.get_buffer(int(row.backing[1])).to_vector3_array()
			mount(at,size,relief,1.249-mid,charcoal,cache[id])
		else:
			var sheet=QuadMesh.new()
			sheet.size=size
			var a=row["两端"][0]
			var b=row["两端"][1]
			var p=Vector2((a[0]+b[0])*.5,(a[1]+b[1])*.5)
			var h=grade(p) if row.has("灯杆") else floor_y
			var panel=prop(self,sheet,Vector3(p.x,h+mid,p.y),cache[id])
			panel.rotation.y=atan2(a[1]-b[1],b[0]-a[0])
			if row.has("灯杆"):
				# A bracket clamped below the lantern clears its overhanging cap.
				# The survey sets pole centres and the lower edge at 3.6 m.
				var pole=row["灯杆"]
				var direction=signf(p.x-pole[0])
				panel.position.x+=direction*.24
				var mast=Vector3(pole[0]+direction*.30,h,pole[1])
				var bottom=2.76
				var top=row["顶"]+.08
				drum(self,mast+Vector3.UP*(bottom+top)*.5,.033,top-bottom,charcoal)
				for y in [bottom+.07,bottom+.33]:
					var collar=Vector3(pole[0],h+y,pole[1])
					drum(self,collar,.104,.068,charcoal)
					drum(self,collar+Vector3.RIGHT*direction*.15,.029,.30,charcoal).rotation.z=PI/2.
				for edge in [-1.,1.]:
					drum(panel,Vector3.UP*edge*(sheet.size.y*.5),.026,sheet.size.x+.18,charcoal).rotation.z=PI/2.
			else:
				# Clear the sill and the chord of the curved storefront.
				var outward=Vector3.RIGHT if p.x>25399. else Vector3.BACK
				var normal=panel.basis.z
				var front=signf(normal.dot(outward))
				panel.position+=normal*front*.125
				var back=BoxMesh.new()
				back.size=Vector3(sheet.size.x+.048,sheet.size.y+.048,.043)
				prop(panel,back,Vector3(0,0,-.026*front),charcoal)
				for y in [-.74,.74]:
					var bracket=BoxMesh.new()
					bracket.size=Vector3(.83,.04,.18)
					prop(panel,bracket,Vector3(0,y,-.136*front),charcoal)
	complete=true

# Lower just the 4109 street-facing sill. Both collision and rendering use
# the adjusted triangles. Keep its shaped cap and the sloping plinth intact.
static func lower_sill(vertices:PackedVector3Array):
	if vertices.size()!=2550:return
	for i in range(754*3,832*3):
		var v=vertices[i]
		if v.y>14.5 and v.z>10340.34 and v.x>25376.7 and v.x<25393.1:
			v.y-=.85
			vertices[i]=v


func block(parent,size:Vector3,at:Vector3,paint):
	var box=BoxMesh.new()
	box.size=size
	return prop(parent,box,at,paint)


func skin(vertices:PackedVector3Array,uv:PackedVector2Array):
	var normals=PackedVector3Array()
	for i in range(0,vertices.size(),3):
		var n=(vertices[i+2]-vertices[i]).cross(vertices[i+1]-vertices[i]).normalized()
		for j in 3:normals.append(n)
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	if not uv.is_empty():arrays[Mesh.ARRAY_TEX_UV]=uv
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh


func mount(at:Vector3,size:Vector2,vertices:PackedVector3Array,floor_y:float,paint,ink):
	# The print IS the front of the solid. No transparent rectangle or
	# duplicate face beneath it that could flicker against the artwork.
	var printed=PackedVector3Array()
	var rim=PackedVector3Array()
	var uv=PackedVector2Array()
	for i in range(0,vertices.size(),3):
		if vertices[i].z==0. and vertices[i+1].z==0. and vertices[i+2].z==0.:
			for j in 3:
				var v=vertices[i+j]
				printed.append(v)
				uv.append(Vector2(.5+v.x/size.x,.5-v.y/size.y))
		else:
			for j in 3:rim.append(vertices[i+j])
	var board=prop(self,skin(printed,uv),at,ink)
	board.rotation.y=PI/4.
	var white=dye("fffefa")
	white.roughness=.86
	prop(board,skin(rim,PackedVector2Array()),Vector3.ZERO,white).name="Backing"
	# A steel shoe, two socket lips and a triangular rear kickstand.
	block(board,Vector3(.42,.036,.40),Vector3(0,floor_y+.018,-.09),paint)
	var trim=dye("ac8061")
	for z in [.009,-.029]:
		block(board,Vector3(.26,.082,.020),Vector3(0,floor_y+.077,z),trim)
	var rise=.99
	block(board,Vector3(.047,rise,.042),Vector3(0,floor_y+.036+rise*.5,-.063),paint)
	block(board,Vector3(.14,.068,.025),Vector3(0,floor_y+.974,-.032),trim)
	var start=Vector3(0,floor_y+.034,-.254)
	var end=Vector3(0,floor_y+.78,-.081)
	var brace=block(board,Vector3(.037,start.distance_to(end),.03),(start+end)*.5,paint)
	brace.rotation.x=atan2(end.z-start.z,end.y-start.y)
	for x in [-.09,.09]:
		drum(board,Vector3(x,floor_y+.078,.023),.009,.009,paint).rotation.x=PI/2.
