extends RefCounted
## Offline shelf packing with independent edge texels. Entries are
## [world origin, size, png with two neighboring texels] or cropped layers.
const LIMIT=2048
const PAD=2

# The same road edge drawn in two local viewports can round a coverage
# value differently. A core owns its world texels. Copy them into every
# neighboring filter apron before packing, including diagonal neighbors.
static func reconcile(tiles,sequence):
 var cores=[]
 for tile in tiles:cores.append(Rect2i(Vector2i(tile[0]),tile[1]))
 for i in cores.size():
  var padded=cores[i].grow(PAD)
  var destination=sequence[i][1]
  if destination.get_size()!=padded.size:return false
  for j in cores.size():
   if i==j or not padded.intersects(cores[j]):continue
   if cores[i].intersects(cores[j]):return false
   var overlap=padded.intersection(cores[j])
   var source=Rect2i(overlap.position-cores[j].grow(PAD).position,overlap.size)
   destination.blit_rect(sequence[j][1],source,overlap.position-padded.position)
 return true

static func build(rows:Array,terrain:bool,limit:int=LIMIT):
 if limit not in [2048,4096]:return []
 var pages=[]
 var regions={}
 var sequence=[]
 for i in rows.size():
  var image=Image.new()
  var code=image.load_png_from_buffer(rows[i][2 if terrain else 3])
  if code!=OK:return []
  sequence.append([i,image])
 if terrain and not reconcile(rows,sequence):return []
 sequence.sort_custom(func(a,b):
  var h=a[1].get_height()-b[1].get_height()
  return h>0 if h!=0 else a[0]<b[0])
 var page=Image.create_empty(limit,limit,false,Image.FORMAT_RGBA8)
 var x=0
 var y=0
 var height=0
 var width=0
 for entry in sequence:
  var im:Image=entry[1]
  im.convert(Image.FORMAT_RGBA8)
  var margin=0 if terrain else PAD
  var size=im.get_size()+Vector2i.ONE*margin*2
  if maxi(size.x,size.y)>limit:return []
  if x+size.x>limit:
   y+=height
   x=0
   height=0
  if y+size.y>limit:
   pages.append(page.get_region(Rect2i(0,0,width,y+height)).save_png_to_buffer())
   # Godot Color.TRANSPARENT is transparent white. Premultiplied
   # filter margins must have zero RGB even when the page is reused.
   page.fill(Color(0,0,0,0))
   x=0
   y=0
   height=0
   width=0
  page.blit_rect(im,Rect2i(Vector2i.ZERO,im.get_size()),Vector2i(x+margin,y+margin))
  regions[entry[0]]=[pages.size(),Rect2(Vector2(x+PAD,y+PAD),Vector2(size)-Vector2.ONE*PAD*2)]
  x+=size.x
  width=maxi(width,x)
  height=maxi(height,size.y)
 if width:pages.append(page.get_region(Rect2i(0,0,width,y+height)).save_png_to_buffer())
 var out=[]
 for i in rows.size():
  var row=rows[i]
  out.append([row[0],regions[i]] if terrain else [row[0],row[1],row[2],regions[i]])
 return [pages,out]

# Pack independent exporter layers without combining their poses or tints.
static func pack_layers(bundle:Dictionary) -> bool:
 var rows=[]
 for key in bundle.sprites:
  var source=bundle.sprites[key]
  if source.scale<=0 or not source.pivot.is_finite():return false
  rows.append([key,source.pivot,source.scale,source.png])
 var packed=build(rows,false)
 if packed.is_empty():return false
 for row in packed[1]:
  if row[3][1].size!=Vector2(bundle.sprites[row[0]].size):return false
 bundle.sprite_pages=packed[0]
 for row in packed[1]:
  var source=bundle.sprites[row[0]]
  source.page=row[3][0]
  source.region=row[3][1]
  source.erase("png")
 return true
