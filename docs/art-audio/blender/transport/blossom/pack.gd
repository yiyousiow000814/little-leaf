extends SceneTree
const Layout = preload("res://scripts/rendering/car_frames.gd")

func _initialize():
	var root := OS.get_cmdline_user_args()[0]
	var output := "res://assets/exterior/blossom/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	var paints := OS.get_cmdline_user_args().slice(1)
	var turns_only := paints.has("--turns")
	if turns_only:paints.remove_at(paints.find("--turns"))
	if paints.is_empty():
		for path in preload("res://scripts/rendering/cafe_car_geometry.gd").FLEET.values():
			paints.append(String(path).get_file().get_basename())
	for paint in paints:
		for page in Layout.Page.values():
			var turns: bool = page!=Layout.Page.ROAD
			if turns_only and not turns:continue
			var size := Layout.TURN_SIZE if turns else Layout.SIZE
			var sheet := Image.create_empty(size.x,size.y,false,Image.FORMAT_RGBA8)
			for index in Layout.COUNT:
				if Layout.page(index)!=page:continue
				var frame := Image.load_from_file(root.path_join(paint+str(index)+".png"))
				var cell := Layout.region(index)
				var source := Layout.TURN_CROP if turns else Rect2i(Vector2i.ZERO,cell.size)
				var expected := Layout.CANVAS if turns else cell.size
				if frame==null or frame.get_size()!=expected or frame.get_format()!=sheet.get_format():
					printerr("Bad car frame ",paint,index)
					quit(1)
					return
				if frame.is_invisible() or not source.grow(-6).encloses(frame.get_used_rect()):
					printerr("Car clips cell ",paint,index," ",frame.get_used_rect())
					quit(1)
					return
				# Leave extra padding over the tallest roof. Never shift the pivot.
				var crop := source.intersection(Rect2i(Vector2i.ZERO,expected))
				sheet.blit_rect(frame,crop,cell.position+crop.position-source.position)
			var file: String = output+str(paint)+[".png","Turn.png","ExitTurn.png"][page]
			if sheet.save_png(ProjectSettings.globalize_path(file))!=OK:
				quit(1)
				return
	quit()
