extends RefCounted

const Plan=preload("res://scripts/gameplay/cafe_edit_plan.gd")
const Model=preload("res://scripts/core/cafe_model.gd")

# Start from the clean unpacked receipt in the catalog enrollment journey.
# Each identity gets a reproducible permutation of the same interruption budget.
static func generated_restarts(suite,m,kind:String,id:int,paid:int):
 var rng=RandomNumberGenerator.new()
 rng.seed=540+kind.hash()
 var pending=["apply","apply","cancel","cancel","restart","restart"]
 var commands=[]
 var path="user://generated-ownership.json"
 var baseline=m.items.duplicate(true)
 var groups=m.dining_sets.duplicate(true)
 var balance=m.coins
 var next_id=m._next_item_id
 var packed=false
 while not pending.is_empty():
  var decision=pending.pop_at(rng.randi_range(0,pending.size()-1))
  commands.append(["restore" if packed else "pack",decision])
  m.begin_decoration_session()
  var winner=Plan.new()
  var rival=Plan.new()
  var first
  var competing
  if packed:
   first=winner.prepare(m,kind,-1,0,Vector2i(3,6),[],Plan.Context.DECORATE,Plan.Source.STORAGE,id)
   competing=rival.prepare(m,kind,-1,0,Vector2i(3,6),[],Plan.Context.DECORATE,Plan.Source.STORAGE,id)
  else:
   first=winner.prepare_store(m,id)
   competing=rival.prepare_sell(m,id,Plan.Context.DECORATE)
  var label=kind+" seed="+str(rng.seed)+" commands="+JSON.stringify(commands)
  if not first.ok or not competing.ok or not winner.commit(m,first):
   suite.check(false,label+" competing plans unavailable: "+m.last_error)
   return
  suite.check(not rival.commit(m,competing) and m.coins==balance,label+" stale owner cannot publish")
  if decision=="apply":
   m.finish_decoration_session()
   packed=not packed
  elif decision=="cancel":
   suite.check(m.cancel_decoration_session(),label+" cancel")
  # On restart, deliberately save while still editing and discard the model.
  var recovered=Model.new()
  if not m.save(path) or not recovered.load_save(path):
   suite.check(false,label+" recovery: "+m.last_error+" "+recovered.last_error)
   return
  m=recovered
  suite.check(m.coins==balance and m._next_item_id==next_id,label+" wallet and next ID conserved")
  suite.check(m.get_item(id).is_empty()==packed and m.stored_ids(kind)==([id] if packed else []),label+" one owner")
  if not packed:
   suite.check(m.items==baseline and m.dining_sets==groups and m.storage.items.is_empty(),label+" original identity, members and basis")
 # Two applied transitions return the product to the floor. Cash out once.
 m.begin_decoration_session()
 var sale=Plan.new()
 var quote=sale.prepare_sell(m,id,Plan.Context.DECORATE)
 var refund=int(paid/2)
 suite.check(quote.ok and quote.refund==refund and sale.commit(m,quote) and not sale.commit(m,quote),kind+" one sale at purchased basis")
 m.finish_decoration_session()
 var final=Model.new()
 suite.check(m.save(path) and final.load_save(path) and final.coins==balance+refund and final._next_item_id==next_id and final.get_item(id).is_empty() and final.storage.items.is_empty(),kind+" durable sale without ID reuse")
 print("OWNER_SEQUENCE ",JSON.stringify([kind,rng.seed,commands,final.coins]))

# Invoked only after test_storage's disposable-profile guard.
static func run(suite):
 for packed in [false,true]:
  var path="user://storage-catalog-%s.json"%str(packed)
  var definition={"kind":"qa_retired_plant","name":"QA plant","price":45}
  var kind=definition.kind
  var owner=suite.fresh()
  suite.check(owner.save(path),"create pre-extension profile")
  owner.catalog.append(definition)
  suite.check(owner.load_save(path),"extended catalog can read the pre-extension profile")
  var id=owner._next_item_id
  var balance=owner.coins
  if not owner.place(kind,3,6):
   suite.check(false,"synthetic furnishing placement failed: "+owner.last_error)
   continue
  if packed:
   owner.begin_decoration_session()
   suite.check(suite.store(owner,id),"pack the synthetic furnishing")
   owner.finish_decoration_session()
  if not owner.save(path):
   suite.check(false,"save while the definition is available: "+owner.last_error)
   continue
  var original=FileAccess.get_file_as_bytes(path)
  var reader=suite.fresh()
  var before=reader.save_data().duplicate(true)
  suite.check(not reader.load_save(path) and not reader.last_error.is_empty() and reader.save_data()==before,"older reader rejects unknown asset without partial publication")
  owner.catalog.erase(definition)
  owner.coins+=1 # Ensure an accidental replacement changes the bytes.
  suite.check(not owner.save(path) and kind in owner.last_error and str(id) in owner.last_error,"missing definition must block replacement and identify the asset")
  suite.check(FileAccess.get_file_as_bytes(path)==original,"last readable profile remains byte-identical")
  reader.catalog.append(definition)
  suite.check(reader.load_save(path),"restoring the definition recovers the original profile")
  var item=reader.storage.items[0] if packed and not reader.storage.items.is_empty() else reader.get_item(id)
  suite.check(item.get("id")==id and item.get("kind")==kind and item.get("paid_cost")==45 and reader.coins==balance-45,"identity, basis and payment survive recovery")
  suite.check(reader.stored_ids(kind)==([id] if packed else []) and reader.get_item(id).is_empty()==packed,"exactly one owner after recovery")
  owner.catalog.append(definition)
  suite.check(owner.save(path),"restored catalog permits saving again")
  var physical=owner.storage.items[0] if packed and not owner.storage.items.is_empty() else owner.get_item(id)
  physical.kind="table_set"
  suite.check(owner.save_data().is_empty() and "table_set" in owner.last_error,"logical dining product cannot occupy a physical record")
