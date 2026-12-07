from pathlib import Path
import sys
p = Path(sys.argv[1]) / 'scripts/core/cafe_model.gd'
s = p.read_text()
def swap(a,b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a,b,1)
swap('var outside_queue: Array[Dictionary] = []\n','var outside_queue: Array[Dictionary] = []\nvar indoor_trial_enabled: bool = false\nvar indoor_trial: Dictionary = {}\n')
swap('return visible+outside_queue+Parking.visual_walkers(self)','return visible+outside_queue+([] if indoor_trial.is_empty() else [indoor_trial])+Parking.visual_walkers(self)')
swap('\toutside_queue.clear()\n','\toutside_queue.clear()\n\tindoor_trial.clear()\n')
swap('"items","storage","storage_used","customers","outside_queue","parking_owned"', '"items","storage","storage_used","customers","outside_queue","indoor_trial","parking_owned"')
swap('\tParking.advance(self,delta)\n\tOutsideQueue.advance(self,delta)','\tParking.advance(self,delta)\n\tif not indoor_trial.is_empty():_indoor_trial_step(delta)\n\tOutsideQueue.advance(self,delta)')
swap('\tif not outside_queue.is_empty() or Parking.pending_count(self)>0:', '\tif not indoor_trial.is_empty() or not outside_queue.is_empty() or Parking.pending_count(self)>0:')
swap('\tvar oldest=Parking.oldest_pending(self)\n','\tif not indoor_trial.is_empty():return false\n\tvar oldest=Parking.oldest_pending(self)\n')
swap('\tif admitted:_admission_signature=[]\n\treturn admitted','\tif not admitted and indoor_trial_enabled and not OS.has_feature("web") and not parking_owned:\n\t\tadmitted=_indoor_trial_enter(visitor)\n\tif admitted:_admission_signature=[]\n\treturn admitted')
swap('func save_data()->Dictionary:\n','func save_data()->Dictionary:\n\tif not indoor_trial.is_empty():return _save_data_error("Private indoor trial: occupied state cannot use the ordinary save format")\n')
swap('func load_save(path: String = SaveContract.PRIMARY_FILE, allow_enclosed_staff: bool = false) -> bool:\n','func load_save(path: String = SaveContract.PRIMARY_FILE, allow_enclosed_staff: bool = false) -> bool:\n\tif not indoor_trial.is_empty():return _fail("Private indoor trial: refusing to replace an occupied state")\n')
s += '\n' + Path(sys.argv[2]).read_text()
p.write_text(s)
