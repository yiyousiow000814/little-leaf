extends SceneTree
const Main=preload("res://scripts/main.gd")
const CELL=Vector2i(4,4)
class CheckoutSweep extends "res://scripts/main.gd":
 var admitted_index=-1
 var admitted_turn=false
 var peer_checked=false
 var peer_route_warmed=false
 func _service_destination(staff:Dictionary,item:Dictionary,from:Vector2i,claimed=[],front_claims:Dictionary={})->Vector2i:
  if admitted_index>=0 and is_same(staff,staff_states[admitted_index]):admitted_turn=true
  return super._service_destination(staff,item,from,claimed,front_claims)
 func _staff_work_claim(staff:Dictionary,cell:Vector2i,frame_claims:Dictionary={},known_index:int=-1)->Dictionary:
  var probing=admitted_index>=0 and known_index==admitted_index and not admitted_turn
  var had_route=staff.get("work_route_lengths",{}).has(cell) if probing else false
  var claim=super._staff_work_claim(staff,cell,frame_claims,known_index)
  if probing and not claim.is_empty():
   peer_checked=true
   if not had_route and staff.get("work_route_lengths",{}).has(cell):peer_route_warmed=true
  return claim
class IdleTraceModel extends "res://scripts/core/cafe_model.gd":
 var observation=false
 var bin_active=false
 var observed_calls=[]
 var route_searches=0
 var origin_searches=0
 func path_between(start:Vector2i,finish:Vector2i)->Array[Vector2i]:
  route_searches+=1
  return super.path_between(start,finish)
 func path_tree_from(start:Vector2i)->Dictionary:
  origin_searches+=1
  return super.path_tree_from(start)
 func bin_service_cells(item:Dictionary,layout=null,query:Dictionary={})->Array[Vector2i]:
  if observation:
   observed_calls.append(["bin",int(item.id)])
   bin_active=true
  var result=super.bin_service_cells(item,layout,query)
  bin_active=false
  return result
 func edge_blocked(a:Vector2i,b:Vector2i)->bool:
  if observation and bin_active:observed_calls.append(["bin-wall",a,b])
  return super.edge_blocked(a,b)
var checks=0
var failures=[]
var evidence=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func worker(g,role:String)->Dictionary:
 for staff in g.staff_states:
  if staff.role==role:return staff
 return {}
func fixture(cleaner_first:bool,stage:int=0):
 var g=Main.new();g.save_writes_suppressed=true;g.MinimalStart.apply(g.model)
 g.model.first_guest_pending=false;g.model._spawn_customer();g.model.operating_open=false;g._update_people()
 var guest=g.model.customers[0]
 var table=g.model.get_item(int(guest.table_id));table.x=4;table.z=3;table.rot=2
 var chair=g.model.get_item(int(guest.chair_id));chair.x=4;chair.z=2;chair.rot=2
 for item in g.model.items:
  if item.kind=="sink":item.x=8;item.z=3
  if item.kind=="register":item.x=9;item.z=6
 for cell in [Vector2i(3,3),Vector2i(5,3),Vector2i(4,1)]:
  g.model.items.append({"id":100+g.model.items.size(),"kind":"plant","x":cell.x,"z":cell.y,"rot":0})
 g.model._next_item_id=200;g.model.rebuild_dining_sets();g.model.revision+=1
 guest.phase="cooking";guest.seated=true;guest.admitted=true;guest.waiting=false;guest.x=4.5;guest.z=2.5;guest.route=[];guest.route_index=0
 g._sync_service_guests()
 var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner")
 g.staff_states.erase(waiter);g.staff_states.erase(cleaner)
 g.staff_states.push_front(waiter if cleaner_first else cleaner);g.staff_states.push_front(cleaner if cleaner_first else waiter)
 var record=g.service_guests[int(guest.id)]
 record.order_done=true;record.meal_ready=true;record.meal_done=false;record.plate_owner="staff";record.plate_target_id=-1;record.plate_staff_index=g.staff_states.find(waiter)
 waiter.job_kind="deliver_meal";waiter.job_guest_id=guest.id;waiter.job_token=record.token;waiter.job_step=1;waiter.job_elapsed=.1
 waiter.pos=Vector2(CELL)+Vector2(.5,.5);waiter.destination=Vector2i(-100,-100);waiter.path=[]
 cleaner.pos=Vector2(CELL)+Vector2(.5,.5)
 var id=g.floor_tasks.spawn(Vector2i(5,4),"banana",91,3)
 check(id>0,"generated litter is on actual open eligible floor")
 if id<0:return g
 var entry=g.floor_tasks.messes[id];entry.floor_work_cell=CELL
 g.floor_tasks.assign(cleaner,g.staff_states.find(cleaner))
 check(cleaner.job_kind=="floor" and entry.floor_work_cell==CELL,"actual cleaner claim uses the shared service-side cell")
 cleaner.destination=CELL;cleaner.job_elapsed=.1
 if stage==2:
  cleaner.job_step=2;entry.trash_owner="staff";entry.trash_staff_index=g.staff_states.find(cleaner)
 elif stage==3:
  cleaner.job_step=3;entry.floor_debris="none";entry.trash_owner="none";entry.floor_spill=true;entry.spill_cleaned=false;entry.spill_remaining=1.0;entry.erase("mess_shape")
  g.floor_tasks.geometry.ensure(entry);entry.floor_work_cell=CELL
 return g
