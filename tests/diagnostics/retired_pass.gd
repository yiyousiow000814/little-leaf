extends SceneTree
const Model=preload("res://scripts/core/cafe_model.gd")
const Migration=preload("res://scripts/persistence/retire_pass.gd")

func _initialize():
	var model=Model.new()
	assert(model.price_of("counter")==-1 and not model.place("counter",7,1))
	assert(model.price_of("bookshelf")==110 and model.get_item(6).kind=="table")
	assert(model.price_of("rug")==-1 and not model.place("rug",7,1))
	model.storage_used=true
	var snapshot=model.save_data()
	assert(not snapshot.is_empty(),model.last_error)
	var path="user://retired-pass-fixture-%s.json"%Time.get_ticks_usec()
	snapshot.items.append({"id":4,"kind":"counter","x":8,"z":2,"rot":0})
	snapshot.storage.items.append({"id":5,"kind":"counter","x":9,"z":2,"rot":1,"paid_cost":90})
	var first=snapshot.next_item_id
	snapshot.items.append({"id":first,"kind":"rug","x":7,"z":1,"rot":0})
	snapshot.storage.items.append({"id":first+1,"kind":"rug","x":7,"z":2,"rot":0,"paid_cost":50})
	snapshot.next_item_id+=2
	var file=FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(snapshot))
	file.close()
	var after=Model.new()
	var loaded=after.load_save(path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	assert(loaded,after.last_error)
	var clean=after.save_data()
	assert(clean.items==model.save_data().items and clean.storage.items.is_empty())
	assert(after.coins==model.coins and clean.next_item_id==snapshot.next_item_id)
	assert(not JSON.stringify(clean).contains('"counter"'))
	assert(not JSON.stringify(clean).contains('"rug"'))
	assert(after.floor_finishes==model.floor_finishes)
	var hold={"hosts":[{"id":first,"kind":"rug"},{"id":6,"kind":"table"}]}
	Migration.apply({"runtime":{"service":{"layout_hold":hold}}})
	assert(hold.hosts.size()==1 and hold.hosts[0].id==6)
	var record={"guest_id":1,"meal_pass_id":4,"plate_target_id":4,"plate_owner":"counter","meal_ready":true,"pass_reserved":true}
	var worker={"station_id":4,"job_kind":"deliver_meal","job_step":0,"index":2}
	snapshot.runtime.service={"records":[record],"staff":[worker]}
	Migration.apply(snapshot)
	assert(record.plate_owner=="station" and record.plate_target_id==1 and record.meal_station_id==1 and not record.pass_reserved)
	assert(worker.station_id==-1 and worker.job_kind=="" and worker.index==0)
	snapshot.items.append({"id":4,"kind":"counter"})
	var waiting={"plate_owner":"counter","plate_target_id":4,"meal_pass_id":4}
	var carried={"plate_owner":"staff","plate_staff_index":0,"meal_pass_id":4}
	var waiter={"station_id":4,"job_kind":"deliver_meal","job_step":0,"job_guest_id":7}
	snapshot.runtime.service={"records":[record,waiting,carried],"staff":[waiter]}
	Migration.apply(snapshot)
	assert(waiting.plate_owner=="kitchen" and not waiting.meal_ready and waiting.plate_target_id==-1)
	assert(waiter.job_step==1 and waiter.job_guest_id==7 and carried.meal_pass_id==-1)
	print("PASS no rug or counter in catalog, fresh layout, placed or stored save, direct stove custody")
	quit()
