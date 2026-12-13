extends SceneTree
## Offline conversion of W's original car crops and the shared staff ring. No frozen world,
## prerecorded inputs or incomplete actor layers enter the live bundle.
func _initialize():
	var args := OS.get_cmdline_user_args()
	var input := FileAccess.open(args[0],FileAccess.READ)
	var bundle: Array = input.get_var(false)
	var stream = input.get_var(false) if args.size() >= 3 else null
	input.close()
	var images := {}
	var rows := []
	var keys := {}
	for car in bundle[4]:
		var key: String = car[1]
		if keys.has(key):continue
		var cell: Array = bundle[2][key]
		if not images.has(cell[0]):
			var page := Image.new()
			assert(page.load_png_from_buffer(bundle[1][cell[0]])==OK)
			images[cell[0]] = page
		var crop: Image = images[cell[0]].get_region(Rect2i(cell[1]))
		assert(crop.get_used_rect().has_area())
		preload("res://straight_alpha.gd").convert(crop)
		keys[key] = true
		rows.append([key,cell[2],bundle[5].get_scale().x,crop.save_png_to_buffer()])
	# Bake the same four original polygons in unit space. White RGB even
	# outside the silhouette prevents a second attenuation when filtering.
	const Radius = 128
	var pivot := Vector2.ONE * (Radius + 2)
	var ring := Image.create_empty(int(pivot.x)*2,int(pivot.y)*2,false,Image.FORMAT_RGBA8)
	ring.fill(Color(1,1,1,0))
	var geometry = preload("res://scripts/rendering/staff_ground_ring.gd")._geometry
	for y in ring.get_height():
		for x in ring.get_width():
			var p := (Vector2(x+.5,y+.5)-pivot)/Radius
			for arc in geometry:
				if Geometry2D.is_point_in_polygon(p,arc):
					ring.set_pixel(x,y,Color(1,1,1,.82))
					break
	assert(ring.get_used_rect().grow(2).intersection(Rect2i(Vector2i.ZERO,ring.get_size())) == ring.get_used_rect().grow(2))
	rows.append(["ring",pivot,float(Radius),ring.save_png_to_buffer()])
	# The detailed bake stores local silhouettes and world replay slots.
	# Only the former enter gameplay. Live model placement owns every slot.
	var dining := {}
	if args.size() >= 4:
		var detail = FileAccess.open(args[3],FileAccess.READ).get_var(false)
		var cache := {}
		for layer in detail[0][1]:
			var page_id: int = layer[3][0]
			if not cache.has(page_id):
				var page := Image.new()
				assert(page.load_png_from_buffer(detail[0][0][page_id])==OK)
				cache[page_id] = page
			var crop: Image = cache[page_id].get_region(Rect2i(layer[3][1]))
			preload("res://straight_alpha.gd").convert(crop)
			var key := "dining/" + str(dining.size())
			dining[layer[1]] = key
			rows.append([key,-layer[2],float(detail[2]),crop.save_png_to_buffer()])
	if args.size() == 5:
		assert(FileAccess.get_sha256(args[4])=="7c12cb2b9d2f93962222365f779d8b47ddbc0cab837f56a2c27a7a0438309ad1")
		var original = FileAccess.open(args[4],FileAccess.READ).get_var(false)
		for key in original.sprites:
			if not key.begins_with("register-") and not key.begins_with("case-") and not key.begins_with("strap-") and not key.begins_with("tablet-"):continue
			var part = original.sprites[key]
			var crop := Image.new()
			assert(crop.load_png_from_buffer(part.png)==OK)
			preload("res://straight_alpha.gd").convert(crop)
			rows.append(["rig/"+key,part.pivot,part.scale,crop.save_png_to_buffer()])
	# A white coverage mask also serves the small paw contacts and shadows.
	var dot := Image.create_empty(132,132,false,Image.FORMAT_RGBA8)
	for y in 132:
		for x in 132:
			var coverage := clampf(64.5-Vector2(x-65.5,y-65.5).length(),0,1)
			dot.set_pixel(x,y,Color(1,1,1,coverage))
	rows.append(["rig/disc",Vector2(66,66),64.0,dot.save_png_to_buffer()])
	var packed = preload("res://sprite_pages.gd").build(rows,false)
	var pages := []
	for png in packed[0]:pages.append({"png":png,"cells":{}})
	for row in packed[1]:
		pages[row[3][0]].cells[row[0] if row[0]=="ring" or row[0].begins_with("rig/") or row[0].begins_with("dining/") else "car/"+row[0]] = {"region":row[3][1],"pivot":row[1],"pixels_per_unit":row[2]}
	if args.size() >= 4:
		var detail = FileAccess.open(args[3].get_base_dir().path_join("detail.bin"),FileAccess.READ).get_var(false)
		var first := pages.size()
		for png in detail[0][0]:
			var image := Image.new()
			assert(image.load_png_from_buffer(png)==OK)
			preload("res://straight_alpha.gd").convert(image)
			pages.append({"png":image.save_png_to_buffer(),"cells":{}})
		for layer in detail[0][1]:
			var id: String = layer[1]
			var density := float(detail[2]*2)
			if id.begins_with("tree:") or id.begins_with("pocket:"):density = 7.0
			if id.begins_with("litter/"):density = preload("res://scripts/rendering/asset_frames.gd").LITTER_DENSITY
			pages[first+layer[3][0]].cells["rig/"+id] = {"region":layer[3][1],"pivot":detail[1][id],"pixels_per_unit":density}
	var output := FileAccess.open(args[1],FileAccess.WRITE)
	output.store_var({"format":1,"pages":pages,"assets":[],"dining":dining},false)
	output.close()
	print("TRAFFIC ",rows.size()," cells ",pages.size()," pages ",FileAccess.get_sha256(args[1]))
	if args.size() >= 3:
		# W uses premultiplied pages, unlike the standalone straight-alpha pack.
		ring.premultiply_alpha()
		bundle[2]["ring"] = [bundle[1].size(),Rect2(Vector2.ZERO,ring.get_size()),pivot,float(Radius)]
		bundle[1].append(ring.save_png_to_buffer())
		var world := FileAccess.open(args[2],FileAccess.WRITE)
		world.store_var(bundle,false)
		world.store_var(stream,false)
		world.close()
	quit()
