# faults the user marked on the morning of 25 December, and the same faults elsewhere. exec'd by footsync.py (needs W RD AR S BL PT LN C)
from shapely.ops import substring,linemerge
_Q27=collections.Counter()
def _pg(g,m=.2): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
def _ln(g,m=.5): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>m]
def _soft27(l):
    c=[p[:2] for p in l.coords]
    if len(c)<5: return LineString(c)
    o=[c[0]];m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(c,c[1:])];p=c[0]
    for i in range(1,len(c)-1):
        q=m[i] if i<len(c)-2 else c[-1]
        for t in(.25,.5,.75,1.): o.append(((1-t)**2*p[0]+2*t*(1-t)*c[i][0]+t*t*q[0],(1-t)**2*p[1]+2*t*(1-t)*c[i][1]+t*t*q[1]))
        p=q
    return LineString(o)
_WALLS=('fence','hedge','lowwall','whitewall','mudwall','adobewall','stonewall','swale','ditch')
def _pave(g,clear=True):                                     # new pavement: nothing else lies or stands on it
    S=W['surf'];g=g.buffer(0)
    if g.is_empty: return
    m=[u for v in S['m'].values() for u in v if u.intersects(g)];h=[b['g'].buffer(.15) for b in BL if b['g'].distance(g)<.2];w=[u for u in S['w'] if u.intersects(g)]
    g=g.difference(unary_union(m+h).buffer(.01)) if m or h else g
    n=g.difference(unary_union(w).buffer(.01)) if w else g
    n=_pg(n)
    if w:                                                    # one surface with the pavement it joins
        ids={id(u) for u in w};z=unary_union([u.buffer(.03) for u in w+n]).buffer(-.03);S['w'][:]=[u for u in S['w'] if id(u) not in ids]+_pg(z);AR[:]=[a for a in AR if not(a['k']=='walk' and any(a['g'].equals(u) or a['g'].representative_point().distance(u)<.01 and a['g'].intersects(u) for u in w))]+[dict(k='walk',g=u) for u in _pg(z)]
    else: S['w'].extend(n);AR.extend(dict(k='walk',g=u) for u in n)
    if not clear or not n: return
    z=unary_union(n).buffer(.12)
    for a in list(AR):
        if (a.get('yd') or a['k'] in('snowlot','garden','jgarden','court','court_d','green','lawn','park','flower','moss')) and a['g'].intersects(z):
            q=_pg(a['g'].difference(z),3)
            if q: a['g']=max(q,key=lambda u:u.area)
            else: AR.remove(a)
    f=[]
    for l in LN:
        if l['k'] in _WALLS and l['l'].intersects(z): f+=[dict(l,l=q) for q in _ln(l['l'].difference(z),1)]
        else: f.append(l)
    LN[:]=f;PT[:]=[p for p in PT if str(p[0]).startswith(('zeb','tact','sp_','bay')) or not z.contains(Point(p[1:3]))]
def _zeb(x,y,t,w,why=''):                                     # t: direction of the road
    m=max(4,min(16,round(w)));PT.append((f'zeb{m}',x,y,t+math.pi/2,w/m));_Q27['zebra']+=1
