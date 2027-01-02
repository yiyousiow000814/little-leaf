# single places: the hall at the end of 望枫坡, the farm yard with the winding track, two stray bits of pavement
import shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union
def ps(g,t='Polygon'): return [p for p in getattr(g,'geoms',[g]) if p.geom_type==t]
# 望枫坡: the red hall stood on the end of the street; it goes into the court, the street runs straight in
b=min((b for b in BL if b.get('k')=='temple'),key=lambda b:b['g'].distance(Point(25630,6481)));old=b['g'];c=b['parts'][0];nx,ny,rot=25637.5,6452.0,1.21
from shapely import affinity
b['parts']=[(nx,ny,c[2],c[3],rot)+tuple(c[5:])];b['g']=affinity.translate(affinity.rotate(old,math.degrees(rot-c[4]),origin=(c[0],c[1])),nx-c[0],ny-c[1])
court=max((a['g'] for a in AR if a['k']=='gravelc' and a['g'].distance(Point(25650,6470))<5),key=lambda g:g.area);print('hall in court',court.contains(b['g']),[x.get('k') for x in BL if x is not b and x['g'].distance(b['g'])<2])
loop=RD[1064]['l'].buffer(1.75);strt=RD[1699]['l'].buffer(4.3+1.2,cap_style=2)
S['f'][:]=[p for g in S['f'] for p in (ps(g.difference(loop.difference(box(25500,6400,25619,6500)))) if g.intersects(loop) and g.distance(Point(25630,6471))<2 else [g]) if p.area>3 or p.distance(Point(25630,6471))>9]
e=Point(25622,6482);d=(.788,-.616);l=LineString([(25618,6485.1),(25622+d[0]*19,6482+d[1]*19)]);w=l.buffer(2.2,cap_style=2);w=w.difference(court).difference(unary_union([g for m in S['m'] for g in S['m'][m] if g.distance(e)<8]))
w=max(ps(w),key=lambda g:g.area);z=w.buffer(.03)
S['w'][:]=[p for g in S['w'] for p in (ps(g.difference(z)) if g.intersects(z) else [g]) if p.area>.3];S['f'].append(w)
for k in('ed','bo'): S[k][:]=[p for g in S[k] for p in (ps(g.difference(w.buffer(.3)),'LineString') if g.intersects(w) else [g]) if p.length>.3]
RD[1064]['l']=LineString([(25622,6482),(25622+d[0]*16,6482+d[1]*16)]);PT[:]=[x for x in PT if not((w.buffer(.8).contains(Point(x[1:3])) or b['g'].buffer(.6).contains(Point(x[1:3]))) and x[0] not in('lamp','gaslamp'))]
# farm with the cherry trees: the track ends at the yard, inside the yard there is only the yard
y=min((a['g'] for a in AR if a['k']=='yard' and 700<a['g'].area<900),key=lambda g:g.distance(Point(8055,4800)));t=RD[2365];q=ps(t['l'].difference(y.buffer(-.8)),'LineString');q=[v for v in q if v.length>1.5];print('track parts',[round(v.length) for v in q]);t['l']=max(q,key=lambda v:v.length)
for v in q:
    if v is not t['l']: RD.append({**t,'l':v})
# the pointed tip of the carriageway before 桥头站 is rounded off
P=Point(8357,5595.5).buffer(6)
for m in S['m']:
    o=[]
    for g in S['m'][m]:
        if g.intersects(P):
            q=g.buffer(-1.3).buffer(1.3);x=g.difference(q).intersection(P)
            if x.area>.2: g=g.difference(x.buffer(.02));print('tip',round(x.area,1))
        o+=[v for v in ps(g) if v.area>.3]
    S['m'][m][:]=o
for k in('ed','bo'):
    o=[]
    M=unary_union([shapely.clip_by_rect(g,8335,5575,8375,5615) for m in S['m'] for g in S['m'][m] if g.distance(P)<9])
    for g in S[k]:
        if g.intersects(P): g=g.difference(P.difference(M.boundary.buffer(.4)))
        o+=[v for v in ps(g,'LineString') if v.length>.3]
    S[k][:]=o
