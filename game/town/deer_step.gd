extends RefCounted

# Local centres of the two lifted slats, from the tower survey. A review camera
# never triggers them. Only a character actually crossing the board can do so.
const BOARDS := [Vector3(2.872, 13.089, -7.892), Vector3(3.212, 13.122, -7.754)]


static func install(tower: Node3D) -> void:
	for i in BOARDS.size():
		var area := Area3D.new()
		area.name = "LooseBoard%d" % (i + 1)
		area.collision_layer = 0
		area.collision_mask = 0xffffffff
		area.monitorable = false
		var point: Vector3 = BOARDS[i]
		area.position = point + Vector3(.164, .064, .069)
		area.rotation.y = -atan2(area.position.z, area.position.x)
		var box := BoxShape3D.new()
		box.size = Vector3(1.19, .12, .32)
		var hit := CollisionShape3D.new()
		hit.shape = box
		area.add_child(hit)
		var voice := AudioStreamPlayer3D.new()
		voice.stream = creak(1.0 - .083 * i)
		voice.max_distance = 8.0
		voice.unit_size = 1.2
		voice.volume_db = -9.
		area.add_child(voice)
		area.body_entered.connect(func(actor: Node3D):
			if actor is CharacterBody3D and not voice.playing:
				voice.play()
		)
		tower.add_child(area)


static func creak(scale: float) -> AudioStreamWAV:
	# Soft friction under load followed by the board settling against the joist.
	var sound := AudioStreamWAV.new()
	sound.format = AudioStreamWAV.FORMAT_16_BITS
	sound.mix_rate = 22050
	var pcm := PackedByteArray()
	var samples := int(sound.mix_rate * .29)
	pcm.resize(samples * 2)
	var phase := 0.
	for i in samples:
		var t := float(i) / sound.mix_rate
		phase += TAU * scale * (408. - t * 1240. + 32. * sin(165. * t)) / sound.mix_rate
		var rub := sin(phase) + .3 * sin(phase * 2.23)
		var wave := rub * .18 * (1. - exp(-155. * t)) * exp(-16. * t) * (.76 + .24 * sin(344. * t))
		var tail := t - .113
		if tail > 0.:
			wave += .33 * sin(131. * TAU * tail * scale) * exp(-56. * tail)
		pcm.encode_s16(i * 2, int(wave * 32760.))
	sound.data = pcm
	return sound