def _nozeb(x,y,r=3): n=len(PT);PT[:]=[p for p in PT if not(str(p[0]).startswith(('zeb','tactile','refuge')) and math.dist(p[1:3],(x,y))<r)];_Q27['zebra taken out']+=n-len(PT)
def _skiroad():                                               # the road to the ski hill: a pavement from the stairs round the bend to the turning place, one zebra on the straight, a car park with bays
    S=W['surf'];r=next((r for r in RD if r.get('n')=='滑雪坡路' and r['l'].distance(Point(11095,2966))<5),None)
    if r is None or any(p[0]=='bayg' and math.dist(p[1:3],(11096,2979))<14 for p in PT): return
    for q in(11117.6,): _nozeb(q,2948.5,4);PT[:]=[p for p in PT if not(p[0]=='tactile' and math.dist(p[1:3],(q,2948.5))<9)]
    U=unary_union([g for v in S['m'].values() for g in v if g.distance(Point(11095,2966))<70]);l=_soft27(r['l']);s0=l.project(Point(11117.3,2947));N=substring(l,min(s0,l.length),l.length);end=Point(l.coords[-1])
    lot=next(a for a in AR if a['k']=='snowlot' and a['g'].distance(Point(11096,2979))<3);c=[tuple(q) for q in lot['g'].minimum_rotated_rectangle.exterior.coords][:4]
    ring=U.buffer(2.1,join_style=1).difference(U);left=N.buffer(9,single_sided=True,cap_style=2);right=N.buffer(-9,single_sided=True,cap_style=2);north=left if left.distance(Point(11084,2961))<right.distance(Point(11084,2961)) else right;south=right if north is left else left
    X=next(l.interpolate(t) for t in __import__('numpy').arange(s0,l.length,.5) if l.interpolate(t).x<11088.2);t=math.atan2(l.interpolate(l.project(X)+1).y-l.interpolate(l.project(X)-1).y,l.interpolate(l.project(X)+1).x-l.interpolate(l.project(X)-1).x)
    bulb=end.buffer(9);S2=south.intersection(box(11040,2900,11104.5,3010))
    # the car park moves four metres down the slope: the pavement goes in front of it, the way in lies at its east end
    from shapely.affinity import translate,rotate
    a=math.atan2(c[1][1]-c[0][1],c[1][0]-c[0][0]);e=max(zip(c,c[1:]+c[:1]),key=lambda q:math.dist(*q));a=math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]);a=a if math.cos(a)>0 else a+math.pi;ux,uy=math.cos(a),math.sin(a);vx,vy=-uy,ux
    lot['g']=translate(lot['g'],vx*3.4,vy*3.4);g=lot['g'];q=g.centroid;L=max(math.dist(*z) for z in zip(c,c[1:]+c[:1]));Dp=min(math.dist(*z) for z in zip(c,c[1:]+c[:1]))
    P=lambda u,v:(q.x+ux*u+vx*v,q.y+uy*u+vy*v);PT[:]=[p for p in PT if not g.buffer(5).contains(Point(p[1:3])) or str(p[0]).startswith('sp_')]
    drive=Polygon([P(L/2-7.2,-Dp/2+.5),P(L/2-.8,-Dp/2+.5),P(L/2-.2,-Dp/2-14),P(L/2-8.2,-Dp/2-14)]).difference(U)
    drive=max(_pg(drive),key=lambda z:z.area) if _pg(drive) else drive
    m=next(k for k,v in S['m'].items() if any(z.distance(Point(11095,2968.9))<1 for z in v));S['m'][m].append(drive);U2=unary_union([z.buffer(.03) for z in S['m'][m] if z.distance(drive)<.2]).buffer(-.03);S['m'][m][:]=[z for z in S['m'][m] if z.distance(U2)>.0 or not z.intersects(U2)]+_pg(U2)
    lot['k']='asphalt';lot['g']=g
    for i in range(6): u=-L/2+2.9+i*4.5;PT.append(('bayh' if i==0 else 'bayg',*P(u,Dp/2-3.35),a,1))
    for i,kd in((1,'car_r'),(2,'car_w'),(4,'car_g')): u=-L/2+2.9+i*4.5;PT.append((next((k for k in _cars27 if k==kd),_cars27[i%len(_cars27)]),*P(u,Dp/2-3.35),a+math.pi/2 if 0 else a-math.pi/2,1))
    PT.append(('psign',*P(L/2-9,-Dp/2+.9),0,1))
    pave=ring.intersection(unary_union([north,S2,bulb.intersection(ring)])).difference(drive.buffer(.05))
    br=unary_union([b['l'].buffer(b['w']/2) for b in RD if b['c'] in('path','trail') and b['l'].distance(end)<3]);_pave(pave)
    LN[:]=[z for z in LN if not(z['k']=='swale' and z['l'].distance(N)<9)];_zeb(X.x,X.y,t,6.4)
    MK=S['mk'];MK[:]=[z for z in((k,_z) if not _z.intersects(end.buffer(8.5).union(X.buffer(2.4))) else (k,_z.difference(end.buffer(8.5).union(X.buffer(2.4)))) for k,_z in MK) for z in([z] if z[1].geom_type=='LineString' else [(z[0],o) for o in _ln(z[1],1)])]
    for sg in(1,-1): PT.append(('tactile',X.x-math.sin(t)*sg*4.1,X.y+math.cos(t)*sg*4.1,t+math.pi/2,1))
    print('skiroad',[round(v) for v in P(0,0)],'zebra',round(X.x),round(X.y))
_cars27=sorted({p[0] for p in PT if str(p[0]) in('car2','car','car_r','car_g','car_w','car_y','car_v','car_a','car_b')}) or ['car2']
def _sled():                                                  # no footpath crosses the sledge run any more: the way to the melt pond ends at the camp fire above it
    r=next((r for r in RD if r.get('n')=='融雪池小路'),None)
    if r is None: return
    c=[p[:2] for p in r['l'].coords];i=next((i for i,p in enumerate(c) if math.dist(p,(11813,2695))<4),None)
    if i is not None and math.dist(c[-1],(11668,2512))<4: r['l']=LineString(c[:i]);_Q27['way over the sledge run gone']+=1
    for q in list(RD):
        z=q['l'].coords
        if q['c']=='path' and min(math.dist(z[0][:2],(11618,2545)),math.dist(z[-1][:2],(11618,2545)))<3 and q['l'].distance(Point(11678,2744))<40:
            k=q['l'];k=k if math.dist(k.coords[0][:2],(11618,2545))<3 else LineString(list(k.coords)[::-1]);s=k.project(Point(11700,2708));q['l']=substring(k,min(k.length-3,s+4),k.length);_Q27['second way over the run gone']+=1
    F=S['f'];P=unary_union([a['g'] for a in AR if a['k']=='piste' and a['g'].area>9e3]);ok=unary_union([q['l'].buffer(q['w']/2+.5) for q in RD if q['c'] in('path','ped','alley','trail','steps','track') and q['l'].distance(P)<200]);o=[]
    Z=box(11600,2440,11840,2750)
    for g in F:
        if g.intersects(Z): o+=_pg(g.difference(Z.difference(ok)),1)
        else: o.append(g)
    F[:]=o
    if not any(p[0]=='bench' and math.dist(p[1:3],(11690,2703))<6 for p in PT): PT.append(('bench',11694,2705.5,.1,1))
