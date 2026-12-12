extends "res://tests/service/test_fresh_service.gd"
## Opt-in Windows/headless diagnostic in a disposable project staged with tests.
## --script res://tests/service/service_clock_replay.gd -- --fresh-review --visual-qa --skip-intro --skip-tutorial
## Quanta are 1/60 s. The main controller and illustration receive the actual
## frame delta, unlike the fixed-step presentation control in the parent suite.

const REPLAY_SEED=540
const SAVE="user://service-replay.json"

func state_row(game,record:Dictionary)->Array:
 var state=menu_trace(game,record)
 var guest=record.guest
 state.append([int(guest.id),guest.paid,guest.x,guest.z,game.model.operating_open,record.recipes])
 for staff in game.staff_states:
  state.append([staff.role,staff.pos.x,staff.pos.y,staff.destination.x,staff.destination.y,staff.blocked_reason])
 return state

func replay(cadence:int,presentation:int=-1)->Dictionary:
 # Preserve the original coupled replay and its 60 Hz receipt format.
 var separate=presentation>=0
 var frequency=120 if separate else 60
 var visual_rng=RandomNumberGenerator.new()
 visual_rng.seed=REPLAY_SEED
 var visual_time=0
 var visual_step=visual_rng.randi_range(1,8) if presentation==0 else int(120.0/maxi(1,presentation))
 var draws=0
 var contacts=[]
 var rng=RandomNumberGenerator.new()
 rng.seed=REPLAY_SEED
 var payments=[]
 var game=Main.new()
 menu_fixture(game,payments)
 install_workstations(game)
 var menu={"meal":{"id":"qa_meal","prep_seconds":2.5},"drink":{"id":"qa_tea","prep_seconds":2.0}}
 check(game.service_menu.configure(menu),"configure recipe pair")
 game.model._spawn_customer()
 game._sync_service_guests()
 var id=int(game.model.customers[0].id)
 var initial=[id,game.model.coins,game.model.items,menu,str(rng.state),state_row(game,game.service_guests[id])]
 var receipt={"hz":cadence,"seed":REPLAY_SEED,"initial":JSON.stringify(initial,"",true,true).sha256_text(),
  "commands":[],"steps":[],"events":[],"payment_tick":-1,"payments":payments,"phases":[]}
 var ticks=0
 var first_record=game.service_guests[id]
 var phase=first_record.guest.phase
 var previous=[phase,first_record.plate_owner,first_record.drink_owner]
 receipt.phases.append([0,phase])
 receipt.events.append([0,previous])
 var custody=[]
 var ticket=[]
 var token=int(game.service_guests[id].token)
 while ticks<200*frequency and game.service_guests.has(id):
  var step=rng.randi_range(1,int(frequency/15.0)) if cadence==0 else int(float(frequency)/cadence)
  if separate and receipt.commands.size()<3:
   step=mini(step,[9000,9600,10200][receipt.commands.size()]-ticks)
  var delta=step/float(frequency)
  # Replay only the first real walk-in. Leave service, contacts, checkout and
  # wage clocks entirely under the production controller.
  game.model._arrival_elapsed=0.0
  game._process(delta)
  ticks+=step
  if separate:
   while visual_time+visual_step<=ticks:
    game.illustration._process(visual_step/120.0)
    visual_time+=visual_step
    draws+=1
    for staff in game.staff_states:
     if staff.art_contact and staff.art_action in ["collecting_plate","collecting_drink"] and staff.art_action not in contacts:
      contacts.append(staff.art_action)
    if presentation==0:visual_step=visual_rng.randi_range(1,8)
  else:
   game.illustration._process(delta)
  if not game.service_guests.has(id):break
  var record=game.service_guests[id]
  var guest=record.guest
  if int(record.token)!=token or record.recipes!=menu:
   check(false,"guest token or order changed at "+str(ticks));break
  if separate or cadence==0:
   if ticks>=75*frequency and receipt.commands.is_empty():
    game._toggle_business()
    check(not game.model.operating_open and guest.phase=="cooking","close during an admitted meal")
    receipt.commands.append([ticks,"close"])
   elif ticks>=80*frequency and receipt.commands.size()==1:
    var before=state_row(game,record)
    game.paused=true
    game._process(.5);game.illustration._process(.5)
    game.paused=false
    check(before==state_row(game,record),"pause freezes wages, clocks and custody")
    game.model.service_snapshot=game._service_save_snapshot()
    if not game.model.save(SAVE) or not game.model.load_save(SAVE):
     check(false,"reopen closed cafe: "+game.model.last_error);break
    game._restore_service_runtime()
    record=game.service_guests[id];guest=record.guest
    check(before==state_row(game,record),"reopen retains the interrupted order")
    receipt.commands.append([ticks,"pause, save and reload"])
   elif ticks>=85*frequency and receipt.commands.size()==2:
    game._toggle_business()
    check(game.model.operating_open,"reopen cafe")
    receipt.commands.append([ticks,"open"])
  if guest.phase!=phase:
   phase=guest.phase
   receipt.phases.append([ticks,phase])
   if phase=="paying":ticket=[int(guest.checkout_ticket),int(guest.checkout_register_id),int(guest.checkout_token)]
  var owners=[record.plate_owner,record.drink_owner]
  if custody.is_empty() or owners!=custody[-1]:
   custody.append(owners)
   if custody.size() in [3,6]:
    var index=int(record.plate_staff_index if custody.size()==3 else record.drink_staff_index)
    var action="collecting_plate" if custody.size()==3 else "collecting_drink"
    check(index>=0 and index<game.staff_states.size() and game.staff_states[index].art_action==action and game.staff_states[index].art_contact,"custody starts on the animation "+action+" contact")
  var event=[phase,record.plate_owner,record.drink_owner]
  for staff in game.staff_states:
   if int(staff.job_guest_id)==id:event.append([staff.role,staff.job_kind,int(staff.job_step),staff.art_action])
  if previous!=event:
   receipt.events.append([ticks,event]);previous=event
  receipt.steps.append(JSON.stringify([ticks,step,str(rng.state),state_row(game,record)],"",true,true).sha256_text())
  if game.model.served>0:
   receipt.payment_tick=ticks
   if not ticket.is_empty():check(not game.model.commit_checkout_payment(id,ticket[0],ticket[1],ticket[2]),"settled token cannot pay again")
   break
 check(custody.slice(0,7)==[["kitchen","beverage"],["station","beverage"],["staff","beverage"],["table","beverage"],["table","station"],["table","staff"],["table","table"]],"one pickup and table handoff per recipe")
 check(receipt.payment_tick>0 and not ticket.is_empty() and payments==[[id,game.model.MEAL_PAYMENT]],"one cashier signal per diner")
 check(game.model.total_earned==game.model.MEAL_PAYMENT and game.model.coins==initial[1]+game.model.total_earned-game.model.total_wages_paid and game.model.wages_due==0,"cash and payroll reconcile")
 if cadence==0:check(receipt.commands.size()==3,"every scheduled command executed")
 if separate:
  receipt.presentation_updates=draws
  receipt.presentation_contacts=contacts
 receipt.digest=JSON.stringify(receipt.steps).sha256_text()
 receipt.rng_end=str(rng.state)
 await release_game(game)
 return receipt

