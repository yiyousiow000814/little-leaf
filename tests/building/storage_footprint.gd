extends RefCounted
const Approach=preload("res://scripts/gameplay/floor_cleaning_approach.gd")
const Stance=preload("res://scripts/rendering/shared_work_stance.gd")
const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const KIND="qa_workbench"
const ANCHOR=Vector2i(6,6)
const TILES=[Vector2i(7,6),Vector2i(6,7),Vector2i(5,6),Vector2i(6,5)]
const FRONTS=[Vector2i(6,7),Vector2i(5,6),Vector2i(6,5),Vector2i(7,6)]
const EDGES=[["z",7,6],["x",6,7],["z",6,6],["x",6,6]]

static func fixture(suite,size=Vector2i(2,1)):
 var model=suite.fresh()
 model.catalog.append({"kind":KIND,"name":"QA workbench","price":51,"footprint":size})
 return model

static func run(suite):
 for turn in 4:
  var m=fixture(suite)
  var id=m._next_item_id
  var wallet=m.coins
  var tile=TILES[turn]
  var edge=EDGES[turn]
  var label="EXT02 turn %d "%turn
  var center=m.cell_center(tile)
  suite.check(not m.can_place(KIND,6,6,-1,turn,[center]),label+"worker inside second cell")
  suite.check(m.place("plant",tile.x,tile.y) and not m.can_place(KIND,6,6,-1,turn),label+"new rectangle intersects plant")
  m=fixture(suite)
  suite.check(preload("res://tests/fixtures/legacy_partition.gd").install(m,edge[0],edge[1],edge[2]) and not m.can_place(KIND,6,6,-1,turn),label+"wall splits proposal")
  m=fixture(suite)
  m.begin_decoration_session()
  var plan=Plan.new()
  var receipt=plan.prepare(m,KIND,-1,turn,ANCHOR,[],Plan.Context.DECORATE)
  suite.check(receipt.ok and plan.commit(m,receipt),label+"shop purchase")
  m.finish_decoration_session()
  var item=m.get_item(id)
  if item.is_empty():continue
  suite.check(m.coins==wallet-51 and m.item_at(tile.x,tile.y)==item and m.item_at(6,6)==item,label+"one identity and charge")
  suite.check(not m.can_place("lamp",tile.x,tile.y) and not m.can_place("table_set",tile.x,tile.y),label+"secondary tile blocks single and dining")
  suite.check(not m.can_place_wall(edge[0],edge[1],edge[2]),label+"cannot split installed rectangle")
  suite.check(m.workface_cell(item)==FRONTS[turn] and m.workface_accessible(item),label+"front stays clear")
  suite.check(m.navigation_cells().get(tile,false) and not m.path_tree_from(m.ENTRY_LANDING).has(tile) and not m._walkable(tile),label+"secondary tile blocks navigation")
  suite.check(not m._furniture_body_error(m.items,[center]).is_empty() and Approach.blocked_by(m,center,center)=="furniture "+str(id),label+"worker and cleaning sweep")
  var beyond=center+Vector2(tile-ANCHOR)
  suite.check(Stance.local_clearance({"center":beyond},m,Vector2.ZERO).has(item),label+"shared stance includes far edge")
  var path="user://physical-%d.json"%turn
  suite.check(m.save(path),label+"save placed")
  m=fixture(suite)
  suite.check(m.load_save(path) and m.item_at(tile.x,tile.y).get("id")==id,label+"restore secondary tile")
  m.begin_decoration_session()
  suite.check(suite.store(m,id) and m.item_at(tile.x,tile.y).is_empty() and m._walkable(tile),label+"packing frees whole footprint")
  m.finish_decoration_session()
  suite.check(m.save(path),label+"save packed")
  m=fixture(suite)
  suite.check(m.load_save(path) and m.stored_ids(KIND)==[id],label+"restore stock")
  m.begin_decoration_session()
  suite.check(m.place("plant",tile.x,tile.y) and not suite.place(m,id,ANCHOR,turn) and m.stored_ids(KIND)==[id],label+"blocked unpack preserves stock")
  m.cancel_decoration_session()
  m.begin_decoration_session()
  suite.check(suite.place(m,id,ANCHOR,turn) and m.coins==wallet-51,label+"unpack without charge")
  m.finish_decoration_session()
  var next=TILES[(turn+1)%4]
  suite.check(m.move(id,6,6,turn+1) and m.item_at(next.x,next.y).get("id")==id and m._walkable(tile),label+"rotation releases previous cell")
  suite.check(m.place("plant",tile.x,tile.y) and not m.move(id,6,6,turn) and m.item_at(next.x,next.y).get("id")==id,label+"blocked rotation atomic")
  var raw=m.save_data()
  raw.items.filter(func(row):return row.id==id)[0].rot=turn
  FileAccess.open(path,FileAccess.WRITE).store_string(JSON.stringify(raw))
  var reader=fixture(suite)
  var before=reader.items.duplicate(true)
  suite.check(not reader.load_save(path) and reader.items==before and "Overlapping" in reader.last_error,label+"reject forged overlap before publication")
 var wide=fixture(suite,Vector2i(3,2))
 suite.check(not wide.can_place(KIND,11,5) and not wide.can_place(KIND,6,0), "EXT02 ownership beyond anchor")
 suite.check(wide.place(KIND,6,6,1) and wide.item_at(7,8).get("kind")==KIND and wide.item_at(8,8).is_empty(),"EXT02 rotated 3x2 far corner")
 for invalid in [Vector2i(0,2),Vector2i(-1,1),Vector2i(100000,1),"2x1"]:
  suite.check(not fixture(suite,invalid).can_place(KIND,6,6),"EXT02 malformed dimensions "+str(invalid))

 var changed=fixture(suite)
 var changed_path="user://physical-definition-change.json"
 suite.check(changed.place(KIND,6,6) and changed.place("plant",8,6) and changed.save(changed_path),"EXT02 original dimensions saved")
 var original=FileAccess.get_file_as_bytes(changed_path)
 suite.check(not changed.navigation_cells().has(Vector2i(6,5)),"EXT02 clear before catalog edit")
 changed.catalog[-1].footprint=Vector2i(3,2)
 suite.check(changed.navigation_cells().get(Vector2i(6,5),false),"EXT02 changed depth invalidates navigation")
 suite.check(not changed.save(changed_path) and FileAccess.get_file_as_bytes(changed_path)==original,"EXT02 widened overlap preserves prior save")
 changed.catalog[-1].footprint=Vector2i(2,1)
 suite.check(changed.load_save(changed_path),"EXT02 restored definition reopens prior save")

 # The anchor alone is adjacent to the workface. Only the second tile
 # covers it. Stove clearance is reserved; the neighboring drinks station is not.
 var kitchen=fixture(suite)
 var stove=kitchen.item_at(8,1)
 var blocker=kitchen._next_item_id
 suite.check(kitchen.workface_accessible(stove) and "front blocked" in kitchen.placement_warning(KIND,7,2),"EXT02 predicted stove workface blockage")
 suite.check(not kitchen.place(KIND,7,2) and kitchen._next_item_id==blocker and kitchen.workface_accessible(stove),"EXT02 secondary tile refuses cook clearance")
 suite.check(kitchen.move(stove.id,8,1,2),"EXT02 turn the stove to free the neighboring floor")
 var drinks=kitchen.item_at(9,1)
 suite.check(kitchen.place(KIND,8,2) and not kitchen.workface_accessible(drinks),"EXT02 ordinary drinks workface still diagnoses physical fits")
 var issues=kitchen.layout_access_issues()
 suite.check(issues.any(func(issue):return issue.item_id==drinks.id and issue.blocking_item_id==blocker),"EXT02 access diagnostics identify owner across the footprint")
 suite.check(kitchen.remove(blocker) and kitchen.workface_accessible(drinks) and kitchen.item_at(9,2).is_empty(),"EXT02 removal restores workface")

 # Only installed shapes enter routing. Live reads must survive replacement,
 # reordering, removal, and price changes without keeping stale slot data.
 var indexed=fixture(suite)
 suite.check(indexed.place(KIND,6,6),"catalog cache fixture")
 var base=indexed.navigation_signature()
 var other={"kind":"unused_fixture","name":"Unused","workstation":"beverage","price":1}
 indexed.catalog.append(other)
 suite.check(indexed.navigation_signature()==base and indexed.service_kind(other.kind)=="beverage","unused entry cannot invalidate routes")
 indexed.catalog.reverse()
 suite.check(indexed.price_of(KIND)==51 and indexed.name_of(KIND)=="QA workbench" and indexed.navigation_cells().has(Vector2i(7,6)),"catalog reorder preserves installed definition")
 indexed.catalog[1]={"kind":KIND,"name":"Hot","price":91,"workstation":"stove","footprint":Vector2i(1,2)}
 suite.check(indexed.price_of(KIND)==91 and indexed.service_kind(KIND)=="stove" and indexed.furniture_art_kind(KIND)=="stove","replacement reads live price and capabilities")
 suite.check(not indexed.navigation_cells().has(Vector2i(7,6)) and indexed.navigation_cells().has(Vector2i(6,5)),"replacement invalidates old cells")
 var shape=indexed.navigation_signature()
 indexed.catalog[1].price=81
 suite.check(indexed.price_of(KIND)==81 and indexed.navigation_signature()==shape,"price-only change leaves collision geometry unchanged")
 indexed.catalog[1].workstation="beverage"
 suite.check(indexed.service_kind(KIND)=="beverage" and indexed.navigation_signature()!=shape,"active role changes invalidate routes")
 indexed.catalog.remove_at(1)
 suite.check(indexed.price_of(KIND)==-1 and indexed.service_kind(KIND)==KIND and not indexed.navigation_cells().has(Vector2i(6,5)),"removal cannot retain the previous slot")
