extends SceneTree
const Layout=preload("res://scripts/gameplay/dining_placement.gd")
const Pose=preload("res://scripts/rendering/dining_pose.gd")
class TestMain extends "res://scripts/main.gd":
 var save_calls=0
 func _load_startup():save_writes_suppressed=true;fresh_start=false;model.reset_new();paused=true
 func _save():save_calls+=1;return true
const Model=preload("res://scripts/core/cafe_model.gd")
class CountedGroups extends RefCounted:
 var rows:Array=[]
 var visits:=0
 func is_empty():return rows.is_empty()
 func size():return rows.size()
 func _iter_init(cursor):cursor[0]=0;return not rows.is_empty()
 func _iter_next(cursor):cursor[0]+=1;return cursor[0]<rows.size()
 func _iter_get(index):visits+=1;return rows[index]
class LookupModel extends RefCounted:
 var catalog=Model.new()
 func service_kind(kind:String)->String:return catalog.service_kind(kind)
 var customers=[];var items=[];var dining_sets
class LookupGame extends Node:
 var model=LookupModel.new()
const Sets=preload("res://scripts/gameplay/cafe_dining_sets.gd")
const TablePick=preload("res://scripts/gameplay/dining_hit.gd")
const Furniture=preload("res://scripts/rendering/illustrated_furniture.gd")
const Loader=preload("res://scripts/rendering/cafe_prebaked_atlas.gd")
const WaterArt=preload("res://scripts/rendering/asset_plain_water.gd")
class WaterProbe extends "res://scripts/rendering/asset_plain_water.gd":
 func glass(artist,at:Vector2,shadow:bool)->void:artist.dishes.append(["water",at,shadow])
class TableService extends Node:
 var model
 var illustration
 var service_guests={}
 var editing=false
 var wall_detail=false
class LiveTableProbe extends "res://scripts/rendering/asset_cafe.gd":
 var meal_draws=0
 func _ready():pass
 func _draw() -> void:pass
 func _meal(table_id:int):
  meal_draws+=1
  super._meal(table_id)
class ZoomTableProbe extends LiveTableProbe:
 var installs:Dictionary={}
 func _install_row(row:Dictionary):
  var id=int(row.entry.id)
  installs[id]=int(installs.get(id,0))+1
  super._install_row(row)
class DiningProbe extends "res://scripts/rendering/illustrated_cafe.gd":
 var last={}
 var dishes=[]
 func _plate(at:Vector2,_remaining=1.0,dirty=false):dishes.append(["plate",at,dirty])
 func _cup(at:Vector2,_filled=true,_shadow=true):dishes.append(["cup",at])
 func _chair(_p:Vector2,r:int,back_only:bool,style:String="basic"):last={"part":"chair","rotation":r,"back":back_only,"style":style}
 func item(kind:String,_p:Vector2,rot:int,_id:int,variant:String=""):last={"part":kind,"rotation":rot,"variant":variant}
var game
var checks=0
var failures=[]
func check(ok,label):
 checks+=1
 if not ok and not failures.has(label):failures.append(label);printerr(label)
func snapshot():return JSON.stringify({"items":game.model.items,"guests":game.model.customers,"service":game._service_save_snapshot(),"coins":game.model.coins,"payroll":game.model.payroll_elapsed,"earned":game.model.total_earned,"cleaned":game.model.total_cleaned})
func _place_test_set(model,product):
 for z in range(model.depth):
  for x in range(model.width):
   for rotation in range(4):
    if model.place(product,x,z,rotation):return true
 return false

func _allowed_dining_layout():
 var model=Model.new();model.reset_new();model.coins=10000
 var original=model.dining_sets.size()
 for product in ["table_set_cottage","table_set_retro"]:
  check(_place_test_set(model,product),"Ordinary placement accepts another styled dining set: "+product)
 check(model.dining_sets.size()==original+2,"Two additional sets coexist with the starter, not a synthetic duplicate")
 for group in model.dining_sets:
  for id in [group.table_id,group.seat_id]:
   var item=model.get_item(id)
   check(not item.has("dining_variant") and model.dining_variant_for(id)==group.variant,"Normal physical members use canonical group appearance")
 print("DINING_APPEARANCE_LAYOUT ",JSON.stringify({"preset_sets":original,"after_two_purchases":model.dining_sets.size()}))

