extends SceneTree
const Main=preload("res://scripts/main.gd")
class ClockMain extends Main:
 func _load_startup():
  save_writes_suppressed=true;fresh_start=true;paused=true;model.reset_new()
  for item in model.items:
   # Keep the beverage machine facing the aisle. The two work tiles
   # against the wall would otherwise seal off its only approach.
   if item.kind in ["stove","sink"]:item.rot=2
class GuestSyncMain extends Main:
 var sync_calls=0
 var staff_sync_deltas=[]
 var staff_sync_flags=[]
 func _sync_service_guests():
  sync_calls+=1
  super()
 func _animate_staff(delta:float, guests_synced:bool=false):
  var before=sync_calls
  super(delta,guests_synced)
  staff_sync_deltas.append(sync_calls-before)
  staff_sync_flags.append(guests_synced)
var checks=0
var failures=[]
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func release_game(game):
 var reference=weakref(game)
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 check(reference.get_ref()==null,"owned game released after service fixture")
func guest_identity(guest:Dictionary)->Array:
 # JSON numbers decode as floats; compare the schema's identity types exactly.
 return [int(guest.id),int(guest.table_id),int(guest.chair_id),float(guest.x),float(guest.z),int(guest.get("appearance_sequence",guest.id))]
func save_capabilities(payload:Dictionary)->Dictionary:
 var capabilities={}
 for label in ["header","runtime","service"]:
  var scope=payload if label=="header" else (payload.runtime if label=="runtime" else payload.runtime.service)
  var keys=scope.keys();keys.sort()
  var markers={"fields":keys}
  for key in keys:
   if key in ["schema","version"] or str(key).ends_with("_format"):markers[key]=scope[key]
  capabilities[label]=markers
 return capabilities
