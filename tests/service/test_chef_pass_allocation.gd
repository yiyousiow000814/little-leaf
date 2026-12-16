extends SceneTree
const Main=preload("res://scripts/main.gd")
var checks=0
var failures=[]
var evidence={}
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func _initialize():run.call_deferred()
func fixture():
 var g=Main.new();g.set_process(false);g.model.reset_new()
 g.model.items.assign([
  {"id":101,"kind":"stove","x":5,"z":3,"rot":0},
  {"id":102,"kind":"stove","x":7,"z":3,"rot":0},
  {"id":103,"kind":"counter","x":5,"z":5,"rot":0}])
 g.model.revision+=1
 g.model.customers.assign([
  {"id":201,"table_id":-1,"chair_id":-1,"phase":"cooking","x":3.5,"z":7.5,"paid":false,"elapsed":0.0,"duration":0.0,"mobility":{},"withdrawn":false,"meal_abandoned":false},
  {"id":202,"table_id":-1,"chair_id":-1,"phase":"cooking","x":4.5,"z":7.5,"paid":false,"elapsed":0.0,"duration":0.0,"mobility":{},"withdrawn":false,"meal_abandoned":false}])
 g._add_staff("chef",Vector2(5.5,4.5));g._add_staff("chef",Vector2(7.5,4.5));g._sync_service_guests()
 for i in range(2):
  var s=g.staff_states[i];var r=g.service_guests[201+i]
  s.job_kind="cook";s.job_step=3;s.station_id=101+i;s.job_guest_id=201+i;s.job_token=r.token
  r.plate_owner="staff";r.plate_staff_index=i;r.meal_station_id=101+i
 g._refresh_idle_homes()
 return g
func snapshot(g):
 var rows=[]
 for i in range(2):
  var s=g.staff_states[i];var r=g.service_guests[201+i]
  rows.append({"index":i,"pos":str(s.pos),"destination":str(s.destination),"home":str(s.idle_home_cell),"step":s.job_step,"elapsed":s.job_elapsed,"pass":r.meal_pass_id,"reserved":r.pass_reserved,"plate_owner":r.plate_owner,"reason":s.blocked_reason})
 return rows
func cleanup(g):
 g.people.free();g.ui.free();g.free()
func run():
 resting_cook()
 pickup_sides()
 neighboring_cook_tile()
 direct_output_retry()
 pickup_approach(false)
 pickup_approach(true)
 var g=fixture();var a=g.staff_states[0];var b=g.staff_states[1]
 # Two independently usable stoves share a work cell. Later chef is mid-cook.
 g.model.get_item(102).x=6;g.model.get_item(102).z=4;g.model.get_item(102).rot=1;g.model.revision+=1
 a.job_step=0;b.job_step=1;b.job_elapsed=3.0
 a.pos=Vector2(5.5,4.5);b.pos=a.pos
 check(g.model.workface_cell(g.model.get_item(101))==g.model.workface_cell(g.model.get_item(102)),"stove fixture shares a physical work cell")
 g._animate_staff(.1)
 check(b.job_elapsed>3.0 and a.job_elapsed==0.0,"ongoing cooking wins over earlier new request")
 # On the next action boundary, the waiting chef gets its turn.
 b.job_step=2;b.job_elapsed=0.0
 g._animate_staff(.1)
 check(a.job_elapsed>.0 and b.job_elapsed==0.0,"older blocked request wins the next free action boundary")
 cleanup(g)
 incumbent_endpoints()
 route_boundary()
 chef_slot_regression()
 live_peer_rank_branch()
 evidence.checks=checks;evidence.failures=failures
 print("CHEF_PASS_RUNTIME ",JSON.stringify(evidence))
 print("CHEF_PASS_ALLOCATION_RESULT checks=",checks," failures=",failures.size())
 quit(0 if failures.is_empty() else 1)

