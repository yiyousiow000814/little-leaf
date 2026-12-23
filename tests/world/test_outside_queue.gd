extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Queue=preload("res://scripts/world/cafe_outside_queue.gd")
const Codec=preload("res://scripts/persistence/cafe_runtime_codec.gd")
class TestMain extends "res://scripts/main.gd":
 func _load_startup():
  save_writes_suppressed=true;fresh_start=true;model.reset_new();model.ensure_basic_register()
class LoadedDirtyMain extends "res://scripts/main.gd":
 var fixture
 func _load_startup():
  model=fixture;fresh_start=false;save_writes_suppressed=true
class StreetDrawGame extends Node:
 var model
 var wall_detail=false
class StreetDrawProbe extends "res://scripts/rendering/guest_cue_presenter.gd":
 var drawn_ids=[]
 var bubbles=[]
 var cues=[]
 var origin_seen=Vector2.ZERO
 var scale_seen=Vector2.ONE
 var owner_anchor=Vector2.ZERO
 func _character_bubble_anchor(id:int,staff:bool,moving:bool,pose:Dictionary,role="chef")->Vector2:
  owner_anchor=super._character_bubble_anchor(id,staff,moving,pose,role)
  return owner_anchor
 func ellipse(_p:Vector2,_radii:Vector2,_color):pass
 func poly(_points:Array,_color):pass
 func art_draw_string(_font:Font,_pos:Vector2,_text:String,_alignment:HorizontalAlignment=HORIZONTAL_ALIGNMENT_LEFT,_width:float=-1,_font_size:int=16,_tint:Color=Color.WHITE,_justification_flags:int=3,_direction:TextServer.Direction=TextServer.DIRECTION_AUTO,_orientation:TextServer.Orientation=TextServer.ORIENTATION_HORIZONTAL,_oversampling:float=0.0):pass
 func _ready():set_process(false)
 func _draw():pass
 func art_transform(offset:Vector2,_rotation:float=0.0,world_scale:Vector2=Vector2.ONE):
  origin_seen=offset;scale_seen=world_scale
 func _draw_walker(_actor:Dictionary,id:int,_position:Vector2,_pose:Dictionary,_facing,_customer:bool):
  drawn_ids.append(id)
 func bubble(p:Vector2,words:String):
  bubbles.append(words)
  if words=="passage_blocked":super.bubble(p,words)
 func art_draw_texture_rect_region(tex:Texture2D,rect:Rect2,_region:Rect2,_tint:Color=Color.WHITE,_transpose:bool=false,_clip:bool=true):
  var original:Texture2D=tex.diffuse_texture if tex is CanvasTexture else tex
  var sampler:int=tex.texture_filter if tex is CanvasTexture else -1
  cues.append([original.resource_path,origin_seen,scale_seen,rect,sampler,_region,tex.get_size()])
class BubbleDrawProbe extends "res://scripts/rendering/guest_cue_presenter.gd":
 var silhouette=[]
 var cue_probe_motifs=[]
 var rendered_dots=0
 var text_labels=[]
 func art_draw_set_transform_matrix(_value:Transform2D):pass
 func ellipse(p:Vector2,size:Vector2,c):
  silhouette.append(["ellipse",p,size,c])
 func poly(points:Array,c):
  silhouette.append(["tail",points,c])
 func art_draw_texture_rect_region(tex:Texture2D,rect:Rect2,_region:Rect2,_tint:Color=Color.WHITE,_transpose:bool=false,_clip_uv:bool=true):
  var original:Texture2D=tex.diffuse_texture if tex is CanvasTexture else tex
  var sampler:int=tex.texture_filter if tex is CanvasTexture else -1
  cue_probe_motifs.append([original.resource_path,rect,sampler,_region,tex.get_size(),tex])
 func art_draw_circle(_pos:Vector2,_radius:float,_tint:Color,_filled:bool=true,_width:float=-1.0,_antialiased:bool=false):
  rendered_dots+=1
 func art_draw_string(_font:Font,_pos:Vector2,text:String,_alignment:HorizontalAlignment=HORIZONTAL_ALIGNMENT_LEFT,_width:float=-1,_font_size:int=16,_tint:Color=Color.WHITE,_justification_flags:int=3,_direction:TextServer.Direction=TextServer.DIRECTION_AUTO,_orientation:TextServer.Orientation=TextServer.ORIENTATION_HORIZONTAL,_oversampling:float=0.0):
  text_labels.append(text)
var checks=0
var failures=[]
var roundtrips=0
func _initialize():run.call_deferred()
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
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
func full_room():
 var model=Model.new();model.tick(4.0)
 check(model.customers.size()==2 and model.outside_queue.is_empty(),"first arrival retains direct reachable-seat admission")
 model.tick(4.0)
 check(model.customers.size()==2 and model.outside_queue.size()==1,"full restaurant starts one real sidewalk approach")
 while model.outside_queue.size()<Queue.CAPACITY:Queue.approach(model)
 return model
func queue_step(model,seconds:float):
 for frame in range(ceili(seconds/.1)):Queue.advance(model,.1)
func check_sidewalk_drawing(model):
 # Exercise the actual exterior draw path without drawing pixels or loading a
 # player profile. Removing a bubble must not hide its waiting customer.
 var previous_size=root.size;root.size=Vector2i(1360,880)
 var game=StreetDrawGame.new();game.model=model
 var art=StreetDrawProbe.new();art.game=game;art.origin=Vector2(750,200);art.tile=Vector2(30,15)
 root.add_child(art)
 var before=encoded({"queue":model.outside_queue,"customers":model.customers})
 check(model.outside_queue.all(func(v):return not v.waiting and v.phase==Queue.PASSING),"bubble regression exercises active sidewalk walkers")
 for detail in [false,true]:
  game.wall_detail=detail
  for redraw in range(3):
   art.drawn_ids.clear();art.bubbles.clear();art._draw_street_people(true)
   for visitor in model.outside_queue:
    check(art.drawn_ids.count(int(visitor.id))==1,"passing visitor remains drawn exactly once")
   check(art.bubbles.is_empty(),"sidewalk walkers never draw overhead waiting bubbles, including repeated/detail draws")
 var visible_ids=art.drawn_ids.duplicate()
 art.drawn_ids.clear();art.bubbles.clear();art._draw_street_people(false)
 check(not model.outside_queue.any(func(v):return art.drawn_ids.has(int(v.id))),"hidden service still suppresses exterior customer bodies")
 check(art.drawn_ids.is_empty(),"Decorate suppresses ambient pedestrians as well as exterior customers")
 check(art.bubbles.is_empty(),"hidden service does not leave an orphan waiting bubble")
 art._draw_street_people(true)
 check(art.drawn_ids==visible_ids,"Done restores the same ambient pedestrians and exterior customers")
 check(art.bubbles.is_empty(),"restoring exterior people does not restore waiting bubbles")
 check(same(before,encoded({"queue":model.outside_queue,"customers":model.customers})),"bubble-free drawing preserves all sidewalk and customer state")
 art.free();game.free();root.size=previous_size