func completion_clock():
 var game=ClockMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.model._spawn_customer()
 check(game.model.customers.size()==2 and game.model.cooks==1 and game.model.count_kind("stove")==1,"two generated diners share one stove")
 if game.model.customers.size()!=2:
  await release_game(game);return
 for step in range(1000):
  game.model._arrival_elapsed=0.0;game.model.tick(.1)
  if game.model.customers.all(func(guest):return bool(guest.seated)):break
 var first=game.model.customers[0];var second=game.model.customers[1]
 check(first.seated and second.seated,"generated diners reached their actual chairs")
 for guest in game.model.customers:
  guest.phase="cooking";guest.elapsed=0.0;guest.duration=game.Model.PHASE_SECONDS.cooking
 second.elapsed=5.86081833333331
 game._sync_service_guests()
 game.model.service_snapshot=game._service_save_snapshot()
 var before_saved=game.model.save("user://service-clock-before-completion.json")
 check(before_saved,"unfinished cooking saves before real completion: "+game.model.last_error)
 if not before_saved:
  await release_game(game);return
 var before_header=JSON.parse_string(FileAccess.get_file_as_string("user://service-clock-before-completion.json"))
 check(before_header.version==game.SaveContract.VERSION and before_header.runtime.service.version==game.SaveContract.SERVICE_VERSION,"unfinished cooking uses the current save and service contract")
 var capabilities_before=save_capabilities(before_header)
 var record=game.service_guests[int(second.id)]
 var identity=guest_identity(second);var token=int(record.token)
 game._tick_live_service(.1)
 check(is_equal_approx(second.elapsed,5.86081833333331),"unfinished second diner remains behind the first logical stove slot")
 var waiter={}
 for staff in game.staff_states:
  if staff.role=="waiter":waiter=staff;break
 var table=game.model.get_item(int(second.table_id))
 var stove=game.model.items.filter(func(item):return item.kind=="stove")[0]
 record.meal_ready=true;record.meal_station_id=int(stove.id);record.meal_pass_id=-1
 record.plate_owner="staff";record.plate_staff_index=game.staff_states.find(waiter);record.plate_target_id=-1
 waiter.job_kind="deliver_meal";waiter.job_guest_id=int(second.id);waiter.job_token=token
 waiter.job_step=1;waiter.job_elapsed=.8*.65;waiter.station_id=int(stove.id)
 var cell=game._service_destination(waiter,table,Vector2i(floori(waiter.pos.x),floori(waiter.pos.y)))
 check(cell!=Vector2i(-1,-1),"actual table delivery destination remains available")
 if cell==Vector2i(-1,-1):
  await release_game(game);return
 waiter.pos=Vector2(cell)+Vector2(.5,.5);waiter.destination=cell;waiter.path.clear();waiter.index=0
 game._service_contact(waiter,game.staff_states.find(waiter),"serving",table,.65)
 game._tick_live_service(.1)
 check(record.plate_owner=="table" and not record.meal_done and second.phase=="cooking","65 percent table contact transfers custody without completing cooking")
 game._animate_staff(.8*.35+.001)
 check(record.meal_done and waiter.job_kind=="" and second.phase=="cooking","only the final real serving step confirms pending completion")
 check(guest_identity(second)==identity and int(record.token)==token,"real contact retains diner identity and service token")
 var wallet=[game.model.coins,game.model.served,game.model.total_earned]
 game.model.service_snapshot=game._service_save_snapshot()
 var saved=game.model.save("user://service-clock-delivered.json")
 check(saved,"legacy delivered-cooking state saves under the existing codec: "+game.model.last_error)
 if not saved:
  await release_game(game);return
 var hash_before=FileAccess.get_sha256("user://service-clock-delivered.json")
 var header=JSON.parse_string(FileAccess.get_file_as_string("user://service-clock-delivered.json"))
 var capabilities_after=save_capabilities(header)
 check(capabilities_after==capabilities_before,"completion adds no save capability or service marker")
 print("FRESH_COMPLETION_SAVE_CONTRACT ",JSON.stringify({"before":capabilities_before,"after":capabilities_after}))
 var restored=game.model.load_save("user://service-clock-delivered.json")
 check(restored,"legacy delivered-cooking state loads unchanged: "+game.model.last_error)
 if not restored:
  await release_game(game);return
 game._restore_service_runtime()
 check(not game.model.complete_meal_delivery(second),"stale pre-restore guest dictionary cannot publish completion")
 first=game.model.customers[0];second=game.model.customers[1];record=game.service_guests[int(second.id)]
 check(second.phase=="cooking" and record.meal_done,"loading itself does not advance a confirmed meal")
 game._tick_live_service(0.0)
 game.paused=true;game._process(.1)
 check(second.phase=="cooking","zero-time and actual paused updates preserve pending completion")
 game.paused=false;game.editing=true;game._process(.1)
 check(second.phase=="cooking","Decorate does not consume pending completion")
 game.editing=false;game._tick_live_service(.1)
 check(second.phase=="drinking" and first.phase=="cooking","confirmed second meal advances independently of the occupied logical stove")
 if second.phase!="drinking":
  await release_game(game);return
 check(is_zero_approx(second.elapsed) and second.duration==game.Model.PHASE_SECONDS.drinking,"existing beverage wait/consumption duration starts normally")
 check(guest_identity(second)==identity and int(record.token)==token and record.plate_owner=="table" and int(record.plate_target_id)==int(second.table_id),"phase publication retains identity, token and table custody")
 second.elapsed=.5
 check(not game.model.complete_meal_delivery(second) and second.elapsed==.5,"repeated delivery confirmation cannot restart the next phase")
 check(wallet==[game.model.coins,game.model.served,game.model.total_earned] and not second.paid,"meal delivery never performs payment")
 check(FileAccess.get_sha256("user://service-clock-delivered.json")==hash_before,"restoration and reconciliation preserve the input save")
 for staff in game.staff_states:
  if staff.role=="waiter":waiter=staff;break
 game._assign_service_job(waiter,game.staff_states.find(waiter))
 check(waiter.job_kind=="brew" and int(waiter.job_guest_id)==int(second.id) and int(waiter.job_token)==token,"the same diner becomes eligible for its real beverage task")
 game.model.service_snapshot=game._service_save_snapshot()
 check(game.model.save("user://service-clock-reconciled.json"),"reconciled phase and jobs remain valid in the unchanged reader: "+game.model.last_error)
 var standalone=game.Model.new()
 standalone._spawn_customer()
 for guest in standalone.customers:
  guest.phase="cooking";guest.elapsed=0.0;guest.duration=standalone.PHASE_SECONDS.cooking
 standalone._arrival_elapsed=0.0;standalone.tick(.1)
 check(standalone.customers[0].phase=="cooking" and is_equal_approx(standalone.customers[0].elapsed,.1) and is_zero_approx(standalone.customers[1].elapsed),"standalone model keeps its timed recipe and capacity contract")
 check(game.Model.cooking_seconds()==45.0 and game.MEAL_DEPARTURE_SECONDS==120.0,"recipe and abandonment durations stay unchanged")
 await release_game(game)