func resting_cook():
 var g=fixture();var chef=g.staff_states[0];var record=g.service_guests[201]
 var art=Main.Illustration.new();art.game=g
 chef.job_step=1;chef.job_elapsed=44.95
 record.plate_owner="kitchen";record.plate_staff_index=-1
 g._animate_staff(.025)
 var approach=art._staff_docking(chef,"staff_0")
 g._animate_staff(.025)
 check(chef.job_kind=="" and record.plate_owner=="station" and approach!=Vector2.ZERO and art._staff_docking(chef,"staff_0")==approach,"the last cooking stance survives the handoff without sliding to tile centre")
 g._animate_staff(.25)
 check(chef.art_action=="standby" and chef.art_station==Vector2(5.5,3.5) and art._staff_docking(chef,"staff_0")==approach,"the resting cook still faces the stove beyond the hand release")
 check(not g._current_service_snapshot().staff[0].has("art_stove_rest"),"resting at a stove creates no persistent reservation")
 var other=g.staff_states[1];other.on_duty=false
 g._clear_service_job(other);other.pos=Vector2(2.5,6.5)
 g.service_guests[202].plate_owner="kitchen";g.service_guests[202].plate_staff_index=-1
 g.service_guests[202].meal_station_id=-1;g.service_guests[202].meal_ready=false
 g._animate_staff(.1)
 check(chef.job_kind=="cook" and chef.station_id==102 and chef.pos!=Vector2(5.5,4.5) and art._staff_docking(chef,"staff_0")==Vector2.ZERO,"a new order immediately releases the visual stance and sends the chef to the other stove")
 art.free();cleanup(g)
func direct_output_retry():
 var g=fixture()
 var a=g.staff_states[0];var b=g.staff_states[1]
 var first=g.service_guests[201];var second=g.service_guests[202]
 for tick in range(12):g._animate_staff(.1)
 check(first.plate_owner=="station" and first.plate_target_id==101 and first.meal_ready,"first chef deposits at the originating stove")
 check(second.plate_owner=="station" and second.plate_target_id==102 and second.meal_ready,"second chef deposits at its own stove")
 check(first.meal_pass_id==-1 and second.meal_pass_id==-1 and not first.pass_reserved and not second.pass_reserved,"an existing counter receives no new reservation")
 check(g._service_station("stove",Vector2i(3,4),-1).is_empty(),"occupied stove slots prevent new cooking")
 a.on_duty=false;b.on_duty=false
 # The front stays open for the cook. Close all three waiter faces.
 for cell in [Vector2i(4,3),Vector2i(6,3),Vector2i(5,2)]:
  g.model.items.append({"id":104+g.model.items.size()-3,"kind":"plant","x":cell.x,"z":cell.y,"rot":0})
 g._add_staff("waiter",Vector2(3.5,4.5));g._add_staff("waiter",Vector2(8.5,4.5))
 var token=first.token
 for tick in range(80):g._animate_staff(.1)
 check(first.plate_owner=="station" and first.token==token and first.plate_target_id==101,"blocked pickup path keeps the original meal and token on its stove")
 check(second.plate_owner=="staff" and second.plate_staff_index>=2,"another waiter collects from the clear stove during blockage")
 check(int(g._service_station("stove",Vector2i(3,4),-1).get("id",-1))==102,"the clear stove resumes availability when its pickup step ends")
 g.model.items.erase(g.model.get_item(104))
 var contact_count=0
 for tick in range(80):
  var previous=first.plate_owner
  g._animate_staff(.1)
  if previous=="station" and first.plate_owner=="staff":contact_count+=1
 check(first.plate_owner=="staff" and first.plate_target_id==-1 and first.plate_staff_index>=2 and first.plate_staff_index!=second.plate_staff_index and first.token==token,"retry gives the same order to the other waiter")
 check(contact_count==1,"two waiters can transfer a plate only once")
 evidence.after_pickup=snapshot(g)
 cleanup(g)

