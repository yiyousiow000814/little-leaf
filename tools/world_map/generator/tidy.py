# ways that start from nothing, ways over the sea, paths against walls, fences: put right the way a person would build them. exec'd in joints.py right after depotroad.py
import shapely,random as _rn
from shapely.prepared import prep
from skimage.graph import route_through_array as _rta_
import scipy.ndimage as _nd_
_tn=collections.Counter();_tr=_rn.Random(4711);
def _split(g,o):                                         # land in small squares, so that every question about it is quick
    x0,y0,x1,y1=g.bounds
    if max(x1-x0,y1-y0)<420 or len(g.exterior.coords)<60 and not g.interiors: o.append(g);return
    m=(x0+x1)/2 if x1-x0>y1-y0 else (y0+y1)/2
    for b in((box(x0-1,y0-1,m+.05,y1+1),box(m-.05,y0-1,x1+1,y1+1)) if x1-x0>y1-y0 else (box(x0-1,y0-1,x1+1,m+.05),box(x0-1,m-.05,x1+1,y1+1))):
        for u in poly(g.intersection(b)): _split(u,o)
LANDP=[];[_split(p,LANDP) for p in SEA.geoms];_lt=STRtree(LANDP);SEAP=shapely.prepared.prep(SEA) if 0 else SEA;shapely.prepare(SEA);print('land pieces',len(LANDP));TREES={'round','palm','pine','sakura','redmaple','bamboo_t','jpine','ginkgo','birch','olive','cloudtree','pottedtree','orange_t'}
FIELD=('paddy','paddyw','paddyg','wheat','veg','terr1','terr2','terr3','terrace','fallow','swath','bean','hayfield','flower','vine','herb','tea','teab','date1','date2','date3','pasture','meadow','longgrass','graze','nursery','reedbed')
SOLID=('farm','plaza','court','yard','asphalt','parking','quay','pier','platform','deck','boardwalk','sandlot','step','gravelc','snowlot','schoolyard','plaza_d','court_d','slab','mole','dam','gravel','spot','turn','site','camp','cemetery','testtrack','sandcourt')
BADW=('water','canalw','moat','pool','pond','lake','hotspring','brine0','brine1','brine2','brine3','saltpan','drypan','glasspan','leachpond','leachpond2','filterbed','clar','clar2','pit','quarry','tidepool')
def _landin(b): return unary_union([LANDP[i].intersection(b) for i in _lt.query(b,predicate='intersects')])
_BG=[b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')];_BT=STRtree(_BG);_RL=[r['l'] for r in W['rails'] if not r.get('tn')]+[l['l'] for l in LN if l['k'] in('narrow','salttrack')];_RLT=STRtree(_RL)
_FA=[a['g'] for a in AR if a['k'] in FIELD or a['k'].startswith('fr_')];_FAT=STRtree(_FA);_GA=[a['g'] for a in AR if a['k'] in('garden','jgarden','court','court_d','veg','yard','schoolyard')];_GAT=STRtree(_GA);_BW=[a['g'] for a in AR if a['k'] in BADW]+WG;_BWT=STRtree(_BW)
def route(a,b,w=3,m=70,G=2.5):
    """a walkable line over land from a to b, round houses, water and rails; None when there is none"""
    x0,y0,x1,y1=min(a[0],b[0])-m,min(a[1],b[1])-m,max(a[0],b[0])+m,max(a[1],b[1])+m;B=box(x0,y0,x1,y1);nx,ny=int((x1-x0)/G)+1,int((y1-y0)/G)+1;X,Y=np.meshgrid(x0+(np.arange(nx)+.5)*G,y0+(np.arange(ny)+.5)*G);C=np.ones(X.shape)
    def lay(g,v):
        if g.is_empty: return
        shapely.prepare(g);h=shapely.contains_xy(g,X,Y);C[h]=np.maximum(C[h],v)
    lay(unary_union([_FA[i] for i in _FAT.query(B,predicate='intersects')]),3.);lay(unary_union([_GA[i] for i in _GAT.query(B,predicate='intersects')]),9.);L=_landin(B.buffer(20)).buffer(-(w/2+3));shapely.prepare(L);C[~shapely.contains_xy(L,X,Y)]=4000
    lay(unary_union([_RL[i].intersection(B).buffer(5) for i in _RLT.query(B,predicate='intersects')]),4000);lay(unary_union([_BW[i].intersection(B).buffer(w/2+1.2) for i in _BWT.query(B,predicate='intersects')]),4000);lay(unary_union([_BG[i].buffer(w/2+1.6) for i in _BT.query(B,predicate='intersects')]),4000)
    lay(unary_union([_ok[i].intersection(B) for i in _okt.query(B,predicate='intersects')]),60)
    f=lambda p:(min(ny-1,max(0,int((p[1]-y0)/G))),min(nx-1,max(0,int((p[0]-x0)/G))));A,Z=f(a),f(b)
    for q in(A,Z):                                       # the ends themselves may lie on a road or a yard
        for i in range(-3,4):
            for j in range(-3,4):
                if 0<=q[0]+i<ny and 0<=q[1]+j<nx: C[q[0]+i,q[1]+j]=min(C[q[0]+i,q[1]+j],30)
    if A==Z: return LineString([a,((a[0]+b[0])/2,(a[1]+b[1])/2),b]) if math.dist(a,b)>.2 else None
    P,c=_rta_(C,A,Z,fully_connected=True,geometric=True)
    if any(C[q]>=4000 for q in P): route.why=C[max(P,key=lambda q:C[q])];return None
    c=np.array([(x0+(j+.5)*G,y0+(i+.5)*G) for i,j in P],float)
    if len(c)>8: c=_nd_.gaussian_filter1d(c,3,axis=0,mode='nearest')
    c[0],c[-1]=a,b;l=LineString([tuple(v) for v in c]).simplify(.9);l=l if len(l.coords)>=5 else LineString([l.interpolate(i/6,normalized=True) for i in range(7)]);g=l.buffer(w/2,cap_style=2)
    if any(_BG[i].intersection(g).area>.5 for i in _BT.query(g,predicate='intersects')): return None
    return l
_TP={c:next(r for r in RD if r['c']==c and not r.get('br') and not r.get('tn')) for c in('path','trail','track','lane')}
def way(c,l,n=None): r={**_TP[c],'l':l,'n':n,'br':[],'tn':[],'bt':[],'ov':[]};[r.pop(k,None) for k in('_x','pr','st','oa','bus','trk')];RD.append(r);return r
print('t1',round(__import__('time').time()%10000,1),flush=True)
# ---- 1. nothing on the sea without a bridge: town roads get a sea wall, foot ways go round on land
_ok=[a['g'] for a in AR if a['k'] in('pier','quay','mole','deck','boardwalk','dam','riprap','yard','gravelc','asphalt','slab')];_okt=STRtree(_ok)
def wet(r):
    l=r['l']
    if len(l.coords)<2 or SEA.contains(l): return None
    x=l.difference(_landin(l.buffer(30)).buffer(.5));
    for k in('br','tn'):
        for b in r.get(k) or []: x=x.difference(b.buffer(4))
    q=[_ok[i] for i in _okt.query(x,predicate='intersects')] if not x.is_empty else []
    if q: x=x.difference(unary_union(q))
    return x if x.length>1.5 else None
QUAY=[]
for r in list(RD):
    if r['c'] in('ghost','hw','ramp'): continue
    x=wet(r)
    if x is None: continue
    _tn['way over the sea']+=1
    if r['c'] in('main','street') : QUAY+=[u.buffer(r['w']/2+5.5) for u in getattr(x,'geoms',[x])];_tn['sea wall under the street']+=1;continue
    l=r['l'];S=[l.project(Point(c)) for u in getattr(x,'geoms',[x]) for c in u.coords];s0,s1=max(0,min(S)-9),min(l.length,max(S)+9);a,b=l.interpolate(s0),l.interpolate(s1);u=route((a.x,a.y),(b.x,b.y),r['w'],m=max(80,x.length*.8)) if s0>1 and s1<l.length-1 else None;A=substring(l,0,s0) if s0>4 else None;Z=substring(l,s1,l.length) if s1<l.length-4 else None
    print('over the sea',r['c'],r.get('n'),[round(v) for v in x.centroid.coords[0]],round(x.length),'round by land' if u is not None else 'cut')
    if u is not None and u.length<x.length*6+120: r['l']=LineString(list(A.coords)[:-1]+list(u.coords)+list(Z.coords)[1:]);_tn['goes round on land']+=1;continue
    _tn['sea part taken out']+=1;K_=[g for g in(A,Z) if g is not None and g.length>25]
    if not K_: r['c']='ghost';continue
    r['l']=K_[0]
    for g in K_[1:]: way(r['c'],g,r.get('n'))
for b in BL:                                             # a warehouse with its feet in the water stands on the quay
    if b['k']!='funaya' and not SEA.contains(b['g']) and b['g'].intersection(_landin(b['g'].buffer(5))).area<.97*b['g'].area and not any(_ok[i].contains(b['g'].centroid) for i in _okt.query(b['g'],predicate='intersects')) and SEA.distance(b['g'])<3:
        QUAY.append(b['g'].buffer(5 if b['g'].area>60 else 2.5,join_style=2));_tn['house at the water gets a quay']+=1
if QUAY:
    q=unary_union(QUAY).buffer(9).buffer(-9)
    for u in poly(q):
        u=unary_union([u]+[r['l'].intersection(u.buffer(26)).buffer(r['w']/2+3.4) for r in RD if r['c'] in('main','street','lane') and r['l'].distance(u)<14]).buffer(3).buffer(-3)   # the street beside it stands on the same quay
        d=u.buffer(1).difference(_landin(u.buffer(34)));d=[v for v in poly(d) if v.area>6]
        if d: AR.append(dict(k='quay',us=1,g=unary_union(d).buffer(.4).simplify(.3)));_tn['quay']+=1
for l in list(LN):
    if l['k'] in('narrow','hv') :
        x=l['l'].difference(unary_union([_landin(l['l'].buffer(30)).buffer(1)]+[_ok[i] for i in _okt.query(l['l'],predicate='intersects')]));x=[u for u in getattr(x,'geoms',[x]) if u.length>(180 if l['k']=='hv' else 20)]
        if not x: continue
        LN.remove(l);k_=l['l'].difference(unary_union(x).buffer(.5))
        LN+=[{**l,'l':u} for u in getattr(k_,'geoms',[k_]) if u.geom_type=='LineString' and u.length>(30 if l['k']=='hv' else 60)]
        if l['k']=='hv': LN+=[{**l,'k':'seacable','l':u} for u in x]
        _tn['line over the sea: '+l['k']]+=len(x)
# ---- a small solar yard for the tropics: until now nothing made electricity there
if not any(p['n']=='椰风太阳能场' for p in W['pois']):
    _all=STRtree([a['g'] for a in AR if a['k'] not in('green','urban','longgrass','glade')]+_BG+[r['l'].buffer(r['w']/2+1) for r in RD if r['c']!='ghost']+_BW);_cr=[r['l'] for r in RD if r['c'] in('main','street','rural','lane') and 4800<r['l'].centroid.x<9300 and r['l'].centroid.y>14000];_ct=STRtree(_cr);best=None
    for x in range(5000,9200,30):
        for y in range(14100,15800,30):
            c=Point(x,y);d=c.distance(_cr[int(_ct.nearest(c))])
            if not 45<d<230 or best and d>=best[0]: continue
            q=_cr[int(_ct.nearest(c))];z=q.interpolate(q.project(c));a=math.atan2(z.y-y,z.x-x)-math.pi/2;g=affinity.translate(affinity.rotate(box(-34,-24,34,24),a,origin=(0,0),use_radians=True),x,y)
            if len(_all.query(g.buffer(4),predicate='intersects')) or not SEA.buffer(0).contains(g.buffer(18)) : continue
            best=(d,x,y,a,g,(z.x,z.y))
    if best:
        d,x,y,a,g,z=best;f=lambda u,v:(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a));AR.append(dict(k='solarfield',g=g))
        for j in range(5):
            for i in range(3):
                if (i,j)!=(2,4): PT.append(('solarrow',*f(-20.5+i*18,-18+j*7.4),a,1))
        for u,v,w,h,rf,co,use,nm in((22,15,11,8,'hip','#c9a45c','白天存电，晚上慢慢放。墙是珊瑚石砌的，里面不热','椰风太阳能场'),): b_=affinity.translate(affinity.rotate(box(-w/2,-h/2,w/2,h/2),a,origin=(0,0),use_radians=True),*f(u,v));BL.append({**next(b for b in BL if b['k']=='shed'),'parts':[(*f(u,v),w,h,a,rf,co)],'k':'shed','n':nm,'use':use,'a':None,'h':1,'g':b_,'door':None,'who':None})
        PT+=[('transformer',*f(12,15),a,1),('transformer',*f(12,10.6),a,1),('bench',*f(30,8.6),a+1.57,1)];ln=LineString([f(3.2,24),f(34,24),f(34,-24),f(-34,-24),f(-34,24),f(-3.2,24)]);LN.append(dict(k='fence',l=ln));PT+=[('woodpost',*f(s_*3.2,24),a,1.15) for s_ in(-1,1)]
        u=route(f(0,25),z,4,m=50);r_=way('lane',u if u is not None else LineString([f(0,25),z]));r_['w']=4;W['pois'].append(dict(i='sun',n='椰风太阳能场',x=x,y=y,d='全岛的灯都从这里来。椰子会掉下来砸板子，所以旁边一棵椰子树都没有。',lv=1,set=1));json.dump(dict(名='椰风太阳能场',x=round(f(12,24)[0]),y=round(f(12,24)[1]),类='太阳能场',供=['热带岛屿'],白天万瓦=9),open('/tmp/h/solar_tropic.json','w'),ensure_ascii=False);print('solar yard',x,y,round(d))