func eating_clock(game):
 var guest=game.model.customers[0]
 var identity=guest_identity(guest)
 var wallet=[game.model.coins+game.model.total_wages_paid,game.model.served,game.model.total_earned]
 check(guest.phase=="eating" and is_zero_approx(guest.elapsed) and guest.duration==25.0,"actual beverage completion starts the approved 25-second eating phase")
 check(game.Model.cooking_seconds()==45.0 and game.Model.PHASE_SECONDS.drinking==3.0,"eating adjustment preserves cooking and drinking durations")
 for step in range(60):
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1)
 check(guest.phase=="eating" and is_equal_approx(guest.elapsed,6.0),"six real service seconds no longer finish eating")
 for step in range(189):
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1)
 check(guest.phase=="eating" and is_equal_approx(guest.elapsed,24.9),"eating remains active immediately before the 25-second boundary")
 var was_paused=game.paused
 game.paused=true;game._process(1.0)
 check(guest.phase=="eating" and is_equal_approx(guest.elapsed,24.9),"actual pause preserves the eating boundary")
 game.model.service_snapshot=game._service_save_snapshot()
 var saved=game.model.save("user://eating-boundary.json")
 check(saved,"generated eating-boundary save succeeds: "+game.model.last_error)
 if not saved:
  game.paused=was_paused;return
 var checksum=FileAccess.get_sha256("user://eating-boundary.json")
 check(game.model.load_save("user://eating-boundary.json"),"generated eating-boundary save reloads: "+game.model.last_error)
 game._restore_service_runtime();guest=game.model.customers[0]
 var art=game.illustration
 art._refresh_dining()
 check(art._visible_meals.has(int(guest.table_id)),"loaded meal resolves to the retained table's integer key")
 check(art.plain_water!=null and art.plain_water.serves(art,game.service_guests[int(guest.id)]),"signed glass survives reload after the drink station retires")
 # An otherwise identical older save has no evidence of the original artwork.
 game.model.service_snapshot.erase("plain_water_glasses")
 game._restore_service_runtime()
 check(art.plain_water!=null and not art.plain_water.serves(art,game.service_guests[int(guest.id)]),"unmarked table cup remains generic without inferring from the current cabinet")
 check(guest_identity(guest)==identity and guest.phase=="eating" and guest.duration==25.0 and is_equal_approx(guest.elapsed,24.9),"reload retains identity and the exact unfinished eating clock")
 game._process(1.0)
 check(guest.phase=="eating" and is_equal_approx(guest.elapsed,24.9),"reload remains paused at the boundary")
 check(wallet==[game.model.coins+game.model.total_wages_paid,game.model.served,game.model.total_earned] and not guest.paid,"eating and reload do not settle payment early")
 game.paused=was_paused;game._tick_live_service(.1)
 check(guest.phase!="eating","exactly 25 active service seconds finish eating through the existing settlement path")
 check(FileAccess.get_sha256("user://eating-boundary.json")==checksum,"boundary verification preserves the generated source save")
func check_live_guest_sync_handoff():
 var game=GuestSyncMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.paused=false
 game.model._spawn_customer()
 check(game.model.customers.size()==1,"guest sync handoff starts with one real fresh guest")
 if game.model.customers.size()!=1:
  await release_game(game);return
 var guest=game.model.customers[0];var id=int(guest.id)
 var before=game.sync_calls
 game._process(0.0)
 check(game.sync_calls-before==2 and game.staff_sync_deltas==[0] and game.staff_sync_flags==[true],"live tick retains both authoritative syncs and staff skips the consecutive repeat")
 check(game.service_guests.has(id) and is_same(game.service_guests[id].guest,guest),"live staff consumes the authoritative guest identity")
 game.service_guests.erase(id)
 var old_serial=game.service_serial
 game._animate_staff(0.0)
 check(game.staff_sync_deltas==[0,1] and game.staff_sync_flags==[true,false],"standalone staff call still synchronizes its own guests")
 check(game.service_serial==old_serial+1 and game.service_guests.has(id) and is_same(game.service_guests[id].guest,guest),"standalone sync reinstates missing record from the live roster")
 await release_game(game)