func release(g):g.people.free();g.ui.free();g.free()
func roundtrip(g,label:String):
 var before=g._service_save_snapshot();var coins=g.model.coins
 g.model.service_snapshot=before
 var path="user://floor-table-"+label+".json"
 var saved=g.model.save(path);check(saved,label+" shared endpoints save: "+g.model.last_error)
 if not saved:return
 var digest=FileAccess.get_sha256(path)
 var loaded=g.model.load_save(path);check(loaded,label+" shared endpoints reload: "+g.model.last_error)
 if not loaded:return
 g._restore_service_runtime()
 check(FileAccess.get_sha256(path)==digest and g.model.coins==coins,label+" reload leaves generated bytes and wallet unchanged")
 var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner")
 var a=before.staff.filter(func(s):return s.role=="waiter")[0];var b=before.staff.filter(func(s):return s.role=="cleaner")[0]
 check(waiter.pos.is_equal_approx(a.pos) and cleaner.pos.is_equal_approx(b.pos) and is_equal_approx(waiter.job_elapsed,a.job_elapsed) and is_equal_approx(cleaner.job_elapsed,b.job_elapsed),label+" shared positions and both work clocks survive reload")
 check(waiter.job_token==a.job_token and cleaner.job_token==b.job_token and cleaner.job_mess_id==b.job_mess_id,label+" independent task identities survive reload")