func roundtrip(model,label:String):
 var path="user://outside-"+label+".json"
 check(model.save(path),label+" saves: "+model.last_error)
 if not FileAccess.file_exists(path):return null
 var bytes=FileAccess.get_sha256(path);var copy=Model.new()
 var ok=copy.load_save(path);check(ok,label+" loads: "+copy.last_error)
 if not ok:return null
 check(same(copy.outside_queue,model.outside_queue) and same(copy.customers,model.customers) and copy._next_customer_id==model._next_customer_id,label+" preserves exact identities, positions, routes and clocks")
 check(FileAccess.get_sha256(path)==bytes,label+" load does not rewrite source bytes")
 roundtrips+=1;return copy
func reject(model,raw:Dictionary,label:String):
 var path="user://outside-invalid-"+label+".json"
 var file=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(raw));file.close()
 var bytes=FileAccess.get_sha256(path)
 var before=encoded({"customers":model.customers,"queue":model.outside_queue,"coins":model.coins,"next_id":model._next_customer_id,"open":model.operating_open,"items":model.items,"service":model.service_snapshot})
 check(not model.load_save(path),label+" malformed queue rejected")
 check(FileAccess.get_sha256(path)==bytes,label+" rejected source bytes preserved")
 check(same(before,encoded({"customers":model.customers,"queue":model.outside_queue,"coins":model.coins,"next_id":model._next_customer_id,"open":model.operating_open,"items":model.items,"service":model.service_snapshot})),label+" rejected load leaves live state unchanged")
func adversarial(model):
 var base=JSON.parse_string(FileAccess.get_file_as_string("user://outside-full.json"))
 for kind in ["format","over-capacity","duplicate-id","customer-id","future-id","duplicate-slot","interior-position","off-route","diagonal-route","route-index","table-owner","seated","negative-clock","closed-request","resume-data-type","resume-visitor-id","resume-phase","resume-route-index"]:
  var raw=base.duplicate(true);var data=Codec.new().decode(raw.outside_queue);var visitor=data.visitors[0]
  match kind:
   "format":data.format="unknown"
   "over-capacity":data.visitors.append(data.visitors[0].duplicate(true))
   "duplicate-id":data.visitors[1].id=visitor.id
   "customer-id":visitor.id=model.customers[0].id
   "future-id":visitor.id=model._next_customer_id
   "duplicate-slot":data.visitors[1].slot=visitor.slot
   "interior-position":visitor.x=2.5
   "off-route":visitor.x=Queue.LANE_X
   "diagonal-route":visitor.route[0].x+=.1
   "route-index":visitor.route_index=3
   "table-owner":visitor.table_id=model.customers[0].table_id
   "seated":visitor.seated=true
   "negative-clock":visitor.wait_seconds=-.1
   "closed-request":raw.operating_open=false
   "resume-data-type":data.sidewalk=[]
   "resume-visitor-id":data.sidewalk["999"]=data.sidewalk[str(int(visitor.id))];data.sidewalk.erase(str(int(visitor.id)))
   "resume-phase":data.sidewalk[str(int(visitor.id))][0]="outside_queue"
   "resume-route-index":data.sidewalk[str(int(visitor.id))][1]=2
  raw.outside_queue=encoded(data);reject(model,raw,kind)
 var invalid=encoded({"format":Queue.FORMAT,"visitors":model.outside_queue})
 invalid.visitors[0].x=INF
 check(not Queue.validate(invalid,model.customers,model._next_customer_id).ok,"nonfinite queue coordinate rejected before publication")
func check_sidewalk_after_paid_confirm(game):
 var model=game.model
 model.tick(16.0)
 while model.outside_queue.size()<Queue.CAPACITY:Queue.approach(model)
 queue_step(model,65.0)
 var queued=model.customers.size()==2 and model.outside_queue.size()==Queue.CAPACITY and model.outside_queue.all(func(v):return v.phase==Queue.PASSING and not v.waiting)
 check(queued,"paid Confirm fixture has two reserved tables and the active exterior walkers")
 if not queued:return
 game._sync_service_guests()
 var original=encoded({"queue":model.outside_queue,"guests":model.customers,"next_id":model._next_customer_id})
 var waiting_ids=model.outside_queue.map(func(v):return int(v.id))
 var landing=Model.ENTRY_LANDING
 var style="cream_tile" if model.floor_style_at(landing)!="cream_tile" else "sage_tile"
 var before=model.coins
 var quote=model.floor_quote(landing,style)
 check(quote.valid and int(quote.net)>0,"owned entry floor finish has a valid nonzero purchase price")
 if not quote.valid or int(quote.net)<=0:return
 game._toggle_edit()
 check(game.editing and model.decoration_session_active,"ordinary Decorate opens over the same exterior walkers")
 if not game.editing:return
 var placed=model.place_floor(landing,style)
 check(placed and model.coins==before-int(quote.net),"owned entry floor finish uses its exact quoted debit")
 if not placed:
  game._cancel_edit();return
 game._toggle_edit()
 check(not game.editing and not model.decoration_session_active and model.floor_style_at(landing)==style,"ordinary Confirm publishes the paid floor finish")
 if game.editing:
  game._cancel_edit();return
 check(same(original,encoded({"queue":model.outside_queue,"guests":model.customers,"next_id":model._next_customer_id})),"Confirm preserves the exact visitor order, positions, routes and occupied dining reservations")
 var path="user://outside-confirmed-full-queue.json"
 model.service_snapshot=game._service_save_snapshot()
 var saved=model.save(path)
 check(saved,"confirmed sidewalk traffic saves: "+model.last_error)
 if not saved:return
 var digest=FileAccess.get_sha256(path)
 var loaded=model.load_save(path)
 check(loaded,"confirmed sidewalk traffic reopens: "+model.last_error)
 if not loaded:return
 game._restore_service_runtime()
 roundtrips+=1
 check(model.floor_style_at(landing)==style and model.coins==before-int(quote.net),"reload retains the paid floor finish and exact debit")
 check(same(original,encoded({"queue":model.outside_queue,"guests":model.customers,"next_id":model._next_customer_id})),"reload retains all visitor identities, order, positions, clocks and occupied dining reservations")
 check(waiting_ids.all(func(id):return not game.service_guests.has(id)),"outside requests still own no indoor service record after reload")
 check(FileAccess.get_sha256(path)==digest,"confirmed sidewalk reload does not rewrite the generated input save")
