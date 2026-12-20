extends RefCounted
## A dish leaves its diner only at the physical sink drop-off. The independent
## queue then survives table turnover; progress advances only at its workface.
const FORMAT="little_leaf.dishwashing.v1"
const CAPACITY=6
const MAX_DISHES=512
const WASH_SECONDS=20.0
const DROP_SECONDS=.75
const STEPS=[{"kind":"sink","action":"washing","seconds":WASH_SECONDS}]
var game
var dishes={}
var next_id=1
var completed=0
func _init(owner=null):game=owner
func snapshot()->Dictionary:
 return {"format":FORMAT,"next_id":next_id,"completed":completed,"dishes":dishes.values().duplicate(true)}
func restore(data:Dictionary):
 dishes.clear();next_id=int(data.get("next_id",1));completed=int(data.get("completed",0))
 for entry in data.get("dishes",[]):dishes[int(entry.id)]=entry.duplicate(true)
func count_at(sink_id:int)->int:
 var count=0
 for dish in dishes.values():
  if int(dish.sink_id)==sink_id:count+=1
 return count
func load_at(sink_id:int,except_record:Dictionary={})->int:
 var count=count_at(sink_id)
 for record in game.service_guests.values():
  if not is_same(record,except_record) and int(record.get("dish_sink_id",-1))==sink_id:count+=1
 return count
func busy(sink_id:int)->bool:return load_at(sink_id)>0
func _reservation_loads(except_record:Dictionary)->Dictionary:
 var loads={};var total=dishes.size()
 for dish in dishes.values():
  var sink_id=int(dish.sink_id)
  loads[sink_id]=int(loads.get(sink_id,0))+1
 for record in game.service_guests.values():
  if is_same(record,except_record):continue
  var sink_id=int(record.get("dish_sink_id",-1))
  loads[sink_id]=int(loads.get(sink_id,0))+1
  if sink_id>=0:total+=1
 return {"by_sink":loads,"total":total}
func reserve(record:Dictionary,staff:Dictionary)->Dictionary:
 var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y))
 var current=game.model.get_item(int(record.get("dish_sink_id",-1)))
 var carrying=record.plate_owner=="staff"
 var reservation_loads=_reservation_loads(record)
 var loads:Dictionary=reservation_loads.by_sink
 if not current.is_empty() and current.kind=="sink" and int(loads.get(int(current.id),0))<CAPACITY and drop_destination(staff,current,from,[],true)!=Vector2i(-1,-1):
  # Keep capacity while waiting, but do not wait at an unusable sink when
  # another basin has a reachable, unclaimed drop-off and a free slot.
  if carrying and drop_destination(staff,current,from)==Vector2i(-1,-1):
   var alternate=_choose_drop_sink(loads,staff,from,true)
   if not alternate.is_empty():return _reserve_drop_sink(record,staff,alternate)
  return current
 record.dish_sink_id=-1
 if int(reservation_loads.total)>=MAX_DISHES:return {}
 var chosen=_choose_drop_sink(loads,staff,from,carrying)
 if chosen.is_empty() and carrying:chosen=_choose_drop_sink(loads,staff,from,false)
 return _reserve_drop_sink(record,staff,chosen)
func _choose_drop_sink(loads:Dictionary,staff:Dictionary,from:Vector2i,available_only:bool)->Dictionary:
 var chosen={};var best_load=CAPACITY;var shortest=1000000
 for sink in game.model.items:
  if sink.kind!="sink":continue
  var count=int(loads.get(int(sink.id),0))
  if count>=CAPACITY:continue
  var face=drop_destination(staff,sink,from,[],not available_only)
  if face==Vector2i(-1,-1):continue
  var distance=_distance(from,face)
  if count<best_load or (count==best_load and distance<shortest):chosen=sink;best_load=count;shortest=distance
 return chosen
