from pathlib import Path
import sys
root=Path(sys.argv[1])
p=root/'scripts/core/cafe_model.gd'
s=p.read_text()
def swap(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b,1)
swap('func save_data()->Dictionary:\n\tif not indoor_trial.is_empty():return _save_data_error("Private indoor trial: occupied state cannot use the ordinary save format")\n','func save_data()->Dictionary:\n\tif not indoor_trial.is_empty():return _save_data_error("Private indoor trial: occupied state cannot use the ordinary save format")\n\treturn _encode_stock_save_data()\n\nfunc _encode_stock_save_data()->Dictionary:\n')
swap('\tvar data: Dictionary = json.data\n\tif data.get("schema") != SAVE_SCHEMA','\treturn _load_stock_save_data(json.data, original_payload, allow_enclosed_staff)\n\nfunc _load_stock_save_data(data:Dictionary, original_payload:String, allow_enclosed_staff:bool=false)->bool:\n\tif data.get("schema") != SAVE_SCHEMA')
swap('used_tables[customer.table_id]=true;used_chairs[customer.chair_id]=true','used_tables[int(customer.table_id)]=true;used_chairs[int(customer.chair_id)]=true')
p.write_text(s)

