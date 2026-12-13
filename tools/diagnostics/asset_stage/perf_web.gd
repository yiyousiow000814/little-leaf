extends Node
## Disposable lab scene only. No production entry point.
## Actor tuple = identity, transform, species, back, walking, phase, staff,
## appearance/action options, depth, painter tie. Stages D and E consume
## the same contract. Only D reads recorded motions during presentation.

const REQUESTED = {"seats":30,"guests":30,"staff":22,"litter":12,"cars":64,"open":false}

class SyntheticMain extends "res://scripts/main.gd":
 var save_calls = 0
 func _load_startup():
  save_writes_suppressed = true
  fresh_start = true
  music_enabled = false
  MinimalStart.apply(model)
  paused = true
 func _setup_music(): pass
 func _save():
  save_calls += 1
  return false

const ProjectedWorld=preload("res://projected_world.gd")
var world
var terrain
var terrain_stage=false
var wide=false
var population=52
var pause_probe=false
var alpha_probe=false
var premul_parts=false
var fixed_caps=false
var dining_detail=false
var details=false
var detail_cells={}
var detail_bank={}
var dry_sources={}
var magnified=false
var detail_pivot=Vector2.ZERO
var detail_scale=1
const DETAIL=9
var joint_probe=false
var tour=false
var flags=PackedStringArray()
var guard=preload("res://supervision.gd").new()
var camera_path=PackedVector2Array()

func resource_path(stem,extension=".bin"):
 return "res://"+stem+("_live" if service else "")+extension

func select_exterior(original,path):
 var layout=JSON.parse_string(FileAccess.get_file_as_string(resource_path("exterior",".json")))
 var selection=preload("res://scripts/rendering/asset_exterior.gd")
 var group=selection.select(true,original,layout,FileAccess.get_sha256(path))
 if not require(group!=original,"Missing or stale exterior plan"):return original
 report["exterior"]=[layout.width*layout.height,layout.transparent,layout.area,group.get_child_count()]
 var index=original.get_index()
 original.free()
 stage.add_child(group)
 stage.move_child(group,index)
 return group

var ground_assets
var paused_at=-1.0
var limits=Vector2.ZERO
var min_zoom=INF
var max_zoom=0.0
var probe
var layout
var stage_hide=""
var sweep=false
var sweep_tick=-1
var home_zoom=1.0
var home_pan=Vector2.ZERO
var home_origin=Vector2.ZERO

# Ask the real camera to constrain every sample. M, capture and E share it.
func move_camera(i):
 var phase=TAU*(i%198)/198.0 if lifetime else TAU*i/float(W+N)
 var factor=1.16-.14*cos(phase)
 art.zoom=lerpf(limits.x,limits.y,.5-.5*cos(TAU*i/(W+N-2))) if wide else home_zoom*factor
 if tour:
  if i<=W:art.zoom=lerpf(home_zoom,limits.x,i/float(W))
  elif i<=W+74:art.zoom=lerpf(limits.x,home_zoom,(i-W)/74.0)
  else:art.zoom=lerpf(home_zoom,limits.y,(i-W-74)/75.0)
  factor=art.zoom/home_zoom
 art.pan_offset=home_pan
 art.update_projection(false)
 var center=art.get_viewport_rect().get_center()
 var drift=Vector2(155*sin(phase),90*sin(phase*2))*(factor-1)
 if tour:drift=Vector2.ZERO
 if wide:drift=Vector2(sin(phase),cos(phase))*art.get_viewport_rect().size
 if tour and i>W+74 and not game.model.customers.is_empty():
  # Keep a real guest at the focus. Never add a character for the plate.
  var guest=game.model.customers[0]
  var correction=center-art.iso(guest.x,guest.z,28)
  art.pan_offset+=(center+(home_origin-center)*factor-art.origin).lerp(correction,(i-W-74)/75.0)
 else:art.pan_offset+=center+(home_origin-center)*factor+drift-art.origin
 art.update_projection()
 if started:
  camera_path.append(art.origin)
  camera_path.append(Vector2(art.zoom,art.ui_scale))
 min_zoom=minf(min_zoom,art.zoom)
 max_zoom=maxf(max_zoom,art.zoom)
 if job in ["M","bake","Z"]:art.queue_redraw()

var game
var report = {}
var errors = []
var pre_us = 0

func require(ok:bool,message:String)->bool:
 if not ok: errors.append(message)
 return ok

func _ready(): run.call_deferred()
func on_pre(): pre_us = Time.get_ticks_usec()

func state_info():
 var art=game.illustration
 var stats=game.ui.get_node("LiveFPS")
 return {"staff":game.staff_states.size(),"guests":game.model.customers.size(),"pairs":game.model._seating_pairs().size(),"clock":game.animation_time,"served":game.model.served,"phases":game.model.customers.map(func(g):return g.phase),"open":game.model.operating_open,"paused":game.paused,"zoom":art.zoom,"pan":str(art.pan_offset),"tile":str(art.tile),"origin":str(art.origin),"stats":stats.text,"visible":stats.is_visible_in_tree(),"save_calls":game.save_calls,"cap":Engine.max_fps,"vsync":DisplayServer.window_get_vsync_mode(),"viewport":str(get_tree().root.size),"focused":get_window().has_focus()}

var art
var stage
var bank={}
var frames=[]
var job=""
var tick=0
var elapsed=0
var collect=0
var camera_us=0
var input_us=0
var traffic_us=0
var rig_us=0
var depth_us=0
var depth_start=0
var phase_samples=[]

# Browser builds can disagree with desktop math. Keep that failure and
# independently compare two same-engine traces without changing tolerances.
func trace_web(list):
 var hash_context=HashingContext.new()
 hash_context.start(HashingContext.HASH_SHA256)
 hash_context.update(var_to_bytes(list))
 if not report.has("trace"):report["trace"]=[]
 report.trace.append([list.size(),hash_context.finish().hex_encode()])
var first=0
var initial_nodes=0
var started=false
var pages=[]
var small=false
var service=false
var meal_test=false
var stages={}
var overlay_rows=0
var spoon_error=0.0
var reach_error=0.0
var meal_checks=0

# Independent contact stress. Keep the live E workload untouched.
func set_meal_phase(i):
 for guest in game.model.customers:
  guest.phase="eating"
  guest.elapsed=guest.duration*float(i)/(N+W)
  var record=game.service_guests[int(guest.id)]
  record.plate_owner="table"
  record.dishes_collected=false
  record.meal_ready=true
 art.queue_redraw()

var cars=[]
var car_frames=[]
var seconds=[]
var clock=0.0
func traffic():
 var list=[]
 for c in art.road_traffic.cars:
  list.append([art.iso(c.position.x,c.position.y),str(c.direction)+c.color])
 return list

func update_cars(list):
 for i in list.size():
  var item=list[i]
  var n=cars[i]
  if Rect2(-140,-140,1640,1160).has_point(item[0]):
   show_part(n,item[1],item[0])
   if world:
    n.position=world.to_world*item[0]
    n.scale=world.from_capture.get_scale()
   else:n.scale=Vector2.ONE
  else:n.hide()

func pack_sheet():
 var merged=Image.create_empty(2048,2048,false,Image.FORMAT_RGBA8)
 var sources=[]
 for png in pages:
  var source=Image.new()
  source.load_png_from_buffer(png)
  sources.append(source)
 var x=2
 var y=2
 var h=0
 for k in cells:
  var cell=cells[k]
  var box=Rect2i(cell[1])
  if x+box.size.x+2>=2048:
   y+=h+4
   x=2
   h=0
  if y+box.size.y+2>2048:
   push_error("Sheet overflow")
   get_tree().quit(2)
   return
  merged.blit_rect(sources[cell[0]],box,Vector2i(x,y))
  cell[0]=0
  cell[1].position=Vector2(x,y)
  x+=box.size.x+4
  h=maxi(h,box.size.y)
 pages=[merged.save_png_to_buffer()]

var cells={}
var batch=[]
var layers=[]
var wardrobe={}
var roster={}
var solver=preload("res://scripts/rendering/directional_character_art.gd").new()
const W=48
var N=150
var lifetime=false

const ShiftFrames=preload("res://scripts/rendering/asset_frames.gd")
const LITTER_TILE=Vector2i(400,390)
const LITTER_PIVOT=Vector2(200,220)

