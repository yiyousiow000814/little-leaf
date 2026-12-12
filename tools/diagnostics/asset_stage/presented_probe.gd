extends RefCounted
## Diagnostic post-draw sampling only. Reuses the game's threshold and
## bilinear tests. Never starts, certifies or completes a cleanup query.
const Pick=preload("res://scripts/rendering/cafe_character_pick_geometry.gd")
var detector=Pick.new()
var images={}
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
 if not images.has(texture) or sprite.material or sprite.flip_h or sprite.flip_v:return Pick.UNKNOWN
 return detector._texture_hit([texture,rect,region,sprite.self_modulate,false],local,1.0,images)

func covers(node,point)->bool:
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
  var at=part.get_global_transform_with_canvas()*part.get_rect().get_center()
  var point=at.floor()+Vector2(.5,.5)
  if not controller.get_viewport().get_visible_rect().has_point(point):continue
  var owner=""
  for node in ordered:
   if covers(node,point):
    owner=ids[node]
    break
  outcomes.append([id,point.x,point.y,owner])
 samples.append(outcomes)
 controller.require(unknown==0 and not outcomes.is_empty(),"Unresolved sprite sample")
 controller.report["pick_samples"]=samples
