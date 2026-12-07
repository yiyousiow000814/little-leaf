from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(path, pairs):
 p=r/path
 s=p.read_text()
 for a,b in pairs:
  assert s.count(a)==1,(path,a)
  s=s.replace(a,b,1)
 p.write_text(s)
edit("parking_v2.gd",[
 ('(car.phase=="car_arriving" and phase!="reserved")','(car.phase=="car_arriving" and phase not in ["reserved","stayed_aboard"])')
])
edit("scripts/core/cafe_model.gd",[
 ('func _encode_stock_save_data(parking_writer:Callable=Callable())->Dictionary:\n','func _encode_stock_save_data(parking_writer:Callable=Callable())->Dictionary:\n\tif OS.has_feature("web") and parking_writer.is_valid():return _save_data_error("Native parking capability required")\n'),
 ('func _load_stock_save_data(data:Dictionary, original_payload:String, allow_enclosed_staff:bool=false,parking_reader:Callable=Callable())->bool:\n','func _load_stock_save_data(data:Dictionary, original_payload:String, allow_enclosed_staff:bool=false,parking_reader:Callable=Callable())->bool:\n\tif OS.has_feature("web") and parking_reader.is_valid():return _fail("Native parking capability required")\n'),
 ('\t\tgeometry._sync_floor_bounds()\n\t\tparking_check=parking_reader.call','\t\tgeometry._sync_floor_bounds()\n\t\tgeometry._wall_index_revision=-1;geometry._collision_revision=-1\n\t\tgeometry._navigation_signature.clear();geometry._navigation_cells.clear()\n\t\tparking_check=parking_reader.call'),
])
edit("scripts/main.gd",[
 ('func _load_startup():\n','''func _qualify_native_reception(args:Array)->bool:
	if OS.has_feature("web") or not "--qualify-native-reception" in args or save_writes_suppressed:return false
	var xdg:=OS.get_environment("XDG_DATA_HOME")
	return not xdg.is_empty() and "joined-saveguard" in xdg and OS.get_user_data_dir().begins_with(xdg+"/")

func _load_startup():
'''),
 ('''	# Each prior build remains a read-only import source. An invalid priority''','''	var joined:=_qualify_native_reception(args)
	if joined and FileAccess.file_exists(IndoorTrialSave.PATH):
		startup_save_source=IndoorTrialSave.PATH
		var recovered:Variant=IndoorTrialSave.open_trial(Model,true)
		if recovered!=null:
			model=recovered
			SaveLog.record("read_accepted",{"layer":"native","source":"native-reception-profile"})
			return
		SaveLog.record("read_failure",{"layer":"native","code":"NATIVE_RECEPTION_VALIDATION_FAILED"})
		save_recovery_blocked=true;paused=true
		MinimalStart.apply(model);return
	# Each prior build remains a read-only import source. An invalid priority'''),
 ('''		if model.load_save(source):
			SaveLog.record("read_accepted",{"layer":"native","source":"native-primary" if source==SAVE_FILE else "native-import"})''','''		if model.load_save(source):
			model.indoor_trial_enabled=joined
			SaveLog.record("read_accepted",{"layer":"native","source":"native-primary" if source==SAVE_FILE else "native-import"})'''),
 ('''	SaveLog.record("read_accepted",{"layer":"native","source":"fresh"})
	fresh_start=true;MinimalStart.apply(model)''','''	SaveLog.record("read_accepted",{"layer":"native","source":"fresh"})
	fresh_start=true;MinimalStart.apply(model)
	model.indoor_trial_enabled=joined'''),
 ('''	var wrote:bool=IndoorTrialSave.save_trial(model,true) if model.indoor_trial_enabled else model.save(SAVE_FILE)
	if not wrote:''','''	var wrote:bool=IndoorTrialSave.save_trial(model,true) if model.indoor_trial_enabled else model.save(SAVE_FILE)
	if not wrote:
		if model.indoor_trial_enabled and model.last_error=="":model.last_error="Could not replace the native reception save; previous file unchanged"''')
])
