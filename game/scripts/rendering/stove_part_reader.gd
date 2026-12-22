extends RefCounted
## CPU-only source transform shared by immediate and background loading.
## Texture creation, geometry binding and scene mutation remain on their owner.
static func next(file:FileAccess) -> Array:
	var key=file.get_buffer(16).get_string_from_ascii()
	var x=file.get_32()
	var y=file.get_32()
	var bounds=Rect2(Vector2i(x,y),Vector2i(file.get_32(),file.get_32()))
	var image=Image.new()
	if image.load_png_from_buffer(file.get_buffer(file.get_32()))!=OK:return []
	var used=image.get_used_rect().grow(2).intersection(Rect2i(Vector2i.ZERO,image.get_size()))
	if used.has_area():
		var unit=bounds.size/Vector2(image.get_size())
		bounds=Rect2(bounds.position+Vector2(used.position)*unit,Vector2(used.size)*unit)
		image=image.get_region(used)
	else:
		image=Image.create(1,1,false,Image.FORMAT_RGBA8)
	image.fix_alpha_edges()
	image.generate_mipmaps()
	return [key,bounds,image]
