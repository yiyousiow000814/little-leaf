extends SceneTree
const Fixture=preload("res://tests/fixtures/role_fixture.gd")
const Tasks=preload("res://scripts/gameplay/cafe_floor_tasks.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const EditPlan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
var game
var checks=0
var failures=[]
func _initialize():run.call_deferred()
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func advance(seconds:float):
 for tick in roundi(seconds/.05):game.advance(.05)
func finish(id:int):
 for tick in 350:
  game.advance(.1)
  if not game.floor_tasks.messes.has(id):return
func reset_fixture():
 for staff in game.staff_states:staff.node.queue_free()
 game.staff_states.clear()
 game.model.reset_new();game.model.ensure_basic_bin();game.model.operating_open=false
 game.model.customers.clear();game.service_guests.clear();game.floor_tasks=Tasks.new(game)
 game.dishwashing.dishes.clear();game.dishwashing.completed=0;game._update_people()
 for staff in game.staff_states:
  game._clear_service_job(staff);staff.path.clear();staff.index=0;staff.destination=Vector2i(-100,-100)
  staff.on_duty=true;staff.duty_pending=false
 game.worker("cleaner").pos=Vector2(4.5,5.5)
func litter(cell:Vector2i,kind="banana")->int:
 var id=game.floor_tasks.spawn(cell,kind)
 check(id>0,"synthetic litter spawns on open floor "+str(cell))
 return id
func cover(cell:Vector2i)->int:
 check(game.model.place("plant",cell.x,cell.y),"ordinary furniture placement can cover existing litter")
 return int(game.model.item_at(cell.x,cell.y).id)
func canonical(value):return JSON.parse_string(JSON.stringify(Codec.new().encode(value)))
func roundtrip(label:String):
 var before=game._service_save_snapshot();var wallet=game.model.coins
 game.model.service_snapshot=before
 var saved=game.model.save("user://floor-claim-fixture.json")
 check(saved,label+" saves: "+game.model.last_error)
 if not saved:return
 var bytes=FileAccess.get_sha256("user://floor-claim-fixture.json")
 var loaded=game.model.load_save("user://floor-claim-fixture.json")
 check(loaded,label+" loads: "+game.model.last_error)
 if not loaded:return
 game._restore_service_runtime()
 check(FileAccess.get_sha256("user://floor-claim-fixture.json")==bytes,label+" load does not rewrite synthetic save")
 check(game.model.coins==wallet,label+" wallet unchanged")
 check(canonical(game.floor_tasks.snapshot())==canonical(before.floor_tasks),label+" every mess, shape, owner and completion count survives")
 check(canonical(game._service_save_snapshot().records)==canonical(before.records),label+" every diner cleanup record and token survives")
 for i in before.staff.size():
  var old=before.staff[i];var restored=game.staff_states[i]
  check(restored.job_kind==old.job_kind and restored.job_step==old.job_step and restored.job_elapsed==old.job_elapsed,label+" active staff stage and elapsed unchanged "+str(i))
func check_released_confirm_still_pending(first:int,second:int,first_before,label:String):
 var cleaner=game.worker("cleaner")
 var index=game.staff_states.find(cleaner)
 check(index>=0,label+" retains the cleaner's stable roster slot")
 if index<0:return
 var cleared=["job_mess_id","job_guest_id","job_dish_id","job_token","station_id","table_face_id"]
 check(cleaner.job_kind=="" and int(cleaner.job_step)==0 and float(cleaner.job_elapsed)==0.0 and cleared.all(func(key):return int(cleaner.get(key,-2))==-1),label+" leaves no active janitor claim or payload")
 var invalid_route=Vector2i(-100,-100)
 check(cleaner.path.is_empty() and int(cleaner.index)==0 and cleaner.destination==invalid_route and cleaner.table_face_cell==Vector2i(-1,-1),label+" clears the stale unstarted route and contact endpoint")
 var stale_caches=["work_endpoint","validated_route_signature","work_route_key","work_route_lengths","work_wait_seconds"]
 check(not stale_caches.any(func(key):return cleaner.has(key)),label+" leaves no cached previous claim")
 check(not game.model.layout_held("staff",index) and game.model.layout_held("floor",first) and not game.model.layout_held("floor",second),label+" holds only the obstructed task, not the cleaner or second task")
 check(game.floor_tasks.messes.has(first) and game.floor_tasks.messes.has(second) and game.floor_tasks.completed==0,label+" preserves both pending floor jobs and no completion")
 if game.floor_tasks.messes.has(first):
  check(canonical(game.floor_tasks.messes[first])==first_before,label+" preserves the original pending litter identity, token, geometry and custody")
func compare_blocked_claim_apply(use_confirm:bool,started:bool):
 reset_fixture()
 var model=game.model
 var cleaner=game.worker("cleaner")
 var cell=Vector2i(4,6)
 var first=litter(cell)
 var index=game.staff_states.find(cleaner)
 check(first>0 and index>=0,"paired setup has one cleaner and first litter")
 if first<=0 or index<0:return
 game.floor_tasks.assign(cleaner,index)
 check(cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and float(cleaner.job_elapsed)==0.0,"real allocator reserves first litter before contact")
 if cleaner.job_kind!="floor" or int(cleaner.job_mess_id)!=first:return
 if started:
  # Run actual station movement/contact until partway into the sweep.
  for tick in range(250):
   game.advance(.05)
   if float(cleaner.job_elapsed)>=.25 or int(cleaner.job_step)!=0:break
 var elapsed=float(cleaner.job_elapsed)
 var initial_owner=game.floor_tasks.messes.get(first,{})
 var at_setup=cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and int(cleaner.job_step)==0 and initial_owner.get("trash_owner")=="floor"
 at_setup=at_setup and (elapsed>0.0 and elapsed<float(Tasks.STEPS[0].seconds) if started else elapsed==0.0)
 check(at_setup,"paired setup reached the intended real pre-contact or partial-sweep clock "+str([use_confirm,started,elapsed]))
 if not at_setup:return
 var first_before=canonical(initial_owner)
 var second=litter(Vector2i(2,5),"crumbs")
 if second<=0:return
 var actors=game.interaction._staff_positions()
 var wallet=model.coins
 var price=model.price_of("plant")
 var placed=false
 if use_confirm:
  game._toggle_edit()
  check(game.editing and model.decoration_session_active,"ordinary Decorate opens for the paid obstruction")
  if not game.editing:return
  var plan=EditPlan.new()
  var receipt=plan.prepare(model,"plant",-1,0,cell,actors,EditPlan.Context.DECORATE)
  placed=receipt.ok and plan.commit(model,receipt,actors)
  check(placed,"shop placement plan accepts and commits: "+str(receipt.error))
 else:
  placed=model.place("plant",cell.x,cell.y,0,actors)
  check(placed,"direct model control accepts the same paid plant: "+model.last_error)
 if not placed:
  if use_confirm:game._cancel_edit()
  return
 check(model.coins==wallet-price,"paid plant debits the ordinary list price")
 var furniture_id=int(model.item_at(cell.x,cell.y).get("id",-1))
 if use_confirm:
  game._toggle_edit()
  check(not game.editing and not model.decoration_session_active,"ordinary Confirm publishes paid obstruction: "+model.last_error)
  if game.editing:
   game._cancel_edit();return
 cleaner=game.worker("cleaner")
 var from=Vector2i(cleaner.pos.floor())
 # A held worker is deliberately rejected by the work availability helper.
 # Prove the other target's geometry/route independently of that policy.
 var first_entry=game.floor_tasks.messes.get(first,{})
 var second_entry=game.floor_tasks.messes.get(second,{})
 var blocked=not first_entry.is_empty() and game.floor_tasks.geometry.work_cells(first_entry,"sweeping").is_empty()
 var reachable=not second_entry.is_empty() and game.floor_tasks.geometry.work_cells(second_entry,"sweeping").any(func(at):return not game._static_service_path(from,at).is_empty())
 check(blocked and reachable,"same plant blocks first litter and leaves a real walking route to the other's sweep face")
 if not blocked or not reachable:return
 if use_confirm and not started:
  check_released_confirm_still_pending(first,second,first_before,"immediate Confirm")
 roundtrip("paired cleanup obstruction "+str([use_confirm,started]))
 if use_confirm and not started:
  check_released_confirm_still_pending(first,second,first_before,"Confirm save reload before ticks")
 cleaner=game.worker("cleaner")
 if started:
  game._tick_live_service(.1);game.advance(.1)
  check(cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and is_equal_approx(float(cleaner.job_elapsed),elapsed) and game.floor_tasks.completed==0,"progressed cleanup keeps owner and exact clock while blocked")
  check(cleaner.art_action not in ["sweeping","mopping"],"blocked progressed cleanup does not animate through the plant")
 else:
  for tick in range(350):
   game._tick_live_service(.1);game.advance(.1)
   if not game.floor_tasks.messes.has(second):break
  check(not game.floor_tasks.messes.has(second) and game.floor_tasks.completed==1,"untouched claim must not strand cleaner after "+("Decorate Confirm" if use_confirm else "direct placement"))
  check(game.floor_tasks.messes.has(first) and canonical(game.floor_tasks.messes[first])==first_before,"deferred litter retains original geometry, token and custody")
 if use_confirm:
  game._toggle_edit()
  check(game.editing and model.decoration_session_active,"ordinary Decorate opens to sell the obstruction")
  if not game.editing:return
  game.selected_id=furniture_id;game._sell()
  check(model.get_item(furniture_id).is_empty(),"ordinary Decorate sale removes the plant")
  if not model.get_item(furniture_id).is_empty():
   game._cancel_edit();return
  game._toggle_edit()
  check(not game.editing and not model.decoration_session_active,"ordinary Confirm publishes cleared floor")
  if game.editing:
   game._cancel_edit();return
 else:
  check(model.remove(furniture_id,false),"direct model control clears the same obstruction")
 game._retry_layout_holds()
 finish(first);finish(second);advance(1.0)
 check(game.floor_tasks.messes.is_empty() and game.floor_tasks.completed==2,"both original messes complete exactly once after unblocking")
func check_preexisting_held_sweep(first:int,index:int,elapsed:float,first_before,held_before,label:String):
 var roster_ok=index>=0 and index<game.staff_states.size()
 check(roster_ok,label+" retains the old cleaner roster index")
 if not roster_ok:return
 var worker=game.staff_states[index]
 var entry=game.floor_tasks.messes.get(first,{})
 check(worker.role=="cleaner" and worker.job_kind=="floor" and int(worker.job_mess_id)==first and int(worker.job_step)==0 and is_equal_approx(float(worker.job_elapsed),elapsed),label+" retains the old zero-progress sweep")
 check(not entry.is_empty() and entry.trash_owner=="floor" and int(entry.trash_staff_index)==-1 and int(worker.job_token)==int(entry.token) and canonical(entry)==first_before,label+" preserves the floor-owned litter, token and shape")
 check(game.model.layout_held("staff",index) and game.model.layout_held("floor",first) and canonical(game.model.service_snapshot.get("layout_hold",{}))==held_before,label+" preserves the same existing worker and floor holds")
func preserve_preexisting_held_sweep():
 reset_fixture()
 var model=game.model
 var cleaner=game.worker("cleaner")
 var index=game.staff_states.find(cleaner)
 var cell=Vector2i(4,6)
 var first=litter(cell)
 check(first>0 and index>=0,"historical hold fixture starts with an open litter spot and a cleaner")
 if first<=0 or index<0:return
 game.floor_tasks.assign(cleaner,index)
 var elapsed=float(cleaner.job_elapsed)
 var claimed=cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and int(cleaner.job_step)==0 and elapsed==0.0
 check(claimed,"historical hold fixture takes the real untouched sweep claim")
 if not claimed:return
 var first_before=canonical(game.floor_tasks.messes[first])
 var second=litter(Vector2i(2,5),"crumbs")
 if second<=0:return
 var prior_items=model.items.duplicate(true)
 var prior_service=game._service_save_snapshot()
 var placed=model.place("plant",cell.x,cell.y,0,game.interaction._staff_positions())
 check(placed and not model.decoration_session_active,"historical hold seed covers the litter outside the new Confirm-only rule: "+model.last_error)
 if not placed or model.decoration_session_active:return
 var plant_id=int(model.item_at(cell.x,cell.y).get("id",-1))
 # No-Decorate planning validates the old candidate and derives the hold
 # from real geometry and custody without changing any saved flags by hand.
 var proposal=game.LayoutReconcile.plan(model,prior_items,prior_service)
 check(proposal.ok,"production reconcile and codec create the held legacy state: "+str(proposal.get("error","")))
 if not proposal.ok:return
 var hold=proposal.service.get("layout_hold",{})
 var held_before=canonical(hold)
 var has_hold=hold.get("staff",[]).any(func(row):return int(row.index)==index) and hold.get("floor",[]).any(func(row):return int(row.id)==first)
 check(has_hold and not hold.floor.any(func(row):return int(row.id)==second),"legacy serializer admits the paired hold without holding reachable litter")
 if not has_hold:return
 check(int(proposal.data.version)==game.SaveContract.STORAGE_VERSION,"paid legacy furniture produces a supported storage-version hold, not a hand-edited save")
 game._publish_layout_plan(proposal)
 var input_path="user://preexisting-untouched-sweep-held.json"
 var saved=model.save(input_path)
 check(saved,"save exact planner-generated prior hold: "+model.last_error)
 if not saved:return
 var digest=FileAccess.get_sha256(input_path)
 var loaded=model.load_save(input_path)
 check(loaded,"load the generated prior hold unchanged: "+model.last_error)
 if not loaded:return
 game._restore_service_runtime()
 check(int(model.loaded_save_version)==game.SaveContract.STORAGE_VERSION,"old held state really loads under its supported version")
 check_preexisting_held_sweep(first,index,elapsed,first_before,held_before,"loaded prior hold")
 var landing=game.Model.ENTRY_LANDING
 var style="cream_tile" if model.floor_style_at(landing)!="cream_tile" else "sage_tile"
 game._toggle_edit()
 check(game.editing and model.decoration_session_active,"ordinary Decorate opens for unrelated floor change")
 if not game.editing:return
 var painted=model.place_floor(landing,style)
 check(painted,"valid owned floor finish changes without clearing obstruction")
 if not painted:
  game._cancel_edit();return
 game._toggle_edit()
 check(not game.editing and not model.decoration_session_active,"ordinary Confirm publishes unrelated floor change")
 if game.editing:
  game._cancel_edit();return
 check(model.floor_style_at(landing)==style and not model.get_item(plant_id).is_empty(),"floor finish changed while the paid plant remains")
 check_preexisting_held_sweep(first,index,elapsed,first_before,held_before,"unrelated confirmed edit")
 roundtrip("preexisting legacy floor hold after unrelated applied finish")
 check_preexisting_held_sweep(first,index,elapsed,first_before,held_before,"reloaded unrelated edit")
 check(FileAccess.get_sha256(input_path)==digest,"unrelated Confirm and reload leave the original synthetic hold bytes unchanged")
 game._toggle_edit()
 check(game.editing,"ordinary Decorate opens to remove the existing obstruction")
 if not game.editing:return
 game.selected_id=plant_id;game._sell()
 check(model.get_item(plant_id).is_empty(),"ordinary Decorate sells the held-litter obstruction")
 if not model.get_item(plant_id).is_empty():
  game._cancel_edit();return
 game._toggle_edit()
 check(not game.editing and not model.layout_held("staff",index) and not model.layout_held("floor",first),"ordinary Confirm releases both old hold rows when floor is clear")
 if game.editing:
  game._cancel_edit();return
 finish(first);finish(second);advance(1.0)
 check(game.floor_tasks.messes.is_empty() and game.floor_tasks.completed==2 and model.served==0 and model.total_earned==0,"both original messes finish once after thaw without a customer payment")
func run():
 root.size=Vector2i(1360,880);game=Fixture.new();root.add_child(game);await process_frame
 game.set_process(false);game.illustration.set_process(false)
 check(game.save_writes_suppressed and OS.get_environment("XDG_DATA_HOME")!="","isolated generated profile only")
 # An unreachable first mess must remain pending without monopolizing a worker.
 reset_fixture()
 var first=litter(Vector2i(4,6));var original=game.floor_tasks.messes[first].duplicate(true)
 var furniture=cover(Vector2i(4,6));var cleaner=game.worker("cleaner")
 check(not game.floor_tasks.geometry.layout_clear(original.mess_shape),"covered saved footprint is genuinely obstructed")
 check(game.floor_tasks.geometry.destination(original,cleaner,Vector2i(4,5),[])==Vector2i(-1,-1),"obstructed footprint has no cleanup destination")
 advance(.1)
 check(cleaner.job_kind=="","unreachable litter alone does not reserve the cleaner")
 var second=litter(Vector2i(2,5),"crumbs")
 finish(second)
 check(game.floor_tasks.messes.has(first) and not game.floor_tasks.messes.has(second),"later reachable litter finishes while blocked litter remains")
 check(game.floor_tasks.completed==1,"only reachable job counted once")
 check(game.floor_tasks.messes[first]==original,"deferral leaves blocked litter and saved geometry untouched")
 roundtrip("blocked pending")
 check(game.model.remove(furniture,false),"obstruction removed through ordinary model operation")
 finish(first)
 check(game.floor_tasks.messes.is_empty() and game.floor_tasks.completed==2,"previously blocked litter retries after space becomes available")
 advance(3)
 check(game.floor_tasks.completed==2,"repeated ticks never duplicate completed litter")
 # A claim made before a layout change also yields before contact starts.
 reset_fixture();first=litter(Vector2i(4,6));cleaner=game.worker("cleaner")
 game.floor_tasks.assign(cleaner,game.staff_states.find(cleaner))
 check(cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and cleaner.job_elapsed==0,"reachable initial claim acquired before contact")
 furniture=cover(Vector2i(4,6));second=litter(Vector2i(2,5),"crumbs")
 roundtrip("blocked pre-contact claim")
 cleaner=game.worker("cleaner");advance(.05)
 check(cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==second,"restored blocked claim releases and selects reachable litter")
 finish(second)
 check(game.floor_tasks.messes.has(first) and not game.floor_tasks.messes.has(second),"reassigned cleaner actually completes reachable litter")
 # An active gesture retains its exact elapsed time and original owner.
 reset_fixture();first=litter(Vector2i(4,6));cleaner=game.worker("cleaner")
 game.floor_tasks.assign(cleaner,game.staff_states.find(cleaner));cleaner.job_elapsed=.35
 furniture=cover(Vector2i(4,6));second=litter(Vector2i(2,5),"crumbs")
 roundtrip("partial sweep")
 cleaner=game.worker("cleaner");advance(.1)
 check(cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and cleaner.job_elapsed==.35,"partial sweeping is never discarded or reassigned")
 # Compatibility saves can own trash before their elapsed sweep has ended.
 # Obstruction must preserve that exact stage, clock and hand through reload.
 reset_fixture();first=litter(Vector2i(4,6));cleaner=game.worker("cleaner")
 var held_index=game.staff_states.find(cleaner)
 game.floor_tasks.assign(cleaner,held_index)
 game.floor_tasks.contact(cleaner,held_index,"sweeping",game.floor_tasks.target(cleaner),1.0);cleaner.job_elapsed=.35
 furniture=cover(Vector2i(4,6));roundtrip("held partial sweep")
 cleaner=game.worker("cleaner");advance(.1)
 check(cleaner.job_kind=="floor" and int(cleaner.job_mess_id)==first and cleaner.job_step==0 and cleaner.job_elapsed==.35,"held partial sweep keeps its saved stage and exact clock")
 check(game.floor_tasks.messes[first].trash_owner=="staff" and game.floor_tasks.messes[first].trash_staff_index==held_index,"held partial sweep retains exact trash ownership")
 check(cleaner.art_action not in ["sweeping","mopping"],"inaccessible held partial sweep never draws a through-obstacle cleaning gesture")
 # Held litter/disposal must keep the worker until ownership reaches the bin.
 reset_fixture();first=litter(Vector2i(4,6));cleaner=game.worker("cleaner")
 var index=game.staff_states.find(cleaner)
 game.floor_tasks.assign(cleaner,index)
 game.floor_tasks.contact(cleaner,index,"sweeping",game.floor_tasks.target(cleaner),1.0)
 game.floor_tasks.complete_step(cleaner,index)
 furniture=cover(Vector2i(4,6));second=litter(Vector2i(2,5),"crumbs")
 roundtrip("held litter")
 cleaner=game.worker("cleaner");advance(.05)
 check(int(cleaner.job_mess_id)==first and cleaner.job_step==2 and game.floor_tasks.messes[first].trash_owner=="staff","covered original footprint never releases carried litter or disposal")
 finish(second)
 check(game.floor_tasks.messes.is_empty() and game.floor_tasks.completed==2,"held litter and following reachable litter each dispose exactly once")
 # Multiple cleaners cannot claim the same reachable entry after deferral.
 reset_fixture();first=litter(Vector2i(4,6));furniture=cover(Vector2i(4,6));second=litter(Vector2i(2,5),"crumbs")
 game.model.cleaners=2;game.model.duty_targets.cleaner=2;game.model.duty_counts.cleaner=2;game._update_people()
 var assigned=[]
 for worker in game.staff_states:
  if worker.role!="cleaner":continue
  game.floor_tasks.assign(worker,game.staff_states.find(worker))
  if worker.job_kind=="floor":assigned.append(int(worker.job_mess_id))
 check(assigned==[second],"two cleaners claim reachable litter exactly once and leave blocked litter pending")
 roundtrip("multiple cleaners")
 # Old diner-owned floor work must not monopolize the same cleaner either.
 for preclaimed in [false,true]:
  reset_fixture()
  var record=game.setup_dirty(true)
  record.dishes_collected=true;record.plate_owner="clean";record.plate_staff_index=-1;record.plate_target_id=-1
  record.table_wiped=true;record.drink_owner="cleared";record.dish_sink_id=-1
  cleaner=game.worker("cleaner")
  var shape=game.floor_tasks.geometry.ensure(record).duplicate(true)
  var guest_id=int(record.guest.id);var token=int(record.token)
  if preclaimed:
   game._assign_service_job(cleaner,game.staff_states.find(cleaner))
   check(cleaner.job_kind=="cleanup" and cleaner.job_step==3,"legacy floor claim acquired before obstruction")
  furniture=cover(record.floor_cell);second=litter(Vector2i(2,5),"crumbs")
  roundtrip("legacy blocked "+str(preclaimed))
  record=game.service_guests[guest_id];cleaner=game.worker("cleaner")
  finish(second)
  check(not game.floor_tasks.messes.has(second),"legacy blocked floor permits other reachable litter "+str(preclaimed))
  check(record.mess_shape==shape and int(record.token)==token and record.trash_owner=="floor" and not record.floor_cleaned,"legacy deferral preserves original physical work "+str(preclaimed))
  check(game.model.remove(furniture,false),"legacy obstruction removed")
  for tick in 350:
   game.advance(.1)
   if record.floor_cleaned:break
  check(record.floor_cleaned and record.trash_owner=="disposed" and record.spill_cleaned,"legacy floor retries and finishes after obstruction removal "+str(preclaimed))
 for use_confirm in [false,true]:
  for started in [false,true]:
   compare_blocked_claim_apply(use_confirm,started)
 preserve_preexisting_held_sweep()
 var report={"checks":checks,"failures":failures,"test":"blocked floor claims, real routing and staff simulation, generated save roundtrips","player_save_used":false}
 print("FLOOR_CLAIM_RETRY_RESULT ",JSON.stringify(report));quit(0 if failures.is_empty() else 1)
