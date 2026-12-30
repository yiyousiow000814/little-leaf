extends SceneTree
## Headless check, project root: godot --headless --path game --script ../tools/country/lamp_meshes_check.gd

class Street:
	extends Node3D
	var lens_mat := ShaderMaterial.new()

func _initialize():
	test.call_deferred()

func test():
	var road := Street.new()
	root.add_child(road)
	var datafile := "res://terrain/places/world_lamps.json"
	if not OS.get_cmdline_user_args().is_empty():datafile=OS.get_cmdline_user_args()[0]
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(datafile))
	var missing := {}
	for id in data.get("missing",[]):missing[int(id)]=true
	var skipped := {}
	for id in data.get("skip",[]):skipped[int(id)]=true
	for id in skipped:missing.erase(id)
	for k in ["new","old"]:data[k]=data[k].filter(func(r):return not skipped.has(int(r[10])))
	var m := preload("res://terrain/places/lamp_meshes.gd").new()
	m.build(road,data)
	var wall: Dictionary = data.get("wall",{})
	var mounted := 0
	var expected := missing.duplicate()
	var lowest := INF
	for r in data["new"]:expected[int(r[10])]=true
	for r in data["old"]:
		if wall.has(str(int(r[10]))):expected[int(r[10])]=true
	var legacy := 0
	var poles := 0
	var glass := 0
	var collision := 0
	var tris := 0
	var station := 0
	# Same extent as the original station street survey, both segments.
	var plans=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	var fronts:=Rect2()
	var first:=true
	for shop in plans["房子"]:
		var point:=Vector2(shop["门面正中"][0],shop["门面正中"][1])
		fronts=Rect2(point,Vector2.ZERO) if first else fronts.expand(point)
		first=false
	var station_area:=fronts.grow(10.)
	var error := 0.
	var variants := {}
	var ids := {}
	for key in m.cells:
		m.create(key)
		var c: Node3D = m.live[key]
		for rec in m.cells[key]:
			var r: Array = rec[0]
			var id := int(r[10])
			assert(not ids.has(id))
			ids[id]=true
			if not rec[2]:
				legacy+=1
				if r[6]=="leaf" and station_area.has_point(Vector2(r[0],r[2])):station+=1
				continue
			variants[rec[1]]=variants.get(rec[1],0)+1
			var offset: Vector3
			match rec[1]:
				"leaf":offset.y=3.682
				"village":offset.y=3.4395
				"island":offset.y=3.01
				"coast":offset.y=3.526
				"oasis":offset.y=3.536
				"bank":offset.y=1.995
				"pendant":offset=Vector3(.177,1.807,0)
				"glowlamp/云端城市":offset.y=2.875
				"gaslamp/旧城区","gaslamp/雪山村庄":offset.y=2.9
				_:offset.y=3.415
			var mesh: Mesh = m.templates[rec[1]][0]
			var lens: Mesh = m.templates[rec[1]][1]
			var frame := mesh.get_aabb()
			var pane := lens.get_aabb()
			var actual:=Vector3(r[7]-r[0],r[8]-r[1],r[9]-r[2])
			var angle:=float(r[4])
			if wall.has(str(id)):
				mounted+=1
				var base: Array=wall[str(id)]
				offset=Vector3(float(base[5])/float(r[5]) if base.size()==6 else .5,0.,0.)
				actual=Vector3(r[7]-base[0],r[8]-base[1],r[9]-base[2])
				angle=float(base[3])
				var clearance:=float(base[1]-r[1])+minf(frame.position.y,pane.position.y)*float(r[5])
				lowest=minf(clearance,lowest)
				assert(clearance>=2.4, "Too low #%s" % id)
				assert(frame.position.x<0 and frame.end.x>offset.x)
				if base.size()==6:assert(absf(clearance-(base[4]-r[1]-.066*r[5]))<.002)
			else:
				assert(frame.position.y<0 and frame.end.y>offset.y)
			assert(frame.intersects(AABB(pane.position+offset,pane.size)))
			var delta:=actual.distance_to(offset.rotated(Vector3.UP,-angle)*float(r[5]))
			error=maxf(error,delta)
			if delta>.002:
				push_error(str("Lamp anchor mismatch #",id," ",rec[1]," ",delta," ",r))
				quit(1)
				return
		for f in c.get_children():
			if f is StaticBody3D:
				collision+=f.get_child_count()
				assert(f.collision_layer==16)
			if not f is MultiMeshInstance3D:continue
			assert(f.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
			var mm: MultiMesh=f.multimesh
			if mm.use_custom_data:glass+=mm.instance_count
			else:poles+=mm.instance_count
			tris+=mm.mesh.surface_get_array_len(0)*mm.instance_count/3
		c.free()
	m.live.clear()
	assert(poles==collision+mounted and poles==expected.size())
	assert(glass==legacy+poles)
	assert(station==10)
	print("cells=",m.cells.size()," new=",data["new"].size()," missing=",missing.size()," oldGlass=",legacy," poles=",poles-mounted," mounted=",mounted," min_clearance=",lowest," lenses=",glass," collision=",collision," tris=",tris," max_error_m=",error," station=",station)
	print(variants)
	for pos in [Vector3(8865,60,7100),Vector3(24166.8,19.,7055.1),Vector3(25016.8,14.,10582.7),Vector3.ZERO]:
		m.tick(pos)
		await process_frame
		var batches:=0
		var visible:=0
		var resident:=0
		for cluster in m.live.values():
			for node in cluster.get_children():
				if not node is MultiMeshInstance3D:continue
				var buffer: MultiMesh=node.multimesh
				batches+=1
				if buffer.use_custom_data:visible+=buffer.instance_count
				resident+=buffer.mesh.surface_get_array_len(0)*buffer.instance_count/3
		print("stream ",pos," cells=",m.live.size()," batches=",batches," lenses=",visible," tris=",resident)
		assert(m.live.size()==road.get_child_count())
	road.free()
	quit()
