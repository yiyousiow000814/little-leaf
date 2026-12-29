extends Node3D
## Independent lighting and modular construction yard. No world-map data.
const Cottage=preload("res://kit/cottage.gd")
var climate=preload("res://kit/climate.gd").new()
var plants=preload("res://kit/meadow.gd").new()
var cam=Camera3D.new()
var houses={}
var runoff=preload("res://kit/runoff.gd").new()
var open=false
var automated=false
var views=[
	["Court",Vector3(6.9,4.1,18.),Vector3(0,1.95,1.4),10.35,0.,55.],
	["Clay",Vector3(-8.96,2.19,9.81),Vector3(-4.62,2.25,1.56),10.5,0.,52.],
	["Reed",Vector3(9.21,2.22,9.56),Vector3(4.33,2.24,1.41),9.25,0.,55.],
	["Window",Vector3(-.69,1.735,5.18),Vector3(-2.51,1.627,2.46),9.75,0.,51.],
	["Harvest",Vector3(-12.3,1.49,3.83),Vector3(-10.77,1.5,-4.8),16.7,0.,58.],
	["Sea",Vector3(-14.1,2.76,-6.),Vector3(-2.,1.28,-20.),12.,0.,61.],
	["Sunset",Vector3(-14.1,2.76,-6.),Vector3(5.,3.64,-21.),17.69,0.,58.],
	["Evening",Vector3(6.9,4.1,18.),Vector3(0,1.95,1.4),18.25,0.,55.],
	["Night",Vector3(6.9,4.1,18.),Vector3(0,1.95,1.4),21.,0.,55.],
	["Rain",Vector3(-6.48,1.62,9.38),Vector3(-3.24,1.56,1.),15.2,1.,59.],
	["Moon",Vector3(-14.,2.25,-7.5),Vector3(9.,5.58,-22.),5.18,0.,57.],
	["Storm",Vector3(-14.1,2.76,-6.),Vector3(-2.,1.28,-20.),12.,1.,61.],
	["Eaves",Vector3(3.21,4.39,6.3),Vector3(1.31,4.1,.65),10.,0.,54.],
	["Puddles",Vector3(-6.53,.73,7.53),Vector3(-3.88,.32,4.13),17.3,1.,52.],
	["Under",Vector3(-4.6,1.8,4.72),Vector3(-6.46,2.22,2.63),14.2,1.,65.],
	["Porch",Vector3(-7.6,1.54,5.05),Vector3(-5.37,1.42,2.52),19.37,0.,54.],
	["Hearth",Vector3(8.75,1.91,4.67),Vector3(6.26,1.44,2.46),16.76,0.,60.],
	["Ridge",Vector3(2.13,6.98,4.62),Vector3(-.3,4.46,.31),8.,0.,55.],
	["Dawn",Vector3(6.9,4.1,18.),Vector3(0,1.95,1.4),6.45,0.,55.]
]

# Stepped elevations only in this isolated construction yard. The three town
# surveys are never opened here. Positive Z is downhill from the front steps.
func bed(p:Vector2) -> Vector3:
	var x=p.x
	var z=p.y
	var entrance=abs(abs(x)-4.5)
	var path=1.-smoothstep(.55,1.07,minf(entrance,absf(z-6.1)))
	var slope=clampf((z-3.09)*.012,0.,.05)
	var valley=.018*exp(-pow((z-5.99+.18*sin(x*1.2))/.73,2.))
	var ridge=.008*sin(3.*x+.89*z)+.005*cos(4.*z-1.72*x)+.004*cos(7.55*x+3.*z)
	var offset=path*(-slope-valley+ridge*smoothstep(3.1,3.58,z))
	var edge=smoothstep(2.96,3.37,z)*(1.-smoothstep(7.25,8.4,z))*(1.-smoothstep(7.9,9.35,absf(x)))
	return Vector3(offset*edge,1.,lerpf(6.2,1.44,path*edge))

func seabed(x:float,z:float)->float:
	var shore=-8.68+sin(.29*x)*1.11+sin(.87*x)*.37+.21*sin(x*1.84)+.96*sin(.15*x-1.3)
	var depth=minf(0.,(z-shore)*.219)+(1.-smoothstep(-28.,-12.,z))*minf(0.,z+12.)*.39
	return depth+smoothstep(.74,2.7,-depth)*(.32*sin(x*.62+z*.32)+.24*sin(z*.687))

