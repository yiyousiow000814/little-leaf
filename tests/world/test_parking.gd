extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Parking=preload("res://scripts/world/cafe_parking.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
var failures=[]
var checks=0
var phases={}
func _initialize():call_deferred("run")
func check(value:bool,label:String):
 checks+=1
 if not value:failures.append(label);push_error(label)
func encoded(value):return Codec.new().encode(value)
func same(a,b)->bool:
 if (a is int or a is float) and (b is int or b is float):return absf(float(a)-float(b))<1e-8
 if a is Dictionary and b is Dictionary:
  if a.size()!=b.size():return false
  for key in a:
   if not b.has(key) or not same(a[key],b[key]):return false
  return true
 if a is Array and b is Array:
  if a.size()!=b.size():return false
  for i in range(a.size()):
   if not same(a[i],b[i]):return false
  return true
 return a==b
func owned():
 var m=Model.new();m.coins=Parking.PRICE+8000;m.begin_decoration_session();check(m.buy_parking(),"buy fixed parking");m.finish_decoration_session();return m
func step(m,seconds:float):
 for frame in range(ceili(seconds/.1)):
  m._arrival_elapsed=0.0;m._tick_step(.1)
  for visit in m.parking_visits:phases[visit.phase]=true
func parking_step(m,seconds:float):
 for frame in range(ceili(seconds/.1)):
  Parking.advance(m,.1);m.OutsideQueue.advance(m,.1)
  for visit in m.parking_visits:phases[visit.phase]=true
func drive_until(m,phase:String):
 for frame in 650:
  if m.parking_visits[0].phase==phase:return
  parking_step(m,.1)
 check(false,"driver did not reach "+phase+" in 65s")
func snapshot(m):
 var state={}
 for key in ["parking_visits","parking_owned","parking_paid_cost","customers","outside_queue","coins","items","dining_sets","built_walls","wall_attachments","register_unplaced","floor_finishes","floor_style","owned_parcels","expanded","width","depth","cooks","waiters","cleaners","cashiers","included_bin_pending","included_checkout_pending","operating_open","duty_targets","duty_counts","served","total_earned","total_cleaned","payroll_elapsed","payroll_accrued","wages_due","total_wages_paid","_next_customer_id","_next_item_id","_next_wall_id","_next_attachment_id","next_checkout_ticket","_arrival_elapsed","_walking_customer_id","service_snapshot"]:state[key]=m.get(key)
 return encoded(state)
func roundtrip(m,label:String,expected=null):
 var path="user://parking-"+label+".json"
 check(m.save(path),label+" save: "+m.last_error)
 if not FileAccess.file_exists(path):return null
 var hash=FileAccess.get_sha256(path);var copy=Model.new();check(copy.load_save(path),label+" load: "+copy.last_error)
 check(same(snapshot(m) if expected==null else expected,snapshot(copy)),label+" exact committed snapshot preserved")
 check(FileAccess.get_sha256(path)==hash,label+" source bytes unchanged")
 return copy
func invalid(m,raw:Dictionary,label:String):
 var path="user://parking-invalid-"+label+".json";var f=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(raw));f.close()
 var before=snapshot(m);var hash=FileAccess.get_sha256(path)
 check(not m.load_save(path),label+" rejected")
 check(same(before,snapshot(m)),label+" rejected atomically")
 check(hash==FileAccess.get_sha256(path),label+" rejected bytes unchanged")
