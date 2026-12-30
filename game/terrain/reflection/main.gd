extends Node3D
## One moving half-resolution pass for the dominant visible water plane.
## A second lake at another elevation keeps its normal ripples and sky colour.
const MASK := 16384
const MOORINGS := "res://terrain/boats/moorings.json"
var world
var quality
var view:SubViewport
var mirror:Camera3D
var env:Environment
var shore:=preload("res://terrain/reflection/casters.gd").new()
var berths:=PackedVector3Array()
var local_water:={}
var anchor:=Vector3.INF
var last_eye:=Vector3.INF
var last_forward:=Vector3.ZERO
var frame:=0
var active:=false
var cached_count:=-1

func setup(scene):
	world=scene
	quality=get_node("/root/Quality")
	world.cam.cull_mask &= ~MASK
	if FileAccess.file_exists(MOORINGS):
		for row in JSON.parse_string(FileAccess.get_file_as_string(MOORINGS)):
			if not row[6]:berths.append(Vector3(row[2],row[3],row[4]))
	var f:=FileAccess.open("res://terrain/reflection/ponds.bin",FileAccess.READ)
	var data:PackedByteArray=world.get_node("places").block(f)
	var cursor:=0
	while cursor<data.size():
		var page:=Vector2i(data.decode_u16(cursor),data.decode_u16(cursor+2))
		var last:=cursor+6+12*data.decode_u16(cursor+4)
		local_water[page]=data.slice(cursor+6,last).to_vector3_array()
		cursor=last
	add_child(shore)
	shore.setup(scene)
	process_priority=10

func _process(_delta:float):
	tick(world.cam)

func make_view():
	view=SubViewport.new()
	view.world_3d=get_viewport().world_3d
	view.transparent_bg=true
	view.positional_shadow_atlas_size=0 # quality: ok - no reflected shadow maps
	view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	add_child(view)
	mirror=Camera3D.new()
	mirror.cull_mask=MASK
	mirror.far=430.
	env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	mirror.environment=env
	view.add_child(mirror)
	mirror.current=true
	for i in [1,2]:
		world.mats[i].set_shader_parameter("quay_picture",view.get_texture())

func disable():
	if active:
		active=false
		view.render_target_update_mode=SubViewport.UPDATE_DISABLED
		for i in [1,2]:world.mats[i].set_shader_parameter("quay_weight",0.)
		shore.clear()
		cached_count=-1

func _exit_tree():
	if is_instance_valid(world) and world.mats.size()>2:
		for i in [1,2]:
			world.mats[i].set_shader_parameter("quay_picture",null)
			world.mats[i].set_shader_parameter("quay_weight",0.)

func surface(eye:Vector3,forward:Vector3) -> Vector3:
	var best:=Vector3.INF
	var score:=INF
	# A mooring has an accurate height even for a canal narrower than
	# one hydrographic sample. Never infer a new water surface from it.
	for p in berths:
		var offset:=p-eye
		var length:=offset.length()
		if length>168. or offset.y>=-.025:continue
		var dot:=forward.dot(offset)/maxf(length,.001)
		if dot<.28 and length>10.:continue
		# Prefer a vessel in the middle of the shot. On the sloping river
		# the other end of a short quay can be a metre higher.
		var cost:=length*(1.6-dot)+28.*(1.-dot)
		if cost<score:
			score=cost
			best=p
	if score<57.:return best
	var page:=Vector2i(floori(eye.x/96.),floori(eye.z/96.))
	for i in range(page.x-2,page.x+3):
		for j in range(page.y-2,page.y+3):
			var key:=Vector2i(i,j)
			if not local_water.has(key):continue
			for p:Vector3 in local_water[key]:
				var offset:=p-eye
				if offset.y>=-.025 or offset.length_squared()>168.*168.:continue
				var length:=offset.length()
				var dot:=forward.dot(offset)/length
				if dot<.4 and length>8.:continue
				var cost:=length*(1.6-dot)+28.*(1.-dot)+12.
				if cost<score:
					best=p
					score=cost
	# Test a short fan in front, then the near shore of broad lakes and
	# the sea. The CPU maps share the same 6 m grid as the water vertices.
	var aim:=Vector2(forward.x,forward.z)
	if aim.length_squared()<.0001:aim=Vector2.UP
	else:aim=aim.normalized()
	var centre:=Vector2(eye.x,eye.z)
	var map_size:Vector2i=world.dem.get_size()
	for lateral in [0.,-.28,.28,-.67,.67,-1.,1.]:
		var ray:=aim.rotated(lateral)
		for depth in [0.,4.,8.,13.,18.,24.,32.,42.,55.,72.,96.,124.,162.,210.,260.]:
			var point:=centre+ray*float(depth)
			var ij:=Vector2i((point/6.).floor())
			if ij.x<0 or ij.y<0 or ij.x>=map_size.x or ij.y>=map_size.y:continue
			var water:float=maxf(0.,world.rivers.get_pixelv(ij).r)
			if world.dem.get_pixelv(ij).r>water-.02 or water>=eye.y-.025:continue
			var p:=Vector3(point.x,water,point.y)
			var delta:=p-eye
			var length:=delta.length()
			var cost:=length*(1.6-forward.dot(delta)/maxf(length,.001))+12.
			if cost<score:
				score=cost
				best=p
	return best

func tick(camera:Camera3D):
	var scale_factor:=float(quality.number("water","size"))
	var eye:=camera.global_position
	var forward:Vector3=-camera.global_basis.z
	frame+=1
	if scale_factor<=0. or camera.projection!=Camera3D.PROJECTION_PERSPECTIVE:
		disable()
		return
	if last_eye.distance_squared_to(eye)>4. or forward.dot(last_forward)<.99 or frame%24==1:
		var focus:=surface(eye,forward)
		last_eye=eye
		last_forward=forward
		if focus!=Vector3.INF and anchor!=Vector3.INF and absf(anchor.y-focus.y)<.06:
			focus.y=anchor.y
		if focus!=Vector3.INF and focus.distance_squared_to(anchor)>36.:cached_count=-1
		anchor=focus
	if anchor==Vector3.INF or eye.y<=anchor.y+.01 or eye.y>anchor.y+180.:
		disable()
		return
	if not view:make_view()
	var span:=get_viewport().get_visible_rect().size
	var size_px:=Vector2i((span*(.5*scale_factor)).round()).maxi(1)
	if view.size!=size_px:view.size=size_px
	if camera.environment:
		env.ambient_light_color=camera.environment.ambient_light_color
		env.ambient_light_energy=camera.environment.ambient_light_energy
	var count:int=shore.towns.active.size()
	if not active or cached_count<0 or frame%15==0 or (cached_count!=count and frame%3==0):
		shore.update(anchor)
		cached_count=count
	active=true
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	mirror.fov=camera.fov
	mirror.keep_aspect=camera.keep_aspect
	mirror.near=minf(.12,camera.near)
	var flip:=Vector3(1.,-1.,1.)
	var basis_in:=camera.global_basis
	mirror.global_transform=Transform3D(Basis(basis_in.x*flip,-basis_in.y*flip,basis_in.z*flip),
		eye*flip+Vector3.UP*(2.*anchor.y))
	RenderingServer.global_shader_parameter_set("leaf_water_height",anchor.y)
	var rain:float=world.sky.rain if world.sky else 0.
	var amount:=1.-smoothstep(110.,180.,eye.y-anchor.y)
	if world.sky:amount*=lerpf(.44,1.,world.sky.day)
	for i in [1,2]:
		world.mats[i].set_shader_parameter("quay_weight",amount)
		world.mats[i].set_shader_parameter("quay_rain",rain)