func _reserve_drop_sink(record:Dictionary,staff:Dictionary,sink:Dictionary)->Dictionary:
 if not sink.is_empty():
  if staff.job_kind=="cleanup" and int(staff.job_step)==1 and int(staff.station_id)!=int(sink.id):staff.job_elapsed=0.0
  record.dish_sink_id=int(sink.id)
 return sink
func deposit(record:Dictionary,staff:Dictionary,index:int,target:Dictionary)->bool:
 # Contact can be replayed after load; its ownership transition is idempotent.
 if record.plate_owner=="dish_queue":return true
 if dishes.size()>=MAX_DISHES or record.plate_owner!="staff" or int(record.plate_staff_index)!=index or int(record.get("dish_sink_id",-1))!=int(target.id) or load_at(int(target.id),record)>=CAPACITY:return false
 var id=next_id;next_id+=1
 dishes[id]={"id":id,"sink_id":int(target.id),"elapsed":0.0}
 record.plate_owner="dish_queue";record.plate_staff_index=-1;record.plate_target_id=-1
 record.dish_id=id;record.dish_sink_id=-1
 return true
func entry(staff:Dictionary)->Dictionary:return dishes.get(int(staff.get("job_dish_id",-1)),{})
func target(staff:Dictionary)->Dictionary:
 var dish=entry(staff)
 return {} if dish.is_empty() else game.model.get_item(int(dish.sink_id))
func assign(staff:Dictionary,index:int)->bool:
 if staff.role!="cleaner" or staff.job_kind!="":return false
 var from=Vector2i(floori(staff.pos.x),floori(staff.pos.y));var chosen={};var shortest=1000000
 for dish in dishes.values():
  if game.model.layout_held("dishes",int(dish.id)) or game._task_owned(["dish",int(dish.id),int(dish.id),"wash"],index):continue
  var sink=game.model.get_item(int(dish.sink_id))
  if sink.is_empty():continue
  var assigned=false
  if game.get("_offers")!=null and game.get("_sweep")!=null:
   assigned=game._sweep.washers.has(int(sink.id))
  else:
   for other in game.staff_states:
    if other.job_kind=="wash" and int(other.station_id)==int(sink.id):assigned=true;break
  if assigned:continue
  var face=game._service_cell(sink,from)
  if face==Vector2i(-1,-1):continue
  var distance=_distance(from,face)
  # FIFO within one sink; choose the nearest available sink between queues.
  if distance<shortest:chosen=dish;shortest=distance
 if chosen.is_empty():return false
 staff.job_kind="wash";staff.job_guest_id=-1;staff.job_dish_id=int(chosen.id);staff.job_token=int(chosen.id)
 staff.job_step=0;staff.job_elapsed=float(chosen.elapsed);staff.station_id=int(chosen.sink_id)
 staff.path.clear();staff.index=0;staff.destination=Vector2i(-100,-100);staff.table_face_id=-1;staff.table_face_cell=Vector2i(-1,-1)
 staff.blocked_reason="";staff.blocked_target_id=-1;staff.blocked_guest_id=-1
 return true
func workface_available(staff:Dictionary,sink_id:int)->bool:
 # One washer and one front dropper have separate contacts. Peers doing the
 # same job still arbitrate by in-progress work, then roster order.
 var own_index=(game._staff_index(staff) if game.has_method("_staff_index") else game.staff_states.find(staff))
 var winner=-1;var best=-1
 for i in game.staff_states.size():
  var other=game.staff_states[i]
  var dropping=other.job_kind=="cleanup" and int(other.job_step)==1
  if not dropping and other.job_kind!="wash":continue
  if int(other.station_id)!=sink_id:continue
  if game.WorkClaims.sink_lane(staff)+game.WorkClaims.sink_lane(other)==3:continue
  # A lateral drop-off does not own the cleaner's front workface.
  var sink=game.model.get_item(sink_id)
  if dropping and not sink.is_empty():
   var face=game.model.workface_cell(sink)
   var at:Vector2i=other.destination
   if absi(at.x-int(sink.x))+absi(at.y-int(sink.z))==1 and at!=face:continue
  var rank=3 if float(other.job_elapsed)>0.0 else (2 if dropping else 1)
  if rank>best:best=rank;winner=i
 return winner<0 or winner==own_index
