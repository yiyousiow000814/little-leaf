extends Node3D
# Four local eight-second loops, made with tools/shell/duo_sound.py.
const SAMPLES=8*24000
func _ready():
	var bytes=FileAccess.open("res://shell/workshop.bin",FileAccess.READ)
	var source_list=JSON.parse_string(FileAccess.get_file_as_string("res://shell/workshop.json"))
	for spec in source_list:
		var loop=AudioStreamWAV.new()
		loop.mix_rate=24000
		loop.format=AudioStreamWAV.FORMAT_16_BITS
		loop.data=bytes.get_buffer(SAMPLES*2)
		loop.loop_mode=AudioStreamWAV.LOOP_FORWARD
		loop.loop_end=SAMPLES
		var emitter=AudioStreamPlayer3D.new()
		emitter.position=Vector3(spec[0][0],spec[0][1],spec[0][2])
		emitter.max_distance=spec[1]
		emitter.unit_size=3.
		emitter.stream=loop
		add_child(emitter)
	bytes.close()

func listen(eye:Vector3,clock:float,active:bool):
	for source in get_children():
		var audible=active and eye.distance_to(source.global_position)<source.max_distance
		if audible and not source.playing:source.play(fposmod(clock,8.))
		if not audible and source.playing:source.stop()
