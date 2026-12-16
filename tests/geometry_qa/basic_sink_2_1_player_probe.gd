extends SceneTree
const Main=preload("res://scripts/main.gd")
const Wash=preload("res://scripts/rendering/cafe_sink_wash_art.gd")
const Kitchen=preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const Sink=preload("res://scripts/rendering/basic_sink.gd")
var game
var a
var ui
var out=OS.get_environment("LL_OUT")
var result={"failed":[],"taps":[],"cases":[]}
var pending={}
var on_sink=false
var on_water=false
var tag=""
func _initialize():run.call_deferred()
func check(ok,where):
 if not ok:
  result.failed.append(where)
  print("FAILED ",where)
func settle(n=4):
 for i in n:await process_frame
func pointer(p):
 var e=InputEventMouseMotion.new()
 e.position=p;e.global_position=p;root.push_input(e,true)
func click(p):
 pointer(p)
 for down in [true,false]:
  var e=InputEventMouseButton.new();e.position=p;e.global_position=p;e.button_index=MOUSE_BUTTON_LEFT;e.pressed=down
  root.push_input(e,true);await process_frame
 game._update_ui();a.update_projection();game.tutorial.sync()
 await settle(12)
func press(btn,label):
 var coord=btn.get_global_rect().get_center()
 result.taps.append([label,coord])
 check(btn.is_visible_in_tree(),label+" visible")
 await click(coord)
func rot():
 for down in [true,false]:
  var e=InputEventKey.new();e.keycode=KEY_R;e.physical_keycode=KEY_R;e.pressed=down
  root.push_input(e,true);await process_frame
 game._update_ui();a.update_projection();game.tutorial.sync()
 await settle()
func close():
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tw in get_processed_tweens():tw.kill()
 game.queue_free();await settle()
func signature():
 return JSON.stringify([game._current_service_snapshot(),game.model.customers,game.model.coins,game.model.served,game.model.total_earned,game.model.total_wages_paid,game.animation_time,game.paused,game.editing,game.model.items],"",true,true).sha256_text()
func current_glass(o):
 if o.draw_method!=&"draw_polyline":return null
 var args=o.draw_arguments
 if args.size()<3 or args[0].size()!=4 or args[1].to_html(false)!="a8b7a1":return null
 var q=args[0]
 var p=(q[1]+q[2])*.5
 var tf=o.get_global_transform_with_canvas()
 var expected=5.6*a.zoom*a.ui_scale
 if absf((tf*q[1]).distance_to(tf*q[2])-expected)>.005:return null
 return tf*p