func bake_sheet(a):
 var dc=a.directional_character
 dc.a=a
 dc.origin=Vector2.ZERO
 for i in batch.size():
  var b=batch[i]
  if b[0]=="litter":
   a.tile=Vector2(39,19.5)
   a.origin=Vector2.ZERO
   var pivot=LITTER_PIVOT+Vector2(Vector2i(i%3,i/3)*LITTER_TILE)
   a.art_transform(pivot,0,Vector2.ONE*ShiftFrames.LITTER_DENSITY)
   preload("res://scripts/rendering/floor_mess_art.gd")._draw_dry_piece(a,b[1],1.0)
   continue
  if b[0]=="kitchen":
   detail_pivot=Vector2(600,1120)
   a.art_transform(detail_pivot,0,Vector2.ONE*DETAIL*2)
   var f=a.furniture_art
   match b[1]:
    "impatient":a.bubble(Vector2.ZERO,"angry")
    "blocked":a.bubble(Vector2.ZERO,"!")
    "jet":f.draw_stove_heat(a,Vector2.ZERO,0,b[2]*TAU/24.0/8.5)
    "cup":a._cup(Vector2.ZERO,float(b[2])/32.0)
    "hand":a.rounded_poly([Vector2(0,-7),Vector2(5,-7),Vector2(4,-1),Vector2(1,-1)],1,"eee2bf")
    "stream":a.line(Vector2.ZERO,Vector2(0,16),Color.WHITE,1.0)
    "pour":a.line(Vector2(0,-.5),Vector2(0,1.3),"e7bd68",.75)
    "output":a._covered_plate(Vector2.ZERO)
    "plate":a._plate(Vector2.ZERO,-1.0,false)
    "dirty":a._plate(Vector2.ZERO,0.0,true)
    "vapor":
     f._prepare_stove_steam_meshes()
     a.art_draw_mesh(f._stove_steam_meshes[b[2]])
    "tap":f.draw_sink_front_tap(a,Vector2.ZERO,b[2])
    "lid":
     # Same local pivot as illustrated_furniture.draw_stove_vessel.
     a.outlined_ellipse(Vector2.ZERO,Vector2(8.4*f.PAN_WIDTH,4.1*f.PAN_DEPTH),"b5c2a7","dce0c9",1.0)
     a.ellipse(Vector2(0,-.6),Vector2(6.8*f.PAN_WIDTH,2.8*f.PAN_DEPTH),"c9d1b7")
     a.line(Vector2(0,-1),Vector2(0,-3),"6d8475",1.6)
     a.ellipse(Vector2(0,-3),Vector2(2.1,1),"79674e")
   continue
  if b[0]=="dry":
   detail_pivot=Vector2(600,760)
   a.tile=Vector2(39,19.5)
   a.origin=Vector2.ZERO
   a.art_transform(detail_pivot,0,Vector2.ONE*18)
   preload("res://scripts/rendering/floor_mess_art.gd")._draw_dry_piece(a,b[1],1.0)
   continue
  if b[0]=="greenery":
   var plants=a.Neighborhood.greenery
   detail_pivot=Vector2(600,1400)
   a.art_transform(Vector2.ZERO)
   if b[1]=="tree":
    plants.draw_layers(a,plants.trees[b[2]],detail_pivot,7.0,plants.tree_bounds[b[2]])
   else:
    plants.draw_layers(a,plants.pockets[b[2]],detail_pivot,7.0,plants.pocket_bounds[b[2]])
   continue
  if b[0]=="car":
   var pivot=Vector2(202+310*i,400)
   a.origin=pivot
   a.tile=art.tile
   a.ui_scale=art.ui_scale
   a.zoom=art.zoom
   a.art_transform(Vector2.ZERO)
   a.Neighborhood.draw_car(a,Vector2.ZERO,b[1],b[2])
   cells[b[3]]=[pages.size(),Rect2(pivot-Vector2(140,140),Vector2(280,280)),Vector2(140,140)]
   continue
  var loc=Vector2((i%10)*136,int(i/10)*176)
  var pivot=Vector2(68,148) if b[0] in ["head","body","wear"] else Vector2(52,88)
  if detail_scale==1:cells[b[-1]]=[pages.size(),Rect2(loc,Vector2(136,176)),pivot]
  detail_pivot=pivot*detail_scale
  a.art_transform(loc+detail_pivot,0,Vector2.ONE*2*detail_scale)
  dc.back=b[2]
  match b[0]:
   "head":
    dc.blink=b[3]
    dc.chef_hat=b[4]
    dc.blocked=b.size()==8 and b[6]==true
    dc.head(b[1],b[5])
    dc.blocked=false
   "body":dc.draw_torso(b[1],b[3])
   "wear":dc.draw_apparel(b[1],b[3])
   "shoe":dc.shoe(Vector2.ZERO,b[1],Vector2.RIGHT)
   "whole":a._round_limb_legacy(Vector2.ZERO,Vector2(b[3],0),"ffffff",b[1])
   "arm":a._round_limb_legacy(Vector2.ZERO,Vector2(10,0),"ffffff",b[1])
   "shadow":dc.ellipse(Vector2(0,2),Vector2(10,3.1),Color(.37,.42,.29,.12))
   "ring":
    a.art_transform(loc+pivot,0,Vector2.ONE*40)
    a.StaffGroundRing.paint(a)
   "brush":a._draw_floor_tools(Vector2.ZERO,{"axis":Vector2.RIGHT,"brush":Vector2.ZERO,"shaft_top":Vector2.ZERO},"brush","none")
   "pan":a._dustpan(Vector2.ZERO,Vector2(-5,-14),Vector2.RIGHT,false)
   "spoon":
    solver.DiningPose.draw(a,Vector2.ZERO,{"hand":Vector2.ZERO,"tip":Vector2(8,0),"bite":maxi(0,b[1]),"presence":1.0,"loaded":b[1]>=0,"use_near":true},"ffffff","ffffff")
   "bubble":a.bubble(Vector2.ZERO,"…")
   "prop":a._action_prop(Vector2.ZERO,Vector2.ZERO,b[1],.5,b[3],b[4])

# Draw original sources at target density. Never upscale the low-resolution
# sheet. This bake does not use a sampled screen or assume a selected actor.
func bake_detail(pending,path):
 var vp=SubViewport.new()
 vp.disable_3d=true
 vp.size=Vector2i(136,176)*DETAIL
 vp.transparent_bg=true
 vp.render_target_update_mode=SubViewport.UPDATE_DISABLED
 add_child(vp)
 var a=art.get_script().new()
 a.use_retained_geometry=false
 vp.add_child(a)
 detail_scale=DETAIL
 a.sheet_callback=bake_sheet
 var tiles=[]
 var pivots={}
 var pose_tiles=[]
 var sources=pending.duplicate()
 # The blocked brow is visible only from the front. Keep it in the same
 # local frame as the eyes, for both blink phases and both hats.
 for head in pending:
  if head[0]=="head" and not head[2]:
   var expression=head.slice(0,6)+[true]
   sources.append(expression+[str(expression)])
 for kind in ["lid","plate","dirty","output","pour","hand","stream","impatient","blocked"]:sources.append(["kitchen",kind,0,kind])
 for kind in ["jet","cup","vapor","tap"]:
  for index in {"jet":24,"cup":33,"vapor":2,"tap":4}[kind]:
   sources.append(["kitchen",kind,index,kind+str(index)])
 for arm in pending:
  if arm[0]=="arm":sources.append(["whole",arm[1],false,10.5 if arm[-1].begins_with("a") else 9.5,arm[-1]+"-whole"])
 for id in dry_sources:sources.append(["dry",dry_sources[id],id])
 for kind in art.Neighborhood.greenery.trees:sources.append(["greenery","tree",kind,"tree:"+kind])
 for index in art.Neighborhood.greenery.pockets.size():sources.append(["greenery","pocket",index,"pocket:"+str(index)])
 for spec in sources:
  if spec[0]=="ring":continue
  batch=[spec]
  vp.render_target_update_mode=SubViewport.UPDATE_ONCE
  a.queue_redraw()
  await RenderingServer.frame_post_draw
  var image=vp.get_texture().get_image()
  var rect=image.get_used_rect()
  if not rect.has_area():continue
  var region=rect.grow(2)
  if not Rect2i(Vector2i.ZERO,vp.size).encloses(region):
   push_error("Detail clipped "+spec[-1])
   return
  pivots[spec[-1]]=detail_pivot-Vector2(region.position)
  var target=tiles if spec[0] in ["kitchen","dry","greenery"] else pose_tiles
  target.append([0,spec[-1],region.position,image.get_region(region).save_png_to_buffer()])
 # Keep the exact fixture crops above. New angles are independently
 # projected, never obtained by rotating a flattened isometric image.
 for kind in ShiftFrames.LITTER_KINDS:
  for first in range(0,ShiftFrames.LITTER_VIEWS,12):
   batch=[]
   for j in mini(12,ShiftFrames.LITTER_VIEWS-first):
    var angle=(first+j)*TAU/ShiftFrames.LITTER_VIEWS
    batch.append(["litter",{"kind":kind,"center":Vector2.ZERO,"size":1.0,"angle":angle},ShiftFrames.litter_view(kind,angle)])
   vp.render_target_update_mode=SubViewport.UPDATE_ONCE
   a.queue_redraw()
   await RenderingServer.frame_post_draw
   var page=vp.get_texture().get_image()
   for j in batch.size():
    var crop=page.get_region(Rect2i(Vector2i(j%3,j/3)*LITTER_TILE,LITTER_TILE))
    var region=crop.get_used_rect().grow(2)
    if region.size.x<=4 or region.size.y<=4 or not Rect2i(Vector2i.ZERO,LITTER_TILE).encloses(region):
     push_error("Missing or clipped litter view "+batch[j][2])
     return
    pivots[batch[j][2]]=LITTER_PIVOT-Vector2(region.position)
    tiles.append([0,batch[j][2],region.position,crop.get_region(region).save_png_to_buffer()])
 a.sheet_callback=Callable()
 vp.queue_free()
 detail_scale=1
 # Keep consecutive character regions together. Adding another cup frame
 # must never split a head from its torso on every actor in the scene.
 var packed=preload("res://sprite_pages.gd").build(pose_tiles,false,4096)
 var rest=preload("res://sprite_pages.gd").build(tiles,false)
 if packed.is_empty() or rest.is_empty():
  push_error("Detail packing failed")
  return
 for row in rest[1]:row[3][0]+=packed[0].size()
 packed[0].append_array(rest[0])
 packed[1].append_array(rest[1])
 var file=FileAccess.open(path,FileAccess.WRITE)
 file.store_var([packed,pivots,DETAIL])
 file.close()
 print("DETAIL ",packed[0].size()," pages ",pivots.size()," parts")

func load_detail():
 var file=FileAccess.open(resource_path("detail"),FileAccess.READ)
 var data=file.get_var()
 if not require(data[2]==DETAIL,"Incompatible detail scale"):return
 var before=atlas_bytes
 var textures=[]
 for png in data[0][0]:textures.append(decode(png,false))
 for row in data[0][1]:
  var key=row[1]
  var t=AtlasTexture.new()
  t.atlas=textures[row[3][0]]
  t.region=row[3][1]
  t.filter_clip=true
  detail_bank[key]=t
  detail_cells[key]=data[1][key]
 report["detail"]=[textures.size(),detail_bank.size(),atlas_bytes-before]

func parts(row,register=false):
 var s=row[2]
 var o=row[7]
 var fur=o.get("appearance",{}).get("fur",solver.FUR[s])
 var list=[["head",s,row[3],o.blink,o.chef_hat,fur],["body",s,row[3],o.shirt],["wear",s,row[3],row[6]],["prop",o.action,false,o.payload,o.tool]]
 var keys=[]
 for item in list:
  var k=str(item)
  if register:wardrobe[k]=item+[k]
  keys.append(k)
 return keys

