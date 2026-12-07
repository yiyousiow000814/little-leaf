from pathlib import Path
import sys
root=Path(sys.argv[1])
def patch(path,pairs):
 q=root/path
 s=q.read_text()
 for old,new in pairs:
  assert s.count(old)==1,(path,old)
  s=s.replace(old,new,1)
 q.write_text(s)

patch("scripts/core/cafe_model.gd",[
 ("func _indoor_trial_route_clear(position:Vector2,route:Array)->bool:",'''# Saved ingress/egress is driven by cardinal tile paths. A decoded
# cut through an intermediate occupied cell is not a valid authored route.
func _indoor_save_segment_clear(a:Vector2,b:Vector2)->bool:
	if not a.is_finite() or not b.is_finite() or segment_blocked(a,b):return false
	var length:=a.distance_to(b)
	if length>256.0:return false
	var samples:=maxi(1,ceili(length*4.0))
	var orthogonal:bool=absf(a.x-b.x)<.001 or absf(a.y-b.y)<.001
	for i in range(samples+1):
		var p:=a.lerp(b,float(i)/float(samples))
		if p.x<0.0 or p.y<0.0:continue
		if not orthogonal or not _walkable(Vector2i(floori(p.x),floori(p.y))):return false
	return true

func _indoor_trial_route_clear(position:Vector2,route:Array)->bool:'''),
])
patch("scripts/persistence/native_indoor_trial_save.gd",[
 ("		if not m._indoor_trial_route_clear(p,route.slice(index)):return null",'''		var from_pos:Vector2=p
		for target in route.slice(index):
			if not m._indoor_save_segment_clear(from_pos,target):return null
			from_pos=target'''),
])
patch("parking_native_pack.gd",[
 ("static func clear(a:Vector2,b:Vector2,geometry)->bool:return not geometry.segment_blocked(a,b)","static func clear(a:Vector2,b:Vector2,geometry)->bool:return geometry._indoor_save_segment_clear(a,b)"),
])
patch("parking_v2.gd",[
 ('"walking_return","boarded"]\nconst CARDINAL','"walking_return","boarded","stayed_aboard"]\nconst CARDINAL'),
 ('\tvar diners:Dictionary={}\n\tvar markers:Dictionary={}', '\tvar diners:Dictionary={}\n\tvar all_diners:Dictionary={}\n\tvar markers:Dictionary={}'),
 ('\t\tseen[gid]=true\n\t\tif guest.has', '\t\tseen[gid]=true\n\t\tall_diners[gid]=guest\n\t\tif guest.has'),
 ('''			if (car.phase=="car_arriving" and phase!="reserved") or (car.phase=="car_departing" and phase!="boarded") or (car.phase=="parked" and phase=="reserved"):return reject("car moved before all members reached legal custody")''',
 '''			if (car.phase=="car_arriving" and phase!="reserved") or (car.phase=="car_departing" and phase not in ["boarded","stayed_aboard"]):return reject("car moved before all members reached legal custody")'''),
 ('''			if (phase=="reserved" and ix!=0) or (phase in ["queued","reception","dining","boarded"] and ix!=canonical.size()) or (phase in ["walking_in","walking_return"] and ix==canonical.size()):return reject("member route conflicts with phase")''',
 '''			if (phase in ["reserved","stayed_aboard"] and ix!=0) or (phase in ["queued","reception","dining","boarded"] and ix!=canonical.size()) or (phase in ["walking_in","walking_return"] and ix==canonical.size()):return reject("member route conflicts with phase")
			if phase=="stayed_aboard" and (not member.cancelled or not (member.walk_position as Vector2).is_equal_approx(Parking.door_point(bay))):return reject("person who never disembarked has invalid custody")'''),
 ('''			elif diners.has(id):return reject("parking member exists in unexpected service ledger")''','''			elif all_diners.has(id):
				var retired:Dictionary=all_diners[id]
				if not (retired.get("parking_visit",false) and retired.phase in ["dirty","cleaning"] and phase in ["walking_return","boarded"]):return reject("parking member exists in unexpected service ledger")'''),
])
