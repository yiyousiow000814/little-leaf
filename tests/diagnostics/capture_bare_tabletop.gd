extends SceneTree
# Test-only player-facing witness. No Main hook or persistent player saves.
const D=preload("res://scripts/gameplay/dining_placement.gd")
const Sets=preload("res://scripts/gameplay/cafe_dining_sets.gd")
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const Fresh=preload("res://scripts/minimal_start.gd")
const Water=preload("res://scripts/rendering/asset_plain_water.gd")
class Fixture extends "res://scripts/main.gd":
 var save_attempts=0
 func _load_startup():
  save_writes_suppressed=true
  fresh_start=false
  Fresh.apply(model)
  model.operating_open=false
  paused=true
 func _save():
  save_attempts+=1
  return true
var game
var view
var table_id=-1
var receipt={}
var failures:Array[String]=[]
var marks=[]
var captures=[]
var payouts=[]
var mode=OS.get_environment("LL_633_MODE")
var lane=OS.get_environment("LL_633_LANE")
var out=OS.get_environment("LL_633_OUTPUT")
var serial=0
var screenshot_bytes=0
var first_frame_usec=0
func _initialize():run.call_deferred()
func check(good:bool,why:String):
 if not good and why not in failures:
  failures.append(why)
  printerr("TABLE_VISUAL_FAIL ",why)
func settle(n=5):
 for i in n:
  await process_frame
  await RenderingServer.frame_post_draw
func time_ms()->float:return (Time.get_ticks_usec()-first_frame_usec)/1000.0
func phase(label:String,extra={}):
 var row={"stage":label,"wall_ms":time_ms(),"engine_frame":Engine.get_process_frames(),"animation_time":game.animation_time}
 row.merge(extra,true)
 marks.append(row)
 print("TABLE_VISUAL_PHASE ",JSON.stringify(row))
func xy(p:Vector2)->Array:return [p.x,p.y]
func table()->Dictionary:return game.model.get_item(table_id)
func ground_center()->Vector2:
 var t=table()
 return Vector2(float(t.x)+.5,float(t.z)+.5)
func body_scale()->float:return view.ui_scale*view.zoom
func pixel(local:Vector2)->Vector2:return view.get_global_transform_with_canvas()*(view.iso(ground_center().x,ground_center().y)+local*body_scale())
func snap(name:String,rect:Rect2i):
 # Observe the actually presented native pixels. Crops are integer, not resized.
 var frame=root.get_texture().get_image()
 var full=Rect2i(Vector2i.ZERO,frame.get_size())
 check(full.encloses(rect),"capture crop must be entirely in current framebuffer "+name)
 if not failures.is_empty():return
 var src=frame.get_region(rect) if rect!=full else frame
 var data=src.save_png_to_buffer()
 screenshot_bytes+=data.size()
 check(data.size()>0 and data.size()<=3*1024*1024 and screenshot_bytes<=12*1024*1024,"private PNG byte limit")
 if not failures.is_empty():return
 var path=out.path_join(name+".png")
 var f=FileAccess.open(path,FileAccess.WRITE)
 check(f!=null,"write actual framebuffer "+name)
 if f==null:return
 f.store_buffer(data);f.close()
 var ctx=HashingContext.new();ctx.start(HashingContext.HASH_SHA256);ctx.update(data)
 captures.append({"file":name+".png","file_sha256":ctx.finish().hex_encode(),"viewport":xy(Vector2(frame.get_size())),
  "crop":[rect.position.x,rect.position.y,rect.size.x,rect.size.y],"table_center":xy(pixel(Vector2.ZERO)),
  "turn":int(table().rot),"scale":body_scale(),"zoom":view.zoom,"pan":xy(view.pan_offset),
  "painted_frame":Engine.get_process_frames(),"atlas_generation":view.canvas_stream.frame_id,
  "live_world":view.live_world,"editing":game.editing})
func frame_rect()->Rect2i:return Rect2i(Vector2i.ZERO,Vector2i(root.get_visible_rect().size))
func fixed_crop(delta:Vector2,size:Vector2i)->Rect2i:return Rect2i(Vector2i((pixel(Vector2.ZERO)+delta).round()),size)
func aim(at:Vector2,wanted_scale:float,local=Vector2.ZERO):
 view.update_projection()
 view.zoom=wanted_scale/maxf(.00001,view.ui_scale)
 view.update_projection()
 view.pan_offset+=at-pixel(local)
 view.update_projection()
 await settle(6)
 check(absf(body_scale()-wanted_scale)<.005,"specific camera scale was not reachable within the real camera limits")