# Preserve exact A8 samples, including antialias coverage. Threshold and
# interpolation belong to presented picking. Neither is guessed at bake time.
func mask(stream,image):
 image.convert(Image.FORMAT_RGBA8)
 var size=image.get_size()
 var src=image.get_data()
 var result=PackedByteArray()
 result.resize(size.x*size.y)
 for pixel in result.size():result[pixel]=src[4*pixel+3]
 var offset=stream.get_position()
 stream.store_buffer(result)
 return [offset,size.x,size.y]

func calibration(dir):
 var stream=FileAccess.open(dir+"coverage.a8",FileAccess.WRITE)
 var meta={"actors":{},"layers":[],"items":[],"viewport":[1360,880],"zoom":art.zoom}
 var sheet=Image.new()
 if sheet.load_png_from_buffer(pages[0])!=OK:
  push_error("Unable to read part sheet")
  return
 for key in cells:
  var box=Rect2i(cells[key][1])
  var pivot=cells[key][2]
  meta.actors[key]={"mask":mask(stream,sheet.get_region(box)),"xy":[box.position.x,box.position.y],"pivot":[pivot.x,pivot.y]}
 for layer in layers:
  var img=Image.new()
  if img.load_png_from_buffer(layer[3])!=OK:
   push_error("Unable to read depth layer")
   return
  meta.layers.append({"depth":layer[0],"tie":layer[1],"screen":[layer[2].x,layer[2].y],"mask":mask(stream,img)})
 for item in game.model.items:
  var footprint=[]
  for tile in game.model.furniture_cells(item):footprint.append([tile.x,tile.y])
  meta.items.append({"id":item.id,"kind":item.kind,"rot":item.get("rot",0),"footprint":footprint})
 stream.close()
 var out=FileAccess.open(dir+"calibration.json",FileAccess.WRITE)
 out.store_string(JSON.stringify(meta))
 out.close()

func capture():
 var dir=OS.get_environment("PERF_OUTPUT")+"/"
 if ground_assets and service:
  var furniture=art.furniture_art
  furniture._prepare_stove_steam_meshes()
  var ribbons=[]
  for mesh in furniture._stove_steam_meshes:ribbons.append(mesh.surface_get_arrays(0))
  var stream=FileAccess.open(dir+"steam.bin",FileAccess.WRITE)
  stream.store_var(ribbons)
  stream.close()
 if ground_assets:ground_assets.records=game.floor_tasks.messes.duplicate(true)
 art.record_stage=true
 game.ui.hide()
 for i in W+N:
  if meal_test:set_meal_phase(i)
  await RenderingServer.frame_post_draw
  var list=art.live_rows()
  if joint_probe:
   # Collect every distinct local orientation before cleanup can retire it.
   for record in game.floor_tasks.messes.values():
    for piece in game.floor_tasks.geometry.ensure(record).pieces:
     var id=preload("res://scripts/rendering/asset_frames.gd").litter_id(piece)
     if not dry_sources.has(id):
      var local=piece.duplicate()
      local.center=Vector2.ZERO
      dry_sources[id]=local
  for row in list:parts(row,true)
  frames.append(list.duplicate(true))
  car_frames.append(traffic())
  seconds.append(game.animation_time)
  if i in [W,W+74,W+N-1]:get_viewport().get_texture().get_image().save_png(dir+str(i)+".png")
 print("REC ",frames.size()," ",frames[-1].size()," ",wardrobe.size()," ",art.boundaries.size())
 if sweep:
  sweep_tick=-1
  art.zoom=home_zoom
  art.pan_offset=home_pan
  art.update_projection()
 art.clean_plate=true
 art.queue_redraw()
 await RenderingServer.frame_post_draw
 game.process_mode=Node.PROCESS_MODE_DISABLED
 art.quiet_stage=true
 var groups={-1:[]}
 var all=[]
 all.append_array(art._visible_shapes)
 all.append_array(art._visible_objects)
 for node in all:
  var order=int(node.get_meta("native_painter_order",-1))
  var ix=-1
  for n in art.boundaries.size():
   if art.boundaries[n][0]>order:break
   ix=n
  node.hide()
  if ix>=0 and art.boundaries[ix][3]:continue
  if not groups.has(ix):groups[ix]=[]
  groups[ix].append(node)
 var vp=get_viewport()
 var dining=preload("res://dining_detail.gd").new()
 for ix in groups:
  for node in groups[ix]:node.show()
  await RenderingServer.frame_post_draw
  var image=vp.get_texture().get_image()
  var rect=image.get_used_rect()
  if ix==-1 and terrain_stage:pass
  elif ix==-1 and sweep:ProjectedWorld.split(image,layers)
  elif rect.has_area():
   var e=art.boundaries[ix] if ix>=0 else [0,-999,""]
   layers.append([e[1],e[2],rect.position,image.get_region(rect).save_png_to_buffer()])
   if joint_probe:await dining.capture(self,e[2],layers.size()-1)
  for node in groups[ix]:node.hide()
  if ix==-1:
   image.save_png(dir+"base.png")
   art.background_cache.hide()
   vp.transparent_bg=true
   art.self_modulate=Color.TRANSPARENT
 if ground_assets:await ground_assets.write(self,dir+"ground.bin")
 if joint_probe:dining.write(dir+"dining.bin")
 print("LAYERS ",layers.size()," ",all.size())
 art.hide()
 var a=art.get_script().new()
 a.use_retained_geometry=false
 a.sheet_callback=bake_sheet
 add_child(a)
 var extra=OS.get_environment("LEAF_BAKE_REQUESTS")
 if service and terrain_stage and extra!="":
  for spec in JSON.parse_string(extra):
   if spec[0]!="prop":spec[1]=int(spec[1])
   var key=str(spec)
   wardrobe[key]=spec+[key]
  print("COVERAGE ",wardrobe.size())
 if joint_probe:
  # The ordinary shift and the pressure shift dress different species.
  # Bake the live shirt palette for both torso orientations, even off shift.
  for species in solver.FUR.size():
   for back in [false,true]:
    for blink in [false,true]:
     for hat in [false,true]:
      var head=["head",species,back,blink,hat,solver.FUR[species]]
      wardrobe[str(head)]=head+[str(head)]
    for shirt in ["9cbbbd","c98e83","d6b16b","a9b78a","739c7f","b99578","91b2ad","b68b92"]:
     var torso=["body",species,back,shirt]
     wardrobe[str(torso)]=torso+[str(torso)]
 var pending=wardrobe.values()+[["ring",0,false,"ring"],["brush",0,false,"brush"],["pan",0,false,"pan"],["bubble",0,false,"bubble"],["shadow",0,false,"shadow"],["shoe",true,false,"sn"],["shoe",false,false,"sf"],["arm",4.8,false,"an"],["arm",4.4,false,"af"],["arm",4.1,false,"ln"],["arm",3.8,false,"lf"]]
 if joint_probe:
  pending.append_array([["shoe",true,true,"sn-back"],["shoe",false,true,"sf-back"]])
 if meal_test:
  for bite in range(-1,4):pending.append(["spoon",bite,false,"bite"+str(bite)])
 var definitions={}
 for c in art.road_traffic.cars:
  var key=str(c.direction)+c.color
  definitions[key]=["car",c.direction,c.color,key]
 for i in range(0,pending.size()+50,50):
  batch=pending.slice(i,i+50) if i<pending.size() else definitions.values()
  a.queue_redraw()
  await RenderingServer.frame_post_draw
  var image=vp.get_texture().get_image()
  for k in cells:
   var cell=cells[k]
   if cell[0]!=pages.size():continue
   var window=Rect2i(cell[1])
   var used=image.get_region(window).get_used_rect()
   if used.has_area():
    if used.position.x==0 or used.position.y==0 or used.end.x>=window.size.x or used.end.y>=window.size.y:print("CLIP ",k)
    used=used.grow(1).intersection(Rect2i(Vector2i.ZERO,window.size))
    cell[1]=Rect2(window.position+used.position,used.size)
    cell[2]-=Vector2(used.position)
  image.save_png(dir+"sheet"+str(pages.size())+".png")
  pages.append(image.save_png_to_buffer())
 a.sheet_callback=Callable()
 a.hide()
 pack_sheet()
 calibration(dir)
 if joint_probe:await bake_detail(pending,dir+"detail.bin")
 var static_pages=[]
 if terrain_stage:
  await preload("res://land_bake.gd").new().write(self,dir+"terrain.bin")
  var packed=preload("res://sprite_pages.gd").build(layers,false)
  if packed.is_empty():
   push_error("Static pack failed")
   get_tree().quit(3)
   return
  static_pages=packed[0]
  layers=packed[1]
 for entry in cells.values():
  if entry[0]<0 or entry[0]>=pages.size():
   push_error("Atlas changed after packing")
   get_tree().quit(3)
   return
 var out=FileAccess.open(dir+"arch.bin",FileAccess.WRITE)
 out.store_var([layers,pages,cells,game.model.items,car_frames[0],ProjectedWorld.projection(art),vp.get_visible_rect().size,static_pages])
 out.store_var([frames,car_frames,seconds])
 out.close()
 print("BAKED ",pages.size()," ",cells.size())
 get_tree().quit()

