extends Node3D
## East Sea farm and the six-conductor network. Anchors are in world metres.
const DIR := "res://terrain/power/sea/"
const DAM := "res://terrain/power/dam/material/"
const PARTS := {
	"tower":["band","foot","glow","seam","steel","white","yellow"],
	"rotor":["band","seam","white"],
	"mast":["band","foot","galv","insul","steel"]
}
const PAINT := {
	"white":["eef1ee","e2e8e8",.38],"seam":["8f9aa3","9aa5ad",.3],
	"band":["e2684f","d95f4a",.3],"yellow":["e9b23c","dfa634",.25],
	"steel":["8d989f","a3acb1",.3],"galv":["93a3a3","a7b4b1",.28],"insul":["6fa39b","8dbdb0",.7]
}
const BASE_YAW := .55
const SECTIONS := 24
var host
var masts:Array
var spans:Array
var sockets:Array
var anchors:Array
var positions:=PackedVector3Array()
var axes:=PackedVector3Array()
var active:={}
var cables:={}
var materials:={}
var models:={}
var farm:Node3D
var rotors:Array[Node3D]=[]
var phase:=0.
var rpm:=6.
var yaw:=BASE_YAW
var last_t:=-1.
var last_reach:=-1.
var last_eye:=Vector3.INF
var fill:=-1.
var bar_mesh:CylinderMesh

func _data(file:String):
	return JSON.parse_string(FileAccess.get_file_as_string(DIR+file+".json"))

func setup(world):
	host=world
	if host.has_node("crossings"):
		host.get_node("crossings").world_owns_grid=true
	var grid:Dictionary=_data("grid")
	masts=grid.towers
	spans=grid.spans
	sockets=_data("sockets")
	anchors=_data("wind")
	for m in masts:
		positions.append(Vector3(m[0],m[1],m[2]))
		axes.append(Basis(Vector3.UP,-m[3]).x)

func _prepare():
	var quality=preload("res://quality/access.gd").current()
	var concrete:=ShaderMaterial.new()
	concrete.shader=load(DAM+"stone.gdshader")
	for channel in ["col","nor"]:
		var image:=Image.load_from_file(DAM+"dress_"+channel+".png")
		image=quality.fit_texture(image)
		if not image.has_mipmaps():image.generate_mipmaps()
		concrete.set_shader_parameter(channel,ImageTexture.create_from_image(image))
	concrete.set_shader_parameter("size",2.)
	concrete.set_shader_parameter("bump",.5)
	concrete.set_shader_parameter("tint",Vector3(.93,.95,.97))
	materials.foot=concrete
	for key in PAINT:
		var c:Array=PAINT[key]
		var m:=ShaderMaterial.new()
		m.shader=load(DIR+"material/metal.gdshader")
		m.set_shader_parameter("paint",Color(c[0]))
		m.set_shader_parameter("paint2",Color(c[1]))
		m.set_shader_parameter("shine",c[2])
		m.set_shader_parameter("kind",2. if key=="white" else 0.)
		materials[key]=m
	for key in ["glow"]:
		var lamp:=ShaderMaterial.new()
		lamp.shader=load(DAM+"glow.gdshader")
		materials[key]=lamp
	var wire:=StandardMaterial3D.new()
	wire.albedo_color=Color("3d4851")
	wire.roughness=.78
	wire.cull_mode=BaseMaterial3D.CULL_DISABLED
	materials.wire=wire
	bar_mesh=CylinderMesh.new()
	bar_mesh.height=1.
	bar_mesh.top_radius=.5
	bar_mesh.bottom_radius=.5
	bar_mesh.radial_segments=8
	bar_mesh.rings=0

func _piece(parent:Node3D,mesh:Mesh,key:String)->MeshInstance3D:
	var part:=MeshInstance3D.new()
	part.name=key
	part.mesh=mesh
	part.material_override=materials[key]
	part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	parent.add_child(part)
	return part

func _model(parent:Node3D,kind:String):
	for part in PARTS[kind]:
		var file:String=DIR+"models/"+kind+"/"+part+".res"
		if not models.has(file):models[file]=load(file)
		var node:=_piece(parent,models[file],part)
		if kind=="tower":node.extra_cull_margin=5.

func _body(parent:Node3D,label:String,at:Vector3,angle:float)->StaticBody3D:
	var body:=StaticBody3D.new()
	body.name=label
	body.transform=Transform3D(Basis(Vector3.UP,angle),at)
	body.collision_layer=8
	body.collision_mask=0
	parent.add_child(body)
	return body