func survey_sea(mat:ShaderMaterial):
	var extent=Rect2(-64.,-40.,128.,40.)
	var heights=Image.create(512,160,false,Image.FORMAT_RF)
	for x in 512:
		for z in 160:
			var at=extent.position+Vector2(x+.5,z+.5)*.25
			heights.set_pixel(x,z,Color(seabed(at.x,at.y),0.,0.))
	mat.set_shader_parameter("sea_rect",Vector4(extent.position.x,extent.position.y,extent.size.x,extent.size.y))
	mat.set_shader_parameter("bathymetry",ImageTexture.create_from_image(heights))

func grid(ocean:bool):
	# Falloff increases offshore. Both distant and shallow water share vertices.
	var mesh=ArrayMesh.new()
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var steps=[]
	for i in range(-155,156):
		steps.append(i*.247+sign(i)*pow(maxi(0,absi(i)-120),3)*.053)
	for k in range(205):
		var z=12.-k*.238-pow(maxi(0,k-167),3)*.046 if ocean else 5.6+(100.-k)*.145+sign(100-k)*pow(maxi(0,absi(k-100)-38),2)*.0098
		for j in steps.size():
			var x=steps[j]
			var y=-.82 if ocean else seabed(x,z)
			st.set_normal(Vector3.UP)
			st.add_vertex(Vector3(x,y,z))
			if j*k:
				var i=k*steps.size()+j
				for a in [i-312,i,i-311,i,i-312,i-1]:st.add_index(a)
	st.commit(mesh)
	var layer=MeshInstance3D.new()
	layer.mesh=mesh
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://kit/sea.gdshader") if ocean else preload("res://kit/shore.gdshader")
	if ocean:survey_sea(mat)
	else:
		var rect=runoff.bounds
		mat.set_shader_parameter("wet_area",Vector4(rect.position.x,rect.position.y,rect.size.x,rect.size.y))
		mat.set_shader_parameter("basin",runoff.texture)
	climate.receivers.append(mat)
	layer.material_override=mat
	add_child(layer)

func _ready():
	add_child(cam)
	cam.near=.047
	cam.far=1850.
	preload("res://quality/access.gd").current().screen(get_viewport())
	add_child(climate)
	climate.setup(cam)
	climate.drops.shore_z=-8.
	climate.wind_materials.append(plants._material)
	runoff.setup(Rect2(-9.6,2.35,19.2,6.4),Vector2i(120,40),bed)
	climate.drops.set_terrain(runoff.texture,runoff.bounds)
	grid(false)
	grid(true)
	for j in range(7):plants.meadow(self,Vector3(-19.+6*j,0,-6.74),Vector2(5.9,1.22),238+j)
	var surfaces=Cottage.Finishes.new()
	for key in [&"Kiln",&"Reed"]:
		var b=Cottage.new()
		houses[key]=b
		add_child(b)
		b.position.x=-4.5 if key==&"Kiln" else 4.5
		b.build(key,"tiles" if key==&"Kiln" else "thatch",climate,plants,surfaces)
		runoff.shelter(b,Vector2(4.3,3.1))
	runoff.refresh()
	var objects=Cottage.Outdoor.new()
	var mats=Cottage.palette(surfaces)
	climate.register_glass(mats.lantern,3.4)
	for x in [-9.,.23,9.3]:
		var l=objects.lamp(self,Vector3(x,0,4.75),mats)
		l.omni_range=8.
		l.light_color=Color("ffbb72")
		climate.register_light(l,3.43)
	for span in [[-14.,-5.73],[-3.25,3.25],[5.73,13.8]]:
		objects.fence(self,Vector3(span[0],-.012,4.95),Vector3(span[1],-.012,4.95),mats)
		plants.meadow(self,Vector3((span[0]+span[1])*.5,0,4.23),Vector2(span[1]-span[0],1.83),int(span[0]*100))
	for i in [-1,1]:
		plants.wheat(self,Vector3(16.3*i,.0,-.89),Vector2(12.,10.7),612+i)
		plants.meadow(self,Vector3(13.7*i,.0,8.11),Vector2(10.,7.),962+i)
		plants.meadow(self,Vector3(6.*i,.0,-5.39),Vector2(12.,3.),856+i)
		plants.meadow(self,Vector3(7.*i,.0,13.7),Vector2(15.,9.4),865+i)
	for k in [-9.84,-6.69,-2.13,1.72,7.79,9.79]:
		for j in range(4):
			plants.shrub(self,Vector3(k+cos(j*2.)*.57,.0,4.17+.46*sin(j*2.16)),int(k*82)+j,.76+.25*cos(j*2.43+k))
	for i in range(25):
		var p:Vector3
		if i<6:p=[Vector3(-10.63,0,-4.7),Vector3(11.13,0,3.8),Vector3(2.,0,-6.17),Vector3(7.82,0,-5.9),Vector3(-6.,0,-5.94),Vector3(-2.5,0,-5.76)][i]
		else:p=Vector3((-1 if i%2 else 1)*(19.+cos(i*1.22)*2.7),0,7.+i-6.)
		plants.tree(self,p,751+i,.84+.35*sin(i*3.6))
	apply(0)
	var args=OS.get_cmdline_user_args()
	if args.has("--photos") or args.has("--reel"):
		automated=true
		capture.call_deferred(args.has("--reel"))