func _process(_delta):
 var enter=Time.get_ticks_usec()
 if started and layout:layout.advance(tick)
 if pause_probe and started and tick in [65,115]:
  if tick==65:paused_at=game.animation_time
  else:require(game.animation_time==paused_at,"Paused animation advanced")
  game.pause_button.pressed.emit()
  require(game.paused==(tick==65),"Pause transition")
  report.pause_events.append([tick,game.paused,game.animation_time])
 if sweep_tick>=0:
  move_camera(sweep_tick)
  sweep_tick+=1
 if not started:return
 first=Time.get_ticks_usec()
 camera_us=first-enter
 if job.left(1) in ["C","D","E","V"]:
  if art:art.hide()
  if world:world.project(art)
  if terrain:terrain.update(stage.transform)
  if ground_assets:ground_assets.sync(self)
  var input_start=Time.get_ticks_usec()
  var list=art.live_rows() if job in ["E","V"] else frames[tick]
  collect=Time.get_ticks_usec()-first
  input_us=first+collect-input_start
  clock=game.animation_time if art else seconds[tick]
  if not job.begins_with("C"):update_cars(traffic() if art else car_frames[tick])
  var character_start=Time.get_ticks_usec()
  traffic_us=character_start-first-collect
  depth_start=sort_usec
  animate(list)
  if stage_hide!="":
   if stage_hide=="cars":
    for car in cars:car.hide()
   for id in roster:
    if stage_hide=="rings":roster[id][17].hide()
    if stage_hide==("street" if id.contains("outside/") else "indoor"):roster[id][0].hide()
  elapsed=Time.get_ticks_usec()-first
  depth_us=sort_usec-depth_start
  rig_us=elapsed-collect-traffic_us-depth_us
 guard.check(self)
 tick+=1
 if tick==3:print("RUNNING")
 started=tick<W+N
 if not started:sweep_tick=-1

func count_visible(n):
 var v=1 if n is CanvasItem and n.is_visible_in_tree() else 0
 for c in n.get_children():v+=count_visible(c)
 return v

