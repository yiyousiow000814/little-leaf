extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const Reconcile=preload("res://scripts/gameplay/cafe_layout_reconcile.gd")
const Hold=preload("res://scripts/persistence/cafe_layout_hold.gd")
const AudioDrain=preload("res://tests/fixtures/audio_mixer_drain.gd")
class Fixture extends "res://scripts/main.gd":
 func _load_startup():save_writes_suppressed=true;fresh_start=true;MinimalStart.apply(model)
var checks=0
var failures=[]
var fixtures={}
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
# Compare complete validated proposals against the unchanged scan, not just
# success flags or cell counts. Exercise the cold fallback on the same input.
func checked_plan(model,prior:Array,snapshot:Dictionary)->Dictionary:
 var current=[model.customers,model.items,model.coins,model.service_snapshot,model._decoration_baseline,prior,snapshot]
 var before=current.duplicate(true)
 var stock=Reconcile._plan(model,prior,snapshot,false)
 var indexed=Reconcile._plan(model,prior,snapshot,true)
 check(indexed==stock,"indexed Apply preserves the complete ordered proposal")
 check(before==current,"both planners leave input records and draft untouched")
 return indexed if model.decoration_session_active else stock

func group_ordinals(groups:Array)->Array:
 var result:Array=[]
 for group in groups:
  var ordinals:Array=[]
  for node in group:ordinals.append(node.ordinal)
  result.append(ordinals)
 return result

func check_indexed_groups():
 var rng=RandomNumberGenerator.new();rng.seed=707003
 var kinds=["guest","staff","dish","floor"]
 for sample in 96:
  var nodes:Array=[];var count=1+(sample*13)%94
  for ordinal in count:
   var kind:String=kinds[rng.randi_range(0,3)]
   var id=rng.randi_range(1,2*count) if sample%6==0 else ordinal+1
   var row={"a":rng.randi_range(-count,2*count),"b":rng.randi_range(-count,2*count),
    "job_kind":["idle","wash","floor"][rng.randi_range(0,2)],"job_guest_id":rng.randi_range(-count,count+1),
    "job_dish_id":rng.randi_range(-count,count+1),"job_mess_id":rng.randi_range(-count,count+1)}
   var parts:Array=[{"value":row,"fields":["a","b"]}]
   if kind=="guest":parts.append({"value":{"dish_id":rng.randi_range(-count,count+1)},"fields":[]})
   nodes.append({"kind":kind,"id":id,"parts":parts,"ordinal":ordinal})
  check(group_ordinals(Reconcile._groups(nodes))==group_ordinals(Reconcile._indexed_groups(nodes)),
   "component roots and enqueue order for shared hosts/direct guest dish floor links "+str(sample))

func checkpoint(game,name:String):
 if fixtures.has(name):return
 game.model.service_snapshot=game._service_save_snapshot()
 var data=game.model.save_data()
 check(not data.is_empty(),name+" natural fixture encodes: "+game.model.last_error)
 if not data.is_empty():
  if name=="washing":
   var queue=data.runtime.service.dishwashing
   queue.dishes.append({"id":queue.next_id,"sink_id":queue.dishes[0].sink_id,"elapsed":0.0});queue.next_id+=1
  fixtures[name]=data.duplicate(true)
func load_fixture(name:String):
 var path="user://fixture-"+name+".json"
 FileAccess.open(path,FileAccess.WRITE).store_string(JSON.stringify(fixtures[name]))
 var model=Model.new();check(model.load_save(path),name+" generated fixture loads: "+model.last_error);return model
func frozen(model)->String:return JSON.stringify([model.customers,model.service_snapshot])
func sell(model,id:int)->bool:
 var planner=Plan.new();var quote=planner.prepare_sell(model,id,Plan.Context.DECORATE)
 return quote.ok and planner.commit(model,quote)
func publish_for_test(model,plan:Dictionary):
 model.customers.assign(plan.customers);model.service_snapshot=plan.service;model.finish_decoration_session()
func check_clock_identity(before:Dictionary,after:Dictionary,label:String):
 check(before.customers.size()==after.customers.size(),label+" preserves visit count")
 for index in before.customers.size():
  var a=before.customers[index];var b=after.customers[index]
  for key in ["id","phase","elapsed","duration","paid","checkout_ticket","checkout_token"]:check(a[key]==b[key],label+" guest "+key)
 for index in before.service.staff.size():
  for key in ["role","job_kind","job_guest_id","job_token","job_step","job_elapsed"]:check(before.service.staff[index][key]==after.service.staff[index][key],label+" staff "+str(index)+" "+key)
 for index in before.service.records.size():
  for key in ["guest_id","token","meal_wait_seconds","plate_owner","drink_owner","trash_owner","plate_staff_index","drink_staff_index","trash_staff_index","meal_done","drink_done"]:check(before.service.records[index][key]==after.service.records[index][key],label+" record "+key)