func _appearance_lookups():
 var a=DiningProbe.new();a.game=LookupGame.new()
 var samples=[]
 for n in [0,1,2,8,16,32]:
  var rows=[];var entries=[]
  for i in range(n):
   var variant=["refined_single","cottage_single","retro_single","legacy_bench"][i%4]
   var table=2*i+1;var seat=2*i+2
   rows.append({"table_id":table,"seat_id":seat,"variant":variant})
   entries.append({"kind":"table","id":table,"rot":1})
   var chair={"kind":"bench" if variant=="legacy_bench" else "chair","id":seat,"rot":3}
   entries.append(chair);entries.append(chair)
  # Both members in a valid live set have no raw dining_variant; the legacy
  # lookup scans through its group for table, seat and painter-order seat back.
  var groups=CountedGroups.new();groups.rows=rows
  # Small fast paths use actual Array subscripting, not test instrumentation.
  a.game.model.dining_sets=groups if n>=2 else rows
  a._begin_drawing_lookups()
  for kind in ["rug","plant","lamp","register","bookshelf","divider"]:
   check(a._drawing_furniture_variant({"kind":kind,"id":999})=="oak_single","Non-dining appearance uses normal neutral style")
  check(a._drawing_furniture_variant({"kind":"table","id":1,"dining_variant":"retro_single"})=="retro_single","Preview variant wins before touching groups")
  check(a._drawing_dining_variants==null and groups.visits==0,"No index for unneeded or explicitly styled furniture")
  var baseline_visits=0
  for entry in entries:
   var expected="oak_single"
   for group in rows:
    baseline_visits+=1
    if entry.id==group.table_id or entry.id==group.seat_id:expected=group.variant;break
   check(a._drawing_furniture_variant(entry)==expected,"Table / chair / bench member matches direct historical lookup")
  check(baseline_visits==3*n*(n+1)/2,"Direct reference visits the expected growing prefixes")
  check(groups.visits==(n if n>=2 else 0),"One group iteration for all admitted appearances")
  check((a._drawing_dining_variants==null) == (n<2),"No allocation for starter layouts; larger world index is draw-owned")
  samples.append({"sets":n,"appearances":entries.size(),"old_group_visits":baseline_visits,"index_build_visits":groups.visits,"bounded_direct_checks":entries.size() if n==1 else 0})
  a._finish_drawing_lookups()
  check(a._drawing_dining_variants==null,"No membership map escapes the world frame")
 var conflict=[{"table_id":5,"seat_id":6,"variant":"refined_single"},{"table_id":6,"seat_id":7,"variant":"retro_single"},{"table_id":9,"seat_id":10,"variant":""}]
 a.game.model.dining_sets=conflict;a._begin_drawing_lookups()
 var chair={"id":6,"kind":"chair","rot":2};var table={"id":5,"kind":"table","rot":1}
 var chair_style=a._drawing_furniture_variant(chair);var table_style=a._drawing_furniture_variant(table)
 check(chair_style=="refined_single" and a._drawing_furniture_variant({"id":7,"kind":"chair"})=="retro_single","First saved group wins per member ID; other member still resolves")
 check(a._drawing_furniture_variant({"id":10,"kind":"chair"})=="oak_single","Empty historical variant binds neutral artwork without a delayed live lookup")
 var body=a._paint_furniture_body.bind("item",table,table.rot,table_style)
 var back=a._paint_furniture_body.bind("chair_back",chair,chair.rot,chair_style)
 a._finish_drawing_lookups();conflict[0].variant="cottage_single"
 body.call();check(a.last=={"part":"table","rotation":1,"variant":"refined_single"},"Deferred table painter consumes admitted appearance")
 back.call();check(a.last=={"part":"chair","rotation":2,"back":true,"style":"refined"},"Deferred seat back consumes same admitted appearance")
 a._begin_drawing_lookups();check(a._drawing_furniture_variant(chair)=="cottage_single","Next frame picks up authoritative group change")
 a._finish_drawing_lookups();a.game.free();a.free()
 print("DINING_APPEARANCE_COUNTS ",JSON.stringify(samples))