def _treeway():                                               # no trunk on a way
    T=STRtree([r['l'] for r in RD]);n=0;o=[];K=('pine','fir','round','sakura','redmaple','maple','birch','orange','palm','willow','ginkgo','spruce','snowpine','cypress','oak','tree','conifer','bush')
    ks=[i for i,p in enumerate(PT) if any(str(p[0]).startswith(k) for k in K)];q=shapely.points([PT[i][1:3] for i in ks]);a,b=T.query(q,predicate='dwithin',distance=5.);bad=set()
    for i,j in zip(a,b):
        r=RD[int(j)]
        if r['c'] in('ghost','ramp') or r.get('tn'): continue
        if r['l'].distance(q[i])<r['w']/2+.35: bad.add(ks[i])
    _Q27['trees on a way']+=len(bad);PT[:]=[p for i,p in enumerate(PT) if i not in bad]
def _signs():                                                 # speed signs stand beside the road, not on it
    U=[g for v in S['m'].values() for g in v];T=STRtree(U)
    for i,p in enumerate(PT):
        if not str(p[0]).startswith('sp_'): continue
        q=Point(p[1:3]);j=[U[int(k)] for k in T.query(q,predicate='dwithin',distance=.75)]
        if not j: continue
        u=unary_union(j).buffer(.02);b=u.exterior if u.geom_type=='Polygon' else u.boundary
        s=b.interpolate(b.project(q));z=None
        for k in range(24):
            t=k*math.pi/12;c=Point(s.x+math.cos(t)*1.05,s.y+math.sin(t)*1.05)
            if u.distance(c)>.9 and (z is None or c.distance(q)<z.distance(q)): z=c
        if z is not None: PT[i]=(p[0],z.x,z.y,*p[3:]);_Q27['sign moved off the road']+=1
def _bands():                                                 # where the surface changes the band of setts lies exactly on the change, from kerb to kerb
    R=[r for r in RD if r['c'] in('hw','main','street','rural','lane') and not r.get('tn')];T=STRtree([r['l'] for r in R]);B=[]
    for bi,b in enumerate(S['bo']):
        c=b.interpolate(.5,normalized=True);j=T.query(c,predicate='dwithin',distance=2.2)
        x,y=b.coords[0],b.coords[-1];h=math.dist(x,y) or 1;n=((y[0]-x[0])/h,(y[1]-x[1])/h);d=(-n[1],n[0]);G=[(m,g) for m,v in S['m'].items() for g in v if g.distance(c)<14] if 0 else None;B.append((c,n,d,h))
    U=[(m,g) for m,v in S['m'].items() for g in v];UT=STRtree([g for _,g in U]);cut={};add=collections.defaultdict(list)
    for i,(c,n,d,h) in enumerate(B):
        near=[int(k) for k in UT.query(c,predicate='dwithin',distance=9)];side=[]
        for e in(1,-1):
            q=None
            for f in(1.2,2.2,3.2):
                p=Point(c.x+d[0]*f*e,c.y+d[1]*f*e);q=next((U[k][0] for k in near if U[k][1].contains(p)),None)
                if q is not None: break
            side.append(q)
        if None in side or side[0]==side[1]: continue
        loc=unary_union([U[k][1] for k in near]).buffer(.05).buffer(-.05);X=LineString([(c.x-n[0]*(h/2+5),c.y-n[1]*(h/2+5)),(c.x+n[0]*(h/2+5),c.y+n[1]*(h/2+5))]).intersection(loc);X=next((x for x in getattr(X,'geoms',[X]) if x.geom_type=='LineString' and x.distance(c)<.6),None)
        if X is None or X.length>h+3.2 or X.length<2: continue
        x,y=X.coords[0],X.coords[-1];w=X.length;S['bo'][i]=LineString([X.interpolate(.12),X.interpolate(w-.12)])
        for e,m in zip((1,-1),side):
            o=side[1] if m==side[0] else side[0];bx=Polygon([(x[0]-n[0]*.4,x[1]-n[1]*.4),(y[0]+n[0]*.4,y[1]+n[1]*.4),(y[0]+n[0]*.4+d[0]*e*5.5,y[1]+n[1]*.4+d[1]*e*5.5),(x[0]-n[0]*.4+d[0]*e*5.5,x[1]-n[1]*.4+d[1]*e*5.5)])
            for k in near:
                if U[k][0]!=o: continue
                z=U[k][1].intersection(bx)
                if z.area>.15: cut.setdefault(k,[]).append(bx);add[m].append(z);_Q27['surface that ran past its band']+=1
    if cut:
        N={m:[] for m in S['m']}
        for k,(m,g) in enumerate(U): N[m]+=_pg(g.difference(unary_union(cut[k])),.05) if k in cut else [g]
        for m,z in add.items():
            for g in z:
                for q in _pg(g,.05):
                    t=[i for i,u in enumerate(N[m]) if u.distance(q)<.06]
                    if t: u=unary_union([N[m][i].buffer(.03) for i in t]+[q.buffer(.03)]).buffer(-.03);N[m]=[v for i,v in enumerate(N[m]) if i not in t]+_pg(u,.05)
                    else: N[m].append(q)
        for m in S['m']: S['m'][m][:]=N[m]
