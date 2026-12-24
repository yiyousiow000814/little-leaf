# roads that belong to nothing, fields and yards nobody can reach, streets that stop a few metres short, the lane inside the old town wall, houses too close to a track. exec'd in joints.py after trailjoin.py
_lk=collections.Counter();_llog=[];_DRV=('main','street','rural','lane','track');_nohw=lambda r:r['c'] not in('ramp','ghost') and not r.get('hwy')
for _c in("alley","street","rural"):
    if _c not in _TP: _TP[_c]=next(r for r in RD if r["c"]==_c and not r.get("br") and not r.get("tn"))
_uncov=lambda r:[u for x in [r['l'].difference(unary_union([b.buffer(2.5) for b in r['tn']])) if isinstance(r.get('tn'),(list,tuple)) and r['tn'] else r['l']] for u in getattr(x,'geoms',[x]) if u.length>1]
_RL[:]=[u for r in W['rails'] for u in _uncov(r)]+[l['l'] for l in LN if l['k'] in('narrow','salttrack')];_RLT=STRtree(_RL);route.__globals__['_RLT']=_RLT;route.__globals__['_RL']=_RL
# 1. the lane along the inside of the wall: it had addresses and no street
_wb=sorted((b for b in BL if b.get('a') and b['a'][0]=='城墙根' and b.get('door')),key=lambda b:b['a'][1]);_wg=[]
if _wb and not any(r.get('n')=='城墙根' for r in RD):
    for b in _wb:
        x,y=b['parts'][0][:2];dx,dy=b['door'][0]-x,b['door'][1]-y;m=math.hypot(dx,dy) or 1;p=(b['door'][0]+dx/m*2.6,b['door'][1]+dy/m*2.6)
        if _wg and math.dist(_wg[-1][-1],p)<62: _wg[-1].append(p)
        else: _wg.append([p])
    _cr=[r for r in RD if r['c'] in('main','street','lane')];_crt=STRtree([r['l'] for r in _cr])
    for g in _wg:
        if len(g)<3: continue
        P=np.array(g,float)
        for _ in range(3): P[1:-1]=(P[:-2]+2*P[1:-1]+P[2:])/4
        l=LineString(P).simplify(.35);hs=[_BG[i] for i in _BT.query(l.buffer(9))]
        for _ in range(3):                               # clear of every front step
            Q=[]
            for c in l.segmentize(6).coords:
                p=Point(c);h=min(hs,key=lambda h:h.distance(p));d=h.distance(p)
                if d<2.3:
                    a=shapely.shortest_line(h,p).coords if d>.02 else (h.centroid.coords[0],c);m=math.dist(*a[:2]) or 1;p=Point(c[0]+(a[-1][0]-a[0][0])/m*(2.3-d),c[1]+(a[-1][1]-a[0][1])/m*(2.3-d))
                Q.append(p.coords[0])
            l=LineString(Q).simplify(.3)
        c=list(l.coords)
        for e in(0,-1):
            p=Point(c[e]);q=sorted(((_cr[i]['l'].distance(p),i) for i in _crt.query(p,predicate='dwithin',distance=70)));
            for d,i in q[:4]:
                z=shapely.shortest_line(p,_cr[i]['l'])
                if d<1 or any(h.distance(z)<1.8 for h in(_BG[k] for k in _BT.query(z.buffer(3)))): continue
                c=[z.coords[-1]]+c if e==0 else c+[z.coords[-1]];break
        way('lane',LineString(c),'城墙根').update(w=3.4,town=1);_lk['lane inside the wall, m']+=round(LineString(c).length)
def _net():
    V=[r for r in RD if r['c']!='ghost' and r['l'].length>.5];n=len(V);L=[r['l'] for r in V];T=STRtree(L);P=list(range(n))
    def f(i):
        while P[i]!=i: P[i]=P[P[i]];i=P[i]
        return i
    for i,l in enumerate(L):
        for j in T.query(l,predicate='dwithin',distance=2.4):
            if j>i: P[f(i)]=f(int(j))
    Y=[a['g'] for a in AR if a['k'] in SOLID and a['g'].area<60000]
    for y in Y:
        q=T.query(y,predicate='dwithin',distance=2.)
        for a in q[1:]: P[f(int(a))]=f(int(q[0]))
    return V,L,T,f
