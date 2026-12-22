extends SceneTree
const Layout = preload("res://scripts/rendering/car_frames.gd")

func _initialize():
	var root := OS.get_cmdline_user_args()[0]
	var output := "res://assets/exterior/blossom/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	var paints := OS.get_cmdline_user_args().slice(1)
	if paints.is_empty():
		paints = PackedStringArray(["Honey","Mist","Heather","Brioche","Cherry","Harvest","Mochi","Juniper","Buttercab","Tide","Rosemary","Petal","Lagoon","Plum","Alpine","Basil","Pearl","Dusk","Postbox","Gelato","Florist","Dairy","Timber","Toolbox","Parcel"])
	for paint in paints:
		for turns in [false,true]:
			var size := Layout.TURN_SIZE if turns else Layout.SIZE
			var sheet := Image.create_empty(size.x,size.y,false,Image.FORMAT_RGBA8)
			for index in Layout.COUNT:
				if Layout.turn(index)!=turns:continue
				var frame := Image.load_from_file(root.path_join(paint+str(index)+".png"))
				var cell := Layout.region(index)
				if frame==null or frame.get_size()!=cell.size or frame.get_format()!=sheet.get_format():
					printerr("Bad car frame ",paint,index)
					quit(1)
					return
				if not Rect2i(Vector2i.ZERO,cell.size).grow(-6).encloses(frame.get_used_rect()):
					printerr("Car clips cell ",paint,index," ",frame.get_used_rect())
					quit(1)
					return
				sheet.blit_rect(frame,Rect2i(Vector2i.ZERO,cell.size),cell.position)
			var file := output+str(paint)+("Turn.png" if turns else ".png")
			if sheet.save_png(ProjectSettings.globalize_path(file))!=OK:
				quit(1)
				return
	quit()