def _corners(show=None):                                      # a pavement goes on round the corner to the next pavement or to a zebra
    exec(open('/tmp/h/junct.py').read(),globals());O=_junc(W,RD);ZT=[p for p in PT if str(p[0]).startswith('zeb')];ZZ=STRtree([Point(p[1:3]) for p in ZT]);HB=STRtree([b['g'] for b in BL]);spots=[]
    for P,cut,side,arcs,st,J in O:
        if sum(a or b for a,b in side)<2: continue
        E=[]                                                  # which arm and side both ends of every corner touch
        for g in arcs:
            z=[]
            for e in(g.coords[0],g.coords[-1]):
                q=Point(e);f=min(((k,s_,Point(cut[k][3].coords[s_]).distance(q)) for k in range(len(cut)) for s_ in(0,-1)),key=lambda v:v[2]);k=f[0];X=cut[k][3];n=cut[k][4];p=cut[k][5];c=X.coords[f[1]];z.append((k,0 if (c[0]-p.x)*n[0]+(c[1]-p.y)*n[1]>0 else 1,f[2]))
            E.append(z)
        if any(z[2]>1.5 for q in E for z in q): _Q27['corner not clear']+=1;continue
        need=[any(side[k][s_] for k,s_,_ in q) for q in E];zb=set()
        for _ in range(6):
            ch=False
            for q,nd in zip(E,need):
                if nd:
                    for k,s_,_d in q:
                        if not side[k][s_] and k not in zb: zb.add(k);ch=True
            for i,q in enumerate(E):
                if not need[i] and any(k in zb for k,_,_ in q): need[i]=True;ch=True
            if not ch: break
        new=[]
        for g,nd in zip(arcs,need):
            if nd: new.append(g.buffer(2.05,cap_style=2,join_style=1).difference(J.buffer(.01)))
        if not new: continue
        g=unary_union(new);old=unary_union([u for u in S['w'] if u.distance(P)<40]);add=g.difference(old.buffer(.1)).buffer(-.25).buffer(.25)
        if len(HB.query(add.buffer(-.4),predicate='intersects')) and sum(BL[int(k)]['g'].intersection(add).area for k in HB.query(add,predicate='intersects'))>3: _Q27['a house stands at the corner']+=1;continue
        n=0
        for k in zb:
            r,l,s,X,nn,p=cut[k];c=X.interpolate(.5,normalized=True);q=l.interpolate(max(0,s-1.7));t=math.atan2(-nn[0],nn[1]) if 0 else math.atan2(p.y-q.y,p.x-q.x);c=Point(c.x-math.cos(t)*1.7,c.y-math.sin(t)*1.7)
            if len(ZZ.query(c,predicate='dwithin',distance=11)): continue
            Y=LineString([(c.x-math.sin(t)*12,c.y+math.cos(t)*12),(c.x+math.sin(t)*12,c.y-math.cos(t)*12)]).intersection(J);Y=next((y for y in getattr(Y,'geoms',[Y]) if y.geom_type=='LineString' and y.distance(c)<1),None)
            if Y is None: continue
            c=Y.interpolate(.5,normalized=True);_zeb(c.x,c.y,t,Y.length-.5);n+=1
            for sg in(1,-1): PT.append(('tactile',c.x-math.sin(t)*sg*(Y.length/2+.75),c.y+math.cos(t)*sg*(Y.length/2+.75),t+math.pi/2,1))
            z=c.buffer(2.3);S['mk'][:]=[(k2,o) for k2,l2 in S['mk'] for o in([l2] if not l2.intersects(z) else _ln(l2.difference(z),1))]
        if add.area>1 or n: _pave(add);_Q27['corners made good']+=1;spots.append((round(P.x),round(P.y),round(add.area),n))
    print('corners',len(spots),spots);return spots
def _mist():                                                  # 眠风环路 runs on into 雾坡; 缆车路 gives way
    if any(p[0]=='giveway' and math.dist(p[1:3],(23368,6791))<9 for p in PT): return
    a=next((l for k,l in S['mk'] if k=='h' and l.distance(Point(23374.5,6790.2))<.6),None)
    if a is None: return
    e=a.coords[0] if math.dist(a.coords[0],(23374.5,6790.2))<1 else a.coords[-1];b=min(S['bo'],key=lambda b:b.distance(Point(23384.2,6801.2))).interpolate(.5,normalized=True);q=(23376.9,6796.6);L=[((1-t)**2*e[0]+2*t*(1-t)*q[0]+t*t*(b.x-.8),(1-t)**2*e[1]+2*t*(1-t)*q[1]+t*t*(b.y-.2)) for t in[i/10 for i in range(11)]];S['mk'].append(('h',LineString(L)))
    g=next(r for r in RD if r.get('n')=='缆车路');l=g['l'];l=l if math.dist(l.coords[0][:2],(23380.4,6800.1))<3 else LineString(list(l.coords)[::-1]);p=l.interpolate(10.5);o=l.interpolate(9.5);PT.append(('giveway',p.x,p.y,math.atan2(o.y-p.y,o.x-p.x),1));_Q27['give way']+=1
for _f in(_skiroad,_sled,_bands,_corners,_mist,_signs,_treeway):
    try: _f()
    except Exception as _e: import traceback;print('late27 failed',_f.__name__,traceback.format_exc()[-500:])
print('late27',dict(_Q27))
# ---- second list of the morning
def _pol(l,w): return l.buffer(w,cap_style=1,join_style=1)
def _smoothtrail():                                           # a trail in the hills bends, it does not jerk
    import numpy as np
    for r in RD:
        if r['c']!='trail' or r['l'].length<30 or r.get('tn'): continue
        l=r['l'];n=max(8,int(l.length/1.5));P=np.array([l.interpolate(i*l.length/n).coords[0][:2] for i in range(n+1)]);d=np.diff(P,axis=0);a=np.unwrap(np.arctan2(d[:,1],d[:,0]));k=np.abs(a[2:]-a[:-2]) if len(a)>4 else np.zeros(1)
        if (k>.55).sum()<3: continue
        Q=np.pad(P,((6,6),(0,0)),mode='reflect',reflect_type='odd');g=np.exp(-np.arange(-6,7)**2/(2*2.4**2));g/=g.sum();Q=np.stack([np.convolve(Q[:,i],g,'valid') for i in(0,1)],1);Q[0]=P[0];Q[-1]=P[-1];q=LineString(Q).simplify(.08)
        for f in('br','st'):
            if r.get(f): r[f]=[substring(q,*sorted((q.project(Point(u.coords[0])),q.project(Point(u.coords[-1]))))) if not hasattr(u,'geoms') else u for u in r[f]]
        ends=[P[0],P[-1]];r['l']=q;_Q27['trail made smooth']+=1
