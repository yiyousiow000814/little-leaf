# 贝壳岛, with the 3D project (Shell-Sync, 2026-12-27): two pairs of houses stood too close, an umbrella stood in the water, a few huts had no door in the data.
# 12162 keeps its place (one step east and it would stand on the pavement): 12166 goes the whole 2.24 m west instead
import math
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union
from shapely.affinity import translate
def _at(x,y): return next(b for b in BL if b['g'].centroid.distance(Point(x,y))<.6)
YK_={'sandlot','garden','court','court_d','lawn'}
for (cx,cy),d in(((5824.42,15816.97),-2.24),((5782.68,15838.59),.63),((5773.02,15844.25),-.63)):
    b=_at(cx,cy);old=b['g'];dr=b['door'];st=[g for g in S['f'] if g.distance(Point(dr))<.3 and g.area<12];b['g']=translate(old,d)
    b['parts']=[(p[0]+d,*p[1:]) for p in b['parts']];b['door']=(dr[0]+d,dr[1]);a=b['dr'][0];ux,uy=math.cos(a),math.sin(a);n=b['g']
    # the yard: out from under the house, and the ground it left goes to the yard beside
    oth=unary_union([q['g'] for q in BL if q['g'].distance(old)<8]);ys=[t for t in AR if t['k'] in YK_ and t['g'].distance(old)<.6 and t['g'].area<900]
    for t in ys:
        u=t['g'].difference(n.buffer(.02));u=max(getattr(u,'geoms',[u]),key=lambda q:q.area);t['g']=u
    left=old.buffer(.35,join_style=2).difference(oth.buffer(.02)).difference(unary_union(S['w']+[l for l in S['f'] if l not in st]+[t['g'] for t in ys]));y=max(ys,key=lambda t:t['g'].buffer(.1).intersection(left).area);u=unary_union([y['g'],left.buffer(.05)]).buffer(.02).buffer(-.02).difference(oth);y['g']=max(getattr(u,'geoms',[u]),key=lambda q:q.area)
    # the way from the door to the pavement
    S['f'][:]=[g for g in S['f'] if not any(g is s for s in st)];w=unary_union([g for g in S['w'] if g.distance(n)<9]);ray=LineString([b['door'],(b['door'][0]+ux*8,b['door'][1]+uy*8)]).intersection(w);L=ray.distance(Point(b['door'])) if not ray.is_empty else None
    if L is not None: S['f'].append(LineString([(b['door'][0]-ux*.05,b['door'][1]-uy*.05),(b['door'][0]+ux*(L+1.2),b['door'][1]+uy*(L+1.2))]).buffer(.68,cap_style=2).difference(w).difference(n.buffer(-.02)));S['f'][-1]=max(getattr(S['f'][-1],'geoms',[S['f'][-1]]),key=lambda q:q.area)
    print('house',round(b['g'].centroid.x,2),round(b['g'].centroid.y,2),'door to pavement',L,'nearest house',round(min(q['g'].distance(n) for q in BL if q is not b),2),'on pavement',round(w.intersection(n).area,2))
# doors
_at(5804.4,15890.9)['door']=(5801.398,15897.0954)
for (cx,cy),o,(ux,uy) in(((5909.2,15916.6),(5909.2,15914.7981),(0,-1)),((5736.5,15938.6),(5736.3907,15939.9995),(-.058722,.998274)),((5815.1,15930.1),(5815.4239,15931.5063),(.2356,.97185)),((5851.4,15956.9),(5850.5301,15956.3924),(-.886585,-.462566)),((5806.7,15988.5),(5806.4944,15987.4511),(-.188847,-.982006))):
    b=_at(cx,cy);b['door']=o;b['dr']=(math.atan2(uy,ux),1)
# the umbrella stands on the pier, the ring hangs a little farther along
for i,p in enumerate(PT):
    q=Point(p[1],p[2])
    if p[0]=='umbrella' and q.distance(Point(5878.4,15739.35))<.5: PT[i]=(p[0],5874.176,15746.074,*p[3:]);print('umbrella')
    elif p[0]=='lifering' and q.distance(Point(5873.0,15745.8))<.6: PT[i]=(p[0],p[1]-2.5,p[2]+3.2,*p[3:]);print('ring')
    elif p[0]=='sp_25' and q.distance(Point(5817.9,15813.2))<.6: _sg=i
# walls that ended at the old walls of the houses
_hb=unary_union([b['g'] for b in BL if b['g'].distance(Point(5800,15830))<45])
for l in LN:
    if l['k'] in('fence','hedge') and l['l'].distance(Point(5798,15828))<45 and l['l'].intersection(_hb.buffer(-.05)).length>.05:
        u=l['l'].difference(_hb);l['l']=max(getattr(u,'geoms',[u]),key=lambda q:q.length);print('wall cut',l['k'],[round(v,1) for v in l['l'].bounds])