func observe(label,frame):
 var sig=signature()
 a.queue_redraw()
 await settle(3)
 check(signature()==sig,label+" draw mutated gameplay")
 var im=game.model.get_item(int(pending.id))
 var base=a.get_global_transform_with_canvas()*a.iso(im.x+.5,im.z+.5)
 var enabled=on_sink if im.kind=="sink" else on_water
 var layers=[]
 if enabled:
  var data=Sink.library
  var key=Sink.ID
  layers=data.assets[key].directions[int(im.rot)].idle.sample(0.)
 var row={"stage":label,"n":frame,"hash":sig,"base":base,"scale":a.zoom*a.ui_scale,"cells":[],"glasses":[],"jet":[],"slots":[]}
 var near_target=[]
 var ink=[]
 for shape in a._visible_shapes:
  if not shape.is_visible_in_tree():continue
  var at=shape.get_global_transform_with_canvas().origin
  var glass=current_glass(shape)
  if glass!=null:row.glasses.append(["world",glass])
  if at.distance_to(base)>.01:continue
  if shape.draw_method==&"draw_texture_rect_region":
   var q=shape.draw_arguments
   for lay in layers:
    if q[0]!=lay.cell.texture or q[2]!=lay.cell.region:continue
    check(q[1]==lay.cell.bounds and q[3]==Color.WHITE,label+" bounds/opacity")
    check(shape.generation==a.canvas_stream.frame_id and shape.paint_revision==shape.painted_revision,label+" stale texture")
    row.cells.append([lay.slot,a.native_world_shapes.find_key(shape),q[1],q[2]])
  if shape.draw_method==&"draw_line" and shape.draw_arguments[2].to_html(false)=="7898a5":
   var tf=shape.get_global_transform_with_canvas()
   row.jet.append([(tf*shape.draw_arguments[0]-base)/row.scale,(tf*shape.draw_arguments[1]-base)/row.scale])
 for owner in a._visible_objects:
  if not owner.is_visible_in_tree():continue
  if owner.get_global_transform_with_canvas().origin.distance_to(base)<.01:row.slots.append([str(owner.appearance).left(110),owner.draw_order])
  for key in owner.shape_cursor:
   var o=owner.shapes[key]
   if not o.is_visible_in_tree() or o.get_script()!=owner.CafeShape:continue
   var glass=current_glass(o)
   if glass!=null:row.glasses.append(["actor",glass])
 check(row.cells.size()==layers.size(),label+" one occurrence each "+str([row.cells,layers.size(),a._visible_shapes.size()]))
 if row.cells.size()==2:check(row.cells[0][1]<row.cells[1][1],label+" depth")
 if im.kind=="sink":
  if label in ["released","held"] or label.begins_with("move"):
   for j in game.staff_states.size():
    var staff=game.staff_states[j]
    if staff.art_action!="dropping_dishes" or int(staff.art_target_id)!=int(im.id):continue
    var q=a.sink_drop_lowering.get(j,{})
    if q.is_empty():continue
    var front=game.model.workface_cell(im)==staff.destination
    pending.path.append([frame,q.phase,q.center.x,q.center.y,q.height,q.slot,front,int(staff.job_guest_id)])
  var wash=Wash.state(game,int(im.id))
  if not wash.is_empty():
   var plan=Wash.geometry(int(im.rot),float(wash.seconds),int(wash.count),enabled)
   row["wash"]=[wash.seconds,plan.stage,plan.center,plan.water_contact,plan.height,plan.foam,plan.outlet,plan.transform,wash.count]
 if im.kind=="beverage":
  var phase=game.service_guests.get(1,{})
  if not phase.is_empty():row["level"]=a._station_drink_fill(phase,int(im.id))
  if label not in ["placed","paid"]:
   check(row.glasses.size()==1,label+" single physical glass")
   if row.glasses.size()==1:
    var at_station=label in ["glass","pour","full","before-pick","final-grip"]
    var held=label in ["picked","carry","at-table"]
    check(row.glasses[0][0]==("actor" if held else "world"),label+" custody")
    if at_station:check(row.glasses[0][1].distance_to(base+a._drink_surface_point(int(im.rot))*row.scale)<.002,label+" glass bottom anchor")
    if enabled:
     var marks=layers[0].cell.anchors
     check(marks.cup.distance_to(a._drink_surface_point(int(im.rot)))<.0001,label+" approved dispenser cup anchor")
     if label=="pour" and int(im.rot) in [0,3]:
      check(row.jet.size()==1,label+" single pouring stream")
      if row.jet.size()==1:
       check(row.jet[0][0].distance_to(marks.outlet)<.002,label+" outlet")
       check(row.jet[0][1].distance_to(marks.cup-Vector2(0,.8+5.8*row.level))<.002,label+" fill surface")
     else:check(row.jet.is_empty(),label+" no false side stream")
 pending.frames.append(row)
 print("STAGE ",tag," ",label," ",frame," layers=",row.cells.size()," cups=",row.glasses.size())
func start(kind,turn):
 seed(542)
 tag=kind+str(turn)
 pending={"kind":kind,"turn":turn,"pay":[],"owners":[],"frames":[],"id":15 if kind=="sink" else 2}
 result.cases.append(pending)
 game=Main.new();root.add_child(game);a=game.illustration
 game.set_process(false);a.set_process(false);game.tutorial.set_process(false)
 await settle(15)
 game._update_ui();a.update_projection();game.tutorial.sync();await settle(8)
 ui=game.compact_ui
 var t=game.tutorial
 print("START ",game.fresh_start,game.save_writes_suppressed,t.active(),t.skip_button.text)
 check(game.fresh_start and game.save_writes_suppressed and t.active() and t.skip_button.text=="Skip & open","fresh profile")
 check(on_sink==(a.basic_sink!=null) and not on_water,"pack fail-closed")
 if not result.failed.is_empty():return
 await press(t.skip_button,"Skip & open")
 check(game.model.tutorial_state.status=="skipped" and game.model.operating_open,"skipped")
 check(game.model.coins==1200 and game.model.price_of("sink")==140,"fresh")
 await press(game.edit_button,"Decorate")
 var mat=a.iso(6.5,2.5).round()
 if kind=="sink":
  await press(game.category_buttons["Cleaning"],"Cleaning")
  var shelf=game.catalog_scroll
  var before=game.catalog_cards.sink.get_global_rect()
  if not shelf.get_global_rect().has_point(before.get_center()):
   await press(ui.shop_ui.product_next,"Next")
   await settle(8)
  var new_rect=game.catalog_cards.sink.get_global_rect()
  check(shelf.get_global_rect().has_point(new_rect.get_center()),"revealed")
  await press(game.catalog_cards.sink,"Sink")
  mat=a.iso(6.5,2.5).round()
  pointer(mat);ui.update_pointer();await settle()
  check(game.selected_kind=="sink" and game.interaction.drag_valid,"preview")
  await click(mat)
 else:
  var current=a.iso(9.5,1.5).round()
  pointer(current)
  var down=InputEventMouseButton.new();down.position=current;down.global_position=current;down.button_index=MOUSE_BUTTON_LEFT;down.pressed=true
  root.push_input(down,true);await settle()
  for i in range(1,7):
   var p=current.lerp(mat,i/6.)
   var e=InputEventMouseMotion.new();e.position=p;e.global_position=p;e.button_mask=MOUSE_BUTTON_MASK_LEFT;e.relative=(mat-current)/6.
   root.push_input(e,true);await process_frame
  var up=InputEventMouseButton.new();up.position=mat;up.global_position=mat;up.button_index=MOUSE_BUTTON_LEFT;up.pressed=false
  root.push_input(up,true);await settle(6)
 await press(game.edit_button,"Apply")
 if turn>0:
  await press(game.edit_button,"Decorate rotate")
  await click(mat)
  check(game.selected_id==pending.id,"picked existing "+tag+" got "+str(game.selected_id))
  for i in turn:await rot()
  await press(game.edit_button,"Apply rotation")
 var item=game.model.item_at(6,2)
 print("ITEM ",tag," ",item," ",game.model.coins," savelock=",game.save_writes_suppressed)
 check(not game.editing and item.get("kind")==kind and item.id==pending.id and int(item.rot)==turn,"real placed item "+tag)
 if not result.failed.is_empty():return
 check(game.model.coins==(1060 if kind=="sink" else 1200),"price")
 pending.item=item.duplicate(true)
 pending.workface=game.model.workface_cell(item)
 if OS.get_environment("LL_ZOOM")=="1x":
  var wheel=InputEventMouseButton.new()
  wheel.position=mat;wheel.global_position=mat;wheel.button_index=MOUSE_BUTTON_WHEEL_DOWN;wheel.pressed=true
  root.push_input(wheel,true);await settle()
  a.update_projection()
  check(absf(a.zoom-1.)<.0001,"actual 1x "+str(a.zoom))
 pending.zoom=a.zoom
 pending.path=[]
 pending.start=signature()
 await observe("placed",0)
 game.model.meal_completed.connect(func(n,money):pending.pay.append([n,money]))
