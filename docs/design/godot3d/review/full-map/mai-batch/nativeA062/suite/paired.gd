extends "v7.gd"
func save(label,eye,aim,fov):
	world.cam.look_at_from_position(eye,aim)
	world.cam.fov=fov
	world.update_lod(true)
	world.atmosphere(0.)
	await create_timer(.85).timeout
	await RenderingServer.frame_post_draw
	var code=root.get_texture().get_image().save_jpg(dst+"/"+label+".jpg",.95)
	print("FRAME ",label," ",eye," ",code)

func bay(label,p):
	if not await ready_at(p):return
	var group=world.get_node("places").villages.live.get("wheat/village.bin")
	var count=0
	var nearest=INF
	if is_instance_valid(group):
		for car in group.get_children():
			if car.get("registration")==null:continue
			nearest=minf(nearest,car.global_position.slide(Vector3.UP).distance_to(p.slide(Vector3.UP)))
			count+=1
	var hits=0
	for x in [-.55,0.,.55]:
		for z in [-.55,0.,.55]:
			var pos=p+Vector3(x,0,z)
			var ray=PhysicsRayQueryParameters3D.create(pos+Vector3.UP*3.5,pos-Vector3.UP*2.,16)
			var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
			if h:hits+=1
	print("BAY ",label," ",p," roots ",count," nearest ",nearest," rays ",hits)
	await save(label,p+Vector3(.45,9.,1.35),p,59.)

func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=16.
	world.sky.rate=0.
	walk=world.walk
	var eye=Vector3(7478.72,72.53,8457.60)
	await ready_at(eye-Vector3.UP*1.51)
	await save("11096",eye,Vector3(7474.28,72.1,8453.27),65.)
	var pt=Vector3(7466.4,69.57,8489.48)
	await ready_at(pt)
	await save("street6",pt+Vector3(-3.5,2.9,-1.1),pt,64.)
	for h in [14.,20.]:
		world.sky.hour=h
		world.sky.rain=1.
		world.sky.target_rain=1.
		var at=Vector3(7384.66,69.81,8587.33)
		await ready_at(at)
		await save("rain"+str(int(h)),at+Vector3(0,5,10),at,64.)
	world.sky.hour=14.
	world.sky.rain=0.
	world.sky.target_rain=0.
	var v=world.get_node("places").villages
	var rows=v.props["wheat/village.bin"].cars
	for i in [10,16,18,21,22,24,25,26,29,30,32,33,34,35,36,37,38,39,40,41,42,11,43]:
		var row=rows[i]
		await bay("r"+str(i),Vector3(row[1],row[2]-.003,row[3]))
	await bay("static914",Vector3(7370.06,69.076,8597.79))
	var sites={"2": [7495.18, 72.124, 8529.23], "4": [7369.41, 69.076, 8597.15], "8": [7456.58, 70.891, 8573.69], "9": [7450.99, 70.478, 8576.21], "10": [7415.08, 70.493, 8593.42], "11": [7397.33, 70.1, 8605.35], "28": [7445.3, 71.316, 8473.78], "29": [7274.77, 62.54, 8595.45], "30": [7267.91, 61.74, 8579.61], "31": [7266.04, 61.843, 8566.43], "36": [7508.44, 68.661, 8445.68], "38": [7557.34, 66.86, 8431.07], "43": [7214.27, 62.083, 8524.56], "45": [7473.26, 76.24, 8659.59], "51": [7355.72, 68.323, 8452.73], "54": [7457.06, 76.213, 8659.88]}
	for id in sites:
		var a=sites[id]
		await bay("site"+id,Vector3(a[0],a[1],a[2]))
	if dst.get_file()=="after":
		check_textures()
	walk.leave()
	world.queue_free()
	for i in 5:await process_frame
	quit()

var observed={}
func check_textures():
	var index=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir()+"/sources.json"))
	for file in index:
		var packed=load(file)
		if not packed is PackedScene:
			print("PACK_MISSING ",file)
			continue
		var obj=packed.instantiate()
		var nodes=obj.find_children("*","MeshInstance3D",true,false)
		if obj is MeshInstance3D:nodes.append(obj)
		var seen={}
		for node in nodes:
			if not node.mesh:continue
			for i in node.mesh.get_surface_count():
				var m=node.get_active_material(i)
				if m is BaseMaterial3D:
					for tex in [m.albedo_texture,m.normal_texture]:
						if not tex is Texture2D:continue
						var path=tex.resource_path
						if not path.begins_with("res://maiqiu_houses/tex/"):continue
						if not observed.has(path):observed[path]=tex
						if observed[path]!=tex or observed[path].get_rid()!=tex.get_rid():print("RID_MISMATCH ",file," ",path)
						seen[path.get_file()]=str(tex.get_rid())
		var missed=[]
		for uri in index[file]:
			if not seen.has(uri):missed.append(uri)
		print("PACK ",file," ",seen," unused ",missed)
		obj.free()
	print("SHARED ",observed.size())