print('t2',round(__import__('time').time()%10000,1),flush=True)
# ---- 2. every way hangs on the net
def nets():
    V=[r for r in RD if r['c']!='ghost' and r['l'].length>.5];g=[r['l'] for r in V]+[a['g'] for a in AR if a['k'] in SOLID];n=len(V);T=STRtree(g);P=list(range(len(g)))
    def f(i):
        while P[i]!=i: P[i]=P[P[i]];i=P[i]
        return i
    for i,r in enumerate(V):
        for e in(0,-1):
            p=Point(r['l'].coords[e])
            for j in T.query(p,predicate='dwithin',distance=2.7 if True else 0):
                if j!=i: P[f(i)]=f(int(j))
    for i in range(n,len(g)):
        for j in T.query(g[i],predicate='dwithin',distance=1.2):
            if j>=n and j!=i: P[f(i)]=f(int(j))
    for i in range(n):
        for j in T.query(g[i],predicate='intersects'):
            if j<n and j>i: P[f(i)]=f(int(j))
    C=collections.defaultdict(list);[C[f(i)].append(i) for i in range(n)];return V,C,f
V,C,_f=nets();NET=set();PIER=STRtree([a['g'] for a in AR if a['k'] in('pier','quay')])
for k,v in C.items():
    if sum(V[i]['l'].length for i in v if V[i]['c'] in CAR)>500 or sum(V[i]['l'].length for i in v)>1800: NET.add(k)
