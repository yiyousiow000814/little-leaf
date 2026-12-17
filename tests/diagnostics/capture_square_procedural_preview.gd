extends SceneTree
# Private, test-only 1x native showcase of actual procedural square drawing and picking.
const Sets=preload("res://scripts/gameplay/cafe_dining_sets.gd")
const Fresh=preload("res://scripts/minimal_start.gd")
const ANCHOR=Vector2i(4,1)
class Fixture extends "res://scripts/main.gd":
 var save_attempts=0
 var real_button_events:Array=[]
 var real_down_receipt:String=""
 func _input(event):
  if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
   var position:Vector2=event.position
   var actual:Vector2=get_viewport().get_mouse_position()
   real_button_events.append({"pressed":event.pressed,"time_usec":Time.get_ticks_usec(),"position":[position.x,position.y],
    "actual_pointer":[actual.x,actual.y],"mask":event.button_mask,"device":event.device})
   # X11 samples live button state when translating a queued event. Acknowledge
   # the down before the test driver can release, even if scene draws are slow.
   if event.pressed and real_down_receipt!="":
    var ack_file=FileAccess.open(real_down_receipt,FileAccess.WRITE)
    if ack_file!=null:
     ack_file.store_string("Godot received the physical button-down event.\n");ack_file.close()
  super._input(event)
 func _load_startup():
  save_writes_suppressed=true
  fresh_start=false
  Fresh.apply(model)
  model.operating_open=false
  paused=true
 func _save():
  save_attempts+=1
  return true

var game
var view
var failures:Array[String]=[]
var out=OS.get_environment("LL_SQUARE_OUTPUT")
var lane=OS.get_environment("LL_SQUARE_LANE")
var click_serial=0
var records:Array=[]
func _initialize():run.call_deferred()
func check(good:bool,why:String):
 if not good and why not in failures:
  failures.append(why)
  printerr("TABLE_VISUAL_FAIL ",why)
func settle(n=5):
 for i in n:
  await process_frame
  await RenderingServer.frame_post_draw
func xy(p:Vector2)->Array:return [p.x,p.y]

func global_pixel(p:Vector2)->Vector2:
 return view.get_global_transform_with_canvas()*p
func iso_at(p:Vector2,h=0.0)->Vector2:
 return global_pixel(view.iso(p.x,p.y,h))
func body_scale()->float:return view.ui_scale*view.zoom
func camera_at(center:Vector2):
 view.update_projection()
 view.zoom=1.0/maxf(.00001,view.ui_scale)
 view.update_projection()
 view.pan_offset+=Vector2(680,530)-iso_at(center)
 view.update_projection()
 await settle(6)
 check(absf(body_scale()-1.0)<.005 and iso_at(center).distance_to(Vector2(680,530))<.6,"Matched reachable 1x camera")

func state()->String:
 return JSON.stringify([game.model.items,game.model.dining_sets,game.model.coins,game.model.revision,game.save_attempts])

func assert_procedural():
 check(not view.furniture_art.cache_enabled and view.furniture_art.static_atlas.state=="cold" and
  view.furniture_art.static_atlas.texture==null and not view.furniture_art.static_atlas.stats.get("prebaked",false),
  "Neither lane may load, bake or sample a static atlas")
 check(game.model.customers.is_empty() and view._visible_meals.is_empty(),"Empty art only; no service or staged actor")

func put_pair(turn:int)->Dictionary:
 if game.editing:game._toggle_edit()
 game._cancel_selection()
 game._toggle_edit()
 check(game.editing,"Open real Decorate without altering gameplay code")
 var m=game.model
 m.items.clear()
 m.dining_sets.clear()
 m.customers.clear()
 m.checkout_staff_claims.clear()
 m.wall_actor_positions.clear()
 m.coins=100000
 m._notify()
 var side=Vector2i.RIGHT if turn%2==0 else Vector2i.DOWN
 var neighbor=ANCHOR-side
 check(m.place("table_set",neighbor.x,neighbor.y,turn),"Legal first Basic oak/seat pair")
 check(m.place("table_set",ANCHOR.x,ANCHOR.y,turn),"Legal second Basic oak/seat pair")
 var first:Dictionary=m.item_at(neighbor.x,neighbor.y)
 var second:Dictionary=m.item_at(ANCHOR.x,ANCHOR.y)
 if first.is_empty() or second.is_empty():return {}
 for entry in [first,second]:
  var group:Dictionary=m.dining_set_for(int(entry.id))
  check(not group.is_empty() and group.variant=="oak_single" and int(group.rot)==turn,"Existing Basic variant and rotation")
  if group.is_empty():return {}
  var occupant:Dictionary=m.get_item(int(group.seat_id))
  check(not occupant.is_empty() and occupant.kind=="chair" and
   Vector2i(occupant.x,occupant.z)==Vector2i(entry.x,entry.z)+Sets.DIRECTIONS[turn],
   "Unmodified seat model and positions")
 check(not m.get_wall("x:4:0").is_empty(),"Original real back wall segment")
 game._rebuild_furniture()
 game._update_ui()
 game._toggle_edit()
 await settle(6)
 check(not game.editing,"Actual Play frame, not a concept board")
 return {"first":int(first.id),"second":int(second.id),"side":Vector2(side)}

