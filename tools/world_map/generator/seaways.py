# ferries and cargo ships: from berth to berth, clear of land, piers, shoals and the wind farm; the wind farm stands on real foundations. exec'd in joints.py after tidy.py
from skimage.graph import MCP_Geometric as _MCP
G_=20;_NX,_NY=1401,881;_SX,_SY=np.meshgrid((np.arange(_NX)+.5)*G_,(np.arange(_NY)+.5)*G_);_land=np.zeros(_SX.shape,bool)
for p in LANDP:
    x0,y0,x1,y1=p.bounds;i0,i1,j0,j1=max(0,int(x0/G_)-1),int(x1/G_)+2,max(0,int(y0/G_)-1),int(y1/G_)+2;shapely.prepare(p);_land[j0:j1,i0:i1]|=shapely.contains_xy(p,_SX[j0:j1,i0:i1],_SY[j0:j1,i0:i1])
_sd=_nd_.distance_transform_edt(~_land)*G_
SHWAY=__import__('ast').literal_eval([l for l in open('/tmp/h/vert.py') if l.startswith('SHIPWAY')][0].split('=',1)[1].split('#')[0].strip())
def _mark(g,v,A):
    x0,y0,x1,y1=g.bounds;i0,i1,j0,j1=max(0,int(x0/G_)-1),int(x1/G_)+2,max(0,int(y0/G_)-1),int(y1/G_)+2;shapely.prepare(g);h=shapely.contains_xy(g,_SX[j0:j1,i0:i1],_SY[j0:j1,i0:i1]);A[j0:j1,i0:i1][h]=np.maximum(A[j0:j1,i0:i1][h],v)
OBS=[a['g'].buffer(9) for a in AR if a['k'] in('pier','quay','mole','deck','boardwalk','riprap','dam','slab') and not SEA.contains(a['g'])]+[a['g'].buffer(6) for a in AR if a['k'] in('shoal','reef','sandbar')]
_tw=[Point(p[1],p[2]) for p in PT if p[0]=='turbine'];FARM=unary_union(_tw).convex_hull.buffer(150) if _tw else Polygon();OBS.append(FARM)
_old={(l['k'],l.get('n')):l['l'] for l in LN if l['k'] in('ferry','cargo')};BRG=[]
for r in W['rails']+[r for r in RD if r['c']=='hw']:
    x=r['l'].difference(_landin(r['l'].buffer(30)).buffer(3));BRG+=[u for u in getattr(x,'geoms',[x]) if u.length>40]
_ob=np.zeros(_land.shape);[_mark(g,1,_ob) for g in OBS if not g.is_empty]
def grid(kind):
    m=34 if kind=='cargo' else 20;C=1+np.clip((150 if kind=='cargo' else 90)-_sd,0,150)/(12 if kind=='cargo' else 14);C[_sd<m]=3000;C[_ob>0]=3000;D=np.zeros(C.shape)
    for u in BRG:
        g=u.buffer(16);opens=[Point(s[:2]) for s in SHWAY]
        if kind=='ferry': opens+=[p for l in _old.values() for p in getattr(l.intersection(u),'geoms',[l.intersection(u)]) if p.geom_type=='Point']
        op=[u.interpolate(u.project(p)).buffer(70) for p in opens if u.distance(p)<400];_mark(g.difference(unary_union(op)) if op else g,1,D)
    C[D>0]=3000;return C
CG={k:grid(k) for k in('cargo','ferry')};HARD=STRtree(OBS);_pc=[a['g'] for a in AR if a['k'] in('pier','quay')];_pct=STRtree(_pc)
def free(s,m,ends):
    s=s.difference(unary_union([Point(e).buffer(75) for e in ends]))
    if s.is_empty: return True
    if len(_lt.query(s,predicate='dwithin',distance=m)) or len(HARD.query(s,predicate='intersects')): return False
    return True
_ends={}
for (k,n),l in _old.items():
    a,b=l.coords[0],l.coords[-1]
    if k=='cargo':
        f=lambda c:(6724.,11693.) if math.dist(c,(6393,11700))<5 else c
        a,b=f(a),f(b)
    g=lambda c:min(((math.dist(c,z[1:3]),z[1:3]) for z in W.get('berths',[]) if z[0]==k),default=(1e9,c))
    a,b=[q[1] if q[0]<170 else c for c,q in((a,g(a)),(b,g(b)))]
    _ends[k,n]=(a,b)
