extends Node3D
## The two real river walls are not parallel. Each side uses its own surveyed
## coping height and bridge cuts, independent of the street centreline.
const FILE="res://terrain/night/quay.bin"
const BAND=Rect2(23412.,13008.,543.,218.)
const COLOURS=["ffb468","ffca8c","ffbe78","ffb870","ffb468"]
const POWER=[2.4,.45,1.4,.55,1.3]
const RANGES=[6.5,7.,4.6,6.,6.5]
var world
var places
var quality
var stairs=[]
var lamps=[]
var pool=[]
var batches=[]
var coating=ShaderMaterial.new()
var tide=ShaderMaterial.new()
var glass=StandardMaterial3D.new()
var coated={}
var prev=Vector3.INF
var last_level=-1
var last_shadow=-1
var latest=-1.
var last_t=-1.
var wet_at=-1.
var wet=0.
var peak=0
var mirror_count=0

func setup(scene):
	world=scene
	places=world.get_node("places")
	quality=world.get_node("/root/Quality")

func xyz(a)->Vector3:return Vector3(a[0],a[1],a[2])
func block(f:FileAccess)->PackedByteArray:return f.get_buffer(f.get_32())

func load_bank():
	var f=FileAccess.open(FILE,FileAccess.READ)
	var rows=JSON.parse_string(block(f).get_string_from_utf8())
	stairs=rows.stairs
	for row in rows.lights:
		lamps.append([xyz(row),int(row[3])])
	coating.shader=preload("res://terrain/night/quay.gdshader")
	var lines=Image.create_from_data(2176,3,false,Image.FORMAT_RGBAF,block(f))
	coating.set_shader_parameter("border",ImageTexture.create_from_image(lines))
	coating.set_shader_parameter("grain",world.fields[5])
	var iron=StandardMaterial3D.new()
	iron.albedo_color=Color("27303a")
	iron.roughness=.55
	var bars=BoxMesh.new()
	bars.material=iron
	var slab=BoxMesh.new()
	var arr=slab.surface_get_arrays(0)
	var paint=PackedColorArray()
	paint.resize(arr[Mesh.ARRAY_VERTEX].size())
	paint.fill(Color.WHITE)
	arr[Mesh.ARRAY_COLOR]=paint
	var stone=ArrayMesh.new()
	stone.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
	stone.surface_set_material(0,places.materials[0])
	while f.get_position()<f.get_length():
		var cell=Node3D.new()
		cell.name="Bank"+str(int(f.get_float()))
		add_child(cell)
		batches.append(cell)
		for model in [bars,stone]:
			var data=block(f).to_float32_array()
			if data.is_empty():continue
			var multi=MultiMesh.new()
			multi.transform_format=MultiMesh.TRANSFORM_3D
			multi.mesh=model
			multi.use_colors=model==stone
			multi.instance_count=data.size()/(16 if model==stone else 12)
			multi.buffer=data
			var node=MultiMeshInstance3D.new()
			node.multimesh=multi
			cell.add_child(node)
		for layer in [16,8]:
			var faces=block(f).to_vector3_array()
			if faces.is_empty():continue
			var shape=ConcavePolygonShape3D.new()
			shape.backface_collision=true
			shape.set_faces(faces)
			var collision=CollisionShape3D.new()
			collision.shape=shape
			var solid=StaticBody3D.new()
			solid.collision_layer=layer
			solid.collision_mask=0
			solid.add_child(collision)
			cell.add_child(solid)
	glass.albedo_color=Color("f6d2a0")
	glass.emission_enabled=true
	glass.emission=Color("ffbe78")
	var lens=CylinderMesh.new()
	lens.height=.175
	lens.top_radius=.069
	lens.bottom_radius=.069
	lens.radial_segments=12
	lens.material=glass
	var beacon=TorusMesh.new()
	beacon.inner_radius=.20
	beacon.outer_radius=.34
	beacon.rings=32
	beacon.ring_segments=12
	var orange=StandardMaterial3D.new()
	orange.albedo_color=Color("e0603f")
	beacon.material=orange
	# A translucent receiver just above the zero-metre world tide. It has
	# no depth writes and is clipped by the surveyed faces of both walls.
	var receiver=MeshInstance3D.new()
	var footprint=PlaneMesh.new()
	footprint.size=BAND.size
	receiver.mesh=footprint
	receiver.position=Vector3(BAND.get_center().x,.012,BAND.get_center().y)
	tide.shader=preload("res://terrain/night/quay_glints.gdshader")
	tide.set_shader_parameter("grain",world.fields[5])
	tide.set_shader_parameter("border",coating.get_shader_parameter("border"))
	receiver.material_override=tide
	receiver.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	batches[0].add_child(receiver)
	for row in stairs:
		# The two pools on each outward stair cheek follow its actual level.
		for offset in [Vector2(4.,1.25),Vector2(10.,2.85)]:
			var pos=xyz(row.point)+xyz(row.along)*offset.x+xyz(row.water)*3.2
			pos.y=row.level-offset.y
			lamps.append([pos,4])
		for where in row.lights:
			var g=MeshInstance3D.new()
			g.mesh=lens
			g.position=xyz(where)
			g.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			batches[0].add_child(g)
		var ring=MeshInstance3D.new()
		ring.mesh=beacon
		ring.position=xyz(row.buoy)
		var side=xyz(row.water)
		ring.basis=Basis(side.cross(Vector3.UP),side,Vector3.UP)
		batches[0].add_child(ring)