func run_case(name:String,kind:String):
 var m=load_fixture(name);var prior=m.items.duplicate(true);var before={"customers":m.customers.duplicate(true),"service":m.service_snapshot.duplicate(true)}
 var baseline=frozen(m);var wallet=m.coins;m.begin_decoration_session()
 var target=m.items.filter(func(item):return item.kind==kind)[0];var refund=m.logical_refund(int(target.id))
 check(sell(m,int(target.id)),name+" sells active "+kind)
 check(frozen(m)==baseline,name+" draft retains exact service")
 var draft=JSON.stringify([m.items,m.coins,m._decoration_baseline]);var plan=checked_plan(m,prior,m.service_snapshot)
 check(plan.ok,name+" constructs validated plan: "+str(plan.get("error","")))
 check(JSON.stringify([m.items,m.coins,m._decoration_baseline])==draft and frozen(m)==baseline,name+" planning is read-only")
 if not plan.ok:return
 check(plan.data.version==16 and plan.service.has("layout_hold"),name+" uses rejecting-old-client format")
 check(not plan.service.layout_hold.hosts.is_empty(),name+" records detached host explicitly")
 check_clock_identity(before,{"customers":plan.customers,"service":plan.service},name)
 if name=="cooking":rejects_corruption(m,plan)
 check(m.save("user://draft-"+name+".json"),name+" draft autosave keeps baseline")
 var interrupted=Model.new();check(interrupted.load_save("user://draft-"+name+".json") and interrupted.coins==wallet and not interrupted.get_item(int(target.id)).is_empty(),name+" interrupted draft restores host and wallet")
 publish_for_test(m,plan)
 check(m.coins==wallet+refund and m.get_item(int(target.id)).is_empty(),name+" Apply preserves one refund and no ghost furniture")
 check(m.save("user://held-"+name+".json"),name+" held state saves: "+m.last_error)
 var loaded=Model.new();check(loaded.load_save("user://held-"+name+".json"),name+" held state reloads: "+loaded.last_error)
 check(JSON.parse_string(frozen(loaded))==JSON.parse_string(frozen(m)),name+" saved detached state preserves all values")
 # Restore compatible equipment through the existing purchase quote; the old
 # sold ID is never recreated, and held progress must bind to the new product.
 var held_items=loaded.items.duplicate(true);loaded.coins+=10000;loaded.begin_decoration_session()
 var planner=Plan.new();var product="table_set" if kind=="table" else kind
 var quote=planner.prepare(loaded,product,-1,int(target.rot),Vector2i(target.x,target.z),[],Plan.Context.DECORATE)
 check(quote.ok and planner.commit(loaded,quote),name+" buys compatible replacement")
 var resumed=checked_plan(loaded,held_items,loaded.service_snapshot)
 check(resumed.ok,name+" replacement reconciliation: "+str(resumed.get("error","")))
 if resumed.ok:
  check(not resumed.service.has("layout_hold") and resumed.data.version==(15 if kind in ["table","register"] else 17),name+" replacement releases holds and validates the ordinary client contract")
  check_clock_identity(before,{"customers":resumed.customers,"service":resumed.service},name+" resumed")
  publish_for_test(loaded,resumed);check(loaded.save("user://resumed-"+name+".json"),name+" rebound state persists")
func check_restored_host():
 var current={"id":8,"kind":"stove","x":4,"z":5,"rot":0}
 var restored=JSON.parse_string(JSON.stringify(current))
 check(Hold.same_host(current,restored),"integer and restored JSON hosts match")
 for field in Hold.HOST_FIELDS:
  var changed=restored.duplicate()
  changed[field]="sink" if field=="kind" else changed[field]+1
  check(not Hold.same_host(current,changed),"changed host field invalidates route "+field)

func run_store_case(name:String,kind:String):
 var m=load_fixture(name);var prior=m.items.duplicate(true);var wallet=m.coins;var next_id=m._next_item_id
 var before={"customers":m.customers.duplicate(true),"service":m.service_snapshot.duplicate(true)}
 var target=m.items.filter(func(item):return item.kind==kind)[0].duplicate(true)
 m.begin_decoration_session();var planner=Plan.new();var quote=planner.prepare_store(m,int(target.id))
 check(quote.ok and planner.commit(m,quote),name+" stores functional furniture")
 check(m.coins==wallet and m._next_item_id==next_id and m.customers==before.customers and m.service_snapshot==before.service,name+" Store changes no wallet, work or identities")
 var plan=checked_plan(m,prior,m.service_snapshot)
 check(plan.ok,name+" stored service reconciliation: "+str(plan.get("error","")))
 if not plan.ok:return
 check(plan.data.version==17 and plan.service.has("layout_hold"),name+" Storage and held service share17")
 check_clock_identity(before,{"customers":plan.customers,"service":plan.service},name+" stored")
 publish_for_test(m,plan);check(m.save("user://stored-"+name+".json"),name+" stored functional save")
 var loaded=Model.new();check(loaded.load_save("user://stored-"+name+".json"),name+" stored functional reload: "+loaded.last_error)
 var held_items=loaded.items.duplicate(true);loaded.begin_decoration_session();planner=Plan.new()
 var product=preload("res://scripts/gameplay/cafe_storage.gd").kind_for(loaded,int(target.id))
 quote=planner.prepare(loaded,product,-1,int(target.rot),Vector2i(target.x,target.z),[],Plan.Context.DECORATE,Plan.Source.STORAGE,int(target.id))
 check(quote.ok and planner.commit(loaded,quote),name+" free restoration uses same functional ID")
 var resumed=checked_plan(loaded,held_items,loaded.service_snapshot)
 check(resumed.ok,name+" restored functional reconciliation: "+str(resumed.get("error","")))
 if resumed.ok:
  check(not resumed.service.has("layout_hold") and resumed.data.version==17,name+" original work resumes while Storage contract stays explicit")
  check_clock_identity(before,{"customers":resumed.customers,"service":resumed.service},name+" free restored")
  for index in before.service.staff.size():
   var owner=before.service.staff[index]
   if owner.station_id!=target.id:continue
   var active=resumed.service.staff[index]
   check(active.destination==owner.destination and active.index==owner.index and active.path==owner.path,name+" exact host restore keeps the valid route")
  publish_for_test(loaded,resumed)
  check(loaded.coins==wallet and loaded._next_item_id==next_id and loaded.storage.items.is_empty(),name+" full store/reload/unpack conserves inventory and coins")
  check(loaded.save("user://stored-resumed-"+name+".json"),name+" resumed stock persists")

