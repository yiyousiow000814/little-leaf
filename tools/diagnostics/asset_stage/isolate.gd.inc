extends RefCounted
# Used only by the disposable fixed-step fixture. Marshal before the first
# interval. No filesystem access, decoding or copying actors during replay.
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const EDGE=128
const SIDE=16
const PER_PAGE=SIDE*SIDE
const PIVOT=Vector2(64,91)
var mode=OS.get_environment("LEAF_ARM")
var path=OS.get_environment("LEAF_TAPE")
var frames=[]
var pages=[]
var cells=[]
var commands=[]
var revisions={}
var index=-1
var swaps=0
var visible=0
var draws=0
var ambient=0
var bodies=0
var overlays=0
var changes=0
var last={}
var order_changes=0
var live=0
var motion=0
var timing=false
var premult=CanvasItemMaterial.new()

func load_run(game):
 if mode in ["record","complete","simulation"]:return
 var file=FileAccess.open(path,FileAccess.READ)
 frames=file.get_var(false)
 assert(frames.size()==150)
 for state in frames:
  for i in state[0].size():state[0][i].node=game.staff_states[i].node
  for guest in state[1]:state[2][guest.id].guest=guest
 if mode not in ["sprites","backdrop"]:return
 premult.blend_mode=CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
 var count=file.get_32()
 while cells.size()<count:
  var side=EDGE*SIDE
  var image=Image.create_from_data(side,side,false,Image.FORMAT_RGBA8,file.get_buffer(side*side*4))
  var texture=ImageTexture.create_from_image(image)
  pages.append(texture)
  for i in mini(PER_PAGE,count-cells.size()):
   var cell=Frames.Cell.new()
   cell.texture=texture
   cell.region=Rect2(origin(i),Vector2(EDGE,EDGE))
   cell.bounds=Rect2(-PIVOT,cell.region.size)
   cells.append(cell)

func origin(i:int)->Vector2:
 return Vector2(i%SIDE,floori(i/float(SIDE)))*EDGE

func advance(game)->bool:
 if not timing:return false
 index+=1
 if mode in ["complete","record","simulation"]:
  live+=1
  return false
 if mode!="static":
  var row=frames[index]
  game.staff_states=row[0]
  game.model.customers=row[1]
  game.service_guests=row[2]
  game.animation_time=row[3]
  game.floor_tasks.messes=row[4]
  game.dishwashing.dishes=row[5]
  swaps+=1
 return true

func actors()->bool:
 return not timing or mode in ["record","complete","presentation"]

func present(art):
 for part in frames[index][6]:
  var key=part[0]
  if key[0]=="ambient":ambient+=1
  elif mode=="backdrop":continue
  var order=part[1]
  art.canvas_stream.cursor=order
  art._present_layer(key,cells[part[2]],part[3])
  if not last.has(key):art.residents[key].appearance[2].material=premult
  draws+=1
  if art.residents[key].visible:visible+=1
  if key[0]=="ambient":continue
  if key[2]:overlays+=1
  else:bodies+=1
  if last.has(key):
   var prev=last[key]
   if prev[3]!=part[3]:changes+=1
   if prev[1]!=order:order_changes+=1
  last[key]=part

func collect(node,xf:Transform2D,batch:Array):
 if node.has_meta(&"atlas_prefix"):
  var prefix=node.get_meta(&"atlas_prefix")
  if prefix[0]==node.draw_count:
   for part in prefix[1]:
    batch.append([xf*part[0],part[1],&"draw_texture_rect_region"])
 for child in node.get_children():
  if not child.visible:continue
  var local=xf*child.transform
  if child.get("draw_method")!=null:
   assert(child.draw_method in [&"draw_texture_rect_region",&"draw_line",&"draw_polygon",&"draw_polyline",&"draw_circle",&"draw_colored_polygon"],str(child.draw_method))
   batch.append([local,child.draw_arguments,child.draw_method])
  else:collect(child,local,batch)

func record(game,art):
 var staff=game.staff_states.duplicate(true)
 for actor in staff:actor.erase("node")
 var parts=[]
 var keys={}
 var indoor={}
 for row in art.live_rows_buffer:
  if not row.has("motion_key"):continue
  var key=["iso",row.motion_key,bool(row.get("reach_overlay",false))]
  var node=art.native_object_nodes.get(row.order)
  assert(node!=null and node.visible and node.generation==art.canvas_stream.frame_id,str(row.motion_key))
  indoor[node]=true
  var stamp=[node.get_instance_id(),node.paint_revision]
  if not revisions.has(stamp):
   var batch=[]
   collect(node,Transform2D.IDENTITY,batch)
   assert(not batch.is_empty(),str(key))
   revisions[stamp]=commands.size()
   commands.append(batch)
  parts.append([key,row.order,revisions[stamp],node.transform])
  assert(not keys.has(key))
  keys[key]=true
  if key[2]:overlays+=1
  else:bodies+=1
 for node in art._visible_objects:
  if indoor.has(node) or node.appearance.is_empty() or not node.appearance[0] is Array:continue
  if node.appearance[0].is_empty() or node.appearance[0][0]!="character":continue
  var key=["ambient",node.get_instance_id(),false]
  var stamp=[node.get_instance_id(),node.paint_revision]
  if not revisions.has(stamp):
   var batch=[]
   collect(node,Transform2D.IDENTITY,batch)
   assert(not batch.is_empty())
   revisions[stamp]=commands.size()
   commands.append(batch)
  parts.append([key,node.draw_order,revisions[stamp],node.transform])
  ambient+=1
 frames.append([staff,game.model.customers.duplicate(true),game.service_guests.duplicate(true),game.animation_time,game.floor_tasks.messes.duplicate(true),game.dishwashing.dishes.duplicate(true),parts])

class Page extends Node2D:
 var layers=[]
 func _draw():
  for command in layers:
   draw_set_transform_matrix(command[0])
   callv(command[2],command[1])

func bake(host):
 var file=FileAccess.open(path,FileAccess.WRITE)
 file.store_var(frames,false)
 file.store_32(commands.size())
 var vp=SubViewport.new()
 vp.size=Vector2i(EDGE*SIDE,EDGE*SIDE)
 vp.transparent_bg=true
 host.add_child(vp)
 var page=Page.new()
 vp.add_child(page)
 for start in range(0,commands.size(),PER_PAGE):
  page.layers.clear()
  for slot in mini(PER_PAGE,commands.size()-start):
   for pair in commands[start+slot]:
    var placement:Transform2D=pair[0].translated(PIVOT)
    if pair[2]==&"draw_texture_rect_region":
     var bounds:Rect2=placement*pair[1][1]
     assert(Rect2(1,1,EDGE-2,EDGE-2).encloses(bounds),str(bounds))
    page.layers.append([placement.translated(origin(slot)),pair[1],pair[2]])
  page.queue_redraw()
  vp.render_target_update_mode=SubViewport.UPDATE_ONCE
  await RenderingServer.frame_post_draw
  var image=vp.get_texture().get_image()
  assert(image.get_used_rect().has_area())
  image.convert(Image.FORMAT_RGBA8)
  file.store_buffer(image.get_data())
 file.close()
 vp.queue_free()
 print("BAKED ",commands.size()," ",bodies," ",overlays)

func stats():
 return [mode,index+1,live,swaps,motion,bodies,overlays,draws,visible,changes,order_changes,commands.size(),cells.size(),ambient]