func front_available(staff:Dictionary,sink:Dictionary,claimed:Array=[],front_claims:Dictionary={})->bool:
 var face=game.model.workface_cell(sink);var lane=game.WorkClaims.sink_lane(staff)
 if not workface_available(staff,int(sink.id)):return false
 var intent=game._work_intent(staff,sink,face)
 if not game._work_cell_available(face,staff,intent,claimed,front_claims):return false
 var partners=0
 # Realized claims and current bodies differ. Check the cell's outstanding
 # contacts first, then subtract only physically present complementary peers.
 var sweep=game.get("_sweep")
 var indexed=sweep!=null and sweep.moving and front_claims.has("peer_cells")
 var bodies=int(sweep.bodies.get(face,0))-int(Vector2i(staff.pos.floor())==face) if indexed else 0
 var candidates=game._staff_work_peers(face,front_claims) if indexed else range(game.staff_states.size())
 for i in candidates:
  var other=game.staff_states[i]
  if is_same(other,staff):continue
  var claim=front_claims[i] if front_claims.has(i) else game._staff_work_claim(other,face,front_claims,i) if indexed else game._staff_work_claim(other,face)
  if game.WorkClaims.complementary(intent,claim) and claim.get("cell",Vector2i(-1,-1))==face:
   partners+=1
   if indexed and Vector2i(other.pos.floor())==face:bodies-=1
   if partners>1:return false
   continue
  # Authored sink contact clearance is not transit collision. A depositor
  # waits for unrelated bodies to leave; the washer preserves its old rule.
  if lane!=1 and Vector2i(other.pos.floor())==face:return false
 return lane==1 or bodies==0
# Only static geometry survives a sweep. A layout replacement also covers
# rotations with identical occupied cells. Uninstalled fixtures bypass it.
var _sink_layout:Array=[]
var _drop_faces:Dictionary={}
func _faces(sink:Dictionary)->Array:
 var routes=game.model.active_routes
 var installed=routes!=null and is_same(sink,game.model.get_item(int(sink.id)))
 if installed:
  if not is_same(_sink_layout,routes.layout):
   _sink_layout=routes.layout
   _drop_faces.clear()
  if _drop_faces.has(sink.id):return _drop_faces[sink.id]
 var center=Vector2i(int(sink.x),int(sink.z));var front=game.model.workface_cell(sink)
 var direction=front-center;var side=Vector2i(-direction.y,direction.x)
 var cells=[]
 for cell in [front,center+side,center-side]:
  if game._staff_walkable(cell) and not game.model.edge_blocked(center,cell):cells.append(cell)
 if installed:_drop_faces[sink.id]=cells
 return cells

func _drop_available(staff:Dictionary,sink:Dictionary,cell:Vector2i,claimed:Array,reserving:bool,front_claims:Dictionary)->bool:
 if reserving:return not claimed.has(cell)
 if cell==game.model.workface_cell(sink):return front_available(staff,sink,claimed,front_claims)
 if not game._work_cell_available(cell,staff,game._work_intent(staff,sink,cell),claimed,front_claims):return false
 var sweep=game.get("_sweep")
 if sweep!=null and sweep.moving:
  return sweep.bodies.get(cell,0)<=int(Vector2i(staff.pos.floor())==cell)
 for other in game.staff_states:
  if not is_same(other,staff) and Vector2i(other.pos.floor())==cell:return false
 return true

func _distance(from:Vector2i,cell:Vector2i)->int:
 if from==cell:return 0
 if game.model.active_routes!=null:return game.model.active_routes.service.distance(from,cell)
 var path=game._static_service_path(from,cell)
 return -1 if path.is_empty() else game.model.RouteTable.cost(from,path)