func run_paid_confirm_sidewalk_fixture():
 var game=TestMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.tutorial.skip()
 game.paused=true
 check_sidewalk_after_paid_confirm(game)
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
func at_decision(visitor:Dictionary, distance:float):
 var point:Vector2=visitor.route[0]-visitor.heading*distance
 visitor.x=point.x;visitor.z=point.y

func sidewalk_path_clear(model,guest:Dictionary)->bool:
 var prior=Vector2(guest.x,guest.z)
 for point in guest.route:
  if model.segment_blocked(prior,point):return false
  if absf(point.x-prior.x)>.00001 and absf(point.y-prior.y)>.00001:
   if (point-prior).abs()!=Vector2.ONE:return false
   for side in [Vector2(point.x,prior.y),Vector2(prior.x,point.y)]:
    if not model._walkable(Vector2i(side.floor())):return false
    if model.segment_blocked(prior,side) or model.segment_blocked(side,point):return false
  prior=point
 return true

func passing_cause_and_renderer():
 var m=full_room()
 var first=m.outside_queue[0]
 at_decision(first,.2)
 Queue.advance(m,.25)
 check(first.phase==Queue.PASSING and not first.waiting and m.blocked_queue_head()==null,"full occupancy never produces a passage cue")
 m=full_room()
 m.customers.clear()
 first=m.outside_queue[0]
 at_decision(first,.2)
 var entrance_hosts=[]
 for entry in m.boundary_entries():
  entrance_hosts.append(m._next_item_id)
  m.items.append({"id":m._next_item_id,"kind":"sink","x":entry.cell.x,"z":entry.cell.y,"rot":0})
  m._next_item_id+=1
 m.revision+=1
 check(m.boundary_entries().is_empty() and m.blocked_queue_head()==null,"no premature cue on approaching blocked layout")
 Queue.advance(m,.25)
 check(first.phase==Queue.PASSING and not first.waiting and is_same(first,m.blocked_queue_head()) and m.customers.is_empty(),"reachable pair exists geometrically, but blocked route emits one moving owner's cue")
 var previous_size=root.size;root.size=Vector2i(1360,880)
 var game=StreetDrawGame.new();game.model=m
 var art=StreetDrawProbe.new();art.game=game;art.origin=Vector2(750,200);art.tile=Vector2(30,15)
 root.add_child(art)
 for detail in [false,true]:
  game.wall_detail=detail
  for redraw in range(3):
   art.drawn_ids.clear();art.bubbles.clear();art.cues.clear()
   art._draw_street_people(true)
   check(art.drawn_ids.count(int(first.id))==1 and art.bubbles==["passage_blocked"] and art.cues.size()==1,"one original cue attached to the moving guest, including repeated and detailed draws")
   if art.cues.size()==1:
    var cue=art.cues[0]
    check(cue[0]=="res://assets/ui/guest_cues/prefiltered/passage_blocked.res" and cue[1]==art.iso(first.x,first.z) and cue[2]==Vector2.ONE*(1.55 if detail else 1.0) and cue[3].size==Vector2(32,32) and cue[4]==CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS and cue[5]==Rect2(Vector2.ZERO,Vector2(384,384)) and cue[6]==Vector2(384,384),"physical guest anchor and one locally mip-filtered native cue remain at the original size")
    var center:Vector2=cue[3].get_center()
    check(is_equal_approx(center.x,art.owner_anchor.x) and center.x>0.0 and center.y<art.owner_anchor.y,"obstruction cue stays above and to the right of its moving visitor, without a doorway anchor")
 art.free();game.free();root.size=previous_size
 for item in m.items.duplicate():
  if int(item.id) in entrance_hosts:m.items.erase(item)
 m.revision+=1
 check(m.blocked_queue_head()==null,"layout change clears the old physical blockage immediately")
 var before=Vector2(first.x,first.z)
 Queue.advance(m,.25)
 check(Vector2(first.x,first.z).distance_to(before)>.3 and not m.customers.any(func(guest):return guest.id==first.id),"rejected visitor keeps going; it cannot turn back into a queue")
 var later:Dictionary={}
 for visitor in m.outside_queue:
  if visitor.phase==Queue.APPROACH:
   later=visitor;break
 if later.is_empty():
  check(false,"fixture supplies a distinct later approach");return
 at_decision(later,.2)
 Queue.advance(m,.25)
 check(m.customers.any(func(guest):return guest.id==later.id) and not m.customers.any(func(guest):return guest.id==first.id) and m.blocked_queue_head()==null,"only later reachable visitor admits, with no residual roadblock")