HANG=[]
for k,v in C.items():
    if k in NET or any(len(PIER.query(V[i]['l'],predicate='dwithin',distance=6)) for i in v): continue
    HANG.append(v)
_tn['groups of ways that hung on nothing']=len(HANG);NL=[r['l'] for k in NET for r in(V[i] for i in C[k]) if r['c'] not in('hw','ramp','steps')];NT_=STRtree(NL)
_bad0=[[round(v_) for v_ in V[v[0]]['l'].coords[0]] for v in HANG]
for v in HANG:
    best=None
    for i in v:
        l=V[i]['l']
        for e in(0,-1,None):
            p=Point(l.coords[e]) if e is not None else l.interpolate(.5,normalized=True)
            if e is None and best: continue
            for j in NT_.query(p.buffer(240),predicate='intersects'):
                q=NL[j].interpolate(NL[j].project(p));d=p.distance(q)
                if best is None or d<best[0]: best=(d,p,q,V[i])
    if best and best[0]<240:
        d,p,q,r=best;c='track' if r['c'] in('track','lane','rural') else r['c'] if r['c'] in('trail','path') else 'path';l=route((p.x,p.y),(q.x,q.y),r['w'],m=60) if d>1 else None
        if l is not None and l.length<d*3+40: way(c,l);_tn['joined to the net']+=1;continue
    L=sum(V[i]['l'].length for i in v);g=unary_union([V[i]['l'] for i in v])
    if L<140 and not len(_BT.query(g,predicate='dwithin',distance=14)):
        for i in v: V[i]['c']='ghost'
        n0=len(PT);PT[:]=[p for p in PT if p[0]!='bench' or g.distance(Point(p[1],p[2]))>12];_tn['stray way gone, its benches too']+=1;continue
    _tn['still alone (islet or behind water)']+=1;print('alone',V[v[0]]['c'],V[v[0]].get('n'),round(L),[round(z) for z in g.centroid.coords[0]],best and round(best[0]))