# bamboo hangs over the lane, plants and animals stand on it
from shapely.strtree import STRtree
_T=STRtree([g for m in S['m'] for g in S['m'][m]]);_F=STRtree(S['f']);n0=len(PT);_c={}
def _off(p):
    q=Point(p[1:3])
    if p[0]=='bamboo_t': r=len(_T.query(q,predicate='dwithin',distance=2.4))>0
    elif p[0] in('mushroom','glasswort','sheep','egret','duck','woodpost','leaves'): r=len(_T.query(q,predicate='intersects'))>0 or (p[0]!='leaves' and len(_F.query(q,predicate='intersects'))>0)
    else: r=False
    if r: _c[p[0]]=_c.get(p[0],0)+1
    return r
PT[:]=[p for p in PT if not _off(p)];print('off the road',_c)
# at the blind end of a lane no hole is left between carriageway and pavement
_wT=STRtree(S['w']);_ms=[(m,g) for m in S['m'] for g in S['m'][m]];_mT=STRtree([g for _,g in _ms]);_aT=STRtree([a['g'] for a in AR if a['k'] in('court','court_d','yard','plaza','asphalt','parking','busyard','schoolyard','gravelc','garden','jgarden','quay','farm')]);_bT=STRtree([b['g'] for b in BL]);nf=[]
for x,y,_ in json.load(open('/tmp/h/dead.json')) if 0 else __import__('json').load(open('/tmp/h/dead.json')):
    z=Point(x,y).buffer(8);cl=lambda q:shapely.clip_by_rect(q,x-12,y-12,x+12,y+12)
    w=unary_union([cl(S['w'][int(i)]) for i in _wT.query(z)] or [Polygon()]);
    if w.is_empty: continue
    m=unary_union([cl(_ms[int(i)][1]) for i in _mT.query(z)] or [Polygon()]);U=w.union(m)
    no=unary_union([cl(_aT.geometries[int(i)]) for i in _aT.query(z)]+[_bT.geometries[int(i)] for i in _bT.query(z)] or [Polygon()])
    h=U.buffer(1.3).buffer(-1.3).union(unary_union([Polygon(r) for p in ps(U) for r in p.interiors if Polygon(r).area<14] or [Polygon()])).difference(U).difference(no.buffer(.05)).intersection(z)
    for p in ps(h.buffer(-.06).buffer(.06)):
        if .25<p.area<14:
            q=p.buffer(.09);a=q.intersection(m).area;b=q.intersection(w).area;e=p.buffer(.03).difference(no)
            if a>b*1.2 and a>0: k=max((int(i) for i in _mT.query(p,predicate='dwithin',distance=.1)),key=lambda i:_ms[i][1].intersection(q).area);S['m'][_ms[k][0]].append(e)
            else: S['w'].append(e)
            nf.append((x,y,round(p.area,1),'m' if a>b*1.2 else 'w'))
print('blind ends filled',len(nf),nf[:60])
# a dot of carriageway inside the pavement becomes pavement
_all=[(m,g) for m in S['m'] for g in S['m'][m]];_AT=STRtree([g for _,g in _all]);_WT8=STRtree(S['w']);_dot=set()
for i,(m,g) in enumerate(_all):
    if g.area<3 and len(_AT.query(g,predicate='dwithin',distance=.08))==1 and len(_WT8.query(g,predicate='dwithin',distance=.1)): _dot.add(id(g));S['w'].append(g.buffer(.06))
for m in S['m']: S['m'][m][:]=[g for g in S['m'][m] if id(g) not in _dot]
print('dots',len(_dot))
# scraps beside the mouths of two car parks
c=unary_union([box(3396,10984,3403.2,10993),box(14223.5,5455.5,14231,5459.5)])
for m in S['m']: S['m'][m][:]=[p for g in S['m'][m] for p in (ps(g.difference(c)) if g.intersects(c) else [g]) if p.area>.2]
for k in('ed','bo'): S[k][:]=[p for g in S[k] for p in (ps(g.difference(c),'LineString') if g.intersects(c) else [g]) if p.length>.2]
c=box(14223.5,5454,14233,5460);S['w'][:]=[p for g in S['w'] for p in (ps(g.difference(c)) if g.intersects(c) else [g]) if p.area>.2];S['f'][:]=[p for g in S['f'] for p in (ps(g.difference(c)) if g.intersects(c) else [g]) if p.area>.2]