func full_sidewalk_run():
 var model=full_room()
 var wallet=model.coins;var earned=model.total_earned;var served=model.served
 var next_id=model._next_customer_id
 model._spawn_customer();model._spawn_customer()
 check(model.outside_queue.size()==6 and model._next_customer_id==next_id,"exterior actor cap does not allocate excess IDs")
 check(model.outside_queue.all(func(v):return v.table_id==-1 and v.chair_id==-1 and not v.seated),"sidewalk walkers have no meal or chair claim")
 var first=model.outside_queue[0];var opposite=model.outside_queue[1]
 check(first.origin_z==82.0 and opposite.origin_z==-82.0 and absf(float(first.x)-float(opposite.x))>=.65,"opposite approaches use separate sidewalk lanes")
 roundtrip(model,"full");adversarial(model)
 var old_visitors=[first.duplicate(true),opposite.duplicate(true)]
 for old in old_visitors:
  var lane=-2.25 if old.origin_z>0 else -1.55
  old.route=[Vector2(lane,Queue.STOREFRONT_Z),Vector2(lane,-old.origin_z)]
  old.x=old.route[0].x
 var resumed=Queue.validate(preload("res://scripts/persistence/cafe_runtime_codec.gd").new().encode(Queue.save_data(old_visitors)),model.customers,next_id)
 check(resumed.ok and resumed.visitors==old_visitors,"both original walk-by lanes resume without teleporting")
 var direction:Vector2=first.heading
 at_decision(first,.02)
 var initial=Vector2(first.x,first.z)
 Queue.advance(model,.1)
 var current=Vector2(first.x,first.z)
 check(first.phase==Queue.PASSING and not first.waiting and first.wait_seconds==0.0,"full café rejects exactly once at the storefront")
 check(current.is_equal_approx(initial+direction*Model.WALK_SPEED*.1),"rejected walker continues in the same update and direction at normal speed")
 check(model.customers.size()==2 and model.coins==wallet and model.served==served and model.total_earned==earned,"passing adds no claim, meal, or reward")
 var saved=roundtrip(model,"moving-passer")
 if saved!=null:
  Queue.advance(saved,.1)
  check(Vector2(saved.outside_queue[0].x,saved.outside_queue[0].z).is_equal_approx(current+direction*Model.WALK_SPEED*.1),"reloaded walker continues from the same position and direction")
 model.customers.remove_at(0);Queue.advance(model,.1)
 check(not model.customers.any(func(g):return g.id==first.id) and first.phase==Queue.PASSING,"a vacated seat does not pull a rejected visitor back uphill")
 # Observe retirement at the real pavement endpoint and preserve identity up to it.
 first.z=-Queue.END+.10
 Queue.advance(model,.05)
 check(model.outside_queue.has(first) and first.z>-Queue.END,"visitor remains present up to the endpoint")
 Queue.advance(model,.05)
 check(not model.outside_queue.has(first),"visitor retires only upon leaving the pavement")
 return model

func scheduled_walks():
 var model=Model.new()
 model._spawn_walkers(2)
 var crossings=[]
 var seen={}
 for frame in 2300:
  if frame%40==0:model._spawn_customer()
  Queue.advance(model,.1)
  for visitor in model.outside_queue:
   if visitor.phase!=Queue.PASSING or seen.has(visitor.id):continue
   seen[visitor.id]=true
   crossings.append([frame,visitor.origin_z])
 check(crossings.size()>=7,"real moving traffic keeps reaching the storefront throughout a full café session")
 var spaced=true;var origins={}
 for i in crossings.size():
  var crossing=crossings[i]
  origins[crossing[1]]=true
  if i>0:
   var gap=float(crossing[0]-crossings[i-1][0])/10.0
   # Also cover the first pass through the six-walker limit as traffic cycles.
   spaced=spaced and gap>=Queue.STOREFRONT_HEADWAY_SECONDS-.15 and gap<=21.0
 check(spaced and origins.size()==2,"both origins produce evenly spaced crossings without a burst and long gap: "+str(crossings))
 var nearby=model.outside_queue.filter(func(v):return v.phase==Queue.APPROACH)
 check(not nearby.is_empty(),"scheduled traffic has real approaching visitors")
 if nearby.is_empty():return
 var waiting_table=model.customers[0]
 model.customers.erase(waiting_table)
 var previous_id=int(nearby[0].id)
 at_decision(nearby[0],.02)
 model._spawn_customer()
 check(model.customers.size()==1,"a fresh request cannot reserve from the far end ahead of someone at the storefront")
 Queue.advance(model,.1)
 check(model.customers.any(func(guest):return guest.id==previous_id),"the nearby visitor takes the newly free reachable seat immediately")

func capacity_and_door_changes():
 var model=full_room()
 var arriving=model.outside_queue[0];var alternate=model.outside_queue[1]
 at_decision(arriving,.02);at_decision(alternate,.03)
 # A second diner is already using the real exit path while cleaning releases the desired table.
 var leaving=model.customers[1]
 at_seat(model,leaving)
 leaving.paid=true;model.served=1;model.total_earned=Model.MEAL_PAYMENT;model.coins+=Model.MEAL_PAYMENT
 model._begin_departure(leaving)
 var outside:Vector2=leaving.route[-2]
 leaving.route_index=leaving.route.size()-1
 leaving.x=outside.x;leaving.z=outside.y;leaving.dismounting=false;leaving.seated=false
 var departure_start=Vector2(leaving.x,leaving.z)
 var cleaned=model.total_cleaned
 var finished=model.customers[0];var freed_table=int(finished.table_id)
 finished.phase="cleaning";finished.elapsed=0.0;finished.duration=.05
 at_seat(model,finished)
 model._arrival_elapsed=0.0;model._tick_step(.1)
 check(not model.customers.has(finished) and model.total_cleaned==cleaned+1,"actual cleanup releases the previous claim")
 var admitted=model.customers.filter(func(g):return g.id==arriving.id)
 check(admitted.size()==1 and not model.outside_queue.has(arriving),"a newly cleaned seat admits a visitor at the current sidewalk position")
 check(alternate.phase==Queue.PASSING and model.outside_queue.has(alternate) and not model.customers.any(func(g):return g.id==alternate.id),"same-update second approach cannot claim the occupied seat")
 check(Vector2(leaving.x,leaving.z).distance_to(departure_start)>0.0 and absf(float(leaving.x)-float(alternate.x))>.6,"exiting diner keeps moving on the separate exit lane")
 if not admitted.is_empty():
  var guest=admitted[0]
  check(guest.table_id==freed_table and guest.phase=="arriving" and not guest.seated,"one legal reservation is installed before the entrance walk")
  check(Vector2(guest.x,guest.z).is_equal_approx(arriving.route[0]) and sidewalk_path_clear(model,guest),"entrance route starts at the current pavement anchor without a sideways backtrack")
  for n in 400:
   model._arrival_elapsed=0.0;model._tick_step(.1)
   if guest.seated:break
  check(guest.seated and guest.phase=="ordering","admission physically reaches the claimed chair through the door")
 roundtrip(model,"seat-available")
 var blocked=full_room()
 blocked.customers.clear()
 var next=blocked.outside_queue[0];at_decision(next,.2)
 # Occupy all open threshold cells after the visitor starts approaching.
 var entries=blocked.boundary_entries()
 check(not entries.is_empty(),"fixture starts with a usable entrance")
 for entry in entries:
  blocked.items.append({"id":blocked._next_item_id,"kind":"sink","x":entry.cell.x,"z":entry.cell.y,"rot":0})
  blocked._next_item_id+=1
 blocked.revision+=1
 check(blocked.boundary_entries().is_empty(),"the approach loses the entry before arrival")
 Queue.advance(blocked,.25)
 check(next.phase==Queue.PASSING and blocked.customers.is_empty(),"blocked threshold rejects at decision without creating an unreachable guest")

