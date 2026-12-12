extends RefCounted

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