func turn_at(cell:Vector2i,turn:int):
 game._cancel_selection()
 if not game.editing:game._toggle_edit()
 check(game.editing,"normal Decorate entered")
 check(game.model.move(table_id,cell.x,cell.y,turn),"ordinary legal table and chair move "+str(turn)+": "+game.model.last_error)
 var group=game.model.dining_set_for(table_id)
 check(not group.is_empty() and group.variant=="oak_single" and int(group.rot)==turn,"ordinary Basic Oak pair record")
 if not group.is_empty():
  var ch=game.model.get_item(int(group.seat_id))
  check(not ch.is_empty() and Vector2i(ch.x,ch.z)==cell+Sets.DIRECTIONS[turn],"one matching physical chair")
 game._rebuild_furniture();game._update_ui();game._toggle_edit()
 await settle()
 check(not game.editing,"valid move committed normally")
func is_live():
 check(view.live_world and view._live_supported(),"active retained Play presenter, not a fallback or Decorate")
 if lane=="candidate":
  var cell=view.dining_cell({"type":"item","entry":table()})
  check(cell!=null and cell.texture==Furniture.static_atlas.texture,"candidate reads the actual bare stock atlas table")
func strip():
 # Exact normal art-unit sampling; match logical camera and the same crop for both lanes.
 for turn in 4:
  await turn_at(Vector2i(3,3),turn)
  await aim(Vector2(680,510),1.0)
  is_live()
  check(game.model.customers.is_empty() and not view._visible_meals.has(table_id),"physical empty table")
  snap("basic-oak-t%d"%turn,fixed_crop(Vector2(-94,-91),Vector2i(188,156)))
  if turn==0:snap("basic-oak-normal-full",frame_rect())
 receipt["strip_scale"]="physical 1 screen pixel per art unit, not screenshot enlargement"
func click(point:Vector2):
 root.warp_mouse(point)
 await process_frame
 for down in [true,false]:
  var e=InputEventMouseButton.new()
  e.position=point;e.global_position=point;e.button_index=MOUSE_BUTTON_LEFT;e.pressed=down
  root.push_input(e,true);await process_frame
 await settle(2)
func close_pair():
 await turn_at(Vector2i(3,0),0)
 await aim(Vector2(970,630),6.0)
 is_live()
 snap("basic-oak-close-play",frame_rect())
 game._toggle_edit()
 await settle()
 check(game.editing and not view.live_world,"close editor actually uses its picking route")
 await aim(Vector2(970,630),6.0)
 # Capture selection controls separately. Do not draw any cursor or guides into the raw gameplay crop.
 var top=pixel(Vector2(0,-27))
 var old_stem:Vector2=D.layout(Vector2(Sets.DIRECTIONS[0])).vase+Vector2(0,-14)
 var hole=pixel(old_stem)
 var state_before=JSON.stringify([game.model.items,game.model.dining_sets,game.model.coins,game.model.revision], "",true,true)
 await click(top)
 check(game.selected_id==table_id and game.compact_ui._selected_wall_key()=="","visible top owns click")
 receipt["wood_pick"]={"pointer":xy(top),"selected_table_id":int(game.selected_id),"wall":game.compact_ui._selected_wall_key()}
 snap("basic-oak-close-wood-pick",frame_rect())
 game._cancel_selection()
 await click(hole)
 var wall:String=game.compact_ui._selected_wall_key()
 if lane=="candidate":
  check(game.selected_id<0 and wall.begins_with("x:"),"transparent old stem location selects back wall, not ghost table or empty space")
 else:
  # Baseline capture is also useful if an occluder made the old stem unpickable
  # on the actual baseline. Report, don't manufacture an old click.
  receipt["baseline_stem_picked_table"]=game.selected_id==table_id
 check(state_before==JSON.stringify([game.model.items,game.model.dining_sets,game.model.coins,game.model.revision], "",true,true),"picks preserve layout, money and authority")
 receipt["old_stem_pick"]={"pointer":xy(hole),"local":xy(old_stem),"selected_table_id":int(game.selected_id),"wall":wall,"render_frame":Engine.get_process_frames()}
 snap("basic-oak-close-through-pick",frame_rect())
 receipt["close_scale"]="native x6 across stock 4x texture limit; paired screenshots and actual pointer outcome"