func _solid(body:StaticBody3D,p:Vector3,radius:float,bottom:float,top:float):
	var shape:=CylinderShape3D.new()
	shape.radius=radius
	shape.height=top-bottom
	var hit:=CollisionShape3D.new()
	hit.position=p+Vector3.UP*((top+bottom)*.5)
	hit.shape=shape
	body.add_child(hit)

func _offshore():
	farm=Node3D.new()
	farm.name="EastSea"
	add_child(farm)
	for i in anchors.size():
		var t:Array=anchors[i]
		var tower:=_body(farm,"Turbine%d"%i,Vector3(t[0],0,t[1]),BASE_YAW)
		_model(tower,"tower")
		_solid(tower,Vector3.ZERO,6.89,-6.,3.1)
		_solid(tower,Vector3.ZERO,3.22,3.1,8.2)
		_solid(tower,Vector3.ZERO,4.53,8.2,8.4)
		_solid(tower,Vector3.ZERO,2.72,8.4,13.)
		for sign_x in [-1.,1.]:_solid(tower,Vector3(1.05*sign_x,0.,7.55),.24,-3.,3.5)
		var rotor:=Node3D.new()
		rotor.name="Rotor"
		tower.add_child(rotor)
		_model(rotor,"rotor")
		rotors.append(rotor)

# Join all four surveyed feet independently. Deep fills use a cross-braced
# steel extension above the sill instead of a solid wall across the hillside.
func _brace(beams:Array,a:Vector3,b:Vector3,d:float):
	var up:=(b-a).normalized()
	var side:=up.cross(Vector3.FORWARD if absf(up.z)<.9 else Vector3.RIGHT).normalized()
	var basis:=Basis(side*d,b-a,side.cross(up)*d)
	beams.append(Transform3D(basis,(a+b)*.5))

func _supports(body:StaticBody3D,m:Array):
	var legs:=[Vector3(-2.75,0,-2.75),Vector3(-2.75,0,2.75),Vector3(2.75,0,-2.75),Vector3(2.75,0,2.75)]
	var beams:=[]
	for j in 4:
		var p:Vector3=legs[j]
		var low:float=m[j+4]-m[1]
		_solid(body,p,.62,minf(-.8,low),.55)
		_solid(body,p,.19,.55,2.55)
		if low>=-.8:continue
		var top:float=low+1.05 if low< -3. else -.79
		var stone:=CylinderMesh.new()
		stone.top_radius=.62
		stone.bottom_radius=.62
		stone.height=top-low
		stone.rings=0
		stone.radial_segments=12
		_piece(body,stone,"foot").position=p+Vector3.UP*((low+top)*.5)
		if top<-.8:
			_brace(beams,p+Vector3.UP*top,p-Vector3.UP*.77,.54)
			for neighbor in [j^1,j^2]:
				if neighbor<j:continue
				var bottom:=maxf(top,m[4+neighbor]-m[1]+1.05)
				if bottom> -3.:continue
				var steps:=ceili((-bottom-.8)/4.5)
				var other:Vector3=legs[neighbor]
				for k in steps:
					var lo:=Vector3.UP*lerpf(bottom,-.8,float(k)/steps)
					var hi:=Vector3.UP*lerpf(bottom,-.8,float(k+1)/steps)
					_brace(beams,p+lo,other+hi,.13)
					_brace(beams,p+hi,other+lo,.13)
					_brace(beams,p+lo,other+lo,.17)
	if beams.is_empty():return
	var rods:=MultiMesh.new()
	rods.transform_format=MultiMesh.TRANSFORM_3D
	rods.mesh=bar_mesh
	rods.instance_count=beams.size()
	for i in beams.size():rods.set_instance_transform(i,beams[i])
	var frame:=MultiMeshInstance3D.new()
	frame.multimesh=rods
	frame.material_override=materials.galv
	body.add_child(frame)

func _mast(i:int):
	var m:Array=masts[i]
	var tower:=_body(self,"Grid%d"%i,positions[i],-m[3])
	_model(tower,"mast")
	_supports(tower,m)
	active[i]=tower