func at_seat(model,guest:Dictionary):
 var chair=model.get_item(int(guest.chair_id))
 guest.x=float(chair.x)+.5;guest.z=float(chair.z)+.5
 guest.route_index=guest.route.size();guest.seated=true;guest.admitted=true;guest.waiting=false

func legacy_waiting_save(model):
 var path="user://outside-legacy-waiting.json"
 var source=JSON.parse_string(FileAccess.get_file_as_string("user://outside-full.json"))
 var decoded=Codec.new().decode(source.outside_queue)
 var row=decoded.visitors[0]
 decoded.sidewalk.erase(str(int(row.id)))
 var slot=Queue.target(int(row.slot))
 row.x=slot.x;row.z=slot.y;row.route=[Vector2(Queue.STREET_X,slot.y),slot]
 row.phase="outside_queue";row.route_index=2;row.waiting=true;row.wait_seconds=12.0
 source.outside_queue=encoded(decoded)
 var writer=FileAccess.open(path,FileAccess.WRITE);writer.store_string(JSON.stringify(source));writer.close()
 var old_hash=FileAccess.get_sha256(path)
 check(model.load_save(path),"legacy settled queue save loads: "+model.last_error)
 var restored=model.outside_queue[0]
 check(restored.id==row.id and Vector2(restored.x,restored.z)==slot and restored.phase=="outside_return" and not restored.waiting,"legacy waiter retains position and identity and walks away")
 Queue.advance(model,.1)
 check(Vector2(restored.x,restored.z).distance_to(slot)>.05,"legacy waiter starts leaving on the first simulation update")
 check(FileAccess.get_sha256(path)==old_hash,"legacy source bytes remain unchanged")
 roundtrip(model,"converted-legacy-waiting")

func old_writer_projection():
 var source=JSON.parse_string(FileAccess.get_file_as_string("user://outside-full.json"))
 var rows=Codec.new().decode(source.outside_queue)
 check(rows.sidewalk.size()==rows.visitors.size(),"both sidewalk lanes have exact resume metadata")
 for row in rows.visitors:
  check(row.phase=="outside_return" and row.route_index==0 and row.x<=Queue.LANE_X and row.route==[Vector2(Queue.STREET_X,row.z),Vector2(Queue.STREET_X,row.origin_z)],"the v1 fallback is a walk to the original street lane and onward")
 # An older writer retains the rows and omits the optional envelope field.
 source.outside_queue.erase("sidewalk")
 var path="user://outside-old-writer.json"
 var writer=FileAccess.open(path,FileAccess.WRITE);writer.store_string(JSON.stringify(source));writer.close()
 var reader=Model.new()
 check(reader.load_save(path),"candidate can reload the older writer's fallback: "+reader.last_error)
 check(reader.outside_queue.size()==rows.visitors.size() and reader.coins==source.coins and reader.customers.size()==source.runtime.customers.size(),"older writer preserves outside bodies, wallet and dining guests")
 check(reader.outside_queue.all(func(v):return v.phase=="outside_return" and not v.waiting),"older writer's visitors keep leaving without regaining eligibility")

func clean_first_route(sidewalk:bool, block_clean:bool):
 var model=Model.new()
 model.tick(4.0)
 check(model.customers.size()==2,"priority fixture starts with two actual reservations")
 if model.customers.size()!=2:return
 var debt:Dictionary=model.customers[0]
 var clean:Dictionary=model.customers.pop_back()
 var pairs:Array=model._seating_pairs()
 var label:="sidewalk" if sidewalk else "initial"
 label+=" blocked clean" if block_clean else " both reachable"
 check(pairs.size()==2 and pairs[0].table_id==debt.table_id and pairs[1].table_id==clean.table_id,label+" dirty pair was first in the original order")
 for _frame in range(800):
  if debt.seated:break
  model._advance_walk(debt,.125)
 check(debt.seated,label+" previous visit reached its real chair")
 if not debt.seated:return
 debt.phase="cleaning";debt.seated=false;debt.paid=true;debt.elapsed=0.;debt.duration=9999.
 var clean_id:=int(clean.chair_id)
 var clean_table:=int(clean.table_id)
 var dirty_id:=int(debt.chair_id)
 var dirty_table:=int(debt.table_id)
 check(not model.guest_access_for(clean_id,true,model._arrival_start_position(),12.5,clean_table).is_empty(),label+" initially reachable clean control")
 if block_clean:
  # Real solid cells remove side and rear approaches to only the clean chair.
  # Do not stub access or bypass the admission route.
  var landings:Array=model.chair_egress_cells(clean_id,clean_table)
  check(not landings.is_empty(),label+" real clean chair approaches found")
  for cell in landings:
   model.items.append({"id":model._next_item_id,"kind":"plant","x":cell.x,"z":cell.y,"rot":0})
   model._next_item_id+=1
  model.revision+=1
 check(model.guest_access_for(clean_id,true,model._arrival_start_position(),12.5,clean_table).is_empty()==block_clean,label+" clean reachability differs only by blockers")
 check(not model.guest_access_for(dirty_id,true,model._arrival_start_position(),12.5,dirty_table).is_empty(),label+" dirty seat remains actually reachable")
 var before=encoded(debt)
 var next_id:=int(model._next_customer_id)
 if sidewalk:
  check(Queue.approach(model),label+" new visitor starts on the ordinary street")
  queue_step(model,65.0)
 else:
  model._spawn_walkers(1)
 var guests:Array=model.customers.filter(func(g):return int(g.id)==next_id)
 check(model.customers.size()==2 and guests.size()==1,label+" exactly one real new reservation")
 if guests.size()!=1:return
 var guest:Dictionary=guests[0]
 var expected_chair:=dirty_id if block_clean else clean_id
 var expected_table:=dirty_table if block_clean else clean_table
 check(int(guest.table_id)==expected_table and int(guest.chair_id)==expected_chair,label+" best reachable pair chosen, not the first valid row")
 check(guest.phase=="arriving" and not guest.seated and sidewalk_path_clear(model,guest),label+" chosen reservation carries an actual unobstructed route")
 for _frame in range(800):
  if guest.seated:break
  model._advance_walk(guest,.125)
 check(guest.seated and guest.phase=="ordering",label+" accepted route really reaches the chair")
 check(model.dirty_table_cue(guest)==("dirty_table" if block_clean else ""),label+" only the dirty fallback gets a dirty cue")
 check(same(before,encoded(debt)) and model.customers.any(func(row):return is_same(row,debt)),label+" prior cleanup keeps its exact record and identity")
 check(model.served==0 and model.total_earned==0,label+" no reward or penalty for selecting a chair")

