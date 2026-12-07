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
