extends SceneTree
const Layout = preload("res://scripts/rendering/car_frames.gd")

func _initialize():
	var root := OS.get_cmdline_user_args()[0]
	var output := "res://assets/exterior/blossom/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	for paint in ["Honey","Mist","Heather","Brioche"]:
		var sheet := Image.create_empty(Layout.SIZE.x,Layout.SIZE.y,false,Image.FORMAT_RGBA8)
		for index in Layout.COUNT:
			var frame := Image.load_from_file(root.path_join(paint+str(index)+".png"))
			var cell := Layout.region(index)
			if frame==null or frame.get_size()!=cell.size or frame.get_format()!=sheet.get_format():
				printerr("Bad car frame ",paint,index)
				quit(1)
				return
			var margin := Rect2i(Vector2i.ZERO,cell.size).grow(-6)
			if not margin.encloses(frame.get_used_rect()):
				printerr("Car clips cell ",paint,index," ",frame.get_used_rect())
				quit(1)
				return
			sheet.blit_rect(frame,Rect2i(Vector2i.ZERO,cell.size),cell.position)
		if sheet.save_png(ProjectSettings.globalize_path(output+paint+".png"))!=OK:
			quit(1)
			return
	quit()
