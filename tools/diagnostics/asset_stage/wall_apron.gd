extends RefCounted
## Diagnostic loader for existing bakes. Test whether filtering independently
## cropped wall slices creates a partial-coverage valley along a solid face.
## Never extrapolate a color into empty space, an opening or translucent art.
## Keep original ordering, texture pages and ties. Only the back slice gains
## one sample under an opaque texel of a later wall of the same flat color.
static func prepare(controller,bundle):
 var images={}
 var walls=[]
 var occupied={}
 var patched=0
 var positions=[]
 for layer in bundle[0]:
  if not layer[1].begins_with("built_wall"):continue
  var page=layer[3][0]
  var rect=Rect2i(layer[3][1])
  if not images.has(page):
   var im=Image.new()
   if not controller.require(im.load_png_from_buffer(bundle[7][page])==OK,"Wall page decode"):return
   images[page]=im
  walls.append([layer,images[page],rect,Vector2i(layer[2])])
 # Process front first to identify the exact covered neighbor.
 walls.reverse()
 for entry in walls:
  var layer=entry[0]
  var image:Image=entry[1]
  var rect:Rect2i=entry[2]
  var origin:Vector2i=entry[3]
  var samples=[]
  var original={}
  for y in rect.size.y:
   var last=null
   for x in range(-1,rect.size.x):
    var pixel=Vector2i(x,y)
    var a=image.get_pixelv(rect.position+pixel)
    var b=image.get_pixelv(rect.position+pixel+Vector2i.RIGHT)
    if a.a==1.0:last=[origin+pixel,a]
    if a.a==b.a or minf(a.a,b.a)!=0 or maxf(a.a,b.a)!=1:continue
    var empty=pixel if a.a==0 else pixel+Vector2i.RIGHT
    var ink=b if a.a==0 else a
    if occupied.get(origin+empty)==ink:samples.append([rect.position+empty,ink,origin+empty])
   # A wall can contain disconnected spans. Register all genuine opaque
   # pixels, never previously synthesized padding.
   if last!=null:
    for x in rect.size.x:
     var pixel=Vector2i(x,y)
     var color=image.get_pixelv(rect.position+pixel)
     if color.a==1 and not occupied.has(origin+pixel):original[origin+pixel]=color
  occupied.merge(original)
  if samples.is_empty():continue
  for sample in samples:
   image.set_pixelv(sample[0],sample[1])
   patched+=1
   if positions.size()<128:positions.append([sample[2].x,sample[2].y])
  layer[2]=origin-Vector2i.ONE
  layer[3][1]=Rect2(rect.grow(1))
 for page in images:bundle[7][page]=images[page].save_png_to_buffer()
 controller.report["wall_apron"]=[walls.size(),patched,positions]