func _bare_tables(table:Dictionary,front:Vector2):
 var view=game.illustration
 var atlas=view.furniture_art.static_atlas
 var turn=Sets.DIRECTIONS.find(Vector2i(front))
 var picker=TablePick.new()
 if view.frame_library==null:
  check(false,"The loaded furniture atlas must provide table frames")
  return
 view._sync_frame_inventory()
 var bare=view.frame_library.cells.get(atlas.key("table_body",turn))
 check(bare!=null and bare.texture==atlas.texture and bare.alpha==atlas.hit_alpha_for(atlas.texture) and bare.region==atlas.regions["table_body/0"] and bare.bounds==atlas.bounds("table_body"),"Basic table paint and picks share the stock bare cell")
 var stem=Layout.layout(front).vase+Vector2(0,-14)
 for variant in Sets.VARIANTS:
  var entry=table.merged({"rot":turn,"dining_variant":variant},true)
  var layer={"type":"item","entry":entry}
  var basic=Sets.style_for_variant(variant)=="basic"
  check(view.dining_cell(layer)==(bare if basic else null),"Only Basic tables bind the bare oak cell: "+variant)
  for retained in [false,true]:
   check(picker._contains(view,layer,Vector2(0,-27),{},retained),"Visible tabletop lost its pick: "+variant)
   # Both points are at the actual service plane. The inner point is
   # outside the removed 25px radius but inside every full-tile tabletop.
   for sign_x in [-1.0,1.0]:
    check(picker._contains(view,layer,Vector2(sign_x*28,-27),{},retained),"Square side wrongly misses %s/%d/%s"%(variant,turn,retained))
    check(not picker._contains(view,layer,Vector2(sign_x*42,-27),{},retained),"Clear pixel beyond square edge %s/%d/%s"%(variant,turn,retained))
   # For turns 1 and 2 the old stem lies on the wood; that wood must still pick.
   if basic or turn in [0,3]:
    check(picker._contains(view,layer,stem,{},retained)==(turn in [1,2]),"Former stem pick disagrees with the bare top: %s/%d"%[variant,turn])
 if picker._source!=null:picker._source.free()
func _live_meals_are_not_static(guest:Dictionary,table:Dictionary):
 var table_id=int(table.id)
 for variant in ["oak_single","cottage_single","retro_single","refined_single"]:
  var owner=TableService.new();owner.model=game.model
  var record={"guest":guest,"token":1,"plate_owner":"table","drink_owner":"table","drink_station_id":-1,
   "drink_staff_index":-1,"drink_target_id":table_id,"drink_ready":true,"drink_done":true,"dishes_collected":false}
  owner.service_guests[int(guest.id)]=record
  var probe=LiveTableProbe.new();probe.game=owner
  root.add_child(probe);probe.set_process(false)
  probe.frame_library=game.illustration.frame_library
  probe.persistent=true;probe.use_native_object_nodes=true
  # A full reinstall can briefly clear the live flag. Basic still has a packed cell.
  probe.live_world=variant!="oak_single"
  if variant=="retro_single":
   probe.plain_water=WaterArt.install()
   check(probe.plain_water!=null,"Read the current signed glass for the live table test")
   if probe.plain_water!=null:
    probe.plain_water.restore_glasses(owner.service_guests,{"plain_water_glasses":["%d:1:%d"%[int(guest.id),table_id]]})
    check(probe.plain_water.serves(probe,record),"The live table owns the restored signed glass lease")
  var row={"type":"item","entry":table.merged({"dining_variant":variant},true),"order":128}
  probe.canvas_stream.begin(probe,true)
  probe._install_row(row)
  check(probe.meal_draws==0 and probe.native_world_shapes.is_empty(),"Static table install must not submit the current meal: "+variant)
  var bodies=probe.static_owners.get(table_id,[])
  check(probe.fixed_nodes.size()==1 and bodies.size()==1,"The table body is the only fixed owner: "+variant)
  # Submit the same transient slot as _present_live, then let its real sweep
  # retire those shapes on the next frame after collection.
  probe.live_world=true
  probe.canvas_stream.cursor=row.order+1
  probe.art_transform(probe.iso(table.x+.5,table.z+.5),0,Vector2.ONE*probe.ui_scale*probe.zoom)
  probe._meal(table_id)
  var dishes=probe._next_shapes.duplicate()
  check(probe.meal_draws==1 and not dishes.is_empty(),"The live pass submits the meal and cup once: "+variant)
  check(dishes.all(func(shape):return not probe.fixed_nodes.has(shape) and shape.visible),"Live dish and water shapes are transient: "+variant)
  probe._finish_native_objects();probe.canvas_stream.finish()
  probe.canvas_stream.begin(probe,true)
  record.plate_owner="cleared";record.drink_owner="cleared";record.dishes_collected=true
  probe._meal(table_id)
  probe._finish_native_objects();probe.canvas_stream.finish()
  check(dishes.all(func(shape):return not shape.visible),"Collected props leave the live canvas, not the table body: "+variant)
  check(not bodies.is_empty() and bodies[0].visible,"Collection cannot hide the fixed table body: "+variant)
  probe.live_world=false
  probe.canvas_stream.begin(probe,true)
  record.plate_owner="table";record.drink_owner="table";record.dishes_collected=false
  probe._paint_rows([row],true,null,[0])
  check(probe.meal_draws==3 and not probe._next_shapes.is_empty(),"Ordinary inline play still draws one meal: "+variant)
  probe._finish_native_objects();probe.canvas_stream.finish()
  probe.free();owner.free()