func diagonal_roundtrip():
 var model=Model.new()
 check(model.move(6,6,1,3),"place table across the dining floor")
 model._spawn_customer()
 if model.customers.is_empty():check(false,"admit diagonal guest");return
 var guest=model.customers[0]
 for frame in 1600:
  if guest.seated:break
  var start=Vector2(guest.x,guest.z)
  model._advance_walk(guest,.05)
  var step=Vector2(guest.x,guest.z)-start
  if start.x<1 or absf(step.x)<.001 or absf(step.y)<.001 or absf(absf(step.x)-absf(step.y))>.00001:continue
  check(absf(step.length()-model.WALK_SPEED*.05)<.00001,"no diagonal speed boost")
  var restored=roundtrip(model,"mid-diagonal")
  if restored==null:return
  for i in 200:
   if guest.seated:break
   model._advance_walk(guest,.05)
   restored._advance_walk(restored.customers[0],.05)
  check(guest.seated and same(guest,restored.customers[0]),"same arrival after a diagonal reload")
  return
 check(false,"fixture must actually travel diagonally indoors")

func dirty_seat_roundtrip():
 var model=Model.new()
 model.tick(4.0)
 check(model.customers.size()==2,"dirty-seat baseline reserves both ordinary pairs")
 if model.customers.size()!=2:return
 var debt=model.customers[0]
 for _frame in range(800):
  if debt.seated:break
  model._advance_walk(debt,.125)
 check(debt.seated and debt.route_index==debt.route.size(),"old visit consumed its real arrival before taking synthetic cleanup state")
 if not debt.seated:return
 debt.phase="cleaning";debt.seated=false;debt.paid=true;debt.elapsed=0.;debt.duration=9999.
 model._spawn_walkers(2)
 check(model.customers.size()==3,"exactly one successor can claim the physically vacant dirty seat")
 if model.customers.size()!=3:return
 var guest=model.customers[2]
 var chair=Vector2(guest.route[-1])
 guest.x=chair.x;guest.z=chair.y;guest.route_index=guest.route.size()-1
 model._advance_walk(guest,.05)
 check(guest.seated and guest.table_id==debt.table_id and guest.chair_id==debt.chair_id and model.dirty_table_cue(guest)=="dirty_table","seated successor uses the original debt pair and only the dirty cue")
 var coins=model.coins;var earned=model.total_earned;var sales=model.served
 for _frame in range(119):model._tick_step(.1)
 check(model.dirty_table_cue(guest)=="dirty_table","no premature dissatisfaction before twelve seated seconds")
 for _frame in range(2):model._tick_step(.1)
 check(guest.elapsed==0. and model.dirty_table_cue(guest)=="dirty_table_wait" and not guest.paid,"dissatisfaction changes the cue without starting a meal")
 var age=float(guest.dirty_table_wait_elapsed)
 var copy=roundtrip(model,"dirty-seated")
 if copy==null:return
 var next=copy.customers.filter(func(row):return int(row.id)==int(guest.id))[0]
 var old=copy.customers.filter(func(row):return int(row.id)==int(debt.id))[0]
 check(is_equal_approx(float(next.dirty_table_wait_elapsed),age) and next.elapsed==0. and copy.dirty_table_cue(next)=="dirty_table_wait","cold save retains exact visit ownership and dirty wait")
 dirty_order_service_roundtrip(copy,int(next.id),int(old.id))
 old.duration=old.elapsed+.05;copy._tick_step(.1)
 check(not copy.customers.has(old) and next.seated and copy.dirty_table_cue(next)=="" and not next.has("dirty_table_wait_elapsed"),"cleanup retires its own old visit and clears the dirty cue")
 copy._tick_step(.1)
 check(next.elapsed>0. and not next.paid and copy.coins==coins and copy.total_earned==earned and copy.served==sales,"only normal ordering resumes, with no penalty or reward for waiting")

func dirty_order_service_roundtrip(model,guest_id:int,debt_id:int):
 var preserved:Dictionary=model.service_snapshot
 var game=LoadedDirtyMain.new();game.fixture=model;root.add_child(game)
 game.set_process(false);game.illustration.set_process(false)
 game.cafe_intro.finish();game.paused=true
 model.service_snapshot=game._current_service_snapshot()
 var snapshot:Dictionary=model.service_snapshot
 var token:=-1
 for rec in snapshot.records:
  if int(rec.guest_id)==guest_id and rec.order_done==false:token=int(rec.token)
 var path="user://outside-dirty-order-good.json"
 var saved:bool=model.save(path)
 check(saved and token>0,"real Main saves the complete dirty-seat service ledger: "+model.last_error)
 model.service_snapshot=preserved
 game.queue_free()
 if not saved or token<1:return
 var loaded=Model.new()
 var good:bool=loaded.load_save(path)
 check(good,"cold load accepts a valid dirty-seat full ledger: "+loaded.last_error)
 if not good:return
 var successor=loaded.customers.filter(func(g):return int(g.id)==guest_id)
 var debts=loaded.customers.filter(func(g):return int(g.id)==debt_id)
 check(successor.size()==1 and debts.size()==1 and loaded.waiting_for_table_cleanup(successor[0]) and loaded.dirty_table_cue(successor[0])=="dirty_table_wait","cold load preserves distinct previous cleanup and unserved dirty successor")
 var base:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
 for variant in ["record","job"]:
  var raw=base.duplicate(true)
  var changed:=0
  if variant=="record":
   for rec in raw.runtime.service.records:
    if int(rec.guest_id)==guest_id and int(rec.token)==token:
     rec.order_done=true;changed+=1
  else:
   for staff in raw.runtime.service.staff:
    if staff.role=="waiter" and staff.on_duty and staff.job_kind=="":
     staff.job_kind="order";staff.job_guest_id=guest_id;staff.job_token=token
     staff.job_step=0;staff.job_elapsed=0.;staff.station_id=-1
     changed+=1;break
  check(changed==1,"dirty "+variant+" adversarial input changes exactly one owned row")
  if changed!=1:continue
  var bad_path="user://outside-dirty-order-"+variant+".json"
  var handle=FileAccess.open(bad_path,FileAccess.WRITE)
  check(handle!=null,"write isolated cold dirty "+variant+" fixture")
  if handle==null:continue
  handle.store_string(JSON.stringify(raw,"\t",true,true));handle.close()
  var bytes=FileAccess.get_sha256(bad_path)
  var before=loaded.save_data()
  var denied=not loaded.load_save(bad_path)
  var expected="Recorded order before table cleanup" if variant=="record" else "Assigned order before table cleanup"
  check(denied and expected in loaded.last_error,"dirty "+variant+" cold-load refusal reaches its exact ownership guard: "+loaded.last_error)
  check(not before.is_empty() and same(loaded.save_data(),before) and FileAccess.get_sha256(bad_path)==bytes,"dirty "+variant+" refusal changes neither loaded state nor source bytes")