print('t3',round(__import__('time').time()%10000,1),flush=True)
# ---- 3. every way leads somewhere
V=[r for r in RD if r['c']!='ghost' and r['l'].length>.5];T=STRtree([r['l'] for r in V]);_so=[a['g'] for a in AR if a['k'] in SOLID or a['k'] in('park','green','water','glade','lawn','cloud','ice','piste')];_sot=STRtree(_so);_po=STRtree([Point(p['x'],p['y']) for p in W['pois']])
_dp=[Point(p[1],p[2]) for p in PT if p[0] in('bench','board','signpost','stele','telescope','menhir','tent','umbrella','table','tableset','bell','well','boat','rowboat','column','toro','torii','lantern','swing','mast','radar','feeder','logs','stone','fire','lift','picnic','statue','hive','beacon')];_dt=STRtree(_dp);_trt=STRtree([Point(p[1],p[2]) for p in PT if p[0] in TREES]);SPOTS=[];FSP=[]
for r in list(V):
    if r['c'] not in('path','trail','steps','track') or math.dist(r['l'].coords[0],r['l'].coords[-1])<5: continue
    for e in(0,-1):
        p=Point(r['l'].coords[e])
        if any(V[j] is not r for j in T.query(p,predicate='dwithin',distance=2.7)) or len(_sot.query(p,predicate='dwithin',distance=3)) or len(_BT.query(p,predicate='dwithin',distance=12)) or len(_po.query(p,predicate='dwithin',distance=32)) or len(_dt.query(p,predicate='dwithin',distance=13)): continue
        if len(_FAT.query(p,predicate='dwithin',distance=6 if r['c']=='track' else 3)): continue
        _tn['end without a goal']+=1;q0=r['l'].interpolate(min(20,r['l'].length*.5) if e==0 else r['l'].length-min(20,r['l'].length*.5));done=0
        for d,j in sorted((V[j]['l'].distance(p),j) for j in T.query(p,predicate='dwithin',distance=110) if V[j] is not r and V[j]['c'] not in('hw','ramp','steps')):
            q=V[j]['l'].interpolate(V[j]['l'].project(p));cs=((q.x-p.x)*(p.x-q0.x)+(q.y-p.y)*(p.y-q0.y))/max(.1,d*p.distance(q0))
            if cs<-.2: continue
            l=route((p.x,p.y),(q.x,q.y),r['w'],m=40)
            if l is not None and l.length<d*1.8+15: way('path' if r['c']=='steps' else r['c'],l);_tn['goes on to the next way']+=1;done=1;break
        if done: continue
        t=math.atan2(p.y-q0.y,p.x-q0.x);n_=_tr.randint(7,9);R=_tr.uniform(3.2,4.6);c=(p.x+math.cos(t)*R*.6,p.y+math.sin(t)*R*.6);_f1,_f2=_tr.uniform(0,6),_tr.uniform(0,6);g=Polygon([(c[0]+math.cos(a_)*R*1.12*(1+.09*math.sin(2*a_+_f1)+.05*math.sin(3*a_+_f2)),c[1]+math.sin(a_)*R*1.12*(1+.09*math.sin(2*a_+_f1)+.05*math.sin(3*a_+_f2))) for a_ in [i*2*math.pi/36 for i in range(36)]])
        if len(_BWT.query(g,predicate='intersects')) or not SEA.contains(g): _tn['end left as it is']+=1;continue
        sea_=SEA.boundary.distance(p)<70 if len(_lt.query(p.buffer(120)))<4 or 1 else 0;tr_=sum(1 for i in _trt.query(p,predicate='dwithin',distance=16));fd=len(_FAT.query(p,predicate='dwithin',distance=22));K_=('sea1','sea2','sea3') if sea_ else ('wood1','wood2','wood3') if tr_>4 else ('field1','field2') if fd else ('open1','open2','open3');v_=K_[(int(p.x)*7+int(p.y)*3)%len(K_)]
        Q_=lambda f,s_:(c[0]+math.cos(t)*f*R+math.sin(t)*s_*R,c[1]+math.sin(t)*f*R-math.cos(t)*s_*R);add=lambda k,f,s_,a_=0,z=1:PT.append((k,*Q_(f,s_),t+a_,z))
        if v_[:3]!='woo' and v_!='open2': AR.append(dict(k={'sea2':'boardwalk','field1':'sandlot','open3':'court'}.get(v_,'gravel'),g=g))
        dict(sea1=lambda:(add('bench',.5,-.25,1.57),add('telescope',.75,.5,0)),sea2=lambda:(add('bench',.1,-.5,1.57),add('bench',.1,.5,1.57),add('rope' if 0 else 'signpost',-.7,.8)),sea3=lambda:(add('hull',.2,-.6,.7,.7),add('bench',.6,.4,1.57),add('shellheap',-.3,.7,0,.6)),
            wood1=lambda:(add('logs',.4,-.6,.5,.8),add('stump',-.1,.5),add('stump',.5,.4)),wood2=lambda:(add('bench',.5,0,1.57),add('hive',.2,1.1),add('board',-.6,-.9,1.57,.9)),wood3=lambda:(add('mushlog',.3,-.7,.3,.8),add('stone',.6,.5),add('bench',-.1,.7,.4)),
            field1=lambda:(add('bench',.5,.2,1.57),add('trough',.1,-.8,0,.7),add('hay',-.5,.9)),field2=lambda:(add('barrow',.3,-.6,.6,.8),add('bench',.5,.5,1.57)),
            open1=lambda:(add('menhir',.5,0,0,.8),add('bench',-.2,.7,.3)),open2=lambda:(add('rocks',.7,0,0,.9),add('signpost',-.3,-.8)),open3=lambda:(add('table',.2,0,.2),add('bench',.2,.55,1.57),add('bench',.2,-.55,1.57)))[v_]();SPOTS.append((round(c[0]),round(c[1]),v_));_tn['a place to rest at the end']+=1