func rejects_corruption(m,plan:Dictionary):
 var codec=preload("res://scripts/persistence/cafe_runtime_codec.gd").new()
 var original=plan.data.runtime
 var mutations=[]
 var raw=original.duplicate(true);raw.service.layout_hold.guests[0].token+=1;mutations.append(raw)
 raw=original.duplicate(true);raw.service.layout_hold.hosts.append(raw.service.layout_hold.hosts[0].duplicate(true));mutations.append(raw)
 raw=original.duplicate(true);raw.service.layout_hold.guests[0].id=999;mutations.append(raw)
 raw=original.duplicate(true);raw.service.layout_hold.hosts[0].kind="plant";mutations.append(raw)
 raw=original.duplicate(true);raw.service.layout_hold.staff[0].index={};mutations.append(raw)
 raw=original.duplicate(true);raw.service.staff[0].job_guest_id={};mutations.append(raw)
 raw=original.duplicate(true);raw.customers[0].id={};mutations.append(raw)
 raw=original.duplicate(true);raw.erase("layout_hold_format");mutations.append(raw)
 for index in mutations.size():
  check(not codec.validate(mutations[index],m.items,m.cooks,m.PHASES,16,m.staff_roster(),m.duty_counts).ok,"corrupt held identity/format rejected "+str(index))
 check(not codec.validate(original,m.items,m.cooks,m.PHASES,15,m.staff_roster(),m.duty_counts).ok,"legacy version cannot disguise suspended work")
func unusable_layout():
 var m=load_fixture("cooking");m.coins=100000;var items=m.items.duplicate(true);var original={"customers":m.customers.duplicate(true),"service":m.service_snapshot.duplicate(true)}
 m.begin_decoration_session()
 var count=0
 for z in m.depth:
  for x in m.width:
   if not m.is_floor_owned(Vector2i(x,z)) or not m.item_at(x,z).is_empty():continue
   var planner=Plan.new();var q=planner.prepare(m,"plant",-1,0,Vector2i(x,z),[],Plan.Context.DECORATE)
   if q.ok and planner.commit(m,q):count+=1
 var plan=checked_plan(m,items,m.service_snapshot)
 check(count>20 and plan.ok,"geometrically valid unusable floor constructs hold plan: "+str(plan.get("error","")))
 if plan.ok:
  check(plan.service.layout_hold.staff.size()==m.service_snapshot.staff.size(),"no usable floor holds every worker")
  check(plan.service.layout_hold.guests.size()==m.customers.size(),"no usable floor holds every visit")
  publish_for_test(m,plan)
  check(m.save("user://no-floor.json"),"unusable layout saves without ghost inventory")
  check(m.load_save("user://no-floor.json"),"unusable layout reloads: "+m.last_error)
  var blocked=m.items.duplicate(true);m.begin_decoration_session()
  var baseline_ids=items.map(func(item):return int(item.id))
  for item in m.items.duplicate():
   if int(item.id) not in baseline_ids:check(sell(m,int(item.id)),"clear one blocking furnishing")
  var restored=checked_plan(m,blocked,m.service_snapshot)
  check(restored.ok and not restored.service.has("layout_hold") and restored.data.version in [15,17],"compatible floor releases all original service and validates the ordinary client contract")
  if restored.ok:check_clock_identity(original,{"customers":restored.customers,"service":restored.service},"restored floor")
