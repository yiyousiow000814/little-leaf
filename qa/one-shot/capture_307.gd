extends SceneTree
const Fixture=preload("res://tests/fixtures/role_fixture.gd")
const DT:=0.05
var game
var mode: String
var expected_stock: bool
var out: String
var graphical: bool
var sample_frames: Array[Dictionary]=[]
var problems: Array[String]=[]
func _initialize():run.call_deferred()
func require(ok:bool,why:String):
 if not ok:problems.append(why)
func take(label:String,tick:int):
 var cleaner=game.worker("cleaner")
 var state={"label":label,"time_since_last_sweep_s":tick*DT,"action":cleaner.get("art_action"),"tool":cleaner.get("art_tool"),"payload":cleaner.get("art_payload"),"position":str(cleaner.get("pos"))}
 if graphical:
  game.illustration.queue_redraw()
  await process_frame
  await RenderingServer.frame_post_draw
  var img:=root.get_texture().get_image()
  require(img!=null and not img.is_empty(),"expected real rendered viewport")
  if img!=null and not img.is_empty():
   var foot:Vector2=game.illustration.iso(cleaner.pos.x,cleaner.pos.y)
   var crop:=Rect2i(Vector2i(foot)-Vector2i(94,144),Vector2i(188,214))
   require(Rect2i(Vector2i.ZERO,img.get_size()).encloses(crop),"cleaner and carried tool must be in frame")
   if Rect2i(Vector2i.ZERO,img.get_size()).encloses(crop):
    var detail:=img.get_region(crop)
    state["detail_sha256"]=detail.get_data().hex_encode().sha256_text()
    require(detail.save_png(out+"/detail-"+label+".png")==OK,"cleaner detail saved")
   require(img.save_png(out+"/"+label+".png")==OK,"capture saved")
   state["image_size"]=[img.get_width(),img.get_height()]
   state["pixel_sha256"]=img.get_data().hex_encode().sha256_text()
 sample_frames.append(state)
func run():
 seed(472)
 mode=OS.get_environment("LL_MODE")
 out=OS.get_environment("OUTPUT")
 expected_stock=OS.get_environment("LL_STOCK")=="1"
 graphical=DisplayServer.get_name()!="headless"
 require(graphical or OS.get_environment("LL_LOGIC_ONLY")=="1","must have an actual display")
 require(not out.is_empty() and OS.get_user_data_dir().begins_with(OS.get_environment("XDG_DATA_HOME")) and not OS.get_environment("XDG_DATA_HOME").is_empty(),"synthetic profile")
 require(mode in ["guest","walking"],"set fixture lane")
 if not problems.is_empty():quit(1);return
 root.size=Vector2i(1360,880)
 game=Fixture.new();root.add_child(game);await process_frame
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
 var record=game.setup_dirty(true)
 var keep:Array[Dictionary]=[]
 for item in game.model.items:
  if item.kind!="bin":keep.append(item)
 game.model.items.assign(keep)
 if mode=="walking":
  record.floor_debris="";record.trash_owner="disposed";record.floor_spill=false;record.spill_cleaned=true;record.spill_remaining=0.0;record.floor_cleaned=true;record.floor_dirty=false
  require(game.floor_tasks.spawn(Vector2i(4,6),"crumbs")>0,"standalone mess available")
 game._rebuild_furniture()
 game.illustration.zoom=1.35;game.illustration.pan_offset=Vector2(-140,95);game.illustration.update_projection()
 var was_sweeping:=false
 var after:=0
 var trace:Dictionary={}
 for step in range(1400):
  game.advance(DT)
  if graphical:game.illustration.update_motion(DT)
  var cleaner=game.worker("cleaner")
  var action:=str(cleaner.get("art_action",""))
  if action=="sweeping":
   if not was_sweeping:await take("01-sweep",0)
   was_sweeping=true
   continue
  if not was_sweeping:continue
  after+=1
  trace[action]=int(trace.get(action,0))+1
  if after in [5,16,28]:await take("02-after-%02d"%after,after)
  if after>=32:break
 require(was_sweeping and after==32,"observed sweep and next 1.6 s")
 require(int(trace.get("disposing_trash",0))==(18 if expected_stock else 0),"disposal ticks match exact expectation")
 if mode=="guest":require(int(trace.get("mopping",0))>0,"guest spill still mops")
 if mode=="walking":require(game.floor_tasks.completed==1,"standalone trash settles once")
 if not expected_stock:
  for sample in sample_frames:require(sample.payload!="trash","no obsolete carried trash")
 if graphical:require(sample_frames.size()==4 and sample_frames[0].get("detail_sha256")!=sample_frames[1].get("detail_sha256"),"actual viewport is not static")
 var report={"mode":mode,"stock":expected_stock,"trace":trace,"samples":sample_frames,"display":DisplayServer.get_name(),"synthetic":true,"failures":problems}
 var file:=FileAccess.open(out+"/capture.json",FileAccess.WRITE)
 if file!=null:file.store_string(JSON.stringify(report,"  "));file.close()
 else:problems.append("capture report could not be saved")
 print("JANITOR_CAPTURE ",JSON.stringify(report))
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 quit(0 if problems.is_empty() else 1)