def _springfall():                                            # the way past the waterfall above the snow village: one curve down to the stream, a bridge as wide as the way, a spring basin with its stones in a ring
    r=next((r for r in RD if r['c']=='trail' and r['l'].distance(Point(12228.4,1676.1))<1.5 and r['l'].distance(Point(12258,1655.6))<1.5),None)
    if r is None: return
    c=[p[:2] for p in r['l'].coords];i=min(range(len(c)),key=lambda i:math.dist(c[i],(12191.8,1720.7)));j=min(range(len(c)),key=lambda i:math.dist(c[i],(12250.7,1661.8)));m=[(12201,1709),(12209.5,1700),(12219,1692),(12228,1684.5),(12235,1676),(12240.6,1667.5)];br=[u for u in r.get('br') or [] if u.distance(Point(12240,1669))>12];bt=(list(r.get('bt') or [])+[0]*9);bt=[t for t,u in zip(bt,r.get('br') or []) if u.distance(Point(12240,1669))>12]
    c=c[:min(i,j)+1]+(m if i<j else m[::-1])+c[max(i,j):];r['l']=_soft27(LineString(c));s=r['l'].project(Point(12239.9,1668.9));br.append(substring(r['l'],s-3.3,s+3.3));bt.append(2)
    r['br']=br;r['bt']=bt
    r['st']=[u for u in(r.get('st') or []) if u.distance(Point(12222,1683))>22]
    q=Point(12251.5,1667.5);PT[:]=[p for p in PT if not(p[0] in('slab','stone','fern','rocks','reed','reeds','cairn') and math.dist(p[1:3],(12249,1668))<14)];AR[:]=[a for a in AR if not(a['k'] in('slab','spot','moss') and a['g'].distance(q)<8 and a['g'].area<30)]
    PT.extend([('rocks',12256.4,1664.3,.4,.6),('rocks',12257.2,1669.4,1.7,.5),('stone',12253.2,1672.4,2.,.7),('fern',12255.2,1673.6,.5,.8),('fern',12258.8,1666.6,1.4,.7),('fern',12249.2,1674.2,2.2,.6),('fern',12222,1664,.3,.9),('fern',12231.5,1661.5,1.1,.8)]);_Q27['spring and bridge']+=1
def _roadhead():                                              # the lane in the wood leads to the start of the forest walk: a gravel place with room for four cars, a board, seats
    if any(p[0]=='signpost' and math.dist(p[1:3],(16790,4277))<16 for p in PT): return
    _nozeb(16770.5,4297.4,4);PT[:]=[p for p in PT if not(p[0]=='tactile' and math.dist(p[1:3],(16770.5,4297.4))<8)]
    from shapely.affinity import rotate
    o=(16758,4275);S['w'][:]=[g for g in S['w'] if g.distance(LineString([o,(16771,4286)]))>5 or g.area>400];AR[:]=[a for a in AR if not(a['k']=='walk' and a['g'].distance(LineString([o,(16771,4286)]))<5 and a['g'].area<400)]
    U=unary_union([g for v in S['m'].values() for g in v if g.distance(Point(16765,4285))<30]);k=[(16764,4270),(16772,4261),(16786,4258),(16797,4264),(16800,4275),(16793,4283),(16780,4286),(16770,4284)]
    c=k+k[:3];z=Polygon(_soft27(LineString(k+[k[0],k[1]])).coords[2:-2]).buffer(0);z=_pg(z.buffer(1.5).buffer(-1.5).union(Polygon([(16757,4270),(16765,4266),(16773,4283),(16765,4288)])).buffer(2).buffer(-2).difference(U.buffer(.02)),5);z=max(z,key=lambda g:g.area);AR.append(dict(k='gravelc',g=z))
    PT[:]=[p for p in PT if not z.buffer(1.2).contains(Point(p[1:3]))];LN[:]=[q for l in LN for q in([l] if not(l['k'] in _WALLS and l['l'].intersects(z.buffer(1))) else [dict(l,l=u) for u in _ln(l['l'].difference(z.buffer(1)),2)])]
    r=next((r for r in RD if r['c']=='trail' and r['l'].distance(Point(16770.5,4297.4))<1),None)
    if r: c=[p[:2] for p in r['l'].coords];c=c if math.dist(c[0],(16770.5,4297.4))<2 else c[::-1];i=next(i for i,p in enumerate(c) if p[0]>16820);r['l']=LineString([(16796,4270.5),(16803,4271),(16811,4270)]+c[i:])
    for i,k in enumerate(('car_r','car_w','car_y')): PT.append((k,16774.6+i*4.6,4263.9-i*.9,-.19+math.pi/2,1))
    PT.extend([('signpost',16797.2,4274.6,0,1),('board',16794.4,4278.6,.5,1),('bench',16787.5,4281.6,.35,1),('table',16781.4,4281.8,.2,1),('bin',16791.6,4280.8,0,1)]);_Q27['head of the forest walk']+=1
