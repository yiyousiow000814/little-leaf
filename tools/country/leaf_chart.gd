extends SceneTree
## A11 colour chart: real full crowns, no fog, a side-front sun, and
## a distinct background to exclude everything except the leaf surface.
func _initialize():
	run.call_deferred()

func run():
	var target=OS.get_cmdline_user_args()[0]
	var grove=preload("res://look/grove_town.gd").new()
	var crops=preload("res://wheat/crops.gd").new()
	var cam=Camera3D.new()
	root.add_child(cam)
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.environment=Environment.new()
	cam.environment.background_mode=Environment.BG_COLOR
	cam.environment.background_color=Color.MAGENTA
	cam.environment.tonemap_mode=Environment.TONE_MAPPER_ACES
	cam.environment.adjustment_enabled=true
	cam.environment.tonemap_exposure=.725
	var sun=DirectionalLight3D.new()
	root.add_child(sun)
	sun.look_at(Vector3(.78,-.54,-.36),Vector3.UP)
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=16.
	var tree=MeshInstance3D.new()
	root.add_child(tree)
	for variant in 4:
		for kind in ["round","lime","windpine","ginkgo","orange_t","redmaple"]:
			var src=grove.model(crops,kind,variant,false)
			var mesh=ArrayMesh.new()
			var i=src.get_surface_count()-1
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,src.surface_get_arrays(i),[],{},Mesh.ARRAY_CUSTOM_RGBA_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
			mesh.surface_set_material(0,src.surface_get_material(i))
			tree.mesh=mesh
			var bounds=mesh.get_aabb()
			cam.size=maxf(bounds.size.x,bounds.size.y)+.65
			cam.position=bounds.get_center()+Vector3.BACK*7.
			for j in 5:await process_frame
			await RenderingServer.frame_post_draw
			var result=root.get_texture().get_image().save_png(target+str(variant)+kind+".png")
			if result!=OK:quit(1);return
	crops.free()
	preload("res://look/grove.gd").release()
	quit()