func install_workstations(game,verify=false):
 var model=game.model
 var hot={"kind":"qa_hot","name":"QA hot","price":221}
 model.catalog.append(hot)
 model.catalog.append({"kind":"qa_cold","name":"QA cold","price":161,"workstation":"beverage"})
 var stove=model.items.filter(func(item):return item.kind=="stove")[0]
 var drink=model.items.filter(func(item):return item.kind=="beverage")[0]
 stove.kind=hot.kind
 drink.kind="qa_cold"
 if not verify:
  hot.workstation="stove"
  return
 check(model.usable_stoves()==0,"catalog identity alone grants no cooking")
 for unsupported in ["register","qa_cold",42]:
  hot.workstation=unsupported
  check(model.service_kind(hot.kind)==hot.kind and model.usable_stoves()==0,"invalid or chained workstation cannot grant service")
 hot.workstation="stove"
 check(model.count_kind("stove")==0 and model.usable_stoves()==1,"compatible stove retains independent inventory identity")
 check(game._catalog_group(hot.kind)=="Kitchen" and game._catalog_group(drink.kind)=="Drinks","compatible workstations inherit shop categories")
 check(model.opening_readiness_error()=="" and model._tick_service_capacity()==Vector3i(1,1,1),"operating and simulation capacity use capabilities")
 check(model._essential_removal_error([stove.id])!="" and model._essential_removal_error([drink.id])!="","last usable preparation stations stay protected")
 var isolated=game.Model.new()
 isolated.catalog=game.model.catalog
 isolated.items.assign([{"id":1,"kind":hot.kind,"x":8,"z":4,"rot":0}])
 isolated._notify()
 for turn in 4:
  isolated.items[0].rot=turn
  check(isolated.usable_stoves()==1 and isolated.workface_accessible(isolated.items[0]),"compatible stove accessible at turn "+str(turn))
  var face=isolated.workface_cell(isolated.items[0])
  isolated.items.append({"id":2,"kind":"plant","x":face.x,"z":face.y,"rot":0})
  isolated._notify()
  check(isolated.usable_stoves()==0,"blocked compatible stove unavailable at turn "+str(turn))
  isolated.items.pop_back()
  isolated._notify()
 # A compatible service role must not collapse the physical footprint.
 var wide=hot.duplicate(true)
 wide.kind="qa_wide"
 wide.footprint=Vector2i(2,1)
 isolated.catalog=isolated.catalog.duplicate(true)
 isolated.catalog.append(wide)
 isolated.items[0].kind=wide.kind
 for turn in 4:
  isolated.items[0].rot=turn
  isolated._notify()
  var second=Vector2i(8,4)+[Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP][turn]
  check(isolated.usable_stoves()==1 and isolated.workface_accessible(isolated.items[0]),"multi-cell stove accessible at turn "+str(turn))
  check(not isolated._walkable(second) and not isolated.can_place("plant",second.x,second.y),"service alias preserves second cell "+str(turn))