print('t4',round(__import__('time').time()%10000,1),flush=True)
# ---- 4. foot ways: off the walls, round bends, square mouths
SO=[r for r in RD if r['c'] in('path','trail','track','alley','ped')];_w=0
def soften(c,k=2):
    for _ in range(k):
        o=[c[0]]
        for a,b in zip(c,c[1:]):
            d=math.dist(a,b);f=min(.25,6/max(d,.1));o+=[(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f),(b[0]-(b[0]-a[0])*f,b[1]-(b[1]-a[1])*f)]
        c=o+[c[-1]]
    return c
for r in SO:
    l=r['l'];w=r['w'];near=[_BG[i] for i in _BT.query(l,predicate='dwithin',distance=w/2+1.3)]
    if near and l.length>8:
        n=max(4,int(l.length/2.5));P=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);Q=P.copy()
        for _ in range(8):
            mv=0
            for i in range(1,n):
                p=Point(Q[i]);push=np.zeros(2)
                for g in near:
                    d=g.distance(p)
                    if d<w/2+1.3:
                        z=g.exterior.interpolate(g.exterior.project(p)) if g.geom_type=='Polygon' else g.centroid;v=np.array([p.x-z.x,p.y-z.y])*(-1 if d==0 else 1);m_=np.hypot(*v)
                        if m_>1e-3: push+=v/m_*(w/2+1.3-d)
                if np.hypot(*push)>.05: Q[i]+=push*.7;mv=1
            Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
            if not mv: break
        u=LineString(Q).simplify(.25);A=lambda q:sum(g.distance(q)<w/2+.8 for g in near)
        if A(u)<A(l) and abs(u.length-l.length)<.25*l.length+4: r['l']=u;_tn['moved off the wall']+=1
    c=list(r['l'].coords)
    if r['c'] in('path','trail','track') and 2<len(c)<14 and not r.get('br'):
        t=[abs(math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi)) for a,b,d in zip(c,c[1:],c[2:])]
        if max(t)>.25: r['l']=LineString(soften(c));_tn['bends made round']+=1