func photo(turn:int,center:Vector2,kind="play")->Dictionary:
 assert_procedural()
 var frame:Image=root.get_texture().get_image()
 var tap=iso_at(center)
 var area=Rect2i(Vector2i((tap-Vector2(130,140)).round()),Vector2i(318,225))
 check(Rect2i(Vector2i.ZERO,frame.get_size()).encloses(area),"Exact source crop is inside native framebuffer")
 if not failures.is_empty():return {}
 var data=frame.get_region(area).save_png_to_buffer()
 check(data.size()>2000 and data.size()<=1500000,"Bounded actual PNG, not blank")
 var name="t%d-%s.png"%[turn,kind]
 var fd=FileAccess.open(out.path_join(name),FileAccess.WRITE)
 if fd==null:check(false,"Could not write capture");return {}
 fd.store_buffer(data);fd.close()
 var hash=HashingContext.new();hash.start(HashingContext.HASH_SHA256);hash.update(data)
 return {"file":name,"sha256":hash.finish().hex_encode(),"crop":[area.position.x,area.position.y,area.size.x,area.size.y],
  "viewport":[frame.get_width(),frame.get_height()],"camera":xy(tap),"scale":body_scale(),"player_play_frame":not game.editing,
  "furniture_atlas_state":view.furniture_art.static_atlas.state}

func click(point:Vector2,label:String)->Dictionary:
 # XTest sends a genuine pointer move and physical button pair to this
 # disposable X11 window. Do not mix an OS warp with synthetic mouse buttons.
 click_serial+=1
 var p=point.round()
 var observed=game.interaction.visible_target(p)
 var under_ui:bool=game.interaction._over_ui(p)
 var start:int=game.real_button_events.size()
 var stem=out.path_join("native-click-%d"%click_serial)
 var request=stem+".json"
 var ack=stem+".ack"
 game.real_down_receipt=stem+".down"
 var next=FileAccess.open(stem+".tmp",FileAccess.WRITE)
 check(next!=null and not FileAccess.file_exists(request) and not FileAccess.file_exists(ack),"new scoped X11 click mailbox")
 if next==null:return {}
 next.store_string(JSON.stringify({"label":label,"point":xy(p),"click":click_serial,
  "width":root.size.x,"height":root.size.y,"direct_hit":observed,"under_ui":under_ui}))
 next.close()
 check(DirAccess.rename_absolute(stem+".tmp",request)==OK,"publish the complete X11 button request")
 var until=Time.get_ticks_msec()+12000
 while not FileAccess.file_exists(ack) and Time.get_ticks_msec()<until:
  await process_frame
 check(FileAccess.file_exists(ack),"physical X11 click did not complete")
 game.real_down_receipt=""
 await settle(3)
 var events:Array=game.real_button_events.slice(start)
 check(events.size()==2,"one physical primary press and release at "+label)
 if events.size()==2:
  var a:Dictionary=events[0]
  var b:Dictionary=events[1]
  check(a.pressed and not b.pressed and a.device==b.device,"matched physical press/release order "+label)
  check((int(a.mask)&MOUSE_BUTTON_MASK_LEFT)!=0 and (int(b.mask)&MOUSE_BUTTON_MASK_LEFT)==0,"physical primary-button mask must match press/release "+label)
  check(b.time_usec-a.time_usec>=10000 and b.time_usec-a.time_usec<=550000,"physical event duration remains a real click "+label)
  for event in events:
   var event_pointer:Vector2=Vector2(event.position[0],event.position[1])
   var actual:Vector2=Vector2(event.actual_pointer[0],event.actual_pointer[1])
   check(event_pointer.distance_to(p)<=1.0 and actual.distance_to(p)<=1.0,"event and actual pointer must match the intended window pixel "+label)
 return {"device_events":events,"actual_pointer":xy(p),"direct_hit":observed,"under_ui":game.interaction._over_ui(p)}

