extends Node
## Opt in after a district's climate.setup(). The review scene is a caller,
## not a replacement for the normal world clock or its material registry.
signal thunder_due(near:bool, metres:float, seconds:float, db:float, cutoff_hz:float)
signal ambience(rain_db:float, wind_db:float, under_roof:bool)
signal furl(amount:float)
@export var reduced_flashes := false
@export_range(0.,1.) var thunder_volume := 1.
@export var indoors := false
var forecast=preload("res://kit/thunder/forecast.gd").new()
var host
var rig
var region:String
var air:Vector2
var start_ms:int
var elapsed:float
var manual:=false
var _mask:=SubViewport.new()
var _arc=preload("res://kit/thunder/filament.gd").new()
var _light:=DirectionalLight3D.new()
var _active_seed=-1
var _clock:float=-1.
var _old_rain:float
var _frozen:Basis
var rigging=preload("res://kit/thunder/rigging.gd").new()
var _old_depth:float
var _old_strength:float
var _old_ground:float
var _registered:Array=[]
var _surfaces:Array=[]
var _roads:Array=[]
var _raining:=false
var _windows:Array=[]
var _origin:Vector2
var _roofs:Array=[]
var _roof_centre:=Vector2.INF
var _terrain
var _bounds:Rect2


func start(world,area:String,storm_seed:int,wind:=Vector2(.41,.91)) -> bool:
	if not forecast.supported(area) or _raining:return false
	host=world
	rig=host.sky
	region=area
	air=wind.normalized()
	_old_rain=rig.target_rain
	_old_depth=rig.env.fog_depth_begin
	_old_strength=rig.rain
	_old_ground=rig.drops.ground_y
	_active_seed=-1
	elapsed=0.
	process_priority=7
	if not _mask.is_inside_tree():
		add_child(_mask)
		_mask.size=Vector2i(512,512)
		_mask.transparent_bg=true
		_mask.disable_3d=true
		_mask.render_target_update_mode=SubViewport.UPDATE_DISABLED
		_mask.add_child(_arc)
		add_child(_light)
		_light.light_color=Color("b9b6ff")
		_light.visible=false
	rig.sky_mat.set_shader_parameter("discharge",_mask.get_texture())
	rig.sky_mat.set_shader_parameter("air",air)
	_origin=Vector2(rig.camera.global_position.x,rig.camera.global_position.z)
	_terrain=rig.drops._terrain
	_bounds=rig.drops._bounds
	_install()
	rigging.install(host)
	forecast.plan(storm_seed)
	_raining=true
	start_ms=Time.get_ticks_msec()
	_clock=-1.
	set_process(true)
	return true


func register_lamp(target,power:float,kind:String,id:int,index:int=0):
	_registered.append([target,power,kind,id,index])


func register_surface(mat:ShaderMaterial):
	_surfaces.append(mat)


func _opening_pair(child:MeshInstance3D,anchor:Array,id:int,shop:bool) -> bool:
	# Pane5 is transparent joinery. Work in the movable owner's local space
	# and prefer complete street-facing openings, excluding porch rails.
	var arrays=child.mesh.surface_get_arrays(0)
	var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	if arrays[Mesh.ARRAY_INDEX]!=null or points.size()%6!=0:return false
	var front=Vector2.ZERO
	if anchor.size()>7 and anchor[7] is Array:
		front=Vector2(anchor[7][0]-anchor[0],anchor[7][1]-anchor[2]).normalized()
	var choices=[]
	for i in range(0,points.size(),6):
		if points[i]!=points[i+3] or (points[i+1]!=points[i+5] and points[i+2]!=points[i+4]):continue
		var span=AABB(points[i],Vector3.ZERO)
		for j in range(1,6):span=span.expand(points[i+j])
		if span.size.y<.63 or span.size.y>2.4 or span.position.y<.28:continue
		var centre=span.get_center()
		var facing=front.dot(Vector2(centre.x,centre.z).normalized())
		choices.append([i/6,facing+.11*sin(float(i)+id),centre])
	if choices.is_empty():return false
	choices.sort_custom(func(a,b):return a[1]>b[1])
	var pane=ShaderMaterial.new()
	pane.shader=preload("res://kit/thunder/glass.gdshader")
	pane.set_shader_parameter("first_pane",choices[0][0])
	if shop:
		pane.set_shader_parameter("whole_shop",id%3==0)
	else:
		for choice in choices:
			if choices[0][2].distance_to(choice[2])>1.4:
				pane.set_shader_parameter("second_pane",choice[0])
				break
	_windows.append([child,child.material_override,pane,false])
	child.material_override=pane
	register_lamp(pane,1.,"shop" if shop else "home",id)
	return true


