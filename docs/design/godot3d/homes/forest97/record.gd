extends SceneTree
## Capture the real terrain scene, including the streamed vegetation.
const CASES = [
	["river", Vector3(8676.7,104.0862,9431.8), Vector3(8672.7,103.8344,9417.8)],
	["pine", Vector3(7476.7,234.5471,10091.5), Vector3(7472.7,233.7868,10077.5)],
	["blossom", Vector3(20107.4,12.24291,12897.7), Vector3(20103.4,12.098,12883.7)],
	["ancient", Vector3(3205.4,114.7868,5097.9), Vector3(3201.4,117.3017,5083.9)],
	["autumn", Vector3(5869.3,136.0121,4395.6), Vector3(5865.3,135.9264,4381.6)],
	["palm", Vector3(8877.1,11.2013,16260.3), Vector3(8873.1,14.5888,16246.3)],
]


func _initialize():
	call_deferred("run")


func run():
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam = world.cam
	cam.near = .3
	cam.fov = 60.
	var out := OS.get_cmdline_user_args()[0]
	for shot in CASES:
		cam.look_at_from_position(shot[1],shot[2])
		world.update_lod(true)
		world.atmosphere(0.)
		for j in 7:
			await process_frame
		await RenderingServer.frame_post_draw
		var output := out.path_join(str(shot[0])+".jpg")
		var err := root.get_texture().get_image().save_jpg(output,.94)
		assert(err==OK)
		print("Captured ",output)
	world.queue_free()
	await process_frame
	quit()