func run():
 var args=OS.get_cmdline_user_args()
 var profile=OS.get_environment("XDG_DATA_HOME")
 if profile=="" or not OS.get_user_data_dir().begins_with(profile+"/") or not args.has("--fresh-review") or not args.has("--visual-qa") or not args.has("--skip-intro") or not args.has("--skip-tutorial"):
  printerr("Requires a disposable profile and review-only launch flags");quit(2);return
 root.size=Vector2i(1360,880)
 var slow=await replay(30)
 var fast=await replay(60)
 var mixed=await replay(0)
 var repeat=await replay(0)
 var first=-1
 for i in mini(mixed.steps.size(),repeat.steps.size()):
  if mixed.steps[i]!=repeat.steps[i]:first=i;break
 if first<0 and mixed.steps.size()!=repeat.steps.size():first=mini(mixed.steps.size(),repeat.steps.size())
 check(first<0 and mixed==repeat,"seeded variable-step replay first divergent frame "+str(first))
 check(slow.initial==fast.initial and fast.initial==mixed.initial,"equivalent initial states")
 var divergence=[]
 for i in mini(slow.events.size(),fast.events.size()):
  if slow.events[i]!=fast.events[i]:
   divergence=[slow.events[i],fast.events[i]];break
 for receipt in [slow,fast,mixed]:
  receipt.frames=receipt.steps.size();receipt.erase("steps")
  print("SERVICE_CLOCK ",JSON.stringify(receipt))
 var spread=abs(slow.payment_tick-fast.payment_tick)
 print("SERVICE_REPLAY_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"first_event_difference":divergence,"payment_spread_ticks":spread,"equal_payment_time":spread==0,"first_replay_difference":first}))
 quit(0 if failures.is_empty() else 1)