func _install():
	# The existing legacy streams share district-wide materials. Only borrow
	# eligible panes for the duration of this weather; restore them on stop.
	for key in host.mats:
		var mat=host.mats[key]
		if mat is ShaderMaterial and mat.shader.resource_path.get_file() in ["road.gdshader","morning.gdshader","tide.gdshader","lagoon.gdshader","painted.gdshader"]:
			register_surface(mat)
			if mat.shader.resource_path=="res://town/road.gdshader":_roads.append(mat)
		if key in ["lampglass","PorchLight"]:register_lamp(mat,2.35,"street",0)
	# The terrain grid shares one material, independent of the house registry.
	for patch in host.get_children():
		if patch is MeshInstance3D and patch.mesh is PlaneMesh:
			var ground=patch.mesh.material
			if ground is ShaderMaterial and ground.shader.resource_path=="res://town/ground.gdshader":
				register_surface(ground)
				break
	for id in host.homes:
		var row=host.info.anchors[id]
		var shop=row.size()>6 and str(row[6]) in ["shop","market"]
		if not shop and int(id)%6!=0:continue
		var transparent=false
		if host.mats.has("Pane5") and (shop or (row.size()>6 and str(row[6]) in ["house","stone","machiya","cabin","home"])):
			for child in host.homes[id].get_children():
				if child is MeshInstance3D and child.material_override==host.mats.Pane5:
					transparent=_opening_pair(child,row,int(id),shop)
					if transparent:break
		if transparent:continue
		for child in host.homes[id].get_children():
			if not child is MeshInstance3D or child.material_override!=host.mats.get("Windows"):continue
			var old=child.material_override
			if not old is ShaderMaterial:continue
			var pane=old.duplicate()
			if not shop or int(id)%3!=0:
				var points=child.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
				var first=(points[0]+points[1]+points[2])/3.
				var second=first
				for k in range(3,points.size()-2,3):
					var centre=(points[k]+points[k+1]+points[k+2])/3.
					if centre.distance_to(first)>2.1 and not shop:
						second=centre
						break
				pane.set_shader_parameter("storm_one",first)
				pane.set_shader_parameter("storm_two",second)
			_windows.append([child,old,pane,not shop or int(id)%3!=0])
			child.material_override=pane
			register_surface(pane)
			register_lamp(pane,1.13,"shop" if shop else "home",int(id))
			break
	if host.get("height_samples")!=null and not host.height_samples.is_empty():
		var n=int(host.info.size[0])+1
		var m=int(host.info.size[1])+1
		var data:PackedFloat32Array=host.height_samples
		if data.size()==n*m:
			var h=Image.create_from_data(n,m,false,Image.FORMAT_RF,data.to_byte_array())
			rig.drops.set_terrain(ImageTexture.create_from_image(h),Rect2(host.info.origin[0]-.5,host.info.origin[1]-.5,n,m))


func _shelter():
	var eye=Vector2(rig.camera.global_position.x,rig.camera.global_position.z)
	if eye.distance_to(_roof_centre)<12.:return
	_roof_centre=eye
	var pinned=[]
	for id in host.homes:
		var owner=host.homes[id]
		var position=owner.global_position
		if eye.distance_to(Vector2(position.x,position.z))>63.:continue
		if rig.drops._covers.has(owner) or rig.drops._streams.has(owner):continue
		for child in owner.get_children():
			if child is MeshInstance3D and child.material_override==host.mats.get("Roofs"):
				var roof=child.get_aabb()
				if roof.size.x>32. or roof.size.z>32.:continue
				var anchor=Node3D.new()
				owner.add_child(anchor)
				anchor.position=Vector3(roof.get_center().x,0.,roof.get_center().z)
				rig.drops.shelter(anchor,Vector2(roof.size.x,roof.size.z),roof.end.y)
				rig.drops.eaves(anchor,roof.position.y,.5*roof.size.x,.5*roof.size.z)
				pinned.append(anchor)
				break
	for saved in _roofs:
		if is_instance_valid(saved) and not saved in pinned:
			rig.drops.shelter(saved,Vector2.ZERO,0.)
			rig.drops.eaves(saved,0.,0.,0.)
			saved.queue_free()
	_roofs=pinned


func _process(_delta):
	if not _raining:return
	seek(elapsed if manual else (Time.get_ticks_msec()-start_ms)/1000.)


func _flash(time:float):
	var mat=rig.sky_mat
	var current=forecast.flash(time,reduced_flashes)
	var power:float=current.get("power",0.)
	mat.set_shader_parameter("flash",power)
	mat.set_shader_parameter("bolt",0. if reduced_flashes else power)
	_light.visible=power>0. and not reduced_flashes
	if current.is_empty():return
	var event=current.strike
	var toward=(-air).rotated(event.bearing)
	var cam:Camera3D=rig.camera
	var viewport=cam.get_viewport().get_visible_rect().size
	var angle=atan(.48*tan(deg_to_rad(cam.fov)*.5)*viewport.x/viewport.y)
	mat.set_shader_parameter("strike",toward)
	mat.set_shader_parameter("halo_angle",angle)
	if reduced_flashes:return
	if _active_seed!=event.seed:
		_active_seed=event.seed
		_arc.redraw(event.seed)
		_mask.render_target_update_mode=SubViewport.UPDATE_ONCE
	_light.look_at(_light.global_position-Vector3(toward.x,.63,toward.y),Vector3.UP)
	_light.light_energy=.15*power


