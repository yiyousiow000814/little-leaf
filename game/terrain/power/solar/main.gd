extends Node3D
## PR 740 00668b41. A row is rigid. Only its legs may enter the grade.
const DIR := "res://terrain/power/solar/"
const COMMON := "res://terrain/power/dam/material/"
const CENTRES := [Vector3(12830.,70.,6880.),Vector3(6676.,21.,14822.)]
const PIECES := ["panel","frame","foot","steel","drive","glow"]
const PAINT := {"frame":["b9c2cb","c9d0d6",.5],"steel":["8d989f","a3acb1",.35],"drive":["d9a441","cf9636",.2]}
const STONE := {"earth":Vector3(1.10,.93,.70),"cap":Vector3(1.08,.93,.72),"foot":Vector3(.95,.93,.90)}
# The map exporter puts only the solar mask or zero in these 16 cells.
# power_solar.py checks all cells and the two retired batches before baking.
const OLD := {131:[71,72],132:[70,71,72,73],133:[70,71,72,73],134:[70,71,72],135:[70,71,72]}

static func clear_old(data:Array,coord:Vector2i):
	if OLD.has(coord.x) and coord.y in OLD[coord.x]:
		data[0]=PackedByteArray()
		data[6]=PackedByteArray()

static func clear_breeze(offset:int,geometry:Array):
	if offset!=118792:return
	if geometry[0].size()!=22186*36:
		push_error("Check solar array span in breeze fixtures before loading")
		return
	# 14 arrays of 1544 faces. Leave the last 570 faces of other props alone.
	for c in 3:
		geometry[c]=geometry[c].slice(21616*(48 if c==2 else 36))

var host
var quality=preload("res://quality/access.gd").current()
var active:Node3D
var body:StaticBody3D
var site:=-1
var mats:={}
var textures:={}
var boxes:={}
var last_dark:=-1.
var modified:=0
var rows:Array
var poses:Array[Transform3D]=[]

func setup(world):
	host=world
	rows=JSON.parse_string(FileAccess.get_file_as_string(DIR+"rows.json"))
	_overlay("grade.bin",true)
	_overlay("pads.bin",false)

func _overlay(file:String,grade:bool):
	var bank=FileAccess.open(DIR+file,FileAccess.READ)
	while bank.get_position()<bank.get_length():
		var page:=bank.get_buffer(16).get_string_from_ascii()
		var count:=bank.get_32()
		if not host.foundations.has(page):host.foundations[page]=PackedByteArray()
		host.foundations[page].append_array(bank.get_buffer(count*8))
		if grade:modified+=count

func _texture(key:String):
	if not textures.has(key):
		var raw=Image.load_from_file(COMMON+key+".png")
		var im=quality.fit_texture(raw)
		if not im.has_mipmaps():im.generate_mipmaps()
		textures[key]=ImageTexture.create_from_image(im)
	return textures[key]

func _material(k:String)->ShaderMaterial:
	var m:=ShaderMaterial.new()
	if k=="panel":
		m.shader=load(DIR+"panel.gdshader")
	elif PAINT.has(k):
		m.shader=load(COMMON+"metal.gdshader")
		m.set_shader_parameter("paint",Color(PAINT[k][0]))
		m.set_shader_parameter("paint2",Color(PAINT[k][1]))
		m.set_shader_parameter("shine",PAINT[k][2])
		m.set_shader_parameter("kind",0.)
	elif STONE.has(k):
		m.shader=load(COMMON+"stone.gdshader")
		var key:="stone" if k=="earth" else "dress"
		m.set_shader_parameter("col",_texture(key+"_col"))
		m.set_shader_parameter("nor",_texture(key+"_nor"))
		m.set_shader_parameter("size",6. if k=="earth" else 2.)
		m.set_shader_parameter("tint",STONE[k])
		m.set_shader_parameter("bump",.5)
	else:
		m.shader=load(COMMON+"glow.gdshader")
	mats[k]=m
	return m

func _basis(u:Array)->Basis:
	var x:=Vector3(u[0],0,u[1]).normalized()
	return Basis(x,Vector3.UP,x.cross(Vector3.UP))

func _open(which:int):
	site=which
	active=Node3D.new()
	active.name="Oasis" if which==0 else "Breeze"
	active.position=CENTRES[which]
	add_child(active)
	var spec:Dictionary=rows[which]
	var row_basis:=_basis(spec.u)
	for p in spec.p:
		poses.append(Transform3D(row_basis,Vector3(p[0],p[1],p[2])-active.position))
	for k in PIECES:
		var mm:=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.mesh=load(DIR+"model/"+k+".res")
		mm.instance_count=spec.p.size()
		for i in spec.p.size():
			mm.set_instance_transform(i,poses[i])
		var part:=MultiMeshInstance3D.new()
		part.name="sol_"+k
		part.multimesh=mm
		part.material_override=_material(k)
		part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		active.add_child(part)
	if which==0:
		for k in ["earth","cap"]:
			var part:=MeshInstance3D.new()
			part.name="sol_"+k
			part.mesh=load(DIR+"model/"+k+".res")
			part.material_override=_material(k)
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			active.add_child(part)

