extends SceneTree
const REQUESTED:={"seats":30,"guests":30,"staff":22,"litter":12,"cars":64}
const TRACK:="service"
const POSITION:=9.5
class ProbeMain extends "res://scripts/main.gd":
 var writes_attempted:=0
 var measuring:=false
 var switches:Array[Dictionary]=[]
 func _switch_music(state:String):
  var prior:String=music_state
  var cold:bool=not audio_players.has(state)
  var start:=Time.get_ticks_usec()
  super._switch_music(state)
  if measuring:
   switches.append({"from":prior,"to":music_state,"cold":cold,"wall_ms":float(Time.get_ticks_usec()-start)/1000.0,"started_usec":start})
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
 var arm:=OS.get_environment("LL_ARM")
 require(data.is_absolute_path() and OS.get_user_data_dir().begins_with(data+"/"),"synthetic profile")
 require(arm in ["audible","disabled"],"recognized control")
 require(AudioServer.get_driver_name()=="ALSA" and is_equal_approx(AudioServer.get_mix_rate(),44100.0),"paced ALSA 44100")
 require(DisplayServer.get_name()!="headless","graphics required")
 if not errors.is_empty():printerr(errors);quit(1);return
 seed(481)
 root.size=Vector2i(1360,880)
 game=ProbeMain.new();root.add_child(game)
 await process_frame
 game.cafe_intro.finish()
 var limit:=Time.get_ticks_msec()+13000
 while (game.cafe_intro.active or game.cafe_intro.preparing) and Time.get_ticks_msec()<limit:
  await RenderingServer.frame_post_draw
 if not require(not game.cafe_intro.active and not game.cafe_intro.preparing,"startup overlay must be gone"):
  printerr(errors);quit(1);return
 game.settings_controls.persist_enabled=false
 game._ensure_checkout_deployment()
 game.settings_controls.set_audio_volume("BGM",70)
 game.model.customers.clear();game.model.outside_queue.clear()
 game.settings_controls.set_music_track("automatic")
 game.set_music_enabled(true)
 if not build_fixture():printerr(errors);quit(1);return
 await create_timer(1.6).timeout
 require(game.seek_music_transport(POSITION-.2),"seek outgoing service away from seam")
 await create_timer(.20).timeout
 var initial:Dictionary=game.music_transport_snapshot()
 require(initial.effective_id==TRACK and initial.playing and absf(float(initial.position)-POSITION)<.25,"warm service track")
 require(not game.audio_players.has("busy"),"cold busy decoder")
 if arm=="disabled":
  game.set_music_enabled(false)
  await create_timer(.20).timeout
 var bus:=AudioServer.get_bus_index("BGM")
 var tap:=AudioEffectCapture.new();tap.buffer_length=7.0
 var effect_idx:=AudioServer.get_bus_effect_count(bus)
 AudioServer.add_bus_effect(bus,tap)
 game.music_age=14.3
 game.paused=false;game.measuring=true
 var start:=Time.get_ticks_usec()
 var count_min:int=game.model.customers.size()
 var saw_two_playing:=false
 while Time.get_ticks_usec()-start<3500000:
  var outgoing=game.audio_players.get("service")
  var incoming=game.audio_players.get("busy")
  if is_instance_valid(outgoing) and is_instance_valid(incoming) and outgoing.playing and incoming.playing:saw_two_playing=true
  count_min=mini(count_min,game.model.customers.size())
  await process_frame
 game.measuring=false;game.paused=true
 var wall_ms:=float(Time.get_ticks_usec()-start)/1000.0
 var final:Dictionary=game.music_transport_snapshot()
 var frame_count:=tap.get_frames_available()
 var pcm:=tap.get_buffer(frame_count)
 var discarded:=tap.get_discarded_frames()
 var rate:=AudioServer.get_mix_rate()
 var n:=roundi(rate/100.0)
 var quiet:=0
 var longest:=0
 var lowest_db:=0.0
 var bins:Array[float]=[]
 for i in range(0,pcm.size()-n+1,n):
  var energy:=0.0
  for k in range(i,i+n):energy+=pcm[k].length_squared()
  var db:=10.0*log(maxf(energy/(n*2),1.0e-12))/log(10.0)
  bins.append(db)
  if db < -60.0:quiet+=10
  else:quiet=0
  longest=maxi(longest,quiet)
  lowest_db=minf(lowest_db,db)
 var switches:Array[Dictionary]=game.switches
 var transition_ms:=-1.0
 var bins_near_switch:Array[float]=[]
 if require(switches.size()==1,"exactly one Automatic transition"):
  var sw:=switches[0]
  require(sw.from=="service" and sw.to=="busy" and sw.cold,"cold service -> busy")
  transition_ms=float(sw.started_usec-start)/1000.0
  var center:=roundi(transition_ms/10.0)
  bins_near_switch=bins.slice(maxi(0,center-5),mini(bins.size(),center+8))
 require(discarded==0 and absf(frame_count-wall_ms*rate/1000.0)<=2048,"continuous capture sample clock")
 require(count_min>=20,"live dense guest population")
 require(game.writes_attempted==0,"no saves attempted")
 require(final.effective_id=="busy" and not game.audio_players.has("service"),"outgoing retired")
 require(arm=="disabled" or (saw_two_playing and final.playing),"audible overlapping streams")
 require(arm=="audible" or (not saw_two_playing and not final.playing and longest>=3000),"disabled silence control")
 report.merge({"arm":arm,"display":DisplayServer.get_name(),"driver":AudioServer.get_driver_name(),"renderer":RenderingServer.get_video_adapter_name(),"frame_ms":summary(game.step_times),"main_ms":summary(game.tick_times),"wall_ms":wall_ms,"frames":frame_count,"discarded":discarded,"longest_below_minus60_ms":longest,"lowest_10ms_db":lowest_db,"switch":switches,"switch_relative_ms":transition_ms,"bins_10ms_db_next_to_switch":bins_near_switch,"counter_min":count_min,"saw_two_playing":saw_two_playing,"failures":errors},true)
 print("NATIVE_AUTOMATIC_AUDIO_RESULT ",JSON.stringify(report))
 AudioServer.remove_bus_effect(bus,effect_idx)
 for player in game.audio_players.values():player.stop();player.stream=null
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