def _clear(l,w,skip=()):
    g=l.buffer(w/2+.5,cap_style=2)
    return not len(_BT.query(g,predicate='intersects')) and not len(_BWT.query(g,predicate='intersects')) and not len(_RLT.query(g,predicate='intersects'))
def _open(p,w=4.):                                         # a gate where a way comes in
    c=Point(p).buffer(w/2+.6);k=0
    for l in LN:
        if l['k'] in('fence','hedge','lowwall','stonewall','whitewall','wall2','mudwall','adobewall','wire') and l['l'].distance(c)==0:
            x=l['l'].difference(c);u=[u for u in getattr(x,'geoms',[x]) if u.length>1.];l['l']=unary_union(u) if len(u)!=1 else u[0];k=1
            if l['l'].is_empty: l['_x']=1
            elif len(u)>1: l['l']=u[0];LN.extend({**l,'l':v} for v in u[1:])
    if k: _lk['gate opened']+=1
# 2. a street end a few metres short of the next street, two dead ends that look at each other
V,L,T,f=_net();_deg=lambda p:len(T.query(Point(p),predicate='dwithin',distance=2.4));E=[(i,e) for i,r in enumerate(V) if r['c'] in('street','rural','lane','alley','track') and not r.get('tn') for e in(0,-1) if _deg(r['l'].coords[e])==1]
def _dir(i,e): l=L[i];n=l.length;a,b=(l.interpolate(min(6,n*.6)),l.interpolate(0)) if e==0 else (l.interpolate(max(0,n-6)),l.interpolate(n));return math.atan2(b.y-a.y,b.x-a.x)
_ad=lambda a,b:abs((a-b+math.pi)%(2*math.pi)-math.pi);_used=set()
for i,e in E:
    p=L[i].coords[e];d0=_dir(i,e);b=None
    for j in T.query(Point(p),predicate='dwithin',distance=13+V[i]['w']/2):
        if j==i or V[j]['c'] in('ramp','ghost','trail','path','steps') or V[j].get('hwy') or V[j].get('tn'): continue
        z=shapely.shortest_line(Point(p),L[j]);q=z.coords[-1]
        if z.length<.5 or _ad(math.atan2(q[1]-p[1],q[0]-p[0]),d0)>1.1 or not _clear(z,V[i]['w']): continue
        if b is None or z.length<b[0]: b=(z.length,q)
    if b:
        c=list(L[i].coords);V[i]['l']=LineString([b[1]]+c if e==0 else c+[b[1]]);L[i]=V[i]['l'];_used.add((i,e));_lk['street end joined to the next street']+=1;_llog.append(('short',*[round(v) for v in p]))
for m,(i,e) in enumerate(E):
    if (i,e) in _used: continue
    p=L[i].coords[e];b=None
    for j,o in E[m+1:]:
        if j==i or (j,o) in _used: continue
        q=L[j].coords[o];d=math.dist(p,q)
        if d>68: continue
        a=math.atan2(q[1]-p[1],q[0]-p[0])
        if _ad(a,_dir(i,e))>.6 or _ad(a+math.pi,_dir(j,o))>.6: continue
        z=LineString([p,((p[0]+q[0])/2,(p[1]+q[1])/2),q])
        if not _clear(z,max(V[i]['w'],V[j]['w'])) or len(T.query(z.buffer(2),predicate='intersects'))>2: continue
        if b is None or d<b[0]: b=(d,z,j,o)
    if b:
        c='lane' if 'lane' in(V[i]['c'],V[b[2]]['c']) else V[i]['c'];r=way(c,b[1],V[i].get('n'));r['w']=min(V[i]['w'],V[b[2]]['w']);_used|={(i,e),(b[2],b[3])};_lk['two dead ends made one street']+=1;_llog.append(('through',*[round(v) for v in b[1].centroid.coords[0]]))
