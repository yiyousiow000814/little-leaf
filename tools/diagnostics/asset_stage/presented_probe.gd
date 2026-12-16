extends RefCounted
## Diagnostic post-draw sampling only. Reuses the game's threshold and
## bilinear tests. Never starts, certifies or completes a cleanup query.
const Pick=preload("res://scripts/rendering/cafe_character_pick_geometry.gd")
var detector=Pick.new()
var images={}
var premultiplied:CanvasItemMaterial
var unknown=0
var samples=[]
var ids={}

func sprite_hit(sprite:Sprite2D,point:Vector2)->int:
 if not sprite.is_visible_in_tree() or not sprite.texture:return Pick.CLEAR
 var transform=sprite.get_global_transform_with_canvas()
 if is_zero_approx(transform.determinant()):return Pick.UNKNOWN
 var local=transform.affine_inverse()*point
 var rect=sprite.get_rect()
 if not rect.has_point(local):return Pick.CLEAR
 var texture=sprite.texture
 var region=Rect2(Vector2.ZERO,texture.get_size())
 if texture is AtlasTexture:
  region=texture.region
  texture=texture.atlas
 elif sprite.region_enabled:region=sprite.region_rect
 if not images.has(texture) or sprite.flip_h or sprite.flip_v:return Pick.UNKNOWN
 # The terrain material changes RGB blend factors only. No shader,
 # opacity or sampling changes. All other material paths remain unknown.
 if sprite.material!=null:
  if sprite.material!=premultiplied or premultiplied.blend_mode!=CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA:return Pick.UNKNOWN
 return detector._texture_hit([texture,rect,region,sprite.self_modulate,false],local,1.0,images)

func covers(node,point)->bool:
 if node is NinePatchRect:
  if not node.is_visible_in_tree() or not node.texture:return false
  var local=node.get_global_transform_with_canvas().affine_inverse()*point
  if not Rect2(Vector2.ZERO,node.size).has_point(local):return false
  if node.material!=premultiplied or not images.has(node.texture):
   unknown+=1
   return false
  var dst=Rect2(Vector2.ZERO,node.region_rect.size)
  var hit=detector._texture_hit([node.texture,dst,node.region_rect,node.self_modulate,false],node.source_pixel(local),1.0,images)
  if hit==Pick.UNKNOWN:unknown+=1
  return hit!=Pick.CLEAR
 if node is Sprite2D:
  var hit=sprite_hit(node,point)
  if hit==Pick.UNKNOWN:unknown+=1
  return hit!=Pick.CLEAR
 for index in range(node.get_child_count()-1,-1,-1):
  if covers(node.get_child(index),point):return true
 return false

func check(controller):
 # Only the completed stage, before the next process tick. Compare depth
 # paths externally by stable labels rather than transient instance IDs.
 var ordered=[]
 for row in controller.order:
  ids[row[2]]=row[1]
 for id in controller.roster:
  var rig=controller.roster[id]
  ids[rig[0]]=id
  ids[rig[17]]=id+"/ring"
 for node in controller.stage.get_children():
  if node.is_visible_in_tree():ordered.append(node)
 if controller.full_sort:ordered.sort_custom(func(a,b):return a.z_index<b.z_index)
 ordered.reverse()
 var outcomes=[]
 for id in controller.roster:
  var rig=controller.roster[id]
  var part=rig[10] if id.ends_with(":reach") else rig[13]
  if not part.is_visible_in_tree():continue
  var center=part.size*.5 if part is NinePatchRect else part.get_rect().get_center()
  var at=part.get_global_transform_with_canvas()*center
  var point=at.floor()+Vector2(.5,.5)
  if not controller.get_viewport().get_visible_rect().has_point(point):continue
  var owner=""
  for node in ordered:
   if covers(node,point):
    owner=ids[node]
    break
  outcomes.append([id,point.x,point.y,owner])
 samples.append(outcomes)
 if outcomes.is_empty():
  # No actor hit claim on a blank pan. Still test an actual stage pixel.
  var point=controller.get_viewport().get_visible_rect().get_center()+Vector2(.5,.5)
  var owner=""
  for node in ordered:
   if covers(node,point):
    owner=ids[node]
    break
  var terrain=controller.terrain
  if terrain and owner=="":
   if covers(terrain.root,point):owner="terrain"
   elif terrain.backdrop.is_visible_in_tree() and terrain.backdrop.get_global_rect().has_point(point):owner="grass"
  if not controller.report.has("empty_pan"):controller.report["empty_pan"]=[]
  controller.report.empty_pan.append([controller.tick,owner,controller.roster.size()])
  controller.require(controller.wide and owner!="","No coverage at center of empty pan")
 controller.require(unknown==0,"Unresolved sprite sample")
 controller.report["pick_samples"]=samples
