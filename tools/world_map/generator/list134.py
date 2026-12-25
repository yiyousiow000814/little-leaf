# footbridges and stepping stones drawn on a carriageway go; pavements go on over a brook in its culvert; a hole in the gravel of a train yard
import math
from shapely.geometry import Point,Polygon,box
from shapely.affinity import rotate
from shapely.ops import unary_union
from shapely.strtree import STRtree
_c=[r for r in RD if not r.get('gone') and r['c'] in('lane','street','main','rural')];_t=STRtree([r['l'] for r in _c]);_n=[]
for r in RD:
    if r.get('gone') or r['c'] not in('path','trail','alley','track','steps','ped') or not r.get('br'): continue
    k=[];_bt=(list(r.get('bt') or [])+[0]*99);kb=[]
    for i,b in enumerate(r['br']):
        z=unary_union([_c[int(j)]['l'].buffer(_c[int(j)]['w']/2+2,cap_style=2) for j in _t.query(b,predicate='dwithin',distance=8)])
        if not z.is_empty and b.intersection(z).length>.8*b.length and b.length<14: _n.append((round(b.centroid.x),round(b.centroid.y),r['c'],round(b.length)));continue
        k.append(b);kb.append(_bt[i])
    if len(k)<len(r['br']):
        r['br']=k
        if r.get('bt'): r['bt']=kb
print('small bridges on a carriageway',len(_n),_n)
from shapely.geometry import LineString
from shapely.ops import substring
def pave(x,y):
    P=Point(x,y);r=min((r for r in _c),key=lambda r:r['l'].distance(P));s=r['l'].project(P);l=substring(r['l'],s-20,s+20);B=unary_union([q['l'].buffer(q.get('w',2.5)/2+3 if q.get('w') else 5) for q in LN if q['k']=='brook' and q['l'].distance(P)<2]).intersection(P.buffer(20))
    N=[i for i,g in enumerate(S['w']) if g.distance(P)<22];O=unary_union([S['w'][i] for i in N]);M=unary_union([g for m in S['m'] for g in S['m'][m] if g.distance(P)<30])
    for sd in(-1,1):
        w=[]
        for d in range(4,37,2):                              # how wide the pavement is on this side
            q,v=l.interpolate(d),l.interpolate(d+.5);t=math.atan2(v.y-q.y,v.x-q.x);c=LineString([(q.x-math.sin(t)*sd*(r['w']/2-.2),q.y+math.cos(t)*sd*(r['w']/2-.2)),(q.x-math.sin(t)*sd*(r['w']/2+5),q.y+math.cos(t)*sd*(r['w']/2+5))]);z=c.intersection(O).length
            if z>.8: w.append(z)
        if not w: continue
        w=sorted(w)[len(w)//2];g=l.buffer(sd*(r['w']/2+w-.2),single_sided=True,cap_style=2).difference(l.buffer(r['w']/2-.05,cap_style=2)).intersection(B).difference(M.buffer(.01)).difference(O)
        for u in getattr(g,'geoms',[g]):
            if u.geom_type!='Polygon' or u.area<.4: continue
            hit=[i for i in range(len(S['w'])) if S['w'][i].distance(u)<.12];v9=unary_union([S['w'][i].intersection(u.buffer(6)) for i in hit]+[u.buffer(.1,join_style=2)]);v9=v9.buffer(2.5).buffer(-2.5).intersection(u.buffer(2)).difference(M);z=unary_union([S['w'][i] for i in hit]+[u.buffer(.1,join_style=2),v9]).buffer(.05).buffer(-.05);S['w'][:]=[k for i,k in enumerate(S['w']) if i not in hit]+[k for k in getattr(z,'geoms',[z])];print('pavement over the culvert',x,y,sd,round(u.area,1),round(w,1),len(hit))
pave(10101,10578);pave(13965,7408)
for a in AR:
    if a['k']=='yard' and a['g'].distance(Point(8404,8315))<9:
        g=a['g'];q=[Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>90 or Polygon(h).distance(Point(8404,8315))>5]) for p in getattr(g,'geoms',[g])];a['g']=unary_union(q);print('yard hole',round(a['g'].area-g.area))