func pickup_reload(legacy:bool,variants=false):
 var game=Main.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.save_writes_suppressed=true
 if variants:install_workstations(game,true)
 game.model._spawn_customer()
 check(game.model.customers.size()==1,"pickup fixture starts with one fresh diner")
 if game.model.customers.size()!=1:
  await release_game(game);return
 var id=int(game.model.customers[0].id)
 var output_id=1
 var output_owner="station"
 if legacy:
  # Use a pre-retirement save. A discarded pass must never receive the next plate.
  var old_path="user://retired-pass.json"
  game.model.service_snapshot=game._service_save_snapshot()
  check(game.model.save(old_path),"save pre-service café")
  var old=JSON.parse_string(FileAccess.get_file_as_string(old_path))
  old.items.append({"id":4,"kind":"counter","x":6,"z":2,"rot":0,"paid_cost":240})
  var file=FileAccess.open(old_path,FileAccess.WRITE)
  file.store_string(JSON.stringify(old));file.close()
  var wallet=game.model.coins
  check(game.model.load_save(old_path) and game.model.get_item(4).is_empty() and game.model.coins==wallet,"retired counter disappears on load without a refund")
  game._restore_service_runtime()
 var cancelled=false
 var resumed_cook=false
 var saved_ready=false
 var pickup_index=-1
 var pickup_seconds=float(game.SERVICE_STEPS.deliver_meal[0].seconds)
 for frame in range(2000):
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1);game._animate_staff(.1);game.animation_time+=.1
  var current=game.service_guests.get(id,{})
  if variants and not resumed_cook:
   for worker in game.staff_states:
    if worker.job_kind!="cook" or worker.job_step!=1 or worker.job_elapsed<=.1:continue
    var stove=game.model.get_item(output_id)
    check(worker.station_id==output_id and worker.destination==game.model.workface_cell(stove),"real cook reaches variant front before progress")
    check(game._service_station("stove",worker.destination,-1).is_empty(),"peer cannot reserve occupied workstation")
    if not cancelled:
     game._clear_service_job(worker)
     check(worker.station_id==-1 and current.meal_station_id==-1 and game._service_station("stove",game.model.workface_cell(stove),-1).get("id")==output_id,"cancel releases the stove and unfinished meal binding")
     cancelled=true
    else:resumed_cook=true
    break
  if not saved_ready and current.get("plate_owner","")==output_owner and current.meal_ready:
   saved_ready=true
   if variants:check(cancelled and resumed_cook,"cancelled cooking reclaimed the compatible stove and completed")
   var ready_token=int(current.token)
   var ready_path="user://ready-plate-%s.json"%output_owner
   check(int(current.plate_target_id)==output_id,"ready plate retains the original output")
   game.model.service_snapshot=game._service_save_snapshot()
   check(game.model.save(ready_path) and game.model.load_save(ready_path),"ready plate saves and reloads on "+output_owner+": "+game.model.last_error)
   if variants:
    check(game.model.get_item(output_id).kind=="qa_hot" and game.model.count_kind("qa_cold")==1,"reload preserves both physical workstation identities")
    var incompatible=game.Model.new()
    incompatible.catalog=game.model.catalog.duplicate(true)
    for definition in incompatible.catalog:
     if definition.kind=="qa_hot":definition.workstation="beverage"
    check(not incompatible.load_save(ready_path) and incompatible.last_error.contains("wrong furnishing type"),"plate cannot reload on a beverage-only variant")
   game._restore_service_runtime()
   current=game.service_guests[id]
   check(current.plate_owner==output_owner and int(current.plate_target_id)==output_id and int(current.token)==ready_token,"pre-pickup reload keeps one output owner and token")
  for index in range(game.staff_states.size()):
   var staff=game.staff_states[index]
   if staff.job_kind!="deliver_meal" or int(staff.job_guest_id)!=id or int(staff.job_step)!=0:continue
   if float(staff.job_elapsed)>=pickup_seconds*.65 and float(staff.job_elapsed)<pickup_seconds:
    pickup_index=index;break
  if pickup_index>=0:break
 check(saved_ready and pickup_index>=0 and game.service_guests.has(id),"real delivery reaches the handoff after reloading the ready plate")
 if pickup_index<0 or not game.service_guests.has(id):
  await release_game(game);return
 var staff=game.staff_states[pickup_index]
 var record=game.service_guests[id]
 var station_id=int(staff.station_id)
 var token=int(staff.job_token)
 var clock=float(staff.job_elapsed)
 var position:Vector2=staff.pos
 var before_payment=[game.model.served,game.model.total_earned]
 check(station_id==output_id and int(record.meal_pass_id)==-1,"active delivery is bound to its original output")
 check_waiter_hand(record,pickup_index,token)
 var path="user://pickup-mid-contact-%s.json"%output_owner
 game.paused=true
 var paused_state=[staff.pos,staff.job_elapsed,record.plate_owner,record.plate_staff_index,game.animation_time]
 game._process(.5)
 check(paused_state==[staff.pos,staff.job_elapsed,record.plate_owner,record.plate_staff_index,game.animation_time],"pause preserves the live pickup clock and hand")
 game.paused=false
 game.model.service_snapshot=game._service_save_snapshot()
 var saved=game.model.save(path)
 check(saved,"real post-contact waiter state saves: "+game.model.last_error)
 if not saved:
  await release_game(game);return
 var digest=FileAccess.get_sha256(path)
 var loaded=game.model.load_save(path)
 check(loaded,"real post-contact waiter state reloads: "+game.model.last_error)
 if not loaded:
  await release_game(game);return
 game._restore_service_runtime()
 var restored_present=pickup_index<game.staff_states.size() and game.service_guests.has(id)
 check(restored_present,"reload restores original waiter index and guest record")
 if not restored_present:
  await release_game(game);return
 var resumed=game.staff_states[pickup_index]
 var restored=game.service_guests[id]
 check(resumed.job_kind=="deliver_meal" and int(resumed.job_step)==0 and int(resumed.job_guest_id)==id and int(resumed.job_token)==token,"reload retains the same unfinished pickup step and token")
 check(int(resumed.station_id)==station_id and int(restored.meal_pass_id)==-1 and is_equal_approx(float(resumed.job_elapsed),clock) and position.is_equal_approx(resumed.pos),"reload retains original output, pickup clock and waiter position")
 check_waiter_hand(restored,pickup_index,token)
 check(int(game._service_target(resumed).get("id",-1))==station_id and game._staff_payload(resumed,pickup_index)=="covered_plate","restored waiter holds the plate and finishes pickup at the original output")
 check([game.model.served,game.model.total_earned]==before_payment,"pickup reload does not settle a payment")
 var table_contact=false
 for frame in range(2000):
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1);game._animate_staff(.1);game.animation_time+=.1
  if game.service_guests.has(id):
   var current=game.service_guests[id]
   if current.plate_owner=="table" and int(current.plate_target_id)==int(current.guest.table_id) and int(current.token)==token:table_contact=true
  if game.model.served>before_payment[0]:break
 check(table_contact,"resumed waiter brings the same order to its own table")
 for frame in range(60):
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1);game._animate_staff(.1);game.animation_time+=.1
 check(game.model.served==before_payment[0]+1 and game.model.total_earned==before_payment[1]+game.model.MEAL_PAYMENT,"resumed diner settles exactly one meal")
 check(FileAccess.get_sha256(path)==digest,"resuming the waiter leaves the generated source save untouched")
 await release_game(game)