def berth(p):                                            # the ship lies along the outer side of the pier or quay, a boat's breadth away
    q=_pct.query_nearest(Point(p),max_distance=220)
    return p if not len(q) else p
SEAWAY=[];_used={'cargo':[],'ferry':[]};_acc=[]
def lane(k,a,b):
    C=CG[k].copy()
    for u in _used[k]: C[tuple(np.array(u).T)]*=.62        # ships follow the same fairway
    f=lambda p:(min(_NY-1,int(p[1]/G_)),min(_NX-1,int(p[0]/G_)))
    for e in(a,b):
        j,i=f(e);w=C[max(0,j-4):j+5,max(0,i-4):i+5];w[w>=3000]=np.where(_land[max(0,j-4):j+5,max(0,i-4):i+5][w>=3000],900,60)
    m=_MCP(C,fully_connected=True);m.find_costs([f(a)],[f(b)]);P=m.traceback(f(b));_used[k].append(P);c=[a]+[((i+.5)*G_,(j+.5)*G_) for j,i in P[2:-2]]+[b];M=26 if k=='cargo' else 13
    o=[c[0]];i=0                                         # pull the string tight
    while i<len(c)-1:
        j=len(c)-1;st=max(1,(j-i)//2);best=i+1
        for j in range(min(len(c)-1,i+220),i,-1 if len(c)<60 else -6):
            if free(LineString([c[i],c[j]]),M,(a,b)) and not any(LineString([c[i],c[j]]).intersects(z) for z in _brz[k]): best=j;break
        o.append(c[best]);i=best
    p=[np.array(q,float) for q in o];q=[tuple(p[0])]
    for u,v,w in zip(p,p[1:],p[2:]):                     # wide turns, as a ship makes them
        r=min(240 if k=='cargo' else 130,np.hypot(*(v-u))*.48,np.hypot(*(w-v))*.48)
        while r>8:
            A,B=v+(u-v)/np.hypot(*(u-v))*r,v+(w-v)/np.hypot(*(w-v))*r;cv=[tuple((1-t)**2*A+2*t*(1-t)*v+t*t*B) for t in np.linspace(0,1,9)]
            if free(LineString(cv),M*.75,(a,b)): break
            r*=.6
        q+=cv if r>8 else [tuple(v)]
    q.append(tuple(p[-1]));return LineString(q)
_brz={k:[u.buffer(12).difference(unary_union([u.interpolate(u.project(Point(s[:2]))).buffer(80) for s in SHWAY if u.distance(Point(s[:2]))<400]+([p.buffer(80) for l in _old.values() for p in getattr(l.intersection(u),'geoms',[l.intersection(u)]) if p.geom_type=='Point'] if k=='ferry' else [])+[Point(0,0)])) for u in BRG] for k in('cargo','ferry')}
_ci={r['名字']:r for r in json.load(open('/tmp/h/cargo.json'))['航线']}
def hit(l,k):
    s=l.difference(unary_union([Point(l.coords[0]).buffer(75),Point(l.coords[-1]).buffer(75)]));return round(s.intersection(_landin(s.buffer(5))).length)+round(sum(s.intersection(OBS[i]).length for i in HARD.query(s,predicate='intersects')))
_b=sum(hit(l,k) for (k,n),l in _old.items());_bn=sum(hit(l,k)>0 for (k,n),l in _old.items())
LN[:]=[l for l in LN if l['k'] not in('ferry','cargo')];_new=0
for (k,n),(a,b) in sorted(_ends.items(),key=lambda t:-_old[t[0]].length):
    l=lane(k,a,b)
    for ok_,o in _acc:                                   # where two ships use the same fairway they run on one line
        if ok_!=k: continue
        n_=max(8,int(l.length/14));c=[]
        for i in range(n_+1):
            p=l.interpolate(i/n_,normalized=True);q=o.interpolate(o.project(p));d=p.distance(q);f=max(0,min(1,(130-d)/70));f=f*f*(3-2*f);e=min(p.distance(Point(l.coords[0])),p.distance(Point(l.coords[-1])));f*=min(1,e/90) if d>30 else 1;f=0 if i in(0,n_) else f;c.append((p.x+(q.x-p.x)*f,p.y+(q.y-p.y)*f))
        u=LineString(c).simplify(.6)
        if u.length<l.length*1.04 and hit(u,k)<=hit(l,k): l=u
    h=hit(l,k);_new+=h;SEAWAY.append(dict(k=k,n=n,l=l))
    if h: print('seaway still touches',k,n,h)
    d=l
    for o in _acc:
        if o[0]==k: d=d.difference(o[1].buffer(4))
    def _touch(u):                                       # a route that joins another one runs right up to it
        c=list(u.coords)
        for e in(0,-1):
            p=Point(c[e]);z=[o[1] for o in _acc if o[0]==k and o[1].distance(p)<6]
            if z and p.distance(Point(l.coords[0]))>1 and p.distance(Point(l.coords[-1]))>1: o=min(z,key=lambda g:g.distance(p));q=o.interpolate(o.project(p));c=[(q.x,q.y)]+c if e==0 else c+[(q.x,q.y)]
        return LineString(c)
    LN+=[dict(k=k,l=_touch(u),n=n) for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>40];_acc.append((k,l))
    if n in _ci: r=_ci[n];r['公里']=round(l.length/1000,1);r['线']=[[round(x),round(y)] for x,y in l.simplify(3).coords];r['穿过']=[s[4] for s in SHWAY if l.distance(Point(s[:2]))<130]
    if n in _ci and '海边' in(_ci[n]['从'],_ci[n]['到']): r['说明2']='停在海边小镇防波堤里的小货码头。'
json.dump({'说明':'货轮只走货运航线。大船的水面以上高度是 24 米，海上铁路桥在三处留了 28 米净空，只能从那里穿过。','航线':list(_ci.values())},open('/tmp/h/cargo2.json','w'),ensure_ascii=False,indent=1)
print('SEAWAYS lines',len(SEAWAY),'on land, piers, shoals or wind farm: before',_bn,'lines',_b,'m, now',_new,'m; drawn pieces',sum(l['k'] in('ferry','cargo') for l in LN))
# ships under way move onto the new lines
_sk={'cargoship','reefer','bulker','coaster','barge','logbarge','lighter'};_kp=[]
for p in PT:
    if p[0] in _sk and any(k=='cargo' and l.distance(Point(p[1],p[2]))<12 and min(math.dist(p[1:3],l.coords[0]),math.dist(p[1:3],l.coords[-1]))>300 for (k,n),l in _old.items()): continue
    _kp.append(p)
PT[:]=_kp
for s in SEAWAY:
    if s['n'] not in _ci: continue
    for f in((.36,.74) if s['l'].length>7000 else (.52,)): p,q=s['l'].interpolate(f,normalized=True),s['l'].interpolate(f+.004,normalized=True);PT.append((_ci[s['n']]['船'],p.x,p.y,math.atan2(q.y-p.y,q.x-p.x),1.))
W['seaways']=[dict(k=s['k'],n=s['n'],l=s['l'],t=[f"{_ci[s['n']]['从']} 到 {_ci[s['n']]['到']}，{_ci[s['n']]['班次']}",_ci[s['n']]['货物'],_ci[s['n']]['说明']] if s['n'] in _ci else []) for s in SEAWAY]
W['pois'].append(dict(i='crate',n='海边小货码头',x=6724.,y=11693.,d='防波堤里面最安静的一角。鱼罐头、麦子和压好的垃圾都在这里上下船。',lv=1,set=1))
# ---- the wind farm
import sys as _sys;_sys.path.insert(0,'/tmp/h');import wind as _wd
_wl,_wp,_ws,_wt=_wd.farm(W)
if _wt:
    LN[:]=[l for l in LN if not(l['k']=='seacable' and l['l'].distance(Point(_wt[0]))<900)];LN+=[dict(k='seacable',l=LineString(c)) for c in _wl]+[dict(k='seacable',l=LineString(_ws))]
    for x,y in _wt: PT.insert(0,('turbase',x,y,0,1))
    PT.append(('offplat',*_wp,.2,1));H_=FARM.buffer(-30).exterior;n=max(6,int(H_.length/330));PT+=[('buoy',*H_.interpolate(i/n,normalized=True).coords[0],0,1.3) for i in range(n)];x,y=_wt[6];PT+=[('tug',x+17,y+9,.5,1)]
    print('wind farm',len(_wt),'towers, least distance to land',round(min(SEA.distance(Point(p)) for p in _wt)),'m; to a sea route',round(min(s['l'].distance(FARM.buffer(-150)) for s in SEAWAY)))
