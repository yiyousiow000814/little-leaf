extends SceneTree
const Layout = preload("res://scripts/rendering/car_frames.gd")

func _initialize():
	var root_path := OS.get_cmdline_user_args()[0]
	var output := "res://assets/exterior/blossom/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	var names := FileAccess.get_file_as_string(root_path.path_join("order.txt")).replace("\r","").split("\n",false)
	for page in Layout.Page.values():
		var turns: bool = page!=Layout.Page.ROAD
		var size := Layout.TURN_SIZE if turns else Layout.SIZE
		var sheets:Array[Image]=[]
		for name in names:
			sheets.append(Image.create_empty(size.x,size.y,false,Image.FORMAT_RGBA8))
		for index in Layout.COUNT:
			if Layout.page(index)!=page:continue
			var frame := Image.load_from_file(root_path.path_join(str(index)+".png"))
			var cell := Layout.region(index)
			var source := Layout.TURN_CROP if turns else Rect2i(Vector2i.ZERO,cell.size)
			var expected := Layout.CANVAS if turns else cell.size
			if frame==null or frame.get_size()!=expected*Vector2i(8,7) or frame.get_format()!=Image.FORMAT_RGBA8:
				printerr("Bad car frame ",index)
				quit(1)
				return
			for i in names.size():
				var origin := Vector2i(i%8,i>>3)*expected
				var rect := frame.get_region(Rect2i(origin,expected)).get_used_rect()
				if not rect.has_area() or not source.grow(-5).encloses(rect):
					printerr("Car clips cell ",names[i],index," ",rect)
					quit(1)
					return
				sheets[i].blit_rect(frame,Rect2i(origin+source.position,source.size),cell.position)
		for i in names.size():
			var file: String = output+names[i]+[".png","Turn.png","ExitTurn.png"][page]
			if sheets[i].save_png(ProjectSettings.globalize_path(file))!=OK:
				quit(1)
				return
		print("Packed ",page)
	quit()