func check_waiter_hand(record:Dictionary,index:int,token:int):
 check(record.plate_owner=="staff" and int(record.plate_staff_index)==index and int(record.plate_target_id)==-1 and not record.pass_reserved and not record.meal_done and int(record.token)==token,"pickup has exactly one waiter hand, no target or reservation, and unfinished delivery")
# Keep the economy probe's fixed 100 ms service clock. Vary only presentation
# updates so a renderer cannot advance service, duplicate pay or lose custody.
func menu_step(game,hz:int):
 game.model._arrival_elapsed=0.0 # keep a single real diner
 game._sync_staff_duty()
 game._tick_live_service(.1)
 game._animate_staff(.1,true)
 game.animation_time+=.1
 for update in range(int(hz*.1)):game.illustration._process(1.0/hz)

func menu_fixture(game,payments:Array):
 root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.save_writes_suppressed=true;game.paused=false
 game.settings_controls.sfx_enabled=false
 game.model.meal_completed.connect(func(id,amount):payments.append([id,amount]))

func menu_trace(game,record:Dictionary)->Array:
 var m=game.model
 var sample=[m.served,m.total_earned,m.total_wages_paid,m.wages_due,m.coins,m._next_customer_id-1,m.total_cleaned]
 var clocks=[roundi(game.animation_time*1000000),roundi(record.guest.elapsed*1000000),roundi(m.payroll_elapsed*1000000),roundi(m.payroll_accrued*1000000)]
 var plate=[record.plate_owner,int(record.plate_staff_index),int(record.plate_target_id),int(record.meal_station_id)]
 var drink=[record.drink_owner,int(record.drink_staff_index),int(record.drink_target_id),int(record.drink_station_id)]
 var trace=[sample,clocks,record.guest.phase,int(record.token),plate,drink]
 for staff in game.staff_states:
  trace.append([staff.job_kind,int(staff.job_step),roundi(staff.job_elapsed*1000000),int(staff.job_token),int(staff.station_id)])
 return trace

