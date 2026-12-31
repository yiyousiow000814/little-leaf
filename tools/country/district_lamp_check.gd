extends SceneTree
## Render every regular, low, and bracket model, near and far, including unlit glass.
func _initialize():call_deferred("run")

func run():
	var lamps = preload("res://terrain/petals/models.gd").new()
	var styles = lamps._fixtures.keys()
	styles.sort()
	assert(styles.size()==63)
	var scene = Node3D.new()
	root.add_child(scene)
	var cam = Camera3D.new()
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.size=16.8
	scene.add_child(cam)
	cam.position=Vector3(0,0,15)
	var sun = DirectionalLight3D.new()
	scene.add_child(sun)
	sun.rotation_degrees=Vector3(-48.,-34.,0)
	var env = Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color.WHITE
	cam.environment=env
	root.size = Vector2i(1890,1050)
	for j in 3:
		var group=Node3D.new()
		scene.add_child(group)
		for i in 21:
			var style=styles[21*j+i]
			var close=lamps.mesh(style).get_aabb()
			var far=lamps.mesh(style,true).get_aabb()
			assert(close.has_surface() and far.has_surface() and not lamps.lights(style).is_empty())
			print(style," ",close.size," ",far.size)
			var centre=Vector3((i%7-3)*4.2, (1-floori(i/7.))*5.5,0)
			var scale_factor=minf(2.,5.15/close.size.y)
			for lod in 2:
				var basis=Basis(Vector3.UP,.5).scaled(Vector3.ONE*scale_factor)
				var frame=Transform3D(basis,centre+Vector3.RIGHT*(lod-.5)*1.92-basis*close.get_center())
				lamps.batch(group,style,[frame],[],lod==1)
		for hour in 2:
			sun.light_energy=1. if not hour else .16
			env.background_color=Color("c2dfea") if not hour else Color("172238")
			env.ambient_light_energy=.65 if not hour else .17
			lamps.set_lit(hour)
			for k in 4:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT").path_join("models-%d-%d.jpg"%[j,hour]),.96)
		group.queue_free()
	scene.queue_free()
	for i in 3:await process_frame
	quit()
