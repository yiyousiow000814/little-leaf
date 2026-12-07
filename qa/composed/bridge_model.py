from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1, a
 s=s.replace(a,b,1)
replace('and indoor_trial_enabled and not OS.has_feature("web") and not parking_owned:', 'and indoor_trial_enabled and not OS.has_feature("web"):')
replace('func _indoor_trial_enter(visitor:Dictionary)->bool:', 'func _indoor_trial_enter(visitor:Dictionary)->bool:')
before='''			indoor_trial={"id":visitor.id,"x":point.x,"z":point.y,"heading":visitor.heading,"phase":"walk_in","route":route,"route_index":0,
				"wait_seconds":visitor.wait_seconds,"origin_z":visitor.origin_z,"entry_cell":entry.cell,"entry_outside":entry.outside,
				"entry_direction":entry.direction,"seated":false,"waiting":false,"table_id":-1,"chair_id":-1}
			outside_queue.erase(visitor)
			return true'''
after=before.replace('indoor_trial={','var prepared={').replace('			outside_queue.erase(visitor)','''			if not Parking.member_owner(self,int(visitor.id)).is_empty():
				return Parking.begin_reception(self,visitor,prepared)
			outside_queue.erase(visitor)
			indoor_trial=prepared''')
replace(before,after)
replace('func _indoor_trial_exit_route(point:Vector2,origin:float)->Array[Vector2]:','func _indoor_trial_exit_route(point:Vector2,origin:float,parking_bound:bool=false)->Array[Vector2]:')
replace('''		exit_route.append(Vector2(ARRIVAL_LANE_X,final_y))
		exit_route.append(Vector2(ARRIVAL_LANE_X,origin))
		if _indoor_trial_route_clear(point,exit_route):return exit_route''','''		exit_route.append(Vector2(ARRIVAL_LANE_X,final_y))
		if parking_bound:
			exit_route.append(Vector2(ARRIVAL_LANE_X,Parking.HANDOFF.y))
			exit_route.append(Parking.HANDOFF)
		else:exit_route.append(Vector2(ARRIVAL_LANE_X,origin))
		if _indoor_trial_route_clear(point,exit_route):return exit_route''')
replace('var exit_route:=_indoor_trial_exit_route(point,float(row.origin_z))','var exit_route:=_indoor_trial_exit_route(point,float(row.origin_z),row.has("parking_car_id"))')
replace('''	row.x=point.x;row.z=point.y
	if int(row.route_index)<row.route.size():return
	if row.phase=="walk_out":
		indoor_trial={}''','''	row.x=point.x;row.z=point.y
	if int(row.route_index)<row.route.size():return
	if row.phase=="walk_out":
		if row.has("parking_car_id"):
			Parking.return_reception(self,row)
		else:indoor_trial={}''')
replace('''		guest.table_service_direction=_table_service_direction_in(get_item(int(pair.table_id)),items)
		customers.append(guest);indoor_trial={}
		return true''','''		guest.table_service_direction=_table_service_direction_in(get_item(int(pair.table_id)),items)
		if row.has("parking_car_id"):
			return Parking.admit_reception(self,row,guest)
		customers.append(guest);indoor_trial={}
		return true''')
p.write_text(s)
