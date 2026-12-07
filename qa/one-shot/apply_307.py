from pathlib import Path
import sys
root = Path(sys.argv[1])
main = root / "scripts/main.gd"
floor = root / "scripts/gameplay/cafe_floor_tasks.gd"

def replace_once(path, before, after):
    raw = path.read_bytes()
    assert raw.count(before) == 1, path
    path.write_bytes(raw.replace(before, after))

replace_once(
    main,
    b'\t\trecord.trash_owner="staff";record.trash_staff_index=index;record.trash_target_id=-1',
    b'\t\tif OS.has_feature("pc"):\n\t\t\trecord.trash_owner="disposed";record.trash_staff_index=-1;record.trash_target_id=-1\n'
    b'\t\telse:\n\t\t\trecord.trash_owner="staff";record.trash_staff_index=index;record.trash_target_id=-1',
)
replace_once(
    floor,
    b' if action=="sweeping" and phase>=1.0 and entry.trash_owner=="floor":entry.trash_owner="staff";entry.trash_staff_index=index;entry.trash_target_id=-1',
    b' if action=="sweeping" and phase>=1.0 and entry.trash_owner=="floor":\n'
    b'  if OS.has_feature("pc"):entry.trash_owner="disposed";entry.trash_staff_index=-1;entry.trash_target_id=-1\n'
    b'  else:entry.trash_owner="staff";entry.trash_staff_index=index;entry.trash_target_id=-1',
)
