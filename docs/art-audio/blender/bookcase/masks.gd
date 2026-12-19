extends SceneTree
func _initialize():
	for i in 4:
		var key="res://assets/furniture/bookcase/Shelf%d"%i
		var im=Image.load_from_file(key+".png")
		var mask=BitMap.new()
		mask.create_from_image_alpha(im,.5)
		if ResourceSaver.save(mask,key+".res",ResourceSaver.FLAG_COMPRESS)!=OK:quit(1);return
		print(i," ",im.get_used_rect())
	quit()
