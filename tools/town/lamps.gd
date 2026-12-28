extends SceneTree
## Fixed presentation step. The normal game clock drives the lamp and hinged tin.
func _initialize():
	capture.call_deferred()

func capture():
	var scene=load("res://town/coast.tscn").instantiate()
	root.add_child(scene)
	scene.preview=true
	await process_frame
	var dest=OS.get_environment("CAFE_OUT").path_join("LampFrames")
	DirAccess.make_dir_recursive_absolute(dest)
	for i in 12:await RenderingServer.frame_post_draw
	var count=0
	for shot in [["Linen",85,.86],["Rust",78,.39],["RustLow",64,.16],["RustNight",64,.28],["TornNet",88,1.08],["Patch",88,1.18],["Cord",78,.085],["Shed",145,.378],["Weak",166,0.],["SeaLights",85,.71]]:
		scene.frame(shot[0])
		scene.preview=false
		var start=scene.cam.position
		if shot[0]=="Weak":scene.clock_time=10.
		for i in shot[1]:
			scene.cam.position=start-scene.cam.basis.z*shot[2]*smoothstep(0.,1.,float(i)/shot[1])
			await RenderingServer.frame_post_draw
			var file=dest.path_join("%04d.jpg"%count)
			if root.get_texture().get_image().save_jpg(file,.966)!=OK:
				quit(1)
				return
			count+=1
	print("REVIEW ",count)
	quit()