func pinned_drop(staff:Dictionary,sink:Dictionary,from:Vector2i,cell:Vector2i,claimed:Array,reserving:bool,front_claims:Dictionary)->bool:
 return (staff.destination==cell and int(staff.station_id)==int(sink.id)
  and _faces(sink).has(cell) and _distance(from,cell)>=0
  and _drop_available(staff,sink,cell,claimed,reserving,front_claims))

func drop_destination(staff:Dictionary,sink:Dictionary,from:Vector2i,claimed=[],reserving=false,front_claims:Dictionary={})->Vector2i:
 # A still-valid pinned endpoint always won, even if a nearer side existed.
 var pinned:Vector2i=staff.destination if staff.job_kind=="cleanup" and int(staff.job_step)==1 and int(staff.station_id)==int(sink.id) else Vector2i(-1,-1)
 var cells=_faces(sink)
 if cells.has(pinned) and _distance(from,pinned)>=0 and _drop_available(staff,sink,pinned,claimed,reserving,front_claims):return pinned
 var best=Vector2i(-1,-1);var shortest=1000000
 for cell in cells:
  if cell==pinned:continue
  var distance=_distance(from,cell)
  if distance<0 or distance>=shortest:continue
  if not _drop_available(staff,sink,cell,claimed,reserving,front_claims):continue
  best=cell;shortest=distance
 return best
func contact(staff:Dictionary):
 var dish=entry(staff)
 if not dish.is_empty():dish.elapsed=minf(WASH_SECONDS,float(staff.job_elapsed))
func complete(staff:Dictionary):
 var dish=entry(staff)
 if dish.is_empty():game._clear_service_job(staff);return
 if float(dish.elapsed)+.000001<WASH_SECONDS:return
 var id=int(dish.id)
 for record in game.service_guests.values():
  if record.plate_owner=="dish_queue" and int(record.get("dish_id",-1))==id:
   record.plate_owner="clean";record.dish_id=-1
 dishes.erase(id);completed+=1;game._clear_service_job(staff)
func migrate_legacy():
 # Direct runtime restores (rather than codec loads) also support old snapshots.
 var data={"records":[],"staff":game.staff_states}
 for record in game.service_guests.values():
  if not record.has("dish_sink_id"):record.dish_sink_id=-1
  if not record.has("dish_id"):record.dish_id=-1
  if record.plate_owner=="sink":
   record.guest_id=int(record.guest.id);data.records.append(record)
 if data.records.is_empty():return
 data.dishwashing=snapshot();migrate_snapshot(data)
 restore(data.dishwashing)
 for record in data.records:record.erase("guest_id")
static func migrate_snapshot(service:Dictionary):
 var data=service.get("dishwashing",{"format":FORMAT,"next_id":1,"completed":0,"dishes":[]})
 for record in service.records:
  record.dish_sink_id=-1;record.dish_id=-1
  if record.plate_owner!="sink":continue
  var id=int(data.next_id);data.next_id=id+1;var elapsed=0.0;var legacy_worker={}
  for worker in service.staff:
   if worker.job_kind=="cleanup" and int(worker.job_guest_id)==int(record.guest_id) and int(worker.job_step)==1:
    elapsed=clampf(float(worker.job_elapsed)/1.5,0.0,1.0)*WASH_SECONDS;legacy_worker=worker;break
  data.dishes.append({"id":id,"sink_id":int(record.plate_target_id),"elapsed":elapsed})
  record.plate_owner="dish_queue";record.plate_target_id=-1;record.plate_staff_index=-1;record.dish_id=id
  if not legacy_worker.is_empty():
   if legacy_worker.role=="cleaner":
    legacy_worker.job_kind="wash";legacy_worker.job_guest_id=-1;legacy_worker.job_dish_id=id;legacy_worker.job_token=id;legacy_worker.job_step=0;legacy_worker.job_elapsed=elapsed
   else:legacy_worker.job_step=2;legacy_worker.job_elapsed=0.0;legacy_worker.station_id=-1
 service.dishwashing=data
