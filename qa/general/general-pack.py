from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
a='''		var members=[_member(row)]
		if not row.get("trial_companion",{}).is_empty():members.append(_member(row.trial_companion))'''
b='''		var members:Array=[]
		for member in P.members_of(row):members.append(_member(member))'''
assert s.count(a)==1
s=s.replace(a,b)
i=s.index('static func _row(');j=s.index('static func load_checked(',i)
s=s[:i]+s[j:]
i=s.index('		# Current isolated runtime');j=s.index('	return {"ok":true,"state"',i)
s=s[:i]+'''		var r:Dictionary=car.duplicate(true)
		for member in r.members:member.bay=int(r.bay)
		visits.append(r)
'''+s[j:]
s=s.replace('row.get("trial_boarded",false) or row.phase=="car_departing"','row.phase=="car_departing"')
assert "trial_companion" not in s and "trial_boarded" not in s
p.write_text(s)
