extends Node3D
## West end of Deep Night Restaurant Street. Mounts follow the inset returns
## of the actual shops. Nothing here creates a streetlight or an entrance.
const D = preload("res://terrain/night/star_sign.gdshader")
const W = preload("res://terrain/night/star_window.gdshader")
const R = preload("res://terrain/night/star_ground.gdshader")
const S = preload("res://terrain/night/star_steam.gdshader")
const STRETCH = Rect2(25010.,10573.4,88.,13.2)
const WALLS = {
	10358:[10576.05,11.9],10357:[10576.,12.1],10356:[10576.,12.1],
	18164:[10573.65,12.1],10375:[10584.,11.6],10374:[10583.85,11.7],
	18168:[10585.1,11.8],18170:[10586.6,11.9],10373:[10584.05,11.9],18167:[10583.95,11.9]
}
# Centre x, owner, bottom, width, height, prints, stock, luminance.
const BLADES = [
	[25025.6,10358,3.3,.95,3.6,"串在签子上的丸子","酒杯","ffb06a",1.35],
	[25036.18,10357,3.6,.7,1.5,"小瓶子","小瓶子","a9e4d6",.75],
	[25041.1,10357,3.14,.62,1.3,"茶壶","茶壶","ffe3b4",1.],
	[25076.6,10356,3.25,.8,2.4,"三角饭团","酱油瓶","ffeccb",1.25],
	[25085.4,18164,3.28,1.,3.9,"冒热气的碗","冒热气的碗","ff8a5c",1.35],
	[25023.50,10375,3.47,.6,1.2,"五瓣花","五瓣花","ffd3d0",.7],
	[25034.9,10374,3.48,.95,2.85,"叉子和盘子","煎蛋","ffe9c2",1.3],
	[25045.84,10374,4.4,.7,2.1,"酒杯","酒杯","ff9f7a",1.05],
	[25055.09,18168,3.56,.62,1.25,"摇杆","摇杆","9fd3ea",.6],
	[25062.4,18170,3.46,.9,2.7,"煎蛋","串在签子上的丸子","ffd488",1.3],
	[25071.9,10373,3.5,.6,1.2,"五瓣花","五瓣花","ffd3d0",.7],
	[25084.1,18167,3.45,.8,2.4,"杯子","面包","ffdfae",1.15]]
const BOARDS = [
	[25030.3,10358,2.95,4.6,.72,"串在签子上的丸子","ffc489",1.05],
	[25040.1,10374,3.33,3.,.66,"叉子和盘子","fff0d2",1.],
	[25079.9,10356,2.95,4.4,.62,"三角饭团","fff2da",1.1]]
const RUNS = [
	[25025.8,25035.,10358,2.66,"ffb169",9],[25035.6,25045.85,10374,2.95,"ffe2b0",11],
	[25062.2,25070.,18170,2.83,"ff9a62",8],[25085.6,25094.6,18164,2.63,"ff9a62",9]]
# Windows measured on #740. Leave every doorway, mullion and counter open.
const SHOPS = [
	[10358,"ffcf95",2.6,[[25027.23,4.43,.3],[25032.73,3.09,.3]]],
	[10357,"e9fff4",1.3,[[25037.92,3.12,.3]]],
	[10356,"fff1d8",2.6,[[25078.21,1.66,.3],[25082.26,2.96,.3]]],
	[18164,"ffc07e",2.4,[[25093.24,3.09,.55]]],
	[10375,"ffe0c8",1.5,[[25025.32,4.32,.3],[25031.33,4.22,.3]]],
	[10374,"ffd9a2",2.6,[[25038.17,3.48,.55]]],
	[18168,"b9dcff",1.,[[25050.56,3.7,.3],[25054.62,.94,.3]]],
	[18170,"ffc588",2.5,[[25064.37,5.22,.55],[25069.48,1.52,.55]]],
	[10373,"ffe0c8",1.4,[[25074.16,4.41,.55],[25080.28,4.33,.55]]],
	[18167,"ffd9a6",2.3,[[25091.88,3.91,.55]]]]
var district_rect:=STRETCH
var world
var quality
var places
var icons:Array
var masks
var root:Node3D
var wet:=0.
var last:=-1.
var dark:=-1.
var limit:=-1
var casts:=false
var lamp_data:=[]
var mirrors:=[]
var finishes:=[]
var papers:=[]
var tiles:=[]
var stain:ShaderMaterial
var metal:=StandardMaterial3D.new()