func menu_service(hz:int,interrupt:bool)->Array:
 var trace=[]
 var payments=[]
 var game=Main.new()
 var menu={"meal":{"id":"qa_meal","prep_seconds":2.5},"drink":{"id":"qa_tea","prep_seconds":2.0}}
 check(game.service_menu.configure(menu),"compatible meal and beverage definitions")
 if interrupt:
  for invalid in [{"meal":{}},{"drink":{"id":" ","prep_seconds":1}},{"meal":{"id":"invalid","prep_seconds":0}},{"meal":{"id":"spoof","prep_seconds":1,"payment":999}},{"unknown":menu.drink}]:
   check(not game.service_menu.configure(invalid),"invalid recipe rejected without replacing current menu")
 menu.meal.id="changed"
 menu_fixture(game,payments)
 install_workstations(game)
 var capital=game.model.coins
 game.model._spawn_customer()
 game._sync_service_guests()
 game.service_menu.configure({})
 if game.model.customers.size()!=1:
  check(false,'expected one guest for recipe service');await release_game(game);return trace
 var id=int(game.model.customers[0].id)
 var checkpoints={}
 var seen={}
 var path="user://recipe-service.json"
 for frame in range(2000):
  menu_step(game,hz)
  if not game.service_guests.has(id):break
  var record=game.service_guests[id]
  if not record.has("recipes") or record.recipes.meal.id!="qa_meal" or record.recipes.drink.id!="qa_tea":
   check(false,"live order keeps both recipe identities independently of later menu changes");break
  trace.append(menu_trace(game,record))
  if record.plate_owner=="table" and record.drink_owner=="table":seen.table=true
  if record.guest.phase=="eating":seen.eating=true
  var stage=""
  var worker=-1
  for index in game.staff_states.size():
   var staff=game.staff_states[index]
   if int(staff.job_guest_id)!=id:continue
   if staff.art_action in ["preparing_food","preparing_drink"] and staff.job_elapsed>=.4 and int(staff.job_step)==0:
    stage=staff.art_action;worker=index
    break
   if staff.job_kind=="take_payment" and staff.job_elapsed>=.4:
    stage="paying";worker=index
    break
   var payload=game._staff_payload(staff,index)
   if payload in ["covered_plate","drink"]:
    stage=payload;worker=index
    break
  if interrupt and stage!="" and not checkpoints.has(stage):
   var before=game.staff_states[worker]
   var expected=float(before.job_elapsed)/(2.5 if stage=="preparing_food" else game.DrinkTiming.PREP)
   if stage.begins_with("preparing"):check(is_equal_approx(before.art_phase,expected),"recipe sets live "+stage+" clock")
   var elapsed=float(before.job_elapsed)
   var token=int(record.token)
   game.paused=true
   game._process(.5)
   check(menu_trace(game,record)==trace[-1],"pause retains service and payroll "+stage)
   game.model.service_snapshot=game._service_save_snapshot()
   if not game.model.save(path):
    check(false,"recipe save "+stage+" "+game.model.last_error);break
   var digest=FileAccess.get_sha256(path)
   game.model.service_snapshot.records[0].recipes.meal.prep_seconds=-1
   check(not game.model.save(path) and FileAccess.get_sha256(path)==digest,"reject invalid recipe before overwrite "+stage)
   # Rebuild the controller and roster without the menu. The active order
   # owns its recipe times. Physical workstation definitions remain required.
   var definitions=game.model.catalog.duplicate(true)
   await release_game(game)
   game=Main.new()
   menu_fixture(game,payments)
   game.model.catalog=definitions
   if not game.model.load_save(path):
    check(false,"recipe reload "+stage+" "+game.model.last_error);break
   game._restore_service_runtime()
   var resumed=game.staff_states[worker]
   check(is_equal_approx(resumed.job_elapsed,elapsed) and menu_trace(game,game.service_guests[id])==trace[-1],"new controller restores service and wallet "+stage)
   check(int(resumed.job_token)==token and int(resumed.job_guest_id)==id,"reload keeps order owner "+stage)
   if stage.begins_with("preparing"):
    check(is_equal_approx(resumed.art_phase,expected),"restored recipe clock "+stage)
   elif stage=="paying":
    check(resumed.job_kind=="take_payment" and payments.is_empty(),"cashier interruption does not pay early")
   else:
    check(game._staff_payload(resumed,worker)==stage,"restored recipe custody "+stage)
   checkpoints[stage]=true
  if game.model.served==1:break
 if interrupt:check(checkpoints.size()==5,"both preparations, both carries and cashier reopened "+str(checkpoints))
 check(seen.has("table") and seen.has("eating"),"meal and drink reached the table before consumption")
 for extra in 20:menu_step(game,hz)
 check(payments==[[id,game.model.MEAL_PAYMENT]],"one payment signal to the original diner")
 check(game.model.coins==capital+game.model.total_earned-game.model.total_wages_paid and game.model.wages_due==0,"wallet reconciles to payment less payroll")
 print("MENU_SERVICE ",JSON.stringify({"presentation_hz":hz,"interrupt":interrupt,"steps":trace.size(),"payments":payments,"sample":trace[-1][0] if not trace.is_empty() else []}))
 check(game.model.served==1 and game.model.total_earned==game.model.MEAL_PAYMENT,"recipe pair pays the approved amount exactly once")
 await release_game(game)
 return trace