# 2b. country lanes that zigzag for no reason: one easy line instead
V,L,T,f=_net()
for i,r in enumerate(V):
    if r['c'] not in('lane','rural','track','path') or r['l'].length<90 or r.get('tn') or r.get('br') or r['c']!='path' and (r.get('n') or '').endswith(('巷','街')): continue
    l=r['l'];n=int(l.length/4);P=np.array([l.interpolate(k/n,normalized=True).coords[0] for k in range(n+1)]);h=np.unwrap(np.arctan2(*np.diff(P,axis=0).T[::-1]))
    if len(h)<12: continue
    k=np.abs(h[4:]-h[:-4]);turns=np.count_nonzero((k[1:]>1.15)&(k[:-1]<=1.15))
    if k.max()<1.75 and turns<4 or turns<2: continue
    b=None
    for sg in(5,9,14):
        Q=_nd_.gaussian_filter1d(P,sg,axis=0,mode='nearest');t=np.linspace(0,1,len(P))[:,None];Q=Q+(P[0]-Q[0])*np.exp(-(t*n/6)**2)+(P[-1]-Q[-1])*np.exp(-((1-t)*n/6)**2);q=LineString(Q).simplify(.7)
        if _clear(LineString(Q[2:-2]),r['w']): b=q
    if b is None or b.length<.55*l.length or r['c']=='path' and l.length>650: continue
    hang=[j for j in T.query(l.buffer(2.6),predicate='intersects') if j!=i and L[j].distance(b)>2.6 and L[j].distance(Point(l.coords[0]))>3 and L[j].distance(Point(l.coords[-1]))>3]
    if hang:                                              # other ways that hung on it follow
        ok=1
        for j in hang:
            for e in(0,-1):
                p=Point(L[j].coords[e])
                if p.distance(l)<2.6:
                    q=shapely.shortest_line(p,b).coords[-1];c=list(V[j]['l'].coords);V[j]['l']=LineString([q]+c if e==0 else c+[q])
    r['l']=b;_lk['zigzag lane made easy']+=1;_llog.append(('zigzag',r['c'],*[round(v) for v in l.centroid.coords[0]],round(l.length),round(b.length)))
# 3. every piece of the network hangs on the rest
for _rnd in(0,1):
    V,L,T,f=_net();sz=collections.Counter()
    for i in range(len(V)): sz[f(i)]+=L[i].length
    good={k for k,v in sz.items() if v>1500 };G=[i for i in range(len(V)) if f(i) in good and _nohw(V[i])];GT=STRtree([L[i] for i in G]);cp=collections.defaultdict(list)
    for i in range(len(V)):
        if f(i) not in good: cp[f(i)].append(i)
    left=[]
    for k,m in cp.items():
        if sz[k]<14 or all(V[i]['c'] in('alley','ped','ramp','hw') or V[i].get('hwy') for i in m): continue
        en=[(L[i].coords[e],i) for i in m for e in(0,-1) if _deg(L[i].coords[e])==1] or [(L[i].coords[0],i) for i in m];o=[]
        for p,i in en:
            P=Point(p);nr=sorted((L[G[j]].distance(P),j) for j in GT.query(P,predicate='dwithin',distance=230) if V[G[j]]['c'] not in('alley','steps') or V[i]['c'] not in('track','lane','rural'))[:5];o.extend((d,p,i,G[j]) for d,j in nr)
        o.sort(key=lambda v:v[0]);done=0;dp=[]
        for d,p,i,j in o[:14]:
            if d>(220 if done==0 else 45) or done==2: break
            if any(math.dist(p,u)<25 for u in dp): continue
            q=shapely.shortest_line(Point(p),L[j]).coords[-1];c=V[i]['c'] if V[i]['c'] in('track','trail','path','lane','rural') else 'path';w=V[i]['w'];l=LineString([p,((p[0]+q[0])/2,(p[1]+q[1])/2),q]) if d<34 and _clear(LineString([p,q]),w) else route(p,q,min(w,4),m=60) or route(p,q,min(w,3),m=170,G=2)
            if l is None or l.length>d*2.8+40: continue
            r=way(c,l);r['w']=w;done+=1;dp.append(p);_open(q);_open(p);_lk['loose piece joined']+=1;_llog.append(('joined',c,*[round(v) for v in p],round(l.length)))
        if not done: left.append((round(L[m[0]].centroid.x),round(L[m[0]].centroid.y),V[m[0]]['c'],round(sz[k]),round(o[0][0]) if o else None))
