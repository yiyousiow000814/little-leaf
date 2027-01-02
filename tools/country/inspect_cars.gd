extends SceneTree
## Use the stock showroom lighting, street mesh, registration and orbit camera.
func _initialize():
	run.call_deferred()

func run():
	var studio=load("res://terrain/fleet/showroom.tscn").instantiate()
	root.add_child(studio)
	studio.title.visible=false
	studio.set_process(false)
	var folder=OS.get_environment("CAFE_OUT")
	var pivots=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("pivot.json")))
	var modes=OS.get_cmdline_user_args()
	for mode in modes:
		DirAccess.make_dir_recursive_absolute(folder.path_join(mode))
	var count=0
	var test_shader=Shader.new()
	var checks=0
	var leaks=0
	if modes.has("wheel-check"):
		var code_text=studio.fleet.COAT.code
		test_shader.code=code_text.replace("ROUGHNESS=finish;","ROUGHNESS=finish; if(dot(tyre_local,tyre_local)>0.00001){ALBEDO=vec3(0.); EMISSION=vec3(9.,0.,9.);}")
		assert(test_shader.code!=code_text)
	var subset=pivots.keys()
	assert(subset.size()>0)
	for k in studio.codes.size():
		var code=studio.codes[k]
		if code.begins_with("b_"):continue
		if code not in subset:continue
		studio.select(k)
		var cam=studio.camera
		for mode in modes:
			studio.car.lod_bias=.009 if mode=="far" else .12 if mode=="medium" else 1.
			if mode=="wheel-check":
				if studio.fleet.records[code].axles.is_empty():continue
				var mat=studio.car.get_active_material(0).duplicate()
				mat.shader=test_shader
				mat.set_shader_parameter("road_model",true)
				for key in ["axles","axle_count","steering_at","coachbuilt"]:
					mat.set_shader_parameter(key,studio.car.get_active_material(0).get_shader_parameter(key))
				studio.car.set_surface_override_material(0,mat)
				var p=pivots[code]
				var hits=0
				if checks==0:
					for frame in 5:await RenderingServer.frame_post_draw
					var control=root.get_texture().get_image()
					control.save_jpg(folder.path_join(mode+"/control.jpg"),.95)
				for steer in [-.19,0.,.19]:
					studio.fleet.controls(studio.car,steer*5.,steer,Vector4.ZERO,Vector2.ZERO,0.)
					for sign_x in [-1,1]:
						var x=p[0]*sign_x
						cam.fov=88.
						cam.look_at_from_position(Vector3(x,p[1]+.332,p[2]+.432),Vector3(x*1.27,p[1]-.26,p[2]-.07))
						for frame in 2:await RenderingServer.frame_post_draw
						var shot=root.get_texture().get_image()
						for iy in range(0,shot.get_height(),3):
							for ix in range(0,shot.get_width(),3):
								var c=shot.get_pixel(ix,iy)
								if c.r>.7 and c.g<.35 and c.b>.7:hits+=1
						checks+=1
						if hits>0:shot.save_jpg(folder.path_join(mode+"/"+code+".jpg"),.96)
				if hits>0:
					print("LEAK ",code," ",hits)
					leaks+=1
				continue
			studio.fleet.controls(studio.car,0.,0.,Vector4.ZERO,Vector2.ZERO,0.)
			studio.yaw=-.92 if mode=="rear" else .92
			if mode=="rear":studio.yaw+=PI
			if mode=="side":studio.yaw=PI*.5
			if mode=="front":studio.yaw=.28
			studio.pitch=.065 if mode in ["side","front"] else .26
			studio.orbit()
			var original
			if mode=="source":
				var gltf=GLTFDocument.new()
				var state=GLTFState.new()
				var path=folder.path_join("src/"+code+".glb")
				if gltf.append_from_file(path,state)!=OK:
					quit(1)
					return
				original=gltf.generate_scene(state)
				original.rotation.y=PI/2
				studio.car.hide()
				studio.add_child(original)
			if mode in ["inside","oldcab","seats","driver","left","right"]:
				var p=pivots.get(code,[0.,1.04,-.23])
				var hub=Vector3(p[0],p[1],p[2])
				cam.fov=72.
				cam.near=.014
				if mode=="seats":
					cam.look_at_from_position(hub+Vector3(-.48,.26,-.13),hub+Vector3(-.13,-.08,.66))
				else:
					cam.look_at_from_position(hub+Vector3(-.48,.26,.37),hub+Vector3(-.16,-.035,-.085))
				if mode in ["driver","left","right"]:
					var right=mode!="left"
					var x=p[0] if right else -p[0]
					var pos=Vector3(x,p[1]+.332,p[2]+.432)
					cam.fov=82.
					if mode!="driver":
						studio.fleet.controls(studio.car,1.2,.19 if right else -.19,Vector4.ZERO,Vector2.ZERO,0.)
						cam.look_at_from_position(pos,Vector3(x*1.29,p[1]-.27,p[2]-.07))
					else:
						cam.look_at_from_position(pos,pos+Vector3(-.15,-.245,-1.))
				if code=="car_xuemo":
					cam.look_at_from_position(Vector3(-.58,1.45,.46),Vector3(0.,1.,-.18))
			for frame in 4:await RenderingServer.frame_post_draw
			if root.get_texture().get_image().save_jpg(folder.path_join(mode+"/"+code+".jpg"),.96)!=OK:
				quit(1)
				return
			if original:
				original.queue_free()
				studio.car.show()
		count+=1
	print("FLEET REVIEW ",count," ",modes)
	if modes.has("wheel-check"):print("TYRES ",checks," cases ",leaks," models flagged")
	var expected=subset.size()
	quit(0 if count==expected and leaks==0 else 1)