func unified_guest_cue_frame():
 var art=BubbleDrawProbe.new()
 var p:=Vector2(51.5,80.25)
 art.bubble(p,"…")
 var expected=art.silhouette.duplicate(true)
 check(expected==[["ellipse",p,Vector2(13,10),"fff6d9"],["tail",[p+Vector2(-11,4),p+Vector2(-7,8),p+Vector2(-16,12)],"fff6d9"]] and art.rendered_dots==3 and art.cue_probe_motifs.is_empty(),"stock ordering draws one exact cream frame, one tail and three dots")
 var dirty_dish:Texture2D
 for cue in ["passage_blocked","meal_delay_notice","meal_abandoned","dirty_table","dirty_table_wait"]:
  art.silhouette.clear();art.cue_probe_motifs.clear();art.rendered_dots=0;art.text_labels.clear()
  art.bubble(p,cue)
  var frame=expected
  if cue=="passage_blocked":
   frame=[["ellipse",p,Vector2(16,13),"fff6d9"],["tail",[p+Vector2(-14,7),p+Vector2(-10,11),p+Vector2(-19,15)],"fff6d9"]]
  check(art.silhouette==frame,"one cream frame and tail with room for "+cue)
  var expected_asset:String=str(cue)
  var expected_ink=["res://assets/ui/guest_cues/prefiltered/"+expected_asset+".res",Rect2(p-Vector2(16,16),Vector2(32,32)),CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS,Rect2(Vector2.ZERO,Vector2(384,384)),Vector2(384,384)]
  check(art.cue_probe_motifs.size()==1 and art.cue_probe_motifs[0].slice(0,5)==expected_ink,"one centered mip-filtered motif at the exact original source and destination size for "+cue)
  if art.cue_probe_motifs.size()==1:
   var indexed:Texture2D=art.cue_probe_motifs[0][5]
   if cue=="dirty_table":
    dirty_dish=indexed.diffuse_texture if indexed is CanvasTexture else null
   elif cue=="dirty_table_wait":
    check(dirty_dish!=null and indexed is CanvasTexture and not is_same(indexed.diffuse_texture,dirty_dish),"dissatisfaction uses the combined plate and frown texture")
   art.cue_probe_motifs.clear();art.text_labels.clear();art.bubble(p,cue)
   check(art.cue_probe_motifs.size()==1 and is_same(art.cue_probe_motifs[0][5],indexed),"repeat draw uses the same cached cue texture for "+cue)
  check(art.rendered_dots==0 and art.text_labels.size()<=1 and (art.text_labels.is_empty() or art.text_labels[0]==""),"no duplicate glyph, text or overlaid frame for "+cue)
 art.free()

func verify_real_cleanup_release():
 var path="user://outside-dirty-order-good.json"
 for variant in ["dirty","cleaning","unrelated_litter","legacy_spill"]:
  var model=Model.new()
  if not model.load_save(path):
   check(false,"live cleanup reloads cold dirty-seat fixture: "+model.last_error);return
  var debt:Dictionary={};var next:Dictionary={}
  for row in model.customers:
   if row.phase=="cleaning":debt=row
   elif row.has("dirty_table_wait_elapsed"):next=row
  if debt.is_empty() or next.is_empty():
   check(false,"live cleanup preserves old debt and waiting successor identities");return
  var old_id=int(debt.id);var next_id=int(next.id)
  var game=LoadedDirtyMain.new();game.model=model;game.save_writes_suppressed=true
  game._restore_service_runtime()
  var work:Dictionary=game.service_guests[old_id]
  # Use the exact post-contact custody also allowed by the early checkout
  # test, but put the departed diner at the start of the model's timer.
  debt.phase="dirty" if variant=="dirty" else "cleaning"
  debt.elapsed=0.0;debt.duration=float(Model.PHASE_SECONDS[debt.phase])
  work.dishes_collected=true;work.plate_owner="clean";work.plate_target_id=-1
  work.drink_owner="cleared";work.drink_target_id=-1;work.table_wiped=true
  if variant=="legacy_spill":
   work.floor_spill=true;work.spill_cleaned=false;work.spill_remaining=1.0
  var litter=-1
  if variant=="unrelated_litter":
   litter=game.floor_tasks.spawn(Vector2i(4,6),"crumbs")
   check(litter>0,"independent floor work exists during seat turnover")
  game._sync_cleanup_completion(work)
  var count:int=model.total_cleaned
  var finances=[model.coins,model.served,model.total_earned,model.next_checkout_ticket]
  game._tick_live_service(0.0)
  check(model.waiting_for_table_cleanup(next) and model.total_cleaned==count,"paused live cleanup cannot consume the old visit: "+variant)
  game._tick_live_service(.05)
  if variant=="legacy_spill":
   check(model.waiting_for_table_cleanup(next) and model.dirty_table_cue(next)=="dirty_table_wait" and model.total_cleaned==count,"finish cannot discard the actual outstanding legacy mopping task")
  else:
   var cleared=not model.waiting_for_table_cleanup(next) and model.dirty_table_cue(next)=="" and not next.has("dirty_table_wait_elapsed") and not model.customers.has(debt)
   check(cleared,"real finished wiping releases only the departed diner's pair on the next tick: "+variant)
   if cleared:
    for index in range(game.staff_states.size()):
     if game.staff_states[index].role=="waiter":game._assign_service_job(game.staff_states[index],index)
    check(game.staff_states.any(func(worker):return worker.job_kind=="order" and int(worker.job_guest_id)==next_id),"the newly released successor can be served: "+variant)
    game._tick_live_service(.05)
    check(model.total_cleaned==count+1,"the removed old visit counts only once: "+variant)
    if variant=="unrelated_litter":
     check(game.floor_tasks.messes.has(litter),"releasing the seat does not retire unrelated floor work")
  check(finances==[model.coins,model.served,model.total_earned,model.next_checkout_ticket],"wiping adds no meal, cash, or checkout ticket: "+variant)
  game.people.free();game.ui.free();game.free()

