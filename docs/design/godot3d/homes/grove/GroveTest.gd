extends SceneTree
const SHOTS = {
	"maple":[24970.,98.,6014.,24960.,89.,5976.],
	"leaf":[9822.,51.,7131.,9807.,48.,7126.],
	"shingle":[2226.,24.,8613.,2207.,22.,8604.],
	"river":[24663.,41.,6093.,24658.,39.,6105.],
	"river_high":[24656.,55.,6076.,24650.,38.,6120.],
	"star":[24936.,15.,10214.,24950.,11.,10206.],
	"star_scene":[24936.,15.,10214.,24950.,11.,10206.],
}
func _initialize():
	visit.call_deferred()

func visit():
	var path=OS.get_environment("GROVE_OUT")
	DirAccess.make_dir_recursive_absolute(path)
	var options=OS.get_cmdline_user_args()
	var standalone=options.has("--star")
	var world=load("res://town/star.tscn" if standalone else "res://terrain/world.tscn").instantiate()
	root.add_child(world)
	if not standalone:world.set_process(false)
	for name in SHOTS:
		if name.ends_with("_scene")!=standalone:continue
		var pose=SHOTS[name]
		var eye=Vector3(pose[0],pose[1],pose[2])
		var target=Vector3(pose[3],pose[4],pose[5])
		world.cam.look_at_from_position(eye,target)
		world.cam.near=.17
		world.cam.fov=56.
		if not standalone:
			world.update_lod(true)
			world.atmosphere(5.)
			var layer=world.get_node("places")
			for i in 900:
				await process_frame
				if i%12==11:
					layer.focus(eye)
					if layer.active.size()==layer.wanted.size():break
			assert(layer.active.size()==layer.wanted.size())
		for i in 9:await process_frame
		await RenderingServer.frame_post_draw
		var dc=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		var tri=RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		assert(root.get_texture().get_image().save_jpg(path.path_join(name+".jpg"),.95)==OK)
		print("Grove ",name," ",dc," draws ",tri," primitives")
	world.queue_free()
	await process_frame
	await process_frame
	quit()