func _basic_zoom_detail(source_guest:Dictionary):
 var owner=TableService.new();owner.model=Model.new()
 preload("res://scripts/minimal_start.gd").apply(owner.model)
 var group:Dictionary=owner.model.dining_sets[0]
 var id=int(group.table_id)
 check(owner.model.move(id,3,0,0),"Place an actual Basic set beside the rear wall for both selector tiers")
 var table:Dictionary=owner.model.get_item(id)
 var guest:=source_guest.duplicate(true)
 guest.table_id=id;guest.chair_id=int(group.seat_id);owner.model.customers.clear();owner.model.customers.append(guest)
 var before=JSON.stringify(owner.model.items)
 var record={"guest":guest,"token":1,"plate_owner":"table","drink_owner":"table","dishes_collected":false}
 owner.service_guests[int(guest.id)]=record
 var probe=ZoomTableProbe.new();probe.game=owner;owner.illustration=probe
 root.add_child(probe);probe.set_process(false)
 probe.frame_library=game.illustration.frame_library
 probe.persistent=true;probe.use_native_object_nodes=true
 probe.ui_scale=1.0
 var rows=[
  {"type":"item","entry":table.merged({"rot":0,"dining_variant":"oak_single"},true),"order":128},
  {"type":"item","entry":table.merged({"id":id+1000,"rot":3,"dining_variant":"oak_single"},true),"order":1024},
  {"type":"item","entry":table.merged({"id":id+2000,"rot":0,"dining_variant":"cottage_single"},true),"order":4096}]
 for row in rows:probe.furniture_rows[row.entry.id]=[row]
 var bare=probe.frame_library.cells["table_body/0"]
 var picker=TablePick.new()
 var styled:Node2D
 var last_dishes:Array=[]
 var install_counts=[1,1,2,2,3]
 var step=0
 for scale in [6.0,7.0,4.0,1.0,6.0]:
  probe.zoom=scale
  probe.tile=Vector2(39,19.5)*scale
  probe.origin=Vector2(970,630)-Vector2(table.x-table.z,table.x+table.z+1)*probe.tile
  probe.canvas_stream.begin(probe,true)
  probe._sync_basic_table_detail()
  if step==0:
   probe.live_world=true
   for row in rows:probe._install_row(row)
   styled=probe.static_owners[id+2000][0]
  var vector_detail=scale>4.0
  check(probe.fixed_nodes.size()==3,"Exactly three fixed bodies across Basic table inspection tier %s"%scale)
  for j in rows.size():
   var row:Dictionary=rows[j]
   var row_id=int(row.entry.id)
   var bodies:Array=probe.static_owners.get(row_id,[])
   check(bodies.size()==1 and bodies[0].visible and bodies[0].draw_order==row.order,"One fixed body at original depth slot %s/%s"%[scale,j])
   check(probe.installs.get(row_id,0)==(install_counts[step] if j<2 else 1),"Only Basic rows rebind and only across the threshold %s/%s"%[scale,j])
   if j<2 and not bodies.is_empty():
    check(bool(bodies[0].get_meta(&"frame_sprite",false))!=vector_detail,"Normal atlas or stock vector body matches actual window zoom %s/%s"%[scale,j])
    check(probe.dining_cell(row)==(null if vector_detail else bare),"Picker samples the same visible representation %s/%s"%[scale,j])
   if j==2:check(not bodies.is_empty() and bodies[0]==styled,"Unchanged styled furniture never loses its retained owner")
  var basic:Dictionary=rows[0]
  var clear_stem=Layout.layout(Vector2.DOWN).vase+Vector2(0,-14)
  check(picker._contains(probe,basic,Vector2(0,-27),{},true) and not picker._contains(probe,basic,clear_stem,{},true),"Opaque tabletop still selects; displaced decoration does not select %s"%scale)
  for x in [-33.0,33.0]:
   check(picker._contains(probe,basic,Vector2(x,-27),{},true),"Stable opaque rim just inside the AA edge at %s/%s"%[scale,x])
  for x in [-42.0,42.0]:
   check(not picker._contains(probe,basic,Vector2(x,-27),{},true),"No selection in the clear pixels beyond the AA rim at %s/%s"%[scale,x])
  check(not picker._contains(probe,basic,Vector2.ZERO,{},true),"A soft table shadow is never selectable at %s"%scale)
  var center=probe.iso(table.x+.5,table.z+.5)
  var top_target=picker.visible_target(owner,center+Vector2(0,-27)*scale)
  var behind=picker.visible_target(owner,center+clear_stem*scale).get("wall",{})
  check(top_target.get("item",-1)==id and behind.get("axis","")=="x" and behind.get("x",-1)==3 and behind.get("z",-1)==0,"Real opaque wood and through-wall targets stay correct at %s"%scale)
  check(probe.meal_draws==step,"Relinking a fixed body does not paint the current meal")
  probe.canvas_stream.cursor=basic.order+1
  probe.art_transform(probe.iso(table.x+.5,table.z+.5),0,Vector2.ONE*scale)
  probe._meal(id)
  last_dishes=probe._next_shapes.duplicate()
  check(not last_dishes.is_empty() and last_dishes.all(func(shape):return not probe.fixed_nodes.has(shape)),"One independent transient meal remains above the fixed table")
  probe._finish_native_objects();probe.canvas_stream.finish()
  step+=1
 probe.canvas_stream.begin(probe,true)
 record.plate_owner="cleared";record.drink_owner="cleared";record.dishes_collected=true
 probe._meal(id);probe._finish_native_objects();probe.canvas_stream.finish()
 check(last_dishes.all(func(shape):return not shape.visible),"Cleaned tableware retires after returning to inspection")
 check(JSON.stringify(owner.model.items)==before and probe.layout_builds==0,"Changing inspection tiers does not modify the model or rebuild the world")
 await _repeat_basic_zoom_cycles(probe,rows,record)
 if picker._source!=null:picker._source.free()
 probe.free();owner.free()
