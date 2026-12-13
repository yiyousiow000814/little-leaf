from pathlib import Path
from math import dist,sqrt,hypot
import json
b=Path(__file__).resolve().parent
a=json.loads((b.parent/'assets560/landed.json').read_bytes())
def project(x,z,h):return [39*(x-z),19.5*(x+z)-h]
def world(p,h):
 x=p[0]/39;z=(p[1]+h)/19.5
 return [(z+x)/2,(z-x)/2]
def ring(q,h):
 pts=[world(v,h) for v in q]
 assert len({tuple(round(i,4) for i in p) for p in pts})==4
 return pts
def half(q,h):
 pts=ring(q,h)
 vals=[abs(n) for p in pts for n in p]
 assert max(vals)-min(vals)<.00001
 return sum(vals)/len(vals)
def report(s):
 # Vertices are in the same camera basis in all four turns.
 top=half(s['top'],27)
 seat=half(s['seat'],18)
 apron=half(s['apron'],23.75)
 legs=half(s['feet'],1)
 for x,y in [(top,.5),(seat,8.75/39),(apron,15.3/39),(legs,10.88/39)]:assert abs(x-y)<.00001
 for style,sprite in [('table',s['top']),('seat',s['seat'])]:
  assert all(abs(n)<60 for p in sprite for n in p)
 dock=1-.37
 # 3D primitive reconstruction captures the original full heights and underside,
 # not an extrusion of the top all the way to the floor.
 front=dock-seat
 hip=dock-5/39
 forward=6/hypot(39,19.5)
 ankle=hip-forward
 across=3.75/39
 assert front>apron and ankle<apron<hip
 assert abs(s['apron_seat_height_delta']-1.6875)<1e-6
 return dict(turn=s['turn'],table_half=top,table_height=[24.5625,27],apron_half=apron,apron_height=[19.6875,23.75],seat_half=seat,seat_height=[15.5,18],leg_centerlines=ring(s['feet'],1),leg_height=[1,23.75],docked_center=dock,seat_to_apron_horizontal_gap=front-apron,hip_side=across,hip_center_from_table=hip,foot_same_plane_from_table=ankle,under_apron_same_plane=apron-ankle,height_budget=1.6875,seat_top_to_table_underside=6.5625,knee_clearance=s['knee_clearance'])
def stations():
 recs=json.loads((b/'saveguard/roles/pickup.json').read_bytes())
 rows=[]
 for r in recs:
  q=r['station'];a=r['logical'];v=r['stance']
  margin=lambda ctr:hypot(*[max(0,abs(x-y)-.5) for x,y in zip(ctr,q)])
  rows.append([r['tick'],margin(a),margin(v)])
 return rows
s=stations()
data=dict(reference='Local tile coordinates and vertical art units. Full docking. Legs are centerlines only. The ankle location assumes the seat plane. Neither this plane nor the 2D line width certifies physical knee depth.',dining=[report(x) for x in a['square_dining']],station_planes=a['station_reference'],drink_fields=['tick','logic to cabinet face, tiles','display anchor to cabinet face, tiles'],drink=s,wall_half_physical=.08,wall_half_visible=.13)
print(data['dining'][0],min(q[2] for q in s),max(q[2] for q in s))
(b/'limb1/volumes.json').write_text(json.dumps(data,indent=2))