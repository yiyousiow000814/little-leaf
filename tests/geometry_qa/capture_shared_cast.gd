extends "res://tests/presentation/test_shared_work_stance.gd"

func run():
	var out=OS.get_environment("WALL_OUT")
	if not "saveguard" in OS.get_user_data_dir() or out.is_empty():
		quit(2)
		return
	seed(542)
	var g=fixture(true)
	var art=preload("res://scripts/rendering/asset_cafe.gd").create("7808948f6d94e98008e84e2b223dc2a54de2f754ade9670b3ac038bcd4b51164")
	g.illustration=art
	art.game=g
	root.add_child(art)
	art.set_process(false)
	preload("res://scripts/rendering/asset_terrain.gd").install(art)
	g._stove_art=preload("res://scripts/rendering/asset_stove.gd").install(art)
	art.zoom=2.1
	art.update_projection()
	art.pan_offset+=Vector2(680,530)-art.iso(4.5,4.5)
	art.update_projection()
	var samples=[]
	for i in 10:
		tick(g)
		g.animation_time+=.05
		art.update_motion(.05)
		art.queue_redraw()
		await RenderingServer.frame_post_draw
		for n in 2:
			var rig=art.cast_3d.rigs["staff_%d"%n]
			var sample={"frame":i,"role":rig.cast_role,"prop":rig.item,"arms":[]}
			for side in ["L","R"]:
				var arm=[]
				for bone in ["Upper.","Fore.","Paw."]:
					var point=rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone(bone+side)).origin
					arm.append([point.x,point.y,point.z])
				sample.arms.append(arm)
			if rig.item in ["broom","mop"]:
				sample.contact=(rig.held.transform*Vector3(0,-29,0)).y
			samples.append(sample)
		if i==9:
			root.get_texture().get_image().save_png(out.path_join("shared-%d.png"%i))
	var observations={}
	for n in 2:
		var worker_id="staff_%d"%n
		var role=g.staff_states[n].role
		var rig=art.cast_3d.rigs[worker_id]
		var shown=art._render_position(worker_id,g.staff_states[n].pos)
		var ground=art.iso(shown.x,shown.y)
		observations[role]={"tile":[shown.x,shown.y],"screen":[ground.x,ground.y],"scale":art.ui_scale*art.zoom}
		rig.view.get_texture().get_image().save_png(out.path_join(role+".png"))
		rig.actor.hide()
		rig.view.render_target_update_mode=SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out.path_join("without-"+role+".png"))
		rig.actor.show()
		rig.view.render_target_update_mode=SubViewport.UPDATE_ONCE
		await RenderingServer.frame_post_draw
	var receipt=FileAccess.open(out.path_join("shared.json"),FileAccess.WRITE)
	receipt.store_string(JSON.stringify({"samples":samples,"actors":observations,"revision":OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")}))
	receipt.close()
	print(observations)
	art.free()
	release(g)
	quit()