func run():
 var web=OS.has_feature("web")
 job=query("scene") if web else OS.get_environment("PERF_SCENE")
 guard.setup(self,job)
 if guard.fault and job not in ["fault_pan_GEi","fault_GEi"]:
  push_error("Faults require the 52-actor G fixture")
  get_tree().quit(2)
  return
 flags=job.split("_")
 job=flags[flags.size()-1]
 flags.resize(flags.size()-1)
 report["switches"]=Array(flags)
 reuse_enabled="reuse" in flags
 for flag in flags:require(flag in ["sharp","sheets","bundled","packets","compiled","persistent","cast","planes","pan","zoom","split","clear","unlit","reuse","nocaps","nostrips","nodining","noland","nohi","native","ring","photo","steam","watch","fault","apron"],"Invalid experiment "+flag)
 wide=job.begins_with("F")
 if job.begins_with("G"):ground_assets=preload("res://ground_assets.gd").new()
 joint_probe=ground_assets!=null or job.begins_with("J")
 tour="zoom" in flags or joint_probe and not "pan" in flags
 terrain_stage=joint_probe or wide or job.begins_with("W")
 sweep=terrain_stage or job.begins_with("Q")
 if sweep:job=job.substr(1)
 if terrain_stage:
  for value in [13,26,104]:
   if job.begins_with(str(value)):
    population=value
    job=job.substr(str(value).length())
    break
 meal_test=job.begins_with("H")
 if meal_test:job=job.substr(1)
 service=job.begins_with("L")
 small=service or job.begins_with("S")
 if small:job=job.substr(1)
 lifetime=service and terrain_stage and job=="Long"
 if lifetime:
  N=3600
  job="Ek"
  report["lifetime"]=[]
 pause_probe=service and terrain_stage and job in ["R","S"]
 if pause_probe:
  report["pause_events"]=[]
  job="M" if job=="S" else "E"
 alpha_probe=terrain_stage and job in ["Ea","Va"]
 dining_detail=joint_probe and job in ["Vi","Ei"]
 details=dining_detail or joint_probe and job in ["Vh","Eh"]
 fixed_caps=details or terrain_stage and job in ["Ek","Vk"]
 premul_parts=fixed_caps or terrain_stage and job in ["Ep","Vp"]
 if alpha_probe or premul_parts:job=job.left(1)
 if "nocaps" in flags:fixed_caps=false
 if "nodining" in flags:dining_detail=false
 if "nohi" in flags:details=false
 var edit_probe=job in ["X","Y"]
 if edit_probe:job="M" if job=="Y" else "E"
 process_priority=1000
 if job in ["V","Z"]:stage_hide=OS.get_environment("LEAF_ISOLATE")
 if job in ["bake","Z","M","P","U","E","V"]:
  seed(13017)
  ProjectSettings.set_setting("little_leaf/navigation/precomputed",OS.get_environment("LEAF_ROUTES")=="1")
  if "planes" in flags:
   require(job in ["M","Z"],"Expected the live artist")
   if "sheets" in flags:
    ProjectSettings.set_setting("little_leaf/render/atlas_layers",true)
    ProjectSettings.set_setting("little_leaf/render/traffic_sha256",guard.details["traffic.bin"])
   ProjectSettings.set_setting("little_leaf/render/bundled","bundled" in flags)
   ProjectSettings.set_setting("little_leaf/render/packets","packets" in flags)
   ProjectSettings.set_setting("little_leaf/render/compiled","compiled" in flags)
   ProjectSettings.set_setting("little_leaf/render/persistent","persistent" in flags)
   ProjectSettings.set_setting("little_leaf/render/live_cast","cast" in flags)
   ProjectSettings.set_setting("little_leaf/render/planes_sha256",FileAccess.get_file_as_string("res://planes.sha").strip_edges())
  game=SyntheticMain.new()
  get_tree().root.add_child(game)
  art=game.illustration
  if "planes" in flags:
   ProjectSettings.set_setting("little_leaf/render/atlas_layers",null)
   ProjectSettings.set_setting("little_leaf/render/traffic_sha256",null)
   ProjectSettings.set_setting("little_leaf/render/bundled",null)
   ProjectSettings.set_setting("little_leaf/render/packets",null)
   ProjectSettings.set_setting("little_leaf/render/compiled",null)
   ProjectSettings.set_setting("little_leaf/render/persistent",null)
   ProjectSettings.set_setting("little_leaf/render/live_cast",null)
   ProjectSettings.set_setting("little_leaf/render/planes_sha256",null)
   if not require(art.get_script()==preload("res://scripts/rendering/asset_cafe.gd") and art.ribbons,"Missing live components"):
    push_error("Candidate or atlas load failed")
    get_tree().quit(3)
    return
  if "steam" in flags:
   var asset=preload("res://scripts/rendering/asset_steam.gd")
   var digest=FileAccess.get_file_as_string("res://steam.sha")
   var furniture=art.furniture_art
   require(not asset.install(furniture,false,"res://steam.bin",digest),"Steam enabled by default")
   require(not asset.install(furniture,true,"res://steam.bin",""),"Accepted invalid steam digest")
   require(asset.install(furniture,true,"res://steam.bin",digest),"Steam unavailable")
   require(not asset.install(furniture,true,"res://steam.bin",digest),"Replaced warm steam meshes")
   report["ribbons"]=furniture._stove_steam_meshes.size()
  game.settings_controls.bgm_enabled=false
  game.settings_controls.sfx_enabled=false
  for i in 1000:
   if art.head_atlas.is_ready() and art.moving_atlas.is_ready() and art.furniture_art.static_atlas.is_ready() and not game.cafe_intro.preparing:break
   await get_tree().process_frame
  require(art.head_atlas.is_ready() and art.moving_atlas.is_ready() and art.furniture_art.static_atlas.is_ready(),"unready atlas")
  seed(13017)
  game.cafe_intro.finish()
  game.settings_controls.set_show_stats(true)
  game.settings_controls.set_frame_rate(60)
  if not small:
   require(build_fixture(),"pressure setup")
   if population!=52:resize_population()
  else:
   require(game.model.place("table_set",6,5,0,[]),game.model.last_error)
   game.model.rebuild_dining_sets()
   game._rebuild_room()
   game._rebuild_furniture()
   game.model.set_operating_open(true)
   game._update_people()
   game._sync_staff_duty()
   report["setup"]=state_info()
   require(game.model._seating_pairs().size()==2,"second table failed")
   require(game.model.layout_access_issues().is_empty(),"layout issues")
  game.paused=false
  game._update_ui()
  if service:
   # Controls use the same deterministic pre-roll. Skip only presentation
   # during setup, then run the original world for 30 ticks before branching.
   art.quiet_stage=true
   Engine.max_fps=0
   guard.prepare(self)
   for n in 1410:
    art.hide()
    await RenderingServer.frame_post_draw
   guard.restore()
   art.quiet_stage=false
   art.show()
   art.queue_redraw()
   for n in 30:await RenderingServer.frame_post_draw
   report["service"]=state_info()
  if sweep:
   art.world_stage=true
   art.terrain_stage=terrain_stage
   art.separate_ground=ground_assets!=null
   limits=art.camera_zoom_limits()
   art.update_projection()
   home_zoom=art.zoom
   home_pan=art.pan_offset
   home_origin=art.origin
   sweep_tick=0
  art.stage_hide=stage_hide
  if "native" in flags:
   var component=preload("res://scripts/rendering/asset_terrain.gd")
   var path=resource_path("terrain")
   var manifest=JSON.parse_string(FileAccess.get_file_as_string("res://terrain.json"))
   var tile=preload("res://art_units.gd").TILE
   var original=art.background_cache
   require(component.select(art,false,path,manifest[path],tile)==original,"Default path changed")
   require(component.select(art,true,path,"",tile)==original,"Missing digest selected")
   art.background_cache=component.select(art,true,path,manifest[path],tile)
   if not require(art.background_cache!=original,"Terrain unavailable"):
    push_error("Failed to install asset terrain")
    get_tree().quit(2)
    return
  if job=="bake":
   if meal_test:game.paused=true
   guard.phase("offline bake")
   await capture()
   return
  if job=="Z":game.ui.hide()
  if job in ["E","V"]:
   art.quiet_stage=true
   art.hide()
   art.background_cache.hide()
   if job=="V":game.ui.hide()
 if job.left(1) in ["B","C","D","E","V"]:
  stage=Node2D.new()
  add_child(stage)
  prepare()
 if edit_probe:
  require(not full_sort,"Layout uses incremental order")
  game.ui.hide()
  layout=preload("res://layout_probe.gd").new(self)
 if web:JavaScriptBridge.eval("window.focusLog=[]; ['focus','blur','visibilitychange','resize'].forEach(e=>window.addEventListener(e,()=>focusLog.push([e,performance.now(),document.hidden,document.hasFocus(),innerWidth,innerHeight])));",true)
 Engine.max_fps=0
 DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
 RenderingServer.frame_pre_draw.connect(on_pre)
 get_tree().process_frame.connect(begin)
 guard.phase("warmup")
 print("ARM ",job)
 started=true
 for n in W:
  await RenderingServer.frame_post_draw
  if joint_probe and job=="Z":trace_web(art.live_rows())
  if n in [0,20]:print('CURRENT ',tick)
 print("WARM ",tick)
 if "sheets" in flags:
  art.frame_fallbacks.clear()
  art.frame_legacy.clear()
  art.frame_geometry=0
  art.frame_actor_us=0
  art.frame_rings=0
  art.frame_pose_calls=0
  art.frame_pose_layers=0
  art.traffic_passes=0
  art.frame_actor_passes=0
  art.frame_item_passes=0
  report["installed_start"]=[art.layout_builds,art.fixed_binds,art.live_ticks,art.dirty_updates]
  art.kitchen_passes.clear()
 var navigation_replay=OS.get_environment("LEAF_ROUTE_REPLAY")=="1"
 if navigation_replay:report["route_replay"]=[]
 var prior_paths=game.static_service_paths.size() if game else 0
 var prior_origins=game.static_service_trees.size() if game else 0
 var prior_builds=game.model.installed_routes.builds if game and game.model.installed_routes!=null else 0
 var data=[]
 var alloc=Performance.get_monitor(Performance.OBJECT_COUNT)
 initial_nodes=Performance.get_monitor(Performance.OBJECT_NODE_COUNT)
 report["start"]=Engine.get_frames_drawn()
 report["visible"]=count_visible(get_tree().root)
 report["old_visible"]=art.is_visible_in_tree() if art else false
 report["size"]=str(get_viewport().size)
 if game:report["before"]=state_info()
 var diagnostic=false
 for k in ["nocaps","nohi","noland","nodining","nostrips"]:
  if k in flags:diagnostic=true
 var phase="timing" if job in ["M","E"] else "diagnostic"
 if diagnostic or guard.fault:phase="suppression"
 elif guard.replay or job in ["V","Z"] or "photo" in flags:phase="visual"
 guard.phase(phase)
 var live_planes="planes" in flags
 var cast_frames=0
 var plane_frames=0
 var live_artist=job in ["M","Z"] and not diagnostic
 var generation=-1
 var witnessed=0
 var last=Time.get_ticks_usec()
 for n in N:
  await RenderingServer.frame_post_draw
  var now=Time.get_ticks_usec()
  if live_artist:
   # A stale draw list must not pass just because the previous scene was visible.
   high_water=maxi(high_water,game.staff_states.size()+game.model.customers.size())
   var frame=art.canvas_stream.frame_id
   if frame!=generation and art.is_visible_in_tree() and art.modulate.a>0 and not art._visible_objects.is_empty():
    var slot=art._visible_objects[n%art._visible_objects.size()]
    if slot.generation==frame and slot.is_visible_in_tree() and slot.modulate.a>0:
     witnessed+=1
   generation=frame
  if live_planes:
   if "cast" in flags and art.live_cast and art.witness_frame==generation:cast_frames+=1
   if art.is_visible_in_tree() and art.selected and art.plane_count==game.model.built_walls.size()*4 and art.fallback_count==0 and art.ribbons:
    plane_frames+=1
   else:
    guard.failures.append(n)
  if navigation_replay:
   var snapshot=[]
   for worker in game.staff_states:
    snapshot.append([worker.pos,worker.destination,worker.path,worker.index,worker.job_kind,worker.job_step,worker.job_elapsed,worker.job_token,worker.job_guest_id,worker.station_id,worker.blocked_reason])
   for guest in game.model.customers:snapshot.append([guest.id,guest.phase,guest.x,guest.z,guest.elapsed,guest.get("paid",false)])
   var digest=HashingContext.new()
   digest.start(HashingContext.HASH_SHA256)
   digest.update(var_to_bytes(snapshot))
   report.route_replay.append(digest.finish().hex_encode())
  if guard.replay:
   guard.sample(self,n)
   if live_artist and n in [0,74,149]:sample_character_layers(n)
  if joint_probe and job=="Z":trace_web(art.live_rows())
  phase_samples.append([camera_us,collect-input_us,input_us,traffic_us,depth_us,rig_us])
  data.append([now-last,pre_us-began,now-pre_us,elapsed,collect,Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME),Performance.get_monitor(Performance.OBJECT_COUNT)-alloc,OS.get_static_memory_usage(),Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)])
  if lifetime and (n%120==0 or n==N-1):
   report.lifetime.append({"tick":tick,"bytes":OS.get_static_memory_usage(),"nodes":Performance.get_monitor(Performance.OBJECT_NODE_COUNT),"rigs":roster.size(),"free":free_rigs.size(),"seats":art.seat_views.size(),"guests":game.model.customers.size(),"keys":keys_cache.size(),"misses":missing.size()})
   require(roster.size()+free_rigs.size()==pool.size(),"Leaked rig")
   require(art.seat_views.size()<=game.model.customers.size(),"Leaked seat")
  if (layout and tick-1 in layout.STEPS) or ((job in ["Z","V"] or "photo" in flags or (meal_test and job=="D")) and tick-1 in [W,W+74,W+N-1]):
   if probe:
    probe.check(self)
    if ground_assets:record_landmarks()
   var captured=get_viewport().get_texture().get_image()
   if web:
    if not report.has("captures"):report["captures"]={}
    report.captures[str(tick-1)]=Marshalls.raw_to_base64(captured.save_png_to_buffer())
   else:captured.save_png(OS.get_environment("PERF_OUTPUT")+"/"+str(tick-1)+".png")
   if sweep:
    if not report.has("cameras"):report["cameras"]=[]
    report.cameras.append([tick-1,art.zoom,str(art.origin)])
  last=now
 print("FINISH ",tick)
 report["data"]=data
 report["presentation_us"]=phase_samples
 if game and game.model.routing_enabled:
  var routes=game.model.installed_routes
  require(routes!=null,"Routing requested without an active service tick")
  if routes!=null:
   report["navigation"]={"revision":routes.topology_revision,"builds":routes.builds,"warm_builds":prior_builds,"us":routes.build_us,"pair_bytes":routes.bytes,"staff":routes.staff.reads,"service":routes.service.reads,"guest_shared":routes.guest==routes.service,"guest":0 if routes.guest==routes.service else routes.guest.reads,"fallback_searches":routes.fallback_searches,"prior_paths":prior_paths,"prior_origins":prior_origins,"old_paths":game.static_service_paths.size(),"old_origins":game.static_service_trees.size()}
 if job=="V":
  var checks=preload("res://stage_checks.gd")
  checks.ordering(self)
  if not small:checks.litter(self)
 if pause_probe:require(report.pause_events.size()==2 and not game.paused and game.animation_time>paused_at,"Service did not resume")
 if layout:
  layout.finish()
  await layout.lifecycle()
 if "sheets" in flags:
  require(art.frame_library!=null and art.traffic_passes>0 and not art.bundled,"Inactive atlas layers")
  report["installed_end"]=[art.layout_builds,art.fixed_binds,art.live_ticks,art.dirty_updates,art.fixed_nodes.size()]
  report["sheets"]={"stations":art.kitchen_passes,"poses":art.frame_pose_calls,"pose_layers":art.frame_pose_layers,"legacy":art.frame_legacy,"world_shape_builds":art.frame_geometry,"rings":art.frame_rings,"traffic":art.traffic_passes,"actors":art.frame_actor_passes,"items":art.frame_item_passes,"builds":art.frame_builds,"binds":art.frame_binds,"sorts":art.frame_sorts,"fallbacks":art.frame_fallbacks}
  report["frame_dispatch_us"]=art.frame_actor_us
 if "native" in flags:
  var candidate=art.background_cache
  report["vertical"]=[candidate.presented,candidate.rejected,candidate.pages.size()]
  require(candidate.presented>=N and candidate.rejected==0,"Terrain fallback during timing")
  art.background_cache=candidate.original
  candidate.release()
  require(candidate.pages.is_empty() and not candidate.canvas.is_valid(),"Terrain leaked")
 if live_artist:
  var installed=art.get_script()==preload("res://scripts/rendering/asset_cafe.gd")
  report["backend"]=[installed and art.live_cast,installed and art.persistent,installed and art.compiled]
  report["live_frames"]=witnessed
  require(witnessed==N,"Stale or hidden native slot")
 if "planes" in flags:
  report["decoded_bytes"]=art.decoded_bytes
  report["sprites"]=[art.sprite_bytes.size(),art.sprites.size(),art.sprite_builds,art.sprite_draws]
  if "cast" in flags:report["cast"]=[art.presented,art.original,art.reused,art.cast.size(),art.fallbacks,art.cap_hits,art.retained_world,cast_frames]
  if "bundled" in flags:report["bundled"]=[art.bundled,art.shoe_count,art.index_hits,art.index_builds,art.dry_hits,art.dry_builds,art.shadow_hits,art.shadow_builds,art.shell_hits,art.source_builds,art.source_replays]
  if "packets" in flags:report["packets"]=[art.packets_enabled,art.ellipse_geometry.reductions,art.litter_batches,art.dot_batches,art.sprite_pages.size(),art.warm_pages.size(),art.ellipse_geometry.reduced_panels,art.litter_strips.size()]
  if "compiled" in flags:report["compiled"]=[art.compiled,art.compiled_shoes,art.pose_hits,art.fast_slots,art.background_cache.grass_total,art.span_hits,art.background_cache.grass_visible]
  if "persistent" in flags:report["persistent"]=[art.persistent,art.residents.size(),art.relocations,art.batches,art.pairs,art.background_cache.total,art.background_cache.submitted,art.station_hits,art.skipped_vehicles]
  report["planes"]=[art.plane_count,art.fallback_count,art.switches,art.ribbons,plane_frames]
  require(plane_frames==N and art.plane_count>0 and art.fallback_count==0,"Unexpected plane fallback")
 report["isolated"]=stage_hide
 report["actors"]=high_water
 if sweep:
  var camera_hash=HashingContext.new()
  camera_hash.start(HashingContext.HASH_SHA256)
  camera_hash.update(camera_path.to_byte_array())
  report["camera_digest"]=[camera_path.size(),camera_hash.finish().hex_encode()]
  report["range"]=[min_zoom,max_zoom,limits.x,limits.y]
  if wide or tour:require(is_equal_approx(min_zoom,limits.x) and is_equal_approx(max_zoom,limits.y),"Incomplete zoom coverage")
 if ground_assets:report["ground_changes"]=ground_assets.toggles
 if terrain:report["terrain"]=[terrain.page_count,terrain.tiles,terrain.bytes]
 if world:
  report["world"]=world.stats()
  require(world.outside==0,"Camera exceeded loaded world extent")
  require(world.changes>W+N-3 and world.chunks>1,"Camera path did not exercise chunks")
 if art and job in ["V","E"]:
  var coverage=game.interaction.manual_cleanup.coverage
  report["seated"]=[art.seat_reuses,art.seat_views.size()]
  report["item_index_rebuilds"]=art.slot_rebuilds
  report["litter"]=[coverage.builds,coverage.reuses,coverage.cache.size(),coverage.rejects]
 if painter:
  report["painter"]={"full":full_sort,"moves":painter.crossings,"adds":painter.inserts,"retired":painter.removes,"comparisons":painter.comparisons,"usec":sort_usec,"shared":shared,"solves":pose_solves}
 report["contact"]=[stages,overlay_rows,meal_checks,spoon_error,reach_error]
 report["direct_skips"]=direct_skips
 report["info"]=[actions,missing,checked,miss_pose,roster.size(),skips]
 report["node_delta"]=Performance.get_monitor(Performance.OBJECT_NODE_COUNT)-initial_nodes
 report["end_visible"]=count_visible(get_tree().root)
 report["layers"]=layers.size()
 if game:report["after"]=state_info()
 report["adapter"]=RenderingServer.get_video_adapter_name()
 report["driver"]=RenderingServer.get_current_rendering_driver_name()
 report["renderer"]=RenderingServer.get_current_rendering_method()
 report["display"]=DisplayServer.get_name()
 report["engine"]=Engine.get_version_info()
 guard.finish(report)
 require(guard.failures.is_empty(),"Hidden presentation")
 report["errors"]=errors
 if web:
  report["browser"]=JSON.parse_string(JavaScriptBridge.eval("JSON.stringify({focusLog,visibility:document.visibilityState,focused:document.hasFocus(),dpr:devicePixelRatio,ua:navigator.userAgent,width:innerWidth,height:innerHeight})",true))
  print("SEND")
  var body=JSON.stringify(report)
  JavaScriptBridge.eval("window.receipt=''",true)
  for i in range(0,body.length(),1800):
   JavaScriptBridge.eval("window.receipt+="+JSON.stringify(body.substr(i,1800)),true)
  JavaScriptBridge.eval("fetch('/result',{method:'POST',body:window.receipt});",true)
 else:
  FileAccess.open(OS.get_environment("PERF_OUTPUT")+"/result.json",FileAccess.WRITE).store_string(JSON.stringify(report))
  if game:game.queue_free()
  await get_tree().process_frame
  get_tree().quit(1 if guard.fault else (0 if errors.is_empty() else 3))

