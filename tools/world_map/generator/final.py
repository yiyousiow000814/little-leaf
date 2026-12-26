# last pass over the finished island: every water crossing gets a bridge, nothing stands on a road, no doubled buildings, springs clear of streets
def _parts(g,t='LineString'): return [u for u in getattr(g,'geoms',[g]) if u.geom_type==t]
_rm=set()
def _drop(b):                                 # a building goes with its door path and its own yard
    _rm.add(id(b));g=b['g'].buffer(3.5)
    for r in roads:
        if r['c']=='path' and r['l'].length<34 and not r.get('n') and g.intersects(r['l']) and not any(o is not b and id(o) not in _rm and o['g'].buffer(2.5).intersects(r['l']) for o in _near(b)): _rm.add(id(r))
    for a in areas:
        if a['k'] in('lawn','court_d','yard','court','sandlot','snowlot') and a['g'].area<900 and a['g'].contains(b['g'].centroid) and not any(o is not b and id(o) not in _rm and a['g'].contains(o['g'].centroid) for o in _near(b)): _rm.add(id(a))
_bT=STRtree([b['g'].centroid for b in blds]);_near=lambda b:[blds[i] for i in _bT.query(b['g'].centroid.buffer(40))]
for l in lines:                               # houses standing in a stream or canal
    if l['k'] not in('stream','canal','brook','ditch','drain'): continue
    g=l['l'].buffer(1.4)
    for i in _bT.query(g.buffer(25)):
        b=blds[i]
        if id(b) not in _rm and not b.get('n') and b['k'] not in('footbridge','bridge','mill','watermill') and b['g'].intersection(g).area>2: print('house in water',l['k'],b['k'],[round(v) for v in b['g'].centroid.coords[0]]);_drop(b)
for i,b in enumerate(blds):                   # wall towers drawn twice on the same spot
    if b['k']=='tower' and not b.get('n') and id(b) not in _rm:
        for o in _near(b):
            if o is not b and o['k']=='tower' and id(o) not in _rm and not o.get('n') and math.dist(b['g'].centroid.coords[0],o['g'].centroid.coords[0])<11: _rm.add(id(b));print('double tower');break
for L9 in(blds,roads,areas): L9[:]=[v for v in L9 if id(v) not in _rm]
_q=next(p for p in pois if p['n']=='倒流泉');_a=min((a for a in areas if a['k'] in('water','hotspring')),key=lambda a:a['g'].distance(Point(_q['x'],_q['y'])))   # the spring lies beside the street, not under it
_r=min((r for r in roads if r['n']=='上环'),key=lambda r:r['l'].distance(_a['g'].centroid));_c=_a['g'].centroid;_z=_r['l'].interpolate(_r['l'].project(_c));_u=(_c.x-_z.x,_c.y-_z.y);_h=math.hypot(*_u) or 1;_t=0
while affinity.translate(_a['g'],_u[0]/_h*_t,_u[1]/_h*_t).distance(_r['l'])<_r['w']/2+3 and _t<40: _t+=1
_a['g']=affinity.translate(_a['g'],_u[0]/_h*_t,_u[1]/_h*_t);_q['x']+=_u[0]/_h*_t;_q['y']+=_u[1]/_h*_t;print('spring moved',_t,'over buildings',sum(b['g'].intersects(_a['g']) for b in blds))
_r['br']=[b for b in(_r.get('br') or []) if b.distance(_a['g'])>9]
for l in lines:                               # a brook that slips under the edge of a road it does not cross
    if l['k']!='brook' or l['l'].distance(Point(6249,5447))>20: continue
    r=min((r for r in roads if r['c']=='rural'),key=lambda r:r['l'].distance(Point(6249,5447)));co=[l['l'].interpolate(t).coords[0] for t in np.arange(0,l['l'].length,8)]+[l['l'].coords[-1]];o=[]
    for c in co:
        z=r['l'].interpolate(r['l'].project(Point(c)));d=z.distance(Point(c));m=r['w']/2+9
        o.append((max(c[0],z.x+m) if d<m and math.dist(c,(6249,5447))<170 else c[0],c[1]))
    l['l']=LineString(smooth(o[::2]+[o[-1]],3)).simplify(.4);print('brook pushed')
