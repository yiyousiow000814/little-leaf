# corrections after the second look (exec'd in build2.py after polish9.py)
from shapely.ops import substring as _sub10
# 换乘路 runs on to the ring road
for r in roads:
    if r['n']=='换乘路':
        o=[q for q in roads if q is not r and q['c'] in('rural','hw','street')]
        for k in(0,-1):
            e=Point(r['l'].coords[k]);d=min((q['l'].distance(e),j) for j,q in enumerate(o))
            if 6<d[0]<220:
                f=Point(r['l'].coords[1 if k==0 else -2]);u=np.array([e.x-f.x,e.y-f.y]);u/=np.hypot(*u);q=o[d[1]]['l'];t=q.interpolate(q.project(Point(e.x+u[0]*d[0]*.45,e.y+u[1]*d[0]*.45)));m=(e.x+u[0]*d[0]*.45,e.y+u[1]*d[0]*.45)
                B=[((1-s)**2*e.x+2*(1-s)*s*m[0]+s*s*t.x,(1-s)**2*e.y+2*(1-s)*s*m[1]+s*s*t.y) for s in np.linspace(0,1,9)[1:]];c=list(r['l'].coords);r['l']=LineString(B[::-1]+c if k==0 else c+B);print('换乘路 joined',o[d[1]]['n'],round(d[0]))
# a brook that starts under a road gets its own spring beside it; drains stop at the shore
_rt=STRtree([r['l'].buffer(r['w']/2+.5) for r in roads if r['c'] in('hw','main','street','rural')]);_ns=_nd=0
for l in lines:
    if l['k']=='brook':
        g=l['l'];q=[i for i in _rt.query(Point(g.coords[0])) if _rt.geometries[i].contains(Point(g.coords[0]))]
        if q and g.length>60 and min([v.distance(Point(g.coords[0])) for v in RIVS]+[LAKES.distance(Point(g.coords[0]))])>20 and not any(m is not l and m['k'] in('brook','stream','canal','drain','ditch') and m['l'].distance(Point(g.coords[0]))<16 for m in lines):
            l['l']=_sub10(g,20,g.length);x,y=l['l'].coords[0];R=rng_(int(x));areas.append(dict(k='water',g=Polygon(smooth([(x+math.cos(a)*R.uniform(3.6,6.2),y+math.sin(a)*R.uniform(2.8,4.6)) for a in np.arange(0,6.2,.8)],4,True)).buffer(0)));_ns+=1
            for a in np.arange(0,6.2,.7): pts.append(('reed',x+math.cos(a)*7,y+math.sin(a)*5.6,0,R.uniform(.7,1.1))) if R.random()<.7 else None
    if l['k'] in('drain','ditch','canal') and not LAND.contains(l['l']):
        g=[u for u in getattr(l['l'].intersection(LAND),'geoms',[l['l'].intersection(LAND)]) if u.geom_type=='LineString']
        if g and max(u.length for u in g)>6: l['l']=max(g,key=lambda u:u.length);_nd+=1
# nothing stands in a pond
_l=[l for l in lines if l['k'] in('drain','ditch') and l['l'].distance(Point(3082,10586))<16 and l['l'].length<90];lines[:]=[l for l in lines if not any(l is m for m in _l)];_nd+=len(_l)
_n0=len(blds);_wA=[a for a in areas if a['k']=='water'];_drop=[]
for a in _wA:
    hit=[b for b in blds if b['g'].intersects(a['g']) and b['g'].intersection(a['g']).area>6 and not b.get('n')]
    if math.dist(a['g'].centroid.coords[0],(24912,10098))<60: _drop.append(id(a))
    elif hit and math.dist(a['g'].centroid.coords[0],(22113,12945))<80: blds[:]=[b for b in blds if not any(b is h for h in hit)]
areas[:]=[a for a in areas if id(a) not in _drop]
# a highway that becomes a street narrows and changes colour over some forty metres
_ntp=0
for r in roads:
    if r['c']!='hw': continue
    for e in(r['l'].coords[0],r['l'].coords[-1]):
        c=[(o,k) for o in roads if o is not r and o['c'] in('street','rural','lane') for k in(0,-1) if math.dist(e,o['l'].coords[k])<1.5]
        if any(o is not r and o['c'] in('hw','main') and o['l'].distance(Point(e))<8 for o in roads) or not c: continue
        f=r['l'].interpolate(12 if e==r['l'].coords[0] else r['l'].length-12);u=np.array([e[0]-f.x,e[1]-f.y]);best=None
        for o,k in c:
            q=o['l'].interpolate(min(12,o['l'].length) if k==0 else max(0,o['l'].length-12));v=np.array([q.x-e[0],q.y-e[1]]);z=float(u@v/(np.hypot(*u)*np.hypot(*v)+1e-6));best=max(best or(-2,),(z,id(o),o,k),key=lambda t:t[0])
        z,_,o,k=best;L=min(42,o['l'].length*.8);g=_sub10(o['l'],0,L) if k==0 else _sub10(o['l'],o['l'].length-L,o['l'].length);q=list(g.coords);q=q if k==0 else q[::-1];o.setdefault('tp',[]).append((q,r['w']));_ntp+=1
