extends Node3D
## Source space is metres, +X points at the bow, Y=0 at the design waterline.
const DIR := "res://terrain/boats/"
const Decks = preload("res://terrain/boats/decks.gd")
const REFLECTION := 16384
var fleet := []
var afloat := {}
var last := Vector3.INF
var elapsed := 0.
var wind := Vector2.ZERO
var reflections := false
var quality

func _ready():
	quality=get_node("/root/Quality")
	var models=JSON.parse_string(FileAccess.get_file_as_string(DIR+"catalog.json"))
	var ids:={}
	for i in models.size():
		if models[i]!=null:ids[models[i]["船"]]=i
	for record in JSON.parse_string(FileAccess.get_file_as_string(DIR+"moorings.json")):
		var idx:int=ids[record[1]]
		var length:float=models[idx]["长宽高"][0]
		var t:=smoothstep(7.,13.,length)
		fleet.append({"id":int(record[0]),"kind":record[1],"model":idx,
			"point":Vector3(record[2],record[3],record[4]),"yaw":record[5],
			"dry":record[6],"logs":record[8]=="logbarge","length":length,
			"nearby":lerpf(25.,60.,t),"middle":lerpf(80.,200.,t),
			"limit":lerpf(440.,920.,t)})
	preload("res://terrain/boats/cape.gd").new().install(self)
	preload("res://terrain/boats/quays.gd").new().install(self)

func populate(parent:Node3D,id:int,lod:int,reflected:bool,cloth:Dictionary):
	var file=load(DIR+"m%02d_%d.scn"%[id,lod])
	var hull=file.instantiate()
	for part in hull.find_children("*","MeshInstance3D",true,false):
		part.layers=REFLECTION if reflected else 1
		if reflected or lod==2:part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in part.mesh.get_surface_count():
			var coating=part.mesh.surface_get_material(i)
			if coating.shader==preload("res://terrain/boats/hull.gdshader") or coating.shader==preload("res://terrain/boats/hull_back.gdshader"):cloth[coating]=true
	parent.add_child(hull)

func mount(r:Dictionary,lod:int,mirror:bool):
	var root:=Node3D.new()
	root.name="Boat%d"%r.id
	root.position=r.point
	root.rotation.y=r.yaw
	var mats:={}
	populate(root,r.model,lod,false,mats)
	if mirror:populate(root,r.model,mini(2,lod+1),true,mats)
	if r.kind=="小叶镇_划桨小船":preload("res://terrain/boats/oars.gd").stow(root,r.id)
	if lod==0:Decks.attach(root,r.kind)
	if r.logs:preload("res://terrain/boats/logs.gd").attach(root)
	add_child(root)
	afloat[r.id]={"root":root,"lod":lod,"mirror":mirror,"info":r,"mats":mats}
	var slot:Dictionary=afloat[r.id]
	slot.sails=[]
	for part in root.find_children("*","MeshInstance3D",true,false):
		if str(part.name).rstrip("23") in ["主帆","前帆","帆"]:
			slot.sails.append(part)
	if r.id==248 and lod<2:
		slot.landing=preload("res://terrain/boats/landing.gd").new()
		slot.landing.attach(root,r.point,r.yaw)
	swell(slot)
	if r.model in [5,16,20] and lod==0:
		slot.cabin=preload("res://terrain/boats/cabin.gd").new()
		slot.cabin.fit(root,mats,r.model)
	elif r.model==20:
		preload("res://terrain/boats/cabin.gd").moor(root)

func focus(eye:Vector3):
	last=eye
	reflections=float(quality.number("water","size"))>0.
	for r in fleet:
		var dist:=eye.distance_to(r.point)
		var old=afloat.get(r.id)
		if not old and dist>r.limit:continue
		var cut1:float=r.nearby
		var cut2:float=r.middle
		if old:
			if old.lod==0:cut1*=1.10
			if old.lod<2:cut2*=1.08
		var lod:=0 if dist<cut1 else (1 if dist<cut2 else 2)
		var mirror:bool=reflections and dist<150. and not r.dry
		if old:
			if dist<r.limit+16. and lod==old.lod and mirror==old.mirror:continue
			remove_child(old.root)
			old.root.queue_free()
			afloat.erase(r.id)
		if dist<=r.limit:mount(r,lod,mirror)

func swell(slot:Dictionary):
	var r:Dictionary=slot.info
	if r.dry:return
	var root:Node3D=slot.root
	var small:=1.-smoothstep(4.,21.,r.length)
	var a:=elapsed*(.72+.85*small)+float(r.id)*2.39996
	var b:=a*.63+float(r.id)*.38
	var lift:float=(.009+.031*small)*minf(r.length*.2,1.)
	root.position.y=r.point.y+lift*(.76*sin(a)+.24*sin(b))
	root.rotation=Vector3((.004+.022*small)*sin(b+.42),r.yaw,(.001+.009*small)*sin(a-.77))
	if slot.has("landing"):slot.landing.follow(root)

func _physics_process(dt:float):
	elapsed+=dt
	var eye:Vector3=get_parent().cam.global_position
	for slot in afloat.values():
		swell(slot)
		if slot.has("cabin"):
			slot.cabin.approach(eye)
			slot.cabin.step(dt,eye)

func _unhandled_input(event):
	if not event is InputEventKey or not event.pressed or event.echo or event.keycode!=KEY_F:return
	var cam:Camera3D=get_parent().cam
	for slot in afloat.values():
		if slot.has("cabin") and slot.cabin.toggle(cam.global_position,-cam.global_basis.z):
			get_viewport().set_input_as_handled()
			return

func _process(_delta:float):
	var world=get_parent()
	if last.distance_squared_to(world.cam.global_position)>2.25 or reflections!=(float(quality.number("water","size"))>0.):
		focus(world.cam.global_position)
	var sky=world.sky
	if not sky or afloat.is_empty():return
	wind=sky.wind*(1.+sky.rain) if sky.storm_wind.is_zero_approx() else sky.storm_wind
	var force:=Vector3(wind.x,0.,wind.y).limit_length(2.)*.085
	var seen:={}
	for slot in afloat.values():
		var roll:float=world.get_meta("storm_furl",0.)
		if slot.get("roll",-1.)!=roll:
			slot.roll=roll
			for sail in slot.sails:
				sail.set_instance_shader_parameter("reef",roll)
		for mat in slot.mats:
			if not seen.has(mat):
				mat.set_shader_parameter("wind",force)
				seen[mat]=true

# Free camera to walking: keep the chosen level, never snap through the
# cabin floor to the seabed or land on the roof when starting in the aisle.
func floor_near(foot:Vector3):
	if afloat.is_empty():return null
	var cast:=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*.28,foot-Vector3.UP*.74,8)
	cast.hit_back_faces=true
	var hit:=get_world_3d().direct_space_state.intersect_ray(cast)
	if not hit.is_empty() and is_ancestor_of(hit.collider) and hit.normal.y>.72:
		return hit.position.y
	return null
