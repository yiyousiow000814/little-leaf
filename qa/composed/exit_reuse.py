from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(path, changes):
 p=r/path
 s=p.read_text()
 for a,b in changes:
  assert s.count(a)==1,(path,a)
  s=s.replace(a,b,1)
 p.write_text(s)
model='scripts/core/cafe_model.gd'
src=(r/model).read_text()
start=src.index('\t\tvar origin:float=row.origin_z\n',src.index('func _indoor_trial_step'))
end=src.index('\n\tif row.phase not in',start)
old=src[start:end]
exit_method='''func _indoor_trial_exit_route(point:Vector2,origin:float)->Array[Vector2]:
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
		if _indoor_trial_route_clear(point,exit_route):return exit_route
	return []

'''
edit(model,[
 (old,'\t\tvar exit_route:=_indoor_trial_exit_route(point,float(row.origin_z))\n\t\tif not exit_route.is_empty():\n\t\t\trow.route=exit_route;row.route_index=0;row.phase="walk_out";row.waiting=false'),
 ('func _indoor_trial_step(delta:float)->void:\n',exit_method+'func _indoor_trial_step(delta:float)->void:\n')
])
