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
planner='scripts/gameplay/cafe_layout_reconcile.gd'
edit(planner,[
 ('static func plan(model,prior_items:Array,snapshot:Dictionary)->Dictionary:', 'static func _preflight(shadow,validator:Callable)->Dictionary:\n return validator.call(shadow) if validator.is_valid() else shadow.save_data()\n\nstatic func plan(model,prior_items:Array,snapshot:Dictionary,validator:Callable=Callable())->Dictionary:'),
 ('  var ordinary=shadow.save_data()','  var ordinary=_preflight(shadow,validator)'),
 (' var data=shadow.save_data()',' var data=_preflight(shadow,validator)')
])
main='scripts/main.gd'
s=(r/main).read_text()
anchor=next(line for line in s.splitlines() if line.startswith('const LayoutReconcile=') or line.startswith('const LayoutReconcile ='))
edit(main,[
 (anchor,anchor+'\nconst IndoorTrialSave=preload("res://scripts/persistence/native_indoor_trial_save.gd")'),
 ('func _toggle_edit():\n\tif save_recovery_blocked:return\n\tif not editing:', '''func _indoor_layout_preflight()->Callable:
	if model.indoor_trial_enabled and not OS.has_feature("web"):
		return Callable(IndoorTrialSave,"preflight")
	return Callable()

func _toggle_edit():
	if save_recovery_blocked:return
	var committed_indoor_trial:=false
	if not editing:'''),
 ('\t\tvar proposal=LayoutReconcile.plan(model,model._decoration_baseline.items,_current_service_snapshot())', '''
		var validator:=_indoor_layout_preflight()
		var proposal=LayoutReconcile.plan(model,model._decoration_baseline.items,_current_service_snapshot(),validator)'''.lstrip('\n')),
 ('\t\t_publish_layout_plan(proposal)\n\t\tmodel.finish_decoration_session()', '''
		# Commit the already-validated private bytes before live publication.
		# Disk failure leaves the draft, its Cancel and both original saves intact.
		if validator.is_valid():
			if save_writes_suppressed or not IndoorTrialSave.write_preflight(proposal.data,true):
				model.last_error="Indoor test save could not be replaced";_update_ui();return
			committed_indoor_trial=true
		_publish_layout_plan(proposal)
		model.finish_decoration_session()'''.lstrip('\n')),
 ('\tif not editing:_save()\n\t_update_ui()\n\tcompact_ui.set_tray_open(editing)', '\tif not editing and not committed_indoor_trial:_save()\n\t_update_ui()\n\tcompact_ui.set_tray_open(editing)'),
 ('\treturn [model.navigation_signature().slice(1),hash(model.dining_sets),hash(model.duty_counts),capacity]', '''	var visitor_key:Array=[]
	if _indoor_layout_preflight().is_valid() and not model.indoor_trial.is_empty():
		# A visitor's arrival, phase transition or retirement can release a
		# blocked preflight. Do not retry on every pose/timer update.
		visitor_key=[int(model.indoor_trial.id),str(model.indoor_trial.phase)]
	return [model.navigation_signature().slice(1),hash(model.dining_sets),hash(model.duty_counts),capacity,visitor_key]'''),
 ('\tvar proposal=LayoutReconcile.plan(model,model.items,_service_save_snapshot())','\tvar proposal=LayoutReconcile.plan(model,model.items,_service_save_snapshot(),_indoor_layout_preflight())')
])
persist='scripts/persistence/native_indoor_trial_save.gd'
src=(r/persist).read_text()
start=src.index("static func save_trial(")
end=src.index('\tvar tmp:=PATH+".tmp"',start)
edit(persist,[
 ('\tif not _supported_point(m,p):return null','\tif not _supported_point(m,p) or m._furniture_body_error(m.items,[p])!="":return null'),
 ('\t\tif index!=route.size() or not p.is_equal_approx(route[-1]) or not _interior(m,p):return null','\t\tif index!=route.size() or not p.is_equal_approx(route[-1]) or not _interior(m,p):return null\n\t\tif m._indoor_trial_exit_route(p,float(j.origin_z)).is_empty():return null'),
 (src[start:end],'''static func preflight(model)->Dictionary:
	if OS.has_feature("web") or model.decoration_session_active:return {}
	var rows:Array=[]
	if not model.indoor_trial.is_empty():
		var encoded:=_row_json(model.indoor_trial)
		if _decode_row(model,encoded)==null:
			model.last_error="Indoor guest needs a clear body position and an outdoor exit"
			return {}
		rows.append(encoded)
	var b:Dictionary=model._encode_stock_save_data()
	if not _stock_ok(b):return {}
	var obj={"schema":Contract.SCHEMA,"version":VERSION,"new_reconstruction":true,"indoor_wait_format":FORMAT,"base":b,"indoors":rows}
	var payload:=JSON.stringify(obj,"\\t",true,true)
	if payload.to_utf8_buffer().size()>MAX_BYTES:
		model.last_error="Indoor save exceeds the original safe file limit"
		return {}
	return {"payload":payload,"format":FORMAT}

static func save_trial(model,allow:bool)->bool:
	if not _native(allow) or not model.indoor_trial_enabled:return false
	return write_preflight(preflight(model),allow)

static func write_preflight(receipt:Dictionary,allow:bool)->bool:
	if not _native(allow) or receipt.get("format")!=FORMAT or not receipt.get("payload") is String:return false
	var payload:String=receipt.payload
	if payload.to_utf8_buffer().size()>MAX_BYTES:return false
''')
])

