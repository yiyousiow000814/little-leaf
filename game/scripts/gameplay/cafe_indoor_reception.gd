extends RefCounted
## Plans a standing destination from the inside of a real entrance.
## The caller keeps visitor identity, docking and all seating claims.
const Navigation=preload("res://scripts/gameplay/cafe_indoor_navigation.gd")
const WAIT_RADIUS=4
const STATIONS=["stove","beverage","sink","counter","register"]

static func standing_route(model,entry:Vector2i,waiting_cells:Dictionary)->Dictionary:
	var entrances:Array=model.boundary_entries()
	if not entrances.any(func(row):return row.cell==entry):return {}
	var snapshot=Navigation.snapshot(model)
	for cell in waiting_cells:snapshot.solids[cell]=true
	if not Navigation.open_cell(snapshot,entry):return {}
	var protected=_protected_cells(model,entrances)
	var reachable=Navigation.reachable(snapshot,entry)
	var essential=protected.keys().filter(func(cell):return reachable.has(cell))
	var best:Dictionary={}
	for x in range(maxi(1,entry.x-WAIT_RADIUS),entry.x+WAIT_RADIUS+1):
		for z in range(entry.y-WAIT_RADIUS,entry.y+WAIT_RADIUS+1):
			var cell=Vector2i(x,z)
			if protected.has(cell) or not reachable.has(cell) or model.Checkout.is_door_landing(model,cell):continue
			var travel=Navigation.plan(snapshot,entry,cell)
			if travel.status!="found" or (not best.is_empty() and int(travel.cost)>=int(best.cost)):continue
			# Test an occupied standing spot against the same paths that got
			# the visitor inside. A guest waiting here cannot cut off service.
			snapshot.solids[cell]=true
			var remaining=Navigation.reachable(snapshot,entry)
			snapshot.solids[cell]=false
			if not essential.all(func(endpoint):return remaining.has(endpoint)):continue
			best=travel
			best["waiting_cell"]=cell
	return best

static func _protected_cells(model,entrances:Array)->Dictionary:
	var result:Dictionary=model.checkout_claims()
	for entry in entrances:result[entry.cell]=true
	for item in model.items:
		match str(item.kind):
			"table":
				for cell in model.table_service_cells(item):result[cell]=true
			"bin":
				for cell in model.bin_service_cells(item):result[cell]=true
			_:
				if item.kind not in STATIONS:continue
				var front:Vector2i=model.workface_cell(item)
				result[front]=true
				if item.kind in ["counter","register"]:
					result[Vector2i(item.x,item.z)*2-front]=true
	for pair in model._seating_pairs():
		for cell in model.chair_egress_cells(int(pair.chair_id),int(pair.table_id)):result[cell]=true
	return result