func ceramic_rim(shape,disc)->bool:
 # The stock source uses retained ellipse geometry. An official packed target
 # can represent the same ceramic by a texture; count one filled rim either way.
 var tint=Color("d4c7a7")
 var args:Array=shape.draw_arguments
 if shape.draw_method==&"draw_texture_rect_region":
  return disc!=null and args[0]==disc.texture and args[2]==disc.region and args[3]==tint
 if shape.draw_method==&"draw_colored_polygon":return args[1]==tint
 if shape.draw_method not in [&"retained_aa_mesh",&"draw_mesh"] or not args[0] is Mesh:return false
 var mesh:Mesh=args[0]
 for i in mesh.get_surface_count():
  var arrays=mesh.surface_get_arrays(i)
  if arrays.size()<=Mesh.ARRAY_COLOR:continue
  var colors=arrays[Mesh.ARRAY_COLOR]
  if colors is not PackedColorArray:continue
  for color in colors:
   if Vector4(color.r-tint.r,color.g-tint.g,color.b-tint.b,color.a-tint.a).length()<.013:return true
 return false
func tabletop_commands(expected:int)->Dictionary:
 # The retained table is fixed; the transient painter owns the real rim and glass.
 var glass=Water._library.get("glass")
 var disc=view.frame_library.cells.get("rig/disc") if view.frame_library!=null else null
 var row=view.furniture_rows.get(table_id,[])
 var owners=view.static_owners.get(table_id,[])
 var count_rim=0
 var count_water=0
 check(view.frame_library!=null and glass!=null and not row.is_empty(),"live table, stock frame inventory and signed glass loaded")
 if not row.is_empty() and glass!=null:
  var base:int=row[0].order
  for shape in view._visible_shapes:
   var order:int=shape.get_meta(&"native_painter_order",-1)
   if order<=base or order>=base+256:continue
   var args:Array=shape.draw_arguments
   if shape.draw_method==&"draw_texture_rect_region" and args[0]==glass.texture and args[2]==glass.region:count_water+=1
   if ceramic_rim(shape,disc):count_rim+=1
   check(not view.fixed_nodes.has(shape) and shape not in owners,"visible meal command is transient, rather than a second fixed copy")
 var n=owners.size()
 var owner_count:int=int(n==1 and view.fixed_nodes.has(owners[0]))
 check(owner_count==1 and count_rim==expected and count_water==expected,"one fixed table and exactly the expected distinct real plate / signed cup")
 return {"fixed_table_count":owner_count,"plate_rim_count":count_rim,"signed_glass_count":count_water}
func observe_service():
 var m=game.model
 # Known reachable signed cabinet location from the accepted White Water scenario.
 game._toggle_edit()
 check(m.move(2,6,2,3,[]),"the signed Water cabinet's ordinary placement remains legal")
 game._rebuild_furniture();game._update_ui();game._toggle_edit()
 check(not game.editing and view.plain_water!=null and view.plain_water.owns(view,3,2),"known Water facing is installed")
 await aim(Vector2(690,495),2.0)
 is_live()
 check(view.plain_water!=null and view.plain_water.can_paint(0),"four real signed Water sources loaded")
 check(m.customers.is_empty() and not m.operating_open,"no pre-seeded diners or dishes")
 receipt["empty_commands"]=tabletop_commands(0)
 snap("service-empty",frame_rect())
 if not failures.is_empty():return
 var gate=OS.get_environment("LL_633_RECORD_GATE")
 if gate!="":
  check(gate==out.path_join("recorder-ready"),"record gate must stay in exact witness output")
  if not failures.is_empty():return
  var ready=FileAccess.open(out.path_join("recorder-wait"),FileAccess.WRITE)
  check(ready!=null,"could not announce actual recorder wait")
  if ready==null:return
  ready.store_string("X11 fixture resting before opening the business\n");ready.close()
  print("TABLE_VISUAL_RECORDER_WAIT ",gate)
  var until=Time.get_ticks_msec()+18000
  while not FileAccess.file_exists(gate) and Time.get_ticks_msec()<until:
   await process_frame
  check(FileAccess.file_exists(gate),"recorder was not ready; no real-speed evidence claim")
  if not failures.is_empty():return
 check(is_equal_approx(Engine.time_scale,1.0),"real-time engine scale must be 1")
 var settled=func(who,coins):payouts.append([who,coins])
 m.meal_completed.connect(settled)
 first_frame_usec=Time.get_ticks_usec()
 phase("empty")
 game.paused=false
 game._toggle_business()
 check(m.operating_open,"normal business could open")
 var target=-1
 var seen=false
 var cleanup=false
 var saw_pickup=false
 var until=Time.get_ticks_msec()+180000
 while failures.is_empty() and Time.get_ticks_msec()<until:
  await process_frame
  # Do not close until the first real guest is seated, or ordinary logic
  # would cancel its outside admission. Closing allows the current guest to finish.
  if target<0:
   for g in m.customers:
    if int(g.table_id)==table_id and bool(g.seated):
     target=int(g.id)
     phase("seat",{"guest_id":target,"chair_id":int(g.chair_id)})
     game._toggle_business()
     break
  if target<0:continue
  var record:Dictionary=game.service_guests.get(target,{})
  if not saw_pickup and record.get("plate_owner")=="staff":
   saw_pickup=true
   phase("plate_pickup_lead_in",{"guest_id":target,"plate_owner":"staff"})
  if not seen and record.get("plate_owner")=="table" and record.get("drink_owner")=="table" and not record.get("dishes_collected",false):
   await RenderingServer.frame_post_draw
   # Read the signed lease after the actual renderer painted this ownership state.
   # Calling serves() here could manufacture the lease that this witness needs to observe.
   var wet:bool=view.plain_water._leased(target,record)
   check(wet,"the actual glass is signed White Water, not an amber or fallback drink")
   phase("served",{"guest_id":target,"signed_plain_water":wet,"plate_owner":record.plate_owner,"drink_owner":record.drink_owner,
    "plate_anchor":xy(view._table_surface_point(table_id)),"glass_anchor":xy(view._table_surface_point(table_id,true)),
    "commands":tabletop_commands(1)})
   seen=true
   snap("service-served",frame_rect())
  if seen and (record.is_empty() or record.get("dishes_collected",false)) and not view._visible_meals.has(table_id) and payouts.size()==1:
   cleanup=true
   await settle(5)
   is_live()
   phase("cleared",{"guest_id":target,"payouts":payouts.duplicate(true),"remaining_visible_meal":view._visible_meals.has(table_id),
    "commands":tabletop_commands(0)})
   snap("service-cleared",frame_rect())
   # Keep the naturally cleared table visible long enough to read on the video.
   await create_timer(.85).timeout
   break
 check(seen and cleanup,"a natural seated visit did not complete service and collection within observation")
 check(payouts==[[target,200]],"one real +200, without synthetic service writes")
 check(not game.paused and not game.editing and is_equal_approx(Engine.time_scale,1.0),"the observed sequence remained ordinary real-speed Play")
 receipt["service"]="Uninterrupted 1x engine time; no manual service stepping or service-owner changes"
 receipt["video_gate"]=gate!=""
