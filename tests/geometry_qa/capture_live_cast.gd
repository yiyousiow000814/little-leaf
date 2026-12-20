extends SceneTree
## Native orthographic evidence using the same models, FK, camera, lighting and
## depth buffer as the cafe. No sprite bounds or reference silhouettes.
const Cast = preload("res://scripts/rendering/live_cast.gd")
const JOINTS = ["Head", "Body", "Upper.L", "Fore.L", "Paw.L", "Upper.R", "Fore.R", "Paw.R", "Foot.L", "Foot.R"]
var fault = OS.get_environment("CAST_FAULT")
var output = OS.get_environment("WALL_OUT")

func _initialize():
	run.call_deferred()

func capture(rig, name):
	rig.view.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	var image = rig.view.get_texture().get_image()
	return image.save_png(output.path_join(name+".png")) == OK

func run():
	var revision = OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length()!=40 or not revision.is_valid_hex_number(false) or output.is_empty() or DisplayServer.get_name()=="headless" or not "saveguard" in OS.get_user_data_dir():
		quit(2)
		return
	var cast = Cast.new()
	var rows = {}
	for role in ["chef","waiter","cleaner"]:
		var rig = cast.acquire(root,0,role)
		var skeleton = rig.skeleton
		var camera = rig.view.get_camera_3d()
		if not rig.face.visible or camera.projection!=Camera3D.PROJECTION_ORTHOGONAL:
			quit(3)
			return
		if fault=="camera":
			camera.size += 4.0
		for turn in 8:
			var label = role+"-"+str(turn)
			var yaw = PI/4.0*turn
			rig.apply("idle0",cast._sample("idle0",0)[1],yaw,1.0+turn,0.0,false,0.0,[])
			if not await capture(rig,label):
				quit(4)
				return
			var points = {}
			for joint in JOINTS:
				var idx = skeleton.find_bone(joint)
				if idx<0:
					quit(5)
					return
				var world = skeleton.to_global(skeleton.get_bone_global_pose(idx).origin)
				var pixel = camera.unproject_position(world)
				points[joint] = [pixel.x,pixel.y,world.x,world.y,world.z]
			rows[label] = {"points":points,"yaw":rig.actor.rotation.y,"model":rig.pool_key}
			# Leave lighting and pose untouched. A rear-facing blink should
			# contribute no visible pixels through the skull.
			rig.face.set_blend_shape_value(0,0.0 if fault=="blink" else 1.0)
			if not await capture(rig,label+"-blink"):
				quit(6)
				return
			rig.face.set_blend_shape_value(0,0.0)
		rig.view.queue_free()
		await process_frame
	var file = FileAccess.open(output.path_join("actors.json"),FileAccess.WRITE)
	file.store_string(JSON.stringify({"revision":revision,"rows":rows}))
	file.close()
	print("CAST_3D ",rows.size())
	quit()
