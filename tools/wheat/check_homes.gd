extends SceneTree

# Use the camera rig in the running village, including the usual distance streaming.
func _initialize():
	run.call_deferred()

func run():
	var folder=OS.get_environment("CAFE_OUT")
	var views=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("views.json")))
	var check=OS.get_cmdline_user_args().has("--doors")
	var issues=[]
	for slug in views:
		var path="village" if slug=="wheat" else slug
		var scene=load("res://wheat/"+path+".tscn").instantiate()
		root.add_child(scene)
		scene.preview=true
		scene.frame("Main")
		await physics_frame
		if check:
			for key in scene.info.entries:
				var door=scene.info.entries[key][0]
				var pivot=Transform3D(Basis(Vector3.UP,-door[3]),Vector3(door[0],door[1],door[2]))
				scene.cam.position=pivot*Vector3(0,1.58,-.86)
				scene.wheat_rooms.focus(scene.cam.position)
				scene.wheat_entries.focus(scene.cam.position,.5)
				await physics_frame
				if not scene.wheat_rooms.occupants.has(key):
					issues.append([slug,key,"stream"])
					continue
				var owner=scene.wheat_rooms.occupants[key]
				if owner.get_parent()!=scene.homes["2307" if key=="230701" else key]:
					issues.append([slug,key,"anchor"])
				for x in [-.28,0,.28]:
					var result=scene.get_world_3d().direct_space_state.intersect_ray(
						PhysicsRayQueryParameters3D.create(pivot*Vector3(x,1.12,.45),pivot*Vector3(x,1.12,-.73)))
					if not result.is_empty():
						issues.append([slug,key,str(result.collider.get_parent().name),pivot.inverse()*result.position,owner.position, door])
						break
			print(slug," checked ",scene.info.entries.size()," entrances")
		else:
			for shot in views[slug]:
				var view=views[slug][shot]
				scene.cam.fov=view[2]
				scene.cam.near=.045
				scene.cam.look_at_from_position(scene.vec(view[0]),scene.vec(view[1]))
				scene.wheat_rooms.focus(scene.cam.position)
				scene.wheat_entries.focus(scene.cam.position,.5)
				for i in 10:await RenderingServer.frame_post_draw
				var status=get_root().get_texture().get_image().save_jpg(folder.path_join(slug+"-"+shot+".jpg"),.96)
				if status!=OK:issues.append([slug,shot,status])
		scene.queue_free()
		await process_frame
	print("Issues ",issues)
	quit(0 if issues.is_empty() else 1)