print('pieces still loose',len(left),left[:40])
# 4. fields and yards: a way to the edge and a gate
V,L,T,f=_net();G=[i for i in range(len(V)) if _nohw(V[i]) and f(i) in {k for k in good}|{f(i)}];GT=STRtree([L[i] for i in G]);DR=[i for i in G if V[i]['c'] in _DRV+('hw',)];DT=STRtree([L[i] for i in DR])
def _to(g,cls,w,T_,I_,far,gap,why):
    j=T_.nearest(g);d=L[I_[j]].distance(g)
    if d<V[I_[j]]['w']/2+gap or d>far: return d<far
    a=sorted((L[I_[k]].distance(g),k) for k in T_.query(g,predicate='dwithin',distance=d+60))[:6]
    for d,k in a:
        q,p=shapely.shortest_line(L[I_[k]],g).coords
        l=LineString([q,((p[0]+q[0])/2,(p[1]+q[1])/2),p]) if d<26 and _clear(LineString([q,p]),w) else route(q,p,min(w,4),m=80)
        if l is None or l.length>d*3+50: continue
        r=way(cls,l);r['w']=w;_open(p);_open(q,w);_lk[why]+=1;_llog.append((why,*[round(v) for v in p],round(l.length)));return True
    return False
_ff=[a['g'].buffer(3) for a in AR if (a['k'] in FIELD and a['k'] not in('meadow','longgrass','reedbed','pasture') or a['k'].startswith('fr_') or a['k']=='farm') and a['g'].area>250 and not a.get('yd')];_fl=[]
for g in poly(unary_union(_ff)):
    if g.area<9000: continue
    if not _to(g.buffer(-3) if not g.buffer(-3).is_empty else g,'track',3.4,DT,DR,360,3.5,'way to a field'): _fl.append((round(g.centroid.x),round(g.centroid.y)))
print('fields without a way',len(_fl),_fl);_yl=[]
for a in list(AR):
    k=a['k'];g=a['g']
    if a.get('yd') or g.area<360 or g.geom_type!='Polygon': continue
    if k in('yard','asphalt','parking','schoolyard') or k=='gravel' and g.area<4000: r=_to(g,'lane',4.,DT,DR,330,2.6,'way to a yard')
    elif k in('plaza','park','turf','playground','cemetery') and g.area<30000: r=_to(g,'path',3.,GT,G,330,4.2,'path to a square or park')
    else: continue
    if not r: _yl.append((k,round(g.centroid.x),round(g.centroid.y)))
print('yards without a way',len(_yl),_yl)
# 5. a path that stops in the middle of nowhere goes on to the next way, or ends at a bench with a view
V,L,T,f=_net();_px=STRtree([Point(p['x'],p['y']) for p in W['pois']]);_pp9=[(p[1],p[2]) for p in PT if p[0] in('bench','menhir','psign','well','statue','telescope','lookout','stonepile','table')];_ppt=STRtree([Point(p) for p in _pp9]);_ys=[a['g'] for a in AR if a['k'] in SOLID or a['k'] in('water','lake')];_yst=STRtree(_ys)
for i,r in enumerate(V):
    if r['c'] not in('path','trail','track','steps') or r['l'].length<30: continue
    for e in(0,-1):
        p=r['l'].coords[e];P=Point(p)
        if _deg(p)>1 or len(_px.query(P,predicate='dwithin',distance=30)) or len(_BT.query(P,predicate='dwithin',distance=12)) or len(_ppt.query(P,predicate='dwithin',distance=9)) or len(_yst.query(P,predicate='dwithin',distance=5)) : continue
        if r['c']=='track' and len(_FAT.query(P,predicate='dwithin',distance=9)): continue
        o=sorted((L[j].distance(P),j) for j in T.query(P,predicate='dwithin',distance=170) if j!=i and _nohw(V[j]) and L[j].distance(Point(r['l'].interpolate(.5,normalized=True)))>18)[:4];ok=0
        for d,j in o:
            q=shapely.shortest_line(P,L[j]).coords[-1]
            if _ad(math.atan2(q[1]-p[1],q[0]-p[0]),_dir(i,e))>1.75: continue
            l=route(p,q,min(r['w'],3),m=50)
            if l is None or l.length>d*1.9+20: continue
            n=way(r['c'] if r['c']!='steps' else 'path',l,r.get('n'));n['w']=r['w'];ok=1;_lk['path to nowhere carried on']+=1;_llog.append(('carried',*[round(v) for v in p],round(l.length)));break
        if not ok and SEA.contains(P.buffer(5)):
            a=_dir(i,e);h=int(abs(p[0]*3+p[1]));c=(p[0]+math.cos(a)*2.6,p[1]+math.sin(a)*2.6);AR.append(dict(k='gravelc',g=Polygon([(c[0]+math.cos(t*.35)*(3.6+.5*math.sin(2*t*.35+h)),c[1]+math.sin(t*.35)*(3.3+.4*math.cos(3*t*.35+h))) for t in range(18)]).buffer(0),s=0));PT.append(('bench',p[0]+math.cos(a)*4.2,p[1]+math.sin(a)*4.2,a+math.pi/2,1));PT.append(('psign',p[0]-math.sin(a)*2.6+math.cos(a),p[1]+math.cos(a)*2.6+math.sin(a),0,1));_lk['path to nowhere ends at a bench']+=1