T=STRtree([r['l'] for r in RD])
for r in SO:                                             # a way that slides into another at a flat angle turns in squarely
    if r['c'] not in('path','trail','track') or r.get('br'): continue
    for e in(0,-1):
        l=r['l']
        if l.length<34: continue
        p=Point(l.coords[e]);J=[RD[j] for j in T.query(p,predicate='dwithin',distance=2.6) if RD[j] is not r and RD[j]['c']!='ghost']
        if len(J)!=1: continue
        o=J[0]['l'];s=o.project(p)
        if s<4 or s>o.length-4: continue
        a=dirat(o,s);S_=lambda d:l.interpolate(d if e==0 else l.length-d);q=S_(12);v=(q.x-p.x,q.y-p.y);m_=math.hypot(*v);cs=(v[0]*math.cos(a)+v[1]*math.sin(a))/m_
        if abs(cs)<.72: continue
        b=S_(18);sb=o.project(b);z=o.interpolate(min(o.length-1,max(1,sb-(4 if cs>0 else -4))));ln=LineString([b,z])
        if len(_BT.query(ln.buffer(r['w']/2+.5),predicate='intersects')) or len(_BWT.query(ln.buffer(r['w']/2),predicate='intersects')) or z.distance(b)<5: continue
        a2=dirat(o,o.project(z));sd=1 if math.cos(a2)*(b.y-z.y)-math.sin(a2)*(b.x-z.x)>0 else -1;k_=(z.x-math.sin(a2)*sd*min(8,b.distance(z)*.6),z.y+math.cos(a2)*sd*min(8,b.distance(z)*.6));cv=[((1-t)**2*b.x+2*t*(1-t)*k_[0]+t*t*z.x,(1-t)**2*b.y+2*t*(1-t)*k_[1]+t*t*z.y) for t in np.linspace(0,1,7)]
        rest=substring(l,18,l.length) if e==0 else substring(l,0,l.length-18);c=list(rest.coords);r['l']=LineString(cv[::-1]+c[1:] if e==0 else c[:-1]+cv);_tn['turns in squarely']+=1