func check_paused_move(game,carrying:bool):
 var label="held cup" if carrying else "empty hand"
 check(game.model.load_save("res://tests/fixtures/drink-pickup-v17.json"),label+" loads the pickup")
 game._restore_service_runtime()
 for tick in (6 if carrying else 0):game._tick_live_service(.1);game._animate_staff(.1)
 var worker=game.staff_states[1];var payload="drink" if carrying else "none"
 check(worker.art_action=="collecting_drink" and worker.art_target_id==2 and worker.art_contact==carrying and worker.art_payload==payload,label+" starts at the machine")
 var elapsed=worker.job_elapsed;var token=worker.job_token;var coins=game.model.coins
 game.paused=true;game._toggle_edit()
 check(not game.model.move(2,7,1),label+" occupied destination rejects the move")
 game._toggle_edit()
 check(not game.editing and worker.art_target_id==2 and worker.art_contact==carrying and worker.art_payload==payload,label+" unchanged Apply preserves pickup")
 game._toggle_edit()
 check(game.model.move(2,6,1),label+" draft moves the same machine")
 game._cancel_edit()
 worker=game.staff_states[1]
 check(game.model.get_item(2).x==9 and worker.art_target==Vector2(9.5,1.5) and worker.art_contact==carrying and worker.art_payload==payload,label+" Cancel restores pickup")
 game._toggle_edit()
 check(game.model.move(2,6,1),label+" second draft moves the machine")
 game._toggle_edit()
 check(game.paused and not game.editing and game.model.get_item(2).x==6 and game.model.coins==coins,label+" Apply commits without a purchase")
 check(worker.station_id==2 and worker.job_token==token and worker.job_elapsed==elapsed,label+" keeps the same job and progress")
 check(worker.art_target_id==-1 and worker.art_target==worker.pos and not worker.art_contact and worker.art_action=="idle" and worker.art_payload==payload,label+" releases the old pose without changing the cup")
 game.paused=false

func cancel_and_failure(game):
 game.editing=false;check(game.model.load_save("user://fixture-cooking.json"),"failure fixture loads");game._restore_service_runtime()
 var baseline=game._service_save_snapshot();var items=game.model.items.duplicate(true);var wallet=game.model.coins
 game._toggle_edit();game.selected_id=int(items.filter(func(i):return i.kind=="stove")[0].id);game._sell()
 game.model.coins+=37;game.model.record_decoration_credit(37)
 check(not game.model.save("user://missing-parent/save.json") and game.editing and game.model.decoration_session_active,"failed draft persistence retains draft and Cancel")
 game.model.duty_counts.chef+=1
 game._toggle_edit()
 check(game.editing and game.model.decoration_session_active and game.model.get_item(int(items[0].id)).is_empty(),"failed reconciliation leaves sold draft and Cancel intact")
 game._cancel_edit()
 check(game.model.coins==wallet+37 and game.model.items==items and game._service_save_snapshot()==baseline,"Cancel restores baseline and confirmed credit exactly once")
 game._cancel_edit();check(game.model.coins==wallet+37,"repeated Cancel cannot duplicate external credit")
 for repeat in 3:
  game._toggle_edit();game._toggle_edit()
  check(not game.editing and game.model.coins==wallet+37,"repeated unchanged Apply preserves wallet")
  game._toggle_edit();game._cancel_edit()
  check(game.model.coins==wallet+37,"repeated Cancel preserves wallet")
 game.model.coins=10000;game._toggle_edit();var old_waiters=game.model.waiters
 game._hire_staff("waiter");game._toggle_edit()
 check(not game.editing and game.model.waiters==old_waiters+1,"Apply preserves an authorized draft staff purchase")
 game.model.service_snapshot=game._service_save_snapshot()
 check(game.model.save("user://hired-after-decorate.json"),"new roster and retained work save together: "+game.model.last_error)

func crossed_worker():
 var m=load_fixture("cooking");var worker=m.service_snapshot.staff[1]
 worker.pos=Vector2(5.0,6.5);worker.path=[];worker.index=0;worker.destination=Vector2i(-100,-100)
 worker.table_face_id=-1;worker.table_face_cell=Vector2i(-1,-1)
 check(not m.save_data().is_empty(),"mid-edge worker fixture is initially valid")
 var prior=m.items.duplicate(true);var before={"customers":m.customers.duplicate(true),"service":m.service_snapshot.duplicate(true)}
 m.begin_decoration_session();var planner=Plan.new()
 var quote=planner.prepare_build(m,Plan.Action.WALL_PLACE,{"axis":"z","x":5,"z":6,"height":"full","material":"sage_panels"})
 check(not quote.ok and not planner.commit(m,quote),"interior wall refused even for paused workers")
 check(preload("res://tests/fixtures/legacy_partition.gd").install(m,"z",5,6),"legacy wall crossing a paused worker")
 var plan=checked_plan(m,prior,m.service_snapshot)
 check(plan.ok,"Apply repositions crossing worker instead of rejecting geometry: "+str(plan.get("error","")))
 if plan.ok:
  check(plan.service.staff[1].pos!=worker.pos,"only invalid worker position is rebuilt")
  check_clock_identity(before,{"customers":plan.customers,"service":plan.service},"crossed worker")