func run():
 check(OS.get_environment("XDG_DATA_HOME")!="" and OS.get_user_data_dir().begins_with(OS.get_environment("XDG_DATA_HOME")),"disposable generated save profile")
 var m=Model.new();var wallet=m.coins
 check(not m.parking_owned and m.parking_visits.is_empty(),"new parking unowned/empty")
 check(not m.buy_parking() and m.coins==wallet,"purchase requires Decorate")
 var session_baseline=snapshot(m)
 m.begin_decoration_session();check(not m.buy_parking() and m.coins==wallet,"insufficient funds atomic")
 var price=m.parking_price();check(price==50000,"approved new parking price")
 m.coins=price-1;check(not m.buy_parking() and m.coins==price-1 and not m.parking_owned and m.parking_paid_cost==0,"below purchase price rejects without charge or ownership")
 m.coins=price;check(m.buy_parking() and m.coins==0 and m.parking_paid_cost==price,"exact purchase price charges once")
 check(not m.buy_parking() and m.coins==0,"repeat purchase cannot charge")
 var interrupted=roundtrip(m,"session-owned",session_baseline)
 check(not interrupted.parking_owned and interrupted.coins==wallet,"interrupted parking purchase reloads baseline ownership and wallet")
 check(m.parking_refund()==price,"saving retains same-session receipt")
 check(m.sell_parking() and m.coins==price,"same-session sale full refund")
 check(not m.sell_parking() and m.coins==price,"repeat sale cannot mint money")
 m.coins=price*2
 check(m.buy_parking(),"repurchase after cancellation");m.finish_decoration_session();var owned_baseline=snapshot(m);m.begin_decoration_session()
 check(m.parking_refund()==int(price/2) and m.sell_parking() and m.coins==price+int(price/2),"Done ends full refund")
 check(m.buy_parking(),"buy before load");roundtrip(m,"owned",owned_baseline)
 m.finish_decoration_session();var loaded=roundtrip(m,"owned-applied")
 check(loaded.parking_owned and loaded.coins==m.coins,"Apply persists purchased parking and exact wallet")
 loaded.begin_decoration_session();check(loaded.parking_refund()==int(price/2),"load ends full refund entitlement")
 # A purchased historical lot keeps its paid basis and is never charged again.
 var historical=Model.new();historical.coins=777;historical.parking_owned=true;historical.parking_paid_cost=2000
 var old_owned=roundtrip(historical,"historical-owned")
 old_owned.begin_decoration_session();check(old_owned.parking_owned and old_owned.parking_paid_cost==2000 and old_owned.coins==777,"historical ownership and wallet load without repricing")
 check(not old_owned.buy_parking() and old_owned.coins==777,"historical owned parking cannot incur new purchase charge")
 check(old_owned.parking_refund()==1000 and old_owned.sell_parking() and old_owned.coins==1777,"historical sale refunds half original 2000 basis")
 # Old saves migrate without retroactive ownership, charge, or rewrite.
 var legacy=Model.new();check(legacy.save("user://parking-legacy-source.json"),"legacy source")
 var raw=JSON.parse_string(FileAccess.get_file_as_string("user://parking-legacy-source.json"));raw.erase("parking")
 var f=FileAccess.open("user://parking-legacy.json",FileAccess.WRITE);f.store_string(JSON.stringify(raw));f.close()
 var old_hash=FileAccess.get_sha256("user://parking-legacy.json")
 check(m.load_save("user://parking-legacy.json") and not m.parking_owned and m.parking_visits.is_empty() and m.coins==Model.INITIAL_COINS,"missing parking migrates empty, wallet preserved")
 check(old_hash==FileAccess.get_sha256("user://parking-legacy.json"),"migration never rewrites source")
 # Real lifecycle starts in car, then one driver, one dining identity, return/car exit.
 m=owned();check(Parking.reserve(m),"reserve a real bay and ID")
 var id=int(m.parking_visits[0].id);check(m.customers.is_empty() and m.outside_queue.is_empty() and Parking.visual_walkers(m).is_empty(),"car arrival owns no table/service or visible pedestrian")
 m.begin_decoration_session();wallet=m.coins;check(not m.sell_parking() and m.coins==wallet,"reserved bay blocks sale");m.finish_decoration_session()
 roundtrip(m,"car-arriving")
 drive_until(m,"walking_in");check(m.parking_visits[0].phase=="walking_in","driver appears only after car parks")
 check(Parking.visual_walkers(m).size()==1 and Parking.visual_walkers(m)[0].id==id,"driver keeps one guest ID")
 roundtrip(m,"walking-in")
 for frame in range(500):
  parking_step(m,.1)
  if not m.customers.is_empty():break
 check(m.customers.size()==1 and m.customers[0].id==id and m.customers[0].parking_visit,"normal admission transfers original driver")
 check(m.parking_visits[0].phase=="dining" and Parking.visual_walkers(m).is_empty(),"admitted driver drawn once")
 check(Vector2(m.customers[0].x,m.customers[0].z)==Parking.HANDOFF,"pavement handoff keeps exact position")
 roundtrip(m,"dining-arrival")
 for frame in range(4000):
  step(m,.1)
  if m.parking_visits.is_empty() or m.parking_visits[0].phase=="walking_return":break
 check(not m.parking_visits.is_empty() and m.parking_visits[0].phase=="walking_return","paid dining exit returns to own car")
 if OS.has_feature("pc") and not m.parking_visits.is_empty():
  var returning=m.parking_visits[0]
  check(is_equal_approx(returning.walk_origin.y,Parking.HANDOFF.y),"desktop guest walks straight to the parking link before returning")
  check(returning.walk_route[0].is_equal_approx(Parking.HANDOFF),"desktop guest crosses directly to the same parking handoff")
  for pedestrian_id in [2,3]:
   var expected=float(-2.5 if pedestrian_id==2 else maxf(12.5,float(m.depth)+2.5))
   check(is_equal_approx(m.departure_target_z({"id":pedestrian_id}),expected),"nonparking guest retains its street exit")
 check(m.served==1 and m.total_earned==Model.MEAL_PAYMENT,"one dinner pays once; parking generates no income")
 check(m.customers.size()==1 and m.customers[0].phase=="dirty","dirty table ownership survives driver return")
 roundtrip(m,"walking-return")
 for frame in range(1000):
  step(m,.1)
  if m.parking_visits.is_empty() or m.parking_visits[0].phase=="car_departing":break
 check(m.parking_visits[0].phase=="car_departing" and Parking.visual_walkers(m).is_empty(),"boarding hides driver before car departs")
 roundtrip(m,"car-departing")
 step(m,50);check(m.parking_visits.is_empty() and m.served==1,"exit releases bay exactly once")
 m.begin_decoration_session();check(m.sell_parking(),"empty parking can sell after trip")
 # One existing diner holds one table. A driver and a walker reach the remaining seat in the same update.
 m=owned();m._spawn_walkers(1)
 check(Parking.reserve(m) and m.OutsideQueue.approach(m),"mixed parking and foot arrivals")
 var contender=m.outside_queue[0]
 var driver=m.parking_visits[0]
 while driver.phase=="car_arriving":Parking.advance(m,.1)
 contender.x=contender.route[0].x;contender.z=contender.route[0].y-contender.heading.y*.025
 driver.walk_index=driver.walk_route.size()-1
 driver.walk_position=Parking.HANDOFF+Vector2(.025,0)
 m._arrival_elapsed=0.0;m._tick_step(.1)
 check(driver.phase=="dining" and contender.phase==m.OutsideQueue.PASSING,"simultaneous handoffs consume the single available seat once")
 check(m.customers.size()==2 and int(m.customers[0].table_id)!=int(m.customers[1].table_id) and int(m.customers[0].chair_id)!=int(m.customers[1].chair_id),"simultaneous parking and pedestrian requests preserve distinct seat ownership")
 check(m.customers[1].id==driver.id and not m.customers.any(func(g):return g.id==contender.id),"driver keeps the one parking identity and pedestrian keeps walking")
 roundtrip(m,"simultaneous-arrivals")

 # A driver at capacity goes straight back to the same car instead of acquiring a queue reservation.
 m=owned();m._spawn_walkers(2)
 check(Parking.reserve(m),"reserve when tables occupied")
 # Allow the longer pedestrian link to reach the shop before checking refusal.
 for frame in 600:
  parking_step(m,.1)
  if m.parking_visits[0].phase=="walking_return":break
 check(m.parking_visits[0].phase=="walking_return" and m.outside_queue.is_empty(),"full room does not create a parking waiter")
 check(m.parking_visits[0].walk_origin==Parking.HANDOFF and m.parking_visits[0].walk_position==Parking.HANDOFF,"full room preserves position at the start of return")
 roundtrip(m,"full-return")
 parking_step(m,85);check(m.parking_visits.is_empty() and m.served==0,"declined driver boards and drives off without reward")
 for phase in ["car_arriving","walking_in","dining"]:
  m=owned();Parking.reserve(m)
  if phase=="walking_in":drive_until(m,"walking_in")
  if phase=="dining":drive_until(m,"dining")
  m.set_operating_open(false)
  roundtrip(m,"closed-"+phase)
  m.set_operating_open(true)
  for frame in range(1600):
   step(m,.1)
   if m.parking_visits.is_empty():break
  check(m.parking_visits.is_empty(),"close/reopen drains original "+phase+" trip")

 # Unfinished seated dinner retains normal abort semantics and unpaid exit.
 m=owned();Parking.reserve(m);drive_until(m,"dining")
 for frame in range(1000):
  step(m,.1)
  if m.customers[0].seated:break
 m.abandon_meal(m.customers[0])
 step(m,100);check(m.parking_visits.is_empty() and m.total_earned==0,"abandoned dinner returns driver without payment")
 # Demand is bounded by original two attempts/4s; no second parking clock.
 m=owned();m._spawn_customer();check(m._next_customer_id==3 and m.customers.size()+m.outside_queue.size()+Parking.pending_count(m)==2,"two mixed requests per original batch")
 for frame in range(4):m._spawn_customer()
 check(m.parking_visits.size()<=4 and m.outside_queue.size()+Parking.pending_count(m)<=6,"pending requests and bay reservations stay bounded")
 var reserved={}
 for visit in m.parking_visits:reserved[int(visit.bay)]=true
 check(reserved.size()==m.parking_visits.size(),"reserved bays unique")
 # Four occupied bays never create another car; remaining demand walks once.
 m=owned()
 for index in range(4):
  check(Parking.reserve(m),"reserve distinct bay "+str(index))
  if index==3:break
  for frame in range(500):
   if m.parking_visits[-1].phase!="car_arriving":break
   Parking.advance(m,.1)
 check(m.parking_visits.size()==4,"all four bays can be reserved across simultaneous trips")
 var sequence=m._next_customer_id;m._spawn_customer()
 check(m.parking_visits.size()==4 and m._next_customer_id==sequence+1 and m.outside_queue.size()==1,"full lot falls back to a normal moving foot visit")
 roundtrip(m,"all-four-bays")
 # An old save made halfway along the vehicle aisle resumes on the footpath.
 for end in [Parking.HANDOFF,Parking.OLD_HANDOFF]:
  var old=owned();Parking.reserve(old);drive_until(old,"walking_in")
  var before=old.parking_visits[0]
  before.walk_origin=Parking.door_point(0,true)
  before.walk_route=Parking.inward_route(0,end,true)
  before.walk_index=1;before.walk_position=before.walk_route[0].lerp(before.walk_route[1],.5)
  var migrated=Parking.validate(encoded({"format":Parking.FORMAT,"owned":true,"paid_cost":2000,"visits":old.parking_visits}),[],[],old._next_customer_id,true)
  check(migrated.ok,"valid old walkway accepted")
  if migrated.ok:
   var after=migrated.state.visits[0]
   var safe=Parking.inward_route(0)
   check(after.walk_route==safe and after.walk_position.is_equal_approx(safe[0].lerp(safe[1],.5)) and after.id==before.id,"driver resumes halfway on footpath with same identity")
 # A legacy parked waiter is migrated using its exact owner and current pavement position.
 m=owned();m._spawn_walkers(2);Parking.reserve(m);drive_until(m,"walking_in")
 check(m.save("user://parking-legacy-driver-source.json"),"legacy source driver save")
 var queued_source=JSON.parse_string(FileAccess.get_file_as_string("user://parking-legacy-driver-source.json"))
 var legacy_parking=Codec.new().decode(queued_source.parking)
 var parked=legacy_parking.visits[0]
 parked.phase="queued";parked.walk_index=parked.walk_route.size();parked.walk_position=Parking.HANDOFF
 var position=m.OutsideQueue.target(int(parked.slot))
 var visitor={"id":parked.id,"slot":parked.slot,"phase":"outside_queue","x":position.x,"z":position.y,"heading":Vector2.RIGHT,"origin_z":-82.0,"wait_seconds":20.0,"route":[Vector2(Parking.HANDOFF.x,position.y),position],"route_index":2,"seated":false,"waiting":true,"table_id":-1,"chair_id":-1}
 queued_source.parking=encoded(legacy_parking)
 queued_source.outside_queue=encoded({"format":m.OutsideQueue.FORMAT,"visitors":[visitor]})
 var path="user://parking-legacy-waiter.json"
 var file=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(queued_source));file.close()
 var digest=FileAccess.get_sha256(path)
 check(m.load_save(path),"legacy queued driver save loads: "+m.last_error)
 var restored=m.parking_visits[0]
 check(restored.id==parked.id and restored.bay==parked.bay and restored.phase=="walking_return" and restored.slot==-1,"migration keeps the same driver and bay and releases the retired queue slot")
 check(restored.walk_origin==position and restored.walk_position==position and m.outside_queue.is_empty(),"legacy driver keeps exact position with one visual owner")
 check(FileAccess.get_sha256(path)==digest,"legacy driver migration keeps the input save bytes")
 roundtrip(m,"migrated-driver-return")
 # Parking cannot inherit a foot guest's not-yet-reached street endpoint.
 for fault in ["before-handoff","wrong-origin"]:
  raw=queued_source.duplicate(true);var v=raw.outside_queue.visitors[0]
  if fault=="before-handoff":v.x=-2.76;v.z=-82;v.route_index=0;v.heading={"$vector2":[0,1]};v.waiting=false;v.wait_seconds=0
  else:v.origin_z=82
  invalid(m,raw,"queued-"+fault)
 # Adversarial present-field validation must be atomic.
 m=owned();Parking.reserve(m);roundtrip(m,"invalid-base")
 var base=JSON.parse_string(FileAccess.get_file_as_string("user://parking-invalid-base.json"))
 for kind in ["format","ownership","cost","duplicate","id","bay","slot","phase","position","car-route","walk-route","index","driver-before-park","closed","orphan-dining","premature-return","premature-departure"]:
  raw=base.duplicate(true);var parking=Codec.new().decode(raw.parking);var v=parking.visits[0]
  match kind:
   "format":parking.format="unknown"
   "ownership":parking.owned=false
   "cost":parking.paid_cost=-1
   "duplicate":parking.visits.append(v.duplicate(true))
   "id":v.id=raw.runtime.next_customer_id
   "bay":v.bay=4
   "slot":v.slot=6
   "phase":v.phase="unknown"
   "position":v.car_position.x=100
   "car-route":v.car_route[0].x=1
   "walk-route":v.walk_route[0].x=1
   "index":v.car_index=4
   "driver-before-park":v.walk_index=1;v.walk_position=v.walk_route[0]
   "closed":raw.operating_open=false
   "orphan-dining":v.phase="dining"
   "premature-return":v.phase="walking_return";v.car_index=3;v.car_position=Parking.bay_point(v.bay);v.slot=-1;v.walk_index=4;v.walk_position=Parking.HANDOFF
   "premature-departure":v.phase="car_departing";v.car_index=0;v.car_position=Parking.bay_point(v.bay);v.car_route=Parking.car_route(v.bay,true);v.slot=-1;v.walk_index=4;v.walk_position=Parking.HANDOFF
  raw.parking=encoded(parking);invalid(m,raw,kind)
 # All scalar identity/economy/progress values reject arbitrary types before casts.
 var bad_values=[null,true,"1",[],{},INF,-INF,NAN,-100,10000000000]
 for field in ["id","bay","slot","car_index","walk_index","paid_cost"]:
  for index in range(bad_values.size()):
   raw=base.duplicate(true)
   if field=="paid_cost":raw.parking[field]=bad_values[index]
   else:
    raw.parking.visits[0][field]=bad_values[index]
    if field=="walk_index":raw.parking.visits[0].phase="car_departing";raw.parking.visits[0].cancelled=true
   # JSON cannot represent infinities; direct validation still exercises them.
   if index in [5,6,7]:
    var rejected=Parking.validate(raw.parking,m.customers,m.outside_queue,m._next_customer_id,true)
    check(rejected.get("ok",true)==false,field+" rejects nonfinite value")
   else:invalid(m,raw,field+"-type-"+str(index))
 var nonfinite=encoded({"format":Parking.FORMAT,"owned":true,"paid_cost":2000,"visits":m.parking_visits});nonfinite.visits[0].car_position["$vector2"][0]=INF
 check(not Parking.validate(nonfinite,m.customers,m.outside_queue,m._next_customer_id,true).ok,"nonfinite parking coordinate rejected")
 print("PARKING_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"phases":phases.keys(),"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
