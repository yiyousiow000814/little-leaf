extends SceneTree
# Run in the actual street. Verify the lens against both rings of the
# delivered lantern, then advance the sky and inspect the emission.
func _initialize():call_deferred("run")

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.position=Vector3(8889,61,7105)
	world.sky.rate=0.
	world.update_lod(true)
	for i in 20:await process_frame
	var street=world.find_child("FirstBlock",true,false)
	var total:=0
	var failures:=0
	for shop in street.get_children():
		if not shop.has_node("PorchGlass"):continue
		total+=1
		var id=String(shop.name).trim_prefix("shop_")
		var pane=shop.get_node("PorchGlass")
		var mesh=shop.get_node(id+"_front").mesh
		var found:={}
		# The glass sits 4 mm inside the six ribs, without a 30° twist.
		for v in pane.mesh.get_mesh_arrays()[0].slice(0,6):
			var tip=pane.transform*v
			var delta=tip-pane.position
			if absf(cos(3.*atan2(delta.z,delta.x)))>.001:failures+=1
			if absf(Vector2(delta.x,delta.z).length()-.084)>.0001:failures+=1
		for s in mesh.get_surface_count():
			for p in mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
				if absf(p.x-pane.position.x)>.104 or absf(p.z-.20)>.103:continue
				for i in 6:
					var a:=PI/6+i*PI/3
					var radial:=Vector3(cos(a),0,-sin(a))
					for tip in 2:
						var y:=2.36 if tip else 2.128
						if absf(p.y-y)>.009:continue
						var end=Vector3(pane.position.x,y,.20)+radial*(.088 if tip else .058)
						if p.distance_to(end)<.009:found[2*i+tip]=true
		if found.size()!=12:failures+=1
		print("RIBS,",id,",",found.size())
	if total!=17:failures+=1
	for time in [14.,18.8,14.]:
		world.sky.hour=time
		world.sky.advance(0.)
		var glow=world.sky.get_meta("station_panes").emission_energy_multiplier
		print("HOUR,",time,",",glow)
		if (time>18.)!=(glow>.1):failures+=1
	print("FAILURES,",failures)
	world.queue_free()
	for i in 3:await process_frame
	quit(1 if failures else 0)