_m9=[(i,p) for i,p in enumerate(pts) if p[0].startswith('windmill')]
for i,p in _m9:                               # mills keep their sails clear of streets
    x,y=p[1],p[2];n9=0
    for _ in range(40):
        q=Point(x,y);v=[(r['l'].distance(q)-r['w']/2-9.8*p[4],r) for r in roads if r['c'] not in('ghost','trail','path') and r['l'].distance(q)<60]
        if not v or min(v,key=lambda t:t[0])[0]>1.5: break
        r=min(v,key=lambda t:t[0])[1];e=r['l'].interpolate(r['l'].project(q));d=e.distance(q) or 1;x+=(x-e.x)/d*2+.01;y+=(y-e.y)/d*2;n9+=1
    if n9: pts[i]=(p[0],x,y,*p[3:]);print('mill moved',round(x),round(y),n9*2)
_m9=[p for p in pts if p[0].startswith('windmill')]
for K9 in KN:                                 # one straight branch from the crest path to each door
    w9=[r for r in roads if r['c']=='path' and r['l'].length>150 and K9.contains(r['l'].interpolate(.5,normalized=True))];w9=max(w9,key=lambda r:r['l'].intersection(K9).length)
    roads[:]=[r for r in roads if r is w9 or r['c']!='path' or r['l'].length>150 or not K9.contains(r['l'])]
    M9=[p for p in _m9 if K9.buffer(5).contains(Point(p[1],p[2]))]
    for p in M9:
        e=w9['l'].interpolate(w9['l'].project(Point(p[1],p[2])));d=e.distance(Point(p[1],p[2]));f=4.2*p[4]/d
        if f>=1: continue
        l=LineString([(e.x,e.y),(p[1]+(e.x-p[1])*f,p[2]+(e.y-p[2])*f)])
        if d<100 and all(o is p or l.distance(Point(o[1],o[2]))>8*o[4] for o in M9): roads.append(dict(c='path',n=None,l=l,w=1.4,isl=2,br=[],tn=[]))
n0=len(pts);pts[:]=[p for p in pts if p[0] not in('palm','round','pine','logs') or not any(abs(p[1]-m[1])<15*m[4] and math.dist(p[1:3],m[1:3])<13.5*m[4] for m in _m9)];print('trees off mills',n0-len(pts))
for r in roads:                               # and the lake road leaves room for the brook beside it
    if r['c']=='rural' and r['l'].distance(Point(6249,5447))<12:
        co=[r['l'].interpolate(t).coords[0] for t in np.arange(0,r['l'].length,8)]+[r['l'].coords[-1]];r['l']=LineString([(x-15*math.exp(-((x-6245)**2+(y-5450)**2)/90**2),y) for x,y in co]).simplify(.3)
_wl=[l for l in lines if l['k'] in('brook','stream','canal','ditch','drain','rill')];_wT=STRtree([l['l'] for l in _wl]);_nb=0
for r in roads:                               # bridges and culverts
    if r['c']=='ghost': continue
    ha=r['w']/2;old=[b.buffer(7) for b in(r.get('br') or [])]
    for i in _wT.query(r['l'].buffer(1)):
        l=_wl[i];hw={'brook':3.1,'stream':2.6,'canal':2.8,'drain':2,'ditch':1.5,'rill':1.4}[l['k']]
        if r['c']=='trail' and hw<2: continue
        for u in _parts(r['l'].intersection(l['l'].buffer(hw+1.3+(ha*.25)))):
            if u.length<2 or not u.intersects(l['l']) or any(b.intersects(u) for b in old): continue
            r['br']=list(r.get('br') or [])+[u];old.append(u.buffer(3));_nb+=1