func setup(scene):
	world=scene
	places=scene.get_node("places")
	quality=scene.get_node("/root/Quality")
	metal.albedo_color=Color("302932")
	metal.roughness=.73

func surface_wet(dt:float)->float:
	return maxf(world.sky.rain,move_toward(wet,0.,dt/45.))

func tick(eye:Vector3,t:float):
	var dt:=0. if last<0. else clampf(t-last,0.,3.)
	last=t
	wet=surface_wet(dt)
	var p=Vector2(eye.x,eye.z)
	if p.distance_to(p.clamp(district_rect.position,district_rect.end))>(208. if root else 172.) or absf(eye.y-12.)>160.:
		if root:_drop()
		return
	if not places.city_marks:return
	if not root:_build()
	var level=int(quality.level.lamps)
	var shadows=quality.level.shadows==3
	var h:float=world.sky.hour
	var sun:float=smoothstep(17.4,19.25,h)+1.-smoothstep(4.9,6.4,h)
	if absf(sun-dark)>.002 or (dark!=sun and (sun==1. or sun==0.)):
		dark=sun
		for mat in finishes:mat.set_shader_parameter("evening",dark)
		for row in papers:
			row[0].emission_energy_multiplier=.85*dark
	if level!=limit or shadows!=casts:
		limit=level
		casts=shadows
		_select()
	for entry in lamp_data:
		var l:OmniLight3D=entry[0]
		var energy:float=entry[1]*dark*(1.-smoothstep(36.,58.,l.position.distance_to(eye)))
		l.visible=entry[2] and energy>.004
		l.light_energy=energy
	stain.set_shader_parameter("wet",wet)
	for index in tiles:
		if not places.active.has(index):continue
		for mesh in places.active[index].get_children():
			if mesh is MeshInstance3D and mesh.material_override==places.materials[0]:
				if dark>.001 and (wet>.001 or limit<2):
					if not mesh.material_overlay:mesh.material_overlay=stain
				elif mesh.material_overlay==stain:mesh.material_overlay=null

func _drop():
	for index in tiles:
		if places.active.has(index):
			for mesh in places.active[index].get_children():
				if mesh is MeshInstance3D and mesh.material_overlay==stain:mesh.material_overlay=null
	root.queue_free()
	root=null
	lamp_data.clear()
	mirrors.clear()
	finishes.clear()
	papers.clear()
	tiles.clear()
	masks=null
	stain=null
	dark=-1.
	limit=-1

func _select():
	# Round-robin cuts retain lights on both sides, not just at one end.
	var budget:int=[15,30,60][limit]
	for i in lamp_data.size():
		var item=lamp_data[i]
		item[2]=((i*17)%lamp_data.size())<budget
		var shadow=casts and i in [1,9,24,26]
		quality.lamp(item[0],shadow)
	var spots:Array[Vector4]=[]
	var colors:Array[Vector4]=[]
	var count:int=mini([8,20,40][limit],mirrors.size())
	for i in 40:
		var mark=mirrors[(i*17)%mirrors.size()]
		var c:Color=mark[1].srgb_to_linear()
		spots.append(Vector4(mark[0].x,mark[0].y,mark[0].z,mark[3]))
		colors.append(Vector4(c.r,c.g,c.b,mark[2]))
	stain.set_shader_parameter("sources",spots)
	stain.set_shader_parameter("tints",colors)
	stain.set_shader_parameter("count",count)
	stain.set_shader_parameter("wash",_wash() if limit<2 else null)
	stain.set_shader_parameter("diffuse",limit<2)

# At lower lamp counts the omitted sources retain their soft diffuse
# footprint on the same paving. No reflected streaks when dry. Built once
# per quality change, 45*28*28 small neighbourhoods at most.
func _wash() -> Texture2D:
	var image=Image.create_empty(176,27,false,Image.FORMAT_RGBA8)
	for item in lamp_data:
		if item[2]:continue
		var l:OmniLight3D=item[0]
		var c:Color=l.light_color.srgb_to_linear()
		c.a=0.
		var pixel=(Vector2(l.position.x,l.position.z)-Vector2(25010.,10573.25))*2.-Vector2(.5,.5)
		var h=maxf(.7,l.position.y-12.)
		var reach=l.omni_range*2.
		var radius=sqrt(maxf(reach*reach-h*h*4.,0.))
		for row in range(maxi(0,floori(pixel.y-radius)),mini(27,ceili(pixel.y+radius))):
			for x in range(maxi(0,floori(pixel.x-radius)),mini(176,ceili(pixel.x+radius))):
				var d2:float=pixel.distance_squared_to(Vector2(x,row))*.25+h*h
				var distance=sqrt(d2)
				var fade=1.-smoothstep(l.omni_range*.53,l.omni_range,distance)
				var gain:float=fade*item[1]*h/pow(distance,2.25)
				image.set_pixel(x,row,image.get_pixel(x,row)+c*gain*.49)
	return ImageTexture.create_from_image(image)

