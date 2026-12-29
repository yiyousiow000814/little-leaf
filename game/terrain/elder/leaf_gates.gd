extends Node3D
## One stream record per surveyed passage. Geometry is immutable. A short
## array of family displacements drives both stem and leaf vertices.
const DIR="res://terrain/elder/"
const FINISH=preload("res://terrain/elder/leaf_gates.gdshader")
var rows:Array=[]
var active:Dictionary={}
var last_drop:Dictionary={}
var blade:ArrayMesh
var speed_scale:=1.
var camera_scale:=1.
var gesture:Dictionary={}
var busy_hands:=0 # 1 left, 2 right, 3 both
var pace_rate:=1.5
var ambience_mix:=1.
var swishes:Dictionary={}
var clock:=0.
var last:=Vector3.INF
var eye:=Vector3.INF
var rng:=RandomNumberGenerator.new()
var other_walkers:PackedVector3Array
var other_previous:PackedVector3Array

func _ready():
	rows=JSON.parse_string(FileAccess.get_file_as_string(DIR+"leaf_gates.json"))
	blade=leaf_mesh()
	set_process(false)

func leaf_mesh()->ArrayMesh:
	var surface=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 7:
		for k in 3:
			surface.set_uv(Vector2(-1.,0.))
			surface.set_uv2(Vector2(i/6.,k-1.))
			surface.set_normal(Vector3.UP)
			surface.add_vertex(Vector3(i/6.,0.,(k-1.)*.18))
	for i in 6:
		for k in 2:
			var j=i*3+k
			for idx in [j,j+3,j+1,j+3,j+4,j+1]:surface.add_index(idx)
	return surface.commit()

static func point(row:Array)->Vector3:
	return Vector3(row[0],row[2],row[1])

static func pose(row:Array)->Transform3D:
	var yaw:float=row[3]
	return Transform3D(Basis(Vector3(sin(yaw),0,-cos(yaw)),Vector3.UP,Vector3(cos(yaw),0,sin(yaw))),point(row))

func focus(at:Vector3):
	eye=at
	if rows.is_empty():return
	for i in rows.size():
		var distance2=point(rows[i]).distance_squared_to(at)
		if active.has(i):
			if distance2>100.*100.:
				active[i].node.queue_free()
				active.erase(i)
		elif distance2<76.*76.:
			active[i]=load_gate(i)
	set_process(not active.is_empty())
	if active.is_empty():
		last=Vector3.INF
		camera_scale=1.
		speed_scale=1.
		gesture.clear()

func leaves(n:int, material:ShaderMaterial, root:Node3D, falling:=false)->MultiMesh:
	var inst=MultiMeshInstance3D.new()
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	mm.mesh=blade
	mm.instance_count=n
	inst.multimesh=mm
	inst.material_override=material
	inst.extra_cull_margin=3.2
	root.add_child(inst)
	if falling:
		# Only loose litter is optional. Door foliage is part of the passage.
		inst.set_meta("quality_random",true)
		get_node("/root/Quality").scatter(inst,"plants")
	return mm

func load_gate(i:int)->Dictionary:
	var row:Array=rows[i]
	var archive=FileAccess.open(DIR+"leaf_gates.bin",FileAccess.READ)
	archive.seek(int(row[8]))
	var raw=archive.get_buffer(int(row[9])).decompress(int(row[10]),FileAccess.COMPRESSION_DEFLATE)
	var root:=Node3D.new()
	root.name="Passage%d"%(i+1)
	root.transform=pose(row)
	add_child(root)
	var mat=ShaderMaterial.new()
	mat.shader=FINISH
	mat.set_shader_parameter("heading",Vector2(cos(row[3]),sin(row[3])))
	var payload:PackedVector2Array
	payload.resize(80)
	mat.set_shader_parameter("deflection",payload)
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	var head:=0
	for channel in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_INDEX]:
		var n=raw.decode_u32(head)
		head+=4
		var part=raw.slice(head,head+n)
		head+=n
		if channel==Mesh.ARRAY_TEX_UV:arrays[channel]=part.to_vector2_array()
		elif channel==Mesh.ARRAY_INDEX:arrays[channel]=part.to_int32_array()
		else:arrays[channel]=part.to_vector3_array()
	var stems=MeshInstance3D.new()
	stems.mesh=ArrayMesh.new()
	stems.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	stems.material_override=mat
	stems.extra_cull_margin=3.2
	root.add_child(stems)
	var mm=leaves(int(row[11]),mat,root)
	mm.buffer=raw.slice(head+4).to_float32_array()
	# Only the two outside edges stop a fall. Nothing spans the walking lane.
	var walls=StaticBody3D.new()
	walls.collision_layer=8
	walls.collision_mask=0
	root.add_child(walls)
	for side in [-1.,1.]:
		var guard=CollisionShape3D.new()
		guard.shape=BoxShape3D.new()
		guard.shape.size=Vector3(.08,1.10,row[5]+.72)
		guard.position=Vector3(side*(.5*row[4]+.04),.55,0.)
		walls.add_child(guard)
	var state=PackedVector2Array()
	state.resize(row[7].size())
	var bearing=0.
	for f in row[7]:
		if f[3]:bearing+=sign(f[2])
	return {"node":root,"inv":root.transform.affine_inverse(),"state":state,"push":payload,
		"material":mat,"inside":false,"drops":[],"fall":null,"bearing":1 if bearing>=0 else -1,
		"awake":false,"sound":null}

