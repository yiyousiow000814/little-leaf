extends RefCounted
# One bounded replay of a single-customer shift. No global RNG changes,
# frame timing, rendering, filesystem paths or instance IDs in the digest.
const Model=preload("res://scripts/core/cafe_model.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const KIND="fixture_double_stove"
const SPEC={"kind":KIND,"name":"Wide range","price":221,"workstation":"stove","footprint":Vector2i(2,1)}
const PATH="user://wide-shift.json"
const SEED=540
const DT=0.1

class Shift extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true;fresh_start=true
  MinimalStart.apply(model)
  model.catalog.append(SPEC.duplicate())

# Reintroduce the historical anchor-only collision rule in the test model.
# The real edit planner copies the same script into each transaction shadow.
class AnchorOnly extends "res://scripts/core/cafe_model.gd":
 func furniture_bounds(item:Dictionary)->Rect2i:
  return Rect2i(int(item.x),int(item.z),1,1)

static func checkpoint(trace:Array,m,command:String,step:int=0,detail:Array=[]):
 # Persisted ownership, receipts and economy. Transient collision indexes
 # are deliberately excluded so the fault surfaces at the offending command.
 var state=[m.items,m.storage,m.coins,m._next_item_id,m.served,m.total_earned,m.total_wages_paid,m.decoration_purchases,m._next_customer_id,m.payroll_elapsed,m.payroll_accrued,m.wages_due,step,detail]
 trace.append({"command":command,"tick":step,"inputs":detail.duplicate(true),"hash":JSON.stringify(state,"",true,true).sha256_text()})

static func first_difference(a:Array,b:Array)->int:
 for index in mini(a.size(),b.size()):
  if a[index]!=b[index]:return index
 return -1 if a.size()==b.size() else mini(a.size(),b.size())

static func purchase(suite,m,trace:Array,turn:int,fault:bool):
 var rng=RandomNumberGenerator.new()
 rng.seed=SEED
 var base=Vector2i(7,1) if turn==0 else Vector2i(6,6)
 var second=base+[Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP][turn]
 var id=m._next_item_id
 var wallet=m.coins
 m.begin_decoration_session()
 checkpoint(trace,m,"begin",0,[SEED,str(rng.state),SPEC])
 suite.check(suite.store(m,1),"pack original stove")
 checkpoint(trace,m,"store stove 1")
 var plan=Plan.new()
 var buy=plan.prepare(m,KIND,-1,turn,base,[],Plan.Context.DECORATE)
 suite.check(buy.ok and plan.commit(m,buy) and not plan.commit(m,buy),"purchase once")
 suite.check(m.coins==wallet-SPEC.price and m.get_item(id).kind==KIND,"single price and identity")
 checkpoint(trace,m,"buy wide stove",0,[base,turn])
 var kind=["plant","lamp"][rng.randi_range(0,1)]
 var collision=plan.prepare(m,kind,-1,0,second,[],Plan.Context.DECORATE)
 var committed=plan.commit(m,collision)
 suite.check(committed==fault and collision.physical_ok==fault,"second tile overlap control turn "+str(turn))
 checkpoint(trace,m,"buy "+kind+" on second tile",0,[second,str(rng.state),committed])
 if not fault:
  suite.check(m.coins==wallet-SPEC.price and m.item_at(second.x,second.y).id==id and m._next_item_id==id+1,"refusal preserves wallet, identity and ID sequence")
 m.finish_decoration_session()

static func shift(suite)->Array:
 var game=Shift.new()
 suite.root.add_child(game)
 game.set_process(false);game.illustration.set_process(false)
 # This synchronous replay observes meal_completed directly. Leave cash
 # playback to test_feedback_sfx so no audio callback outlives this fixture.
 game.settings_controls.sfx_enabled=false
 var trace=[]
 play(suite,game,trace)
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in suite.get_processed_tweens():tween.kill()
 game.queue_free();await suite.process_frame;await suite.process_frame
 return trace

# Interrupt the real save path after service. The last durable state still
# owns the paid station in Storage. Failure must not make a sale durable or
# compensate it twice on retry. Only use the disposable suite's own slot.
static func failed_sale_write(suite,sold,stove_id:int,balance:int):
 var before=FileAccess.get_sha256(PATH)
 var temp=PATH+".tmp"
 var blocked=DirAccess.make_dir_absolute(temp)
 suite.check(blocked==OK,"create blocked staging path for the synthetic shift")
 if blocked!=OK:return
 var wrote=sold.save(PATH)
 var failure=sold.last_error
 var removed=DirAccess.remove_absolute(temp)
 suite.check(removed==OK,"remove only the empty staging directory created by this replay")
 suite.check(not wrote and failure=="Could not write the reconstructed save","staging failure reaches the caller")
 suite.check(before!="" and FileAccess.get_sha256(PATH)==before,"failed sale write preserves committed bytes")
 var prior=Model.new()
 prior.catalog.append(SPEC.duplicate())
 var loaded=prior.load_save(PATH)
 suite.check(loaded and prior.stored_ids(KIND)==[stove_id] and prior.coins==balance,"restart after write failure recovers the packed item without a refund")
 suite.check(prior.served==1 and prior.total_earned==prior.MEAL_PAYMENT and prior._next_item_id==stove_id+1,"recovery retains single settlement and next ID")
 suite.check(sold.coins==balance+110 and sold.get_item(stove_id).is_empty(),"failed persistence leaves one pending sale in memory")

static func play(suite,game,trace:Array):
 var m=game.model
 var wallet=m.coins
 var stove_id=m._next_item_id
 purchase(suite,m,trace,0,false)
 var station=m.get_item(stove_id)
 suite.check(m.usable_stoves()==1 and m.workface_cell(station)==Vector2i(7,2),"only purchased workstation supplies a connected front")
 suite.check(m.set_operating_open(true),"open service before spawning the replay diner")
 m._spawn_customer()
 suite.check(m.customers.size()==1,"one generated diner")
 if m.customers.size()!=1:return
 var id=int(m.customers[0].id)
 var payments=[]
 m.meal_completed.connect(func(guest,amount):payments.append([guest,amount]))
 var step=0
 var events=[]
 var token=-1
 for frame in 2000:
  step+=1
  # Suppress additional walk-ins without advancing a second customer clock.
  m._arrival_elapsed=0.0
  game._tick_live_service(DT);game._animate_staff(DT);game.animation_time+=DT
  var record=game.service_guests.get(id,{})
  if not record.is_empty():
   if token<0:token=int(record.token)
   if events.is_empty():
    for worker in game.staff_states:
     if worker.job_kind=="cook" and worker.job_step==1 and worker.job_elapsed>0:
      suite.check(worker.station_id==stove_id and worker.destination==Vector2i(7,2) and game._service_station("stove",worker.destination,-1).is_empty(),"cook holds exclusive front on purchased station")
      events.append("cook")
      checkpoint(trace,m,"cook",step,[id,token,worker.station_id,worker.destination])
   if record.plate_owner=="station" and record.meal_ready and "station" not in events:
    suite.check(record.plate_target_id==stove_id,"plate belongs to purchased station")
    m.service_snapshot=game._service_save_snapshot()
    var resumed=m.save(PATH) and m.load_save(PATH)
    suite.check(resumed,"ready plate reopens on wide station: "+m.last_error)
    if not resumed:return
    game._restore_service_runtime()
    record=game.service_guests[id]
    suite.check(record.token==token and record.plate_target_id==stove_id and record.plate_owner=="station","ready plate survives restart")
    events.append("station")
    checkpoint(trace,m,"reopen ready",step,[id,token,record.plate_target_id])
   if record.plate_owner in ["staff","table"] and record.plate_owner not in events:
    events.append(record.plate_owner)
    suite.check(record.token==token,"custody retains service token")
    checkpoint(trace,m,record.plate_owner,step,[id,token,record.plate_target_id,record.plate_staff_index])
  if m.served==1 and "paid" not in events:
   events.append("paid");checkpoint(trace,m,"settle",step,payments)
  if m.served==1 and m.customers.is_empty():break
 suite.check(events==["cook","station","staff","table","paid"],"ordered stove-to-table-to-payment chain "+str(events))
 suite.check(m.customers.is_empty() and payments==[[id,m.MEAL_PAYMENT]] and m.total_earned==m.MEAL_PAYMENT,"diner leaves after one payment")
 var balance=wallet-SPEC.price+m.MEAL_PAYMENT-m.total_wages_paid
 suite.check(m.coins==balance,"single purchase and settlement net of wages")
 m.begin_decoration_session()
 suite.check(suite.store(m,stove_id) and suite.place(m,1,Vector2i(8,1)),"restore original stove and pack purchased one")
 m.finish_decoration_session()
 m.service_snapshot=game._service_save_snapshot()
 checkpoint(trace,m,"store after service",step)
 var reopened=Model.new()
 reopened.catalog.append(SPEC.duplicate())
 reopened.catalog[-1].price=999
 var loaded=m.save(PATH) and reopened.load_save(PATH)
 suite.check(loaded,"reopen packed stock under changed price: "+m.last_error+" "+reopened.last_error)
 if not loaded:return
 suite.check(reopened.stored_ids(KIND)==[stove_id] and reopened.coins==balance,"stored identity and net balance")
 reopened.begin_decoration_session()
 suite.check(suite.place(reopened,stove_id,Vector2i(6,6),1) and reopened.item_at(6,7).id==stove_id,"unpack rotated without purchase")
 var plan=Plan.new()
 var stale=plan.prepare_sell(reopened,stove_id,Plan.Context.DECORATE)
 reopened.catalog[-1].price=1001
 suite.check(stale.ok and not plan.commit(reopened,stale),"catalog change invalidates the outstanding sale preview")
 suite.check(reopened.coins==balance and reopened.get_item(stove_id).get("paid_cost")==SPEC.price,"stale preview preserves original paid basis")
 var sale=plan.prepare_sell(reopened,stove_id,Plan.Context.DECORATE)
 suite.check(sale.refund==110 and plan.commit(reopened,sale) and not plan.commit(reopened,sale),"resell once at half original paid cost")
 reopened.finish_decoration_session()
 checkpoint(trace,reopened,"sell",step)
 failed_sale_write(suite,reopened,stove_id,balance)
 var final=Model.new()
 suite.check(reopened.save(PATH) and final.load_save(PATH),"reopen after removing the sold definition")
 suite.check(final.coins==balance+110 and final.total_earned==m.MEAL_PAYMENT and final.served==1 and final._next_item_id==stove_id+1 and final.stored_ids(KIND).is_empty() and final.get_item(stove_id).is_empty(),"no duplicate payment, resale, stock or ID reuse")
 checkpoint(trace,final,"reopen sold",step)

static func run(suite):
 var controls=[]
 for turn in 4:
  var traces=[]
  for fault in [false,false,true]:
   var m=AnchorOnly.new() if fault else Model.new()
   suite.Start.apply(m)
   m.catalog.append(SPEC.duplicate())
   var trace=[]
   purchase(suite,m,trace,turn,fault)
   traces.append(trace)
  var mismatch=first_difference(traces[0],traces[2])
  suite.check(first_difference(traces[0],traces[1])==-1 and mismatch==3,"first divergent command must be the secondary-cell purchase at turn "+str(turn))
  controls.append({"turn":turn,"index":mismatch,"control":traces[0][3],"fault":traces[2][3]})
 var first=await shift(suite)
 var second=await shift(suite)
 suite.check(first_difference(first,second)==-1 and first.size()==12,"identical event order and canonical checkpoint hashes through settlement and resale")
 print("STORAGE_REPLAY ",JSON.stringify({"seed":SEED,"dt":DT,"overlap":controls,"shift":first,"repeat_first_difference":first_difference(first,second)}))