func _count_table_zoom_tree(node:Node,textures:Dictionary)->int:
 var count=1
 if node is Sprite2D and node.texture!=null:textures[node.texture.get_instance_id()]=true
 for child in node.get_children():count+=_count_table_zoom_tree(child,textures)
 return count
func _repeat_basic_zoom_cycles(probe:ZoomTableProbe,rows:Array,record:Dictionary):
 var table:Dictionary=rows[0].entry
 var id=int(table.id)
 var stock_eye:Dictionary={}
 var tiers:Dictionary={}
 var owners_by_tier:Dictionary={}
 var previous_counts:Dictionary=probe.installs.duplicate()
 var immutable_cells:int=probe.frame_library.cells.size()
 record.plate_owner="table";record.drink_owner="table";record.dishes_collected=false
 for step in range(108): # 4 warm round trips, then 50 measured high-low cycles.
  var normal:bool=step%2==0
  probe.zoom=4.0 if normal else 6.0
  probe.tile=Vector2(39,19.5)*probe.zoom
  probe.canvas_stream.begin(probe,true)
  probe._sync_basic_table_detail()
  probe.canvas_stream.cursor=rows[0].order+1
  probe.art_transform(probe.iso(table.x+.5,table.z+.5),0,Vector2.ONE*probe.zoom)
  var draws_before:int=probe.meal_draws
  probe._meal(id)
  var meal_commands:int=probe._next_shapes.size()
  check(probe.meal_draws==draws_before+1 and meal_commands>0 and probe._next_objects.is_empty(),"Repeated zoom never duplicates the table meal")
  probe._finish_native_objects();probe.canvas_stream.finish();probe._release_absent()
  await process_frame
  var textures:Dictionary={}
  var count:int=_count_table_zoom_tree(probe,textures)
  var keys:Array=textures.keys()
  keys.sort()
  var fixed_count:int=probe.fixed_nodes.size()
  var result={"nodes":count,"residents":probe.residents.size(),"slots":probe.native_object_nodes.size(),"pool":probe.anonymous.size(),
   "draw_shapes":probe.native_world_shapes.size(),"fixed":fixed_count,"sprite_textures":keys.size(),"meal_commands":meal_commands,
   "frame_cells":probe.frame_library.cells.size()}
  var tier="atlas" if normal else "vector"
  var ids=[]
  for row in rows:ids.append(probe.static_owners.get(row.entry.id,[])[0].get_instance_id())
  check(fixed_count==3 and result.frame_cells==immutable_cells,"Repeated zoom preserves all three body owners and the immutable frame library")
  if step>=8:
   if not tiers.has(tier):
    tiers[tier]=result
    owners_by_tier[tier]=ids
    stock_eye[tier]=keys
   check(tiers[tier]==result and owners_by_tier[tier]==ids and stock_eye[tier]==keys,"Repeated tier switches reuse the same owners, textures, fixed slots and transient submissions "+tier)
 for j in rows.size():
  var row_id:int=int(rows[j].entry.id)
  check(probe.installs[row_id]-previous_counts[row_id]==(108 if j<2 else 0),"Steady camera cycles never relink another furniture style")
 # Park at normal zoom beyond the real resident grace period; only hidden analytic bodies may retire.
 probe.zoom=4.0
 probe.tile=Vector2(39,19.5)*probe.zoom
 record.plate_owner="cleared";record.drink_owner="cleared";record.dishes_collected=true
 for step in range(66):
  probe.canvas_stream.begin(probe,true);probe._sync_basic_table_detail()
  probe._finish_native_objects();probe.canvas_stream.finish();probe._release_absent()
 await process_frame
 check(probe.residents.size()==3 and probe.fixed_nodes.size()==3,"Unused high-detail owners retire, leaving exactly the three live bodies")
 check(probe.anonymous.is_empty(),"Retired inspection owners leave no anonymous pool entries")
 for r in rows:
  check(probe.static_owners[r.entry.id][0].visible,"Idle retirement never hides a currently installed table")
 check(probe.native_world_shapes.values().all(func(shape):return not shape.visible),"Cleared meal leaves no visible stale submission")
 print("DINING_INSPECTION_CYCLES ",JSON.stringify({"measured_round_trips":50,"steady":tiers,"after_idle_residents":probe.residents.size(),
  "after_idle_fixed":probe.fixed_nodes.size(),"layout_rebuilds":probe.layout_builds}))