print('bridges added',_nb)
_F={'lamp','bench','stall','hedge','lantern','crate','logs','sheep','tyre','basket','reeds','lily','sakura','flag','chime','round','barrel','palm','pine','table','planter'}
_rT=STRtree([r['l'].buffer(max(.4,r['w']/2-.5)) for r in roads if r['c'] not in('ghost','trail')]);_g=_rT.geometries;_pz=unary_union([a['g'] for a in areas if a['k'] in('plaza','plaza_d')]);n0=len(pts)
pts[:]=[p for p in pts if p[0] not in _F or not any(_g[i].contains(Point(p[1],p[2])) for i in _rT.query(Point(p[1],p[2]))) or _pz.contains(Point(p[1],p[2]))];print('furniture off roads',n0-len(pts))
_pd=[a['g'] for a in areas if a['k']=='water' and not a.get('brook') and a['g'].area>250];_pT=STRtree(_pd);n9=0;o9=[]
for l in lines:                               # ditches end at the bank of a pond instead of running through it
    if l['k'] in('ditch','notch','drain'):
        for i in _pT.query(l['l'],predicate='intersects'):
            if not l['l'].is_empty: l['l']=l['l'].difference(_pd[i].buffer(-.6));n9+=1
        for j,u in enumerate(u for u in _parts(l['l']) if u.length>1.5): o9.append({**l,'l':u})
    else: o9.append(l)
lines[:]=o9;print('ditch ends at pond',n9)
_cB=unary_union([g.exterior for g in getattr(LAND,'geoms',[LAND])]);nq9=0
for l in list(lines):                         # a channel that ends at the shore opens into the sea
    if l['k'] not in('canal','drain','stream','rill','ditch'): continue
    for e in(0,-1):
        p=Point(l['l'].coords[e])
        if _cB.distance(p)>46: continue
        q=_cB.interpolate(_cB.project(p));L9=l['l'];b=L9.interpolate(min(L9.length,16) if e==0 else max(0,L9.length-16));w9=dict(canal=3.2,stream=3,drain=1.8,rill=1.7,ditch=1.3)[l['k']]
        if not landb(1).contains(p): b=min((L9.interpolate(t) for t in np.arange(0,L9.length,3)),key=lambda z:abs(_cB.distance(z)-16)+(0 if LAND.contains(z) else 99));
        d=math.dist((q.x,q.y),(b.x,b.y))
        if d<4: continue
        u=((q.x-b.x)/d,(q.y-b.y)/d);T=np.linspace(0,1,12);P9=[(b.x+u[0]*(d+8)*t,b.y+u[1]*(d+8)*t) for t in T];import wl as _w1
        area('water',_w1._band(P9,w9+(w9*1.7+2)*T**2),brook=1,m=(*[b.x+u[0]*max(0,d-10),b.y+u[1]*max(0,d-10)],q.x+u[0]*7,q.y+u[1]*7));nq9+=1
        c=L9.difference(Point(b.x+u[0]*30,b.y+u[1]*30).buffer(29.5)) if L9.length>40 else L9;c=max(_parts(c),key=lambda z:z.length,default=None)
        if c is not None: l['l']=c
print('channels opened to the sea',nq9)
exec(open('/tmp/h/crossings.py').read())
exec(open('/tmp/h/ends.py').read())
exec(open('/tmp/h/parts9.py').read())
exec(open('/tmp/h/nihon3.py').read())
exec(open('/tmp/h/walkzones.py').read())
pickle.dump(dict(roads=roads,rails=rails,blds=blds,areas=areas,pts=pts,lines=lines,pois=pois,labels=labels,bt=BT,rivers=[p for p,w in WAT['rl']],places={n:(p.x,p.y) for n,p in PL.items()}),open('/tmp/h/prenet.pkl','wb'))