static func validate_snapshot(data,staff:Array,records:Dictionary,item_map:Dictionary,codec)->Dictionary:
 if not data is Dictionary or data.get("format")!=FORMAT or not codec._integer(data.get("next_id"),1,1000000000) or not codec._integer(data.get("completed"),0,1000000000) or not data.get("dishes") is Array or data.dishes.size()>MAX_DISHES:return {"ok":false,"error":"Invalid dishwashing ledger"}
 var transporting={}
 for worker in staff:
  if not worker is Dictionary:return {"ok":false,"error":"Invalid dishwashing staff record"}
  for key in ["job_guest_id","job_token","job_step","station_id"]:
   if not codec._integer(worker.get(key),-1,1000000000):return {"ok":false,"error":"Invalid dishwashing staff identity"}
  if worker.get("job_kind")=="cleanup" and int(worker.job_step) in [0,1]:transporting[int(worker.job_guest_id)]=true
 var ids={};var loads={};var links={};var jobs={};var stations={}
 for dish in data.dishes:
  if not dish is Dictionary or not codec._integer(dish.get("id"),1,int(data.next_id)-1) or ids.has(int(dish.id)) or not codec._integer(dish.get("sink_id"),1,1000000000) or not item_map.has(int(dish.sink_id)) or item_map[int(dish.sink_id)].kind!="sink" or not codec._number(dish.get("elapsed"),0,WASH_SECONDS):return {"ok":false,"error":"Invalid queued dish identity, sink or progress"}
  ids[int(dish.id)]=dish;loads[int(dish.sink_id)]=int(loads.get(int(dish.sink_id),0))+1
 for record in records.values():
  if not codec._integer(record.get("dish_sink_id",-1),-1,1000000000) or not codec._integer(record.get("dish_id",-1),-1,1000000000):return {"ok":false,"error":"Invalid dish reservation"}
  var sink_id=int(record.get("dish_sink_id",-1));var dish_id=int(record.get("dish_id",-1))
  if sink_id!=-1:
   var cup_only=record.plate_owner=="clean" and record.drink_owner=="table" and not record.dishes_collected
   if not item_map.has(sink_id) or item_map[sink_id].kind!="sink" or (record.plate_owner not in ["table","staff"] and not cup_only):return {"ok":false,"error":"Dish reservation has no valid sink or payload"}
   if not transporting.has(int(record.guest_id)):return {"ok":false,"error":"Dish reservation has no transporting worker"}
   loads[sink_id]=int(loads.get(sink_id,0))+1
  if record.plate_owner=="dish_queue":
   if not ids.has(dish_id) or links.has(dish_id) or int(record.plate_target_id)!=-1 or not record.dishes_collected or record.drink_owner!="cleared":return {"ok":false,"error":"Queued dish ownership mismatch"}
   links[dish_id]=true
  elif dish_id!=-1:return {"ok":false,"error":"Dish link retained by another payload owner"}
 for sink_id in loads:
  if int(loads[sink_id])>CAPACITY:return {"ok":false,"error":"Sink exceeds six dishes including reservations"}
 for worker in staff:
  if worker.get("job_kind")!="wash":continue
  if not codec._integer(worker.get("job_dish_id"),1,int(data.next_id)-1):return {"ok":false,"error":"Invalid dishwashing job identity"}
  var id=int(worker.job_dish_id)
  if worker.get("role")!="cleaner" or int(worker.get("job_guest_id",-1))!=-1 or not ids.has(id) or int(worker.get("job_token",-1))!=id or int(worker.get("station_id",-1))!=int(ids[id].sink_id) or int(worker.get("job_step",-1))!=0 or not codec._number(worker.get("job_elapsed"),0,WASH_SECONDS) or not is_equal_approx(float(worker.job_elapsed),float(ids[id].elapsed)):return {"ok":false,"error":"Dishwashing worker ownership or progress mismatch"}
  if jobs.has(id) or stations.has(int(worker.station_id)):return {"ok":false,"error":"Duplicate dishwashing worker or sink"}
  jobs[id]=true;stations[int(worker.station_id)]=true
 return {"ok":true,"records":ids}
