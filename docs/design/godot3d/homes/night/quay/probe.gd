extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	var p=w.get_node("places")
	var folder=OS.get_environment("QOUT")+"/"
	var f=FileAccess.open(folder+"scene.bin",FileAccess.WRITE)
	var meta=FileAccess.open(folder+"scene.txt",FileAccess.WRITE)
	var done={}
	for x in [23500.,23700.,23895.]:
		w.cam.position=Vector3(x,8.,13150.-(x-23600.)*.32)
		w.update_lod(true)
		for i in 170:
			await process_frame
			if i>40 and not p.waiting_at(w.cam.position):break
		for k in p.active:
			if k<0 or k in done or p.cells[k][1]==3:continue
			var box:AABB=p.cells[k][0]
			if not box.intersects(AABB(Vector3(23400,-2,12996),Vector3(580,10,240))):continue
			done[k]=true
			for m in p.active[k].get_children():
				if not m is MeshInstance3D or not m.mesh:continue
				for i in m.mesh.get_surface_count():
					var mat=m.get_active_material(i)
					var data=m.mesh.surface_get_arrays(i)
					var vs:PackedVector3Array=m.global_transform*data[Mesh.ARRAY_VERTEX]
					var idx=data[Mesh.ARRAY_INDEX]
					meta.store_line(str(k," ",p.cells[k][1]," ",p.materials.find(mat)," ",vs.size()," ",idx.size() if idx!=null else 0," ",1 if data[Mesh.ARRAY_COLOR]!=null else 0," ",mat.shader.resource_path if mat is ShaderMaterial else "-"))
					f.store_buffer(vs.to_byte_array())
					if idx!=null:f.store_buffer(idx.to_byte_array())
					if data[Mesh.ARRAY_COLOR]!=null:f.store_buffer(data[Mesh.ARRAY_COLOR].to_byte_array())
	print("cells ",done.size()," bytes ",f.get_position())
	f.close()
	meta.close()
	w.queue_free()
	for i in 5:await process_frame
	quit()
