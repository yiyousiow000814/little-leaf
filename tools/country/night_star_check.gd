extends SceneTree
## Load the actual streamed world. No screen capture, no quality profile writes.

func _initialize():
	run.call_deferred()

func count_overlays(star):
	var overlays=0
	for ix in star.tiles:
		if not star.places.active.has(ix):continue
		for mesh in star.places.active[ix].get_children():
			if mesh is MeshInstance3D and mesh.material_overlay==star.stain:overlays+=1
	return overlays

func run():
	var trim=preload("res://terrain/night/star_trim.gd")
	var bank=FileAccess.open("res://town/star/houses02.bin",FileAccess.READ)
	var count_cut=0
	for key in trim.CASES:
		bank.seek(key)
		var channels=[]
		for j in 3:
			var count=bank.get_32()
			var buf=bank.get_buffer(bank.get_32())
			channels.append(buf.decompress(count,FileAccess.COMPRESSION_DEFLATE))
		trim.cases(key,channels)
		for j in 3:
			if channels[j].size()!=(trim.CASES[key][0]-trim.CASES[key][1])*(48 if j==2 else 36):
				print("FAIL invalid old sign trim at ",key)
				quit(1)
				return
		count_cut+=trim.CASES[key][1]
	print("Trimmed sign triangles ",count_cut)
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.sky.rate=0
	world.sky.hour=21.
	var eye=Vector3(25053,13.37,10580.4)
	world.cam.look_at_from_position(eye,Vector3(25089,15.1,10580.3))
	world.sky.advance(0.)
	world.update_lod(true)
	var places=world.get_node("places")
	var star=world.get_node("night/star")
	for i in 2500:
		world.update_lod()
		world.atmosphere(2.)
		await process_frame
		if i%15==14:places.focus(eye)
		if i>=59 and star.root and places.active.size()>=places.wanted.size():break
	world.get_node("night").set_process(false)
	if not star.root:
		print("ERROR Star street did not load")
		quit(1)
		return
	print("Star tiles ",star.tiles, " lamps ",star.lamp_data.size()," mirrors ",star.mirrors.size()," signs ",star.BLADES.size()," ",star.BOARDS.size())
	var ok=star.lamp_data.size()==60 and star.mirrors.size()==38 and star.tiles.size()==3
	for ix in star.tiles:
		if places.active.has(ix):
			var mats=[]
			for mesh in places.active[ix].get_children():
				if mesh is MeshInstance3D:mats.append(places.materials.find(mesh.material_override))
			print("Tile ",ix," materials ",mats)
	for row in star.BLADES+star.BOARDS:
		ok=ok and star.icons.has(row[5]) and (row.size()==8 or star.icons.has(row[6]))
	for x in [25085.28,25085.4,25085.52]:
		for z in [10573.90,10574.45,10575.00]:
			var altitude=world.height_at(x,z)
			print("Bowl sign ", x, " ",z," clearance ", 15.33-altitude)
			ok=ok and 15.33-altitude>=3.1
	world.sky.rain=1.
	for i in 4:
		star.quality.use_preset(star.quality.table.presets.order[i],false)
		star.tick(eye,100.+i)
		var on=0
		var shadows=0
		for l in star.lamp_data:
			if l[0].visible:on+=1
			if l[0].shadow_enabled:shadows+=1
		var count=star.stain.get_shader_parameter("count")
		print("Tier ",i," active ",on," shadows ",shadows," rain sources ",count," overlays ",count_overlays(star))
		ok=ok and on==[15,30,60,60][i] and shadows==[0,0,0,4][i] and count==[8,20,38,38][i] and count_overlays(star)>=3
	world.sky.rain=0.
	star.tick(eye,104.)
	ok=ok and star.wet>.90 and count_overlays(star)>=3
	for i in range(105,152):star.tick(eye,i)
	ok=ok and star.wet==0. and count_overlays(star)==0
	star.quality.use_preset("low",false)
	star.tick(eye,151.)
	ok=ok and count_overlays(star)>=3 and star.stain.get_shader_parameter("diffuse")
	world.sky.hour=12.
	world.sky.rain=1.
	star.tick(eye,152.)
	for l in star.lamp_data:
		ok=ok and not l[0].visible
	ok=ok and count_overlays(star)==0
	world.sky.hour=22.
	star.tick(eye,153.)
	star.tick(eye+Vector3(400,0,0),154.)
	ok=ok and not star.root and star.lamp_data.is_empty()
	print("Star verification ", "PASS" if ok else "FAIL")
	world.queue_free()
	await process_frame
	quit(0 if ok else 1)
