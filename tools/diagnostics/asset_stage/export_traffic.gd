extends SceneTree
## Offline conversion of W's original car crops and the shared staff ring. No frozen world,
## prerecorded inputs or incomplete actor layers enter the live bundle.
func _initialize():
	var args := OS.get_cmdline_user_args()
	var input := FileAccess.open(args[0],FileAccess.READ)
	var bundle: Array = input.get_var(false)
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
	var packed = preload("res://sprite_pages.gd").build(rows,false)
	var pages := []
	for png in packed[0]:pages.append({"png":png,"cells":{}})
	for row in packed[1]:
		pages[row[3][0]].cells["ring" if row[0]=="ring" else "car/"+row[0]] = {"region":row[3][1],"pivot":row[1],"pixels_per_unit":row[2]}
	var output := FileAccess.open(args[1],FileAccess.WRITE)
	output.store_var({"format":1,"pages":pages,"assets":[]},false)
	output.close()
	print("TRAFFIC ",rows.size()," cells ",pages.size()," pages ",FileAccess.get_sha256(args[1]))
	quit()
