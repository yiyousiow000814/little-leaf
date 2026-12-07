extends SceneTree
class Fixture extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true
  fresh_start=true
  MinimalStart.apply(model)
 func _save():return true
const Parking=preload("res://scripts/world/cafe_parking.gd")
const DT:=1.0/15.0
var game
var failures:Array[String]=[]
var trace:Array[Dictionary]=[]
var guest_id:int
var out:String
var graphical:bool
var frames:int=0
var image_hashes:Dictionary={}
var screen_points:Array[Array]=[]
func _initialize():
 run.call_deferred()
func check(value:bool, label:String):
 if not value and not failures.has(label):failures.append(label);printerr(label)
func tick():
 game.model._arrival_elapsed=0.0
 game._tick_live_service(DT)
 game._animate_staff(DT)
 game.animation_time+=DT
 game._update_people()
func guest()->Dictionary:
 for customer in game.model.customers:
  if int(customer.id)==guest_id:return customer
 return {}
func position_of(g:Dictionary,v:Dictionary)->Vector2:
 if v.phase in ["walking_return","car_departing"]:return v.walk_position
 return Vector2(g.get("x",-100.0),g.get("z",-100.0))
func visible_frame(v:Dictionary, actor:Vector2, first:bool):
 trace.append({"frame":frames,"phase":v.phase,"actor":[actor.x,actor.y],"bay":v.bay,"car":[v.car_position.x,v.car_position.y]})
 if graphical:
  var feet:Vector2=game.illustration.iso(actor.x,actor.y)
  screen_points.append([roundi(feet.x),roundi(feet.y)])
  game.illustration._process(DT)
  game.illustration.queue_redraw()
  await process_frame
  await RenderingServer.frame_post_draw
  var image:=root.get_texture().get_image()
  if image==null or image.is_empty():check(false,"actual viewport frame required")
  else:
   var target:=out+"/%04d.jpg"%frames
   check(image.save_jpg(target,0.84)==OK,"write screenshot")
   if first or frames%15==0:image_hashes[FileAccess.get_sha256(target)]=true
 frames+=1
func run():
 seed(480)
 graphical=DisplayServer.get_name()!="headless"
 out=OS.get_environment("OUTPUT")
 check(graphical or OS.get_environment("LL_LOGIC_ONLY")=="1","native display required")
 var data:=OS.get_environment("XDG_DATA_HOME")
 check(data.is_absolute_path() and OS.get_user_data_dir().begins_with(data+"/"),"isolated synthetic profile required")
 check(out.is_absolute_path(),"absolute output directory required")
 if not failures.is_empty():quit(1);return
 root.size=Vector2i(1360,880)
 game=Fixture.new();root.add_child(game)
 await process_frame
 game.set_process(false);game.illustration.set_process(false)
 game.cafe_intro.finish()
 if graphical:
  var deadline:=Time.get_ticks_msec()+12000
  game.illustration.set_process(true)
  while (game.cafe_intro.preparing or game.cafe_intro.active) and Time.get_ticks_msec()<deadline:
   await process_frame
   await RenderingServer.frame_post_draw
  game.illustration.set_process(false)
  if game.cafe_intro.preparing or game.cafe_intro.active:
   printerr("startup overlay still covers viewport");quit(1);return
  # Avoid sampling a still-pending asynchronous canvas update.
  for presented in 2:
   await process_frame
   await RenderingServer.frame_post_draw
 game.paused=false
 game.model.first_guest_pending=false;game.model.first_guest_start=Vector2.INF
 game.model.coins=Parking.PRICE+8000
 game.model.begin_decoration_session()
 check(game.model.buy_parking(),"purchase parking in generated cafe")
 game.model.finish_decoration_session()
 game.model.operating_open=true
 game._ensure_checkout_deployment()
 game._rebuild_furniture();game._update_ui()
 game.model._next_customer_id=2
 check(Parking.reserve(game.model),"reserve one car")
 guest_id=2
 var crossed:=false
 var origin_z:=999.0
 var boarded:=false
 var original_bay:int=game.model.parking_visits[0].bay
 for i in 4800:
  tick()
  var visit:=Parking.find(game.model,guest_id)
  if visit.is_empty():break
  var g:=guest()
  if frames==0 and not (g.get("paid",false) and g.get("phase","")=="leaving" and float(g.get("x",0))<=0.75):continue
  if frames==0:
   game.illustration.zoom=0.76
   game.illustration.pan_offset=Vector2.ZERO
   game.illustration.update_projection(false)
   var center:Vector2=(game.illustration.iso(-.85,3.5)+game.illustration.iso(Parking.door_point(original_bay).x,Parking.door_point(original_bay).y))/2.0
   game.illustration.pan_offset+=Vector2(680,480)-center
   game.illustration.update_projection(false)
  var actor:=position_of(g,visit)
  if not crossed and visit.phase=="walking_return":
   crossed=true
   origin_z=visit.walk_origin.y
  check(int(visit.id)==guest_id and int(visit.bay)==original_bay,"retains same car")
  if graphical:
   var feet:Vector2=game.illustration.iso(actor.x,actor.y)
   check(Rect2(40,130,1280,710).has_point(feet),"route stays inside camera")
  await visible_frame(visit,actor,frames==0)
  if visit.phase=="car_departing":
   boarded=true
   if trace.size()>15 and trace[-15].phase=="car_departing":break
 check(game.model.served==1,"pays for exactly one dinner at register")
 check(crossed and boarded and frames>=30,"continuous paid exit, parking handoff and original-car boarding")
 check(is_equal_approx(origin_z,-2.5 if OS.get_environment("LL_STOCK")=="1" else Parking.HANDOFF.y),"handoff matches exact source arm")
 if graphical:check(image_hashes.size()>5,"actual changing view, not static sample")
 var file:=FileAccess.open(out+"/parking.json",FileAccess.WRITE)
 var report={"display":DisplayServer.get_name(),"frames":frames,"handoff_z":origin_z,"boarded":boarded,"bay":original_bay,"failures":failures,"trace":trace,"screen_points":screen_points,"synthetic":true}
 if file!=null:file.store_string(JSON.stringify(report));file.close()
 else:check(false,"could not write report")
 print("PARKING_CAPTURE ",JSON.stringify({"frames":frames,"handoff_z":origin_z,"boarded":boarded,"failures":failures}))
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 quit(0 if failures.is_empty() else 1)
