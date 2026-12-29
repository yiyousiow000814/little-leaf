extends RefCounted
## Separate, filtered grass coverage for the South Cape yards. The source
## channel is a category, so bilinear interpolation of its *number* makes
## a cut beside 7 (meadow) seven times steeper than beside 1 (mown lawn).
static func coverage(raw:PackedByteArray, width:int, origin:Vector2i)->ImageTexture:
	var scale:=width / 768
	var bounds:=Rect2i(4048,11472,384,384).intersection(Rect2i(origin,Vector2i(768,768)))
	var samples:=PackedByteArray()
	samples.resize(width*width)
	for z in range((bounds.position.y-origin.y)*scale,(bounds.end.y-origin.y)*scale):
		var begin:=z*width+(bounds.position.x-origin.x)*scale
		for idx in range(begin,begin+bounds.size.x*scale):
			var kind:=raw[idx*4]
			if kind==1 or kind==2 or kind==7:samples[idx]=255
	return ImageTexture.create_from_image(Image.create_from_data(width,width,false,Image.FORMAT_R8,samples))