func scatter(i:int,g:Dictionary):
	var count=rng.randi_range(0,2) if Time.get_ticks_msec()*.001-last_drop.get(i,-60.)<30. else rng.randi_range(3,6)
	last_drop[i]=Time.get_ticks_msec()*.001
	if not count:return
	if not g.fall:g.fall=leaves(12,g.material,g.node,true)
	for j in count:
		if g.drops.size()>=12:break
		g.drops.append([clock,rng.randf_range(2.,3.),rng.randf_range(-.81,.81),rng.randf_range(-.35,.35),rng.randf()*TAU])

func flutter(g:Dictionary):
	if not g.fall or g.drops.is_empty():return
	for j in range(g.drops.size()-1,-1,-1):
		var f=g.drops[j]
		var t:float=(clock-f[0])/f[1]
		if t>=1.:
			g.drops.remove_at(j)
			continue
		var angle:float=f[4]+t*8.
		var centre=Vector3(f[2]+.25*sin(angle),.04+2.12*(1.-t),f[3]+.25*cos(angle))
		var b=Basis.from_euler(Vector3(sin(angle*1.4)*.74,angle,.28*cos(angle))).scaled(Vector3.ONE*.17)
		g.fall.set_instance_transform(j,Transform3D(b,centre))
		g.fall.set_instance_custom_data(j,Color(0,0,.75,1.5))
	# The slots pool at most twelve particles. Park expired ones at zero
	# area without overriding the player's density setting.
	for slot in range(g.drops.size(),g.fall.instance_count):
		g.fall.set_instance_transform(slot,Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO),Vector3.ZERO))

static func near_tip(v:float,speed:float,f:Array)->bool:
	var gap:float=f[0]-v
	return abs(gap)<.55+f[1]+(.38*abs(speed) if gap*speed>0 else 0.)

# A small, non-tonal leaf shuffle. Vines use a single softer low-pass brush.
func swish(vine:bool)->AudioStreamWAV:
	if swishes.has(vine):return swishes[vine]
	var wav=AudioStreamWAV.new()
	wav.format=AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate=22050
	var pcm=PackedByteArray()
	var n=7300 if vine else 13900
	pcm.resize(n*2)
	var seed_rng=RandomNumberGenerator.new()
	seed_rng.seed=69 if vine else 37
	var slow=0.
	var filtered=0.
	var amp=.4
	for k in n:
		filtered=lerpf(filtered,seed_rng.randf_range(-1.,1.),.28 if vine else .78)
		slow=lerpf(slow,filtered,.095 if vine else .55)
		if k%281==0:amp=seed_rng.randf_range(.21,.93)
		var t=float(k)/n
		var volume=sin(t*PI) if vine else (.32+amp*.6)
		pcm.encode_s16(k*2,clampi(roundi((filtered-slow)*volume*30500.),-32767,32767))
	wav.data=pcm
	if not vine:
		wav.loop_mode=AudioStreamWAV.LOOP_FORWARD
		wav.loop_end=n
	swishes[vine]=wav
	return wav

