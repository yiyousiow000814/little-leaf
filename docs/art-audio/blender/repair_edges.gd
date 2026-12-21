extends SceneTree
## Offline finishing pass for the Blender exports. Write into an empty staging
## folder, then verify and pin the Daybook pack digest before shipping it.
func _initialize():
	var output=OS.get_environment("LL_EDGE_OUTPUT")
	if output.is_empty():
		quit(2)
		return
	var root_path=ProjectSettings.globalize_path("res://assets/furniture/")
	var bundle=bytes_to_var(FileAccess.get_file_as_bytes(root_path+"daybook.frames"))
	for page in bundle.pages:
		var im=Image.new()
		if im.load_png_from_buffer(page.png)!=OK:
			quit(1)
			return
		im.fix_alpha_edges()
		page.png=im.save_png_to_buffer()

	# The foreground was rendered without the counter, exposing dark underside
	# pixels. Match its colour to the assembled pass, keeping the grip mask.
	var body=Image.load_from_file(root_path+"kitchen/Water1body.png")
	var front=Image.load_from_file(root_path+"kitchen/Water1front.png")
	if body==null or front==null:
		quit(1)
		return
	var bounds=Rect2i(Vector2i.ZERO,body.get_size())
	var offsets=load("res://scripts/rendering/kitchen_hd.gd").OFFSETS
	var delta=Vector2i(offsets.Water1front-offsets.Water1body)
	for y in front.get_height():
		for x in front.get_width():
			var target=Vector2i(x,y)
			var pixel=front.get_pixelv(target)
			if pixel.a==0 or not bounds.has_point(target+delta):continue
			var assembled=body.get_pixelv(target+delta)
			if assembled.a==1:
				assembled.a=pixel.a
				front.set_pixelv(target,assembled)
	front.fix_alpha_edges()
	if front.save_png(output.path_join("Water1front.png"))!=OK:
		quit(1)
		return
	var file=FileAccess.open(output.path_join("daybook.frames"),FileAccess.WRITE)
	if file==null:
		quit(1)
		return
	file.store_buffer(var_to_bytes(bundle))
	file.close()
	quit()