func pending_service_capacity(game):
 game.editing=false;check(game.model.load_save("user://fixture-cooking.json"),"capacity fixture loads");game._restore_service_runtime()
 game.model.coins=10000
 check(game.model.place("table_set",3,6),"capacity fixture adds a distinct free dining set")
 game.model.operating_open=true;game.model._spawn_walkers(1);game.model.operating_open=false;game._sync_service_guests()
 check(game.model.customers.size()==2,"capacity fixture has an assigned cook and a new visit")
 if game.model.customers.size()!=2:return
 var first=game.model.customers[0];var second=game.model.customers[1]
 var stove=int(game.service_guests[int(first.id)].meal_station_id);var second_table=int(second.table_id)
 game._toggle_edit()
 for pair in game.model.dining_sets.duplicate(true):
  if int(pair.table_id)!=second_table:
   game.selected_id=int(pair.table_id);game._sell()
 game._toggle_edit()
 check(not game.editing,"Apply allows absent seating without stealing another visit's seat")
 check(int(second.table_id)==second_table and int(first.table_id)==-1,"surviving dining binding wins before replacement")
 check(int(game.service_guests[int(first.id)].meal_station_id)==stove,"held visit retains its surviving cooking binding")
 check(game.model.layout_held("guests",int(first.id)) and game.model.layout_held("guests",int(second.id)),"unassigned visit waits when the only stove belongs to held work")
 var before=held_values(game)
 for tick in 80:game._tick_live_service(.1);game._animate_staff(.1)
 check(held_values(game)==before,"unassigned work does not accrue patience or fabricate departure")
 game.model.service_snapshot=game._service_save_snapshot()
 check(game.model.save("user://held-capacity.json"),"mixed assigned and unassigned hold persists")

func held_values(game)->Array:
 var hold=Hold.registry(game.model.service_snapshot);var values=[]
 var snapshot=game._service_save_snapshot()
 for row in hold.guests:
  var guest=game.model.customers.filter(func(g):return int(g.id)==int(row.id))[0]
  values.append(guest.duplicate(true));values.append(game.service_guests[int(row.id)].duplicate(true))
 for row in hold.staff:
  var worker=snapshot.staff[int(row.index)].duplicate(true)
  worker.erase("blocked_reason");values.append(worker)
 for row in hold.dishes:values.append(game.dishwashing.dishes[int(row.id)].duplicate(true))
 return values
func check_departure_obstacle(game):
 var m=game.model
 check(m.load_save("user://fixture-payment.json"),"reload the payment fixture before departure")
 game._restore_service_runtime()
 var guest=m.customers.filter(func(g):return g.phase=="paying")[0]
 for tick in 32:
  game._tick_live_service(.1);game._animate_staff(.1)
  if guest.paid and guest.phase=="leaving" and guest.elapsed>=.75:break
 check(guest.paid and guest.phase=="leaving" and guest.route_index+2<guest.route.size(),"paid customer has an indoor route")
 if guest.route_index+2>=guest.route.size():return
 var cell=Vector2i(guest.route[guest.route_index+2].floor());var prior=m.items.duplicate(true)
 m.service_snapshot=game._service_save_snapshot();m.begin_decoration_session()
 var planner=Plan.new();var quote=planner.prepare(m,"plant",-1,0,cell,[],Plan.Context.DECORATE)
 check(quote.ok and planner.commit(m,quote),"place a Plant on a future departure step")
 var plan=checked_plan(m,prior,m.service_snapshot)
 check(plan.ok,"keep the exit open around the Plant")
 if plan.ok:
  var next=plan.customers.filter(func(g):return g.id==guest.id)[0]
  check(next.paid and next.x==guest.x and next.z==guest.z and not plan.service.has("layout_hold"),"reroute in place without suspending settlement")
  check(next.route_index<next.route.size() and not next.route.slice(next.route_index).any(func(p):return Vector2i(p.floor())==cell),"remaining route avoids the Plant")
 m.cancel_decoration_session()

func run_live_case(game,name:String,kind:String):
 game.editing=false
 if name=="payment":check_departure_obstacle(game)
 check(game.model.load_save("user://fixture-"+name+".json"),name+" live fixture loads")
 game._restore_service_runtime()
 var before=game._service_save_snapshot();var guests=game.model.customers.duplicate(true)
 game._toggle_edit()
 var target=game.model.items.filter(func(item):return item.kind==kind)[0]
 game.selected_id=int(target.id);game._update_ui()
 check(not game.compact_ui.remove_button.disabled,name+" UI Sell shares allowed quote")
 game._sell()
 check(game.model.get_item(int(target.id)).is_empty(),name+" actual Sell executes")
 check(game._service_save_snapshot()==before and game.model.customers==guests,name+" actual draft leaves service exact")
 game._toggle_edit()
 check(not game.editing and not game.model.decoration_session_active,name+" actual Apply commits: "+game.model.last_error)
 var held=held_values(game)
 var revision=game.model.revision
 for attempt in 200:game._retry_layout_holds()
 check(game.model.revision==revision,name+" unchanged hold retries do no reconciliation or publish")
 for tick in 30:game._tick_live_service(.1);game._animate_staff(.1)
 check(held_values(game)==held,name+" held progress and custody freeze through live ticks")
 game.model.service_snapshot=game._service_save_snapshot()
 check(game.model.save("user://live-held-"+name+".json"),name+" live held state saves: "+game.model.last_error)
 check(game.model.load_save("user://live-held-"+name+".json"),name+" live held state reloads: "+game.model.last_error)
 game._restore_service_runtime()
 var restored=held_values(game)
 for tick in 20:game._tick_live_service(.1);game._animate_staff(.1)
 check(held_values(game)==restored,name+" reloaded held work remains frozen")