func apply(index):
	var v=views[index]
	cam.fov=v[5]
	cam.look_at_from_position(v[1],v[2])
	climate.hour=v[3]
	climate.rain=v[4]
	climate.target_rain=v[4]
	climate.advance(0.)
	runoff.clear()
	climate.drops.set_weather(cam,climate.rain,climate.day,1.8 if climate.rain>0. else 10.)
	if climate.rain>0.:
		runoff.refresh()
		for j in 55:runoff.step(climate.rain)
		runoff.upload()

func capture(reel):
	var folder=OS.get_environment("CAFE_OUT").path_join("Studio")
	DirAccess.make_dir_recursive_absolute(folder)
	for j in range(6):await RenderingServer.frame_post_draw
	if reel:
		await movie(folder)
	else:
		for i in views.size():
			apply(i)
			for j in range(6):await RenderingServer.frame_post_draw
			save(folder,views[i][0])
	get_tree().quit()

func save(folder,tag):
	var path=folder.path_join(tag+".jpg")
	if get_viewport().get_texture().get_image().save_jpg(path,.966)!=OK:
		push_error(path)
		get_tree().quit(1)
	print(tag)

func movie(folder):
	for shot in [[0,87,11.2],[3,94,10.],[17,85,9.4],[16,87,16.9],[4,100,16.88],[5,105,12.],[11,72,14.3],[9,75,15.6],[14,100,14.5],[13,230,17.36],[6,102,18.15],[7,140,20.],[15,90,20.],[10,95,5.33],[18,90,7.5]]:
		apply(shot[0])
		if shot[0]==13:climate.target_rain=0.
		if shot[0]==5:climate.target_rain=1.
		var distance=0.25 if shot[0] in [3,4,14,15,16,17] else 1.
		if shot[0] in [5,11,13]:distance=0.
		var v=views[shot[0]]
		for i in range(shot[1]):
			var t=i/float(shot[1]-1)
			var a=t*t*(3.-2.*t)
			if shot[0]==3:houses[&"Kiln"].hinge.rotation.y=deg_to_rad(92.)*smoothstep(.06,.44,t)*(1.-smoothstep(.58,.97,t))
			cam.look_at_from_position(v[1]+Vector3(-1.8*a,.0,-.76*a)*distance,v[2])
			climate.hour=lerpf(v[3],shot[2],a)
			climate.advance(0.)
			await RenderingServer.frame_post_draw
			save(folder,"Frame%04d"%frame)
			frame+=1
var frame=0

func _input(e):
	if automated:return
	if e is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		cam.rotation.y-=e.relative.x*.003
		cam.rotation.x=clampf(cam.rotation.x-e.relative.y*.003,-1.52,1.52)
	if e is InputEventKey and e.pressed and not e.echo:
		match e.keycode:
			KEY_T:climate.rate=.52 if climate.rate==0. else 0.
			KEY_R:climate.target_rain=1.-climate.target_rain
			KEY_E:open=not open
			KEY_N:apply(8 if climate.day>.5 else 0)
			_:
				if e.keycode>=KEY_1 and e.keycode<=KEY_9:apply(e.keycode-KEY_1)

func _process(dt):
	runoff.advance(dt,climate.rain)
	if automated:return
	var d=Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),int(Input.is_key_pressed(KEY_SPACE))-int(Input.is_key_pressed(KEY_CTRL)),int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	cam.position+=cam.basis*d.normalized()*dt*5.
	for b in houses.values():
		b.hinge.rotation.y=move_toward(b.hinge.rotation.y,deg_to_rad(92.) if open else 0.,dt*1.67)