func pickup_approach(next_order:bool):
 var g=fixture()
 if not next_order:
  g.model.customers.pop_back();g.service_guests.erase(202)
 var stove=g.model.get_item(101)
 stove.x=8;stove.z=4;stove.rot=3;g.model.revision+=1
 var chef=g.staff_states[0]
 chef.pos=Vector2(9.5,4.5)
 chef.job_elapsed=.71
 var other=g.staff_states[1];other.on_duty=false
 g._clear_service_job(other)
 other.pos=Vector2(2.5,6.5)
 g._animate_staff(.1)
 g._add_staff("waiter",Vector2(8.5,3.5))
 var waiter=g.staff_states[2]
 var minimum=INF
 var approach_finished=false
 for tick in range(180):
  g._animate_staff(float(1.0/30.0))
  minimum=minf(minimum,chef.pos.distance_to(waiter.pos))
  if waiter.art_action=="collecting_plate" and waiter.art_contact:approach_finished=true;break
 check(approach_finished and g.service_guests[201].plate_owner=="staff","opposed approach completes the real stove handoff")
 check(minimum>.75,"side pickup does not conflict with the cook's approach")
 if next_order:
  check(chef.job_kind=="cook" and chef.job_guest_id==202 and chef.station_id==102 and chef.destination==Vector2i(7,4),"a second order can send a cook to another stove during pickup")
 else:
  check(chef.job_kind=="" and chef.pos==Vector2(9.5,4.5) and chef.destination==Vector2i(9,4),"a finished meal never forces an idle cook to step away")
 cleanup(g)

class SmallModel extends "res://scripts/core/cafe_model.gd":
 func is_floor_owned(cell:Vector2i)->bool:return cell.x>=0 and cell.x<4 and cell.y>=0 and cell.y<3
func route_boundary():
 var g=Main.new();g.model=SmallModel.new();g.model.reset_new();g.model.items.clear();g.model.built_walls.clear()
 for x in range(1,4):g.model.items.append({"id":x,"kind":"plant","x":x,"z":1,"rot":0})
 g._add_staff("chef",Vector2(1.5,.5))
 check(not g.model.path_between(Vector2i(1,0),Vector2i(1,2)).is_empty(),"model retains its existing x0 route semantics")
 check(g._staff_route(0,Vector2i(1,2)).is_empty(),"staff cannot use x0-only detour")
 g.model.items.erase(g.model.get_item(2))
 check(not g._staff_route(0,Vector2i(1,2)).is_empty(),"opening a legal staff route restores eligibility")
 cleanup(g)

func incumbent_endpoints():
 var g=fixture();var a=g.staff_states[0];var b=g.staff_states[1]
 g.model.get_item(102).x=6;g.model.get_item(102).z=4;g.model.get_item(102).rot=1;g.model.revision+=1
 g._clear_service_job(a)
 # A is genuinely idle: its own guest has already finished cooking.
 g.service_guests[201].meal_ready=true
 a.pos=Vector2(5.5,4.5);b.pos=a.pos;b.job_step=1;b.job_elapsed=3.0
 g._animate_staff(.1)
 check(a.job_kind=="" and b.job_elapsed>3.0,"earlier idle chef cannot claim an incumbent cooking endpoint")
 check(a.destination!=Vector2i(5,4),"idle home yields the real stove endpoint")
 cleanup(g)
 g=fixture();a=g.staff_states[0];b=g.staff_states[1]
 g.model.get_item(102).x=6;g.model.get_item(102).z=4;g.model.get_item(102).rot=1;g.model.revision+=1
 a.job_step=0;b.job_step=0;a.pos=Vector2(3.5,4.5);b.pos=Vector2(4.5,6.5)
 var owner=-1;var retained=true;var began=false
 for tick in range(70):
  g._animate_staff(.1)
  if tick==0:owner=0 if a.destination==Vector2i(5,4) else 1
  if tick==1:
   g.model.items.append({"id":107,"kind":"plant","x":10,"z":8,"rot":0})
   g.staff_states[1-owner].work_wait_seconds=100.0
  var winner=g.staff_states[owner]
  if winner.job_elapsed>0.0 or winner.job_step>0:began=true;break
  retained=retained and winner.destination==Vector2i(5,4)
 check(owner>=0 and retained,"in-flight chef retains its endpoint throughout approach")
 check(began,"shared endpoint approach reaches actual preparation instead of framewise livelock")
 # Finish the real action rather than manually jumping its step.
 var winner=g.staff_states[owner];var waiter=g.staff_states[1-owner]
 for tick in range(100):
  if winner.job_step>0:break
  g._animate_staff(.1)
 check(winner.job_step==1 and not winner.has("work_endpoint"),"natural action completion releases the endpoint")
 g._animate_staff(.1)
 check(waiter.destination==Vector2i(5,4),"waiting chef wins after incumbent action releases")
 for tick in range(100):
  if waiter.job_elapsed>0.0 or waiter.job_step>0:break
  g._animate_staff(.1)
 check(waiter.job_elapsed>0.0 or waiter.job_step>0,"released endpoint lets the waiting chef arrive and begin work")
 var saved=g._service_save_snapshot()
 check(not saved.staff[owner].has("work_endpoint"),"in-flight endpoint ownership is runtime-only")
 # A genuine static invalidation releases any in-flight claim.
 g.model.items.append({"id":106,"kind":"plant","x":5,"z":4,"rot":0})
 g._animate_staff(.1)
 check(not a.has("work_endpoint") and not b.has("work_endpoint"),"blocked workface invalidates in-flight claims")
 cleanup(g)

