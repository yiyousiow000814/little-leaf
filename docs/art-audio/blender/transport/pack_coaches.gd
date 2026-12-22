extends SceneTree
const CELL=Vector2i(480,384)
func _initialize():
	var root_path=OS.get_cmdline_user_args()[0]
	for side in 2:
		var pages=[]
		for route in 4:pages.append(Image.create_empty(2880,384,false,Image.FORMAT_RGBA8))
		var bounds=Rect2i()
		for j in 90:
			for route in 4:
				var frame=Image.load_from_file(root_path.path_join("%d_%d_%d.png"%[route,side,j]))
				if frame==null or frame.get_size()!=CELL:
					printerr("Invalid coach exposure ",route," ",side," ",j)
					quit(1)
					return
				var source=Rect2i(Vector2i.ZERO,CELL)
				var region=frame.get_used_rect()
				bounds=region if not bounds.has_area() else bounds.merge(region)
				if not region.has_area() or not source.grow(-4).encloses(region):
					printerr("Clipped ",side," ",j," ",route," ",region)
					quit(1)
					return
				pages[route].blit_rect(frame,source,Vector2i(j%6,0)*CELL)
			if j%6==5:
				for route in 4:
					var name=["Coach","Woodland","Marmalade","Lagoon"][route]+["In","Out"][side]
					if pages[route].save_png(root_path.path_join(name+"%02d.png"%floori(j/6.)))!=OK:
						quit(1)
						return
		print("Bounds ",bounds)
	quit()
