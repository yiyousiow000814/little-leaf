extends SceneTree
const Gates=preload("res://terrain/elder/leaf_gates.gd")
func _initialize():call_deferred("run")

func run():
	var output=OS.get_environment("CAFE_OUT")
	var layer=Gates.new()
	root.add_child(layer)
	var env=WorldEnvironment.new()
	env.environment=Environment.new()
	env.environment.background_mode=Environment.BG_COLOR
	env.environment.background_color=Color("bce3ff")
	env.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color=Color("eeeeff")
	env.environment.ambient_light_energy=.45
	root.add_child(env)
	var sun=DirectionalLight3D.new()
	sun.shadow_enabled=true
	sun.rotation_degrees=Vector3(-49,-20,15)
	root.add_child(sun)
	var camera=Camera3D.new()
	root.add_child(camera)
	for i in [0,41]:
		var base=Gates.pose(layer.rows[i])
		var plank=MeshInstance3D.new()
		plank.mesh=BoxMesh.new()
		plank.mesh.size=Vector3(layer.rows[i][4],.1,18.)
		plank.material_override=StandardMaterial3D.new()
		plank.material_override.albedo_color=Color("a47d52")
		root.add_child(plank)
		plank.transform=base.translated_local(Vector3.DOWN*.05)
		layer.focus(base.origin)
		layer.set_process(false)
		camera.look_at_from_position(base*Vector3(.1,1.51,-3.25),base*Vector3(0,1.52,0))
		for step in range(245):
			var v=clampf((step-35)*.055,-2.,2.) if step>1 else -5.
			if step>=35 and step<90:v=0.
			if step>=90:v=3.
			layer.advance(base*Vector3(0.,1.51,v),1./60.)
			if step in [0,62,116,244]:
				for f in 4:await RenderingServer.frame_post_draw
				var filename=output.path_join("%d-%d.jpg"%[i+1,step])
				root.get_texture().get_image().save_jpg(filename,.95)
				print("saved ",filename, " speed=",layer.speed_scale," camera=",layer.camera_scale)
		plank.queue_free()
		layer.focus(Vector3.ZERO)
		await process_frame
	quit()
