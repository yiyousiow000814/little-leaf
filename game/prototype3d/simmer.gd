extends Node3D
## Original stove B take bank. Only translucent steam is a camera-facing pass.
const Stove=preload("res://scripts/rendering/asset_stove.gd")
const Clock=preload("res://scripts/gameplay/stove_lid.gd")
const Pose=preload("res://scripts/rendering/cooking_tool_pose.gd")
const Reader=preload("res://scripts/rendering/stove_part_reader.gd")
const U=55.15432893
const BURNER=Vector3(0,28.86751346,0)
var bank
var wisps={}
var gas=MultiMeshInstance3D.new()
var effects=[]
var tile=Node3D.new()
var station_id=-1
var fades={}
var glazed={}
var socket
var pan
var lid
var dish
var stage
var shut
var previous_slot=-1

func _ready():
	stage=get_parent()
	pan=stage.pieces.pot
	lid=stage.pieces.potCap
	dish=stage.pieces.dish
	add_child(tile)
	add_child(gas)
	var f=FileAccess.open("res://prototype3d/simmer.bin",FileAccess.READ)
	bank=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	for i in bank.vent.size():bank.vent[i]=pose(bank.vent[i])
	shut=bank.vent.front()
	for end in bank.end:
		end[0]=pose(end[0])
		end[1]=pose(end[1])
		unpack_jets(end[2])
	for frame in bank.gas:unpack_jets(frame)
	build_burner()
	while f.get_position()<f.get_length():
		var pass_data=Reader.next(f)
		wisps[pass_data[0]]=[ImageTexture.create_from_image(pass_data[2]),pass_data[1]]
	for i in 5:
		var mist=Sprite3D.new()
		mist.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mist.render_priority=i-2
		add_child(mist)
		effects.append(mist)

static func pose(v):
	return Transform3D(Vector3(v[0],v[1],v[2]),Vector3(v[3],v[4],v[5]),
			Vector3(v[6],v[7],v[8]),Vector3(v[9],v[10],v[11]))

static func unpack_jets(frame):
	for i in frame.size():frame[i]=pose(frame[i])

func build_burner():
	var points=PackedVector3Array()
	var colors=PackedColorArray()
	for p in bank.vertices:points.append(Vector3(p[0],p[1],p[2]))
	for c in bank.colors:
		colors.append(Color(c[0]*1.25,c[1]*1.25,c[2]*1.25,c[3]).linear_to_srgb())
	var data=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=points
	data[Mesh.ARRAY_COLOR]=colors
	data[Mesh.ARRAY_INDEX]=PackedInt32Array(bank.indices)
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	var mat=StandardMaterial3D.new()
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=true
	mesh.surface_set_material(0,mat)
	gas.multimesh=MultiMesh.new()
	gas.multimesh.transform_format=MultiMesh.TRANSFORM_3D
	gas.multimesh.mesh=mesh
	gas.multimesh.instance_count=bank.gas[0].size()
	gas.hide()

func ignite(frame,slot):
	gas.show()
	if slot==previous_slot:return
	previous_slot=slot
	for i in frame.size():gas.multimesh.set_instance_transform(i,frame[i])

func floor_layer(points,height,color):
	var vertices=PackedVector3Array()
	for p in points:vertices.append(Vector3(p.x,height,p.y)*U)
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_INDEX]=Geometry2D.triangulate_polygon(points)
	var mesh=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var mat=StandardMaterial3D.new()
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.albedo_color=Color(color)
	mesh.surface_set_material(0,mat)
	var layer=MeshInstance3D.new()
	layer.mesh=mesh
	tile.add_child(layer)

func glaze(target,part,rest):
	var material=ShaderMaterial.new()
	material.shader=preload("res://prototype3d/enamel.gdshader")
	for source in [["front","t0-"+part],["dial","t0-dial"]]:
		var cell=Stove.library.cells[source[1]]
		var rect=cell.bounds
		material.set_shader_parameter(source[0]+"_tex",cell.texture.diffuse_texture)
		material.set_shader_parameter(source[0]+"_rect",Vector4(rect.position.x,rect.position.y,rect.size.x,rect.size.y))
	material.set_shader_parameter("rest_height",rest)
	material.set_shader_parameter("body",part=="body")
	material.set_shader_parameter("skillet",part=="pan")
	glazed[target]=material
	target.material_override=material

func bind_stove(a):
	glaze(stage.pieces.stove,"body",0.)
	glaze(pan,"pan",BURNER.y)
	glaze(lid,"lid",BURNER.y+shut.origin.y)
	for item in a.game.model.items:
		if item.kind!="stove":continue
		station_id=item.id
		var work=a.game.model.stove_work_tile(item)
		position=Vector3(item.x+.5,0,item.z+.5)*U
		stage.pieces.stove.position=position
		socket=position+BURNER
		var up=Vector2(Vector2i(item.x,item.z)-work)
		var shapes=a.cook_tile_shapes(Vector2.ZERO,Vector2(-up.y,up.x),up)
		tile.position=Vector3(-up.x,0,-up.y)*U
		floor_layer(shapes[0],.0025,"a29d92")
		floor_layer(Transform2D.IDENTITY.scaled(Vector2.ONE*.975)*shapes[0],.003,"b7b4ac")
		for i in [1,2]:floor_layer(shapes[i],.0035,"f8efda")
		return

