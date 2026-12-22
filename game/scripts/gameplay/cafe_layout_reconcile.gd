extends RefCounted
## One Apply/retry transaction over existing service records. No runtime owner,
## allocator, timer or new actor/order ledger lives here.
const CafeModel=preload("res://scripts/core/cafe_model.gd")
const Hold=preload("res://scripts/persistence/cafe_layout_hold.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const NONE=Vector2i(-100,-100)
static func _state(model,snapshot:Dictionary)->Dictionary:
 var result={"customers":model.customers.duplicate(true),"service":snapshot.duplicate(true),"next_customer_id":model._next_customer_id,"arrival_elapsed":model._arrival_elapsed,"walking_customer_id":model._walking_customer_id,"next_checkout_ticket":model.next_checkout_ticket,"checkout_format":Contract.CHECKOUT_FORMAT,"layout_motion_format":Contract.LAYOUT_MOTION_FORMAT}
 if snapshot.has("layout_hold"):result.layout_hold_format=Hold.FORMAT
 return result
static func _copy(model):
 var shadow=model.get_script().new();var state={}
 for key in model.DECORATION_STATE:state[key]=model.get(key)
 shadow._copy_decoration_state(state);shadow.catalog=model.catalog.duplicate(true)
 shadow.review_policy=model.review_policy
 shadow.decoration_session_active=false
 return shadow
static func _refs(node:Dictionary)->Array:
 var result=[]
 for pair in node.parts:
  for field in pair.fields:
   var id=int(pair.value.get(field,-1))
   if id>=0 and id not in result:result.append(id)
 return result
static func _nodes(state:Dictionary)->Array:
 var nodes=[];var records=Hold._map(state.service.records,"guest_id")
 for guest in state.customers:
  nodes.append({"kind":"guest","id":int(guest.id),"parts":[{"value":guest,"fields":Hold.GUEST_FIELDS},{"value":records[int(guest.id)],"fields":Hold.RECORD_FIELDS}]})
 for index in state.service.staff.size():nodes.append({"kind":"staff","id":index,"parts":[{"value":state.service.staff[index],"fields":Hold.STAFF_FIELDS}]})
 for dish in state.service.get("dishwashing",{}).get("dishes",[]):nodes.append({"kind":"dish","id":int(dish.id),"parts":[{"value":dish,"fields":["sink_id"]}]})
 for mess in state.service.get("floor_tasks",{}).get("messes",[]):nodes.append({"kind":"floor","id":int(mess.id),"parts":[{"value":mess,"fields":Hold.FLOOR_FIELDS}]})
 return nodes
static func _groups(nodes:Array)->Array:
 var groups=[];var remaining=nodes.duplicate()
 while not remaining.is_empty():
  var group=[remaining.pop_front()];var cursor=0
  while cursor<group.size():
   var current=group[cursor];cursor+=1;var refs=_refs(current)
   for index in range(remaining.size()-1,-1,-1):
    var other=remaining[index];var linked=false
    for id in _refs(other):
     if id in refs:linked=true;break
    for pair in [[current,other],[other,current]]:
     if pair[0].kind=="staff":
      var worker=pair[0].parts[0].value
      linked=linked or (pair[1].kind=="guest" and int(worker.get("job_guest_id",-1))==pair[1].id)
      linked=linked or (pair[1].kind=="dish" and worker.job_kind=="wash" and int(worker.get("job_dish_id",-1))==pair[1].id)
      linked=linked or (pair[1].kind=="floor" and worker.job_kind=="floor" and int(worker.get("job_mess_id",-1))==pair[1].id)
     if pair[0].kind=="guest" and pair[1].kind=="dish":linked=linked or int(pair[0].parts[1].value.get("dish_id",-1))==pair[1].id
    if linked:group.append(other);remaining.remove_at(index)
  groups.append(group)
 return groups
# Independent postings narrow candidate edges; queue order is authoritative.
# A posting can be consumed once: all its unseen nodes are admitted together.
static func _indexed_groups(nodes:Array)->Array:
 var groups=[];var by_ref={};var refs=[];var by_kind={};var direct=[]
 for at in nodes.size():
  var n:Dictionary=nodes[at];var keys=_refs(n);refs.append(keys);direct.append([])
  var type:String=n.kind
  if not by_kind.has(type):by_kind[type]={}
  if not by_kind[type].has(n.id):by_kind[type][n.id]=[]
  by_kind[type][n.id].append(at)
  for id in keys:
   if not by_ref.has(id):by_ref[id]=[]
   by_ref[id].append(at)
 for at in nodes.size():
  var n:Dictionary=nodes[at];var attach=[]
  if n.kind=="staff":
   var w=n.parts[0].value
   attach.append_array(by_kind.get("guest",{}).get(int(w.get("job_guest_id",-1)),[]))
   if w.job_kind=="wash":attach.append_array(by_kind.get("dish",{}).get(int(w.get("job_dish_id",-1)),[]))
   if w.job_kind=="floor":attach.append_array(by_kind.get("floor",{}).get(int(w.get("job_mess_id",-1)),[]))
  elif n.kind=="guest":
   attach.append_array(by_kind.get("dish",{}).get(int(n.parts[1].value.get("dish_id",-1)),[]))
  for other in attach:
   direct[at].append(other);direct[other].append(at)
 var done=PackedByteArray();done.resize(nodes.size())
 for at in nodes.size():
  if done[at]:continue
  var indices:Array=[at];var group:Array=[nodes[at]];var cursor=0;done[at]=1
  while cursor<indices.size():
   var next=[];var item:int=indices[cursor];cursor+=1
   for id in refs[item]:
    if not by_ref.has(id):continue
    for ordinal in by_ref[id]:
     if not done[ordinal]:done[ordinal]=1;next.append(ordinal)
    by_ref.erase(id)
   for ordinal in direct[item]:
    if not done[ordinal]:done[ordinal]=1;next.append(ordinal)
   next.sort();next.reverse()
   for ordinal in next:indices.append(ordinal);group.append(nodes[ordinal])
  groups.append(group)
 return groups
static func _floor(model,cell:Vector2i)->bool:
 return model.staff_floor_owned(cell) and model._walkable(cell)
static func _point_clear(model,point:Vector2)->bool:
 return model._furniture_body_error(model.items,[point])=="" and model._opening_body_error(model.built_walls,model.wall_attachments,[point])==""
static func _on_final_seat_leg(model,guest:Dictionary,seat:Dictionary,position:Vector2,reachable:Dictionary)->bool:
 if guest.phase!="arriving" or guest.route.is_empty() or int(guest.route_index)!=guest.route.size()-1:return false
 var target:Vector2=model.cell_center(Vector2i(seat.x,seat.z))
 if guest.route[-1]!=target or guest.service_cell not in model.chair_egress_cells(int(seat.id),int(guest.table_id),reachable):return false
 var approach:Vector2=model.cell_center(guest.service_cell)
 if not position.is_equal_approx(Geometry2D.get_closest_point_to_segment(position,approach,target)):return false
 # Walking into the assigned chair is intentional; other furniture and openings still count.
 var others=model.items.filter(func(item):return int(item.id)!=int(seat.id))
 return model._furniture_body_error(others,[position])=="" and model._opening_body_error(model.built_walls,model.wall_attachments,[position])==""
static func _usable(model,item:Dictionary,reachable:Dictionary)->bool:
 if item.is_empty():return false
 var cell=Vector2i(int(item.x),int(item.z));var kind=str(item.kind)
 if kind in ["chair","bench"]:return true # The dining pair checks its own egress.
 if kind=="table":return model.table_service_cells(item).any(func(at):return reachable.has(at))
 if kind=="bin":return model.bin_service_cells(item).any(func(at):return reachable.has(at))
 var faces=[model.workface_cell(item)]
 if kind in ["register"]:faces.append(cell*2-faces[0])
 for at in faces:
  if not _floor(model,at) or not reachable.has(at) or model.edge_blocked(cell,at):return false
 return true
# Transaction-local only. The validated shadow keeps layout, reachable
# cells and catalog fixed. Accept may change guest seat links, so only
# cached table sides need invalidation when their input actually changes.
class ApplyGeometry:
 extends RefCounted
 var first_items:Dictionary={}
 var floors:Dictionary={}
 var clearances:Dictionary={}
 var station_usable:Dictionary={}
 var table_usable:Dictionary={}
 var seats:Dictionary={}
 var bounds:Array[Rect2]=[]
 var solid_tiles:Dictionary={}
 var directed_route_segments:Dictionary={}
 var openings
 var radius_sq:float

 func _init(model):
  radius_sq=model.STAFF_PLACEMENT_RADIUS*model.STAFF_PLACEMENT_RADIUS
  openings=model.WallCollision.new(model.OpeningGeometry.installed_hosts(model.built_walls),model.built_walls,model.wall_attachments)
  for item in model.items:
   var id=int(item.id)
   if not first_items.has(id):first_items[id]=item
   var shape:Rect2i=model.furniture_bounds(item)
   bounds.append(Rect2(shape))
   # Same rotated footprints as CafeModel.item_at/_walkable; no stove
   # work tile, body radius, route smoothing or actor occupancy added.
   for tile in model._bounds_cells(shape):solid_tiles[tile]=true

 func staff_route_floor(model,cell:Vector2i)->bool:
  if not floors.has(cell):
   floors[cell]=model.staff_floor_owned(cell) and not solid_tiles.has(cell)
  return floors[cell]

 func route_segment_blocked(model,origin:Vector2,end:Vector2)->bool:
  var edge=Vector4(origin.x,origin.y,end.x,end.y)
  if directed_route_segments.has(edge):return directed_route_segments[edge]
  var blocked:bool=model.segment_blocked(origin,end)
  if directed_route_segments.size()<4096:directed_route_segments[edge]=blocked
  return blocked

 func point_clear(point:Vector2)->bool:
  if clearances.has(point):return clearances[point]
  var clear=true
  for rect in bounds:
   if point.distance_squared_to(point.clamp(rect.position,rect.end))<radius_sq:
    clear=false;break
  if clear:clear=not openings.touches_body(point)
  if clearances.size()<4096:clearances[point]=clear
  return clear

 func invalidate_moved_seats(group:Array,proposal:Dictionary):
  for index in group.size():
   if group[index].kind!="guest":continue
   var prior:Dictionary=group[index].parts[0].value
   var after:Dictionary=proposal.nodes[index].parts[0].value
   if int(prior.table_id)==int(after.table_id) and int(prior.chair_id)==int(after.chair_id):continue
   table_usable.clear()
   return

static func _apply_floor(model,cell:Vector2i,geometry:ApplyGeometry)->bool:
 return _floor(model,cell) if geometry==null else geometry.staff_route_floor(model,cell)

static func _apply_usable(model,item:Dictionary,reachable:Dictionary,geometry:ApplyGeometry)->bool:
 if geometry==null or item.is_empty():return _usable(model,item,reachable)
 var cache=geometry.table_usable if item.kind=="table" else geometry.station_usable
 # Include literal kind and placement, rather than assuming all input item
 # dictionaries are interchangeable just because their raw IDs are equal.
 var key:Array=[item.kind,int(item.id),int(item.x),int(item.z),int(item.get("rot",0))]
 if not cache.has(key):cache[key]=_usable(model,item,reachable)
 return cache[key]

static func _apply_pair_usable(model,group:Dictionary,reachable:Dictionary,geometry:ApplyGeometry)->bool:
 if geometry==null:return _pair_usable(model,group,reachable)
 var table_id=int(group.table_id);var seat_id=int(group.seat_id)
 var table:Dictionary=geometry.first_items.get(table_id,{})
 var seat:Dictionary=geometry.first_items.get(seat_id,{})
 if table.is_empty() or seat.is_empty() or not _apply_usable(model,table,reachable,geometry):return false
 # The stock negative-table route may consult current guests, so never
 # reuse its egress result. Real validated dining pairs use positive IDs.
 if table_id<0:return _pair_usable(model,group,reachable)
 # IDs are model ints, not a 32-bit cell coordinate; retain the full pair.
 var ids:Array=[table_id,seat_id]
 if not geometry.seats.has(ids):
  geometry.seats[ids]=not model.edge_blocked(Vector2i(table.x,table.z),Vector2i(seat.x,seat.z)) and not model.chair_egress_cells(seat_id,table_id,reachable).is_empty()
 return geometry.seats[ids]

static func _pair_usable(model,group:Dictionary,reachable:Dictionary)->bool:
 var table=model.get_item(int(group.table_id));var seat=model.get_item(int(group.seat_id))
 return not table.is_empty() and not seat.is_empty() and _usable(model,table,reachable) and not model.edge_blocked(Vector2i(table.x,table.z),Vector2i(seat.x,seat.z)) and not model.chair_egress_cells(int(seat.id),int(table.id),reachable).is_empty()
static func _nearest_floor(model,point:Vector2,reachable:Dictionary)->Vector2:
 var best=Vector2.INF;var distance=INF
 for cell in reachable:
  if not _floor(model,cell):continue
  var at=model.cell_center(cell);var next=point.distance_squared_to(at)
  if next<distance:best=at;distance=next
 return best
static func _path_valid(model,worker:Dictionary)->bool:
 var previous:Vector2=worker.pos
 for index in range(int(worker.index),worker.path.size()):
  var cell:Vector2i=worker.path[index]
  if not _floor(model,cell) or model.segment_blocked(previous,model.cell_center(cell)):return false
  previous=model.cell_center(cell)
 return true
static func _nearest_apply_floor(model,point:Vector2,reachable:Dictionary,geometry:ApplyGeometry)->Vector2:
 var best=Vector2.INF;var distance=INF
 for cell in reachable:
  if not _apply_floor(model,cell,geometry):continue
  var at=model.cell_center(cell);var next=point.distance_squared_to(at)
  if next<distance:best=at;distance=next
 return best
static func _apply_path_valid(model,worker:Dictionary,geometry:ApplyGeometry)->bool:
 var previous:Vector2=worker.pos
 for index in range(int(worker.index),worker.path.size()):
  var cell:Vector2i=worker.path[index]
  if not _apply_floor(model,cell,geometry):return false
  var next:Vector2=model.cell_center(cell)
  if geometry.route_segment_blocked(model,previous,next):return false
  previous=next
 return true
static func _guest_position(model,guest:Dictionary,old:Dictionary,old_hosts:Dictionary,reachable:Dictionary)->bool:
 var table=model.get_item(int(guest.table_id));var seat=model.get_item(int(guest.chair_id))
 if table.is_empty() or seat.is_empty():return false
 var seat_changed=Hold.descriptor(seat)!=Hold.descriptor(old_hosts[int(old.chair_id)])
 var checkout_changed=false;var position_changed=false
 var position=Vector2(float(guest.x),float(guest.z))
 if guest.get("checkout_cell",NONE)!=NONE:
  var register=model.get_item(int(guest.checkout_register_id));var previous=old_hosts[int(old.checkout_register_id)]
  checkout_changed=Hold.descriptor(register)!=Hold.descriptor(previous)
  var old_front=model.workface_cell(previous);var old_dir=old_front-Vector2i(previous.x,previous.z)
  var side=Vector2i(-old_dir.y,old_dir.x);var offset:Vector2i=old.checkout_cell-old_front;var rank=offset.x*side.x+offset.y*side.y
  var front=model.workface_cell(register);var direction=front-Vector2i(register.x,register.z)
  guest.checkout_cell=front+Vector2i(-direction.y,direction.x)*rank
  if not _floor(model,guest.checkout_cell):return false
  if str(guest.phase) in ["checkout_wait","paying"]:
   guest.x=float(guest.checkout_cell.x)+.5;guest.z=float(guest.checkout_cell.y)+.5
   if old_dir!=direction:guest.heading=Vector2(Vector2i(register.x,register.z)-guest.checkout_cell).normalized()
   guest.mobility={};guest.route=[];guest.route_index=0
 elif bool(guest.seated) and not bool(guest.dismounting):
  if seat_changed or not guest.get("mobility",{}).is_empty():
   guest.x=float(seat.x)+.5;guest.z=float(seat.z)+.5;guest.mobility={}
  var exits=model.chair_egress_cells(int(seat.id),int(table.id),reachable)
  if exits.is_empty():return false
  if guest.service_cell not in exits:guest.service_cell=exits[0]
 elif not bool(guest.get("exterior_exit",false)) and model.is_floor_owned(Vector2i(position.floor())) and (not _floor(model,Vector2i(position.floor())) or not _point_clear(model,position)) and not bool(guest.dismounting):
  if seat_changed or not _on_final_seat_leg(model,guest,seat,position,reachable):
   position=_nearest_floor(model,position,reachable)
   if not position.is_finite():return false
   guest.x=position.x;guest.z=position.y;position_changed=true
 if not guest.get("mobility",{}).is_empty():
  if model._layout_motion_geometry_error([guest],model.items,model.built_walls,model.owned_parcels,model.wall_attachments)!="":return false
 if str(guest.phase) in ["arriving","leaving","checkout_walk"]:
  var needs_route=seat_changed or checkout_changed or position_changed;var prior=Vector2(float(guest.x),float(guest.z))
  # A sealed start still belongs to the existing egress checks, not a new hold.
  var start=Vector2i(prior.floor());var obstructed=false
  for index in range(int(guest.route_index),guest.route.size()):
   if model.segment_blocked(prior,guest.route[index]):needs_route=true;break
   prior=guest.route[index]
   var cell:=Vector2i(prior.floor())
   if not reachable.has(start) or reachable.has(cell) or not model.is_floor_owned(cell):continue
   # An arrival deliberately finishes on its own chair, not on walkable floor.
   if guest.phase=="arriving" and index==guest.route.size()-1 and cell==Vector2i(seat.x,seat.z):continue
   if not model._walkable(cell):obstructed=true;break
  if needs_route or obstructed:
   if not model.reroute_guest(guest):return false
   # Keep the current subcell progress when the new first leg is already under way.
   if obstructed and guest.route.size()>1 and guest.route[0]==model.cell_center(start):
    if Geometry2D.get_closest_point_to_segment(position,guest.route[0],guest.route[1])==position:guest.route_index=1
   guest.elapsed=old.elapsed;guest.duration=old.duration
 return true
static func _turn_payment(model,old_hosts:Dictionary,proposed:Array)->Dictionary:
 for node in proposed:
  if node.kind!="staff":continue
  var worker=node.parts[0].value
  if worker.role!="cashier" or worker.job_kind!="take_payment" or worker.job_elapsed<=0:continue
  var item=model.get_item(int(worker.station_id))
  var prior=old_hosts.get(int(worker.station_id),{})
  if prior.is_empty() or item.is_empty() or item.rot==prior.rot or item.x!=prior.x or item.z!=prior.z:continue
  var guest={}
  for peer in proposed:
   if peer.kind=="guest" and peer.id==worker.job_guest_id:guest=peer.parts[0].value
  if guest.is_empty() or guest.phase!="paying" or guest.paid or guest.checkout_token!=worker.job_token or guest.checkout_register_id!=worker.station_id:continue
  # A settled payment pair turns with this one register, never across the room.
  var front:Vector2i=model.workface_cell(item);var rear:Vector2i=model.Checkout.rear(model,item)
  var previous:Vector2=model.cell_center(model.Checkout.rear(model,prior))
  if worker.pos.distance_to(previous)>=.03 or guest.checkout_cell!=front or front==rear:return {"ok":false}
  if not _point_clear(model,model.cell_center(rear)) or not _point_clear(model,model.cell_center(front)):return {"ok":false}
  for other in model.customers:
   if int(other.id)!=int(guest.id) and (Vector2i(floori(other.x),floori(other.z)) in [front,rear] or other.get("checkout_cell",NONE) in [front,rear]):return {"ok":false}
  for index in model.service_snapshot.staff.size():
   if index!=node.id and Vector2i(model.service_snapshot.staff[index].pos.floor()) in [front,rear]:return {"ok":false}
  worker.pos=model.cell_center(rear)
  return {"ok":true,"index":node.id}
 return {"ok":true}

static func _attempt(model,group:Array,old_hosts:Dictionary,used:Dictionary,loads:Dictionary,reserved:Dictionary,reachable:Dictionary,only_survivors:bool,geometry:ApplyGeometry=null)->Dictionary:
 var mapping={};var required={};var need_load={}
 for node in group:
  for id in _refs(node):required[id]=true
  if node.kind=="dish":
   var id=int(node.parts[0].value.sink_id);need_load[id]=int(need_load.get(id,0))+1
  if node.kind=="guest":
   var id=int(node.parts[1].value.get("dish_sink_id",-1))
   if id>=0:need_load[id]=int(need_load.get(id,0))+1
 for node in group:
  if node.kind!="guest":continue
  var guest=node.parts[0].value;var choice={}
  var old_table=int(guest.table_id);var old_seat=int(guest.chair_id)
  if mapping.has(old_table) or mapping.has(old_seat):
   if not mapping.has(old_table) or not mapping.has(old_seat):return {"ok":false}
   if not model.dining_sets.any(func(pair):return int(pair.table_id)==int(mapping[old_table]) and int(pair.seat_id)==int(mapping[old_seat])):return {"ok":false}
   continue
  var candidates=model.dining_sets.duplicate()
  candidates.sort_custom(func(a,b):return int(a.table_id)==int(guest.table_id) and int(b.table_id)!=int(guest.table_id))
  for pair in candidates:
   if only_survivors and (int(pair.table_id)!=int(guest.table_id) or int(pair.seat_id)!=int(guest.chair_id)):continue
   if used.has(int(pair.table_id)) or used.has(int(pair.seat_id)) or (reserved.has(int(pair.table_id)) and not required.has(int(pair.table_id))) or (reserved.has(int(pair.seat_id)) and not required.has(int(pair.seat_id))) or int(pair.table_id) in mapping.values() or not _apply_pair_usable(model,pair,reachable,geometry):continue
   choice=pair;break
  if choice.is_empty():return {"ok":false}
  mapping[int(guest.table_id)]=int(choice.table_id);mapping[int(guest.chair_id)]=int(choice.seat_id)
 for id in required:
  if mapping.has(id):continue
  if not old_hosts.has(id):return {"ok":false}
  var kind=model.service_kind(old_hosts[id].kind);var candidates=model.items.duplicate()
  candidates.sort_custom(func(a,b):return int(a.id)==id and int(b.id)!=id)
  var chosen=-1
  for item in candidates:
   if model.service_kind(item.kind)!=kind or (only_survivors and int(item.id)!=id) or not _apply_usable(model,item,reachable,geometry):continue
   if kind=="sink":
    var already=int(loads.get(int(item.id),0))-int(need_load.get(int(item.id),0))
    for old_id in mapping:
     if mapping[old_id]==int(item.id):already+=int(need_load.get(old_id,0))
    if already+int(need_load.get(id,0))>6:continue
   elif used.has(int(item.id)) or (reserved.has(int(item.id)) and not required.has(int(item.id))) or int(item.id) in mapping.values():continue
   chosen=int(item.id);break
  if chosen<0:return {"ok":false}
  mapping[id]=chosen
 # A visit with no assigned job still needs the unfinished service chain.
 # Waiting here prevents patience/departure from running after Apply removed
 # an unassigned stove or drink station. Existing allocators choose jobs
 # and stations after release; this probe creates no new bindings or claims.
 for node in group:
  if node.kind!="guest":continue
  var guest=node.parts[0].value;var record=node.parts[1].value;var needs=[]
  if not bool(record.get("meal_done",false)):
   if record.plate_owner in ["kitchen","station"]:needs.append("stove")
  if not bool(record.get("drink_done",false)) and record.drink_owner in ["beverage","station"]:needs.append("beverage")
  if str(guest.get("settlement_mode","legacy"))=="register" and not bool(guest.paid):needs.append("register")
  for kind in needs:
   var available=false
   for item in model.items:
    if model.service_kind(item.kind)!=kind or not _apply_usable(model,item,reachable,geometry):continue
    var id=int(item.id)
    if kind!="register" and id not in mapping.values() and (used.has(id) or (reserved.has(id) and not required.has(id))):continue
    available=true;break
   if not available:return {"ok":false}
 var proposed=group.duplicate(true)
 for index in proposed.size():
  var node=proposed[index]
  for part in node.parts:
   for field in part.fields:
    var id=int(part.value.get(field,-1))
    if mapping.has(id):part.value[field]=mapping[id]
  if node.kind=="guest":
   var old=group[index].parts[0].value if geometry!=null else group.filter(func(n):return n.kind=="guest" and n.id==node.id)[0].parts[0].value
   if not _guest_position(model,node.parts[0].value,old,old_hosts,reachable):return {"ok":false}
  elif node.kind=="floor":
   if not _apply_floor(model,node.parts[0].value.floor_cell,geometry) or not reachable.has(node.parts[0].value.floor_cell):return {"ok":false}
  elif node.kind=="staff":
   var worker=node.parts[0].value;var changed=false
   if not _apply_floor(model,Vector2i(worker.pos.floor()),geometry) or not reachable.has(Vector2i(worker.pos.floor())) or not (_point_clear(model,worker.pos) if geometry==null else geometry.point_clear(worker.pos)):
    var at=(_nearest_floor(model,worker.pos,reachable) if geometry==null else _nearest_apply_floor(model,worker.pos,reachable,geometry))
    if not at.is_finite():return {"ok":false}
    worker.pos=at;changed=true
   for field in Hold.STAFF_FIELDS:
    var old=group[index].parts[0].value if geometry!=null else group.filter(func(n):return n.kind=="staff" and n.id==node.id)[0].parts[0].value
    var id=int(old.get(field,-1))
    if id>=0:
     var item_id=int(worker[field])
     var item=model.get_item(item_id) if geometry==null else geometry.first_items.get(item_id,{})
     if Hold.descriptor(item)!=Hold.descriptor(old_hosts[id]):changed=true
   if changed or not (_path_valid(model,worker) if geometry==null else _apply_path_valid(model,worker,geometry)):
    worker.path=[];worker.index=0;worker.destination=NONE;worker.table_face_id=-1;worker.table_face_cell=Vector2i(-1,-1)
 var payment=_turn_payment(model,old_hosts,proposed)
 if not payment.ok:return {"ok":false}
 return {"ok":true,"nodes":proposed,"mapping":mapping,"loads":need_load,"payment":payment}
static func _held_refs(entry:Dictionary,fields:Array,hosts:Dictionary,hold:Dictionary,actual:Dictionary)->Dictionary:
 var refs={}
 for field in fields:
  var id=int(entry.get(field,-1))
  if id<0:continue
  if actual.has(id) and (fields!=Hold.GUEST_FIELDS or Hold.descriptor(actual[id])==Hold.descriptor(hosts[id])):continue
  refs[field]=id
  if not hold.hosts.any(func(host):return int(host.id)==id):hold.hosts.append(Hold.descriptor(hosts[id]))
 return refs
static func _hold_group(group:Array,hosts:Dictionary,hold:Dictionary,actual:Dictionary):
 for node in group:
  var value=node.parts[0].value
  match node.kind:
   "guest":hold.guests.append({"id":node.id,"token":node.parts[1].value.token,"guest":_held_refs(value,Hold.GUEST_FIELDS,hosts,hold,actual),"record":_held_refs(node.parts[1].value,Hold.RECORD_FIELDS,hosts,hold,actual)})
   "staff":hold.staff.append({"index":node.id,"refs":_held_refs(value,Hold.STAFF_FIELDS,hosts,hold,actual)})
   "dish":
    var refs=_held_refs(value,["sink_id"],hosts,hold,actual)
    hold.dishes.append({"id":node.id,"sink_id":int(refs.get("sink_id",-1))})
   "floor":hold.floor.append({"id":node.id,"token":value.token,"refs":_held_refs(value,Hold.FLOOR_FIELDS,hosts,hold,actual)})
static func _release_untouched_blocked_sweeps(model,service:Dictionary,prior_hold:Dictionary,reachable:Dictionary):
 var tasks=Hold._map(service.get("floor_tasks",{}).get("messes",[]),"id")
 var held_staff={};var held_floor={}
 for row in prior_hold.get("staff",[]):held_staff[int(row.index)]=true
 for row in prior_hold.get("floor",[]):held_floor[int(row.id)]=true
 for index in service.staff.size():
  var worker:Dictionary=service.staff[index]
  if worker.job_kind!="floor" or float(worker.job_elapsed)!=0.0 or held_staff.has(index):continue
  var step=int(worker.job_step)
  if step not in [0,1] or int(worker.station_id)!=-1 or int(worker.get("table_face_id",-1))!=-1:continue
  if int(worker.get("job_guest_id",-1))!=-1 or int(worker.get("job_dish_id",-1))!=-1:continue
  var id=int(worker.job_mess_id);var task:Dictionary=tasks.get(id,{})
  if task.is_empty() or held_floor.has(id) or int(task.token)!=int(worker.job_token):continue
  if task.trash_owner!="floor" or task.floor_spill or task.floor_cleaned or task.floor_debris!=("banana" if step==0 else "crumbs"):continue
  if not task.spill_cleaned or float(task.spill_remaining)!=0.0:continue
  if int(task.trash_staff_index)!=-1 or int(task.trash_target_id)!=-1:continue
  var cell:Vector2i=task.floor_cell
  # Reuse Apply's own blocked-floor predicate. A freed reservation lets
  # the unchanged floor task suspend without taking the cleaner with it.
  if _floor(model,cell) and reachable.has(cell):continue
  worker.merge({"job_guest_id":-1,"job_mess_id":-1,"job_dish_id":-1,"job_token":-1,
   "job_kind":"","job_step":0,"job_elapsed":0.0,"station_id":-1,
   "table_face_id":-1,"table_face_cell":Vector2i(-1,-1),
   "path":[],"index":0,"destination":NONE},true)
# A move preview builds a real route to the draft chair before Confirm. Validate
# old state against old hosts independently; never weaken the endpoint validator.
static func _split_dirty_seat_moves(model,original:Dictionary,prior_items:Array,codec)->Dictionary:
 var drafts={}
 if not model.decoration_session_active or original.has("layout_hold_format"):return {"ok":true,"drafts":drafts}
 var baseline=Hold._map(model._decoration_baseline.customers,"id")
 var old_hosts=Hold._map(prior_items,"id");var new_hosts=Hold._map(model.items,"id")
 for index in original.customers.size():
  var guest=original.customers[index]
  if codec._mobility_kind(guest)!="to_assigned_seat" or str(guest.phase)!="ordering":continue
  var old:Dictionary=baseline.get(int(guest.id),{})
  if old.is_empty() or not bool(old.get("seated",false)) or not old.get("mobility",{}).is_empty():continue
  var seat_id=int(guest.chair_id);var table_id=int(guest.table_id)
  if seat_id!=int(old.chair_id) or table_id!=int(old.table_id) or not old_hosts.has(seat_id) or not new_hosts.has(seat_id):continue
  if Hold.descriptor(old_hosts[seat_id])==Hold.descriptor(new_hosts[seat_id]):continue
  var has_debt=baseline.values().any(func(row):return int(row.table_id)==table_id and int(row.chair_id)==seat_id and model.is_table_cleanup_debt(row))
  if not has_debt:continue
  # This transaction preserves world position, identity, flags and timers. Only
  # the generated relocation fields may differ from the verified baseline.
  var normalized:Dictionary=guest.duplicate(true)
  for key in ["mobility","route","route_index","seated","waiting","service_cell"]:
   normalized[key]=old[key]
  if normalized!=old:return {"ok":false,"error":"Dirty-seat move changed non-motion state"}
  var error=codec._mobility_guest_error(guest,new_hosts)
  if error.is_empty():error=model._layout_motion_geometry_error([guest],model.items,model.built_walls,model.owned_parcels,model.wall_attachments)
  if not error.is_empty():return {"ok":false,"error":error}
  drafts[int(guest.id)]=guest
  original.customers[index]=old.duplicate(true)
 return {"ok":true,"drafts":drafts}

static func plan(model,prior_items:Array,snapshot:Dictionary)->Dictionary:
 # Hold retries have no open decoration draft and use the original scan.
 # Keep custom/derived model overrides on that same conservative path.
 return _plan(model,prior_items,snapshot,model.decoration_session_active and model.get_script()==CafeModel)

static func _plan(model,prior_items:Array,snapshot:Dictionary,indexed:bool)->Dictionary:
 var codec=Codec.new(model.workstation_roles());var original=_state(model,snapshot)
 var planned_moves=_split_dirty_seat_moves(model,original,prior_items,codec)
 if not planned_moves.ok:return {"ok":false,"error":"Before Apply: "+str(planned_moves.error)}
 var checked=codec.validate(codec.encode(original),prior_items,model.cooks,model.PHASES,Contract.LAYOUT_HOLD_VERSION if snapshot.has("layout_hold") else Contract.VERSION,model.staff_roster(),model.duty_counts)
 if not checked.ok:return {"ok":false,"error":"Before Apply: "+checked.error}
 var projected=Hold.project(checked.state,prior_items,codec) if snapshot.has("layout_hold") else {"ok":true,"state":checked.state,"items":prior_items}
 if not projected.ok:return projected
 var shadow=_copy(model);var state=projected.state
 for index in state.customers.size():
  var id=int(state.customers[index].id)
  if planned_moves.drafts.has(id):state.customers[index]=planned_moves.drafts[id]
 shadow.customers.assign(state.customers);shadow.service_snapshot=state.service
 var reachable=shadow._wall_reachable(shadow.built_walls,shadow.items,shadow.owned_parcels)
 if model.decoration_session_active:
  _release_untouched_blocked_sweeps(shadow,state.service,Hold.registry(snapshot),reachable)
 var nodes=_nodes(state)
 var groups=_indexed_groups(nodes) if indexed else _groups(nodes)
 var hosts=Hold._map(projected.items,"id")
 # Construct only after old-layout validation/projection has succeeded.
 var geometry:ApplyGeometry=ApplyGeometry.new(shadow) if indexed else null
 var turned=-1
 var used={};var loads={};var pending=[];var hold=Hold.empty();var reserved={}
 # Surviving bindings retain priority even when another host in their
 # component is missing. Replacements cannot steal a held owner's equipment.
 for node in nodes:
  for id in _refs(node):
   if not shadow.get_item(id).is_empty():reserved[id]=true
  var sink=-1
  if node.kind=="dish":sink=int(node.parts[0].value.sink_id)
  elif node.kind=="guest":sink=int(node.parts[1].value.get("dish_sink_id",-1))
  if sink>=0 and not shadow.get_item(sink).is_empty():loads[sink]=int(loads.get(sink,0))+1
 # All surviving components reserve first; later replacements cannot steal an
 # incumbent's table, plate host or workstation due to record ordering.
 for group in groups:
  var proposal=_attempt(shadow,group,hosts,used,loads,reserved,reachable,true,geometry)
  if not proposal.ok:pending.append(group);continue
  if geometry!=null:geometry.invalidate_moved_seats(group,proposal)
  _accept(group,proposal,used,loads,hosts)
  turned=proposal.payment.get("index",turned)
 for group in pending:
  # These routes were validated against the exact requested new chair. An
  # older held host or a substituted pair cannot own the new destination.
  if group.any(func(node):return node.kind=="guest" and planned_moves.drafts.has(node.id)):
   return {"ok":false,"error":"Keep the moved chair and its service stations reachable"}
  # Non-draft transactions still use their existing relocation/hold rules.

  var proposal=_attempt(shadow,group,hosts,used,loads,reserved,reachable,false,geometry)
  if proposal.ok:
   if geometry!=null:geometry.invalidate_moved_seats(group,proposal)
   _accept(group,proposal,used,loads,hosts)
   turned=proposal.payment.get("index",turned)
  else:_hold_group(group,hosts,hold,Hold._map(shadow.items,"id"))
 # A compatible ordinary edit keeps its existing client contract. Only use
 # the new envelope when actual holds or a layout requiring its explicit
 # geometry allowance prevent the complete original save preflight.
 if hold.guests.is_empty() and hold.staff.is_empty() and hold.dishes.is_empty() and hold.floor.is_empty():
  var ordinary=shadow.save_data()
  if not ordinary.is_empty():return {"ok":true,"customers":shadow.customers,"service":shadow.service_snapshot,"data":ordinary,"turned_payment":turned}
 state=Hold.detach(state,hold);shadow.customers.assign(state.customers);shadow.service_snapshot=state.service
 var data=shadow.save_data()
 if data.is_empty():return {"ok":false,"error":"Apply reconciliation: "+shadow.last_error}
 return {"ok":true,"customers":shadow.customers,"service":shadow.service_snapshot,"data":data,"turned_payment":turned}
static func _accept(group:Array,proposal:Dictionary,used:Dictionary,loads:Dictionary,hosts:Dictionary):
 for index in group.size():
  for part in group[index].parts.size():group[index].parts[part].value.merge(proposal.nodes[index].parts[part].value,true)
 for old_id in proposal.mapping:
  var id=int(proposal.mapping[old_id])
  if hosts[old_id].kind=="sink":
   var amount=int(proposal.loads.get(old_id,0))
   loads[old_id]=maxi(0,int(loads.get(old_id,0))-amount)
   loads[id]=int(loads.get(id,0))+amount
  else:used[id]=true
