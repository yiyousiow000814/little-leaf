extends Node3D
# Two local one-shots. No background loop. Trigger at the curtain and at take-up.
var shells:AudioStreamPlayer3D
var pulley:AudioStreamPlayer3D
var inside=false
var pulling=false

func sound(at:Vector3,beads:bool):
	var stream=AudioStreamWAV.new()
	stream.format=AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate=24000
	var bytes=PackedByteArray()
	bytes.resize(19680)
	var random=RandomNumberGenerator.new()
	random.seed=12108
	var phase=0.
	for j in range(9840):
		var t=j/24000.
		var sample=0.
		if beads:
			for k in range(7):
				var dt=t-[.0,.029,.046,.099,.143,.217,.252][k]
				if dt<0. or dt>.14:continue
				var a=dt*TAU*[1843.,2487.,1491.,2248.,1948.,2614.,1710.][k]
				sample+=exp(-dt*42.)*(.41*sin(a)+.17*sin(1.696*a)+.3*exp(-dt*280.)*random.randf_range(-1.,1.))
		else:
			phase+=TAU*(451.+174.*sin(8.18*t)+27.*sin(73.*t))/24000.
			sample=pow(maxf(0.,sin(t*PI/.41)),1.8)*(.3+.18*sin(89.*t))*(sin(phase)+.24*sin(phase*2.03)+.13*random.randf_range(-1.,1.))
		bytes.encode_s16(j*2,roundi(sample*17000.))
	stream.data=bytes
	var player=AudioStreamPlayer3D.new()
	player.position=at
	player.stream=stream
	player.max_distance=7.
	player.unit_size=1.5
	player.volume_db=-12. if beads else -16.
	add_child(player)
	return player

func _ready():
	shells=sound(Vector3(0,1.65,0),true)
	pulley=sound(Vector3(-1,2.83,-4.7),false)

func listen(eye:Vector3,time:float):
	var d=to_local(eye)
	var near=abs(d.x)<1.24 and abs(d.z)<.54 and d.y<2.54
	if near and not inside:shells.play()
	if not inside or abs(d.z)>.98 or abs(d.x)>1.45:inside=near
	var moving=abs(sin(time*.57))>.74
	if moving and not pulling and d.distance_to(pulley.position)<6.:pulley.play()
	pulling=moving