def _deadmarks():                                             # the dashes in the middle of a road stop before a turning place
    R=[r for r in RD if r['c'] in('hw','main','street','rural','lane')];T=STRtree([r['l'] for r in R]);U=[g for v in S['m'].values() for g in v];UT=STRtree(U);Z=[]
    for r in R:
        for e in(0,-1):
            q=Point(r['l'].coords[e][:2])
            if len(T.query(q,predicate='dwithin',distance=2))>1: continue
            i=r['l'].interpolate(1.) if e==0 else r['l'].interpolate(r['l'].length-1.);h=math.dist(q.coords[0],i.coords[0]) or 1;n=(-(i.y-q.y)/h,(i.x-q.x)/h);w=r['w']/2+1.3
            if all(len(UT.query(Point(q.x+n[0]*w*s,q.y+n[1]*w*s),predicate='within')) for s in(1,-1)): Z.append(q.buffer(r['w']/2+6.5))
    if not Z: return
    ZT=STRtree(Z);o=[]
    for k,l in S['mk']:
        j=ZT.query(l,predicate='intersects')
        if not len(j): o.append((k,l));continue
        o+=[(k,q) for q in _ln(l.difference(unary_union([Z[int(i)] for i in j])),1)];_Q27['marks ended before a turning place']+=1
    S['mk'][:]=o
_REF=('refuge','refuge_g','island','zebisl')
def _blindzeb():                                              # a zebra leads from somewhere to somewhere
    G=list(S['w'])+[a['g'] for a in AR if a['k'] in('plaza','platform','court','court_d','deck','asphalt','snowlot','sandlot','gravelc','yard','stplaza','pkwalk','pier','quay','slab','park','spot','plaza_d','schoolyard','parking')]+[r['l'].buffer(r['w']/2) for r in RD if r['c'] in('path','ped','trail','alley','steps','track','lane')]+[b['g'] for b in BL]+[Point(p[1:3]).buffer(1) for p in PT if p[0] in _REF];T=STRtree(G);U=[g for v in S['m'].values() for g in v];UT=STRtree(U);bad=[]
    for p in PT:
        if not str(p[0]).startswith('zeb'): continue
        h=float(p[0][3:])*p[4]/2;ok=0
        for s in(1,-1):
            c,d=math.cos(p[3]),math.sin(p[3]);f=False
            for o,w in((.6,.7),(1.5,2.6),(3.4,.7)):         # a path may meet the road a little to the side
                q=Point(p[1]+c*s*(h+o),p[2]+d*s*(h+o))
                if len(T.query(q,predicate='dwithin',distance=w)): f=True;break
            ok+=f
        if ok<2: bad.append(p)
    if bad:                                                   # a crossing in two halves goes as a whole
        ref=[Point(p[1:3]) for p in PT if p[0]=='refuge'];rt=STRtree(ref);nb=[]
        for p in bad:
            for i in rt.query(Point(p[1:3]),predicate='dwithin',distance=5.5): nb+=[q for q in PT if str(q[0]).startswith('zeb') and q is not p and ref[int(i)].distance(Point(q[1:3]))<5.5]
        bad+=[q for q in nb if not any(q is b for b in bad)]
    _Q27['zebra with nothing on the other side']+=len(bad);print('blind zebras',[(round(p[1]),round(p[2])) for p in bad][:60]);b=set(map(id,bad));bq=STRtree([Point(p[1:3]) for p in bad]) if bad else None
    PT[:]=[p for p in PT if id(p) not in b and not(p[0] in('tactile','refuge') and bq is not None and len(bq.query(Point(p[1:3]),predicate='dwithin',distance=7.5)))]
def _checker27():
    y=[a for a in AR if a['k'] in('asphalt','green','garden','lawn') and a.get('yd') and a['g'].distance(Point(13739,6517))<2 and a['g'].area<1500];i={id(a) for a in y};AR[:]=[a for a in AR if id(a) not in i];_Q27['yard under the rubbish station']+=len(y)
    g=next((a for a in AR if a['k']=='garden' and a['g'].distance(Point(14341,7793))<9 and a.get('yd')),None)
    if g is not None:                                         # 1325: the tower on the town wall is not a house with a garden
        z=g['g'].buffer(.8);AR.remove(g);LN[:]=[l for l in LN if not(l['k']=='lowwall' and z.contains(l['l'].centroid) or l['k']=='lowwall' and l['l'].within(z.buffer(1)))];PT[:]=[p for p in PT if not z.contains(Point(p[1:3]))];BL[:]=[b for b in BL if not(b['k']=='shed' and b['g'].distance(Point(14349,7797))<3)];_Q27['tower without a garden']+=1
    if not any(a['k']=='water' and a['g'].distance(Point(10506.5,6044))<.3 for a in AR):  # 1326
        q=LineString([(10499.6,6034),(10503.2,6036.4),(10506,6040.5),(10508.6,6046),(10511.3,6051.5)]);AR.append(dict(k='water',g=_soft27(q).buffer(1.5,cap_style=1).union(Point(10511,6051).buffer(1.9))));PT[:]=[p for p in PT if q.distance(Point(p[1:3]))>2];_Q27['brook reaches the river']+=1
    T=STRtree([q for r in W['rails'] for q in _ln(r['l'].difference(unary_union([u.buffer(3) for u in r.get('tn') or []])))]);b=[b for b in BL if b['k']=='shed' and b['g'].area<9 and len(T.query(b['g'],predicate='dwithin',distance=4.6))];i={id(x) for x in b};BL[:]=[x for x in BL if id(x) not in i];_Q27['sheds at the track gone']+=len(b)