class ChefSlotHoldSpy extends "res://scripts/core/cafe_model.gd":
 var reads:Array=[]
 func layout_held(scope:String,id:int)->bool:
  reads.append([scope,id])
  return super.layout_held(scope,id)

func chef_order_row(role:String,job:String,elapsed:float,wait:float,endpoint:bool=false)->Dictionary:
 var row={"role":role,"job_kind":job,"job_elapsed":elapsed,"work_wait_seconds":wait}
 if endpoint:row.work_endpoint=[]
 return row

func chef_slot_regression():
 var g=Main.new()
 check(g._chef_work_order()==[],"empty roster preserves its original order")
 var idle=chef_order_row("chef","",0.0,0.0)
 var cashier=chef_order_row("cashier","take_payment",1.0,0.0)
 var waiting=chef_order_row("chef","cook",0.0,9.0)
 var active=chef_order_row("chef","cook",1.0,0.0)
 var owner=chef_order_row("chef","cook",0.0,0.0,true)
 g.staff_states.assign([idle,cashier])
 check(g._chef_work_order()==[0,1],"ineligible chef and cashier retain their slots")
 g.staff_states.assign([idle,waiting,cashier])
 check(g._chef_work_order()==[0,1,2],"single eligible chef retains its slot")
 g.staff_states.assign([idle,waiting,cashier,active,owner])
 check(g._chef_work_order()==[0,3,2,4,1],"active then endpoint-owning chefs occupy only eligible slots")
 g.model.service_snapshot.layout_hold={"staff":[{"index":3}]}
 check(g._chef_work_order()==[0,4,2,3,1],"held chef retains original slot and cannot rank")
 g.model.service_snapshot.layout_hold={"staff":[]}
 check(g._chef_work_order()==[0,3,2,4,1],"replacement hold registry admits the chef to live ordering")
 g.staff_states.assign([idle,waiting,cashier,waiting.duplicate(),waiting.duplicate()])
 check(g._chef_work_order()==[0,1,2,3,4],"equal-priority chefs tie by original roster index")
 g.staff_states.assign([waiting,cashier,chef_order_row("chef","cook",0.0,NAN),chef_order_row("chef","cook",0.0,INF),chef_order_row("chef","cook",0.0,-INF)])
 var exact:Array=g._chef_work_order()
 var spy=ChefSlotHoldSpy.new()
 g.model=spy
 check(g._chef_work_order()==exact,"non-finite waits keep the stock ordering algorithm")
 var two_walks:Array=[]
 for repeat in range(2):
  for index in range(g.staff_states.size()):two_walks.append(["staff",index])
 check(spy.reads==two_walks,"Model overrides retain both live eligibility scans")
 spy.reads.clear()
 g.staff_states.assign([idle,waiting,cashier])
 check(g._chef_work_order()==[0,1,2] and spy.reads==[["staff",0],["staff",1],["staff",2],["staff",0],["staff",1],["staff",2]],"single-chef subclass keeps both live scans")
 cleanup(g)

