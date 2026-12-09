extends SceneTree
## Physical placement and runtime station usability remain separate.
const Guide=preload("res://scripts/rendering/cafe_workface_guidance.gd")
const Model=preload("res://scripts/core/cafe_model.gd")
const StockMain=preload("res://scripts/main.gd")
class TestMain extends "res://scripts/main.gd":
 var saves=0
 var probe_claimed:Array=[]
 var probe_faces:Array=[]
 var probe_snapshot=false
 var probe_seen:Array=[]
 func _staff_idle_cell(index:int,claimed:Array,allow_home:bool=true)->Vector2i:
  if probe_snapshot:
   probe_claimed.append(Vector2i(40,41));probe_faces.clear()
   probe_seen=claimed.duplicate()
   claimed.clear()
   return Vector2i(2,3)
  return super._staff_idle_cell(index,claimed,allow_home)
 func _load_startup():save_writes_suppressed=true;fresh_start=true;MinimalStart.apply(model)
 func _save():saves+=1;return true
var checks=0;var failures=[]
func check(ok,label):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func inspect_live_idle_constraints(game):
 game._refresh_idle_homes()
 var free=[]
 for z in range(game.model.depth):
  for x in range(1,game.model.width):
   var cell=Vector2i(x,z)
   if game._is_station_workface(cell) or not game._idle_cell_clear(cell,1,[]):continue
   if game.staff_states.any(func(peer):return peer.idle_home_cell==cell):continue
   if not game._static_service_path(Model.ENTRY_LANDING,cell).is_empty():free.append(cell)
 check(free.size()>=2,"synthetic layout has two reachable idle destinations")
 if free.size()<2:return
 var from:Vector2i=free[0];var home:Vector2i=free[1]
 var worker=game.staff_states[1];worker.pos=game.model.cell_center(from);worker.idle_home_cell=home;worker.idle_return_delay=.01
 check(game._staff_idle_cell(1,[])==from,"positive home delay keeps the valid current cell")
 var revision=game.model.revision
 game.model.customers.append({"id":99001,"phase":"checkout_wait","checkout_cell":from})
 check(game.model.revision==revision and game._staff_idle_cell(1,[])!=from,"live checkout claim excludes current cell without a revision change")
 game.model.customers.pop_back()
 check(game.model.revision==revision and game._staff_idle_cell(1,[])==from,"removing a live checkout claim restores current-cell eligibility")
 game.model.items.append({"id":99002,"kind":"plant","x":home.x,"z":home.y,"rot":0})
 worker.idle_return_delay=0.0
 check(game._staff_idle_cell(1,[])==from and worker.idle_return_delay==1.5,"blocked home resets return delay before choosing current cell")
 check(game._static_service_path(from,home).is_empty(),"geometry mutation invalidates the previously reachable home path")
 game.model.items.pop_back();worker.idle_return_delay=0.0
 check(game._staff_idle_cell(1,[])==home and not game._static_service_path(from,home).is_empty(),"geometry reversal restores home priority and reachability")
 worker.idle_return_delay=.01
 check(game._staff_idle_cell(1,[])==from,"current cell remains preferred before delay reaches zero")
 worker.idle_return_delay=0.0
 check(game._staff_idle_cell(1,[])==home,"home wins immediately when delay crosses zero")
 worker.idle_return_delay=1.5
 var peer=game.staff_states[2];var peer_home=peer.idle_home_cell;peer.idle_home_cell=from
 check(game._staff_idle_cell(1,[])!=from,"live peer-home change excludes current cell")
 peer.idle_home_cell=peer_home
 check(game._staff_idle_cell(1,[])==from,"removing peer-home reservation restores current cell")
 for reservation in [[[],[from]],[[],[home]],[[from],[home,from]],[[],[]]]:
  for allow_home in [true,false]:
   worker.idle_return_delay=0.0
   var old=game._staff_idle_cell(1,reservation[0]+reservation[1],allow_home)
   var delay=float(worker.idle_return_delay)
   worker.idle_return_delay=0.0
   var actual=game._staff_idle_cell_with_workfaces(1,reservation[0],allow_home,reservation[1])
   check(actual==old and float(worker.idle_return_delay)==delay,"split membership preserves destination and idle-return write")

