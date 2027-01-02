extends "res://shell/island.gd"
# Off-map inspection camera. Uses exactly the same vehicle loader and finish as the island.
func _ready():
	set_process(false)
	add_child(cam)
	cam.fov=27.5
	cam.far=144.
	var floor_mesh=MeshInstance3D.new()
	var mat=StandardMaterial3D.new()
	mat.albedo_color=Color("c3bcae")
	floor_mesh.mesh=PlaneMesh.new()
	floor_mesh.mesh.size=Vector2(210,210)
	floor_mesh.material_override=mat
	add_child(floor_mesh)
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("e6e3d6")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("e0efff")
	env.ambient_light_energy=.43
	_scene_quality.air(env,false,true)
	env.ssao_radius=.9
	env.ssao_intensity=3.2
	cam.environment=env
	var light=DirectionalLight3D.new()
	add_child(light)
	light.rotation_degrees=Vector3(-54,33,0)
	light.light_energy=1.04
	light.light_color=Color("fff2db")
	light.shadow_enabled=true # quality: ok directional studio sun stays on at every level
	_scene_quality.sun(light,16.)
	light.shadow_blur=3.
	var order=JSON.parse_string(FileAccess.get_file_as_string("res://shell/cars.json"))
	var colors={}
	for c in survey.cars:colors[c[0]]=c[5]
	survey.cars=[]
	for key in order:survey.cars.append([key,0,0,0,0,colors.get(key,"ffffff")])
	var start=get_child_count()
	load_cars()
	for i in order.size():get_child(start+i).hide()
	_scene_quality.screen(get_viewport())
	for i in order.size():
		var v=get_child(start+i)
		v.show()
		for j in 2:
			cam.position=Vector3(4.38,3.02,6.47) if j==0 else Vector3(0.,1.04,6.85)
			cam.look_at(Vector3(0,.84,0))
			for pass_id in 3:await RenderingServer.frame_post_draw
			var img=get_viewport().get_texture().get_image()
			if img.save_jpg(OS.get_environment("CAFE_OUT")+"/s%05d.jpg"%(2*i+j),.938)!=OK:
				get_tree().quit(1)
				return
		v.hide()
	print("Catalog ",2*order.size())
	get_tree().quit()
