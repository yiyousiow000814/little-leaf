extends SceneTree
# 同一个镜头先拍没有空地画法的，再拍有的。参数：views.json 输出 cover文件夹 [疏密]
func _initialize():run.call_deferred()
func settle(stage):
	var d=stage.get_node("places")
	var t0=Time.get_ticks_msec();var last=t0
	for q in 6000:
		d._process(0.)
		d.lock.lock()
		var done=d.work.is_empty() and d.busy==-2147483648 and d.results.is_empty()
		d.lock.unlock()
		if done and d.uploading.is_empty():break
		OS.delay_msec(3)
	print('  手动载入 ',Time.get_ticks_msec()-t0)
	for f in 4000:
		if Time.get_ticks_msec()-last>5000:
			last=Time.get_ticks_msec();print('  等 ',f,' ',d.work.size(),' ',d.busy,' ',d.results.size(),' ',d.uploading.size())
		if last-t0>45000:break
		await process_frame
		d.lock.lock()
		var ok=d.work.is_empty() and d.busy==-2147483648 and d.results.is_empty()
		d.lock.unlock()
		if ok and f>=8 and d.uploading.is_empty():break
func snap(path):
	RenderingServer.render_loop_enabled=true
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(path,.94)
	RenderingServer.render_loop_enabled=false
func run():
	var a=OS.get_cmdline_user_args()
	RenderingServer.render_loop_enabled=false
	var rows=JSON.parse_string(FileAccess.get_file_as_string(a[0]))
	DirAccess.make_dir_recursive_absolute(a[1])
	var stage=load("res://terrain/world.tscn").instantiate()
	root.add_child(stage);stage.set_process(false)
	print("场景好了 ",Time.get_ticks_msec())
	var cam=stage.cam
	cam.fov=60;cam.near=.09;cam.far=13000
	for i in rows.size():
		var r=rows[i];var p=Vector3(r[1][0],0,r[1][2]);var t=Vector3(r[2][0],0,r[2][2])
		for k in 2:
			p.y=stage.height_at(p.x,p.z)+r[1][1];t.y=stage.height_at(t.x,t.z)+r[2][1]
			cam.look_at_from_position(p,t);stage.update_lod(true)
		stage.atmosphere(float(r[3]) if r.size()>3 else 16.)
		await settle(stage)
		if OS.has_environment("WHO"):
			var h=0
			for k in stage.get_children():
				var ms=k.find_children("*","MeshInstance3D",true,false)
				if k is MeshInstance3D:ms.append(k)
				if ms.is_empty():continue
				var m=StandardMaterial3D.new();m.albedo_color=Color.from_hsv(fmod(h*.381,1.),.9,.9);m.shading_mode=0;h+=1
				var nm=str(k.name)+" "+(str(k.get_script().resource_path) if k.get_script() else k.get_class())
				var near=0
				for q in ms:
					if q.mesh and (q.global_transform*q.get_aabb()).grow(1).has_point(Vector3(p.x,(q.global_transform*q.get_aabb()).get_center().y,p.z)):near+=1;q.material_override=m
				if near:print("谁 ",nm," ",near," ",m.albedo_color.to_html(false))
		print(r[0]," 载入 ",Time.get_ticks_msec())
		if a.size()<=4 or a[4]!="after":await snap(a[1]+"/%s_前.jpg"%r[0])
		if a.size()>2 and a[2]!="-":
			var cover=load("res://look/ground_cover.gd").new();stage.add_child(cover)
			cover.setup(stage,a[2],float(a[3]) if a.size()>3 else 1.);cover.follow(p,true)
			print(r[0]," 种好 ",Time.get_ticks_msec())
			await snap(a[1]+"/%s_后.jpg"%r[0])
			cover.free()
			for m in [stage.mats[0]]+stage.loaded.keys().map(func(q):return stage.tiles[q].material_override):m.set_shader_parameter("cover_on",false)
		print(r[0]," 拍好 ",Time.get_ticks_msec())
	quit()