func inspect_idle_snapshot_override(game):
 var claimed=[Vector2i(2,1)];var faces=[Vector2i(3,1)]
 game.probe_claimed=claimed;game.probe_faces=faces;game.probe_snapshot=true
 check(game._idle_destination_from_workfaces(1,claimed,faces)==Vector2i(2,3),"derived idle selector remains dispatched")
 game.probe_snapshot=false
 check(game.probe_seen==[Vector2i(2,1),Vector2i(3,1)],"synchronous mutation cannot change derived selector's detached snapshot")
 check(claimed==[Vector2i(2,1),Vector2i(40,41)] and faces.is_empty(),"mutating the derived snapshot does not clear source claims")

func stock_idle_fixture():
 var game=StockMain.new();game.save_writes_suppressed=true;game.MinimalStart.apply(game.model)
 game.model.items.clear();game.model.revision+=1
 var start=Vector2i(6,5)
 for _i in range(2):
  game._add_staff("waiter",game.model.cell_center(start))
  var staff=game.staff_states[-1]
  staff.on_duty=false;staff.idle_home_id=-1;staff.idle_home_cell=Vector2i(-1,-1)
 # Pin the already settled homes, not navigation or the route cache.
 game.idle_home_revision=game.model.revision;game.idle_home_count=game.staff_states.size()
 game._reset_static_service_routes(hash(game.model.navigation_signature()))
 return game

func release_stock_idle_fixture(game):
 game.people.free();game.ui.free();game.free()

func inspect_stock_idle_sweep():
 var base=stock_idle_fixture();var game=stock_idle_fixture();var split=stock_idle_fixture()
 var start=Vector2i(6,5)
 var valid=game.get_script()==StockMain and game.model.get_script()==Model and game.staff_states.size()==2
 check(valid and game._staff_walkable(start),"exact Main/Model fixture starts with two staff on an open cell")
 if valid and game._staff_walkable(start):
  var first=base._staff_idle_cell(0,[])
  var expected=base._staff_idle_cell(1,[first])
  var key=Vector4i(start.x,start.y,expected.x,expected.y)
  var expected_path=base._staff_route(1,expected)
  check(first==start and expected!=first and not expected_path.is_empty() and base.static_service_paths.has(key),
   "detached oracle forces real idle fallback and materializes a nonempty route")
  game._animate_staff(0.0,true)
  check(game.staff_states[0].job_kind=="" and game.staff_states[1].job_kind=="" and game.staff_states[0].destination==first
   and game.staff_states[1].destination==expected and game.staff_states[1].path==expected_path,
   "exact targetless movement sweep preserves both selected destinations and route")
  check(game.static_service_paths==base.static_service_paths and game.static_service_missed_origins==base.static_service_missed_origins,
   "exact targetless movement sweep preserves static route cache writes")
  var actual=split._idle_destination_from_workfaces(1,[],[first])
  check(actual==expected and split.static_service_paths.has(key) and split.static_service_paths[key]==base.static_service_paths[key],
   "exact split path honors an exclusion found only in the second array and records the selected route")
  var dropped=stock_idle_fixture()
  var without_faces=dropped._staff_idle_cell(1,[])
  check(without_faces==first and without_faces!=expected and actual!=without_faces,
   "known route fails the counterexample if the fast selector drops its workface array")
  release_stock_idle_fixture(dropped)
 release_stock_idle_fixture(base);release_stock_idle_fixture(game);release_stock_idle_fixture(split)

# The candidate's exact-type guard keeps this no-override reference on
# the detached concatenation path. Both arms otherwise run the real scene.
class DetachedMain extends "res://scripts/main.gd":
 pass
const FloorTasks=preload("res://scripts/gameplay/cafe_floor_tasks.gd")
const EditPlan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const RuntimeCodec=preload("res://scripts/persistence/cafe_runtime_codec.gd")

func confirm_litter_bytes(entry)->String:
 return JSON.stringify(RuntimeCodec.new().encode(entry))

func confirm_motion_state(game,index:int)->Array:
 var row:Dictionary=game.staff_states[index]
 var memo=[]
 for key in ["work_endpoint","validated_route_signature","work_route_key","work_route_lengths","work_wait_seconds","pass_validation","pass_search"]:
  memo.append([key,row.has(key),row.get(key)])
 return [game._current_service_snapshot(),row.destination,row.path,row.index,row.art_action,memo,
  game.static_service_paths,game.static_service_trees,game.static_service_missed_origins,
  game.model._navigation_signature,game.model.coins].duplicate(true)

