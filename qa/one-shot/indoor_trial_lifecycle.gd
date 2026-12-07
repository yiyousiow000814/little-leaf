extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Start=preload("res://scripts/minimal_start.gd")
var checks:int=0
var failures:Array[String]=[]
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func tick(m):
 m._arrival_elapsed=0.0
 m.tick(.1)
func position(g:Dictionary)->Vector2:return Vector2(float(g.x),float(g.z))
func floor_owned(m,p:Vector2)->bool:return m.is_floor_owned(Vector2i(floori(p.x),floori(p.y)))
func row(m,id:int)->Dictionary:
 for g in m.visual_customers():
  if int(g.id)==id:return g
 return {}
func fixture()->Dictionary:
 var m=Model.new()
 Start.apply(m)
 m.indoor_trial_enabled=true
 m.first_guest_pending=false
 m.first_guest_start=Vector2.INF
 check(m.set_operating_open(true) and m._seating_pairs().size()==1,"single-pair public starter opens")
 m._spawn_walkers(1)
 for i in range(1200):
  tick(m)
  if m.customers.size()==1 and m.customers[0].seated:break
 if m.customers.size()!=1 or not m.customers[0].seated:
  check(false,"incumbent really arrives at the only seat");return {}
 var incumbent:int=m.customers[0].id
 m.cooks=0
 var waiter:int=m._next_customer_id
 m._spawn_walkers(1)
 for i in range(1000):
  tick(m)
  if not m.indoor_trial.is_empty() and m.indoor_trial.phase=="indoor_wait":break
 var g:=row(m,waiter)
 if g.is_empty() or g.phase!="indoor_wait":
  check(false,"second visitor reaches indoor hold while seat occupied");return {}
 check(floor_owned(m,position(g)) and not g.seated and g.table_id==-1 and g.chair_id==-1,"owned floor, no seat or dining claim")
 check(m.customers.size()==1 and int(m.customers[0].id)==incumbent,"incumbent retains ownership")
 return {"model":m,"incumbent":incumbent,"waiter":waiter}
func run():
 var xdg:=OS.get_environment("XDG_DATA_HOME")
 if xdg.is_empty() or not OS.get_user_data_dir().begins_with(xdg+"/"):
  printerr("Refusing non-synthetic profile");quit(2);return
 var f:=fixture()
 if not f.is_empty():
  var m=f.model;var waiter:int=f.waiter
  var held:=position(row(m,waiter))
  var unsafe="user://indoor-incompatible-test.json"
  check(not m.save(unsafe) and not FileAccess.file_exists(unsafe),"ordinary save fails without writing while waiting")
  m.customers[0].settlement_mode="legacy"
  m.cooks=1
  var seated:=false
  var stayed_inside:=true
  var unique:=true
  for i in range(2000):
   tick(m)
   var g:=row(m,waiter)
   if g.is_empty():stayed_inside=false;break
   if not floor_owned(m,position(g)):stayed_inside=false
   var duplicates:=0
   for body in m.visual_customers():
    if int(body.id)==waiter:duplicates+=1
   if duplicates!=1:unique=false
   if g.phase=="ordering" and bool(g.seated):seated=true;break
  check(seated and stayed_inside and unique,"natural vacancy promoted same waiting id directly to ordering without outdoor detour/duplicate")
 f=fixture()
 if not f.is_empty():
  var m=f.model;var waiter:int=f.waiter
  var original_coins:int=m.coins;var original_served:int=m.served
  m.indoor_trial.wait_seconds=m.OutsideQueue.WAIT_SECONDS-.05
  var started_exit:=false;var left_floor:=false;var retired:=false
  for i in range(1000):
   tick(m)
   var g:=row(m,waiter)
   if g.is_empty():retired=true;break
   if g.phase=="walk_out":started_exit=true
   if started_exit and not floor_owned(m,position(g)):left_floor=true
  check(started_exit and left_floor and retired,"timeout takes actual exit route and retires identity")
  check(m.coins==original_coins and m.served==original_served,"timed-out non-diner earned no reward")
 print("INDOOR_TRIAL_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