print('polish10: springs',_ns,'drains cut',_nd,'houses out of ponds',_n0-len(blds),'ponds',len(_drop),'tapers',_ntp)
# three country roads that stopped for no reason: one is cut back to the highway, two end in a small car park with a footpath
def _road_at(x,y): return min(((r,k) for r in roads if r['c']=='rural' for k in(0,-1)),key=lambda t:math.dist(t[0]['l'].coords[t[1]],(x,y)))
r,k=_road_at(4335,11386);g=r['l'];h=min((q for q in roads if q['c']=='hw'),key=lambda q:q['l'].distance(Point(4290,11450)));x=g.intersection(h['l'])
if not x.is_empty:
    s=g.project(getattr(x,'geoms',[x])[0]);r['l']=_sub10(g,s,g.length) if k==0 else _sub10(g,0,s);print('stub cut',round(g.length-r['l'].length))
for (x,y),n,goal in(((4185,11954),'海边停车处',None),((26700,11000),'杉岭停车处','杉岭步道')):
    r,k=_road_at(x,y);e=r['l'].coords[k];f=r['l'].interpolate(12) if k==0 else r['l'].interpolate(r['l'].length-12);a=math.atan2(e[1]-f.y,e[0]-f.x);c=off(e[0],e[1],a,10,0)
    areas.append(dict(k='gravelc',g=Polygon(smooth([off(c[0],c[1],a,math.cos(t)*15*(1+.08*math.sin(3*t)),math.sin(t)*11*(1+.1*math.cos(2*t))) for t in np.arange(0,6.2,.6)],4,True)).buffer(0)))
    for i in range(4): pts.append(('car',*off(c[0],c[1],a,-6+i*4.2,-5.6),a+math.pi/2,1))
    pts.append(('bench',*off(c[0],c[1],a,8,6),a,1));pts.append(('signpost',*off(c[0],c[1],a,11,0),a,1))
    if goal:
        q=min((q for q in roads if q['n']==goal),key=lambda q:q['l'].distance(Point(c)))['l'];t=q.interpolate(q.project(Point(c)))
    else: t=LAND.exterior.interpolate(LAND.exterior.project(Point(c))) if LAND.geom_type=='Polygon' else (lambda G:G.interpolate(G.project(Point(c))))(min((u.exterior for u in LAND.geoms),key=lambda G:G.distance(Point(c))))
    s0=off(c[0],c[1],a,14,0);d=math.dist(s0,(t.x,t.y));u=1 if goal else max(.2,1-9/max(d,10));m=off(s0[0],s0[1],a,d*.4,d*.12);P_=[((1-v)**2*s0[0]+2*(1-v)*v*m[0]+v*v*t.x,(1-v)**2*s0[1]+2*(1-v)*v*m[1]+v*v*t.y) for v in np.linspace(0,u,16)]
    roads.append(dict(c='trail',n=None,l=LineString(P_),w=1.6,br=[],tn=[],bt=[]));print(n,round(d))
# the east end of the harbour canal reaches the sea (opened in mouthfix.py)
for a in areas:
    if a['k']=='canalw' and a.get('cl') is not None and a['g'].distance(Point(23967,12833))<6:
        c=[tuple(v) for v in a['cl'].coords];E0=(23967,12832);c=c if math.dist(c[-1],E0)<math.dist(c[0],E0) else c[::-1];c=[v for v in c if math.dist(v,E0)>14 or v[1]>12846];a['cl2']=LineString(c+[E0,(23958,12786)]);a['g']=unary_union([a['g'],Polygon([(23955.2,12836),(23979.2,12831),(23972,12797),(23948,12802)])]).buffer(.4).buffer(-.4);print('canal end opened',[tuple(map(round,v)) for v in a['cl2'].coords][-4:])
areas[:]=[a for a in areas if not(a['k']=='water' and a.get('m') and a['g'].distance(Point(3072,10583))<12)]
