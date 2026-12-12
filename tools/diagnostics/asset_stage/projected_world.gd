extends RefCounted
## The extent is explicit. Never stretch an edge to cover a missing neighbor.
## World coordinates are isometric artwork units at unit camera scale.
const SIZE=512
var root:Node2D
var to_world:Transform2D
var from_capture:Transform2D
var captured:Rect2
var changes=0
var outside=0
var chunks=0
var peak_exterior=0

static func split(image:Image,layers:Array):
 var bounds=Rect2i(Vector2i.ZERO,image.get_size())
 for y in range(0,bounds.size.y,SIZE):
  for x in range(0,bounds.size.x,SIZE):
   var core=Rect2i(x,y,SIZE,SIZE).intersection(bounds)
   var outer=core.grow(2).intersection(bounds)
   var inset=Rect2(core.position-outer.position,core.size)
   layers.append([-999,"chunk/%04d/%04d"%[y,x],core.position,
    image.get_region(outer).save_png_to_buffer(),inset])

static func projection(art)->Transform2D:
 return Transform2D(0,Vector2.ONE*(art.tile.x/preload("res://art_units.gd").TILE.x),0,art.origin)

func _init(parent,reference:Transform2D,extent):
 root=parent
 from_capture=reference.affine_inverse()
 captured=from_capture*Rect2(Vector2.ZERO,extent)

func project(art):
 var current=projection(art)
 if root.transform!=current:
  root.transform=current
  changes+=1
 to_world=current.affine_inverse()
 if not captured.grow(.01).encloses(to_world*art.get_viewport_rect()):outside+=1

func install(sprite:Sprite2D,layer):
 sprite.transform=from_capture*Transform2D(0,Vector2(layer[2]))
 if layer.size()>4:
  sprite.region_enabled=true
  sprite.region_rect=layer[4]
  sprite.region_filter_clip_enabled=false
  chunks+=1

func stats():
 return {"camera_changes":changes,"uncovered":outside,"chunks":chunks,"peak_exterior":peak_exterior}