func _build():
	root=Node3D.new()
	add_child(root)
	masks=places.city_marks.material.get_shader_parameter("masks")
	icons=JSON.parse_string(FileAccess.get_file_as_string("res://town/star/marks.json")).icons
	var zone=places.districts.star
	for index in range(zone[1],zone[2]):
		var cell=places.cells[index]
		var box:AABB=cell[0]
		if cell[1]==1 and Rect2(box.position.x,box.position.z,box.size.x,box.size.z).intersects(STRETCH):
			tiles.append(index)
	for row in BLADES:_blade(row)
	for row in BOARDS:_board(row)
	for row in RUNS:_lanterns(row)
	for row in SHOPS:_window(row)
	_steam(Vector3(25085.4,19.34,10574.4))
	_steam(Vector3(25030.3,15.1,10576.56))
	stain=_shader(R)
	stain.set_shader_parameter("grain",world.fields[5])
	assert(lamp_data.size()==60 and mirrors.size()==38)

func _shader(shader):
	var mat=ShaderMaterial.new()
	mat.shader=shader
	finishes.append(mat)
	return mat

func _show(shape:Mesh,p:Vector3,mat:Material,turn:=0.):
	var node=MeshInstance3D.new()
	node.mesh=shape
	node.material_override=mat
	node.position=p
	node.rotation.y=turn
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	quality.distance(node,"scenery",0.,87.,14.)
	node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	root.add_child(node)

func _box(p:Vector3,size:Vector3):
	var box=BoxMesh.new()
	box.size=size
	_show(box,p,metal)

func _light(at:Vector3,tint:Color,energy:float,reach:float):
	var l=OmniLight3D.new()
	l.position=at
	l.light_color=tint
	l.omni_range=reach
	l.omni_attenuation=1.25
	l.visible=false
	root.add_child(l)
	lamp_data.append([l,energy,false])

func _print_face(a,b,stock,gain,cells):
	var mat=_shader(D)
	mat.set_shader_parameter("masks",masks)
	mat.set_shader_parameter("stock",Color(stock))
	mat.set_shader_parameter("first",icons.find(a))
	mat.set_shader_parameter("second",icons.find(b))
	mat.set_shader_parameter("cells",cells)
	mat.set_shader_parameter("strength",gain*.65)
	return mat

func _blade(r:Array):
	var wall=WALLS[r[1]]
	var side=signf(wall[0]-10580.)
	var width:float=r[3]
	var height:float=r[4]
	var lip:float=wall[0]+(.15 if r[0]==25045.84 else 0.)
	# Clear the projecting bay, run the arms back to the recessed upper wall.
	var gap:=.46 if r[1]==18167 else .30
	var fixing:=.047
	var p=Vector3(r[0],wall[1]+r[2]+height*.5,lip-side*(gap+width*.5))
	_box(p,Vector3(.24,height+.1,width+.10))
	var ink=_print_face(r[5],r[6],r[7],r[8],Vector2(1,maxf(1.,roundf(height/width))))
	var panel=QuadMesh.new()
	panel.size=Vector2(width,height)
	for d in [-1.,1.]:
		_show(panel,p+Vector3(.128*d,0,0),ink,d*PI/2.)
		_box(p+Vector3(0,d*height*.36,side*(width*.5+(gap+fixing-.015)*.5)),Vector3(.058,.058,gap+fixing+.015))
		_light(p+Vector3(d*1.1,-.3,-side*.9),Color(r[7]),r[8]*.45*sqrt(height/2.5),8.)
	mirrors.append([p,Color(r[7]),r[8]*.55,width*.55])