func check_paused_station(game, name:String, carrying:bool):
 var path="user://fixture-"+name+".json"
 FileAccess.open(path,FileAccess.WRITE).store_string(JSON.stringify(fixtures[name]))
 check(game.model.load_save(path),name+" restores the actual pickup")
 game._restore_service_runtime()
 var collecting=game.staff_states.filter(func(s):return s.art_action=="collecting_drink")
 check(collecting.size()==1,name+" one worker collects the drink")
 if collecting.size()!=1:return
 var worker=collecting[0];var removed=int(worker.station_id);var replacement=game.model._next_item_id
 var payload="drink" if carrying else "none"
 check(worker.art_target_id==removed and worker.art_contact==carrying and worker.art_payload==payload,name+" before Store")
 check(game.model.place("beverage",7,1),name+" second station available")
 var elapsed=worker.job_elapsed;var token=worker.job_token;var coins=game.model.coins
 game.paused=true;game._toggle_edit();game.selected_id=removed;game._store_selected();game._toggle_edit()
 check(not game.editing and game.model.stored_ids("beverage")==[removed] and game.model.coins==coins,name+" Apply keeps one paid replacement")
 check(worker.station_id==replacement and worker.job_token==token and worker.job_elapsed==elapsed,name+" reassigns without advancing the job")
 check(worker.art_target_id==-1 and not worker.art_contact and worker.art_action=="idle" and worker.art_payload==payload,name+" releases the removed station without changing the cup")
 game.paused=false

func check_register_turn():
 var m=load_fixture("payment");var prior=m.items.duplicate(true)
 var register=m.checkout_register();var cell=Vector2i(register.x,register.z)
 var guest=m.customers.filter(func(g):return g.phase=="paying")[0]
 m.begin_decoration_session();var planner=Plan.new()
 var turn=planner.prepare(m,"register",int(register.id),posmod(int(register.rot)+2,4),cell,[],Plan.Context.DECORATE)
 check(turn.ok and planner.commit(m,turn),"turn the register during payment")
 var plan=checked_plan(m,prior,m.service_snapshot)
 check(plan.ok,"payment survives the register turn")
 if not plan.ok:return
 var moved=plan.customers.filter(func(g):return g.id==guest.id)[0]
 var front=m.workface_cell(m.get_item(int(register.id)))
 check(moved.phase=="paying" and moved.checkout_cell==front and moved.heading==Vector2(cell-front),"paying guest turns toward the register on the new front")
 var cashier=m.service_snapshot.staff.find_custom(func(s):return s.role=="cashier" and s.job_guest_id==guest.id)
 check(cashier>=0,"active payment has a bound cashier")
 if cashier<0:return
 var before=m.service_snapshot.staff[cashier];var after=plan.service.staff[cashier]
 check(after.pos.is_equal_approx(m.cell_center(2*cell-front)),"turn the cashier onto the opposite face, clear of the payer")
 check(after.job_guest_id==guest.id and after.station_id==register.id and after.job_token==before.job_token and after.job_token==moved.checkout_token and after.job_elapsed==before.job_elapsed,"turn keeps the payment owner, token and work clock")

func check_apply_clearance():
 var m=Model.new()
 m.items.assign([{"id":2,"kind":"chair","x":5,"z":4,"rot":0},{"id":3,"kind":"plant","x":4,"z":4,"rot":0},{"id":4,"kind":"stove","x":1,"z":3,"rot":1}])
 m.built_walls.assign([{"axis":"x","x":2,"z":2,"id":1,"height":"full","material":"sage_panels"}])
 var host=m.OpeningGeometry.Walls.identity(m.built_walls[0])
 m.wall_attachments.assign([{"id":1,"kind":"door","wall_ids":[host],"offset":.5,"width":.7}])
 for changed in [false,true]:
  if changed:m.items.reverse();m.items[0].rot=3;m.wall_attachments.clear()
  var space=Reconcile.ApplyGeometry.new(m)
  for point in [Vector2(5.5,4.5),Vector2(5.1,4.5),Vector2(3.70,4.50),Vector2(3.69,4.5),Vector2(2.5,2.0),Vector2(2.02,2.0),Vector2(0.9,3.4)]:
   for ignored in [-1,2,3,4,-1]:
    var included=m.items.filter(func(item):return item.id!=ignored)
    var exact=m._furniture_body_error(included,[point])=="" and m._opening_body_error(m.built_walls,m.wall_attachments,[point])==""
    check(space.point_clear(point,ignored)==exact,"bounds, aperture and seat exclusion: "+str([point,ignored]))

