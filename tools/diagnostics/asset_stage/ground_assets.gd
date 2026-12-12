extends RefCounted
## Offline floor cell palette, invariant-width edge strip textures and
## original dry debris. Each service layout owns its own resources.
const Ground=preload("res://scripts/rendering/illustrated_ground.gd")
const AA=preload("res://scripts/rendering/retained_aa_strokes.gd")
const Mess=preload("res://scripts/rendering/floor_mess_art.gd")
const Pages=preload("res://sprite_pages.gd")
const Units=preload("res://art_units.gd")
const SCALE=18.0
const HALF=Vector2(512,512)
var debris={}
var subject
var records={}
var material
var toggles=0
var last_scale=-1.0

func paint(a):
 a.tile=Units.TILE
 a.origin=Vector2.ZERO
 a.zoom=1
 a.ui_scale=1
 var center=subject.floor_target
 a.origin=-a.iso(center.x,center.y)
 a.art_transform(HALF,0,Vector2.ONE*SCALE)
 Mess.draw(a,subject)

func strip(batch):
 # The body covers the nominal width, fading on each side. Store
 # coverage in the texture. Only its screen-space thickness is invariant.
 var pixels=128
 var width=float(batch.width)
 var fade=AA.FEATHER_SIZE*minf(1.0,width)
 var height=width+fade*2
 var image=Image.create_empty(1,pixels,false,Image.FORMAT_RGBA8)
 for y in pixels:
  var distance=absf((y+.5)/pixels-.5)*height
  var tint=batch.color
  tint.a*=clampf((height*.5-distance)/fade,0,1)
  image.set_pixel(0,y,tint)
 var placements=[]
 for i in range(0,batch.lines.size(),2):
  var a=batch.lines[i]
  var b=batch.lines[i+1]
  placements.append(Transform2D((b-a).angle(),Vector2(a.distance_to(b),height),0,(a+b)*.5))
 return [image.save_png_to_buffer(),placements]

func write(controller,path):
 var model=controller.game.model
 var ground=controller.art.ground_art
 var cells=Image.create_empty(model.MAX_WIDTH,model.MAX_DEPTH,false,Image.FORMAT_RGBA8)
 for cell in ground.floor_cells:
  var style=model.floor_style_at(cell)
  cells.set_pixelv(cell,Ground.floor_palette(style)[posmod(cell.x+cell.y,2)])
 var strokes=[]
 for batch in ground.floor_strokes:
  if batch.lines.size():strokes.append(strip(batch))
 var tiles=[]
 var view=SubViewport.new()
 view.disable_3d=true
 view.transparent_bg=true
 view.size=Vector2i(HALF*2)
 view.render_target_update_mode=SubViewport.UPDATE_DISABLED
 controller.add_child(view)
 var artist=controller.art.get_script().new()
 artist.use_retained_geometry=false
 view.add_child(artist)
 artist.game=controller.game
 artist.sheet_callback=paint
 for id in records:
  subject=records[id]
  if subject.get("floor_spill",false):
   push_error("Wet cleanup needs independent fading layers")
   return
  artist.queue_redraw()
  view.render_target_update_mode=SubViewport.UPDATE_ONCE
  await RenderingServer.frame_post_draw
  var image=view.get_texture().get_image()
  var rect=image.get_used_rect()
  var box=rect.grow(2)
  if not rect.has_area() or not Rect2i(Vector2i.ZERO,view.size).encloses(box):
   push_error("Dry litter capture failed "+str(id))
   return
  var target=subject.floor_target
  var corner=Ground.point(target.x,target.y)+(Vector2(box.position)-HALF)/SCALE
  tiles.append([0,id,corner,image.get_region(box).save_png_to_buffer()])
 artist.sheet_callback=Callable()
 view.queue_free()
 var packed=Pages.build(tiles,false) if tiles else [[],[]]
 if packed.is_empty():
  push_error("Dry debris pack failed")
  return
 var file=FileAccess.open(path,FileAccess.WRITE)
 file.store_var([cells.save_png_to_buffer(),strokes,packed])
 file.close()
 print("GROUND ",ground.floor_cells.size()," cells, ",strokes.size()," batches, ",tiles.size()," debris")

func attach(controller,depth,label):
 var node=Node2D.new()
 controller.stage.add_child(node)
 controller.order.append([depth,label,node,controller.order.size()])
 controller.painter.place(node,depth,label)
 return node

func install(controller):
 var data=FileAccess.open(controller.resource_path("ground"),FileAccess.READ).get_var()
 var floor_root=attach(controller,-997.95,"cells")
 var floor_sprite=Sprite2D.new()
 floor_sprite.texture=controller.decode(data[0],false)
 floor_sprite.centered=false
 floor_sprite.texture_filter=CanvasItem.TEXTURE_FILTER_NEAREST
 floor_sprite.transform=Transform2D(Ground.point(1,0),Ground.point(0,1),Vector2.ZERO)
 floor_root.add_child(floor_sprite)
 material=ShaderMaterial.new()
 material.shader=preload("res://floor_strip.gdshader")
 var count=0
 for batch in data[1]:
  var strips=MultiMeshInstance2D.new()
  var instances=MultiMesh.new()
  instances.mesh=QuadMesh.new()
  instances.transform_format=MultiMesh.TRANSFORM_2D
  instances.instance_count=batch[1].size()
  for i in batch[1].size():instances.set_instance_transform_2d(i,batch[1][i])
  count+=instances.instance_count
  strips.texture=controller.decode(batch[0],false)
  strips.multimesh=instances
  strips.material=material
  floor_root.add_child(strips)
  if "nostrips" in controller.flags:strips.hide()
 var litter=attach(controller,-996.95,"debris")
 var textures=controller.terrain.load_pages(controller,data[2][0])
 for row in data[2][1]:
  var node=Sprite2D.new()
  node.centered=false
  node.position=row[2]
  node.scale=Vector2.ONE/SCALE
  controller.terrain.bind(node,row[3],textures,false)
  litter.add_child(node)
  debris[row[1]]=node
 controller.report["ground"]=[count,debris.size()]

func sync(controller):
 var factor=controller.stage.transform.x.length()
 if factor!=last_scale:
  material.set_shader_parameter("inverse_scale",1.0/factor)
  last_scale=factor
 var current=controller.game.floor_tasks.messes
 for id in current:
  if not debris.has(id):
   controller.require(false,"New litter outside fixture")
   return
 for id in debris:
  var entry=current.get(id,{})
  var show=not entry.is_empty() and entry.trash_owner=="floor" and controller.art._floor_mess_active(entry)
  if debris[id].visible!=show:
   toggles+=1
   debris[id].visible=show