func service():
 var kind=pending.kind
 var sink=kind=="sink"
 var step=1./60
 var got=-1
 var ticks={}
 var prior=""
 var max_steps=60*160
 var who=-1
 for frame in range(1,max_steps+1):
  game._process(step);a._process(step)
  if frame%1800==0:print("TICK ",frame," ",pending.owners)
  var first=game.service_guests.get(1,{})
  if not first.is_empty():
   var owner=first.get("plate_owner","") if sink else first.get("drink_owner","")
   if owner!=prior:
    pending.owners.append([frame,owner,first.token,first.get("dish_sink_id",-1) if sink else first.get("drink_station_id",-1)])
    prior=owner
  var stage=""
  for staff in game.staff_states:
   if int(staff.art_target_id)!=pending.id or int(staff.job_guest_id)!=1:continue
   if sink and staff.art_action=="dropping_dishes":
    if staff.art_phase<.65:stage="held"
    else:
     stage="released";got=int(first.get("dish_id",-1))
   elif not sink and staff.art_action=="preparing_drink":
    var lev=a._station_drink_fill(first,pending.id)
    if lev==0.:stage="glass"
    elif lev>=.48 and lev<=.52:stage="pour"
    elif lev==1.:stage="full"
   elif not sink and staff.art_action=="collecting_drink":
    if staff.art_phase<.65:stage="final-grip" if staff.art_phase>=.63 else "before-pick"
    else:stage="picked"
  if sink and got>=0:
   var table=game.dishwashing.dishes
   if not table.has(got):
    stage="cleared"
   else:
    check(table[got].sink_id==pending.id,"exclusive sink owner")
    var wash=Wash.state(game,pending.id)
    if not wash.is_empty() and wash.worker.job_dish_id==got:
     var time=float(wash.seconds)
     if time<.02:stage="lift-start"
     elif time>=.3 and time<=.35:stage="lift"
     elif time>=2. and time<17.3:stage="scrub"
     elif time>=17.3 and time<19.35:stage="rinse"
     elif time>=19.55:stage="lower"
    elif stage=="":stage="queue"
  if not sink and prior=="staff" and ticks.has("picked") and frame>ticks.picked+25:stage="carry"
  if not sink and prior=="table":stage="delivered"
  if not sink and not pending.pay.is_empty():stage="paid"
  if OS.get_environment("LL_ZOOM")=="1x" and stage in ["held","released"] and ticks.has(stage):stage="move%d"%frame
  if stage!="" and not ticks.has(stage):
   ticks[stage]=frame
   await observe(stage,frame)
   if not result.failed.is_empty():break
   if stage in ["cleared","paid"]:break
 pending.ticks=ticks
 pending.finish=signature()
 pending.save_suppressed=game.save_writes_suppressed
 pending.dish=got
 print("DONE ",tag," ",ticks," ",pending.pay," ",pending.owners," ",pending.save_suppressed)
 check(pending.save_suppressed and not game.editing,"saveguard")
 for key in (["held","released","scrub","rinse","lower","cleared"] if sink else ["glass","pour","full","before-pick","picked","delivered","paid"]):check(ticks.has(key),tag+" missing "+key)
 check(pending.pay.size()==1 and pending.pay[0]==[1,200],tag+" one bill")
