from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path,pairs):
 p=root/path
 s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,(path,a)
  s=s.replace(a,b,1)
 p.write_text(s)

edit("scripts/world/cafe_parking.gd",[
 ("static func reserve_party(model,count:int)->bool:\n","""static func reserve_party(model,count:int)->bool:
	# Let migrated singleton traffic complete in its exact original contract.
	# No slot, identity, or saved phase may be coerced to start a v2 party.
	for existing in model.parking_visits:
		if not existing.has("members"):return false
""")
])
edit("scripts/persistence/native_indoor_trial_save.gd",[
 ("""	var rows:Array=[]
	if not model.indoor_trial.is_empty():
		var encoded:=_row_json(model.indoor_trial)
		if _decode_row(model,encoded,model.parking_owned)==null:""","""	var has_party:bool=model.parking_visits.any(func(car):return car.has("members"))
	var old_trip:bool=model.parking_visits.any(func(car):return not car.has("members"))
	if has_party and old_trip:
		model.last_error="Mixed legacy and canonical parking cannot be saved"
		return {}
	var rows:Array=[]
	if not model.indoor_trial.is_empty():
		var encoded:=_row_json(model.indoor_trial)
		if _decode_row(model,encoded,has_party or not model.indoor_trial.has("parking_car_id"))==null:"""),
 ('''	var b:Dictionary=model._encode_stock_save_data(Callable(Party,"pack") if model.parking_owned else Callable())''','''	var b:Dictionary=model._encode_stock_save_data(Callable(Party,"pack") if has_party else Callable())'''),
 ('''	if not _native(allow) or not model.indoor_trial_enabled:return false
	return write_preflight(preflight(model),allow)''','''	if not _native(allow) or not model.indoor_trial_enabled:return false
	# Save the frozen pre-Decorate state, exactly as stock native save does.
	# Done still serializes the validated proposed layout, not this baseline.
	if model.decoration_session_active:
		var baseline=model.get_script().new()
		baseline._copy_decoration_state(model._decoration_baseline)
		baseline.indoor_trial_enabled=true
		var saved:=write_preflight(preflight(baseline),allow)
		if not saved:model.last_error=baseline.last_error
		return saved
	return write_preflight(preflight(model),allow)'''),
 ('''		var row:Variant=_decode_row(model,obj.indoors[0])
		if row==null:return null''','''		var row:Variant=_decode_row(model,obj.indoors[0],true)
		if row==null or row.has("parking_car_id"):return null'''),
])