func _board(r:Array):
	var wall=WALLS[r[1]]
	var side=signf(wall[0]-10580.)
	var reach:=.54 if r[1]==10356 else .3
	var p=Vector3(r[0],wall[1]+r[2]+r[4]*.5,wall[0]-side*reach)
	for end in [-.39,.39]:
		_box(p+Vector3(r[3]*end,0,side*(reach+.06)*.5),Vector3(.095,.17,reach))
	_box(p,Vector3(r[3]+.12,r[4]+.12,.24))
	var panel=QuadMesh.new()
	panel.size=Vector2(r[3],r[4])
	var ink=_print_face(r[5],r[5],r[6],r[7],Vector2(roundf(r[3]/r[4]/1.5),1))
	_show(panel,p-Vector3(0,0,side*.13),ink,0. if side<0. else PI)
	_light(p-Vector3(0,.2,side*.8),Color(r[6]),r[7]*.51,6.)
	mirrors.append([p,Color(r[6]),r[7]*.35,r[3]*.4])

func _batch(mesh:Mesh,mat:Material,points:Array):
	var batch=MultiMesh.new()
	batch.transform_format=MultiMesh.TRANSFORM_3D
	batch.mesh=mesh
	batch.instance_count=points.size()
	for i in points.size():
		batch.set_instance_transform(i,Transform3D(Basis.IDENTITY,points[i]-points[0]))
	var node=MultiMeshInstance3D.new()
	node.multimesh=batch
	node.position=points[0]
	node.material_override=mat
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	quality.distance(node,"scenery",0.,87.,14.)
	node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	root.add_child(node)

func _lanterns(r:Array):
	var wall=WALLS[r[2]]
	var side=signf(wall[0]-10580.)
	var center=Vector3((r[0]+r[1])*.5,wall[1]+r[3],wall[0]-.74*side)
	var n:int=r[5]
	var tint=Color(r[4])
	var m=StandardMaterial3D.new()
	m.albedo_color=tint.darkened(.25)
	m.emission_enabled=true
	m.emission=tint
	papers.append([m])
	var lights=[]
	var ends=[]
	var wire=[]
	for i in range(n+1):
		var p=Vector3(lerpf(r[0],r[1],float(i)/n),center.y,center.z)
		lights.append(p)
		for d in [-.2,.2]:ends.append(p+Vector3.UP*d)
		wire.append(p+Vector3.UP*.245)
		if i%3==1:
			_light(p-Vector3(0,.25,side*.25),tint,.43,4.6)
			mirrors.append([p,tint,.28,.35])
	var ball=SphereMesh.new()
	ball.radius=.17
	ball.height=.40
	ball.radial_segments=16
	ball.rings=10
	_batch(ball,m,lights)
	var cap=CylinderMesh.new()
	cap.top_radius=.073
	cap.bottom_radius=.073
	cap.height=.051
	cap.radial_segments=12
	_batch(cap,metal,ends)
	var tie=BoxMesh.new()
	tie.size=Vector3(.011,.07,.011)
	_batch(tie,metal,wire)
	_box(center+Vector3.UP*.28,Vector3(r[1]-r[0]+.23,.035,.035))
	for x in [r[0],center.x,r[1]]:
		_box(Vector3(x,center.y+.28,center.z+side*.42),Vector3(.038,.036,.87))

func _window(r:Array):
	var wall=WALLS[r[0]]
	var side=signf(wall[0]-10580.)
	var color=Color(r[1])
	var paper=r[0] in [10358,18170,18164]
	var points=[]
	for span in r[3]:
		var pane=QuadMesh.new()
		pane.size=Vector2(span[1]-.12,2.35-span[2])
		var g=_shader(W)
		g.set_shader_parameter("tint",color.lerp(Color("ffb35e"),.45 if paper else .12))
		g.set_shader_parameter("strength",.95 if paper else .55+.12*r[2])
		g.set_shader_parameter("paper",paper)
		g.set_shader_parameter("columns",roundf(pane.size.x/.42))
		var p=Vector3(span[0],wall[1]+span[2]+.05+pane.size.y*.5,wall[0]+side*.18)
		_show(pane,p,g)
		points.append(p)
	var a:Vector3=points[0]
	var b:Vector3=points[-1]
	if points.size()==1:
		a.x-=.21*r[3][0][1]
		b.x+=.21*r[3][0][1]
	for at in [a,b]:
		_light(Vector3(at.x,wall[1]+2.48,wall[0]+side*2.1),color,r[2],7.)
	mirrors.append([(a+b)*.5,color,r[2]*.10,1.6])

func _steam(p:Vector3):
	var mat=_shader(S)
	mat.set_shader_parameter("grain",world.fields[5])
	for k in range(3):
		var sprite=QuadMesh.new()
		sprite.size=Vector2(1.3+.3*k,1.5)
		_show(sprite,p+Vector3(.12*k,.55*k,.05*k),mat)
