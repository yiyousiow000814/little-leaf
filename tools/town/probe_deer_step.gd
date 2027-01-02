# Run from this project via --headless --script ../tools/town/probe_deer_step.gd
extends SceneTree


func _initialize():
	probe.call_deferred()


func probe():
	var tower := Node3D.new()
	tower.position = Vector3(26320., 33.7, 9236.)
	root.add_child(tower)
	preload("res://town/deer_step.gd").install(tower)
	assert(tower.get_child_count() == 2)
	var walker := CharacterBody3D.new()
	var shoe := CollisionShape3D.new()
	shoe.shape = SphereShape3D.new()
	shoe.shape.radius = .03
	walker.add_child(shoe)
	root.add_child(walker)
	for panel in tower.get_children():
		var voice := panel.get_child(1) as AudioStreamPlayer3D
		assert(not voice.playing)
		assert(voice.stream.get_length() > .28)
		walker.global_position = panel.global_position
		for frame in 4:
			await physics_frame
		assert(voice.playing)
		print(panel.name, " step trigger passed")
		voice.stop()
		walker.global_position = tower.position
		for frame in 4:
			await physics_frame
	walker.queue_free()
	tower.queue_free()
	await create_timer(.4).timeout
	quit()