func rustle(g:Dictionary,vine:bool,dt:float):
	var amp=clampf(g.motion*.18,0.,1.)
	if not g.sound:
		if amp<.08:return
		var audio=AudioStreamPlayer3D.new()
		g.node.add_child(audio)
		audio.position=Vector3.UP*1.42
		audio.max_distance=6.
		audio.volume_db=-26.
		audio.unit_size=1.3
		audio.stream=swish(vine)
		if AudioServer.get_bus_index("SFX")>=0:audio.bus="SFX"
		g.sound=audio
		g.armed=true
	if vine:
		if amp<.08:g.armed=true
		if amp>.32 and g.armed and not g.sound.playing:
			g.sound.volume_db=-12.
			g.sound.play()
			g.armed=false
	else:
		g.sound.volume_db=move_toward(g.sound.volume_db,linear_to_db(max(.0001,.20*amp)),dt*165.)
		if amp>.04 and not g.sound.playing:g.sound.play()
		if not g.awake or g.sound.volume_db< -72.:g.sound.stop()

func _process(dt:float):
	var camera=get_viewport().get_camera_3d()
	advance(camera.global_position if camera else eye,dt)

func advance(at:Vector3,dt:float):
	if not at.is_finite() or dt<=0.:return
	clock+=dt
	var velocity=Vector3.ZERO
	if last.is_finite():velocity=((at-last)/dt).limit_length(8.)
	last=at
	var desired=1.
	var raise=false
	var hand=0
	for i in active:
		var g:Dictionary=active[i]
		flutter(g)
		var row:Array=rows[i]
		var inv:Transform3D=g.inv
		var p:Vector3=inv*at
		var speed:float=(inv.basis*velocity).z
		var nearby=abs(p.x)<.5*row[4]+.19 and p.y>-.45 and p.y<2.7
		var inside=nearby and abs(p.z)<.55+.5*row[5]
		if inside:
			desired=.85 if row[6] else .7
			pace_rate=.75 if row[6] else 1.5
		if inside or (nearby and p.z*speed<0 and abs(p.z)<.55+.5*row[5]+.25*abs(speed)):
			raise=true
			hand=g.bearing if row[6] else 0
		if inside and not g.inside:scatter(i,g)
		g.inside=inside
		var contacts:Array=[]
		if nearby and abs(p.z)<8.:contacts.append(Vector2(p.z,speed))
		for k in other_walkers.size():
			var q:Vector3=inv*other_walkers[k]
			if abs(q.x)>.5*row[4] or abs(q.z)>8. or q.y<-.45 or q.y>2.7:continue
			var prev:Vector3=inv*other_previous[k] if k<other_previous.size() else q
			contacts.append(Vector2(q.z,clampf((q.z-prev.z)/dt,-8.,8.)))
		if contacts.is_empty() and not g.awake:continue
		respond(g,row[7],contacts,minf(.12,dt))
		if DisplayServer.get_name()!="headless":rustle(g,row[6],dt)
	other_previous=other_walkers.duplicate()
	speed_scale=move_toward(speed_scale,desired,dt*pace_rate)
	ambience_mix=move_toward(ambience_mix,0. if desired<1. else 1.,dt/.6)
	camera_scale=move_toward(camera_scale,.7 if desired<1. else 1.,.75*dt)
	var lift=move_toward(gesture.get("lift",0.),1. if raise else 0.,dt/(.25 if raise else .30))
	if raise or gesture.is_empty():
		if busy_hands!=0:hand=1 if busy_hands==1 else -1
		gesture={"side":hand,"shoulder":busy_hands==3,"height":1.28}
	gesture.lift=lift

static func respond(g:Dictionary, families:Array, contacts:Array, dt:float):
	var state:PackedVector2Array=g.state
	var push:PackedVector2Array=g.push
	var steps=ceili(dt*120.)
	var h=dt/steps
	var awake=false
	var motion=0.
	for j in range(1,families.size()):
		var f:Array=families[j]
		if f[2]==0.:continue
		var x=state[j].x
		var v=state[j].y
		var opening=false
		for entry in contacts:
			if near_tip(entry.x,entry.y,f):
				opening=true
				break
		if not opening and absf(x)+absf(v)<.00045:
			state[j]=Vector2.ZERO
			push[j]=Vector2.ZERO
			continue
		awake=true
		var w=TAU*(3.2 if opening else (.6 if f[3] else 1.1))
		var damping=.95 if opening else (.2 if f[3] else .35)
		for k in steps:
			v+=(w*w*((1. if opening else 0.)-x)-2.*damping*w*v)*h
			x+=v*h
		state[j]=Vector2(x,v)
		push[j]=Vector2(f[2],.35*absf(f[2]))*x
		motion=maxf(motion,absf(f[2]*v))
	g.state=state
	g.push=push
	g.awake=awake
	g.motion=motion
	g.material.set_shader_parameter("deflection",push)