func run():
 check(DisplayServer.get_name()=="X11","Native X11 only")
 check("--legacy-furniture" in OS.get_cmdline_user_args(),"Existing procedural-only flag is mandatory")
 check(lane in ["baseline","square"] and OS.get_environment("LL_SQUARE_TREE").length()==40,"Exact source lane receipt")
 check(out.begins_with("/tmp/saveguard-633-square-") and DirAccess.dir_exists_absolute(out) and
  OS.get_environment("XDG_DATA_HOME").begins_with("/tmp/saveguard-633-square-"),"Isolated disposable profile")
 if not failures.is_empty():quit(4);return
 root.size=Vector2i(1360,880)
 DisplayServer.window_set_title("Little Leaf tabletop source-bound witness")
 seed(633)
 game=Fixture.new()
 root.add_child(game)
 view=game.illustration
 check(view!=null and game.save_writes_suppressed and not game.cafe_intro.active and not game.tutorial.active(),"Actual scene and fresh safe startup")
 await settle(8)
 var center=Vector2(ANCHOR)+Vector2(.5,.5)
 for turn in 4:
  if not failures.is_empty():break
  var pair:Dictionary=await put_pair(turn)
  if pair.is_empty():break
  await camera_at(center)
  var shot=photo(turn,center)
  if shot.is_empty():break
  game._toggle_edit()
  game._set_catalog_category("Decor")
  game.compact_ui.set_tray_open(true)
  await camera_at(center)
  check(game.editing and iso_at(center).distance_to(Vector2(680,530))<.6,"Actual Decorate uses the matched Play camera")
  var side:Vector2=pair.side
  var rows=[]
  for sample in [
   ["center",iso_at(center,27),pair.second],
   ["first-side",iso_at(center-side*.54,27),pair.first],
   ["second-side",iso_at(center-side*.46,27),pair.second],
   ["new-crown",iso_at(center-Vector2(.20,.46),27),pair.second],
   ["exposed-wall",iso_at(Vector2(ANCHOR.x+.5,0.0),62),-1]]:
   if not failures.is_empty():break
   game._cancel_selection()
   var before=state()
   var label="%d/%s"%[turn,sample[0]]
   var row:Dictionary=await click(sample[1],label)
   if row.is_empty():break
   var actual:int=game.selected_id
   var wall:String=game.compact_ui._selected_wall_key()
   var direct:Dictionary=row.direct_hit
   var visible_item:int=int(direct.get("item",-1))
   check(not row.under_ui and actual==visible_item and before==state(),"Actual input agrees with picker without editing or saving "+label)
   if sample[0]=="exposed-wall":
    var wall_data:Dictionary=direct.get("wall",{})
    check(actual<0 and wall=="x:4:0" and wall_data.get("axis","")=="x" and
     int(wall_data.get("x",-1))==4 and int(wall_data.get("z",-1))==0,"Correct exposed original wall "+label)
   elif sample[0]=="center" or lane=="square":
    check(actual==sample[2] and wall=="","Correct visible furniture and exact instance "+label)
   elif sample[0]=="new-crown":
    check(actual!=pair.second,"Untouched round control must miss the newly occupied pixel "+label)
   row.merge({"label":label,"kind":sample[0],"selected":actual,"wall":wall,"square_expected":sample[2]},true)
   if lane=="square" and turn==0 and sample[0] in ["new-crown","exposed-wall"] and failures.is_empty():
    row["selection_frame"]=photo(turn,center,"picked-"+str(sample[0]))
   rows.append(row)
  game._cancel_selection()
  records.append({"turn":turn,"first":pair.first,"second":pair.second,"play":shot,"physical_picks":rows})
  assert_procedural()
 check(records.size()==4 and click_serial==20 and game.save_writes_suppressed and game.model.customers.is_empty(),"Complete all four real paired scenes")
 var f=FileAccess.open(out.path_join("witness.json"),FileAccess.WRITE)
 if f!=null:
  f.store_string(JSON.stringify({"lane":lane,"tree":OS.get_environment("LL_SQUARE_TREE"),"turns":records,
   "point_count":click_serial,"fresh_write_suppressed":game.save_writes_suppressed,
   "display":DisplayServer.get_name(),"renderer":RenderingServer.get_current_rendering_method(),
   "engine":Engine.get_version_info().string,"failures":failures,"scope":"procedural_only_no_atlas_or_service"}," ",true,true))
  f.close()
 else:check(false,"Need the proof receipt")
 for audio in game.audio_players.values():audio.stop();audio.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame
 quit(0 if failures.is_empty() else 4)