func _service_draw(guest,table_id:int,layout:Dictionary):
 var probe=DiningProbe.new();probe.game=TableService.new();probe.game.model=game.model
 var before=snapshot()
 var occupied=game.model.navigation_cells().duplicate()
 var access=game.model.layout_access_issues().duplicate(true)
 var owners={"plate_owner":"kitchen","drink_owner":"staff"}
 probe.game.service_guests[int(guest.id)]=owners
 probe._meal(table_id)
 check(probe.dishes.is_empty(),"Empty tables do not draw undelivered tableware")
 owners.plate_owner="table";probe._meal(table_id)
 check(probe.dishes==[["plate",layout.plate,false]],"Only the delivered plate appears")
 owners.drink_owner="table";probe.dishes.clear();probe._meal(table_id)
 check(probe.dishes==[["plate",layout.plate,false],["cup",layout.cup]],"Only one plate and one cup occupy the served table")
 owners.merge({"guest":guest,"token":1,"drink_station_id":-1,"drink_staff_index":-1,"drink_target_id":table_id,"drink_ready":true,"drink_done":true,"dishes_collected":false})
 probe.plain_water=WaterProbe.new()
 probe.plain_water.restore_glasses(probe.game.service_guests,{"plain_water_glasses":["%d:1:%d"%[int(guest.id),table_id]]})
 probe.dishes.clear();probe._meal(table_id)
 check(probe.dishes==[["plate",layout.plate,false],["water",layout.cup,true]],"Restored plain water replaces the generic cup exactly once")
 owners.plate_owner="cleared";owners.dishes_collected=true;probe.dishes.clear();probe._meal(table_id)
 check(probe.dishes.is_empty(),"Collection clears both pieces")
 check(game.model.navigation_cells()==occupied and game.model.layout_access_issues()==access,"Presentation must preserve occupancy and route issues")
 check(snapshot()==before,"Presentation must not mutate game authority")
 probe.game.free();probe.free()
