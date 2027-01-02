extends Node
## Mechanical cues are separate from the cafe's existing ambient loop.
var player=AudioStreamPlayer.new()
var music=AudioStreamPlayer.new()
var sounds={}
var rng=RandomNumberGenerator.new()
const RATE=24000

func _ready():
	player.volume_db=-12.
	player.max_polyphony=4
	add_child(player)
	music.volume_db=-80.
	add_child(music)
	var loop=AudioStreamOggVorbis.load_from_file("res://fallback/native-audio/Petal_R3_NativeLoop.ogg")
	if loop and DisplayServer.get_name()!="headless":
		loop.loop=true
		music.stream=loop
		music.play()
	rng.seed=740
	for entry in [["bell",3.],["horn",.55],["brake",.36],["release",.30],["motor",.6],["roll",1.30],["step",.68],["seal",.30]]:
		sounds[entry[0]]=effect(entry[0],entry[1])

func effect(id,duration):
	var bytes=PackedByteArray()
	bytes.resize(roundi(RATE*duration)*2)
	var low=0.
	for i in bytes.size()>>1:
		var t=float(i)/RATE
		var u=t/duration
		var n=rng.randf_range(-1.,1.)
		low=lerpf(low,n,.18)
		var value=0.
		match id:
			"bell":
				var age=fmod(t,1.)
				value=(sin(TAU*880.*age)+.29*sin(TAU*1834.*age))*exp(-5.*age)*.49
			"horn":value=(sin(TAU*335.*t)+.44*sin(TAU*444.*t)+low*.24)*pow(sin(PI*u),.65)*.34
			"motor":value=(sin(TAU*(62.+32.*u)*t)+.26*sin(TAU*179.*t)+low)*sin(PI*u)*.19
			"roll":value=low*(.7+.24*sin(t*45.))*sin(PI*u)+.32*sin(560.*t)*exp(-absf(t-1.22)*50.)
			"step":value=.36*low*sin(u*PI)+(.58*sin(820.*t)+.38*n)*exp(-absf(t-.60)*60.)
			"brake":value=(low+.07*sin(t*(2800.-700.*u)))*sin(PI*u)*.74
			_:value=(n-low)*.22*sin(u*PI)+(.3*n+.36*sin(940.*t))*exp(-absf(t-.23)*90.)
		var fade=smoothstep(0.,.006,t)*smoothstep(0.,.024,duration-t)
		bytes.encode_s16(2*i,roundi(31000.*clampf(value*fade,-1.,1.)))
	var audio=AudioStreamWAV.new()
	audio.format=AudioStreamWAV.FORMAT_16_BITS
	audio.mix_rate=RATE
	audio.data=bytes
	return audio

func play(key):
	if sounds.has(key):
		player.stream=sounds[key]
		player.play()

func mix_to(inside,opening,dt):
	var db=-23. if inside else lerpf(-68.,-31.,opening)
	music.volume_db=lerpf(music.volume_db,db,1.-exp(-dt*4.))
