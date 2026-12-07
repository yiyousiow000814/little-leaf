extends SceneTree
const PATH:="user://legacy-counter-roundtrip.json"
const RECEIPT:="user://legacy-counter-expected.json"
class Fixture extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true
  if OS.get_cmdline_user_args()[0]=="read":
   assert(model.load_save(PATH),model.last_error)
  else:
   fresh_start=true
   MinimalStart.apply(model)
var game:Fixture
var failures:=0
var checks:=0
var payments:Array=[]
func _initialize():run.call_deferred()
func expect(ok:bool,label:String):
 checks+=1
 if not ok:
  failures+=1
  printerr("FAIL ",label)
func tick():
 game.model._arrival_elapsed=0.0
 game._tick_live_service(.05)
 game._animate_staff(.05)
func find_counter():
 for record in game.service_guests.values():
  if record.plate_owner=="counter" and int(record.plate_target_id)>0:return record
 return {}
func write():
 var m=game.model
 m.first_guest_pending=false
 m.first_guest_start=Vector2.INF
 expect(m.set_operating_open(true),"old stock opens")
 m._spawn_walkers(1)
 var stage:Dictionary={}
 for i in range(5000):
  tick()
  stage=find_counter()
  if not stage.is_empty() and bool(stage.meal_ready):break
 expect(not stage.is_empty(),"stock does a real plate deposit on original pass")
 if stage.is_empty():return
 var item:Dictionary=m.get_item(int(stage.plate_target_id))
 expect(item.kind=="counter" and not bool(stage.guest.paid),"checkpoint is unpaid with plate on physical counter")
 m.service_snapshot=game._service_save_snapshot()
 expect(m.save(PATH),"stock persists active service snapshot: "+m.last_error)
 var out:=FileAccess.open(RECEIPT,FileAccess.WRITE)
 expect(out!=null,"write separate synthetic assertion-only receipt")
 if out!=null:
  out.store_string(JSON.stringify({"guest_id":stage.guest.id,"token":stage.token,"counter_id":item.id,"earned":m.total_earned,"served":m.served,"payment":m.MEAL_PAYMENT}))
  out.close()
func read():
 var m=game.model
 var receipt=JSON.parse_string(FileAccess.get_file_as_string(RECEIPT))
 expect(receipt is Dictionary,"cold fixture can read independent expected result")
 if not receipt is Dictionary:return
 var gid=int(receipt.guest_id)
 var record:Dictionary=game.service_guests.get(gid,{})
 expect(not record.is_empty(),"same guest has restored service record")
 if record.is_empty():return
 expect(record.plate_owner=="counter" and int(record.plate_target_id)==int(receipt.counter_id) and int(record.token)==int(receipt.token),"counter owner, target and service token retained")
 expect(m.total_earned==int(receipt.earned) and m.served==int(receipt.served),"cold load does not pay early")
 var seen_staff:=false
 var seen_table:=false
 var same_token:=true
 for i in range(6500):
  tick()
  var current:Dictionary=game.service_guests.get(gid,{})
  if not current.is_empty():
   same_token=same_token and int(current.token)==int(receipt.token)
   if current.plate_owner=="staff":seen_staff=true
   if current.plate_owner=="table":seen_table=true
  if payments.size()>0:break
 expect(seen_staff and seen_table and same_token,"same counter plate passed through waiter to table without rewiring token")
 for i in range(300):tick()
 expect(payments==[[gid,int(receipt.payment)]],"checkout emits guest payment once")
 expect(m.total_earned==int(receipt.earned)+int(receipt.payment) and m.served==int(receipt.served)+1,"settlement adds exactly one meal and correct earnings")
func run():
 var args:=OS.get_cmdline_user_args()
 if args.size()!=1 or args[0] not in ["write","read"] or not "counter-legacy-saveguard" in OS.get_user_data_dir():
  printerr("require write|read and isolated counter-legacy-saveguard data directory");quit(2);return
 seed(41055)
 game=Fixture.new()
 root.add_child(game)
 game.set_process(false)
 game.cafe_intro.finish()
 game.model.meal_completed.connect(func(id:int,amount:int):payments.append([id,amount]))
 if args[0]=="write":write()
 else:read()
 print("COUNTER_LEGACY_RESULT mode=",args[0]," checks=",checks," failures=",failures)
 game.queue_free()
 game=null
 await process_frame
 quit(0 if failures==0 else 1)