func uncoat():
	for m in coated:
		if is_instance_valid(m) and m.material_overlay==coating:m.material_overlay=null
	coated.clear()

func refresh_ground():
	for m in coated.keys():
		if not is_instance_valid(m):coated.erase(m)
	for k in places.active:
		if k<0 or places.cells[k][1]!=1:continue
		for m in places.active[k].get_children():
			if not m is MeshInstance3D or m.material_overlay or m.material_override!=places.materials[0]:continue
			var box:AABB=m.global_transform*m.get_aabb()
			if box.intersects(AABB(Vector3(23412.,-.1,13008.),Vector3(543.,11.,218.))):
				m.material_overlay=coating
				coated[m]=true

func update_lamps(eye:Vector3,amount:float):
	var level=int(quality.level.lamps)
	var shadow=int(quality.level.shadows)
	if prev.distance_squared_to(eye)>2.25 or last_level!=level or last_shadow!=shadow or (amount>0.)!=(latest>0.):
		last_level=level
		last_shadow=shadow
		prev=eye
		var candidates=[]
		var reflections=[]
		var ripples=[]
		var reach:=60. # quality: ok full street light budget scales below
		for i in lamps.size() if amount>0. else 0:
			var row=lamps[i]
			var d=eye.distance_to(row[0])
			if d>reach:continue
			if row[1] in [1,2,3]:reflections.append([d,i])
			if row[1] in [0,2,4]:ripples.append([d,i])
			candidates.append([d,i])
		candidates.sort()
		reflections.sort()
		peak=ceili(candidates.size()*[.25,.5,1.][level])
		# Spread fewer light sources along the reach. Ground wash and
		# every lantern remain present on all settings.
		if level<2:
			candidates.sort_custom(func(a,b):return (int(a[1])*17)%47<(int(b[1])*17)%47)
			candidates.resize(peak)
			candidates.sort()
		mirror_count=mini(reflections.size(),[8,20,40][level])
		var points=PackedVector4Array()
		points.resize(40)
		for i in mirror_count:
			var p=lamps[reflections[i][1]][0]
			points[i]=Vector4(p.x,p.y,p.z,.48)
		coating.set_shader_parameter("mirrors",points)
		coating.set_shader_parameter("count",mirror_count)
		ripples.sort()
		var reflected=PackedVector4Array()
		reflected.resize(40)
		var used=mini(ripples.size(),[8,20,40][level])
		for i in used:
			var row=lamps[ripples[i][1]]
			var p=row[0]
			reflected[i]=Vector4(p.x,p.y,p.z,.40 if row[1]==0 else .21)
		tide.set_shader_parameter("sources",reflected)
		tide.set_shader_parameter("count",used)
		while pool.size()<peak:
			var light=OmniLight3D.new()
			light.light_specular=0.
			light.omni_attenuation=1.3
			add_child(light)
			pool.append(light)
		for i in pool.size():
			var node=pool[i]
			node.visible=i<peak
			if i>=peak:continue
			var row=lamps[candidates[i][1]]
			var kind=row[1]
			node.position=row[0]
			node.light_color=Color(COLOURS[kind])
			node.omni_range=RANGES[kind]
			quality.lamp(node,shadow==3 and i<4)
			node.set_meta("watt",POWER[kind]*(1.-smoothstep(.77,1.,candidates[i][0]/reach)))
	for i in peak:
		var node=pool[i]
		node.light_energy=node.get_meta("watt")*amount
	latest=amount

func tick(eye:Vector3,t:float):
	var dt=0. if wet_at<0. else clampf(t-wet_at,0.,3.)
	wet_at=t
	wet=maxf(world.sky.rain,move_toward(wet,0.,dt/45.))
	var closest=BAND.get_center()+(Vector2(eye.x,eye.z)-BAND.get_center()).clamp(-BAND.size*.5,BAND.size*.5)
	var d=Vector2(eye.x,eye.z).distance_to(closest)
	if d>quality.reach("scenery",400.) or eye.y>650.*quality.reach("horizon",1.):
		if not batches.is_empty():
			uncoat()
			for cell in batches:cell.queue_free()
			for node in pool:node.queue_free()
			batches.clear()
			pool.clear()
			lamps.clear()
			prev=Vector3.INF
			peak=0
		return
	if batches.is_empty():load_bank()
	var hour=world.sky.hour
	var fade=smoothstep(18.6,19.8,hour)+1.-smoothstep(4.75,6.25,hour)
	var amount=fade*(1.-smoothstep(quality.reach("scenery",270.),quality.reach("scenery",400.),d))
	if amount>0.:
		if last_t<0. or t<last_t or t-last_t>.20 or latest<=0.:
			refresh_ground()
			last_t=t
	elif not coated.is_empty():uncoat()
	tide.set_shader_parameter("night",amount)
	tide.set_shader_parameter("daylight",world.sky.day)
	tide.set_shader_parameter("rain",world.sky.rain)
	tide.set_shader_parameter("seconds",t)
	coating.set_shader_parameter("wet",wet)
	coating.set_shader_parameter("night",amount)
	glass.emission_energy_multiplier=amount*1.1
	update_lamps(eye,amount)

func _exit_tree():uncoat()
