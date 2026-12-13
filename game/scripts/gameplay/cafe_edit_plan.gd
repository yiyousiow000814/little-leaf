extends RefCounted
## One authoritative plan for the current hovered whole furnishing.
## Background floor colors never request hypothetical placement plans.
const Motion=preload("res://scripts/gameplay/cafe_furniture_motion.gd")
enum Context { RUNTIME, DECORATE }
enum Source { SHOP, STORAGE }
enum Action { PLACE, MOVE, SELL, STORE, PLACE_FROM_STORAGE, WALL_PLACE, WALL_MOVE, WALL_REPLACE, WALL_SELL, OPENING_PLACE, OPENING_MOVE, OPENING_SELL }
var _source:Source=Source.SHOP
var _stored_id=-1
var _context:Context=Context.RUNTIME
var _action:Action=Action.PLACE
var _state:Array=[]
var _key:Array=[]
var _kind=""
var _id=-1
var _rotation=0
var _receipt:Dictionary={}
var _plan_result:Dictionary={}
var validations=0
func stamp(model,actors:Array)->Array:
 return [
  # Owner and layout, including direct changes that have no notification.
  model.get_instance_id(),model.revision,
  hash(model.items),hash(model.storage),model.storage_used,hash(model.dining_sets),hash(model.built_walls),
  hash(model.wall_attachments),model._next_wall_id,model._next_attachment_id,hash(model.decoration_build_purchases),
  hash(model.owned_parcels),model.width,model.depth,
  # Runtime routes, physical reservations, and directional safety policy.
  hash(model.customers),hash(model.wall_actor_positions),
  hash(model.checkout_staff_claims),hash(actors),
  # Purchase entitlement and staffing used by the existing planners.
  model.coins,model._next_item_id,hash(model.catalog),
  model.decoration_session_active,hash(model.decoration_purchases),
  model.included_checkout_pending,model.register_unplaced,model.included_bin_pending,
  model.cashiers,model.cooks,model.waiters,model.cleaners,model.operating_open,
  hash(model.duty_counts),hash(model.duty_targets),
 ]

func prepare(model,kind:String,id:int,rotation:int,cell:Vector2i,actors:Array=[],context:Context=Context.RUNTIME,source:Source=Source.SHOP,stored_id:int=-1)->Dictionary:
 id=model.logical_item_id(id) if id>=0 else -1
 if id>=0:kind=model.logical_kind(id)
 var next_state=stamp(model,actors)
 var next=next_state+[kind,id,posmod(rotation,4),cell,context,source,stored_id]
 if next==_key:return _receipt
 invalidate();_state=next_state;_key=next;_kind=kind;_id=id;_rotation=posmod(rotation,4);_context=context;_source=source;_stored_id=stored_id
 _action=Action.PLACE_FROM_STORAGE if source==Source.STORAGE and id<0 else (Action.MOVE if id>=0 else Action.PLACE)
 validations+=1
 var problem=_physical_problem(model,cell,actors)
 if problem!="":_plan_result={"ok":false,"error":problem}
 else:_plan_result=_plan(model,cell,actors)
 # Physical fit drives the footprint. Funds and runtime custody still govern
 # the separate atomic transaction, so a fitting preview can remain unbuyable.
 _receipt={"action":_action,"context":_context,"ok":bool(_plan_result.ok),"physical_ok":problem=="","error":str(_plan_result.get("error","")),"issue":_plan_result.get("issue",{}).duplicate(true),"cell":cell}
 if _plan_result.get("entrance_blocked",false):_receipt["entrance_blocked"]=true
 return _receipt

static func geometry_model(model):
 # An isolated Decorate query has no actor/route/custody constraints. The
 # authoritative model retains all of them for normal runtime operations.
 var shadow=Motion.copy_model(model)
 for key in ["_next_wall_id","_next_attachment_id","decoration_build_purchases","floor_finishes","floor_style"]:
  var value=model.get(key);shadow.set(key,value.duplicate(true) if value is Dictionary or value is Array else value)
 shadow.customers.clear();shadow.service_snapshot.clear()
 shadow.wall_actor_positions.clear();shadow.checkout_staff_claims.clear()
 shadow.operating_open=false
 return shadow

func prepare_sell(model,id:int,context:Context=Context.RUNTIME)->Dictionary:
 id=model.logical_item_id(id)
 var next_state=stamp(model,[])
 var next=next_state+[Action.SELL,id,context]
 if next==_key:return _receipt
 invalidate();_state=next_state;_key=next;_id=id;_context=context;_action=Action.SELL
 var shadow=geometry_model(model)
 var allowed=context==Context.DECORATE and model.decoration_session_active
 var refund=model.logical_refund(id)
 var ok=allowed and shadow.remove(id)
 _plan_result={"ok":ok,"error":shadow.last_error if allowed else "Open Decorate first"}
 if ok:_plan_result.merge({"items":shadow.items,"groups":shadow.dining_sets,"coins":shadow.coins,"decoration_purchases":shadow.decoration_purchases,"register_unplaced":shadow.register_unplaced,"event":shadow.last_event})
 _receipt={"action":Action.SELL,"context":context,"ok":ok,"physical_ok":ok,"error":_plan_result.error,"refund":refund}
 return _receipt

