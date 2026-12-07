extends SceneTree
const REQUESTED:={"seats":30,"guests":30,"staff":22,"litter":12,"cars":64}
const TRACK:="service"
const POSITION:=9.5
class ProbeMain extends "res://scripts/main.gd":
 var writes_attempted:=0
 var measuring:=false
 var step_times:=PackedFloat64Array()
 var tick_times:=PackedFloat64Array()
 func _load_startup():
  save_writes_suppressed=true
  fresh_start=true
  MinimalStart.apply(model)
  paused=true
 func _save():
  writes_attempted+=1
  return false
 func _music_playback_supported()->bool:
  return AudioServer.get_driver_name()=="ALSA"
 func _process(delta):
  var start:=Time.get_ticks_usec()
  super._process(delta)
  if measuring:
   step_times.append(delta*1000.0)
   tick_times.append(float(Time.get_ticks_usec()-start)/1000.0)
var game
var report:Dictionary={}
var errors:Array[String]=[]
func _initialize():run.call_deferred()
func require(value:bool, label:String)->bool:
 if not value and not errors.has(label):errors.append(label)
 return value
func summary(values:PackedFloat64Array)->Dictionary:
 if values.is_empty():return {}
 var ordered:=values.duplicate()
 ordered.sort()
 return {"samples":ordered.size(),"p50":ordered[floori((ordered.size()-1)*.50)],"p95":ordered[floori((ordered.size()-1)*.95)],"max":ordered[-1]}