func run():
 check(DisplayServer.get_name()=="X11","graphical X11 reference; not a headless placeholder")
 check(mode in ["strip","close","service"] and lane in ["candidate","baseline"],"exact scoped capture lane")
 check(out.begins_with("/tmp/saveguard-633-visual-") and DirAccess.dir_exists_absolute(out),"new isolated scoped output directory required")
 check(OS.get_environment("XDG_DATA_HOME").begins_with("/tmp/saveguard-633-visual-"),"test profile must be isolated")
 var revision=OS.get_environment("LL_633_SOURCE")
 var tree=OS.get_environment("LL_633_TREE")
 check(revision.length()==40 and tree.length()==40,"supply verified exact source and tree")
 if not failures.is_empty():quit(4);return
 root.size=Vector2i(1920,1080) if mode=="close" else Vector2i(1360,880)
 DisplayServer.window_set_title("Little Leaf tabletop source-bound witness")
 seed(633)
 game=Fixture.new();root.add_child(game);view=game.illustration
 check(view!=null and game.save_writes_suppressed,"fresh actual scene under write-suppressed profile")
 if not failures.is_empty():quit(4);return
 check(not game.cafe_intro.active and not game.tutorial.active(),"intro/tutorial skipped for this isolated art witness")
 check(game.model.dining_sets.size()==1,"one actual starter table and chair")
 if failures.is_empty():
  table_id=int(game.model.dining_sets[0].table_id)
  first_frame_usec=Time.get_ticks_usec()
  await settle(8)
  if mode=="strip":await strip()
  elif mode=="close":await close_pair()
  else:await observe_service()
 var result={"source_claim":revision,"tree_claim":tree,"display":DisplayServer.get_name(),
  "engine":Engine.get_version_info().string,"gpu":RenderingServer.get_video_adapter_name(),"mode":mode,"lane":lane,
  "failures":failures,"captures":captures,"markers":marks,"notes":receipt,"save_writes_suppressed":game.save_writes_suppressed,
  "dropped_save_attempts":game.save_attempts}
 var f=FileAccess.open(out.path_join("witness.json"),FileAccess.WRITE)
 if f!=null:f.store_string(JSON.stringify(result," ",true,true));f.close()
 else:check(false,"write exact capture receipt")
 print("TABLE_VISUAL_RESULT ",JSON.stringify(result))
 for player in game.audio_players.values():player.stop();player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame
 quit(0 if failures.is_empty() else 4)