func prepare_store(model,id:int)->Dictionary:
 id=model.logical_item_id(id)
 var next_state=stamp(model,[]);var next=next_state+[Action.STORE,id]
 if next==_key:return _receipt
 invalidate();_state=next_state;_key=next;_id=id;_context=Context.DECORATE;_action=Action.STORE
 var shadow=geometry_model(model);var ok=shadow.store_item(id)
 _plan_result={"ok":ok,"error":shadow.last_error}
 if ok:_plan_result.merge({"items":shadow.items,"groups":shadow.dining_sets,"storage":shadow.storage,"storage_used":shadow.storage_used,"register_unplaced":shadow.register_unplaced,"event":shadow.last_event})
 _receipt={"action":Action.STORE,"context":_context,"ok":ok,"physical_ok":ok,"error":shadow.last_error,"cost":0}
 return _receipt

func prepare_build(model,action:Action,args:Dictionary)->Dictionary:
 var next_state=stamp(model,[]);var next=next_state+[action,args]
 if next==_key:return _receipt
 invalidate();_state=next_state;_key=next.duplicate(true);_action=action;_context=Context.DECORATE
 validations+=1
 var shadow=geometry_model(model);var ok=false;var details={"refund":0}
 # Pricing is presentation data even when the session or transaction refuses
 # execution. Keep the domain quote complete without letting its valid flag
 # override the action's final gate below.
 if action==Action.WALL_REPLACE:details=shadow.wall_replacement_quote(args.key,args.height,args.material,[])
 if not model.decoration_session_active:shadow.last_error="Open Decorate first"
 else:
  match action:
   Action.WALL_PLACE:ok=shadow.place_wall(args.axis,args.x,args.z,args.height,args.material,[])
   Action.WALL_MOVE:ok=shadow.move_wall(args.key,args.axis,args.x,args.z,[])
   Action.WALL_REPLACE:
    ok=shadow.replace_wall(args.key,args.height,args.material,[])
   Action.WALL_SELL:
    details.refund=shadow.wall_refund(args.key);ok=shadow.remove_wall(args.key)
   Action.OPENING_PLACE:ok=shadow.place_wall_attachment(args.kind,args.host_id,args.offset,[])
   Action.OPENING_MOVE:ok=shadow.move_wall_attachment(args.id,args.host_id,args.offset,[])
   Action.OPENING_SELL:
    details.refund=shadow.wall_attachment_refund(args.id);ok=shadow.remove_wall_attachment(args.id,[])
   _:shadow.last_error="Unknown building action"
 _plan_result={"ok":ok,"error":shadow.last_error}
 if ok:
  for key in ["built_walls","wall_attachments","_next_wall_id","_next_attachment_id","decoration_build_purchases","coins","last_event"]:_plan_result[key]=shadow.get(key)
 _receipt=details.duplicate(true)
 _receipt.merge({"action":action,"context":_context,"ok":ok,"physical_ok":ok,"error":shadow.last_error,"valid":ok,"reason":shadow.last_error},true)
 return _receipt

func _physical_problem(model,cell:Vector2i,actors:Array)->String:
 if _action==Action.PLACE_FROM_STORAGE:
  var shadow=geometry_model(model)
  return "" if shadow.place_stored(_stored_id,cell.x,cell.y,_rotation,[]) else shadow.last_error
 if _context==Context.DECORATE:
  if not model.decoration_session_active:return "Open Decorate first"
  var shadow=geometry_model(model)
  return "" if shadow.can_place(_kind,cell.x,cell.y,_id,_rotation,[]) else str(shadow.last_error)
 var current=model.get_item(_id)
 if _id>=0 and not current.is_empty() and Vector2i(current.x,current.z)==cell and model.logical_rotation(_id)==_rotation:return ""
 # The geometry predicate reports its failure through model scratch fields;
 # preview planning must preserve the caller's current diagnostic objects.
 var previous_error=model.last_error
 var previous_issue=model.last_placement_issue
 var physical_ok=model.can_place(_kind,cell.x,cell.y,_id,_rotation,actors)
 var problem="" if physical_ok else str(model.last_error)
 model.last_error=previous_error;model.last_placement_issue=previous_issue
 return problem

func _with_entrance(shadow,plan:Dictionary)->Dictionary:
 # Read the entire proposed layout, including the old tile freed by a move.
 # This is guidance only. It never changes fit, transaction or route rules.
 if _context==Context.DECORATE and plan.ok:plan["entrance_blocked"]=shadow.boundary_entries().is_empty()
 return plan