# Both distinct stove jobs enter the live, unrealized peer branch before a
# normal sweep introduces realized claims. Keep one frame index across changes.
func live_peer_rank_branch():
 var g=fixture()
 var a:Dictionary=g.staff_states[0];var b:Dictionary=g.staff_states[1]
 var stove_a:Dictionary=g.model.get_item(101);var stove_b:Dictionary=g.model.get_item(102)
 stove_b.x=6;stove_b.z=4;stove_b.rot=1;g.model.revision+=1
 var face:Vector2i=g.model.workface_cell(stove_a)
 a.job_step=0;b.job_step=1;a.job_elapsed=0.0;b.job_elapsed=.4
 a.work_wait_seconds=100.0;b.work_wait_seconds=0.0
 a.pos=Vector2(3.5,4.5);b.pos=Vector2(4.5,6.5)
 a.destination=face;b.destination=face
 var route_a:Array=g._staff_route(0,face);var route_b:Array=g._staff_route(1,face)
 var ia:Dictionary=g._work_intent(a,stove_a,face);var ib:Dictionary=g._work_intent(b,stove_b,face)
 var real_fixture:bool=face==g.model.workface_cell(stove_b) and not route_a.is_empty() and not route_b.is_empty() and not ia.is_empty() and not ib.is_empty() and ia.exclusive and ib.exclusive and ia.resource!=ib.resource and ia.task[1]!=ib.task[1] and g.WorkClaims.conflicts(ia,ib) and not g.WorkClaims.task_conflicts(ia.task,ib.task) and is_instance_valid(a.node) and is_instance_valid(b.node)
 check(real_fixture,"two stock exclusive, distinct, reachable stove jobs share only one selected cell")
 if not real_fixture:cleanup(g);return
 for s in [a,b]:
  s.erase("work_route_key");s.erase("work_route_lengths")
 var frame={"peer_cells":null}
 var revision:int=g.model.revision
 var lose_a:int=g._available_work_route_length(face,a,ia,[],frame)
 check(frame.peer_cells is Dictionary and frame.peer_cells.get(face,[])==[0,1] and not frame.has(0) and not frame.has(1),"both preselected live chefs enter the original peer order, not the realized claim path")
 check(lose_a==-1 and a.get("work_route_lengths",{}).get(face,-1)==route_a.size() and b.get("work_route_lengths",{}).get(face,-1)==route_b.size(),"active later chef blocks the older wait while preserving both cold native route memo writes")
 check(g._available_work_route_length(face,b,ib,[],frame)==route_b.size(),"active later chef gets its reachable endpoint")
 b.job_elapsed=0.0
 b.work_endpoint=[[int(b.job_guest_id),int(b.job_token),int(b.job_step),int(stove_b.id),face],g.model.navigation_signature()]
 check(g._available_work_route_length(face,a,ia,[],frame)==-1 and g._available_work_route_length(face,b,ib,[],frame)==route_b.size(),"in-flight endpoint outranks older wait on the same indexed peers")
 b.erase("work_endpoint")
 check(g._available_work_route_length(face,b,ib,[],frame)==-1 and g._available_work_route_length(face,a,ia,[],frame)==route_a.size(),"live same-frame release flips the winner to the older wait")
 a.work_wait_seconds=0.0
 check(g._available_work_route_length(face,b,ib,[],frame)==-1 and g._available_work_route_length(face,a,ia,[],frame)==route_a.size(),"equal priorities fall back to roster order")
 b.job_elapsed=.4
 g.model.service_snapshot.layout_hold={"staff":[{"index":1}]}
 check(g._available_work_route_length(face,a,ia,[],frame)==route_a.size() and g._available_work_route_length(face,b,ib,[],frame)==-1,"holding the active peer drops live eligibility without replacing the peer index")
 g.model.service_snapshot.layout_hold={"staff":[]}
 check(g.model.revision==revision and g._available_work_route_length(face,a,ia,[],frame)==-1 and g._available_work_route_length(face,b,ib,[],frame)==route_b.size(),"re-entry restores live active priority with no topology revision")
 a.pos=g.model.cell_center(face);b.pos=a.pos
 var previous:float=b.job_elapsed
 g._animate_staff(.1,true)
 check(a.job_elapsed==0.0 and b.job_elapsed>previous and b.destination==face,"normal movement/contact sweep advances only the active reachable winner")
 cleanup(g)

