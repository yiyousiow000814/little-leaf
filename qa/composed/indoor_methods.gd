func _indoor_trial_enter(visitor:Dictionary)->bool:
	if not operating_open or not indoor_trial.is_empty() or visitor.get("phase")!="outside_queue":return false
	var point:=Vector2(float(visitor.x),float(visitor.z))
	var forbidden:Dictionary={}
	for item in items:
		if item.kind in ["stove","beverage","sink","counter","register"]:
			forbidden[workface_cell(item)]=true
	for pair in _seating_pairs():
		for cell in chair_egress_cells(int(pair.chair_id),int(pair.table_id)):forbidden[cell]=true
	var entries:=boundary_entries()
	for entry in entries:forbidden[entry.cell]=true
	for entry in entries:
		for offset in [Vector2i.RIGHT,Vector2i.RIGHT+Vector2i.UP,Vector2i.RIGHT+Vector2i.DOWN,Vector2i(2,0)]:
			var hold:Vector2i=entry.cell+offset
			if forbidden.has(hold):continue
			var inside:=path_between(entry.cell,hold)
			if inside.is_empty():continue
			var lane:=Vector2(ARRIVAL_LANE_X,point.y)
			var route:Array[Vector2]=[lane]
			route.append_array(_exterior_approach(entry,true))
			for cell in inside:route.append(cell_center(cell))
			if not _indoor_trial_route_clear(point,route):continue
			indoor_trial={"id":visitor.id,"x":point.x,"z":point.y,"heading":visitor.heading,"phase":"walk_in","route":route,"route_index":0,
				"wait_seconds":visitor.wait_seconds,"origin_z":visitor.origin_z,"entry_cell":entry.cell,"entry_outside":entry.outside,
				"entry_direction":entry.direction,"seated":false,"waiting":false,"table_id":-1,"chair_id":-1}
			outside_queue.erase(visitor)
			return true
	return false

func _indoor_trial_route_clear(position:Vector2,route:Array)->bool:
	for target in route:
		if segment_blocked(position,target):return false
		position=target
	return true

func _indoor_trial_step(delta:float)->void:
	var row:=indoor_trial
	var point:=Vector2(float(row.x),float(row.z))
	if row.phase=="indoor_wait":
		row.wait_seconds=float(row.wait_seconds)+delta
		if operating_open and row.wait_seconds<OutsideQueue.WAIT_SECONDS:
			_indoor_trial_promote(row,point)
			return
		var origin:float=row.origin_z
		var from:=Vector2i(floori(point.x),floori(point.y))
		for entry in boundary_entries():
			var inside:=path_between(from,entry.cell)
			if inside.is_empty():continue
			var exit_route:Array[Vector2]=[]
			for cell in inside:exit_route.append(cell_center(cell))
			exit_route.append_array(_exterior_approach(entry,false,cell_center(entry.outside).y))
			var final_y:float=exit_route[-1].y
			exit_route.append(Vector2(ARRIVAL_LANE_X,final_y))
			exit_route.append(Vector2(ARRIVAL_LANE_X,origin))
			if not _indoor_trial_route_clear(point,exit_route):continue
			row.route=exit_route;row.route_index=0;row.phase="walk_out";row.waiting=false
			break
	if row.phase not in ["walk_in","walk_out"]:return
	var budget:=WALK_SPEED*delta
	while budget>.000001 and int(row.route_index)<row.route.size():
		var target:Vector2=row.route[int(row.route_index)]
		var distance:=point.distance_to(target)
		if distance<.000001:
			row.route_index+=1
			continue
		var step:=minf(budget,distance)
		var heading:=point.direction_to(target)
		var proposed:=point+heading*step
		if segment_blocked(point,proposed):break
		row.heading=heading;point=proposed;budget-=step
		if step+.000001>=distance:point=target;row.route_index+=1
	row.x=point.x;row.z=point.y
	if int(row.route_index)<row.route.size():return
	if row.phase=="walk_out":
		indoor_trial={}
	else:
		row.phase="indoor_wait";row.waiting=true

func _indoor_trial_promote(row:Dictionary,point:Vector2)->bool:
	var used_tables:Dictionary={}
	var used_chairs:Dictionary={}
	var arriving:=0
	for customer in customers:
		if bool(customer.get("withdrawn",false)):continue
		used_tables[customer.table_id]=true;used_chairs[customer.chair_id]=true
		if customer.phase=="arriving":arriving+=1
	if arriving>=MAX_ARRIVING:return false
	for pair in _seating_pairs():
		if used_tables.has(pair.table_id) or used_chairs.has(pair.chair_id):continue
		var guest={"id":row.id,"table_id":pair.table_id,"chair_id":pair.chair_id,
			"mobility":{},"phase":"arriving","elapsed":0.0,"duration":0.0,"x":point.x,"z":point.y,"paid":false,
			"seated":false,"admitted":true,"withdrawn":false,"exit_completed":false,"meal_abandoned":false,
			"route":[],"route_index":0,"heading":row.heading,"service_cell":row.entry_cell,"waiting":false,"exterior_exit":false,
			"entry_cell":row.entry_cell,"entry_direction":row.entry_direction,"entry_outside":row.entry_outside,
			"departure_blocked":false,"dismounting":false,"egress_cell":Vector2i(-100,-100),"dismount_progress":0.0}
		if not reroute_guest(guest):continue
		guest.duration=_route_length(point,guest.route)/WALK_SPEED
		Checkout.init_guest(self,guest)
		guest.table_service_direction=_table_service_direction_in(get_item(int(pair.table_id)),items)
		customers.append(guest);indoor_trial={}
		return true
	return false