func _box(size:Vector3,pose:Transform3D):
	if not boxes.has(size):
		var shape:=BoxShape3D.new()
		shape.size=size
		boxes[size]=shape
	var owner:=body.create_shape_owner(body)
	body.shape_owner_set_transform(owner,pose)
	body.shape_owner_add_shape(owner,boxes[size])

func _colliders():
	body=StaticBody3D.new()
	body.name="RigidRows"
	body.collision_layer=8
	body.collision_mask=0
	active.add_child(body)
	for pose in poses:
		_box(Vector3(16.376,.077,3.95),pose*Transform3D(Basis(Vector3.RIGHT,deg_to_rad(28.)),Vector3(0,2.41776,.0892)))
		for x in [-7.2,-2.6,2.6,7.2]:
			_box(Vector3(.15,2.85,.15),pose.translated_local(Vector3(x,.825,0)))
			_box(Vector3(.56,.66,.56),pose.translated_local(Vector3(x,-.17,0)))
		_box(Vector3(.4,3.,.5),pose.translated_local(Vector3(0,.9,.05)))
		_box(Vector3(.8,.66,.8),pose.translated_local(Vector3(0,-.17,0)))
	if site==0:
		for r in JSON.parse_string(FileAccess.get_file_as_string(DIR+"walls.json")):
			var a:=Vector3(r[0],r[4],r[1])-active.position
			var b:=Vector3(r[2],r[5],r[3])-active.position
			var line:=(b-a)*Vector3(1.,0.,1.)
			var x:=line.normalized()
			_box(Vector3(line.length()+.002,b.y-a.y,.48),Transform3D(Basis(x,Vector3.UP,x.cross(Vector3.UP)),(a+b)*.5))

func _close():
	active.hide()
	active.queue_free()
	site=-1
	active=null
	body=null
	mats.clear()
	textures.clear()
	boxes.clear()
	poses.clear()
	last_dark=-1.

func tick(eye:Vector3,_t:float):
	_city_tick(eye)
	var reach:float=quality.reach("horizon",1650.)
	if active and eye.distance_to(active.position)>reach+190.:_close()
	if not active:
		for i in CENTRES.size():
			if eye.distance_to(CENTRES[i])<=reach:
				_open(i)
				break
	if not active:return
	var distance:=eye.distance_to(active.position)
	if not body and distance<320.:_colliders()
	elif body and distance>390.:
		body.queue_free()
		body=null
		boxes.clear()
	var dark:float=clampf(1.-host.sky.day+.16*host.sky.rain,0.,1.) if host.sky else 0.
	if absf(dark-last_dark)>.001:
		last_dark=dark
		for k in mats:
			if k=="glow":mats[k].set_shader_parameter("power",lerpf(1.,1.36,dark))
			else:mats[k].set_shader_parameter("fill",lerpf(.76,.105,dark))

# Update the collision pages only as the camera crosses cells.
var city_cells:Dictionary={}
var city_live:Dictionary={}
var last_key:=Vector2i(-99,-99)

func _city_tick(eye:Vector3):
	var key:=Vector2i(floori(eye.x/96.),floori(eye.z/96.))
	if key==last_key:return
	last_key=key
	if city_cells.is_empty():
		for row in JSON.parse_string(FileAccess.get_file_as_string(DIR+"city.json")):
			var cell:=Vector2i(floori(row[0]/96.),floori(row[2]/96.))
			if not city_cells.has(cell):city_cells[cell]=[]
			city_cells[cell].append(row)
	for cell in city_live.keys():
		if (key-cell).length_squared()>2:
			city_live[cell].queue_free()
			city_live.erase(cell)
	for x in range(key.x-1,key.x+2):
		for z in range(key.y-1,key.y+2):
			var cell:=Vector2i(x,z)
			if not city_cells.has(cell) or city_live.has(cell):continue
			var group:=StaticBody3D.new()
			group.collision_layer=8
			group.collision_mask=0
			for r in city_cells[cell]:
				var pose:=Transform3D(Basis(Vector3.UP,-r[3]),Vector3(r[0],r[1],r[2]))
				preload("res://terrain/power/solar/parking.gd").solid_town(group,pose,r[4])
			add_child(group)
			city_live[cell]=group
