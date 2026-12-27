extends RefCounted
# Shared meshes keep the island's 685 surveyed palms out of the static vertex stream.
static func palms(parent,mesh,key,material):
	var cells={}
	for row in parent.survey.grove:
		if int(row[0])!=int(key.right(1)):continue
		var cell=Vector2i(floori(row[1]/88.),floori(row[3]/88.))
		if not cells.has(cell):cells[cell]=[]
		var scale3=Vector3(row[5],row[6],row[5])
		var rotation=Basis(Vector3.UP,-row[4])
		cells[cell].append(Transform3D(rotation*Basis.from_scale(scale3),Vector3(row[1],row[2],row[3])))
	for transforms in cells.values():
		var trees=MultiMesh.new()
		trees.transform_format=MultiMesh.TRANSFORM_3D
		trees.mesh=mesh
		trees.instance_count=transforms.size()
		for i in transforms.size():trees.set_instance_transform(i,transforms[i])
		var stand=MultiMeshInstance3D.new()
		stand.add_to_group("shell_palm_stands")
		stand.multimesh=trees
		stand.material_override=material
		stand.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		parent.add_child(stand)

var hens=[]
var strings=[]
var lamps=[]
var glass:ShaderMaterial
var rattles=[]
var sources=[]
var next_tap=0.
var clock=0.
var rng=RandomNumberGenerator.new()

func setup(parent):
	rng.seed=2168
	for coords in parent.survey.chimes:
		var lamp=OmniLight3D.new()
		lamp.position=Vector3(coords[0],coords[1],coords[2])
		lamp.omni_range=4.75
		lamp.light_energy=0.
		lamp.light_color=Color("ffd396")
		lamp.distance_fade_enabled=true
		lamp.distance_fade_begin=33.
		lamps.append(lamp)
		parent.add_child(lamp)
	for j in 4:
		var sound=AudioStreamPlayer3D.new()
		sound.max_distance=23.
		sound.unit_size=3.6
		sound.volume_db=-18.
		sound.position=parent.relocation.world_point(2168,Vector3(5909.2,9.55,15916.6))
		parent.add_child(sound)
		sources.append(sound)

# Dry contact, followed by the short irregular resonances of two shells.
func tap():
	var stream=AudioStreamWAV.new()
	stream.format=AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate=22050
	var buf=PackedByteArray()
	buf.resize(12000)
	var rate=rng.randf_range(.78,1.23)
	for i in 6000:
		var t=i/22050.
		var q=t*TAU*rate
		var hit=.24*rng.randf_range(-1.,1.)*exp(-t*560.)
		var ring=.36*sin(1651.*q)+.21*sin(2731.*q)+.11*sin(4427.*q)
		buf.encode_s16(2*i,int(32200.*(hit+ring*exp(-t*32.)*minf(1.,t*950.))))
	stream.data=buf
	return stream

func hen(item,spec):
	var a=spec.start
	var b=spec.end
	hens.append([item,Vector3(a[0],a[2],a[1]),Vector3(b[0],b[2],b[1])])

func advance(scene,t):
	for i in hens.size():
		var pair=hens[i]
		var step=fposmod(t/(4.2+i*.88)+i*.64,2.)
		var p=fmod(step,1.)
		var travel=smoothstep(.05,.69,p)
		var turn=smoothstep(.77,.97,p)
		var angle=(floorf(step)+turn)*PI
		var rot=Basis(Vector3.UP,angle)
		var bob=sin(TAU*p*(7.+i*3.))*.019*sin(travel*PI)
		var point=pair[1].lerp(pair[2],travel if step<1. else 1.-travel)
		pair[0].transform=Transform3D(rot,point+Vector3.UP*bob-rot*pair[1])
	var gust=clampf(.42+.31*sin(.51*t)+.21*cos(1.37*t),.04,1.)
	for m in strings:
		m.set_shader_parameter("seconds",t)
		m.set_shader_parameter("gust",gust)
	var dark=1.-smoothstep(.21,.5,scene.cam.environment.ambient_light_energy)
	if glass:glass.set_shader_parameter("lantern",dark)
	for lamp in lamps:lamp.light_energy=2.4*dark
	if t<clock:next_tap=t
	clock=t
	if not scene.walking or t<next_tap or sources.is_empty():return
	var listener=scene.cam.global_position
	var nearest=scene.relocation.world_point(2168,Vector3(5909.2,9.55,15916.6))
	for lamp in lamps:
		if lamp.position.distance_squared_to(listener)<nearest.distance_squared_to(listener):nearest=lamp.position
	if nearest.distance_to(listener)>22.:return
	if rattles.is_empty():
		for i in 6:rattles.append(tap())
	var player=sources.pop_front()
	sources.push_back(player)
	player.position=nearest
	player.stream=rattles[rng.randi_range(0,rattles.size()-1)]
	player.pitch_scale=rng.randf_range(.92,1.07)
	player.volume_db=-21.+5.*gust
	player.play()
	next_tap=t+lerpf(3.2,.17,gust)*rng.randf_range(.42,1.28)
