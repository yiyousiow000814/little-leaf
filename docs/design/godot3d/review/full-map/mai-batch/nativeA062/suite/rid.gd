extends "v7.gd"
var tracked={}
var report={}
func inspect(mat,label):
	if not mat:return
	var textures=[]
	if mat is ShaderMaterial and mat.shader:
		for u in mat.shader.get_shader_uniform_list():
			if u.type==TYPE_OBJECT:
				textures.append(mat.get_shader_parameter(u.name))
	elif mat is BaseMaterial3D:
		textures=[mat.albedo_texture,mat.normal_texture]
	for tex in textures:
		if not tex is Texture2D:continue
		var key=tex.resource_path
		if not key.contains("maiqiu_houses/tex/"):continue
		if not tracked.has(key):tracked[key]=tex
		var exact=tex==tracked[key] and tex.get_rid()==tracked[key].get_rid()
		if not exact:print("DUPLICATE ",key," ",label)
		var k=label+" "+key+" "+str(tex.get_instance_id())+" "+str(tex.get_rid())
		report[k]=report.get(k,0)+1
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	var views=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[1]))
	views["11082"]=[7286.814,65.74,8530.527]
	views["11084"]=[7302.141,66.11,8642.405]
	views["11090"]=[7335.,65.,8550.]
	for id in ["11059","11067","11082","11084","11090"]:
		var p=views[id]
		for offset in [0,90]:
			await ready_at(Vector3(p[0],p[1],p[2]+offset))
			await create_timer(.65).timeout
			for node in world.find_children("*","MeshInstance3D",true,false):
				if not node.mesh or not node.is_visible_in_tree():continue
				var path=node.mesh.resource_path
				var tag=id+"+"+str(offset)+" "+path.get_file().split("::")[0]
				for k in node.mesh.get_surface_count():inspect(node.get_active_material(k),tag)
			print("RID ",id," ",offset," ",tracked.size()," ",report.size())
	var out=FileAccess.open(dst+"/textures.json",FileAccess.WRITE)
	out.store_string(JSON.stringify(report,"  "))
	out.close()
	walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit()
