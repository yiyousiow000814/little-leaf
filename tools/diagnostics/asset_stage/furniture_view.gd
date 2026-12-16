extends RefCounted
## Event-driven adapter for committed static furniture. Callers supply the
## affected model IDs, including dependents (e.g. an occupied bench). Never
## approximate unresolved payloads or partially apply an unsupported sequence.
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const Atlas=preload("res://scripts/rendering/furniture_static_atlas.gd")
var painter
var owners={}
var changes=0
var creates=0
var drops=0

func _init(depth):
 painter=depth

func erase(id):
 if not owners.has(id):return
 for sprite in owners[id].values():
  painter.retire(sprite)
  sprite.hide()
  sprite.queue_free()
  drops+=1
 owners.erase(id)

func apply(artist,item:Dictionary)->bool:
 var atlas=Furniture.static_atlas
 if not atlas.is_ready():return false
 var kind=artist.game.model.furniture_art_kind(item.kind)
 # The floor, service stations, decorated tables and previews have extra
 # paint passes. Require an explicit adapter before admitting those items.
 if not kind in ["bookshelf","divider","bench"] or item.get("preview",false):return false
 var turn=artist._chair_rotation(item) if kind=="bench" else int(item.rot)
 var sequence=Furniture.part_sequence(kind,turn)
 if sequence.is_empty():return false
 for part in sequence:
  if not atlas.regions.has(Atlas.key(part,turn)):return false
 var offset=artist._meal_chair_offset(item)
 var x=item.x+.5+offset.x
 var z=item.z+.5+offset.y
 var anchor=Vector2(x-z,x+z)*preload("res://art_units.gd").TILE
 var parts=owners.get(item.id,{})
 for old in parts.keys():
  if old not in sequence:
   painter.retire(parts[old])
   parts[old].hide()
   parts[old].queue_free()
   parts.erase(old)
   drops+=1
 for part in sequence:
  var sprite=parts.get(part)
  if sprite==null:
   sprite=Sprite2D.new()
   sprite.centered=false
   sprite.region_enabled=true
   sprite.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
   painter.parent.add_child(sprite)
   parts[part]=sprite
   creates+=1
  var region=atlas.regions[Atlas.key(part,turn)]
  var bounds=Atlas.bounds(part)
  if sprite.texture!=atlas.texture or sprite.region_rect!=region or sprite.position!=anchor:
   sprite.texture=atlas.texture
   sprite.region_rect=region
   sprite.scale=bounds.size/region.size
   sprite.position=anchor
   sprite.offset=bounds.position/sprite.scale
   changes+=1
  var back=part=="bench_back"
  var delta=(.38 if turn in [0,3] else -.38) if back else 0.0
  painter.place(sprite,float(item.x+item.z)+1+offset.x+offset.y+delta,
   ("chair_back" if back else "item")+str(item.id))
 owners[item.id]=parts
 return true