func tick(g):g._animate_staff(.05)
func report():
 print("WORK_CLAIM_POLICY_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"evidence":evidence,"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
func _initialize():run.call_deferred()
func run():
 catch_up_service()
 retained_sink_and_dispatch()
 retained_order_plan()
 route_cache_contract()
 late_checkout_peer_admission()
 idle_workface_ordering()
 cold_idle_origin_scope()
 idle_fallback_aperture_scope()
 # First assertion is the same failed-before/passed-after real controller case.
 for cleaner_first in [true,false]:
  for stage in [0,2,3]:
   var g=fixture(cleaner_first,stage);var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner")
   var before_waiter=waiter.job_elapsed;var before_cleaner=cleaner.job_elapsed
   tick(g)
   var shared=waiter.destination==CELL and cleaner.destination==CELL and waiter.job_elapsed>before_waiter and cleaner.job_elapsed>before_cleaner
   check(shared,"unrelated table and floor stage "+str(stage)+" progress together, cleaner_first="+str(cleaner_first))
   evidence.append({"cleaner_first":cleaner_first,"floor_stage":stage,"waiter_destination":str(waiter.destination),"cleaner_destination":str(cleaner.destination),"waiter_elapsed":waiter.job_elapsed,"cleaner_elapsed":cleaner.job_elapsed})
   if not shared:release(g);report();return
   check(g._staff_route(g.staff_states.find(waiter),Vector2i(6,4)).has(Vector2i(5,4)),"actor sharing does not change ordinary static transit")
   var held=g.service_guests.values()[0]
   check(held.plate_owner=="staff" and held.plate_staff_index==g.staff_states.find(waiter),"table worker keeps exclusive meal custody")
   if cleaner_first:roundtrip(g,"stage-"+str(stage))
   release(g)
 # Prospective assignment cannot require an already-assigned job kind.
 var g=fixture(true);var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner");var record=g.service_guests.values()[0]
 g._clear_service_job(waiter);record.guest.phase="ordering";record.order_done=false;record.meal_ready=false;record.plate_owner="kitchen";record.plate_staff_index=-1
 g._assign_service_job(waiter,g.staff_states.find(waiter))
 check(waiter.job_kind=="order" and waiter.table_face_cell==CELL,"unassigned waiter accepts order without waiting for floor cleaner")
 var token=waiter.job_token
 var second={}
 g._add_staff("waiter",Vector2(2.5,4.5));second=g.staff_states[-1]
 g._assign_service_job(second,g.staff_states.size()-1)
 check(second.job_kind=="" and waiter.job_token==token,"a second waiter never receives the same order")
 release(g)
 g=fixture(false);waiter=worker(g,"waiter");cleaner=worker(g,"cleaner")
 waiter.destination=CELL;waiter.table_face_cell=CELL;waiter.table_face_id=int(g.model.customers[0].table_id)
 g._clear_service_job(cleaner);g.floor_tasks.assign(cleaner,g.staff_states.find(cleaner))
 check(cleaner.job_kind=="floor" and g.floor_tasks.record(cleaner).floor_work_cell==CELL,"unassigned cleaner retains reachable pinned side beside active table waiter")
 var mess_id=cleaner.job_mess_id
 g._add_staff("cleaner",Vector2(6.5,4.5));second=g.staff_states[-1]
 g.floor_tasks.assign(second,g.staff_states.size()-1)
 check(second.job_kind=="" and cleaner.job_mess_id==mess_id,"a second cleaner never receives the same litter")
 release(g)
 # Earlier completion must not turn a compatible frame claim anonymous.
 for finish in ["sweep","disposal","waiter"]:
  g=fixture(finish!="waiter",2 if finish=="disposal" else 0);waiter=worker(g,"waiter");cleaner=worker(g,"cleaner")
  if finish=="waiter":waiter.job_elapsed=.79
  elif finish=="sweep":cleaner.job_elapsed=.84
  else:cleaner.job_elapsed=.89
  tick(g)
  if finish=="waiter":check(cleaner.job_elapsed>.1,"floor work advances after preceding table worker completes")
  else:check(waiter.job_elapsed>.1,"table work advances after preceding "+finish+" finishes")
  if finish=="sweep":
   check(g.floor_tasks.completed==1 and cleaner.job_kind=="","sweep settles trash once without reblocking the table")
  if finish=="disposal":check(g.floor_tasks.completed==1 and cleaner.job_kind=="","litter disposal completes exactly once")
  release(g)
 # Distinct table resources share stance even when the earlier waiter
 # completes this frame; task identity, not role, decides compatibility.
 g=fixture(false);waiter=worker(g,"waiter");cleaner=worker(g,"cleaner")
 var second_guest=g.model.customers[0].duplicate(true);second_guest.id=2;second_guest.table_id=200;second_guest.chair_id=201;second_guest.x=3.5;second_guest.z=5.5
 g.model.customers.append(second_guest)
 g.model.items.append({"id":200,"kind":"table","x":3,"z":4,"rot":0})
 g.model.items.append({"id":201,"kind":"chair","x":3,"z":5,"rot":0})
 g.model.items.append({"id":202,"kind":"plant","x":2,"z":4,"rot":0});g.model.revision+=1
 g._sync_service_guests();g._add_staff("waiter",Vector2(CELL)+Vector2(.5,.5));second=g.staff_states[-1]
 g.staff_states.erase(second);g.staff_states.insert(2,second)
 var second_record=g.service_guests[2]
 second_record.order_done=true;second_record.meal_ready=true;second_record.meal_done=false;second_record.plate_owner="staff";second_record.plate_target_id=-1;second_record.plate_staff_index=2
 second.job_kind="deliver_meal";second.job_guest_id=2;second.job_token=second_record.token;second.job_step=1;second.job_elapsed=.1
 waiter.job_elapsed=.79;tick(g)
 check(waiter.job_kind=="" and cleaner.job_elapsed>.1,"first table worker completes while independent cleaner proceeds")
 check(second.job_elapsed>.1 and second.destination==CELL,"different table continues through the earlier table completion snapshot")
 release(g)
 # Snapshot accounting never waives anonymous extras or duplicate ownership.
 g=fixture(true);waiter=worker(g,"waiter");cleaner=worker(g,"cleaner")
 var target=g.model.get_item(int(g.model.customers[0].table_id))
 var intent=g._work_intent(waiter,target,CELL)
 var floor_claim=g._work_intent(cleaner,g._service_target(cleaner),CELL)
 var frames={g.staff_states.find(cleaner):floor_claim}
 check(g._work_cell_available(CELL,waiter,intent,[CELL],frames),"one compatible resource accounts for only its own frame claim")
 check(not g._work_cell_available(CELL,waiter,intent,[CELL,CELL],frames),"an extra anonymous same-cell claim remains exclusive")
 var duplicate=intent.duplicate(true);duplicate.worker=99
 frames={g.staff_states.find(cleaner):duplicate}
 check(not g._work_cell_available(CELL,waiter,intent,[CELL],frames),"a completed duplicate task snapshot cannot grant the same task twice")
 frames={g.staff_states.find(cleaner):{"cell":CELL,"productive":false,"claimed":true}}
 check(g._work_cell_available(CELL,waiter,intent,[CELL],frames),"idle fallback does not become productive ownership")
 # Existing real equipment, rather than a fake destination label, is exclusive.
 var chef=worker(g,"chef");var stove=g.model.get_item(1);stove.x=4;stove.z=5;stove.rot=2;g.model.revision+=1
 chef.job_kind="cook";chef.job_guest_id=waiter.job_guest_id;chef.job_token=waiter.job_token;chef.job_step=0;chef.station_id=1;chef.destination=CELL
 var equipment=g._staff_work_claim(chef,CELL)
 check(not equipment.is_empty(),"exclusive equipment claim has a real reachable authored workface")
 equipment.task=["guest",999,999,"service"]
 frames={g.staff_states.find(chef):equipment}
 check(not g._work_cell_available(CELL,waiter,intent,[CELL],frames),"actual equipment workspace excludes unrelated simultaneous table contact")
 g._clear_service_job(chef)
 # Ledger origin does not change the non-equipment floor contact policy.
 var legacy=g._floor_work_intent(cleaner,g.service_guests.values()[0],CELL)
 var table_cleanup=intent.duplicate(true);table_cleanup.task=["guest",waiter.job_guest_id,waiter.job_token,"table"]
 check(not g.WorkClaims.conflicts(table_cleanup,legacy),"same visit table payload and legacy floor are separate task domains")
 check(g.WorkClaims.task_conflicts(intent.task,g.WorkClaims.task(waiter)),"same table task identity still conflicts")
 # Actual obstacles still win, independent of actor compatibility.
 g.model.items.append({"id":999,"kind":"plant","x":CELL.x,"z":CELL.y,"rot":0});g.model.revision+=1
 check(g._table_service_destination(waiter,target,CELL,[])==Vector2i(-1,-1),"real furnishing still blocks shared table endpoint")
 check(not g.floor_tasks.geometry.work_cells(g.floor_tasks.record(cleaner)).has(CELL),"real furnishing still blocks cleaner physical approach")
 release(g)
 equipment_owner_cases()
 fallback_and_legacy_cases()
 restore_ownership_case()
 report()

func fallback_and_legacy_cases():
 # Idle and a real-but-blocked equipment fallback cannot monopolize any work.
 for mode in ["idle","blocked_target","targetless","layout_hold"]:
  var g=fixture(true);var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner");var chef=worker(g,"chef")
  g.staff_states.erase(chef);g.staff_states.push_front(chef)
  g.service_guests.values()[0].plate_staff_index=g.staff_states.find(waiter)
  chef.pos=Vector2(CELL)+Vector2(.5,.5);chef.destination=CELL
  var stove=g.model.get_item(1);stove.x=8;stove.z=1;stove.rot=0
  g.model.items.append({"id":998,"kind":"plant","x":8,"z":2,"rot":0});g.model.revision+=1
  if mode!="idle":
   chef.job_kind="cook";chef.job_guest_id=waiter.job_guest_id;chef.job_token=waiter.job_token;chef.job_step=0;chef.station_id=1
   if mode=="targetless":chef.job_step=3;g.service_guests.values()[0].meal_pass_id=-1
   if mode=="layout_hold":g.model.service_snapshot.layout_hold={"staff":[{"index":0}]}
  check(not g._staff_owns_work_endpoint(chef,CELL),mode+" does not own the table/floor work cell")
  var entry=g.floor_tasks.record(cleaner)
  check(g.floor_tasks.geometry.available(CELL,cleaner,[]),mode+" does not block floor contact through a second ownership definition")
  # A targetless cook assigned to this artificial guest is only a direct
  # classifier probe; normal assignment/restore rejects duplicate task owners.
  if mode in ["idle","blocked_target"]:
   tick(g)
   check(waiter.job_elapsed>.1 and cleaner.job_elapsed>.1,mode+" lets actual table and floor clocks progress")
  release(g)
 # Saved diner floor and table cleanup for the same visit can both be assigned.
 var g=fixture(true);var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner");var record=g.service_guests.values()[0]
 var mess=g.floor_tasks.record(cleaner).duplicate(true)
 g._clear_service_job(waiter);g._clear_service_job(cleaner);g.floor_tasks.messes.clear()
 record.guest.phase="dirty";record.guest.seated=false;record.guest.dismounting=false;record.guest.paid=true;record.guest.x=-1.5;record.guest.z=6.5
 record.plate_owner="dish_queue";record.plate_staff_index=-1;record.dishes_collected=true;record.drink_owner="cleared";record.table_wiped=false
 for key in ["floor_cell","floor_target","debris_target","spill_target","floor_debris","floor_spill","spill_cleaned","spill_remaining","floor_dirty","floor_cleaned","trash_owner","trash_staff_index","trash_target_id","mess_shape","floor_work_cell"]:record[key]=mess[key]
 g._assign_service_job(waiter,g.staff_states.find(waiter));g._assign_service_job(cleaner,g.staff_states.find(cleaner))
 check(waiter.job_kind=="cleanup" and waiter.job_step==2 and cleaner.job_kind=="cleanup" and cleaner.job_step==3,"same visit grants separate table and legacy-floor tasks, not one whole-guest lock")
 waiter.pos=Vector2(CELL)+Vector2(.5,.5);cleaner.pos=waiter.pos;waiter.destination=CELL;cleaner.destination=CELL
 tick(g)
 check(waiter.job_elapsed>0 and cleaner.job_elapsed>0,"legacy floor and table contacts both progress at one stance")
 release(g)

func restore_ownership_case():
 var g=fixture(true);var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner");var record=g.service_guests.values()[0]
 # Produce a valid one-order save with the real roster, then duplicate only
 # ownership while keeping the declared roster/duty counts consistent.
 g._clear_service_job(waiter);g._clear_service_job(cleaner);g.floor_tasks.messes.clear()
 record.guest.phase="ordering";record.order_done=false;record.meal_ready=false;record.meal_done=false;record.plate_owner="kitchen";record.plate_staff_index=-1
 g._assign_service_job(waiter,g.staff_states.find(waiter))
 g.model.service_snapshot=g._service_save_snapshot()
 var good="user://work-claim-valid.json"
 check(g.model.save(good),"valid original order fixture saves before malformed duplicate probe: "+g.model.last_error)
 var payload=JSON.parse_string(FileAccess.get_file_as_string(good))
 var encoded=payload.runtime.service.staff.filter(func(s):return s.role=="waiter")[0].duplicate(true)
 payload.runtime.service.staff.append(encoded)
 payload.waiters+=1
 payload.duty_counts.waiter+=1;payload.duty_targets.waiter+=1
 var bad="user://work-claim-duplicate.json";var file=FileAccess.open(bad,FileAccess.WRITE);file.store_string(JSON.stringify(payload));file.close()
 var bytes=FileAccess.get_sha256(bad);var coins=g.model.coins;var identity=waiter.job_token
 check(not g.model.load_save(bad) and g.model.last_error.contains("Duplicate saved service task ownership"),"duplicate restored order reaches the dedicated shared task-owner guard")
 check(FileAccess.get_sha256(bad)==bytes and g.model.coins==coins and waiter.job_token==identity,"malformed restore preserves source bytes and live ownership/wallet")
 release(g)

func equipment_owner_cases():
 # A genuine in-flight exclusive workspace cannot be stolen by a different
 # shared-stance task, even when the equipment owner is later in the roster.
 for cleaner_first in [true,false]:
  var g=fixture(cleaner_first);var waiter=worker(g,"waiter");var cleaner=worker(g,"cleaner")
  g._clear_service_job(cleaner);g.floor_tasks.messes.clear()
  var sink={}
  for item in g.model.items:
   if item.kind=="sink":sink=item
  sink.x=4;sink.z=5;sink.rot=2;g.model.revision+=1
  g.dishwashing.dishes[1]={"id":1,"sink_id":int(sink.id),"elapsed":0.0};g.dishwashing.next_id=2
  cleaner.job_kind="wash";cleaner.job_dish_id=1;cleaner.job_token=1;cleaner.job_step=0;cleaner.station_id=int(sink.id)
  cleaner.pos=Vector2(6.5,4.5);cleaner.destination=CELL;cleaner.job_elapsed=0.0
  check(not g._staff_work_claim(cleaner,CELL).is_empty(),"in-flight sink owner has a real selected endpoint, cleaner_first="+str(cleaner_first))
  tick(g)
  check(is_equal_approx(waiter.job_elapsed,.1) and cleaner.destination==CELL,"independent table task preserves the selected sink workspace in both roster orders")
  cleaner.pos=Vector2(CELL)+Vector2(.5,.5);cleaner.path=[];cleaner.job_elapsed=19.96;g.dishwashing.dishes[1].elapsed=19.96
  waiter.pos=cleaner.pos;waiter.path=[]
  tick(g)
  check(g.dishwashing.completed==1 and is_equal_approx(waiter.job_elapsed,.1),"equipment completion keeps its exclusive current-frame claim")
  waiter.pos=Vector2(CELL)+Vector2(.5,.5);waiter.path=[]
  tick(g)
  check(is_equal_approx(waiter.job_elapsed,.1) and g._staff_route(g.staff_states.find(waiter),CELL).is_empty(),"vacant washing tile stays private after completion")
  release(g)

func route_cache_contract():
 var g=Main.new();g.save_writes_suppressed=true;g.MinimalStart.apply(g.model)
 g._update_people()
 var staff=worker(g,"chef");var stove={}
 for item in g.model.items:
  if item.kind=="stove":stove=item;break
 check(not staff.is_empty() and not stove.is_empty(),"route memo fixture uses an actual roster chef and stove")
 if staff.is_empty() or stove.is_empty():release(g);return
 var index:int=g.staff_states.find(staff)
 var face:Vector2i=g.model.workface_cell(stove)
 staff.job_kind="cook";staff.job_step=0;staff.station_id=int(stove.id)
 staff.destination=face;staff.pos=Vector2(face)+Vector2(.7,.5)
 staff.erase("work_route_key");staff.erase("work_route_lengths")
 check(not g._work_contact_valid(staff,stove,Vector2i(-1,-1),{},index) and not staff.has("work_route_key"),"rejected endpoint does not prime a worker route memo")
 check(g._work_contact_valid(staff,stove,face,{},index),"first valid contact passes with a real route lookup")
 var warm:Dictionary=staff.get("work_route_lengths",{})
 check(int(warm.get(face,-1))==0,"same-tile centering costs no grid edge even when off-center")
 var geometry=g.model.navigation_signature()
 check(g._work_route_is_warm(staff,geometry),"matching layout and selected face can reuse the route memo")
 staff.destination=Vector2i(-1,-1)
 check(not g._work_route_is_warm(staff,geometry),"a changed endpoint does not reuse another face's memo")
 staff.destination=face
 staff.pos=Vector2(face)+Vector2(.5,.5)
 check(g._work_contact_valid(staff,stove,face,{},index) and is_same(warm,staff.get("work_route_lengths",{})) and int(warm.get(face,-1))==0,"repeat within the same cell preserves the warm route length")
 g.model.revision+=1
 check(not g._work_route_is_warm(staff,g.model.navigation_signature()) and not g._work_route_is_warm(staff,null),"changed or invalidated layout requires the original contact validation")
 check(g._work_contact_valid(staff,stove,face,{},index) and not is_same(warm,staff.get("work_route_lengths",{})) and int(staff.get("work_route_lengths",{}).get(face,-1))==0,"navigation invalidation replaces the memo and recomputes the centered route")
 var outsider=staff.duplicate(true)
 outsider.erase("node");outsider.erase("work_route_key");outsider.erase("work_route_lengths")
 var key=Vector4i(face.x,face.y,face.x,face.y)
 g._reset_static_service_routes()
 check(g.staff_states.find(outsider)==-1 and not g.static_service_paths.has(key),"non-roster fixture starts with a cold static path cache")
 check(g._work_contact_valid(outsider,stove,face) and g.static_service_paths.has(key),"non-roster contact miss also seeds the static path cache")
 var path:Array=g.static_service_paths.get(key,[])
 check(g._work_contact_valid(outsider,stove,face) and is_same(path,g.static_service_paths.get(key,[])),"repeat leaves the non-roster static path object intact")
 # Block all exits from a real owned tile without changing the selected stove face.
 var directions=[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]
 var origin=Vector2i(-1,-1)
 for z in range(1,g.model.depth-1):
  for x in range(2,g.model.width-1):
   var cell=Vector2i(x,z)
   if absi(cell.x-face.x)+absi(cell.y-face.y)<3 or not g._staff_walkable(cell):continue
   if directions.all(func(direction):return g._staff_walkable(cell+direction) and g.model.item_at(cell.x+direction.x,cell.y+direction.y).is_empty()):
    origin=cell;break
  if origin.x>=0:break
 check(origin.x>=0,"unreachable-route fixture locates an open owned source tile")
 if origin.x>=0:
  for direction in directions:
   var blocked:Vector2i=origin+direction
   g.model.items.append({"id":g.model._next_item_id,"kind":"plant","x":blocked.x,"z":blocked.y,"rot":0})
   g.model._next_item_id+=1
  g.model.revision+=1
  staff.pos=Vector2(origin)+Vector2(.5,.5)
  check(g._staff_walkable(origin) and g._staff_walkable(face) and face==g.model.workface_cell(stove) and not g.model.edge_blocked(Vector2i(stove.x,stove.z),face),"sealed source leaves the actual rotated stove endpoint geometrically valid")
  check(not g._work_contact_valid(staff,stove,face,{},index),"valid geometry still rejects an unreachable route")
  var failed:Dictionary=staff.get("work_route_lengths",{})
  check(failed.has(face) and int(failed[face])==-1,"unreachable route writes an explicit negative memo unlike rejected geometry")
  check(not g._work_contact_valid(staff,stove,face,{},index) and is_same(failed,staff.get("work_route_lengths",{})) and int(failed.get(face,0))==-1,"repeated unreachable query keeps the same negative memo")
 release(g)


func late_checkout_peer_admission():
 var g=CheckoutSweep.new();g.save_writes_suppressed=true;g.MinimalStart.apply(g.model)
 g.model.first_guest_pending=false;g.model._spawn_walkers(1);g.model.operating_open=false;g._update_people()
 var cashier=worker(g,"cashier");var chef=worker(g,"chef");var cleaner=worker(g,"cleaner")
 check(not cashier.is_empty() and not chef.is_empty() and not cleaner.is_empty(),"checkout regression uses the real cashier, chef and cleaner roster")
 if cashier.is_empty() or chef.is_empty() or cleaner.is_empty():release(g);return
 g.staff_states.erase(cashier);g.staff_states.push_front(cashier)
 g.staff_states.erase(chef);g.staff_states.insert(1,chef)
 var guest:Dictionary=g.model.customers[0]
 var cooking=guest.duplicate(true);cooking.id=100;cooking.phase="cooking";cooking.seated=true;cooking.admitted=true
 g.model.customers.append(cooking)
 var register:Dictionary=g.model.checkout_register()
 var front:Vector2i=g.model.workface_cell(register)
 var rear:Vector2i=g.model.checkout_rear(register)
 guest.checkout_cell=front;guest.checkout_register_id=int(register.id);guest.checkout_ticket=1
 guest.checkout_token=-1;guest.settlement_mode="register";guest.phase="checkout_wait";guest.paid=false;guest.admitted=true;guest.seated=false
 guest.x=float(front.x)+.5;guest.z=float(front.y)+.5
 var ready:bool=g.model.checkout_ready(guest,int(register.id))
 check(ready,"synthetic but genuine register payment is ready before the sweep")
 if not ready:release(g);return
 g._sync_service_guests()
 var payment:Dictionary=g.service_guests[int(guest.id)]
 cashier.job_kind="take_payment";cashier.job_guest_id=int(guest.id);cashier.job_token=int(payment.token);cashier.station_id=int(register.id);cashier.job_elapsed=g.Checkout.PAYMENT_SECONDS-.01
 cashier.pos=Vector2(rear)+Vector2(.5,.5);cashier.destination=rear
 var stove={}
 for item in g.model.items:
  if item.kind=="stove":stove=item;break
 check(not stove.is_empty(),"later worker uses a genuine stove")
 if stove.is_empty():release(g);return
 var face:Vector2i=g.model.workface_cell(stove)
 chef.job_kind="cook";chef.job_guest_id=int(cooking.id);chef.job_token=int(g.service_guests[int(cooking.id)].token);chef.station_id=int(stove.id)
 chef.pos=Vector2(face)+Vector2(.5,.5);chef.destination=face;chef.job_elapsed=.1
 var settlement=[0]
 g.model.meal_completed.connect(func(_id,_amount):
  settlement[0]+=1
  if cleaner.job_kind!="":return
  var id=-1
  for z in range(2,g.model.depth-1):
   for x in range(2,g.model.width-1):
    id=g.floor_tasks.spawn(Vector2i(x,z),"banana")
    if id>=0:break
   if id>=0:break
  var index:int=g.staff_states.find(cleaner)
  g.floor_tasks.assign(cleaner,index)
  if cleaner.job_kind!="floor":return
  var dest:Vector2i=g.floor_tasks.destination(cleaner,Vector2i(cleaner.pos.floor()),[],{})
  if dest==Vector2i(-1,-1):return
  cleaner.pos=Vector2(dest)+Vector2(.5,.5);cleaner.destination=dest
  cleaner.erase("work_route_key");cleaner.erase("work_route_lengths")
  g.admitted_index=index
 )
 tick(g)
 check(settlement[0]==1 and bool(guest.paid),"payment really emits synchronously once during the first worker's turn")
 check(g.admitted_index>1,"checkout listener assigns actual eligible floor work to a previously idle later worker")
 check(g.peer_checked,"later stove gate observes the new live peer before that peer takes its turn")
 check(g.peer_route_warmed,"same-step late contact preserves the newly admitted peer’s route memo write")
 check(g.admitted_turn and chef.job_elapsed>.1,"both the chef and the admitted cleaner still get their original turns")
 release(g)


func idle_workface_ordering():
 var g=Main.new();g.save_writes_suppressed=true
 var model=IdleTraceModel.new()
 g.model=model;g.MinimalStart.apply(model);g._update_people()
 var waiter=worker(g,"waiter")
 check(not waiter.is_empty(),"idle fallback uses actual game roster")
 if waiter.is_empty():release(g);return
 var index:int=g.staff_states.find(waiter)
 var origin=Vector2i(7,6)
 var north=origin+Vector2i.UP
 var west=origin+Vector2i.LEFT
 var bin={"id":99990,"kind":"bin","x":7,"z":4,"rot":1}
 for stage in 4:
  if stage==1:
   model.items.push_front(bin)
   model.items.append({"id":99991,"kind":"bin","x":5,"z":4,"rot":3})
  elif stage==2:
   model.built_walls.append({"id":99992,"axis":"x","x":7,"z":5,"height":"full","material":"sage_panels"})
  elif stage==3:
   model.items.remove_at(0);model.items.pop_back();model.built_walls.clear();model.wall_attachments.clear()
  model.revision+=1;g._refresh_idle_homes()
  for staff in g.staff_states:
   if not is_same(waiter,staff):staff.idle_home_cell=Vector2i(-1,-1)
  waiter.pos=Vector2(origin)+Vector2(.5,.5);waiter.idle_return_delay=0.0
  var home:Vector2i=waiter.idle_home_cell
  check(home.x>=1 and home!=north and home!=west,"valid fallback setup keeps the two equal-distance neighbors unclaimed")
  check(g._is_station_workface(north)==(stage==1),"the live wall blocks only the bin approach, and removing bins clears it")
  if stage in [0,3]:
   check(not g._is_station_workface(west) and not g._static_service_path(origin,north).is_empty() and not g._static_service_path(origin,west).is_empty(),"north and west are real available equal-distance candidates")
  model.observed_calls=[];model.observation=true
  # Capture the existing authoritative per-cell workface checks, including
  # the failed current-cell fast path before the row-major fallback.
  g._is_station_workface(origin)
  for z in model.depth:
   for x in range(1,model.width):g._is_station_workface(Vector2i(x,z))
  model.observation=false
  var expected:Array=model.observed_calls
  model.observed_calls=[];model._wall_index_revision=-1
  g._reset_static_service_routes()
  model.observation=true
  var selected:Vector2i=g._staff_idle_cell(index,[origin,home])
  model.observation=false
  check(model.observed_calls==expected,"stage "+str(stage)+" retains exact order and count of bin and nested wall queries")
  check(selected==(west if stage==1 else north),"stage "+str(stage)+" preserves nearest-cell and row-major tie selection")
  if stage==3:
   check(expected.is_empty() and model._wall_index_revision==-1,"bin-free and wall-free lookup does not initialize the wall index")
 release(g)

func cold_idle_origin_scope():
 var g=Main.new();g.save_writes_suppressed=true
 var model=IdleTraceModel.new()
 g.model=model;g.MinimalStart.apply(model)
 var origin=Vector2i(7,6)
 var targets=[Vector2i(-1,-1),origin,Vector2i(6,6),Vector2i(7,5),Vector2i(8,6),Vector2i(7,7),Vector2i(8,6)]
 var residents={}
 for z in model.depth:
  for x in range(1,model.width):
   var cell=Vector2i(x,z)
   if cell==origin:continue
   var tree=model.path_tree_from(cell)
   if not tree.is_empty():residents[cell]=tree
   if residents.size()==16:break
  if residents.size()==16:break
 check(residents.size()==16,"cold origin fixture has 16 real resident route trees")
 var stock_paths=[]
 var stock_cache=[]
 var scope={}
 for mode in [false,true]:
  g._reset_static_service_routes(hash(model.navigation_signature()))
  g.static_service_trees=residents.duplicate()
  # Leave the wall index cold so early invalid and identity paths cannot
  # accidentally instantiate it before the first real traversal.
  model._wall_index_revision=-1
  model.route_searches=0;model.origin_searches=0
  for i in targets.size():
   var to:Vector2i=targets[i]
   var route=g._idle_scoped_static_path(origin,to,scope) if mode else g._static_service_path(origin,to)
   if i<2:check(model._wall_index_revision==-1,"early invalid/identity path does not initialize the wall index")
   var cache=[g.static_service_paths.duplicate(true),g.static_service_missed_origins.duplicate(),model._wall_index_revision]
   if not mode:stock_paths.append(route);stock_cache.append(cache)
   else:
    check(route==stock_paths[i],"same shortest route and original direction order to "+str(to))
    check(cache==stock_cache[i],"same path-cache bytes and miss accounting after "+str(to))
  check(g.static_service_trees==residents and not g.static_service_trees.has(origin),"scope never admits a persistent seventeenth tree")
  if mode:
   check(model.route_searches==2 and model.origin_searches==1,"only the two conservative early searches and one temporary tree run")
  else:
   check(model.route_searches==6 and model.origin_searches==0,"baseline performs six cache-miss searches")
 check(not scope.is_empty(),"valid cold paths actually exercised the temporary tree")
 release(g)

func idle_fallback_aperture_scope():
 var g=Main.new();g.save_writes_suppressed=true
 var north=Vector2i(0,1)
 var south=Vector2i(0,7)
 var first={"id":991,"kind":"door","host_id":"shell:west","offset":1.5,"width":1.0}
 var second=first.duplicate();second.offset=7.5
 # No door is a sentinel only after the ordered complete scan.
 var window=first.duplicate();window.kind="window"
 g.model.wall_attachments.assign([window])
 var old_scope:Array=[null]
 check(not g._idle_fallback_door_landing(north,old_scope) and old_scope[0] is bool,"window-only scan establishes no-door sentinel")
 check(not g._idle_fallback_door_landing(south,old_scope) and not g._is_door_landing(south),"window-only sentinel agrees with original next cell")
 g.model.changed.connect(func():g.model.wall_attachments.assign([first,second]),CONNECT_ONE_SHOT)
 g.model.changed.emit()
 var doors:Array=[null]
 check(g._idle_fallback_door_landing(north,doors)==g._is_door_landing(north) and g._is_door_landing(north),"fresh invocation after listener sees first aperture")
 check(doors[0] is Dictionary and doors[0].size()==1 and doors[0].has(0),"first hit only resolves the first attachment")
 check(g._idle_fallback_door_landing(south,doors)==g._is_door_landing(south) and g._is_door_landing(south),"different second aperture survives duplicate attachment IDs")
 check(doors[0] is Dictionary and doors[0].size()==2 and doors[0].has(1),"memo distinguishes attachment ordinals")
 var invalid=first.duplicate();invalid.host_id="no-such-fixture-host"
 var nonfinite=second.duplicate();nonfinite.offset=NAN
 g.model.wall_attachments.assign([invalid,nonfinite])
 var uncacheable:Array=[null]
 check(g._idle_fallback_door_landing(north,uncacheable)==g._is_door_landing(north) and uncacheable[0]==null,"unresolved or nonfinite aperture does not become cached or no-door")
 release(g)

func retained_order_plan():
 var g=fixture(false)
 var waiter=worker(g,"waiter")
 var index=g.staff_states.find(waiter)
 var guest=g.model.customers[0]
 guest.phase="ordering"
 waiter.job_kind="order";waiter.job_step=0
 var table=g.model.get_item(int(guest.table_id))
 g.model.begin_routing()
 g._sweep=g.StaffSweep.new()
 g._prepare_work_plans()
 var frame={"planning":true,"workface_layout":null,"checkout_cells":{}}
 var first=g._planned_face(index,waiter,table,CELL,[],frame)
 check(first==CELL,"ordinary table face planned")
 var plan=g._work_plans[index]
 var contact=plan.contact
 g._prepare_work_plans()
 check(g._planned_face(index,waiter,table,CELL,[],frame)==CELL and not contact.is_empty() and is_same(contact,plan.contact),"matching order retains its contact")
 frame.checkout_cells[CELL]=true
 check(g._planned_face(index,waiter,table,CELL,[],frame)!=CELL,"checkout claim invalidates a retained choice immediately")
 frame.checkout_cells.clear()
 check(g._planned_face(index,waiter,table,CELL,[],frame)==CELL,"released workface is usable again")
 waiter.job_token+=1
 g._planned_face(index,waiter,table,CELL,[],frame)
 check(plan.contact.task[2]==waiter.job_token,"a new task at the same table gets its own identity")
 var old_layout=g._order_geometry()
 var replacement=guest.duplicate(true)
 g.model.customers[0]=replacement
 var current=g._order_geometry()
 check(not is_same(old_layout,current) and is_same(current.active[guest.id],replacement),"replacing a guest with the same ID updates the layout lookup")
 g.model.end_routing()
 table.rot=posmod(int(table.rot)+1,4)
 g.model.begin_routing()
 g._prepare_work_plans()
 check(not is_same(plan,g._work_plans[index]),"rotation invalidates the plan even when occupancy is unchanged")
 g.model.end_routing()
 g._sweep=null
 release(g)

func catch_up_service():
 # Compare the final visible pose and ownership with four unsuppressed
 # steps in the same animation frame. Include actual table/floor contacts.
 var a=fixture(false);var b=fixture(false)
 for g in [a,b]:
  g.paused=false
  g._sync_staff_duty()
 a._advance_service(4.0/60.0)
 for i in 4:
  if i>0:
   b._update_people()
   b._sync_staff_duty()
  b._advance_service(1.0/60.0)
 check(a.model.customers==b.model.customers and a.service_guests==b.service_guests,"catch-up preserves customer and meal state")
 check(a.dishwashing.snapshot()==b.dishwashing.snapshot() and a.floor_tasks.messes==b.floor_tasks.messes,"catch-up preserves cleaning custody")
 check(a.staff_states.size()==b.staff_states.size(),"catch-up preserves roster")
 for i in mini(a.staff_states.size(),b.staff_states.size()):
  for key in ["job_kind","job_step","job_elapsed","pos","art_action","art_contact","art_payload","art_target","art_phase","art_heading"]:
   check(a.staff_states[i].get(key)==b.staff_states[i].get(key),"catch-up matches visible field "+key+" on "+str(i))
 check(not a._intermediate_service_step,"next refresh publishes immediately")
 release(a);release(b)

func retained_sink_and_dispatch():
 var g=fixture(false)
 var sink={}
 for item in g.model.items:
  if item.kind=="sink":sink=item;break
 var waiter=worker(g,"waiter")
 waiter.job_kind="cleanup";waiter.job_step=1;waiter.station_id=sink.id
 g.model.begin_routing()
 var front=g.model.workface_cell(sink)
 waiter.destination=front
 check(not g.dishwashing.pinned_drop(waiter,sink,front,front,[],true,{}),"an old front deposit cannot remain pinned")
 var faces=g.dishwashing._faces(sink)
 var side=faces[0]
 waiter.destination=side
 check(g.dishwashing.pinned_drop(waiter,sink,side,side,[],true,{}),"an available side drop stays pinned")
 check(not g.dishwashing.pinned_drop(waiter,sink,side,side,[side],true,{}),"live claims invalidate a retained sink drop")
 g.model.end_routing()
 sink.rot=posmod(int(sink.rot)+1,4)
 g.model.begin_routing()
 check(not is_same(faces,g.dishwashing._faces(sink)),"rotating a sink discards its old approaches")
 g._sweep=g.StaffSweep.new()
 g._offers=g._service_offers()
 g.floor_tasks.messes.clear()
 g.dishwashing.dishes[101]={"id":101,"sink_id":sink.id,"elapsed":0.0}
 g._sweep.washers[sink.id]=true
 check(not g._role_has_work("cleaner"),"a staffed sink does not wake another cleaner")
 g._sweep.washers.erase(sink.id)
 check(g._role_has_work("cleaner"),"releasing a sink exposes its dish immediately")
 g._offers=null;g._sweep=null
 g.model.end_routing()
 release(g)
