# paths that only follow a pavement a step away from it
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,nearest_points,substring
def _pp(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>4]
def _near(x,y): return min((r for r in RD if not r.get('gone') and r['c'] in('path','trail') and r['l'].length>5),key=lambda r:r['l'].distance(Point(x,y)))
_k=[]
def _drop(r,part=None):
    z=(part or r['l']).buffer(r['w']/2+.5);keep=unary_union([q['l'].buffer(q['w']/2) for q in RD if q is not r and not q.get('gone') and q['c'] in('path','trail','steps') and q['l'].distance(z)<1]+([r['l'].difference((part or r['l']).buffer(.01)).buffer(r['w']/2,cap_style=2)] if part else []))
    o=[]
    for g in S['f']: o+=_pp(g.difference(z.difference(keep))) if g.intersects(z) else [g]
    S['f'][:]=o
for x,y in((5120,1268),(5202,1231),(26413,12557),(3139,7544)):
    r=_near(x,y);print(r['c'],r.get('n'),round(r['l'].length),round(r['l'].distance(Point(x,y)),1),[tuple(map(round,r['l'].coords[i])) for i in(0,-1)])
    if r['l'].length<130 and not r.get('n'): _drop(r);r.update(l=LineString([(1,1),(2,1)]),gone=1,br=[])
r=_near(25419,10715);L=r['l'];pv=unary_union([g for g in S['w'] if g.distance(Point(25419,10715))<70]);a=L.interpolate(84);b=nearest_points(a,pv)[1];e=(b.x+(b.x-a.x)*.05,b.y+(b.y-a.y)*.05);first=substring(L,0,86);_drop(r,first)
c=[e,((a.x+b.x)/2,(a.y+b.y)/2)]+[(L.interpolate(s_).x,L.interpolate(s_).y) for s_ in range(90,int(L.length),3)]+[L.coords[-1]];n=LineString(c);r['l']=n
S['f'][:]=[g for g in S['f'] if not(g.distance(a)<3 and g.area<12)];u=n.intersection(a.buffer(26)).buffer(r['w']/2,cap_style=2).buffer(1.5).buffer(-1.5).difference(pv);j=[g for g in S['f'] if g.intersects(u)];S['f'][:]=[g for g in S['f'] if not any(g is q for q in j)]+_pp(unary_union([u]+j).buffer(.05))
print('done')
# 葡萄园路 runs round into 修道院街 in one bend, the corner outside it is grass again; two places alone in a field go
C_=Point(10155,10576);z=box(10112,10540,10172,10600);old=unary_union([g for g in S['m'][2] if g.intersects(z)]);a_=[r for r in RD if r.get('n') in('葡萄园路','修道院街') and not r.get('gone') and r['l'].distance(C_)<8]
r1=next(r for r in a_ if r['n']=='葡萄园路');r2=next(r for r in a_ if r['n']=='修道院街')
P0,P1,P2=(10118,10578.3),(10146,10580.2),(10141.5,10562.2);bz=[tuple(((1-t)**2*P0[i]+2*t*(1-t)*P1[i]+t*t*P2[i]) for i in(0,1)) for t in[j/24 for j in range(25)]]
n=unary_union([LineString(bz).buffer(3.3,cap_style=2),r2['l'].intersection(z).buffer(2.6)-Point(10155,10580).buffer(15),r1['l'].intersection(box(10100,10560,10121,10600)).buffer(4.3,cap_style=2)]).buffer(6).buffer(-6).buffer(-.5).buffer(.5)
Z_=box(10116,10553,10175,10592);keepm=unary_union([g.difference(Z_) for g in S['m'][2] if g.intersects(z)]);nn_=unary_union([keepm,n.intersection(old.buffer(1)).buffer(.03)]).buffer(.05).buffer(-.05)
S['m'][2][:]=[g for g in S['m'][2] if not g.intersects(z)]+_pp(nn_);wk=[g for g in S['w'] if g.intersects(Z_)];H_=unary_union([b['g'] for b in BL if b['g'].distance(C_)<60]+[g['g'] for g in AR if g['k'] in('garden','court','yard') and g['g'].distance(C_)<60]).buffer(.05)
w_=unary_union([g.difference(Z_) for g in wk]+[g.intersection(n.buffer(2.7)) for g in wk]+[n.buffer(2.4).intersection(Z_)]).buffer(.6).buffer(-.6).difference(unary_union([nn_,H_]+[g for m in S['m'] for g in S['m'][m] if g.distance(C_)<70]));ids={id(g) for g in wk};S['w'][:]=[g for g in S['w'] if id(g) not in ids]+_pp(w_)
for k in('ed','mo','bo'):
    o=[]
    for g in S[k]:
        if g.intersects(Z_): o+=[u for u in getattr(g.difference(Z_),'geoms',[g.difference(Z_)]) if u.geom_type=='LineString' and u.length>1]
        else: o.append(g)
    S[k][:]=o
o=[]
for t,x in S['mk']:
    if x.intersects(Z_): o+=[(t,u) for u in getattr(x.difference(Z_),'geoms',[x.difference(Z_)]) if u.geom_type=='LineString' and u.length>2]
    else: o.append((t,x))
S['mk'][:]=o+[('m',LineString(bz[2:-1]))]
PT[:]=[p for p in PT if not(Z_.contains(Point(p[1:3])) and p[0] in('grate','dropk','lamp') and not w_.buffer(.4).contains(Point(p[1:3])))]
t_=next(r for r in RD if r['c']=='track' and not r.get('gone') and r['l'].distance(Point(10155,10580))<1);L=t_['l'];c=[p for p in L.coords];c=c if Point(c[0]).distance(Point(10155,10580))<3 else c[::-1];t_['l']=LineString([(10136,10576.5)]+c[1:]);tp=LineString([(10138,10577),(10148,10579.2)]+c[1:4]).buffer(1.7,cap_style=2).difference(unary_union([nn_,w_]));S['f']+=_pp(tp)
AR[:]=[a for a in AR if not(a['k']=='dvg' and a['g'].distance(Point(24353,14094))<4)]
PT.append(('round',10156,10573,0,1.0))
