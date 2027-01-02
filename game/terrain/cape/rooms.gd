extends Node3D

# #740 South Cape: local plans, same door frame and floor as the facade stream.
const Interior = preload("res://town/interiors.gd")
var region := "cape"
var rooms = Interior.new()
var eye := Vector3.INF
var yards := {}
var visible_yards := {}
var seen := {}
var district := AABB()

func _ready():
	rooms.setup(self,region)
	rooms.furniture._load_plan(region)
	for lamp in rooms.lights:
		lamp.light_energy=.94
		get_node("/root/Quality").lamp(lamp,true,lamp==rooms.lights[0])
		lamp.shadow_bias=.04
		lamp.shadow_normal_bias=.65
		lamp.light_size=.12
		lamp.shadow_blur=1.48
	var first := true
	for row in rooms.index:
		var p := Vector3(row[1],row[2],row[3])
		var axis := Vector3(row[4],0.,row[5]).normalized()
		if first:
			district.position=p
			first=false
		district=district.expand(p)
		var key: String = row[0]+"_yard"
		if rooms.furniture.homes.has(key):
			yards[key]=Transform3D(Basis(axis,Vector3.UP,axis.cross(Vector3.UP)),p)
	district=district.grow(199.)
	set_process(false)

func focus(view:Vector3):
	if not district.has_point(view) and not is_processing():return
	eye=view
	rooms.focus(view)
	for id in rooms.occupants:
		var holder=rooms.occupants[id]
		if holder.has_meta("cape_panels"):continue
		holder.set_meta("cape_panels",true)
		for leaf in rooms.hinges[id]:
			_finish_leaf(leaf)
	var scale_factor:float=get_parent().scenery_scale
	for key in yards:
		var distance=view.distance_to(yards[key].origin)
		if distance<135.*scale_factor and not visible_yards.has(key):
			var yard:=Node3D.new()
			yard.name="ShopProps_"+key
			add_child(yard)
			yard.global_transform=yards[key]
			rooms.furniture.place(yard,region,key)
			if region=="cape":preload("res://terrain/cape/forecourt.gd").fit(yard,key,get_parent().get_parent())
			visible_yards[key]=yard
		elif distance>162.*scale_factor and visible_yards.has(key):
			visible_yards[key].queue_free()
			visible_yards.erase(key)
	if rooms.occupants.has("2166") and seen.get("smoke")!=rooms.occupants["2166"]:
		seen["smoke"]=rooms.occupants["2166"]
		var wood=["a56944","845134","ca9e64","a0523b"]
		var i:=0
		for leaf in rooms.hinges["2166"]:
			if i>=4:break
			var sample:=StandardMaterial3D.new()
			sample.albedo_color=Color(wood[i])
			rooms._panel(leaf,Vector3(.45,1.33,.052),Vector3(.27,.12,.043),sample)
			for dx in [-.101,.101]:rooms._panel(leaf,Vector3(.45+dx,1.33,.078),Vector3(.013,.013,.01),rooms.brass)
			i+=1
	if rooms.occupants.has("12183") and seen.get("curtain")!=rooms.occupants["12183"]:
		seen["curtain"]=rooms.occupants["12183"]
		rooms.furniture._panel(seen["curtain"],[.4,2.37,-6.08,0.,1.26,.44,"#486575",false])
	# The world publishes positions every 48 metres. Keep tracking the
	# camera between updates even outside the seven-metre room radius.
	set_process(district.has_point(view) and (region=="cape" or not get_parent().wanted.is_empty()))

func _process(delta):
	# Advance the room hinges every frame even when world tiles update at 5 Hz.
	var cam=get_viewport().get_camera_3d()
	if cam and eye.distance_squared_to(cam.global_position)>.0225:
		focus(cam.global_position)
	else:
		rooms.focus(eye)
	if rooms.hinges.has("12183"):
		var slide=rooms.hinges["12183"][0]
		slide.rotation.y=0.
		var d=slide.get_parent().to_local(eye)
		var open=abs(d.z)<1.8 and abs(d.x-.55)<1.24 and d.y>0. and d.y<2.3
		slide.position.x=move_toward(slide.position.x,1.1 if open else 0.,delta*2.1)
		slide.position.z=.156

func _finish_leaf(leaf:Node3D):
	# A thin inner moulding around the recessed wood. Attach the brass plates
	# to the moving tenon rather than the stationary door frame.
	var size:Vector3=leaf.get_child(0).scale
	var w:=size.x
	var h:=size.y
	var grip:=minf(1.,h*.52)
	for side in [-1.,1.]:
		for x in [.117,w-.117]:
			rooms._panel(leaf,Vector3(x,h*.5,side*.021),Vector3(.017,h-.283,.006))
		for y in [.155,h*.48-.072,h*.48+.072,h-.143]:
			rooms._panel(leaf,Vector3(w*.5,y,side*.021),Vector3(w-.25,.017,.006))
		rooms._panel(leaf,Vector3(w-.078,grip-.026,side*.031),Vector3(.048,.139,.008),rooms.brass)