func mist_pass(slot,texture,rect,origin,depth,opacity,factor=1.):
	if opacity<=0.:return
	var node=effects[slot]
	var view=stage.camera.global_basis
	var center=rect.get_center()
	node.global_transform=Transform3D(view,origin+view*Vector3(center.x*factor,-center.y*factor,depth))
	node.texture=texture
	node.pixel_size=factor*rect.size.x/texture.get_width()
	node.modulate.a=opacity
	node.show()

# Compatibility does not implement GeometryInstance3D.transparency.
# Only the two overlap frames need transparent materials.
func fade_mesh(mesh,amount,priority):
	if amount>=1.:
		mesh.material_override=glazed.get(mesh)
		return
	if not fades.has(mesh):
		var material=mesh.mesh.surface_get_material(0).duplicate()
		material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		material.render_priority=priority
		material.cull_mode=BaseMaterial3D.CULL_FRONT
		fades[mesh]=material
	var mat=fades[mesh]
	mat.albedo_color.a=amount
	mesh.material_override=mat

func vessel(base,cap,alpha=1.):
	pan.position=base
	lid.transform=Transform3D(Basis.IDENTITY,base)*cap
	fade_mesh(pan,alpha,-4)
	fade_mesh(lid,alpha,-3)
	pan.show()
	lid.show()

func reveal(a,age):
	var pull=a._stove_plate_point(0,station_id)-Stove.BURNER
	var anchor=socket+Vector3(pull.x*.707107,-pull.y/.8660254,-pull.x*.707107)
	var fade=1.
	if age>=0.:
		anchor.y+=Stove.landing_height(age)/.8660254
		fade=smoothstep(.012,.088,age)
		if fade<1.:vessel(socket,shut,1.-smoothstep(.048,.088,age))
		var t=age/Stove.STEAM_TIME
		var alpha=fade*(1.-smoothstep(.55,1.,t))
		var sample=t*(Stove.RIM_FRAMES-1)
		for i in 2:
			var frame=floori(sample)+i
			var weight=alpha*(1.-absf(sample-frame))
			if weight<=0.:continue
			for side in 2:
				var key=("lip-" if side else "pearl-")+str(frame)
				var cell=Stove.library.cells[key]
				mist_pass(i+3*side,cell.texture.diffuse_texture,cell.bounds,anchor,19. if side else -19.,weight)
	dish.position=anchor
	for mesh in dish.get_children():fade_mesh(mesh,fade,0)
	dish.visible=fade>.00001
	if OS.get_cmdline_user_args().has("--audit") and age>=0.:print('STOVE ',a.game.animation_time,' age=',age,' reveal=',fade,' h=',anchor.y,' pan=',pan.visible)

func update(a):
	if station_id<0:bind_stove(a)
	for effect in effects:effect.hide()
	gas.hide()
	dish.scale=Vector3.ONE*stage.Rig.DISH_SCALE
	if station_id<0:return
	if a._has_stove_output(station_id):
		reveal(a,a.game._stove_art._release_age(a,station_id))
		return
	var heat=a._stove_heat_state(station_id)
	if heat.is_empty():
		if a._stove_vessel_motion(station_id).visible:vessel(socket,shut)
		return
	var age=heat.elapsed
	if a._cooking_reduced_motion():
		vessel(socket,shut)
		if heat.remaining>0.:ignite(bank.gas[4],5)
		return
	if heat.seconds==Stove.AUTHORED_SECONDS and heat.remaining<=Stove.END_FRAMES/Stove.HZ+.000001:
		if heat.remaining<=.000001:
			var duration=Clock.ready_at(heat.seconds)-heat.seconds
			var u=clampf((age-heat.seconds)/duration,0.,1.)
			vessel(socket,shut.interpolate_with(bank.end[-1][1],pow(1.-u,3)))
			last_wisp(23,1.-smoothstep(0.,.15,age-heat.seconds))
			return
		var k=clampi(Stove.END_FRAMES-ceili(heat.remaining*Stove.HZ-.000001),0,Stove.END_FRAMES-1)
		var take=bank.end[k]
		vessel(socket+take[0].origin,take[1])
		ignite(take[2],100+k)
		if k>=16:last_wisp(k,1.)
		return
	var motion=Pose.vessel(age,heat.remaining,heat.strength)
	var p=motion.pot
	var at=socket+Vector3(.707107*p.x,-p.y/.8660254,-.707107*p.x)
	var port=mini(4,floori(age*20.+.000001)) if age<.24 else 5+roundi(fposmod(age,Pose.FRY_SECONDS)*15.)%39
	if port>0 and heat.remaining>.000001:ignite(bank.gas[port-1],port)
	var vent=motion.steam_release_age
	if vent>=0. and vent<1.30:
		var idx=clampi(floori(vent*Clock.VENT_HZ+.000001),0,25)
		vessel(at,bank.vent[idx])
		var pass_data=wisps["vent"+str(idx)]
		var rect=pass_data[1]
		mist_pass(2,pass_data[0],Rect2(rect.position-Stove.BURNER,rect.size),at,14.,1.,Stove.PAN_SCALE)
	else:vessel(at,shut)

func last_wisp(k,opacity):
	var pass_data=wisps["end0-"+str(k)]
	mist_pass(2,pass_data[0],pass_data[1],position,18.,opacity)