# Match Independent's controller populations. These are synthetic
# contention workloads with live independent positions, jobs and custody.
func resize_population():
 var c={13:[2,2,1,1,7],26:[3,4,3,1,15],104:[20,29,24,1,30]}[population]
 var wanted={"chef":c[0],"waiter":c[1],"cleaner":c[2],"cashier":c[3]}
 var m=game.model
 m.customers.resize(c[4])
 m.cooks=c[0]
 m.waiters=c[1]
 m.cleaners=c[2]
 m.cashiers=c[3]
 m.duty_targets=wanted.duplicate()
 m.duty_counts=wanted.duplicate()
 for i in range(game.staff_states.size()-1,-1,-1):
  var w=game.staff_states[i]
  if wanted[w.role]>0:wanted[w.role]-=1
  else:
   w.node.queue_free()
   game.staff_states.remove_at(i)
 game._update_people()
 game._sync_staff_duty()
 game._sync_service_guests()
 game.idle_home_revision=-1
 require(game.staff_states.size()+m.customers.size()==population,"Incorrect live population")
 report["population"]=state_info()

func build_fixture()->bool:
 # Same retained control construction order and values; no business shortcuts.
 game.cafe_intro.finish()
 game.paused = true;game.model.coins = 10000000
 game.model.items = game.model.items.filter(func(item):return item.kind not in ["table","chair"])
 while not game.model.next_parcel().is_empty():
  if not require(game.model.expand(),"Expansion: " + game.model.last_error): return false
 var cells = []
 for z in [3,6,9,12,15]:
  for x in [2,5,11]: cells.append(Vector2i(x,z))
 for z in [3,6,9,12,15]: cells.append(Vector2i(14,z))
 for z in [3,6,9,12,15]: cells.append(Vector2i(17,z))
 for x in [2,5,11,14,17]: cells.append(Vector2i(x,0))
 for index in REQUESTED.seats:
  if not require(game.model.place("table_set",cells[index].x,cells[index].y,(1+index%3 if meal_test and index>=3 and index<15 else 0),[]),"Seat setup: " + game.model.last_error): return false
 for pos in [Vector2i(13,1),Vector2i(15,1)]:
  if not require(game.model.place("stove",pos.x,pos.y,0,[]),"Stove setup: " + game.model.last_error): return false
 for item in game.model.items:
  if item.kind=="register":
   if not require(game.model.move(int(item.id),7,7,0,[]),"Register setup: " + game.model.last_error): return false
 game.model.rebuild_dining_sets();game.model._notify();game._rebuild_room();game._rebuild_furniture();game._update_people();game._sync_staff_duty()
 report["layout_access_issues"] = game.model.layout_access_issues()
 if not require(report.layout_access_issues.is_empty(),"Layout contains inaccessible station/seat"): return false
 var reachable = 0
 for pair in game.model._seating_pairs():
  if not game.model.guest_access_for(int(pair.chair_id),true,Vector2(-1.5,12.5),12.5,int(pair.table_id)).is_empty(): reachable += 1
 report["reachable_seats"] = reachable
 if not require(reachable==REQUESTED.seats,"Not all seating routes reachable"): return false
 for role in ["chef","chef","waiter","waiter","waiter","cleaner","cleaner"]:
  if not require(game.model.hire_staff(role),"Staff setup: " + game.model.last_error): return false
 game.model.cooks = 6;game.model.waiters = 8;game.model.cleaners = 7
 game.model.duty_targets = {"chef":6,"waiter":8,"cleaner":7,"cashier":1};game.model.duty_counts = game.model.duty_targets.duplicate()
 game._update_people();game._sync_staff_duty()
 game.model.customers.clear();game.model.outside_queue.clear();game.model.operating_open = true
 for batch in int(ceil(REQUESTED.guests/2.0)):
  game.model._spawn_walkers(mini(2,REQUESTED.guests-game.model.customers.size()))
  for guest in game.model.customers:
   var chair = game.model.get_item(int(guest.chair_id));var table = game.model.get_item(int(guest.table_id))
   guest.phase = "ordering";guest.elapsed = 0.0;guest.duration = game.model.ORDER_TAKING_SECONDS;guest.x = chair.x+.5;guest.z = chair.z+.5
   guest.seated = true;guest.admitted = true;guest.waiting = false;guest.route = [];guest.route_index = 0;guest.heading = Vector2(table.x-chair.x,table.z-chair.z);guest.dismounting = false
 if not require(game.model.customers.size()==REQUESTED.guests,"Population setup failed"): return false
 game.model.operating_open = false
 game.model.first_guest_pending = false;game._sync_service_guests();game._update_people()
 for z in range(18):
  for x in range(18):
   if game.floor_tasks.messes.size()<REQUESTED.litter: game.floor_tasks.spawn(Vector2i(x,z),"banana" if (x+z)%2==0 else "crumbs")
 if not require(game.floor_tasks.messes.size()==REQUESTED.litter,"Litter spawn setup failed"): return false
 var traffic = game.illustration.road_traffic
 while traffic.cars.size()<REQUESTED.cars:
  var index = traffic.cars.size();traffic.cars.append({"position":Vector2(traffic.LANES[index%2],-65.0+fmod(index*19.0,140.0)),"direction":1 if index%2==0 else -1,"color":"a2b3b3"})
 game.illustration.zoom = 1.0;game.illustration.pan_offset = Vector2.ZERO;game.illustration.update_projection(false)
 report["setup"] = {"customers":game.model.customers.size(),"staff":game.staff_states.size(),"roster":game.model.staff_roster(),"items":game.model.items.size(),"tables":game.model._seating_pairs().size(),"litter":game.floor_tasks.messes.size(),"ambient_cars":traffic.cars.size(),"width":game.model.width,"depth":game.model.depth,"operating_open":false,"road_visible":traffic.road_visible(game.illustration.origin,game.illustration.tile,game.illustration.render_view_rect())}
 return require(report.setup=={"customers":30,"staff":22,"roster":{"cashier":1,"chef":6,"cleaner":7,"waiter":8},"items":game.model.items.size(),"tables":30,"litter":12,"ambient_cars":64,"width":18,"depth":18,"operating_open":false,"road_visible":true},"Setup differs from retained high-load fixture")

func query(key: String) -> String:
 return str(JavaScriptBridge.eval("new URLSearchParams(location.search).get(" + JSON.stringify(key) + ")"))




var began=0
func begin():began=Time.get_ticks_usec()
var order=[]
var painter
var full_sort=false
var legacy_ties=false
var solved={}
var shared=0
var sort_usec=0
var epoch={}
var free_rigs=[]
var stale=[]
var pose_solves=0
var pool=[]
var high_water=0
var missing={}
var checked=0
var miss_pose=0
var actions={}
var atlas_bytes=0
var settled={}
var validation_poses={}
var reused_rows={}
var direct_skips=0
var reuse_enabled=false
var landmark_pose={}