def _lotway(dry=False):                                       # where cars stand there is a way in from the road
    ck=('car','car2','car_r','car_w','car_y','car_g','car_b','van','truck');CT=STRtree([Point(p[1:3]) for p in PT if p[0] in ck]);M=[(m,g) for m,v in S['m'].items() for g in v];MT=STRtree([g for _,g in M]);bt=STRtree([b['g'] for b in BL]);
    G=[a['g'] for a in AR if a['k'] in('garden','water','farm','pool','pond','court','deck') and a['g'].area<60000];GT=STRtree(G);R=[r for r in RD if r['c'] in('main','street','rural','lane','hw') and not r.get('hwy')];RT=STRtree([r['l'] for r in R]);wl=[l for l in LN if l['k'] in _WALLS];WT=STRtree([l['l'] for l in wl]);PV=STRtree([a['g'] for a in AR if a['k'] in('asphalt','parking','gravelc')]);out=[];DR=[];KB=[]
    ZT=STRtree([Point(p[1:3]) for p in PT if str(p[0]).startswith(('zeb','tactil'))]);BT_=STRtree([Point(p[1:3]) for p in PT if str(p[0]).startswith(('busbox','bs_'))])      # never at a zebra, not at a bus stop
    for a in list(AR):
        if a['k'] not in('asphalt','yard','court_d','court','snowlot','gravelc','sandlot','parking') or not 200<a['g'].area<20000: continue
        g=max(_pg(a['g']),key=lambda z:z.area);n=len(CT.query(g,predicate='contains'))
        if n<2 or len(MT.query(g,predicate='dwithin',distance=.12)): continue
        if any(PV.geometries[int(i)] is not g for i in PV.query(g,predicate='dwithin',distance=.6)): continue
        if any(R[int(i)]['l'].distance(g)<R[int(i)]['w']/2 for i in RT.query(g,predicate='dwithin',distance=8)): continue
        if any(r['l'].distance(g)<1 for r in RD if r['c'] in('path','lane','alley','ped','track') and r['w']>=3 and r['l'].distance(g)<1): out.append(('path only',a['k'],round(g.centroid.x),round(g.centroid.y),n))
        e=g.exterior;best=None
        for i in range(int(e.length/2)):
            p=e.interpolate(i*2.);j=int(RT.nearest(p));l=R[j]['l'];d=l.distance(p)
            if d>45: continue
            q=l.interpolate(l.project(p));s=LineString([p,q]);c=s.buffer(3.,cap_style=2)
            if s.crosses(g.buffer(-.3)) or len(bt.query(c,predicate='intersects')) or any(G[int(k)].intersection(c).area>.5 for k in GT.query(c,predicate='intersects')): continue
            tq=((q.x-p.x)/(d or 1),(q.y-p.y)/(d or 1));k=d+(60. if len(ZT.query(s,predicate='dwithin',distance=5.5)) else 0.)+(25. if len(BT_.query(s,predicate='dwithin',distance=6.)) else 0.)+sum(5. for v in(2.8,-2.8) if g.distance(Point(p.x-tq[1]*v,p.y+tq[0]*v))>1.2)+(8. if len(WT.query(p,predicate='dwithin',distance=1.8)) else 0.)      # through the gate, not at the corner
            if best is None or k<best[0]: best=(k,s,R[j])
        out.append((a['k'],round(g.centroid.x),round(g.centroid.y),round(g.area),n,None if best is None else round(best[0],1)))
        if best is None or dry or best[0]>58: continue
        _,s,r=best;near=[M[int(i)] for i in MT.query(s,predicate='dwithin',distance=.5) if M[int(i)][1].distance(Point(s.coords[-1]))<1]
        if not near: continue
        m=near[0][0];(x0,y0),(x1,y1)=s.coords;h=s.length;t=((x1-x0)/h,(y1-y0)/h);nn=(-t[1],t[0]);w=r['w']/2;P=lambda u,v:(x0+t[0]*u+nn[0]*v,y0+t[1]*u+nn[1]*v)
        c=Polygon([P(-.4,-3),P(-.4,3),P(h,3),P(h,-3)]);loc=unary_union([M[int(i)][1] for i in MT.query(s.buffer(12),predicate='intersects')]).intersection(s.buffer(14));lot_=g      # square to the kerb, round at both corners
        c=max(_pg(unary_union([c,loc]).buffer(2.6,quad_segs=6).buffer(-2.6,quad_segs=6).difference(loc.buffer(.01)).intersection(s.buffer(6.4)).difference(g.buffer(-.4))),key=lambda z:z.intersection(c).area,default=c)
        q=[bt.geometries[int(i)] for i in bt.query(c,predicate='intersects')];c=max(_pg(c.difference(unary_union(q)) if q else c),key=lambda z:z.area);DR.append((m,c));KB.extend(_ln(unary_union([c.buffer(.03),loc.buffer(.03)]).buffer(-.03).boundary.intersection(c.buffer(.05)).difference(g.buffer(.15)),.6));_Q27['ways into car places']+=1
    if DR:                                                    # all the ways at once: into the road, through the pavement, fences and hedges open
        for m in {m for m,_ in DR}:
            D=[c for k,c in DR if k==m];DT=STRtree(D);t=[u for u in S['m'][m] if len(DT.query(u,predicate='dwithin',distance=.1))];i={id(u) for u in t};S['m'][m][:]=[u for u in S['m'][m] if id(u) not in i]+_pg(unary_union([u.buffer(.03) for u in t+D]).buffer(-.03))
        S['ed'][:]=[u for z in S['ed'] for u in(_ln(z.difference(unary_union([c for _,c in DR if c.intersects(z)]).buffer(.06)),.4) if any(c.intersects(z) for _,c in DR) else [z])]+KB
        D=[c.buffer(.12) for _,c in DR];DT=STRtree(D);cut=lambda g:unary_union([D[int(i)] for i in DT.query(g,predicate='intersects')])
        S['w'][:]=[z for q in S['w'] for z in(_pg(q.difference(cut(q)),.6) if len(DT.query(q,predicate='intersects')) else [q])]
        S['f'][:]=[dict(z,g=u) if isinstance(z,dict) else u for z in S['f'] for u in(_pg((z['g'] if isinstance(z,dict) else z).difference(cut(z['g'] if isinstance(z,dict) else z)),.6) if len(DT.query(z['g'] if isinstance(z,dict) else z,predicate='intersects')) else [z['g'] if isinstance(z,dict) else z])]
        for b in list(AR):
            if b['k']=='walk' and len(DT.query(b['g'],predicate='intersects')):
                q_=sorted(_pg(b['g'].difference(cut(b['g'])),.6),key=lambda z:-z.area)
                if q_: b['g']=q_[0];AR.extend(dict(b,g=z) for z in q_[1:])
        LN[:]=[q for l in LN for q in([l] if l['k'] in('pipe','cable') or not len(DT.query(l['l'],predicate='dwithin',distance=.4)) else [dict(l,l=u) for u in _ln(l['l'].difference(unary_union([D[int(i)].buffer(.4) for i in DT.query(l['l'],predicate='dwithin',distance=.4)])),1.5)])]
        P_=[Point(p[1:3]) for p in PT];k=set(int(i) for i in STRtree(P_).query(D,predicate='dwithin',distance=.8)[1]);PT[:]=[p for i,p in enumerate(PT) if i not in k or str(p[0]).startswith(('zeb','manhole','drain'))]
    print('lots without a way in',out);return out
