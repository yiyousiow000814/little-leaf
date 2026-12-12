extends RefCounted
## Offline, independent table, chair and rail sprites. Keep the original
## painter node and its depth slot. Share a local drawing by all of its appearance inputs.
const Pages=preload("res://sprite_pages.gd")
const SCALE=18
const PIVOT=Vector2(768,1344)
var tiles=[]
var slots=[]
var identities={}
var view
var artist
var task

func paint(a):
 a.art_transform(PIVOT,0,Vector2.ONE*SCALE)
 a._paint_furniture_body(task[0],task[1],task[2],task[3],task[4])

func capture(owner,key,index):
 var id=-1
 for prefix in ["item","chair_back"]:
  if key.begins_with(prefix):id=int(key.trim_prefix(prefix))
 if id<0:return
 var art=owner.art
 var item=owner.game.model.get_item(id)
 if not item.get("kind","") in ["chair","table"]:return
 if not view:
  view=SubViewport.new()
  view.disable_3d=true
  view.transparent_bg=true
  view.size=Vector2i(1536,1792)
  view.render_target_update_mode=SubViewport.UPDATE_DISABLED
  owner.add_child(view)
  artist=art.get_script().new()
  artist.use_retained_geometry=false
  view.add_child(artist)
  artist.game=owner.game
  artist.sheet_callback=paint
 var part="item" if key.begins_with("item") else "chair_back"
 var rot=art._chair_rotation(item) if item.kind=="chair" else int(item.rot)
 var variant=art._drawing_furniture_variant(item)
 var vase=art._table_vase_point(id) if item.kind=="table" else Vector2.ZERO
 var kind=owner.game.model.furniture_art_kind(item.kind)
 var identity=[part,kind,rot,variant,art._dining_style(id,variant),vase]
 if not identities.has(identity):
  task=[part,item,rot,variant,kind]
  artist.queue_redraw()
  view.render_target_update_mode=SubViewport.UPDATE_ONCE
  await RenderingServer.frame_post_draw
  var image=view.get_texture().get_image()
  var used=image.get_used_rect()
  var box=used.grow(2)
  if not used.has_area() or not Rect2i(Vector2i.ZERO,view.size).encloses(box):
   push_error("Unbounded dining capture "+key)
   return
  identities[identity]=tiles.size()
  tiles.append([0,identity,Vector2(box.position)-PIVOT,image.get_region(box).save_png_to_buffer()])
 var offset=art._meal_chair_offset(item)
 var anchor=art.iso(item.x+.5+offset.x,item.z+.5+offset.y)
 var scale=art.ui_scale*art.zoom*(1.55 if owner.game.wall_detail else 1.0)/SCALE
 var ref=identities[identity]
 slots.append([index,key,ref,anchor+tiles[ref][2]*scale,scale])

func write(path):
 if view:
  artist.sheet_callback=Callable()
  view.queue_free()
 var packed=Pages.build(tiles,false)
 if packed.is_empty() or slots.is_empty():
  push_error("Missing detailed dining sprites")
  return
 var file=FileAccess.open(path,FileAccess.WRITE)
 file.store_var([packed,slots,SCALE])
 file.close()
 print("DINING ",tiles.size()," unique, ",slots.size()," slots")

func install(controller):
 var file=FileAccess.open(controller.resource_path("dining"),FileAccess.READ)
 var data=file.get_var()
 if not controller.require(data[2]==SCALE,"Wrong dining scale"):return
 var before=controller.atlas_bytes
 var textures=controller.terrain.load_pages(controller,data[0][0])
 for slot in data[1]:
  var layer=controller.order[slot[0]]
  if not controller.require(layer[1]==slot[1],"Dining slot changed"):return
  var node=layer[2]
  controller.terrain.bind(node,data[0][1][slot[2]][3],textures,false)
  node.transform=controller.world.from_capture*Transform2D(0,Vector2.ONE*slot[4],0,slot[3])
 controller.report["dining"]=[data[1].size(),data[0][1].size(),controller.atlas_bytes-before]