func run():
 passing_cause_and_renderer()
 unified_guest_cue_frame()
 check(OS.get_environment("XDG_DATA_HOME")!="" and OS.get_user_data_dir().begins_with(OS.get_environment("XDG_DATA_HOME")),"all saves use disposable synthetic profile")
 diagonal_roundtrip()
 dirty_seat_roundtrip()
 verify_real_cleanup_release()
 for sidewalk in [false,true]:
  for blocked in [false,true]:clean_first_route(sidewalk,blocked)
 var model=full_sidewalk_run()
 scheduled_walks()
 capacity_and_door_changes()
 old_writer_projection()
 legacy_waiting_save(model)
 var closing=full_room()
 queue_step(closing,65.0)
 for visitor in closing.outside_queue:visitor.z=Queue.STOREFRONT_Z+visitor.heading.y*(.2+int(visitor.slot)*.3)
 check_sidewalk_drawing(closing)
 closing.set_operating_open(false)
 check(closing.outside_queue.all(func(v):return v.phase==Queue.PASSING and not v.waiting),"closing clears eligibility but preserves in-flight sidewalk walking")
 roundtrip(closing,"closed-passing")
 queue_step(closing,120.0)
 check(closing.outside_queue.is_empty() and closing.served==0 and closing.total_earned==0,"closed café clears walkers without income")
 var legacy=Model.new();check(legacy.save("user://outside-legacy-source.json"),"legacy missing-field fixture created")
 var raw=JSON.parse_string(FileAccess.get_file_as_string("user://outside-legacy-source.json"));raw.erase("outside_queue")
 var file=FileAccess.open("user://outside-legacy.json",FileAccess.WRITE);file.store_string(JSON.stringify(raw));file.close()
 var old_bytes=FileAccess.get_sha256("user://outside-legacy.json")
 check(model.load_save("user://outside-legacy.json") and model.outside_queue.is_empty(),"older save without optional queue field loads empty queue")
 check(FileAccess.get_sha256("user://outside-legacy.json")==old_bytes,"older source bytes remain unchanged")
 # Full Main integration verifies sidewalk isolation from the meal deadline ledger.
 var game=TestMain.new();root.add_child(game);game.set_process(false);game.illustration.set_process(false)
 game.tutorial.skip()
 game.model.tick(16.0);game._sync_service_guests();game.floor_tasks.observe_walks()
 check(not game.model.outside_queue.is_empty() and game.service_guests.size()==game.model.customers.size(),"sidewalk actors do not create service records")
 check(game.model.outside_queue.all(func(v):return not game.service_guests.has(int(v.id))),"sidewalk IDs have no meal/service authority")
 game._advance_meal_wait(120.0)
 check(game.service_guests.values().all(func(r):return r.meal_wait_seconds==0.0),"street/outside approach does not consume seated 70/120-second patience")
 var queue_before=encoded(game.model.outside_queue);game.paused=true;game._process(2.0)
 check(same(queue_before,encoded(game.model.outside_queue)),"pause freezes outside motion")
 game.paused=false;game.editing=true;game._process(2.0)
 check(same(queue_before,encoded(game.model.outside_queue)),"Decorate freezes outside motion")
 check(game.floor_tasks.messes.is_empty() and game.floor_tasks.walks.size()==game.model.customers.size(),"sidewalk walkers create no indoor litter or cleaning task")
 game.editing=false;game.paused=false
 if game.cafe_intro!=null:game.cafe_intro.active=false
 game.compact_ui.viewport_too_small=false
 var moving=game.model.outside_queue[0];var start=Vector2(moving.x,moving.z)
 game._process(.1)
 check(is_equal_approx(Vector2(moving.x,moving.z).distance_to(start),Model.WALK_SPEED*.1),"normal speed advances outside motion once")
 game.paused=true;at_decision(game.model.outside_queue[0],.02)
 var promoted_id=int(game.model.outside_queue[0].id)
 game.model.customers.clear();Queue.advance(game.model,.1);game._sync_service_guests()
 check(game.service_guests.has(promoted_id) and game.service_guests[promoted_id].meal_wait_seconds==0.0,"promotion creates fresh service clock at the sidewalk decision")
 if game.service_guests.has(promoted_id):
  var record=game.service_guests[promoted_id];var guest=record.guest
  game._advance_meal_wait(70.0)
  check(record.meal_wait_seconds==0.0 and not guest.meal_abandoned,"promotion entrance walk still consumes no seated patience")
  for frame in range(1000):
   game.model._arrival_elapsed=0.0;game.model.tick(.05)
   if guest.seated:break
  check(guest.seated and guest.phase=="ordering","promoted visitor physically reaches assigned chair")
  game._advance_meal_wait(60.0);game._advance_meal_wait(10.0)
  check(is_equal_approx(record.meal_wait_seconds,70.0) and guest.seated and game._guest_bubble_symbol(guest)=="meal_delay_notice" and not guest.meal_abandoned,"the existing seated wait notice is not an angry departure")
  game._advance_meal_wait(50.0);game._resolve_meal_deadlines()
  check(guest.meal_abandoned and guest.phase=="leaving" and not guest.paid,"unchanged unfinished seated meal departs at 120 without treating the sidewalk walk as seated time")
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;await process_frame
 await run_paid_confirm_sidewalk_fixture()
 print("OUTSIDE_QUEUE_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"roundtrips":roundtrips,"capacity":Queue.CAPACITY,"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