def _carbays():                                               # cars on a paved place stand in marked bays, never loose in the middle
    B=[Point(p[1:3]) for p in PT if str(p[0]).startswith('bay')];BT=STRtree(B);C=[(i,p) for i,p in enumerate(PT) if p[0] in('car','car2','car_r','car_w','car_y','car_g','car_b')];CT=STRtree([Point(p[1:3]) for _,p in C]);oth=STRtree([Point(p[1:3]) for p in PT if not str(p[0]).startswith(('car','bay'))]);bt=STRtree([b['g'] for b in BL]);seen=set()
    for a in AR:
        if a['k'] not in('asphalt','plaza','plaza_d','court_d','court','snowlot') or a['g'].area<200: continue
        c=[int(i) for i in CT.query(a['g'],predicate='contains') if int(i) not in seen]
        if len(c)<2 or len(BT.query(a['g'],predicate='intersects')): continue
        while c:
            i0=c.pop(0);p=PT[C[i0][0]];ax=(math.cos(p[3]),math.sin(p[3]));nx=(-ax[1],ax[0]);R=[(0.,i0)]
            for j in list(c):
                q=PT[C[j][0]];u=(q[1]-p[1])*nx[0]+(q[2]-p[2])*nx[1];v=(q[1]-p[1])*ax[0]+(q[2]-p[2])*ax[1]
                if abs(v)<1 and abs(math.sin(q[3]-p[3]))<.1 and abs(u)<30: R.append((u,j))
            R.sort();gaps=[y[0]-x[0] for x,y in zip(R,R[1:])]
            if len(R)<2 or max(gaps)>9: continue
            for _,j in R:
                if j in c: c.remove(j)
            seen|={j for _,j in R};u0=R[0][0];n=int(math.ceil((R[-1][0]-u0)/4.5))+1;use=set()
            for u,j in R:
                k=round((u-u0)/4.5)
                while k in use: k+=1
                use.add(k);q=PT[C[j][0]];PT[C[j][0]]=(q[0],p[1]+nx[0]*(u0+k*4.5),p[2]+nx[1]*(u0+k*4.5),*q[3:]);n=max(n,k+1)
            for k in range(-2,n+2):
                x,y=p[1]+nx[0]*(u0+k*4.5),p[2]+nx[1]*(u0+k*4.5);s=Polygon([(x+ax[0]*l+nx[0]*w,y+ax[1]*l+nx[1]*w) for l,w in((-3.2,-2.2),(3.2,-2.2),(3.2,2.2),(-3.2,2.2))])
                if not a['g'].contains(s) or len(bt.query(s,predicate='intersects')) or(k not in use and len(oth.query(s,predicate='intersects'))): continue
                PT.append(('bayg',x,y,p[3]+math.pi/2,1));_Q27['bays under parked cars']+=1
for _f in(_springfall,_smoothtrail,_roadhead,_deadmarks,_blindzeb,_checker27,_lotway,_carbays):
    try: _f()
    except Exception as _e: import traceback;print('late27 failed',_f.__name__,traceback.format_exc()[-500:])
print('late27 b',dict(_Q27))