func _span(i:int,a:int,b:int):
	var vertices:=PackedVector3Array()
	var indices:=PackedInt32Array()
	var normals:=PackedVector3Array()
	var chord:=positions[b]-positions[a]
	var sag:=.03*Vector2(chord.x,chord.z).length()
	var same:=1. if axes[a].dot(axes[b])>=0. else -1.
	for s in sockets:
		var start:Vector3=axes[a]*s[0]+Vector3.UP*s[1]
		var end:Vector3=chord+axes[b]*(s[0]*same)+Vector3.UP*s[1]
		var across:=(end-start).cross(Vector3.UP).normalized()
		for k in SECTIONS+1:
			var u:=float(k)/SECTIONS
			var point:=start.lerp(end,u)-Vector3.UP*(4.*sag*u*(1.-u))
			var up:=across.cross(end-start-Vector3.UP*(4.*sag*(1.-2.*u))).normalized()
			var index:=vertices.size()
			for n in [across,up,-across,-up]:
				vertices.append(point+n*.025)
				normals.append(n)
			if k==0:continue
			for side in 4:
				var l:=index+side
				var r:=index+(side+1)%4
				indices.append_array(PackedInt32Array([l-4,r-4,l,r-4,r,l]))
	var arr:=[]
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX]=vertices
	arr[Mesh.ARRAY_NORMAL]=normals
	arr[Mesh.ARRAY_INDEX]=indices
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	var cable:=_piece(self,mesh,"wire")
	cable.name="Cables%d"%i
	cable.position=positions[a]
	cable.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cables[i]=cable

func _stream(eye:Vector3,reach:float):
	var keep:={}
	var near:=maxf(650.,1250.*reach)
	var east:=eye.distance_to(Vector3(27430.,60.,13320.))<maxf(2000.,3200.*reach)
	if materials.is_empty() and east:_prepare()
	if east and not farm:_offshore()
	elif not east and farm:
		farm.queue_free()
		farm=null
		rotors.clear()
	for i in spans.size():
		var a:=int(spans[i][0])
		var b:=int(spans[i][1])
		if eye.distance_squared_to(Geometry3D.get_closest_point_to_segment(eye,positions[a],positions[b]))>near*near:
			if cables.has(i):
				cables[i].queue_free()
				cables.erase(i)
			continue
		if materials.is_empty():_prepare()
		keep[a]=true
		keep[b]=true
		if not cables.has(i):_span(i,a,b)
	for i in active.keys():
		if not keep.has(i):
			active[i].queue_free()
			active.erase(i)
	for i in keep:
		if not active.has(i):_mast(i)

func tick(eye:Vector3,t:float):
	var reach:float=host.horizon_scale
	if last_eye.distance_squared_to(eye)>576. or last_reach!=reach:
		last_reach=reach
		last_eye=eye
		_stream(eye,reach)
	var sky=host.sky
	var day:=clampf(sky.day,0.,1.) if sky else 1.
	var wind:=Vector2(.85,.53)
	if sky:wind=sky.wind*(1.+sky.rain) if sky.storm_wind.is_zero_approx() else sky.storm_wind
	var dt:=maxf(0.,t-last_t) if last_t>=0. else 0.
	last_t=t
	rpm=lerpf(6.,13.,clampf(wind.length()*.5,0.,1.))
	phase=fposmod(phase+rpm*TAU*dt/60.,TAU)
	if not wind.is_zero_approx():
		var target:=atan2(-wind.x,-wind.y)
		yaw=target if dt==0. else rotate_toward(yaw,target,.09*dt)
	if active.is_empty() and not farm:return
	if absf(fill-day)>.005:
		fill=day
		for key in PAINT.keys()+["foot"]:
			materials[key].set_shader_parameter("fill",lerpf(.075,.76,day))
	if not farm:return
	var turn:=yaw-BASE_YAW
	var offset:=Vector2(cos(turn),sin(turn))
	for key in ["seam","white","steel","band"]:
		materials[key].set_shader_parameter("head_turn",offset)
	var facing:=Basis(Vector3.UP,turn)
	var night:=1.-smoothstep(.08,.48,day)
	materials.band.set_shader_parameter("beacon",night*(.12+6.2*(.5+.5*cos(t*TAU/4.))))
	materials.glow.set_shader_parameter("power",lerpf(.22,1.35,night))
	for i in rotors.size():
		rotors[i].transform=Transform3D(facing*Basis(Vector3.BACK,phase+i*1.73),facing*Vector3(0.,80.,4.9))
