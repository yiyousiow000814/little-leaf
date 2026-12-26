# lanes and mouths end in one straight sill
import math,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
_s2=open('/tmp/h/list271.py').read();exec(_s2[_s2.index('def _pp'):_s2.index("def ease(")])
def lend(a,b,inn,D=4,F=2.2,sill=True,lines=True,ground=True):
    # inn: a point inside the lane; beyond a-b the carriageway stops, before it the gap is filled
    L=LineString([a,b]);s=[L.buffer(D,single_sided=True),L.buffer(-D,single_sided=True)];s.sort(key=lambda q:q.distance(Point(inn)));cut=s[1]
    fil=min([L.buffer(F,single_sided=True),L.buffer(-F,single_sided=True)],key=lambda q:q.distance(Point(inn)))
    _W=unary_union([w for w in S['w'] if w.distance(L)<8]);fil=fil.difference(_W);fil=max(_pp(fil),key=lambda q:q.area);L=max(_ls(L.difference(_W.buffer(-.02))),key=lambda q:q.length)
    k,i=min(((k,i) for k,v in S['m'].items() for i,g in enumerate(v)),key=lambda o:S['m'][o[0]][o[1]].distance(Point(inn)))
    g=g0=S['m'][k][i];old=g.intersection(cut).area;add=fil.difference(g).area
    g=unary_union([g.difference(cut),fil]).buffer(.01).buffer(-.01);S['m'][k][i]=max(_pp(g),key=lambda q:q.area)
    z=unary_union([cut,fil]).buffer(.25)
    if ground and old>1:
        q=g0.intersection(cut);c=[(a['g'].buffer(.4).intersection(q).area,i) for i,a in enumerate(AR) if a['k'] in('court','yard','asphalt','quay','plaza','jgarden') and a['g'].distance(q)<.3]
        if c:
            m=max(c)[1];u=unary_union([AR[m]['g'].buffer(.06),q.buffer(.3).intersection(cut).difference(unary_union([b['g'] for b in BL if b['g'].distance(q)<2]))]).buffer(-.05);AR[m]['g']=max(_pp(u),key=lambda q:q.area);print('  ground',AR[m]['k'])
        else: print('  no ground')
    for n in('ed','mo'):
        for q in range(len(S[n])-1,-1,-1):
            if S[n][q].intersects(z): S[n][q:q+1]=_ls(S[n][q].difference(z),.3)
    S['mo' if sill else 'ed'].append(L)
    if lines:
        for r in RD:
            if r.get('gone') or not r['l'].intersects(cut): continue
            e=[Point(r['l'].coords[0]),Point(r['l'].coords[-1])];w=[u for u in(0,1) if e[u].within(cut.buffer(.05))]
            if len(w)==1:
                p=r['l'].project(L.interpolate(L.project(r['l'].intersection(cut).centroid)))
                l=substring(r['l'],p,r['l'].length) if w[0]==0 else substring(r['l'],0,p)
                if l.length>2: r['l']=l
                print('  line',r.get('n'),r['c'],round(l.length))
    print('end',[round(v) for v in a],'cut',round(old,1),'fill',round(add,1))
lend((3279.3,7544.7),(3277.45,7548.1),(3272,7543),D=2)
lend((25192.3,11075.6),(25193.1,11080.1),(25187,11078),D=4,F=1.6)
lend((25270.4,10292.7),(25270.7,10296.4),(25266,10295),D=5,F=1)
lend((9425.35,7108.4),(9429.7,7108.4),(9427.5,7104))
lend((23557.9,13127.4),(23566.9,13124.2),(23563,13129),D=6,F=1)
lend((23811.4,13053.0),(23818.5,13050.4),(23816,13055),D=5,F=1)
lend((9136.3,9917.2),(9139.05,9917.55),(9137.5,9913),D=1.5,F=1,sill=False,lines=False)
# 四街三巷: square end, open to the court on its right side
lend((25346.9,10307.6),(25351.2,10307.6),(25349,10302),D=2,F=3.2,sill=False,lines=False)
S['ed'].append(LineString([(25346.7,10304.2),(25346.9,10307.6)]));S['mo'].append(LineString([(25351.2,10305),(25351.2,10307.6)]))

# court side of the square end: no scrap of road beyond, no grass left behind
for i,a in enumerate(AR):
    if a['k']=='park' and a['g'].distance(Point(25348,10308))<4: print(i,a['g'].bounds)
