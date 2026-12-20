extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Start=preload("res://scripts/minimal_start.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const Storage=preload("res://scripts/gameplay/cafe_storage.gd")
const Contract=preload("res://scripts/persistence/cafe_save_contract.gd")
const Hold=preload("res://scripts/persistence/cafe_layout_hold.gd")
var checks=0
var failures=[]
func check(ok:bool,label:String):
 checks+=1
 if not ok:failures.append(label);printerr("FAIL ",label)
func fresh():
 var m=Model.new();Start.apply(m);m.coins=10000;return m
func store(m,id:int)->bool:
 var p=Plan.new();var q=p.prepare_store(m,id);return q.ok and p.commit(m,q)
func place(m,id:int,cell:Vector2i,rot:int=0)->bool:
 var p=Plan.new();var q=p.prepare(m,Storage.kind_for(m,id),-1,rot,cell,[],Plan.Context.DECORATE,Plan.Source.STORAGE,id)
 return q.ok and p.commit(m,q)
func restore_loose_chair(divided:bool=false,priced:bool=false):
 var m=Model.new()
 var chair=m.get_item(9)
 check(chair.get("kind")=="chair","legacy layout has a second chair")
 if chair.is_empty():return
 chair.x=8;m.rebuild_dining_sets()
 if priced:chair.paid_cost=0
 m.begin_decoration_session()
 check(m.logical_members(9)==[9] and store(m,9),"store a loose chair")
 if divided:check(preload("res://tests/fixtures/legacy_partition.gd").install(m,"x",6,6),"separate the old table from the return cell")
 check(place(m,9,Vector2i(6,6)),"return a loose chair beside its old table")
 var solo=divided or priced
 var ids=[9] if solo else [8,9]
 var amount=0 if priced else (20 if divided else 70)
 check(m.logical_members(9)==ids and m.logical_refund(9)==amount,"only unpriced pieces across an open edge form a set when returned")
 if solo:check(m.logical_members(8)==[8],"the neighboring table remains independent")
 var restored=m.dining_sets.duplicate(true)
 m.finish_decoration_session()
 var path="user://returned-chair.json";var next=Model.new()
 check(m.save(path) and next.load_save(path) and next.logical_members(9)==ids and next.dining_sets==restored,"return survives Apply and a cold load")
 next.begin_decoration_session()
 if solo:check(next.move(9,6,6,1) and next.logical_members(9)==[9] and next.logical_refund(9)==amount,"turning in place cannot transfer ownership to the table")
 if priced:check(next.move(9,5,5,1) and next.logical_members(9)==[9] and next.logical_refund(9)==amount,"moving the priced chair to a different table edge keeps its own basis")
 check(next.place("plant",3,6) and next.logical_members(9)==ids and next.dining_sets==restored,"an unrelated placement cannot change any dining set")
 check(next.place("table_set",4,6) and next.logical_members(9)==ids,"a full set cannot regroup old pieces elsewhere")
 var p=Plan.new();var receipt=p.prepare_sell(next,9,Plan.Context.DECORATE);var balance=next.coins
 check(receipt.ok and receipt.refund==amount and p.commit(next,receipt) and not p.commit(next,receipt) and next.coins==balance+amount,"sell only the returned ownership once")
 check(next.get_item(8).is_empty()!=solo and next.get_item(9).is_empty(),"a separately owned table remains placed")
 check(next.cancel_decoration_session() and next.logical_members(9)==ids and next.coins==m.coins,"Cancel restores the same association and balance")
func rejected_hold(raw:Dictionary,label:String):
 check(not Contract.accepts_header(raw),label+" rejected at header")
 FileAccess.open("user://storage-invalid-hold.json",FileAccess.WRITE).store_string(JSON.stringify(raw))
 var m=fresh();var before=m.save_data().duplicate(true)
 check(not m.load_save("user://storage-invalid-hold.json") and not m.last_error.is_empty() and m.save_data()==before,label+" fails with diagnostic and unchanged model")
func hold_marker_cases():
 for version in [16,17]:
  var valid=fresh().save_data();valid.version=version
  if version==17:valid.storage_format=Storage.FORMAT;valid.storage=Storage.empty()
  valid.layout_hold_format=Hold.FORMAT;valid.runtime.layout_hold_format=Hold.FORMAT;valid.runtime.service.layout_hold=Hold.empty()
  check(Contract.accepts_header(valid),str(version)+" accepts coherent hold markers before full runtime validation")
  for field in ["outer","runtime","service"]:
   for mutation in ["missing","wrong"]:
    var raw=valid.duplicate(true)
    if field=="outer":
     if mutation=="missing":raw.erase("layout_hold_format")
     else:raw.layout_hold_format="wrong"
    elif field=="runtime":
     if mutation=="missing":raw.runtime.erase("layout_hold_format")
     else:raw.runtime.layout_hold_format="wrong"
    else:
     if mutation=="missing":raw.runtime.service.erase("layout_hold")
     else:raw.runtime.service.layout_hold.format="wrong"
    rejected_hold(raw,str(version)+" "+mutation+" "+field+" marker")
  var outer_only=valid.duplicate(true);outer_only.runtime.erase("layout_hold_format");outer_only.runtime.service.erase("layout_hold")
  rejected_hold(outer_only,str(version)+" outer-only hold")
  var bad_registry=valid.duplicate(true);bad_registry.runtime.service.layout_hold=[]
  rejected_hold(bad_registry,str(version)+" non-object hold registry")
func extended_catalog(markup:int=0):
 var m=fresh()
 var variants=preload("res://tests/building/storage_variants.gd").install(m,markup)
 check(variants.size()==10,"four decor families supply ten synthetic definitions")
 for spec in variants:
  check(m.furniture_art_kind(spec.kind)==spec.decor_art and m.service_kind(spec.kind)==spec.kind,spec.kind+" inherits art only")
 return m

func variant_lifecycle():
 var path="user://storage-extensions.json"
 var m=extended_catalog()
 var wallet=m.coins
 var first=m._next_item_id
 var cell=Vector2i(3,6)
 var plan=Plan.new()
 m.begin_decoration_session()
 for i in 10:
  var kind=m.catalog[i-10].kind
  var id=first+i
  var purchase=plan.prepare(m,kind,-1,i,cell,[],Plan.Context.DECORATE,Plan.Source.SHOP)
  check(purchase.ok and plan.commit(m,purchase),kind+" Shop purchase: "+purchase.error)
  wallet-=41+i
  check(m.coins==wallet and m.item_at(3,6).get("id")==id and m.get_item(id).get("rot")==i%4,kind+" unique ID, charge and turn")
  var overlap=plan.prepare(m,"plant",-1,0,cell,[],Plan.Context.DECORATE)
  check(not overlap.physical_ok and not plan.commit(m,overlap) and m.coins==wallet,kind+" occupied cell refuses second charge")
  check(store(m,id) and m.stored_ids(kind)==[id],kind+" exact stock")
 m.finish_decoration_session()
 var stock=m.storage.duplicate(true)
 m.begin_decoration_session()
 check(place(m,first,cell),"uncommitted restore of first variant")
 check(m.save(path),"save committed extended stock during draft: "+m.last_error)
 var loaded=extended_catalog(100)
 check(loaded.load_save(path),"reload extended stock: "+loaded.last_error)
 check(loaded.storage==stock and loaded.coins==wallet and loaded.item_at(3,6).is_empty(),"interruption restores only committed stock and wallet")
 loaded.begin_decoration_session()
 for i in 10:
  var id=first+i
  var kind=m.catalog[i-10].kind
  check(place(loaded,id,cell,i+1) and loaded.logical_kind(id)==kind and loaded.get_item(id).get("rot")==((i+1)%4),kind+" free rotated restore")
  var sale=plan.prepare_sell(loaded,id,Plan.Context.DECORATE)
  wallet+=floori((41+i)*0.5)
  check(sale.ok and plan.commit(loaded,sale) and loaded.coins==wallet and not plan.commit(loaded,sale),kind+" refund original paid basis once after repricing")
 loaded.finish_decoration_session()
 var sold=Model.new()
 check(loaded.save(path) and sold.load_save(path) and sold.coins==wallet and sold._next_item_id==first+10 and sold.storage.items.is_empty() and sold.item_at(3,6).is_empty(),"sold stock reloads without extension, resurrection or ID reuse")
func zero_price_variant():
 var path="user://storage-zero-variant.json"
 var m=extended_catalog(-41)
 var kind=m.catalog[-10].kind;var id=m._next_item_id;var wallet=m.coins
 var cell=Vector2i(3,6);var plan=Plan.new()
 m.begin_decoration_session()
 var buy=plan.prepare(m,kind,-1,0,cell,[],Plan.Context.DECORATE)
 check(buy.ok and plan.commit(m,buy) and m.coins==wallet and store(m,id),"store a new zero-price variant")
 m.finish_decoration_session()
 var reader=extended_catalog()
 check(m.save(path) and reader.load_save(path) and reader.price_of(kind)==41,"restore under the ordinary variant price")
 reader.begin_decoration_session()
 check(place(reader,id,cell,2) and reader.get_item(id).get("paid_cost",-1)==0,"retain an explicit zero through placement")
 var sale=plan.prepare_sell(reader,id,Plan.Context.DECORATE)
 check(sale.ok and sale.refund==0 and plan.commit(reader,sale) and not plan.commit(reader,sale) and reader.coins==wallet,"repricing cannot invent a refund")
func _initialize():run.call_deferred()
func run():
 if not "saveguard" in OS.get_user_data_dir():printerr("Use isolated generated profile");quit(2);return
 # Enroll the live Shop catalog. Hidden historical components are not sold
 # individually. The included register has its own single-owner journey below.
 var enrolled=[]
 for spec in fresh().catalog:
  var kind=str(spec.kind)
  if spec.get("hidden",false) or kind=="register":continue
  check(not kind.is_empty() and not kind in enrolled,"unique Shop identity "+kind)
  enrolled.append(kind)
  var m=fresh()
  var id=m._next_item_id
  var balance=m.coins
  if not m.place(kind,3,6):
   check(false,kind+" baseline purchase: "+m.last_error)
   continue
  check(m.logical_kind(id)==kind and m.coins==balance-int(spec.price),kind+" one catalog debit and logical owner")
  var before=m.items.duplicate(true);var groups=m.dining_sets.duplicate(true);var wallet=m.coins;var next_id=m._next_item_id
  check(not m.store_item(id),"packing requires Decorate")
  m.begin_decoration_session();var p=Plan.new();var q=p.prepare_store(m,id)
  check(q.ok and m.items==before and m.storage.items.is_empty(),kind+" preview does not mutate")
  check(p.commit(m,q) and not p.commit(m,q),kind+" packing commits only once")
  check(m.get_item(id).is_empty() and m.stored_ids(kind)==[id] and m.coins==wallet and m._next_item_id==next_id,kind+" exact identity and coins conserved")
  var stock=m.storage.duplicate(true)
  check(not place(m,id,Vector2i(-1,-1)) and m.storage==stock and m.coins==wallet,kind+" invalid placement consumes nothing")
  check(m.save("user://storage-draft.json"),kind+" draft saves baseline")
  var loaded=Model.new();check(loaded.load_save("user://storage-draft.json") and loaded.items==before and loaded.storage.items.is_empty() and loaded.coins==wallet,kind+" interrupted draft reloads baseline")
  check(place(m,id,Vector2i(3,6)) and m.stored_ids(kind).is_empty() and m.coins==wallet and m._next_item_id==next_id,kind+" unpack is free and reuses IDs")
  check(m.cancel_decoration_session() and m.items==before and m.dining_sets==groups and m.storage.items.is_empty() and m.coins==wallet,kind+" Cancel restores full session")
  m.begin_decoration_session();check(store(m,id),kind+" pack for Apply");m.finish_decoration_session()
  check(m.save("user://storage-applied.json"),kind+" applied stock saves: "+m.last_error)
  check(loaded.load_save("user://storage-applied.json") and loaded.stored_ids(kind)==[id] and loaded.coins==wallet,kind+" applied stock reloads")
  check(loaded.save_data().version==17,kind+" owned storage requires explicit17")
  loaded.begin_decoration_session();check(place(loaded,id,Vector2i(3,6)),kind+" reloaded stock unpacks")
  loaded.finish_decoration_session();check(loaded.items==before and loaded.dining_sets==groups and loaded.coins==wallet,kind+" recorded value and variant survive")
  loaded.begin_decoration_session();check(store(loaded,id) and loaded.cancel_decoration_session() and loaded.items==before,kind+" repeated pack Cancel cannot duplicate")
  preload("res://tests/building/storage_catalog_recovery.gd").generated_restarts(self,loaded,kind,id,int(spec.price))
 # Retain the original coverage floor even if a definition disappears or
 # is accidentally hidden. The list does not decide which cases run.
 for required in ["plant","stove","table_set","table_set_cottage","table_set_retro","table_set_refined"]:
  check(required in enrolled,required+" still available to buy")
 print("STORAGE_ENROLLMENT ",JSON.stringify(enrolled))
 var m=fresh();var before=m.items.duplicate(true);m.begin_decoration_session()
 var legacy=m.logical_item_id(6);var legacy_item=m.get_item(legacy).duplicate(true);check(store(m,legacy) and place(m,legacy,Vector2i(legacy_item.x,legacy_item.z),m.logical_rotation(legacy)),"legacy dining variant can be stored and restored")
 check(m.cancel_decoration_session() and m.items==before,"legacy exact coordinates restored on Cancel")
 m=fresh();var historic=m.dining_set_for(6);var old_seat=m.get_item(int(historic.seat_id));old_seat.kind="bench";historic.variant="legacy_bench";historic.paid_cost=175
 var bench_before=m.items.duplicate(true);var bench_group=m.dining_sets.duplicate(true);var bench_table=m.get_item(6).duplicate(true)
 m.begin_decoration_session();check(store(m,6) and m.stored_ids("table_set_legacy_bench")==[6] and m.stored_ids("table_set").is_empty(),"legacy bench set has an honest separate owned display identity")
 check(place(m,6,Vector2i(bench_table.x,bench_table.z),int(historic.rot)) and m.items.size()==bench_before.size() and m.items.all(func(item):return item in bench_before) and m.dining_sets==bench_group,"legacy bench variant and paid basis survive exact re-placement")
 check(m.placement_parts("table_set_legacy_bench",3,6,0)[1].kind=="bench","legacy owned preview keeps its real bench silhouette")
 check(not m.place("table_set_legacy_bench",3,6),"historic display key cannot create a newly purchased entitlement")
 m.cancel_decoration_session();m=fresh()
 restore_loose_chair()
 restore_loose_chair(true)
 restore_loose_chair(false,true)
 var register=m.items.filter(func(item):return item.kind=="register")[0];m.begin_decoration_session();var wallet=m.coins
 check(store(m,int(register.id)) and m.register_unplaced,"register is owned and unplaced")
 check(not m.place("register",3,6) and m.coins==wallet,"Shop cannot duplicate stored register")
 check(place(m,int(register.id),Vector2i(register.x,register.z),int(register.rot)) and not m.register_unplaced and m.coins==wallet,"same register restores without buying or refund")
 m.cancel_decoration_session()
 m=fresh();var id=m._next_item_id;m.storage.items.append({"id":id,"kind":"plant","x":0,"z":0,"rot":0,"paid_cost":0});m._next_item_id+=1;m.storage_used=true
 m.begin_decoration_session();check(place(m,id,Vector2i(3,6)),"zero-basis claimed stock uses ordinary placement");m.finish_decoration_session()
 check(m.logical_refund(id)==0,"claim has no invented resale entitlement")
 m.begin_decoration_session();check(m.remove(id) and m.cancel_decoration_session() and m.get_item(id).paid_cost==0,"Cancel restores zero-basis item without coins")
 m=fresh();m.begin_decoration_session();id=m._next_item_id;wallet=m.coins
 check(m.place("plant",3,6) and store(m,id) and place(m,id,Vector2i(3,6)) and m.logical_refund(id)==45,"same-session purchase receipt survives pack and unpack")
 check(m.remove(id) and m.coins==wallet,"same-session sell after unpack refunds exactly paid amount")
 m.cancel_decoration_session();check(m.coins==wallet and m.get_item(id).is_empty(),"Cancel cannot duplicate purchase refund")
 var raw=fresh().save_data();check(raw.version==15 and not raw.has("storage"),"untouched legacy save remains15")
 raw.version=17;raw.storage_format=Storage.FORMAT;raw.storage=Storage.empty();raw.storage.items.append(raw.items[0].duplicate(true))
 FileAccess.open("user://storage-duplicate.json",FileAccess.WRITE).store_string(JSON.stringify(raw))
 m=fresh();before=m.items.duplicate(true);wallet=m.coins
 check(not m.load_save("user://storage-duplicate.json") and m.items==before and m.coins==wallet,"duplicate owned ID fails closed without publication")
 raw=fresh().save_data();raw.storage_format=Storage.FORMAT;raw.storage=Storage.empty()
 FileAccess.open("user://storage-old-marker.json",FileAccess.WRITE).store_string(JSON.stringify(raw))
 check(not m.load_save("user://storage-old-marker.json"),"old version cannot disguise Storage")
 variant_lifecycle()
 zero_price_variant()
 preload("res://tests/building/storage_footprint.gd").run(self)
 preload("res://tests/building/storage_catalog_recovery.gd").run(self)
 hold_marker_cases()
 await preload("res://tests/building/storage_workstation_journey.gd").run(self)
 print("STORAGE_RESULT ",JSON.stringify({"checks":checks,"failures":failures,"player_save_used":false}))
 quit(0 if failures.is_empty() else 1)