# Captures only. Use actual solved joints and sprite transforms, never
# inferred centers from the rendered colors. Occlusion is kept in crops.
func record_landmarks():
 var points=[]
 var viewport=get_viewport().get_visible_rect()
 for id in roster:
  if not landmark_pose.has(id):continue
  var v=landmark_pose[id]
  var matrix=roster[id][0].get_global_transform_with_canvas()
  var unit=matrix.x.length()
  for label in v[1]:
   var center=matrix*v[1][label]
   if not viewport.has_point(center):continue
   points.append([label,id,center.x,center.y,unit,v[0]])
 for id in roster:
  var node=roster[id][17]
  if node.is_visible_in_tree():
   var at=node.get_global_transform_with_canvas().origin
   if viewport.has_point(at):points.append(["ring",id,at.x,at.y,art.zoom,[]])
 for layer in order:
  var kind="furniture"
  if layer[1].begins_with("built_wall") or layer[1].begins_with("opening_frame"):kind="wall"
  elif layer[1].begins_with("item"):
   var item=game.model.get_item(int(layer[1].trim_prefix("item")))
   if item.get("kind","")=="stove":kind="stove"
  elif not layer[1].begins_with("chair_back"):continue
  var n=layer[2]
  if not n is Sprite2D:continue
  var at=n.get_global_transform_with_canvas()*n.get_rect().get_center()
  if viewport.has_point(at):points.append([kind,layer[1],at.x,at.y,art.zoom,[]])
 if terrain:
  for tile in terrain.root.get_children():
   var rect=tile.get_global_transform_with_canvas()*tile.get_rect()
   if not viewport.intersects(rect):continue
   var mid=rect.intersection(viewport).get_center()
   for edge in [Vector2(rect.end.x,mid.y),Vector2(mid.x,rect.end.y)]:
    if viewport.has_point(edge):points.append(["terrain",str(tile.get_index()),edge.x,edge.y,art.zoom,[]])
 if not report.has("landmarks"):report["landmarks"]={}
 report.landmarks[str(tick-1)]=points

var skips=0
var count=52
var keys_cache={}
var repair_alpha=false
func decode(bytes,transparent=true):
 var im=Image.new()
 var err=im.load_png_from_buffer(bytes)
 require(err==OK,"Invalid atlas")
 if repair_alpha and transparent:preload("res://straight_alpha.gd").convert(im)
 atlas_bytes+=im.get_data_size()
 var texture=ImageTexture.create_from_image(im)
 if probe:probe.images[texture]=im
 return texture

func prepare():
 repair_alpha=alpha_probe or job=="V" and OS.get_environment("LEAF_CHECK_ALPHA")=="1"
 report["premul_parts"]=premul_parts
 report["repair_alpha"]=repair_alpha
 if job=="V":probe=preload("res://presented_probe.gd").new()
 legacy_ties=OS.get_environment("LEAF_FULL_SORT")=="legacy"
 full_sort=legacy_ties or OS.get_environment("LEAF_FULL_SORT")=="1"
 report["legacy_ties"]=legacy_ties
 painter=preload("res://persistent_painter.gd").new(stage)
 var path="res://arch.bin"
 if meal_test:path="res://meal.bin"
 elif service:path="res://service.bin"
 elif small:path="res://small.bin"
 if sweep:path="res://shift.bin" if service else "res://world.bin"
 if terrain_stage:path="res://"+("joint" if joint_probe else ("wide" if wide else "land"))+("_live.bin" if service else ".bin")
 if ground_assets:path=resource_path("ground_scene")
 if population!=52:path="res://land"+str(population)+".bin"
 var f=FileAccess.open(path,FileAccess.READ)
 var bundle=f.get_var()
 if "apron" in flags:preload("res://wall_apron.gd").prepare(self,bundle)
 layers=bundle[0]
 if sweep:world=ProjectedWorld.new(stage,bundle[5],bundle[6])
 var static_textures=[]
 if terrain_stage:
  terrain=preload("res://land_view.gd").new()
  if "unlit" in flags:terrain.material.light_mode=CanvasItemMaterial.LIGHT_MODE_UNSHADED
  if "sharp" in flags:
   require(premul_parts and not probe and not "unlit" in flags,"Requires premultiplied gameplay textures")
   terrain.material=preload("res://scripts/rendering/asset_frames.gd").magnification_filter(true)
  if probe:probe.premultiplied=terrain.material
  terrain.install(self,FileAccess.open("res://terrain_live.bin" if service else "res://terrain.bin",FileAccess.READ))
  if "clear" in flags:
   RenderingServer.set_default_clear_color(terrain.backdrop.color)
   terrain.backdrop.hide()
  if "noland" in flags:terrain.root.hide()
  static_textures=terrain.load_pages(self,bundle[7])
 for layer in layers:
  var sprite=Sprite2D.new()
  stage.add_child(sprite)
  sprite.centered=false
  sprite.position=layer[2]
  if terrain:terrain.bind(sprite,layer[3],static_textures,false)
  else:sprite.texture=decode(layer[3],layer[0]!=-999)
  if world:world.install(sprite,layer)
  if "split" in flags and layer[1]=="exterior":sprite=select_exterior(sprite,path)
  order.append([layer[0],layer[1],sprite,order.size()])
 cells=bundle[2]
 for page in bundle[1]:pages.append(decode(page))
 for k in cells:
  var t=AtlasTexture.new()
  t.atlas=pages[cells[k][0]]
  t.region=cells[k][1]
  t.filter_clip=true
  bank[k]=t
 for spec in bundle[4]:
  var sprite=Sprite2D.new()
  sprite.centered=false
  stage.add_child(sprite)
  if premul_parts:sprite.material=terrain.material
  cars.append(sprite)
  order.append([-998,"car%03d"%cars.size(),sprite])
 update_cars(bundle[4])
 if not full_sort:
  for fixed in order:painter.place(fixed[2],fixed[0],fixed[1])
 if job=="B":
  if full_sort:depth_sort(order)
  return
 if job!="E":
  var stream=f.get_var()
  frames=stream[0]
  car_frames=stream[1]
  seconds=stream[2]
 if population!=52:count=population
 if details:load_detail()
 if ground_assets:ground_assets.install(self)
 if dining_detail:preload("res://dining_detail.gd").new().install(self)
 if small:count=game.staff_states.size()+8
 if job.length()>1:count=int(job.substr(1))

 for i in count*2+(32 if sweep else 0):
  var root=Node2D.new()
  stage.add_child(root)
  root.hide()
  var rig=[root]
  for j in 16:
   var part
   if fixed_caps and (j+1) in [2,3,5,9,10,12]:
    part=preload("res://limb_patch.gd").new()
    part.mouse_filter=Control.MOUSE_FILTER_IGNORE
   else:
    part=Sprite2D.new()
    part.centered=false
   if premul_parts:part.material=terrain.material
   root.add_child(part)
   rig.append(part)
  var ring=Sprite2D.new()
  if premul_parts:ring.material=terrain.material
  ring.centered=false
  stage.add_child(ring)
  ring.hide()
  rig.append(ring)
  pool.append(rig)
  free_rigs.push_front(rig)
 report["rgba_bytes"]=atlas_bytes
 report["rig_nodes"]=pool.size()*18

# Reference comparator. No attempt to treat y-sort as equivalent.
func depth_sort(seq):
 # Identical keys occur on neighboring slices of one opening. Preserve
 # the recorded production sequence, even when dynamic admissions change.
 seq.sort_custom(func(a,b):
  if not is_equal_approx(a[0],b[0]):return a[0]<b[0]
  if a[1]!=b[1]:return a[1]<b[1]
  return not legacy_ties and a.size()==4 and b.size()==4 and a[3]<b[3])
 for i in seq.size():
  if seq[i][2].z_index!=i:seq[i][2].z_index=i

func show_part(n,key,at,theta=0.0,mult=1.0,color=Color.WHITE):
 if not bank.has(key):
  missing[key]=true
  n.hide()
  return
 n.visible=true
 var detailed=magnified and detail_bank.has(key)
 var source=detail_bank[key] if detailed else bank[key]
 if n.texture!=source:
  n.texture=source
  n.offset=-detail_cells[key] if detailed else -cells[key][2]
 var transform=Transform2D(theta,Vector2(mult,1)*(.5/DETAIL if detailed else .5),0,at)
 if not terrain or n.transform!=transform:n.transform=transform
 if premul_parts and color.a!=1.0:color=Color(color.r*color.a,color.g*color.a,color.b*color.a,color.a)
 if n.self_modulate!=color:n.self_modulate=color

func segment(n,key,a,b,tint):
 var d=b-a
 if fixed_caps:
  if not bank.has(key):
   missing[key]=true
   n.hide()
   return
  if magnified:n.pose(detail_bank[key],detail_cells[key],a,d,Color(tint),2.0*DETAIL)
  else:n.pose(bank[key],cells[key][2],a,d,Color(tint),2.0)
  return
 show_part(n,key,a,d.angle(),d.length()*.1,Color(tint))