RD[:]=[r for r in RD if r['c']!='ghost' or r.get('n')]
print('t5',round(__import__('time').time()%10000,1),flush=True)
# ---- 5. fences as a person builds them
RT0=STRtree([r['l'] for r in RD]);_AI=[i for i,a in enumerate(AR) if a['k'] in('pasture','run','graze','sandlot','meadow','lawn','turf','turfgrass','yard','longgrass','grass_p','hayfield','gravelc')];_AT=STRtree([AR[i]['g'] for i in _AI]);_o=[];NF=[]
for l in LN:
    c=list(l['l'].coords)
    if l['k'] not in('fence','rope','wall2') or len(c)<7 or l['l'].length<34: _o.append(l);continue
    t=[math.remainder(math.atan2(d[1]-b[1],d[0]-b[0])-math.atan2(b[1]-a[1],b[0]-a[0]),2*math.pi) for a,b,d in zip(c,c[1:],c[2:])];tot,ab=abs(sum(t)),sum(map(abs,t));gap=math.dist(c[0],c[-1]);Q=Polygon(c) if len(c)>3 else None
    if tot<3.4 or max(map(abs,t))>(3 if l['k']=='wall2' else 1.45) or gap>.4*l['l'].length or Q is None: _o.append(l);continue
    H=Q.convex_hull;tol=2.;z=H
    while len(z.exterior.coords)>7+(int(H.area)%2) and tol<12: z=H.simplify(tol);tol+=.6
    z=z.buffer(.6,join_style=2);z=z.buffer(-.2,join_style=2)
    x=[AR[_AI[i]] for i in _AT.query(z,predicate='intersects') if AR[_AI[i]]['g'].intersection(z).area>.45*max(z.area,AR[_AI[i]]['g'].area)]
    if l['k']=='wall2' and not x: _o.append(l);continue
    hs_=[_BG[i] for i in _BT.query(z.exterior,predicate='intersects')]
    for g in hs_:                                         # the barn stands in the line of the fence, one wall flush with it
        if g.intersection(z).area<.5*g.area: z=max(poly(z.difference(g.buffer(.1,join_style=2))) or [z],key=lambda u:u.area)
    R_=z.exterior;rd=[RD[i] for i in RT0.query(z,predicate='dwithin',distance=70) if RD[i]['c'] not in('hw','ramp','ghost')];cross=[r for r in rd if r['l'].crosses(R_)]
    if cross: gates=[(p,r['w']+1) for r in cross for p in getattr(r['l'].intersection(R_),'geoms',[r['l'].intersection(R_)]) if p.geom_type=='Point']
    else:
        rd=sorted(rd,key=lambda r:r['l'].distance(R_))[:3];hp=min((_BG[i] for i in _BT.query(z,predicate='dwithin',distance=30)),key=lambda g:g.distance(R_),default=None)
        if rd: p=shapely.shortest_line(R_,rd[0]['l']);p=Point(p.coords[0]);tgt=rd[0]['l']
        elif hp is not None: p=Point(shapely.shortest_line(R_,hp).coords[0]);tgt=hp
        else: p=R_.interpolate(.1,normalized=True);tgt=None
        E_=list(R_.coords);sg=min((LineString(s_) for s_ in zip(E_,E_[1:]) if math.dist(*s_)>7),key=lambda s_:s_.distance(p),default=None)
        if sg is not None: p=sg.interpolate(min(sg.length-3.4,max(3.4,sg.project(p))))
        gates=[(p,4.2)]
        if rd:
            q=tgt.interpolate(tgt.project(p));u=route((p.x,p.y),(q.x,q.y),3,m=30) if 5<p.distance(q)<70 else None
            if u is not None and u.length<p.distance(q)*1.6+8: NF.append(u);_tn['path to the gate']+=1
    ln=LineString(R_.coords);cut=[g.buffer(.15) for g in hs_]+[p.buffer(w_/2) for p,w_ in gates];ln=ln.difference(unary_union(cut));ln=ln if ln.geom_type!='MultiLineString' else shapely.line_merge(ln)
    for p,w_ in gates:
        s=R_.project(p);a=dirat(LineString(R_.coords),s)
        for d in(-1,1): PT.append(('stake_b' if l['k']=='rope' else 'woodpost',p.x+math.cos(a)*d*w_/2,p.y+math.sin(a)*d*w_/2,a,1.15))
    _o+=[{**l,'l':u} for u in getattr(ln,'geoms',[ln]) if u.geom_type=='LineString' and u.length>1.2]
    for a in x: a['g']=z.buffer(-.12)
    n0=len(PT);R2=LineString(R_.coords).buffer(1.9);shapely.prepare(R2);PT[:]=[p for p in PT if p[0] not in TREES or not R2.contains(Point(p[1],p[2]))];_tn['tree in the fence gone']+=n0-len(PT);_tn['fence built straight, with a gate']+=1;FSP.append((round(z.centroid.x),round(z.centroid.y)))
    if x: _tn['grass now ends at its fence']+=1
LN[:]=_o
for u in NF: way('path',u)
W['tidy']=dict(hung=_bad0,spots=SPOTS,fences=FSP);print('TIDY',dict(_tn))
