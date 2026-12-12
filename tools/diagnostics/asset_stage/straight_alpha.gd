extends RefCounted
## Capture-only experiment. The render target contains premultiplied RGB.
## Match the math used by FurnitureStaticAtlas before linear sampling.
## Never apply to opaque chunks or to a previously converted atlas.
static func convert(image:Image):
 image.convert(Image.FORMAT_RGBA8)
 var pixels=image.get_data()
 for i in range(3,pixels.size(),4):
  var alpha=int(pixels[i])
  if alpha==0 or alpha==255:continue
  var inverse=255.0/float(alpha)
  pixels[i-3]=mini(255,roundi(pixels[i-3]*inverse))
  pixels[i-2]=mini(255,roundi(pixels[i-2]*inverse))
  pixels[i-1]=mini(255,roundi(pixels[i-1]*inverse))
 image.set_data(image.get_width(),image.get_height(),false,Image.FORMAT_RGBA8,pixels)
 image.fix_alpha_edges()
