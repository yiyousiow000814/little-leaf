extends SceneTree
## Headless integration check. Visit a real building in each place, then unload.
func _initialize():
	call_deferred("run")

func run():
	var layer = preload("res://terrain/places/main.gd").new()
	root.add_child(layer)
	var checked := 0
	var stock = preload("res://wheat/crops.gd").new()
	root.add_child(stock)
	var catalog := []
	for label in stock.ORCHARD.keys()+["bush","pine","ginkgo","palm","birch","sakura","olive","round","orange_t"]:
		catalog.append([1.,1.,1.,2.,label,1.])
	stock._grove(catalog)
	assert(stock.get_child_count()==catalog.size()*2)
	print("standalone wheat ",catalog.size()," types")
	stock.queue_free()
	var atlas := FileAccess.open(layer.ATLAS, FileAccess.READ)
	var count := 0
	var groups := {}
	var species := {}
	for cell in layer.cells:
		if cell[1]!=3:continue
		atlas.seek(cell[2])
		for kind in JSON.parse_string(layer.block(atlas).get_string_from_utf8()):
			species[kind] = true
	print("species ",species.keys())
	layer.index_maples()
	for path in layer.maple_layers:
		var fp := FileAccess.open("res://"+path,FileAccess.READ)
		for pos in layer.maple_layers[path]:
			if layer.maple_layers[path][pos] != "Timber":continue
			fp.seek(pos)
			var tips = layer.on_branches(path,pos,layer.block(fp))
			count+=tips.size()
			for tip in tips:groups[str(tip)]=true
	print("tip count ",count," unique ",groups.size())
	assert(count==848 and count==groups.size())
	var t := Node3D.new()
	var ls := {}
	for kind in species:ls[kind]=[[1.,2.,3.,2.,7.,1.]]
	layer.grove(t,ls,3.)
	layer.tree_detail(t,250.)
	t.free()
	for slug in layer.districts:
		var area = layer.districts[slug]
		var at = area[1]
		var cell = layer.cells[at]
		assert(cell[1] == 0)
		var eye = cell[0].get_center() + Vector3.UP * 15.
		var start = Time.get_ticks_msec()
		var done := false
		for tick in 900:
			if tick % 10 == 0:
				layer.focus(eye)
				if layer.active.has(at) and layer.active.size() == layer.wanted.size():
					done = true
					break
			await process_frame
		if not done or not layer.active[at].get_child_count():
			push_error("Incomplete stream " + slug)
			quit(1)
			return
		checked += 1
		print(slug, "  ", layer.active.size(), " cells in ", Time.get_ticks_msec()-start, " ms")
	layer.focus(Vector3.ZERO)
	await process_frame
	assert(checked == 57 and layer.active.is_empty() and layer.wanted.is_empty())
	print("Visited ", checked, " districts, empty-sea unload OK")
	quit()