# 6. homes a few metres from a track step back; where there is no room the plot stays empty and gets trees
_rh=[u for r in W['rails'] for u in _uncov(r)];_rht=STRtree(_rh);_all=_BG;_dl=set()
for b in BL:
    if not b.get('a') or b.get('n'): continue
    q=_rht.query(b['g'],predicate='dwithin',distance=7.5)
    if not len(q): continue
    R=min((_rh[i] for i in q),key=lambda l:l.distance(b['g']));d=R.distance(b['g']);z=shapely.shortest_line(R,b['g']).coords;m=math.dist(*z) or 1;ok=0
    if d>.1:
        for k in(7.6-d,6.8-d):
            dx,dy=(z[1][0]-z[0][0])/m*k,(z[1][1]-z[0][1])/m*k;g=affinity.translate(b['g'],dx,dy)
            if any(_BG[i].distance(g)<.8 for i in _BT.query(g.buffer(1)) if not _BG[i].equals(b['g'])) or any(L[i].distance(g)<V[i]['w']/2+.6 for i in T.query(g.buffer(6),predicate='intersects')) or len(_BWT.query(g,predicate='intersects')): continue
            b['parts']=[(p[0]+dx,p[1]+dy,*p[2:]) for p in b['parts']];b['g']=g;b['door']=(b['door'][0]+dx,b['door'][1]+dy) if b.get('door') else None;ok=1;_lk['home moved back from a track']+=1;break
    if not ok:
        if b.get('who'): _llog.append(('home stays',*[round(v) for v in b['g'].centroid.coords[0]],b['who']));_lk['home stays, somebody lives there']+=1;continue
        c=b['g'].centroid;_dl.add(id(b));[PT.append((t,c.x+u,c.y+v,0,.9)) for t,u,v in(('round',-2.5,1),('bush',2,-1.5),('birch',1.5,2.5))];_lk['home beside a track taken away']+=1
BL[:]=[b for b in BL if id(b) not in _dl]
# 7. a way stops at the door, not under the house
_BG2=[b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')];_B2=STRtree(_BG2)
for r in RD:
    if r['c'] not in('path','trail','track','alley') or r['l'].length<5 or r.get('tn'): continue
    q=[_BG2[i] for i in _B2.query(r['l'],predicate='intersects')]
    if not q: continue
    x=r['l'].difference(unary_union(q).buffer(.25));u=[u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString']
    if not u: r['_x']=1;continue
    m=max(u,key=lambda v:v.length)
    if len(u)>1 and m.length<.8*r['l'].length: continue
    if m.length>4: r['l']=m;_lk['way stops at the wall of the house']+=1
RD[:]=[r for r in RD if not r.pop('_x',None)];LN[:]=[l for l in LN if not l.pop('_x',None) and not l['l'].is_empty]
print('linkup',dict(_lk));json.dump(_llog,open('/tmp/h/linkup.json','w'),ensure_ascii=False)
