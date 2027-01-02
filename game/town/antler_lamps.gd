extends RefCounted

# These are the pendant strengths and positions in the survey. Different heights
# need different pools of light. Keep the existing dusk schedule and camera cull.
static func install(host, lamps):
	for p in lamps:
		var lamp: Light3D
		if p[3] < 2.:
			var cap := SpotLight3D.new()
			cap.rotation.x = -PI / 2.
			cap.spot_angle = 74.
			cap.spot_range = 2.65
			lamp = cap
		else:
			var glow := OmniLight3D.new()
			glow.omni_range = clampf(p[3] * .40, 4.3, 8.8)
			lamp = glow
		lamp.position = Vector3(p[0], p[2] - .1, p[1])
		lamp.light_color = Color("ffcf87")
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 52.
		lamp.distance_fade_length = 18.
		host.add_child(lamp)
		# Survey units are brighter than Godot's omnidirectional energy scale.
		host.sky.register_light(lamp, p[3] * .26 if p[3] > 2. else p[3])