# Each preallocated rig owns root, shadow, far arm/leg/shoe, near leg,
# torso, near shoe, clothing, two near arm segments, prop, shaft, head,
# bubble, brush, pan and a separately ordered ground ring.
func animate(list):
 if details and magnified!=(art.zoom*art.ui_scale>2.0):
  magnified=not magnified
  settled.clear()
  reused_rows.clear()
 var seq=order.duplicate() if full_sort else []
 solved.clear()
 var bodies=0
 var exterior_count=0
 if job=="V":
  if joint_probe:trace_web(list)
  if joint_probe and not tour:pass # pan uses the matching live Z digest instead of the zoom trace
  elif list.size()!=frames[tick].size():
   if miss_pose<3:print("ROW COUNT ",tick," ",list.size()," ",frames[tick].size())
   miss_pose+=1
  else:
   for j in list.size():
    checked+=1
    if list[j]!=frames[tick][j]:
     if miss_pose<3:print("FIRST DIFF ",tick," ",list[j]," vs ",frames[tick][j])
     miss_pose+=1
 for copy in (1 if art else ceili(count/52.0)):
  for row in list:
   var o=row[7]
   var overlay=o.get("reach_overlay",false)
   var id=str(copy)+row[0]
   if overlay and (job.begins_with("C") or epoch.get(id,-1)!=tick):continue
   if not overlay and sweep and row[0].begins_with("outside/"):
    exterior_count+=1
   elif not overlay:
    if bodies>=count:continue
    bodies+=1
   var body_id=id
   if overlay:id+=":reach"
   epoch[id]=tick
   if not roster.has(id):
    if free_rigs.is_empty():
     require(false,"Fixture exceeded the rig capacity")
     return
    roster[id]=free_rigs.pop_back()
   var r=roster[id]
   r[0].show()
   var placement=world.to_world*row[1] if world else row[1]
   if not terrain or r[0].transform!=placement:r[0].transform=placement
   if copy:r[0].position+=Vector2(24,14)
   var t0=Time.get_ticks_usec()
   if full_sort:seq.append([row[8],row[9],r[0]])
   else:painter.place(r[0],row[8],row[9])
   sort_usec+=Time.get_ticks_usec()-t0
   if row[6] and not overlay:
    var ring=r[17]
    show_part(ring,"ring",Vector2.ZERO)
    ring.transform=preload("res://scripts/rendering/illustrated_cafe.gd").StaffGroundRing.placement(row[1].origin,clock,row[1].x.length()).scaled_local(Vector2.ONE/(cells["ring"][3] if cells["ring"].size()==4 else 40.0))
    if world:ring.transform=world.to_world*ring.transform
    t0=Time.get_ticks_usec()
    if full_sort:seq.append([-997,id,ring])
    else:painter.place(ring,-997,id)
    sort_usec+=Time.get_ticks_usec()-t0
   var moving=row[4]
   var phase=row[5]
   if job.begins_with("C"):
    moving=true
    phase=fmod(tick/38.0+bodies*.17,1.0)
    o={"shirt":o.shirt,"blink":o.blink,"chef_hat":o.chef_hat,"action":"idle"}
   actions[o.action]=actions.get(o.action,0)+1
   if not moving and o.action in ["ordering","standby","idle"] and o.payload=="none" and o.tool=="none":
    # stage_seated only mutates progress, unused reach, blink and projection
    # in place. A changed pose always receives a fresh row. Never apply
    # identity reuse to staff, payloads, dismounts or split reaches.
    if reuse_enabled and not row[6] and o.action=="ordering" and not o.has("drink_pickup") and not overlay and not o.get("hide_reach",false):
     var prior=reused_rows.get(id)
     if prior!=null and is_same(prior[0],row) and prior[1]==o.blink:
      if job=="V":
       var trial=solver.solve(stage,Vector2.ZERO,row[2],row[3],moving,phase,row[6],false,o)
       require(validation_poses[id]==trial,"Invalid seated row reuse")
      direct_skips+=1
      skips+=1
      continue
     reused_rows[id]=[row,o.blink]
    elif reuse_enabled:reused_rows.erase(id)
    var sig=o.duplicate()
    sig.erase("progress")
    # The seated ordering pose has no hand target. Projection roundoff
    # in its unused table reach must not invalidate the entire rig.
    if not row[6] and o.action=="ordering" and not o.has("drink_pickup"):
     sig.erase("reach")
    var token=[row[2],row[3],row[5],sig]
    if job=="V":
     var oracle=solver.solve(stage,Vector2.ZERO,row[2],row[3],moving,phase,row[6],false,o)
     if settled.get(id)==token:require(validation_poses[id]==oracle,"Invalid settled pose reuse")
     validation_poses[id]=oracle
    if settled.get(id)==token:
     skips+=1
     continue
    settled[id]=token
   else:
    settled.erase(id)
    if reuse_enabled:reused_rows.erase(id)
   # The reach and body differ only in which solved pieces they display.
   var p
   if overlay and solved.has(body_id):
    p=solved[body_id]
    shared+=1
    if meal_test or job=="V":
     var control=solver.solve(stage,Vector2.ZERO,row[2],row[3],moving,phase,row[6],false,o)
     require(p==control,"Divergent reach pose")
   else:
    p=solver.solve(stage,Vector2.ZERO,row[2],row[3],moving,phase,row[6],false,o)
    pose_solves+=1
    if o.get("hide_reach",false):solved[body_id]=p
   var x=p[0]
   var legs=p[1]
   if job=="V" and ground_assets:
    var marks={}
    if not overlay:
     marks={"hip":x+legs.near_hip,"far_hip":x+legs.far_hip,"far_shoulder":x+p[4],
      "ankle":x+legs.near_foot,"collar":p[9],"clothing":x}
    if not o.get("hide_reach",false):
     marks["shoulder"]=x+p[2]
     marks["hand"]=x+p[3]
     if p[10].has("elbow") and p[10].get("use_near",true):marks["elbow"]=x+p[10].elbow
    landmark_pose[id]=[[row[2],row[3],o.get("mirror",1),o.action,o.payload,o.tool,o.shirt],marks]
   var key=[row[2],row[3],row[6],row[7].shirt,row[7].blink,row[7].chef_hat,row[7].action,row[7].payload,row[7].tool,p[6]]
   if not keys_cache.has(key):keys_cache[key]=parts(row)
   var assets=keys_cache[key]
   if meal_test and overlay:overlay_rows+=1
   if not overlay:
    show_part(r[1],"shadow",Vector2.ZERO)
    segment(r[2],"af",x+p[4],x+p[5],p[7])
    segment(r[3],"lf",x+legs.far_hip,x+legs.far_foot,"938b6c")
    show_part(r[4],"sf",x+legs.far_foot,legs.far_axis.angle())
    segment(r[5],"ln",x+legs.near_hip,x+legs.near_foot,"a19774")
    show_part(r[6],assets[1],x)
    show_part(r[7],"sn",x+legs.near_foot,legs.near_axis.angle())
    show_part(r[8],assets[2],x)
    show_part(r[13],assets[0],p[9])
    if o.action=="ordering":
     var bounds=solver.head_bounds(row[2],false,false)
     var mirror=float(o.get("mirror",1))
     var pos=Vector2((x.x+bounds.get_center().x)*mirror+32,x.y+bounds.position.y-7)
     show_part(r[14],"bubble",pos*Vector2(mirror,1),0,mirror)
    else:r[14].hide()
   if meal_test and o.action=="eating" and not p[12].is_empty():
    var meal=p[12]
    stages[meal.stage]=stages.get(meal.stage,0)+1
    if o.get("hide_reach",false) or (overlay and not meal.over_table):
     for j in [9,10,11,12,15,16]:r[j].hide()
     continue
    if meal.use_near or overlay:
     segment(r[10],"an" if meal.use_near else "af",x+meal.shoulder,x+meal.hand,p[6] if meal.use_near else p[7])
    var shaft=meal.tip-meal.hand
    var spoon=r[11]
    show_part(spoon,"bite"+str(meal.bite if meal.loaded else -1),x+meal.hand,shaft.angle(),1,Color(1,1,1,meal.presence))
    var actual=spoon.global_transform*Vector2(16,0)
    spoon_error=maxf(spoon_error,actual.distance_to(r[0].global_transform*(x+meal.tip)))
    reach_error=maxf(reach_error,float(meal.plate_reach_error))
    meal_checks+=1
    continue
   if o.get("hide_reach",false):
    for j in [9,10,11,12,15,16]:r[j].hide()
   else:
    var elbow=p[10].get("elbow",p[2]) if p[10].get("use_near",true) else p[2]
    if elbow!=p[2]:segment(r[9],"an",x+p[2],x+elbow,p[6])
    else:r[9].hide()
    segment(r[10],"an",x+elbow,x+p[3],p[6])
    if o.get("tool","none")!="none" or o.get("payload","none")!="none":show_part(r[11],assets[3],x+p[3])
    else:r[11].hide()
    if not p[11].is_empty():
     r[11].hide()
     segment(r[12],"lf",x+p[11].shaft_top,x+p[11].brush,"aa9161")
     show_part(r[15],"brush",x+p[11].brush,p[11].axis.angle())
     if o.action=="sweeping":show_part(r[16],"pan",x+p[11].pan,p[11].axis.angle())
     else:r[16].hide()
    else:
     for j in [12,15,16]:r[j].hide()
 stale.clear()
 for id in roster:
  if epoch[id]==tick:continue
  var rig=roster[id]
  for node in rig:node.hide()
  if not full_sort:
   painter.retire(rig[0])
   painter.retire(rig[17])
  stale.append(id)
 for id in stale:
  free_rigs.append(roster[id])
  roster.erase(id)
  epoch.erase(id)
  settled.erase(id)
  reused_rows.erase(id)
  landmark_pose.erase(id)
  validation_poses.erase(id)
 if full_sort:
  var sort_start=Time.get_ticks_usec()
  depth_sort(seq)
  sort_usec+=Time.get_ticks_usec()-sort_start
 elif job=="V" or meal_test:
  require(painter.valid(),"Painter order diverged")
 if world:world.peak_exterior=maxi(world.peak_exterior,exterior_count)
 high_water=maxi(high_water,bodies)

# Replay only. Exercise the actual completed child commands in painter order.
# This is a local alpha/attachment probe, not a pointer lifecycle test.
func sample_character_layers(n):
 var images={}
 var samples=[]
 for slot in art._visible_objects:
  if slot.appearance.is_empty() or slot.appearance[0][0]!="character":continue
  var frame=slot.get_global_transform_with_canvas()
  var hits=[]
  for point in [Vector2(0,-39),Vector2(-7,-24),Vector2(7,-24),Vector2(0,-18),Vector2(0,0),Vector2(32,-40)]:
   hits.append(art.character_pick_geometry._node_hit(slot,frame*point,1.0,images))
  var contacts=[]
  for contact in slot.contacts:
   var record=contact.duplicate()
   record.erase("native_owner")
   contacts.append(hash(record))
  samples.append([slot.draw_order,slot.appearance[0][2],slot.appearance[0][3],hits,contacts])
 if not report.has("layer_samples"):report["layer_samples"]={}
 report.layer_samples[str(n)]=samples