func _plan(model,cell:Vector2i,actors:Array)->Dictionary:
 if _action==Action.PLACE_FROM_STORAGE:
  var shadow=geometry_model(model);var ok=shadow.place_stored(_stored_id,cell.x,cell.y,_rotation,[])
  return _with_entrance(shadow,{"ok":ok,"error":shadow.last_error,"items":shadow.items,"groups":shadow.dining_sets,"storage":shadow.storage,"storage_used":shadow.storage_used,"register_unplaced":shadow.register_unplaced,"event":shadow.last_event})
 if _context==Context.DECORATE and _id>=0:
  var shadow=geometry_model(model)
  var ok=shadow._move_static(_id,cell.x,cell.y,_rotation,[])
  return _with_entrance(shadow,{"ok":ok,"error":shadow.last_error,"items":shadow.items,"groups":shadow.dining_sets,"guests":[],"noop":false})
 if _id>=0:return Motion.plan(model,_id,cell.x,cell.y,_rotation,actors)
 var shadow=geometry_model(model) if _context==Context.DECORATE else Motion.copy_model(model)
 shadow.duty_counts=model.duty_counts.duplicate(true);shadow.duty_targets=model.duty_targets.duplicate(true)
 if _context!=Context.DECORATE:
  shadow.wall_actor_positions.assign(model.wall_actor_positions)
  shadow.checkout_staff_claims.assign(model.checkout_staff_claims)
 var ok=shadow.place(_kind,cell.x,cell.y,_rotation,[] if _context==Context.DECORATE else actors)
 var plan={"ok":ok,"error":shadow.last_error,"issue":shadow.last_placement_issue.duplicate(true)}
 if ok:
  plan.merge({
   "items":shadow.items,"groups":shadow.dining_sets,
   "coins":shadow.coins,"next_id":shadow._next_item_id,
   "decoration_purchases":shadow.decoration_purchases,
   "checkout_pending":shadow.included_checkout_pending,"register_unplaced":shadow.register_unplaced,
   "bin_pending":shadow.included_bin_pending,"event":shadow.last_event,
   "cashiers":shadow.cashiers,
   "cashier_count":shadow.duty_counts.get("cashier",0),
   "cashier_target":shadow.duty_targets.get("cashier",0),
  })
 return _with_entrance(shadow,plan)

func commit(model,receipt:Dictionary,actors:Array=[])->bool:
 if _state.is_empty() or stamp(model,actors)!=_state:return model._fail("Placement changed · review the floor again")
 if not is_same(receipt,_receipt):return model._fail("Placement belongs to another preview")
 var plan:Dictionary=_plan_result
 if not bool(plan.get("ok",false)):
  model.last_placement_issue=plan.get("issue",{}).duplicate(true)
  return model._fail(str(plan.get("error","Invalid placement")))
 if _action>=Action.WALL_PLACE:
  for key in ["built_walls","wall_attachments"]:model.get(key).assign(plan[key].duplicate(true))
  for key in ["_next_wall_id","_next_attachment_id","coins","last_event"]:model.set(key,plan[key])
  model.decoration_build_purchases=plan.decoration_build_purchases.duplicate(true)
  model.last_error="";model._notify()
 elif _action in [Action.STORE,Action.PLACE_FROM_STORAGE]:
  var live={}
  for item in model.items:live[int(item.id)]=item
  var next_items:Array[Dictionary]=[]
  for item in plan.items:next_items.append(live[int(item.id)] if live.has(int(item.id)) else item.duplicate(true))
  model.items.assign(next_items);model.dining_sets.assign(plan.groups.duplicate(true))
  model.storage=plan.storage.duplicate(true);model.storage_used=bool(plan.storage_used)
  model.register_unplaced=bool(plan.register_unplaced);model.last_error="";model.last_event=plan.event;model._notify()
 elif _action==Action.SELL:
  var remaining={}
  for item in plan.items:remaining[int(item.id)]=true
  var kept:Array[Dictionary]=[]
  for item in model.items:
   if remaining.has(int(item.id)):kept.append(item)
  model.items.assign(kept);model.dining_sets.assign(plan.groups)
  model.coins=int(plan.coins);model.decoration_purchases=plan.decoration_purchases.duplicate(true)
  model.register_unplaced=bool(plan.register_unplaced);model.last_error="";model.last_event=plan.event;model._notify()
 elif _id>=0:
  if not Motion.commit(model,plan):return false
 else:
  # Preserve existing dictionaries referenced by service jobs; append only
  # validated purchases, never publish the planner's cloned old furniture.
  for item in plan.items:
   if int(item.id)>=model._next_item_id:model.items.append(item.duplicate(true))
  model.dining_sets.assign(plan.groups.duplicate(true))
  model.decoration_purchases=plan.decoration_purchases.duplicate(true)
  model.coins=int(plan.coins)
  model._next_item_id=int(plan.next_id)
  model.included_checkout_pending=bool(plan.checkout_pending)
  model.register_unplaced=bool(plan.register_unplaced)
  model.included_bin_pending=bool(plan.bin_pending)
  model.last_error=""
  model.last_event=str(plan.event)
  if _kind=="register":
   model.cashiers=int(plan.cashiers)
   model.duty_counts["cashier"]=int(plan.cashier_count)
   model.duty_targets["cashier"]=int(plan.cashier_target)
  model._notify()
 invalidate()
 return true

func invalidate():
 _state=[];_key=[];_receipt={};_plan_result={};_kind="";_id=-1;_rotation=0;_source=Source.SHOP;_stored_id=-1
