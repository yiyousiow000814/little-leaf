
from pathlib import Path
import sys
p=Path(sys.argv[1])/'scripts/rendering/illustrated_cafe.gd'
b=p.read_bytes()
nl=b'\r\n' if b'\r\n' in b else b'\n'
s=b.decode().replace('\r\n','\n')
anchor='func _draw_street_people(show_service:bool, scenery_tree:Dictionary={}):\n'
assert s.count(anchor)==1
s=s.replace(anchor, '''func _indoor_trial_depth_entry(show_service:bool)->Dictionary:
	if not show_service:return {}
	var guest:Dictionary=game.model.indoor_trial
	if guest.is_empty() or float(guest.x)<0.0 or float(guest.z)<0.0:return {}
	var key="guest_%s"%guest.id
	var p=_render_position(key,Vector2(float(guest.x),float(guest.z)))
	if not _render_anchor_visible(iso(p.x,p.y)):return {}
	return {"depth":p.x+p.y+.15,"type":"guest","entry":guest}

'''+anchor,1)
anchor='\t\t\tif split:entities.append({"depth":surface_depth+.02,"type":"guest","entry":guest,"reach_overlay":true})\n'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\tvar waiting_entry=_indoor_trial_depth_entry(show_service)\n\tif not waiting_entry.is_empty():entities.append(waiting_entry)\n',1)
p.write_bytes(s.encode().replace(b'\n',nl))

