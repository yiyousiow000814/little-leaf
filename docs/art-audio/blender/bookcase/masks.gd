extends SceneTree
func _initialize():
	for folder in ["oak","bookcase"]:
		var path="res://assets/furniture/"+folder+"/"
		for file in DirAccess.get_files_at(path):
			if not file.ends_with(".png"):continue
			var im=Image.load_from_file(path+file)
			var mask=BitMap.new()
			mask.create_from_image_alpha(im,.5)
			if ResourceSaver.save(mask,path+file.get_basename()+".res",ResourceSaver.FLAG_COMPRESS)!=OK:quit(1);return
			var rect=im.get_used_rect()
			print(file," ",rect," ",im.get_size())
	quit()