func check_draft_staff_route_geometry():
 # Use the actual naturally generated working-state layout, including its
 # multi-cell stations, owned boundary and two-sided register.
 var m=load_fixture("payment")
 var lookup=Reconcile.ApplyGeometry.new(m)
 for z in range(-1,20):
  for x in range(-1,16):
   var cell=Vector2i(x,z)
   check(lookup.staff_route_floor(m,cell)==Reconcile._floor(m,cell),"draft route keeps west, ownership and rotated furniture walkability "+str(cell))
 for worker in m.service_snapshot.staff:
  check(Reconcile._path_valid(m,worker,lookup)==Reconcile._path_valid(m,worker),"the retained saved worker route has exactly the original verdict")
 var queue_cells=m._wall_reachable(m.built_walls,m.items,m.owned_parcels)
 var probe=m.cell_center(m.ENTRY_LANDING)+Vector2(.24,0)
 check(Reconcile._nearest_floor(m,probe,queue_cells,lookup)==Reconcile._nearest_floor(m,probe,queue_cells),"same first nearest staff cell, without changing tie order")
 var door_edges=0
 for wall in m.built_walls:
  var adjacent=m.WallGeometry.adjacent_cells(wall)
  if adjacent.size()!=2:continue
  var a=m.cell_center(adjacent[0]);var b=m.cell_center(adjacent[1])
  for ends in [[a,b],[b,a],[a+Vector2(.05,-.16),b]]:
   var expected=m.segment_blocked(ends[0],ends[1])
   check(lookup.route_segment_blocked(m,ends[0],ends[1])==expected and lookup.route_segment_blocked(m,ends[0],ends[1])==expected,"original wall/opening intersection, both directions and late position")
   door_edges+=1
 check(door_edges>0,"the route fixture actually checks signed walls and apertures")
 # Generate a new ordinary draft. Its index replaces, never revives, the
 # old transaction's results, even for a cell previously cached as clear.
 var after=Vector2i(-1,-1)
 m.begin_decoration_session()
 var quote=Plan.new()
 for z in range(1,19):
  for x in range(1,12):
   var at=Vector2i(x,z)
   if not lookup.staff_route_floor(m,at):continue
   var purchase=quote.prepare(m,"plant",-1,0,at,[],Plan.Context.DECORATE)
   if purchase.ok and quote.commit(m,purchase):
    after=at;break
  if after.x>=0:break
 check(after.x>=0,"legal actual placement invalidates the old structural query")
 if after.x>=0:
  var fresh=Reconcile.ApplyGeometry.new(m)
  check(not Reconcile._floor(m,after) and not fresh.staff_route_floor(m,after),"next Apply observes current furniture footprint")
 m.cancel_decoration_session()

func check_prepared_chair_exits():
 var m=load_fixture("table")
 var guests=m.customers.filter(func(guest):return int(guest.chair_id)>0 and int(guest.table_id)>0)
 check(not guests.is_empty(),"prepared exit check uses a live seated guest")
 if guests.is_empty():return
 var guest=guests[0];var chair=int(guest.chair_id);var table=int(guest.table_id)
 var reachable=m._wall_reachable(m.built_walls,m.items,m.owned_parcels)
 var exits=m.chair_egress_cells(chair,table)
 check(not exits.is_empty(),"ordinary lookup still finds exits for the actual table")
 check(m.chair_egress_cells(chair,table,reachable)==exits,"prepared and ordinary lookup preserve exact ordered exits")
 check(m.chair_egress_cells(chair,table,{}).is_empty(),"an empty supplied walkable map is not silently recomputed")

func warm_static_routes(cafe, label:String):
 var origin=Model.ENTRY_LANDING
 var destinations=[origin,Vector2i(-1,0),Vector2i(8,1),Vector2i(4,2),Vector2i(4,1),Vector2i(5,2)]
 for finish in destinations:
  check(cafe._static_service_path(origin,finish)==cafe.model.path_between(origin,finish),label+" keeps ordered route to "+str(finish))
 check(cafe.static_service_trees.has(origin),label+" actually warms a shared predecessor tree")

func check_route_reset_after_layout():
 var cafe=Fixture.new();root.add_child(cafe);cafe.set_process(false);cafe.illustration.set_process(false)
 cafe.model.coins=10000
 warm_static_routes(cafe,"pre-rebuild")
 cafe._rebuild_furniture()
 check(cafe.static_service_trees.is_empty() and cafe.static_service_missed_origins.is_empty(),"explicit furniture rebuild clears both route tables")
 warm_static_routes(cafe,"post-rebuild")
 cafe._toggle_edit()
 check(cafe.editing and cafe.model.place_wall("x",4,9),"route fixture changes the actual layout")
 cafe._toggle_edit()
 check(not cafe.editing,"route fixture publishes through ordinary Confirm")
 check(cafe.static_service_paths.is_empty() and cafe.static_service_trees.is_empty() and cafe.static_service_missed_origins.is_empty(),"layout publication clears all warm routes before the next query")
 warm_static_routes(cafe,"post-Confirm")
 for player in cafe.audio_players.values():player.stop();player.stream=null
 cafe.settings_controls.sfx_player.stop();cafe.settings_controls.sfx_player.stream=null
 cafe.queue_free();await process_frame;await process_frame