func run_paid_confirm_idle(game)->Array:
 var model=game.model
 for row in game.staff_states:row.node.queue_free()
 game.staff_states.clear()
 model.reset_new();model.ensure_basic_bin();model.operating_open=false
 model.customers.clear();game.service_guests.clear();game.floor_tasks=FloorTasks.new(game)
 game.dishwashing.dishes.clear();game.dishwashing.completed=0;game._update_people()
 var index=-1
 for i in game.staff_states.size():
  var row:Dictionary=game.staff_states[i]
  game._clear_service_job(row);row.path.clear();row.index=0
  row.destination=Vector2i(-100,-100);row.on_duty=true;row.duty_pending=false
  if index<0 and row.role=="cleaner":index=i
 if index<0:return []
 var cleaner:Dictionary=game.staff_states[index]
 cleaner.pos=Vector2(4.5,5.5)
 var cell=Vector2i(4,6)
 var first=game.floor_tasks.spawn(cell,"banana")
 if first<=0:return []
 game.floor_tasks.assign(cleaner,index)
 if cleaner.job_kind!="floor" or int(cleaner.job_mess_id)!=first or float(cleaner.job_elapsed)!=0.0:return []
 var original=confirm_litter_bytes(game.floor_tasks.messes[first])
 var actors=game.interaction._staff_positions()
 var wallet:int=model.coins
 var price:int=model.price_of("plant")
 game._toggle_edit()
 if not game.editing or not model.decoration_session_active:return []
 var plan=EditPlan.new()
 var placement=plan.prepare(model,"plant",-1,0,cell,actors,EditPlan.Context.DECORATE)
 if not placement.ok or not plan.commit(model,placement,actors) or price<=0 or model.coins!=wallet-price:return []
 game._toggle_edit()
 if game.editing or model.decoration_session_active or model.item_at(cell.x,cell.y).get("kind")!="plant":return []
 cleaner=game.staff_states[index]
 if cleaner.job_kind!="" or not cleaner.path.is_empty() or model.layout_held("staff",index) or not model.layout_held("floor",first):return []
 for key in ["work_endpoint","validated_route_signature","work_route_key","work_route_lengths","work_wait_seconds"]:
  if cleaner.has(key):return []
 var samples=[confirm_motion_state(game,index)]
 if not game._service_target(cleaner).is_empty():return []
 game.animation_time+=.05;game._animate_staff(.05)
 if cleaner.job_kind!="" or cleaner.destination==Vector2i(-100,-100) or game.floor_tasks.completed!=0:return []
 if not game.floor_tasks.messes.has(first) or confirm_litter_bytes(game.floor_tasks.messes[first])!=original:return []
 samples.append(confirm_motion_state(game,index))
 var second=game.floor_tasks.spawn(Vector2i(2,5),"crumbs")
 if second<=0:return []
 for i in range(350):
  game._tick_live_service(.1);game.animation_time+=.1;game._animate_staff(.1)
  samples.append(confirm_motion_state(game,index))
  if not game.floor_tasks.messes.has(second):break
 if game.floor_tasks.messes.has(second) or game.floor_tasks.completed!=1 or not game.floor_tasks.messes.has(first):return []
 if confirm_litter_bytes(game.floor_tasks.messes[first])!=original or model.coins!=wallet-price:return []
 return samples

func inspect_paid_confirm_idle_arm(game,detached:bool)->Array:
 root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.cafe_intro.set_process(false);game.cafe_intro.finish();game.set_music_enabled(false)
 var real=game.model.get_script()==Model and game.save_writes_suppressed and "--fresh-review" in OS.get_cmdline_user_args()
 real=real and (game.get_script()==DetachedMain if detached else game.get_script()==StockMain)
 check(real,"paid Confirm fixture uses real Model and the intended selector branch under synthetic boot")
 var observations=run_paid_confirm_idle(game) if real else []
 check(observations.size()>2,"paid Confirm releases the untouched sweep, takes idle, and completes exactly the next reachable litter")
 check(not FileAccess.file_exists(game.SAVE_FILE),"paid Confirm writes no regular startup save")
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 return observations

