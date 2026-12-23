extends RefCounted
## One-way load migration. Never change balances, checkout registers or unrelated IDs.
static func _remove(entries, ids:Dictionary):
	if not entries is Array:return
	for i in range(entries.size()-1,-1,-1):
		var entry=entries[i]
		if entry is Dictionary and entry.get("kind") in ["counter","rug","bin"] and is_number(entry.get("id")):
			# Only former meal counters can own kitchen jobs.
			if entry.kind=="counter":ids[int(entry.id)]=true
			entries.remove_at(i)

static func apply(data:Dictionary):
	var ids={}
	_remove(data.get("items"),ids)
	var stock=data.get("storage")
	if stock is Dictionary:_remove(stock.get("items"),ids)
	var runtime=data.get("runtime")
	if not runtime is Dictionary:return
	var service=runtime.get("service")
	if not service is Dictionary:return
	var hold=service.get("layout_hold",{})
	if hold is Dictionary:_remove(hold.get("hosts"),ids)
	if ids.is_empty() or not service.get("staff") is Array or not service.get("records") is Array:return
	if hold is Dictionary:
		for pair in [["guests","record"],["staff","refs"]]:
			var rows=hold.get(pair[0])
			if not rows is Array:continue
			for row in rows:
				if not row is Dictionary or not row.get(pair[1]) is Dictionary:continue
				var refs=row[pair[1]]
				for key in ["meal_pass_id","plate_target_id","station_id"]:
					if is_number(refs.get(key)) and ids.has(int(refs[key])):refs.erase(key)
	if not data.get("items") is Array:return
	var held={}
	var free=[]
	for item in data.items:
		if item is Dictionary and item.get("kind")=="stove" and is_number(item.get("id")):free.append(int(item.id))
	for rec in service.records:
		if not rec is Dictionary:return
		if rec.get("plate_owner")=="staff" and is_number(rec.get("plate_staff_index")):
			held[int(rec.plate_staff_index)]=true
		if rec.get("plate_owner")=="station" and is_number(rec.get("plate_target_id")):free.erase(int(rec.plate_target_id))
	for worker in service.staff:
		if not worker is Dictionary:return
		if worker.get("job_kind")=="cook" and is_number(worker.get("station_id")):free.erase(int(worker.station_id))
	for rec in service.records:
		var moved=rec.get("plate_owner")=="counter"
		if moved or (is_number(rec.get("meal_pass_id")) and ids.has(int(rec.meal_pass_id))) or rec.get("pass_reserved")==true:
			rec.meal_pass_id=-1
			rec.pass_reserved=false
		if not moved:continue
		# Return a finished dish to a free stove. A fully occupied kitchen
		# needs a new cooking offer, never two plates on one burner.
		var stove=free.pop_front() if not free.is_empty() else -1
		rec.plate_owner="station" if stove>=0 else "kitchen"
		rec.meal_ready=stove>=0
		rec.meal_station_id=stove
		rec.plate_target_id=stove
	for index in service.staff.size():
		var worker=service.staff[index]
		if not is_number(worker.get("station_id")) or not ids.has(int(worker.station_id)):continue
		worker.station_id=-1
		if worker.get("job_kind")=="deliver_meal" and worker.get("job_step")==0:
			worker.job_elapsed=0.0
			worker.path=[]
			worker.index=0
			if held.has(index):
				worker.job_step=1
				continue
			worker.job_guest_id=-1
			worker.job_token=-1
			worker.job_kind=""

static func is_number(value)->bool:
	return value is int or value is float