func ordinary_layout_contract():
 var cafe=Fixture.new();root.add_child(cafe);cafe.set_process(false);cafe.illustration.set_process(false)
 var model=cafe.model;model.coins=10000;model.service_snapshot=cafe._service_save_snapshot()
 var prior=model.items.duplicate(true);model.begin_decoration_session()
 var action=Plan.new();var quote=action.prepare_build(model,Plan.Action.WALL_REPLACE,{"key":"x:2:0","height":"half","material":"sage_panels"})
 check(quote.ok and action.commit(model,quote),"ordinary compatibility fixture confirms a one-tile wall replacement")
 var proposal=checked_plan(model,prior,model.service_snapshot)
 check(proposal.ok and proposal.data.version==15 and not proposal.service.has("layout_hold"),"ordinary wall Apply retains the original complete client contract")
 if not proposal.ok:return
 publish_for_test(model,proposal)
 # An empty hold envelope is still necessary when geometry alone requires
 # the explicit new contract: open service may retain an unplaced register.
 model.operating_open=true;prior=model.items.duplicate(true);model.begin_decoration_session()
 var register=model.items.filter(func(item):return item.kind=="register")[0]
 check(sell(model,int(register.id)),"geometry-only fixture sells its register with no active visit")
 check(model.save_data().is_empty(),"original save contract still rejects the open unplaced-register layout")
 proposal=checked_plan(model,prior,model.service_snapshot)
 check(proposal.ok and proposal.data.version==16 and proposal.service.layout_hold.guests.is_empty(),"required geometry allowance retains the explicit new envelope even without held actors")
 if not proposal.ok:return
 publish_for_test(model,proposal)
 check(model.save("user://geometry-held-no-guests.json"),"geometry allowance remains persistable")
 var loaded=Model.new();check(loaded.load_save("user://geometry-held-no-guests.json") and loaded.register_unplaced and loaded.operating_open,"explicit geometry allowance reloads without silently closing service")
 for player in cafe.audio_players.values():player.stop();player.stream=null
 cafe.settings_controls.sfx_player.stop();cafe.settings_controls.sfx_player.stream=null
 cafe.queue_free();await process_frame;await process_frame

func check_seat_approach(game):
 var m=Reconcile._copy(game.model);var guest=m.customers[0]
 m.begin_decoration_session()
 var edit=Plan.new();var quote=edit.prepare(m,"plant",-1,0,Vector2i(7,6),[],Plan.Context.DECORATE)
 check(quote.ok and edit.commit(m,quote),"apply an unrelated Plant while the guest reaches their chair")
 var plan=checked_plan(m,m._decoration_baseline.items,game._current_service_snapshot())
 check(plan.ok and plan.customers.size()==1 and not plan.service.has("layout_hold"),"keep the approaching guest active")
 if not plan.ok or plan.customers.size()!=1:return
 var after=plan.customers[0]
 check(after.id==guest.id and after.chair_id==guest.chair_id and after.x==guest.x and after.z==guest.z,"do not snap off the guest's own final seat leg")
 check(after.route==guest.route and after.route_index==guest.route_index and after.elapsed==guest.elapsed,"preserve the original approach and clock")

func run():
 if not "saveguard" in OS.get_user_data_dir():quit(2);return
 check_restored_host()
 check_apply_clearance()
 check_indexed_groups()
 var game=Fixture.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.model.first_guest_pending=false;game.model._spawn_walkers(1)
 var checked_seat=false
 for tick in 6000:
  game.model._arrival_elapsed=0.0
  if game.model.customers.any(func(g):return g.phase=="ordering"):game.model.operating_open=false
  game._tick_live_service(.1);game._animate_staff(.1)
  if not checked_seat and game.model.customers.size()==1:
   var guest=game.model.customers[0]
   if guest.phase=="arriving" and int(guest.route_index)==guest.route.size()-1 and Vector2(guest.x,guest.z).distance_to(guest.route[-1])<.5:
    checked_seat=true;check_seat_approach(game)
  for worker in game.staff_states:
   if worker.art_action=="collecting_drink":checkpoint(game,"drink_held" if worker.art_contact else "drink_ready")
   if worker.job_kind=="cook" and int(worker.job_step)==1 and float(worker.job_elapsed)>.5:checkpoint(game,"cooking")
   if worker.job_kind=="take_payment" and float(worker.job_elapsed)>.3:checkpoint(game,"payment")
   if worker.job_kind=="wash" and float(worker.job_elapsed)>1.0:checkpoint(game,"washing")
  for record in game.service_guests.values():
   if record.plate_owner=="station":checkpoint(game,"stove_output")
   if record.guest.phase=="eating":checkpoint(game,"table")
  if fixtures.size()==7:break
  if tick%250==0:await process_frame
 check(checked_seat,"exercise Apply on the final chair approach")
 check(fixtures.size()==7,"natural service supplies seven actual work phases")
 for spec in [["cooking","stove"],["stove_output","stove"],["table","table"],["washing","sink"],["payment","register"]]:
  if fixtures.has(spec[0]):
   run_case(spec[0],spec[1]);run_store_case(spec[0],spec[1]);run_live_case(game,spec[0],spec[1])
 for name in ["drink_ready","drink_held"]:
  if fixtures.has(name):check_paused_station(game,name,name=="drink_held")
 if fixtures.has("payment"):check_register_turn();check_draft_staff_route_geometry()
 if fixtures.has("table"):check_prepared_chair_exits()
 unusable_layout();crossed_worker();cancel_and_failure(game);pending_service_capacity(game);await ordinary_layout_contract()
 await check_route_reset_after_layout()
 for carrying in [false,true]:check_paused_move(game,carrying)
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 game.queue_free();await process_frame;await process_frame
 var audio_drain=await AudioDrain.wait_for_mixer_cycles(self)
 check(audio_drain.ok,"layout teardown observes two mixer cycles within 1s")
 print("AUDIO_TEARDOWN_RESULT ",JSON.stringify(audio_drain))
 print("LAYOUT_RECONCILIATION_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"fixtures":fixtures.keys(),"original_player_save_used":false,"live_Apply_connected":true}))
 quit(0 if failures.is_empty() else 1)