func run():
 var data:=OS.get_environment("XDG_DATA_HOME")
 var output:=OS.get_environment("OUTPUT")
 var arm:=OS.get_environment("LL_ARM")
 var graphics:=DisplayServer.get_name()!="headless"
 require(data.is_absolute_path() and OS.get_user_data_dir().begins_with(data+"/") and output.is_absolute_path(),"synthetic profile and output")
 require(arm in ["sfx-on","sfx-off"],"only recognized arms")
 require(AudioServer.get_driver_name()=="ALSA" and is_equal_approx(AudioServer.get_mix_rate(),44100.0),"paced ALSA 44100")
 require(graphics or OS.get_environment("LL_LOGIC_ONLY")=="1","graphics required unless diagnostic")
 if not errors.is_empty():printerr(errors);quit(1);return
 seed(481)
 root.size=Vector2i(1360,880)
 game=ProbeMain.new();root.add_child(game)
 await process_frame
 game.cafe_intro.finish()
 if graphics:
  var limit:=Time.get_ticks_msec()+13000
  while (game.cafe_intro.active or game.cafe_intro.preparing) and Time.get_ticks_msec()<limit:
   await RenderingServer.frame_post_draw
  if not require(not game.cafe_intro.active and not game.cafe_intro.preparing,"startup overlay must be gone"):
   printerr(errors);quit(1);return
 game.settings_controls.persist_enabled=false
 game._ensure_checkout_deployment()
 game.settings_controls.set_audio_volume("BGM",70)
 game.settings_controls.set_music_track(TRACK)
 game.set_music_enabled(true)
 if not build_fixture():printerr(errors);quit(1);return
 var sfx_setting:float=game.settings_controls.sfx_volume
 var bgm_setting:float=game.settings_controls.bgm_volume
 var sfx_enabled:=arm=="sfx-on"
 game.settings_controls.set_audio_enabled("SFX",sfx_enabled)
 var cleanup=game.interaction.manual_cleanup
 var cues:Array[String]=[]
 var cue_abs_usec:Array[int]=[]
 cleanup.coin_audio.cue_started.connect(func(kind:String,_db:float,_voice:int):
  cues.append(kind)
  cue_abs_usec.append(Time.get_ticks_usec()))
 await create_timer(1.6).timeout
 require(game.seek_music_transport(POSITION-.2),"seek same mid-track section")
 await create_timer(.20).timeout
 var initial:Dictionary=game.music_transport_snapshot()
 require(initial.effective_id==TRACK and initial.playing and absf(float(initial.position)-POSITION)<.20,"warm fixed track at expected section")
 var id:int=game.audio_players[TRACK].get_instance_id()
 var stream_id:int=game.audio_players[TRACK].stream.get_instance_id()
 var taps:Dictionary={}
 for bus_name in ["BGM","SFX","Master"]:
  var bus_idx:=AudioServer.get_bus_index(bus_name)
  var capture:=AudioEffectCapture.new();capture.buffer_length=12.0
  var idx:=AudioServer.get_bus_effect_count(bus_idx)
  AudioServer.add_bus_effect(bus_idx,capture)
  taps[bus_name]=[bus_idx,idx,capture]
 var tap:AudioEffectCapture=taps["BGM"][2]
 var rewarded:=0
 var last_completion:=0
 var cleanup_event_ms:Array[float]=[]
 game.paused=false;game.measuring=true
 var start:=Time.get_ticks_usec()
 var count_min:int=game.model.customers.size()
 var count_max:=count_min
 var empty_since:=0
 var old_cutoff:Dictionary={}
 while Time.get_ticks_usec()-start<9000000:
  var snap:Dictionary=game.music_transport_snapshot()
  require(snap.effective_id==TRACK and snap.playing and game.audio_players[TRACK].get_instance_id()==id and game.audio_players[TRACK].stream.get_instance_id()==stream_id,"fixed recording, player, decoder")
  var now:=Time.get_ticks_usec()
  if rewarded<4 and now-last_completion>=120000:
   for mess_id in game.floor_tasks.messes.keys():
    var identity:Dictionary=game.ground_mess_identity("floor",int(mess_id))
    if not identity.is_empty() and cleanup._complete(identity):
     rewarded+=1
     last_completion=now
     cleanup_event_ms.append(float(now-start)/1000.0)
     break
  if old_cutoff.is_empty() and now-start>=3500000:
   var ages:Array[float]=[]
   for puff in cleanup.puffs:ages.append(float(puff.age))
   old_cutoff={"wall_ms":float(now-start)/1000.0,"puff_ages_sim_s":ages,"cue_count":cues.size()}
  if rewarded==4 and cleanup.puffs.is_empty():
   if empty_since==0:empty_since=now
   if now-start>=3500000 and now-empty_since>=800000:break
  count_min=mini(count_min,game.model.customers.size());count_max=maxi(count_max,game.model.customers.size())
  await process_frame
 game.measuring=false;game.paused=true
 var wall_ms:=float(Time.get_ticks_usec()-start)/1000.0
 var end:Dictionary=game.music_transport_snapshot()
 var snapshots:Dictionary={}
 for name in taps:
  var bus_tap:AudioEffectCapture=taps[name][2]
  var count:=bus_tap.get_frames_available()
  snapshots[name]=bus_tap.get_buffer(count)
 var pcm:PackedVector2Array=snapshots["BGM"]
 var frame_count:=pcm.size()
 var discarded:=tap.get_discarded_frames()
 for name in taps:AudioServer.remove_bus_effect(taps[name][0],taps[name][1])
 var quiet:=0
 var longest:=0
 var rate:=AudioServer.get_mix_rate()
 var n:=roundi(rate/100.0)
 for i in range(0,pcm.size()-n,n):
  var energy:=0.0
  for k in range(i,i+n):energy+=pcm[k].length_squared()
  if energy/(n*2)<pow(10.0,-55.0/10.0):quiet+=10
  else:quiet=0
  longest=maxi(longest,quiet)
 require(discarded==0 and absf(frame_count-wall_ms*rate/1000.0)<=2048,"continuous capture sample clock")
 require(absf((float(end.position)-float(initial.position))*1000.0-wall_ms)<250.0,"position tracks wall duration without seam")
 require(empty_since>0 and cleanup.puffs.is_empty() and Time.get_ticks_usec()-empty_since>=800000,"all four puffs finish and leave a decoded tail")
 require(count_min>=20,"high-load guest population")
 require(game.writes_attempted==0,"no saves attempted")
 require(rewarded==4 and cleanup_event_ms[-1]<1800,"four real manual cleanups, no deferred stub")
 require(cues.count("coin_drop")==(12 if sfx_enabled else 0),"actual drop playback count")
 require(cues.count("coin_pickup")==(4 if sfx_enabled else 0),"actual pickup playback count")
 require(game.settings_controls.sfx_volume==sfx_setting and game.settings_controls.bgm_volume==bgm_setting,"no volume adjustment across arms")
 var audio:Dictionary={}
 for name in taps:
  var bus_tap:AudioEffectCapture=taps[name][2]
  var samples:PackedVector2Array=snapshots[name]
  var count:=samples.size()
  var fader_db:=AudioServer.get_bus_volume_db(taps[name][0])
  var bus_muted:=AudioServer.is_bus_mute(taps[name][0])
  var bus_gain:=0.0 if bus_muted else db_to_linear(fader_db)
  var peak:=0.0
  var above_fs:=0
  var windows:Array[float]=[]
  var sum_power:=0.0
  var in_window:=0
  for sample in samples:
   sum_power+=sample.length_squared()
   in_window+=1
   if in_window==2205:
    windows.append(snappedf(10.0*log(maxf(sum_power/(2205*2),1.0e-12))/log(10.0),0.01))
    sum_power=0.0;in_window=0
   var output_left:=absf(sample.x*bus_gain)
   var output_right:=absf(sample.y*bus_gain)
   peak=maxf(peak,maxf(output_left,output_right))
   above_fs+=int(output_left>=1.0)+int(output_right>=1.0)
  require(bus_tap.get_discarded_frames()==0,"no ring-buffer overrun in "+name)
  require(absf(float(count)-float(frame_count))<=2048,"comparable capture clock "+name)
  audio[name]={"frames":count,"post_fader_peak_dbfs":20.0*log(maxf(1.0e-9,peak))/log(10.0),"samples_at_abs_1_post_fader":above_fs,"pre_fader_rms_50ms_dbfs":windows,"fader_db":fader_db,"muted":bus_muted}
 report["bus_audio"]=audio
 report["actual_cleanup"]=cleanup_event_ms
 report["audible_cues"]=cues
 var cue_ms:Array[float]=[]
 for at in cue_abs_usec:cue_ms.append(float(at-start)/1000.0)
 report["cue_wall_ms"]=cue_ms
 report["old_cutoff_checkpoint"]=old_cutoff
 report["all_puffs_expired_wall_ms"]=float(empty_since-start)/1000.0 if empty_since>0 else -1.0
 report["user_settings_defaults"]={"bgm":bgm_setting,"sfx":sfx_setting}
 print("NATIVE_SFX_FIXTURE ",JSON.stringify({"mode":"manual cleanup success transaction, not mouse hit-test","tap":"engine audio bus pre-output","arm":arm}))
 for name in snapshots:
  var raw:=FileAccess.open(output+"/"+name.to_lower()+".f32",FileAccess.WRITE)
  if raw!=null:raw.store_buffer(snapshots[name].to_byte_array());raw.close()
  else:require(false,"ephemeral PCM result writable "+name)
 report.merge({"arm":arm,"display":DisplayServer.get_name(),"driver":AudioServer.get_driver_name(),"renderer":RenderingServer.get_video_adapter_name(),"frame_ms":summary(game.step_times),"main_ms":summary(game.tick_times),"wall_ms":wall_ms,"mix_rate":rate,"frames":frame_count,"discarded":discarded,"longest_quiet_ms":longest,"counter_min":count_min,"counter_max":count_max,"track":TRACK,"from":initial.position,"to":end.position,"failures":errors},true)
 print("BUSY_AUDIO_RESULT ",JSON.stringify(report))
 for player in game.audio_players.values():player.stop();player.stream=null
 cleanup.coin_audio.stop()
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 quit(0 if errors.is_empty() else 1)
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
  if not require(game.model.place("table_set",cells[index].x,cells[index].y,0,[]),"Seat setup: " + game.model.last_error): return false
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
 return require(report.setup=={"customers":30,"staff":22,"roster":{"cashier":1,"chef":6,"cleaner":7,"waiter":8},"items":67,"tables":30,"litter":12,"ambient_cars":64,"width":18,"depth":18,"operating_open":false,"road_visible":true},"Setup differs from retained high-load fixture")