func pick_probe():
 await press(game.edit_button,"Decorate check")
 var scene=game.model.get_item(pending.id)
 var unit=float(a.zoom*a.ui_scale)
 var origin=a.get_global_transform_with_canvas()*a.iso(scene.x+.5,scene.z+.5)
 var data=Sink.library
 var key=Sink.ID
 var layers=data.assets[key].directions[int(scene.rot)].idle.sample(0.)
 var slot=pending.turn+(4 if pending.kind=="beverage" else 0)
 var raw=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("LL_SINK_MASK"))).cases[slot]
 check(raw.turn==pending.turn and raw.kind==pending.kind and str(origin)==raw.mask.origin,"exact decor camera")
 var stats={"origin":origin,"unit":unit,"events":[],"source_layers":[]}
 for shape in a._visible_shapes:
  if not shape.is_visible_in_tree() or shape.draw_method!=&"draw_texture_rect_region":continue
  var args=shape.draw_arguments
  var tf=shape.get_global_transform_with_canvas()
  if tf.origin.distance_to(origin)>.01:continue
  for lay in layers:
   if args[0]!=lay.cell.texture or args[2]!=lay.cell.region:continue
   check(args[1]==lay.cell.bounds and args[3]==Color.WHITE,"real source bounds")
   check((tf.x-Vector2(unit,0)).length()<.001 and (tf.y-Vector2(0,unit)).length()<.001,"real scale")
   stats.source_layers.append(lay.slot)
 check(stats.source_layers.size()==layers.size(),"actual Decorate layers")
 var points=[origin.round()]
 for key_ in ["missing","empty_own"]:
  var loc=raw.mask.events[key_].pos.strip_edges().trim_prefix("(").trim_suffix(")").split(",")
  points.append(Vector2(float(loc[0]),float(loc[1])))
 var plan=JSON.stringify(game.model.items)
 var n=0
 for pt in points:
  var expected=pending.id if n<2 else -1
  var alpha=0.
  var local=(pt-origin)/unit
  for layer in layers:alpha=1.-(1.-alpha)*(1.-layer.cell.sample_alpha(local))
  var hit=game.interaction.pick_furniture(pt)
  check((alpha>.995 if n<2 else alpha<.005),"source alpha")
  await click(pt)
  stats.events.append({"pos":pt,"local":local,"source_alpha":alpha,"expected":expected,"picked":hit,"selected":game.selected_id,"stable":plan==JSON.stringify(game.model.items)})
  if OS.get_environment("LL_VERIFY_SHARED")=="yes":check(game.selected_id==expected and hit==expected,"signed input "+tag+str(stats.events[-1]))
  else:check(game.selected_id==(pending.id if n!=1 else -1),"verified old input")
  check(game.editing and plan==JSON.stringify(game.model.items),"plan unchanged")
  await press(game.edit_button,"Apply check")
  await press(game.edit_button,"Decorate recheck")
  check(game.selected_id<0 and (a.iso(scene.x+.5,scene.z+.5)-origin).length()<.001,"selection reset")
  n+=1
 pending.mask=stats
 print("SAMPLE ",tag," ",stats)
func run():
 if not ("saveguard-" in OS.get_user_data_dir() and "--fresh-review" in OS.get_cmdline_user_args() and "--bind-only" in OS.get_cmdline_user_args() and DisplayServer.get_name()=="headless" and Engine.get_version_info().string.begins_with("4.6.3")):quit(70);return
 root.size=Vector2i(1360,880)
 if "--ll-sink-probe" in OS.get_cmdline_user_args():quit(70);return
 on_sink=true
 on_water="--ll-water-probe" in OS.get_cmdline_user_args()
 result.engine=Engine.get_version_info().string
 result.driver=DisplayServer.get_name()
 result.candidates=[on_sink,on_water]
 var labels=OS.get_environment("LL_CASES")
 if labels.is_empty():labels="sink2"
 for label in labels.split(",",false):
  await start(label.left(-1),int(label.right(1)))
  if result.failed.is_empty():await service()
  if result.failed.is_empty() and on_sink:await pick_probe()
  await close()
 var f=FileAccess.open(out+"/receipt.json",FileAccess.WRITE)
 f.store_string(JSON.stringify(result,"",true,true));f.close()
 print("FINAL ",result.failed)
 quit(0 if result.failed.is_empty() else 1)