func _initialize():run.call_deferred()
func run():
 _appearance_lookups()
 _allowed_dining_layout()
 var atlas=Furniture.static_atlas
 check(Loader.try_load(atlas,"furniture",atlas.size),"Load production table alpha before headless startup")
 game=TestMain.new();root.add_child(game);game.set_process(false);await process_frame;game.illustration.set_process(false)
 game.model.operating_open=true;game.model._spawn_customer();game.model.operating_open=false
 check(not game.model.customers.is_empty(),"Synthetic guest exists")
 var guest=game.model.customers[0];game.model.customers.resize(1)
 var table=game.model.get_item(int(guest.table_id));var chair=game.model.get_item(int(guest.chair_id));var a=game.illustration
 for forward in [Vector2.RIGHT,Vector2.DOWN,Vector2.UP,Vector2.LEFT]:
  chair.x=int(table.x-forward.x);chair.z=int(table.z-forward.y)
  guest.x=chair.x+.5;guest.z=chair.z+.5;guest.seated=true;guest.dismounting=false;guest.phase="eating";guest.elapsed=3.0;guest.duration=6.0;guest.heading=forward;guest.route=[];guest.route_index=0
  var key="guest_%s"%guest.id;var logical=Vector2(guest.x,guest.z);var chair_logical=Vector2(chair.x+.5,chair.z+.5)
  a.meal_chair_offsets.clear();a.stance_offsets.clear();a.table_dining_directions.clear();game.paused=true
  var before=snapshot();var paused_offset=a._meal_chair_offset(chair);var paused_actor=a._render_position(key,logical)
  check(paused_offset.is_equal_approx(forward*Layout.CHAIR_PULL),"Paused meal load leaves chair distant")
  check((paused_actor-chair_logical-paused_offset).is_equal_approx(forward*.12),"Paused load separates chair and guest")
  a.update_motion(1.0)
  check(a._meal_chair_offset(chair)==paused_offset and a._render_position(key,logical)==paused_actor,"Paused docking moves")
  check(snapshot()==before,"Paused rendering changes saved model/runtime data")
  # A live transition starts untucked and settles before the first pickup.
  a.meal_chair_offsets[int(chair.id)]=Vector2.ZERO;a.stance_offsets[key]=forward*.12;game.paused=false
  var prior_chair=Vector2.ZERO
  for frame in range(1,31):
   guest.elapsed=float(frame)/60.0;before=snapshot();a.update_motion(1.0/60.0)
   var offset=a._meal_chair_offset(chair);var actor=a._render_position(key,logical)
   check((actor-chair_logical-offset).is_equal_approx(forward*.12),"Chair/guest shared tuck separates")
   check(offset.distance_to(prior_chair)<=Layout.DOCK_SPEED/60.0+.00001,"Chair tuck jumps")
   check(snapshot()==before,"Docking changes model positions or runtime save snapshot")
   var f=guest.elapsed/guest.duration;var back=forward.x+forward.y<0;var mirror=-1.0 if forward.x-forward.y<0 else 1.0
   var d=Vector2(table.x+.5,table.z+.5)-actor
   var plate=(Vector2((d.x-d.y)*39,(d.x+d.y)*19.5)+a._table_surface_point(int(table.id)))*Vector2(mirror,1)-Vector2(2,-5.5)
   var p=Pose.pose(Vector2(7,-24) if back else Vector2(-7,-24),Vector2(-6,-26.5) if back else Vector2(6,-26.5),plate,f,back,Vector2.INF,mirror)
   if p.phase>=.20 and p.phase<Pose.PICKUP:check(p.plate_reach_error<.001 and p.tip.distance_to(p.plate_contact)<.001,"Live tuck misses first pickup")
   prior_chair=offset
  check(a._meal_chair_offset(chair).is_equal_approx(forward*Layout.CHAIR_PULL),"Chair never reaches meal tuck")
  _bare_tables(table,-forward)
  if forward==Vector2.RIGHT:
   _live_meals_are_not_static(guest,table)
   await _basic_zoom_detail(guest)
  _service_draw(guest,int(table.id),Layout.layout(-forward))
  var anchors=[a._table_surface_point(int(table.id)),a._table_surface_point(int(table.id),true),a._table_vase_point(int(table.id))]
  # Pause midway through an offset, then resume out without changing model data.
  a.meal_chair_offsets[int(chair.id)]=forward*.11;a.stance_offsets[key]=forward*.23;game.paused=true
  before=snapshot();a.update_motion(10.0)
  check(a._meal_chair_offset(chair).is_equal_approx(forward*.11),"Mid-tuck pause advances chair")
  check(snapshot()==before,"Paused transition mutates source state")
  game.paused=false;guest.phase="checkout_wait";prior_chair=a._meal_chair_offset(chair)
  for frame in range(30):
   before=snapshot();a.update_motion(1.0/60.0)
   var offset=a._meal_chair_offset(chair);var actor=a._render_position(key,logical)
   check((actor-chair_logical-offset).is_equal_approx(forward*.12),"Seated undocking separates chair and guest")
   check(offset.distance_to(prior_chair)<=Layout.DOCK_SPEED/60.0+.00001,"Chair undock jumps")
   check(snapshot()==before,"Undocking changes model/save state")
   prior_chair=offset
  check(a._meal_chair_offset(chair)==Vector2.ZERO,"Chair fails to return to its decorated position")
  for phase in ["checkout_walk","paying","leaving","dirty","cleaning"]:
   guest.phase=phase;guest.seated=false;before=snapshot();a.update_motion(1.0/60.0)
   check(anchors==[a._table_surface_point(int(table.id)),a._table_surface_point(int(table.id),true),a._table_vase_point(int(table.id))],"Tableware jumps during "+phase)
   check(snapshot()==before,"Post-meal render changes save state")
  game.editing=true;a.meal_chair_offsets[int(chair.id)]=forward*Layout.CHAIR_PULL
  check(a._meal_chair_offset(chair)==Vector2.ZERO,"Decorate inherits a moved logical chair")
  game.editing=false
 # Dining must not change ordinary walking/register stance easing.
 game.paused=false;guest.seated=false;guest.dismounting=false
 for phase in ["checkout_walk","paying"]:
  guest.phase=phase
  var key="guest_%s"%guest.id;var docking=Vector2.ZERO
  if phase=="paying":
   for item in game.model.items:
    if item.kind=="register":
     guest.checkout_register_id=int(item.id)
     var toward=Vector2(item.x+.5,item.z+.5)-Vector2(guest.x,guest.z)
     docking=toward.normalized()*preload("res://scripts/rendering/cafe_checkout_art.gd").payment_inset(toward,int(item.rot),false)
     break
  var prior=Vector2(.6,.2);a.stance_offsets[key]=prior;var before=snapshot()
  a.update_motion(1.0/60.0)
  check((a.stance_offsets[key] as Vector2).is_equal_approx(prior.move_toward(docking,1.5/60.0)),"Dining changes unseated/payment stance rate")
  check(snapshot()==before,"Unseated regression check mutates source state")
 check(game.save_calls==0,"Synthetic visual checks wrote a save")
 print("DINING_DOCKING_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"save_calls":game.save_calls}))
 for player in game.audio_players.values():player.stop();player.stream=null
 game.settings_controls.sfx_player.stop();game.settings_controls.sfx_player.stream=null
 for tween in get_processed_tweens():tween.kill()
 game.queue_free();await process_frame;quit(0 if failures.is_empty() else 1)