func _sound(time:float,values:Dictionary):
	if thunder_volume>0.:
		for event in forecast.strikes:
			if _clock<event.sound and event.sound<=time:
				var db=(-6. if event.near else -14.)+linear_to_db(thunder_volume)-(8. if indoors else 0.)
				thunder_due.emit(event.near,event.metres,event.duration,db,500. if indoors else 0.)
	var wind=smoothstep(30.,120.,time)*(1.-smoothstep(340.,390.,time))
	ambience.emit((-16. if indoors else -12.)+linear_to_db(values["雨"]),-16.+linear_to_db(wind),indoors)


func _lighting(t:float,state:Dictionary):
	host.set_meta("dark_screens",t>=120. and t<450.)
	host.set_meta("screen_storm_mix",state["灯"])
	var normal=clampf(1.-rig.day+rig.dusk*.18,0.,1.)
	var pools=PackedVector4Array()
	for i in rig.lights.size():
		var row=rig.lights[i]
		if not is_instance_valid(row[0]):continue
		var mix_t=smoothstep(120.+fposmod(13.12*i,55.),125.+fposmod(13.12*i,55.),t)*(1.-smoothstep(340.,450.,t))
		row[0].light_energy=lerpf(row[0].light_energy,row[1]*.5,mix_t)
		row[0].visible=row[0].light_energy>.01 and rig.lamp_allowed(row[0])
		if row[0].visible and row[0] is OmniLight3D and pools.size()<8 and state["湿"]>.001:
			var light=row[0].global_position
			if light.distance_squared_to(rig.camera.global_position)<2601. and rig.camera.is_position_in_frustum(light):
				pools.append(Vector4(light.x,light.y,light.z,row[0].light_energy/maxf(row[1],.01)))
	var count=pools.size()
	pools.resize(8)
	for road in _roads:
		road.set_shader_parameter("wet_light_count",count)
		road.set_shader_parameter("wet_lights",pools)
	for row in _windows:
		if row[3]:row[2].set_shader_parameter("pair_only",t>=120. and t<450.)
	if host.mats.has("Windows"):
		var dark=host.mats.Windows
		var was=dark.get_shader_parameter("glow")
		if was!=null:dark.set_shader_parameter("glow",was*(1.-state["灯"]))
	for row in _registered:
		if not is_instance_valid(row[0]):continue
		var begin=120.+fposmod(row[3]*13.71+row[4]*6.9,56.)
		var amt=smoothstep(begin,begin+4.,t)*(1.-smoothstep(340.,450.,t))
		var baseline=0. if row[0] is ShaderMaterial and row[0].shader==preload("res://kit/thunder/glass.gdshader") else normal
		var value=lerpf(baseline,forecast.brightness(row[2],row[3],row[4]),amt)*row[1]
		if row[0] is Light3D:
			row[0].light_energy=value
			row[0].visible=value>.01 and rig.lamp_allowed(row[0])
		elif row[0] is ShaderMaterial:row[0].set_shader_parameter("glow",value)
		else:row[0].emission_energy_multiplier=value
	for mat in _surfaces:
		mat.set_shader_parameter("storm_wet",state["湿"])
		mat.set_shader_parameter("storm_pool",state["水洼"])
		mat.set_shader_parameter("storm_air",air)
		mat.set_shader_parameter("storm_origin",_origin)
		mat.set_shader_parameter("storm_amount",state["天气"])
		mat.set_shader_parameter("storm_time",t)