func _initialize():run.call_deferred()
func run():
 var m=Model.new();m.items.clear();m.dining_sets.clear();m.customers.clear();m.coins=100000
 check(m.place("plant",5,4),"decorative blocker places")
 var before=[m.items.duplicate(true),m.coins,m.revision,m._next_item_id]
 check(m.can_place("stove",5,3,-1,0),"physically clear blocked stove preview is allowed")
 check(before==[m.items,m.coins,m.revision,m._next_item_id],"rejected preview is pure")
 check(m.place("stove",5,3,0),"physically valid blocked stove commits")
 var stove=m.items[-1]
 check(m.layout_access_issues().size()==1 and m.layout_access_issues()[0].item_id==stove.id,"blocked stove remains locatable")
 check(not m._sale_station_usable_in(stove,m.items,m._sale_reachable_in(m.items)),"blocked stove is unavailable to work")
 check(not m.can_place("plant",5,3),"physical overlap remains invalid")
 check(not m.can_place("stove",99,99),"ownership remains enforced")
 check(m.can_place("plant",m.ENTRY_LANDING.x,m.ENTRY_LANDING.y),"empty idle entrance remains physically placeable")
 check(m.save("user://decorative-stove.json"),"blocked decorative layout saves")
 var restored=Model.new();check(restored.load_save("user://decorative-stove.json"),"blocked decorative layout reloads")
 check(restored.layout_access_issues().size()==1,"restored blocked stove still has decorate guidance")
 var wall_model=Model.new();wall_model.items.clear();wall_model.dining_sets.clear();wall_model.customers.clear();wall_model.coins=100000
 check(wall_model.place("stove",5,3,0),"wall obstruction fixture places stove")
 check(wall_model.place_wall("x",5,4),"body-free wall may block operational access")
 check(wall_model.layout_access_issues().size()==1,"wall obstruction is still described in decorate")
 check(wall_model.place("stove",11,8,0),"owned stove footprint may face unusable working space")
 for kind in ["beverage","sink","counter","register"]:
  var test=Model.new();test.items.clear();test.dining_sets.clear();test.customers.clear();test.coins=100000
  test.place("plant",5,4)
  check(test.can_place(kind,5,3,-1,0),"appliance physical fit is independent of service access: "+kind)
 var game=TestMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 var live_stove={}
 for item in game.model.items:
  if item.kind=="stove":live_stove=item;break
 var face=game.model.workface_cell(live_stove)
 for staff in game.staff_states:staff.pos=Vector2(1.5,7.5)
 check(game.model.place("plant",face.x,face.y),"clear stove-side footprint commits without an access veto")
 game._rebuild_furniture();game.editing=true;game.selected_id=int(live_stove.id)

 check(game.model.layout_access_issues().size()==1 and int(game.model.layout_access_issues()[0].item_id)==int(live_stove.id),"structural validation identifies blocked stove")
 check(Guide.describe(game).size()==1 and not Guide.describe(game)[0].clear,"selected blocked stove retains operational diagnosis")
 var chef=game.staff_states[0]
 chef.blocked_reason="Stove front blocked · make space in Decorate";chef.art_block_reason=chef.blocked_reason;chef.blocked_target_id=live_stove.id
 game.editing=false
 check(Guide.blocked_station(game).is_empty(),"play hides stove locate badge")

 check(Guide.describe(game).is_empty(),"play clears decorate-only diagnosis")
 game.idle_home_revision=-1;game._refresh_idle_homes()
 check(chef.idle_home_id==-1,"decorative stove is not an idle working home")
 check(game._service_station("stove",Vector2i(1,7),0).is_empty(),"new cooking job skips blocked stove")
 chef.blocked_reason="";chef.art_block_reason="";chef.blocked_target_id=-1
 game._staff_idle_cell(0,[])
 check(chef.blocked_reason=="","idle decorative stove does not generate recurring blocked prompt")
 inspect_live_idle_constraints(game)
 inspect_idle_snapshot_override(game)
 inspect_stock_idle_sweep()
 check(game.saves==0,"diagnosis and idle planning never save")
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 seed(13017)
 var stock=await inspect_paid_confirm_idle_arm(StockMain.new(),false)
 seed(13017)
 var detached=await inspect_paid_confirm_idle_arm(DetachedMain.new(),true)
 check(not stock.is_empty() and stock==detached,"paid Confirm preserves route, choices, cache and every following cleanup step compared with detached selection")
 print("STOVE_OPTIONAL_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
 quit(0 if failures.is_empty() else 1)