func check_service_cadence():
 var game=GuestSyncMain.new()
 root.add_child(game)
 game.set_process(false)
 game.illustration.set_process(false)
 game.cafe_intro.finish()
 game.paused=false
 for hz in [30,60,120,144]:
  game._reset_service_clock()
  game.staff_sync_deltas.clear()
  for frame in hz:game._process(1.0/hz)
  check(game.staff_sync_deltas.size()==60,"one second at %d Hz runs 60 service ticks"%hz)
  check(game.staff_sync_deltas.all(func(count):return count==0),"staff consumes synchronized guests at %d Hz"%hz)
 game.staff_sync_deltas.clear()
 game._process(1.0/120)
 game.paused=true
 game._process(1.0)
 game.paused=false
 game._process(1.0/120)
 check(game.staff_sync_deltas.is_empty(),"pause clears fractional time without catch-up")
 game._process(1.0/120)
 check(game.staff_sync_deltas.size()==1,"two half frames resume one service step")
 var motion=game.illustration.motion
 var key="test_stationary"
 motion.update(key,Vector2.ONE,1.0/60)
 motion.update(key,Vector2.ONE,1.0/60)
 var sample=motion.sample(key)
 sample["reach_overlay"]=true
 check(not motion.sample(key).has("reach_overlay"),"painter additions never escape a sample")
 motion.update(key,Vector2(1.02,1),1.0/60)
 check(motion.sample(key).speed>0.0,"resting pose invalidated by movement")
 await release_game(game)

func run():
 root.size=Vector2i(1360,880)
 check(OS.get_environment("XDG_DATA_HOME")!="" and OS.get_user_data_dir().begins_with(OS.get_environment("XDG_DATA_HOME")),"isolated generated profile")
 var game=Main.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 check(game.fresh_start and not game.save_recovery_blocked,"actual fresh startup path")
 var initial={"items":game.model.items.duplicate(true),"coins":game.model.coins,"cooks":game.model.cooks,"waiters":game.model.waiters,"cleaners":game.model.cleaners,"cashiers":game.model.cashiers}
 for kind in ["stove","beverage","sink"]:
  var item=game.model.items.filter(func(i):return i.kind==kind)[0]
  check(game.model._workface_open_in(item,game.model.items),"fresh "+kind+" workfront open")
 game.model._spawn_customer()
 check(game.model.customers.size()==1,"fresh table admits one real customer")
 # At the fixed starter angle the front sink overlaps the neighboring tap.
 var cleaner=game.staff_states.filter(func(s):return s.role=="cleaner")[0]
 var art=game.illustration
 var parked=cleaner.pos+art._staff_docking(cleaner,"staff_%d"%game.staff_states.find(cleaner))
 var machine=game.model.get_item(2)
 var cup_x=39.0*(machine.x-machine.z)+art.plain_water.pickup(machine.rot).x
 check(39.0*(parked.x-parked.y)-cup_x>25.0,"idle head and cup rim have separate silhouettes")
 check(Vector2i(parked.floor())==game.model.workface_cell(game.model.get_item(3)),"cleaner stays on the sink tile")
 var seconds=0.0
 var checked_eating=false
 var sampled_carry=false
 for frame in range(4000):
  game.model._arrival_elapsed=0.0;game._tick_live_service(.1);game._animate_staff(.1);game.animation_time+=.1;seconds+=.1
  if not sampled_carry and not game.model.customers.is_empty():
   var order=game.service_guests.get(int(game.model.customers[0].id),{})
   if order.get("drink_owner")=="staff":
    # A headless fixture has no automatic painter to observe the real handoff.
    sampled_carry=game.illustration.plain_water!=null and game.illustration.plain_water.serves(game.illustration,order)
  if not checked_eating and not game.model.customers.is_empty() and game.model.customers[0].phase=="eating":
   eating_clock(game);checked_eating=true;seconds+=25.0
  if game.model.served==1:break
 check(sampled_carry,"fresh waiter carried the signed basic water glass")
 check(checked_eating,"fresh production flow reaches the eating boundary checks")
 check(game.model.served==1 and game.model.total_earned==game.model.MEAL_PAYMENT,"untouched public fresh layout serves and settles first meal")
 check(not game.model.customers.is_empty() and not game.model.customers[0].meal_abandoned,"fresh diner finishes without meal abandonment")
 await release_game(game)
 var control=await menu_service(0,false)
 var presented=await menu_service(30,false)
 var interrupted=await menu_service(60,true)
 check(not control.is_empty() and control==presented,"presentation callbacks leave every fixed service tick unchanged")
 check(control==interrupted,"60 Hz presentation and controller reopens retain every service tick")
 await completion_clock()
 await check_live_guest_sync_handoff()
 await check_service_cadence()
 await pickup_reload(false)
 await pickup_reload(true)
 await pickup_reload(false,true)
 print("FRESH_SERVICE_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"initial":initial,"first_payment_seconds":seconds,"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