func seek(time:float):
	if not _raining:return
	elapsed=clampf(time,0.,900.)
	var t=elapsed
	var state=forecast.at(t,rig.day)
	var blend:float=state["天气"]
	var sky=rig.sky_mat
	sky.set_shader_parameter("front",blend)
	sky.set_shader_parameter("storm_time",t)
	if blend>0.:
		var colors=PackedVector3Array()
		var banks=PackedVector3Array()
		for i in 5:
			var tint=state["白天天空"][i]
			if state.has("晚上天空"):tint=state["晚上天空"][i].lerp(tint,rig.day)
			colors.append(Vector3(tint.r,tint.g,tint.b))
		for c in state["云"]:banks.append(Vector3(c.r,c.g,c.b))
		sky.set_shader_parameter("palette",colors)
		sky.set_shader_parameter("bank",banks)
		var fog=state["雾色"]
		if state.has("晚上雾色"):fog=state["晚上雾色"].lerp(fog,rig.day)
		rig.env.fog_light_color=rig.env.fog_light_color.lerp(fog,blend)
		var dense=region in ["星川","枫林城","白鹤城","灯河港"]
		var meadow=region.ends_with("村")
		var peak=.0133 if dense else (.0077 if meadow else .0043)
		var start=10. if dense else (14. if meadow else 16.)
		var fog_gain=smoothstep(60.,120.,t)*(1.-smoothstep(390.,540.,t))
		rig.env.fog_density=lerpf(rig.env.fog_density,lerpf(.0018,peak,state["雨"]),fog_gain)
		rig.env.fog_depth_begin=lerpf(35.,start,state["雨"])
		rig.env.ambient_light_color=rig.env.ambient_light_color.lerp(state["阴影颜色"],blend)
		rig.env.ambient_light_energy*=state["阴影亮度"]
		rig.sun.light_energy*=state["太阳亮度"]
		rig.sun.visible=rig.sun.light_energy>.002
	if t>120. and t<540.:_shelter()
	rig.target_rain=state["雨"]
	rig.rain=state["雨"]
	rig.drops.storm_drift=air*state["雨斜"] if t<540. else Vector2.ZERO
	rig.drops.storm_drips=.21*smoothstep(340.,390.,t)*(1.-smoothstep(450.,540.,t))
	# The GPU computes impact altitudes from the DEM. Cull the field around
	# the visible valley as well, or high villages lose all rain streaks.
	if host.has_method("clearance"):
		rig.drops.ground_y=rig.camera.global_position.y-host.clearance()
	for m in rig.receivers:m.set_shader_parameter("rain",rig.rain)
	rig.drops.set_weather(rig.camera,rig.rain,rig.day,0.)
	rig.storm_wind=air*clampf(1.+(state["风"]-.81)/.92,0.,2.)
	if is_instance_valid(host.get("crops")):
		host.crops.weather(air*state["风"],rig.rain)
		for m in host.crops._materials:
			m.set_shader_parameter("thunder_bend",smoothstep(60.,120.,t)*(1.-smoothstep(340.,450.,t)))
	var furling=smoothstep(60.,120.,t)*(1.-smoothstep(390.,450.,t))
	if is_instance_valid(host.get("rotor")):
		host.rotor.material_override.set_shader_parameter("mill_axis",host.shaft)
		host.rotor.material_override.set_shader_parameter("mill_roll",furling)
		if t>=120. and t<390.:
			if _clock<120. or _clock>=390.:_frozen=host.rotor.basis
			host.rotor.basis=_frozen
	rigging.furl(furling)
	furl.emit(furling)
	_flash(t)
	_sound(t,state)
	_lighting(t,state)
	_clock=t
	if t>=900.:stop()


func stop():
	if not _raining:return
	_raining=false
	set_process(false)
	_light.visible=false
	rigging.restore()
	furl.emit(0.)
	ambience.emit(-INF,-INF,indoors)
	if not is_instance_valid(rig):return
	rig.sky_mat.set_shader_parameter("front",0.)
	rig.sky_mat.set_shader_parameter("discharge",null)
	rig.target_rain=_old_rain
	rig.rain=_old_strength
	rig.drops.ground_y=_old_ground
	rig.env.fog_depth_begin=_old_depth
	if is_instance_valid(host.get("rotor")):host.rotor.material_override.set_shader_parameter("mill_roll",0.)
	for key in ["bolt","flash"]:rig.sky_mat.set_shader_parameter(key,0.)
	rig.drops.storm_drips=0.
	rig.drops.set_terrain(_terrain,_bounds)
	for saved in _roofs:
		if is_instance_valid(saved):
			rig.drops.shelter(saved,Vector2.ZERO,0.)
			rig.drops.eaves(saved,0.,0.,0.)
			saved.queue_free()
	_roofs.clear()
	_roof_centre=Vector2.INF
	rig.drops.storm_drift=Vector2.ZERO
	rig.storm_wind=Vector2.ZERO
	for row in _windows:
		if is_instance_valid(row[0]):row[0].material_override=row[1]
	_windows.clear()
	host.set_meta("dark_screens",false)
	host.set_meta("screen_storm_mix",0.)
	_registered.clear()
	for mat in _surfaces:
		for key in ["storm_amount","storm_wet","storm_pool","mill_roll"]:mat.set_shader_parameter(key,0.)
	_surfaces.clear()
	for road in _roads:road.set_shader_parameter("wet_light_count",0)
	_roads.clear()
	if is_instance_valid(host.get("crops")):
		for m in host.crops._materials:m.set_shader_parameter("thunder_bend",0.)
	rig.advance(0.)


func _exit_tree():
	stop()