func pickup_sides():
 var results=[]
 for turn in 4:
  var center=Vector2i(5,3)
  var direction=[Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP, Vector2i.RIGHT][turn]
  var front=center+direction
  var cross=Vector2i(-direction.y,direction.x)
  var sides=[center+cross,center-cross,center-direction]
  for available in 4:
   var g=fixture()
   var stove=g.model.get_item(101)
   stove.rot=turn
   g.model.items.assign([stove])
   for i in 3:
    if i!=available:g.model.items.append({"id":501+i,"kind":"plant","x":sides[i].x,"z":sides[i].y,"rot":0})
   g.model.revision+=1
   var record=g.service_guests[201]
   var token=record.token
   var a=g.staff_states[0];var b=g.staff_states[1]
   g._finish_stove_meal(a,record,stove)
   g._clear_service_job(b);a.on_duty=false;b.on_duty=false
   a.pos=Vector2(2.5,2.5);b.pos=Vector2(3.5,2.5)
   g._add_staff("waiter",g.model.cell_center(front))
   var w=g.staff_states[-1];var transfers=0;var collected=Vector2i(-1,-1)
   var rejected=true;var reason=""
   for tick in 130:
    var previous=record.plate_owner
    g._animate_staff(.05)
    if w.blocked_reason!="":reason=w.blocked_reason
    if w.job_kind=="deliver_meal" and int(w.job_step)==0:
     rejected=rejected and not g._work_contact_valid(w,stove,front)
    if previous=="station" and record.plate_owner=="staff":
     transfers+=1
     collected=Vector2i(w.pos.floor())
   var case_id=" r"+str(turn)+" available="+str(available)
   results.append([turn,available,front,collected,transfers,record.plate_owner,reason,rejected])
   check(record.token==token and rejected,"unoccupied chef station never takes a waiter claim"+case_id)
   if available==3:
    check(transfers==0 and record.plate_owner=="station" and record.plate_target_id==101 and reason!="","no exposed side keeps the dish and explains wait"+case_id)
   else:
    check(transfers==1 and collected==sides[available] and record.plate_owner=="staff" and record.plate_staff_index==2,"the sole reachable side takes one plate"+case_id)
   cleanup(g)
 evidence.sides=results

func neighboring_cook_tile():
 var g=fixture()
 var stove=g.model.get_item(101)
 var neighbor=g.model.get_item(102)
 neighbor.rot=1
 var other_face=g.model.workface_cell(neighbor)
 g.model.items.append({"id":301,"kind":"plant","x":4,"z":3,"rot":0})
 g.model.items.append({"id":302,"kind":"plant","x":5,"z":2,"rot":0})
 g.model.revision+=1
 var record=g.service_guests[201]
 var token=record.token
 g._finish_stove_meal(g.staff_states[0],record,stove)
 g._clear_service_job(g.staff_states[1])
 for chef in g.staff_states:chef.on_duty=false
 g._add_staff("waiter",g.model.cell_center(other_face))
 var waiter=g.staff_states[-1]
 var transfers=0;var picked=Vector2i(-1,-1);var blocked=false
 for tick in 160:
  if tick==40:
   check(g._staff_walkable(other_face,g.model.navigation_cells()) and not g._staff_route(2,other_face).is_empty(),"the neighboring cook tile remains walkable")
   check(blocked and transfers==0 and record.plate_owner=="station" and record.plate_target_id==101 and record.token==token,"an unstaffed neighboring cook tile is not a pickup fallback")
   g.model.items.erase(g.model.get_item(301));g.model.revision+=1
  var previous=record.plate_owner
  g._animate_staff(.05)
  if waiter.blocked_reason!="":blocked=true
  if previous=="station" and record.plate_owner=="staff":
   transfers+=1;picked=Vector2i(waiter.pos.floor())
 check(transfers==1 and picked==Vector2i(4,3) and record.plate_staff_index==2 and record.token==token,"opening one legal side transfers the same plate just once")
 evidence.neighbor=[other_face,blocked,picked,transfers]
 cleanup(g)
