# farm tracks turn in a curve, not on a point
import math,json
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
_ft=STRtree(S['f']+S['w']);_hz=[b['g'] for b in BL]+[a['g'] for a in AR if a['k'] in('water','lake','canalw','pond','moat','parking')]+[l['l'].buffer(.4) for l in LN if l['k'] in('stonewall','mudwall','lowwall','adobewall','whitewall','brook','ditch','fence','hedge')];_ht=STRtree(_hz)
ends_=[Point(r['l'].coords[e]) for r in RD if not r.get('gone') and r['l'].length>3 for e in(0,-1)];_et=STRtree(ends_);n=0;where=[]
for r in RD:
    if r.get('gone') or r['c'] not in('track','trail') or r['l'].length<16 or r.get('br') or r.get('tn') or r.get('bt') and any(r['bt']): continue
    c=[tuple(p[:2]) for p in r['l'].coords];o=[c[0]];ch=False
    for i in range(1,len(c)-1):
        p,q,s=o[-1],c[i],c[i+1];a,b=math.dist(p,q),math.dist(q,s)
        if min(a,b)<.5: o.append(q);continue
        t=abs((math.atan2(s[1]-q[1],s[0]-q[0])-math.atan2(q[1]-p[1],q[0]-p[0])+math.pi)%(2*math.pi)-math.pi)
        d=min(a*.8 if i==1 else a*.48,b*.8 if i==len(c)-2 else b*.48,7.5*math.tan(t/2),9)
        if t<math.radians(38) or d<1.2 or any(ends_[int(j)].distance(Point(q))<r['w']/2+1.2 for j in _et.query(Point(q).buffer(6))): o.append(q);continue
        A=(q[0]+(p[0]-q[0])*d/a,q[1]+(p[1]-q[1])*d/a);B=(q[0]+(s[0]-q[0])*d/b,q[1]+(s[1]-q[1])*d/b);arc=[((1-u)**2*A[0]+2*u*(1-u)*q[0]+u*u*B[0],(1-u)**2*A[1]+2*u*(1-u)*q[1]+u*u*B[1]) for u in [k/8 for k in range(9)]]
        z=LineString(arc).buffer(r['w']/2+.2);old=LineString([p,q,s]).buffer(r['w']/2+.2);z2=z.difference(old)
        if any(_hz[int(j)].intersects(z2) for j in _ht.query(z2)) or len(_ft.query(Point(q).buffer(r['w']/2),predicate='intersects')): o.append(q);continue
        o+=arc;ch=True;n+=1;where.append([round(q[0]),round(q[1]),9])
    o.append(c[-1])
    if ch: r['l']=LineString(o)
print('corners of tracks',n);json.dump(where,open('/tmp/x/z185.json','w'))
