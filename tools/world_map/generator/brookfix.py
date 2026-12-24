# brooks and ditches run downhill and take the short way to the sea. A brook that climbs is led along the lowest ground (search with a price on every metre up), or ends in a pool at its lowest point; one that runs beside the shore goes straight into the sea. exec'd in joints.py before waterways.py -> brookfix.json
from scipy.sparse import csr_matrix as _csr
from scipy.sparse.csgraph import dijkstra as _djk
from scipy import ndimage as _n8
from PIL import Image as _Im8
_a8=np.asarray(_Im8.open('/tmp/h/site/height.png')).astype(np.float32);_H8=_n8.gaussian_filter((_a8[...,0]*256+_a8[...,1])/20.,.7);_h8=lambda x,y:float(_n8.map_coordinates(_H8,[[(y-3)/12],[(x-3)/12]],order=1,mode='nearest')[0])
_L8=C9['LAND'];_SB8=STRtree([LineString(c[i:i+21]) for g in poly(_L8) for r in [g.exterior,*g.interiors] for c in [list(r.coords)] for i in range(0,len(c)-1,20)]);_sd8=lambda p:float(_SB8.query_nearest(p,return_distance=True,all_matches=False)[1][0])
_wa8=[a for a in AR if a['k']=='water' and a['g'].geom_type=='Polygon'];_wt8=STRtree([a['g'] for a in _wa8]);_b8=[b['g'] for b in BL];_bt8=STRtree(_b8);_rv8=[u for g in C9['RIVS'] for u in poly(g)];_rvt8=STRtree(_rv8)
_yd8=[a['g'] for a in AR if a['k'] in('yard','court','court_d','plaza','plaza_d','parking','asphalt','schoolyard','cemetery','platform','garden','jgarden','quay','gravelc','sandlot','snowlot','playground')];_yt8=STRtree(_yd8);_rl8=[r['l'] for r in W['rails'] if not r.get('tn')];_rt8=STRtree(_rl8);_new8=[];_cn8=collections.Counter();_log8=[];_gone8=[]
def _prof(l): n=max(3,int(l.length/8));return np.array([_h8(*l.interpolate(i/n,normalized=True).coords[0]) for i in range(n+1)])
def _climb(z):                                           # how far the water must be lifted, at worst, on its way down
    return float((z-np.minimum.accumulate(z)).max())
def _way8(P,goal,R,keep=None):
    """lowest way from P; goal(x,y,z)->bool array for the cells where the water may end"""
    S=9.;n=int(R/S);xs=P[0]+np.arange(-n,n+1)*S;ys=P[1]+np.arange(-n,n+1)*S;X,Y=np.meshgrid(xs,ys);Z=_n8.map_coordinates(_H8,[(Y-3)/12,(X-3)/12],order=1,mode='nearest');pts=shapely.points(X.ravel(),Y.ravel());bad=np.zeros(X.size)
    bad[np.unique(_bt8.query(pts,predicate='dwithin',distance=7)[0])]=400;bad[np.unique(_yt8.query(pts,predicate='dwithin',distance=3)[0])]+=60;bad[np.unique(_rt8.query(pts,predicate='dwithin',distance=8)[0])]+=30
    G=goal(X,Y,Z)
    if not G.any(): return None
    m=2*n+1;idx=np.arange(m*m).reshape(m,m);A,B,V=[],[],[];z=Z.ravel()
    for dy,dx in((0,1),(1,0),(1,1),(1,-1)):
        a=idx[:m-dy,max(0,-dx):m-max(0,dx)].ravel();b=idx[dy:,max(0,dx):m+min(0,dx)].ravel();d=S*math.hypot(dx,dy);k=1+(bad[a]+bad[b])/2
        A+=[a,b];B+=[b,a];V+=[d*k+np.maximum(0,z[b]-z[a])*55,d*k+np.maximum(0,z[a]-z[b])*55]
    d,p=_djk(_csr((np.concatenate(V),(np.concatenate(A),np.concatenate(B))),shape=(m*m,m*m)),indices=idx[n,n],return_predecessors=True);g=np.where(G.ravel(),d,np.inf);j=int(g.argmin())
    if not np.isfinite(g[j]): return None
    o=[j]
    while p[o[-1]]>=0: o.append(int(p[o[-1]]))
    q=np.array([(X.ravel()[i],Y.ravel()[i]) for i in o[::-1]],float);q[0]=P
    if len(q)>6: s=_n8.gaussian_filter1d(q,1.4,axis=0,mode='nearest');s[0]=q[0];s[-1]=q[-1];q=s
    return LineString(q) if len(q)>1 else None
def _out8(q,d=13.):                                       # over the beach and some metres into the sea, straight away from the shore
    e=q.coords[-1];p=q.interpolate(max(0,q.length-14));t=math.atan2(e[1]-p.y,e[0]-p.x);best=max(((_sd8(Point(e[0]+d*math.cos(t+u),e[1]+d*math.sin(t+u))) if not _L8.contains(Point(e[0]+d*math.cos(t+u),e[1]+d*math.sin(t+u))) else -1)-abs(u)*1.5,t+u) for u in np.arange(-1.2,1.21,.2));return LineString(list(q.coords)+[(e[0]+d*math.cos(best[1]),e[1]+d*math.sin(best[1]))])
def _set8(l,new,pool=False,rest=None):
    old=l['l'];a=next((b for b in _new8+[_wa8[i] for i in _wt8.query(old,predicate='intersects')] if b['g'].intersection(old).length>old.length*.5 and b['g'].area<old.length*14),None);w=min(3.2,max(1.1,(a['g'].area/max(1,old.length))/2)) if a is not None else None
    _gone8.append(old.difference(unary_union([new,rest]).buffer(6) if rest is not None else new.buffer(6)));l['l']=new
    if rest is not None:                                  # behind the hill the water has a spring of its own
        l2=dict(l);l2['l']=rest;LN.append(l2);_Q8.append(l2)
        if a is not None:
            h=a['g'].intersection(rest.buffer(9,cap_style=2));h=max(poly(h),key=lambda u:u.area,default=None)
            if h is not None: AR.append({**{k_:v for k_,v in a.items()},'g':h});_wa8.append(AR[-1]);_new8.append(AR[-1])
        _cn8['second spring behind the hill']+=1
    if a is not None:
        n=max(4,int(new.length/6));k=int(new.length)%9;L_=[];R_=[]
        for i in range(n+1):
            s=new.length*i/n;p,q=new.interpolate(max(0,s-3)),new.interpolate(min(new.length,s+3));d=math.hypot(q.x-p.x,q.y-p.y) or 1;c=new.interpolate(s);h=w*(.55+.6*i/n)*(1+.16*math.sin(i*.9+k)+.1*math.sin(i*2.3));L_.append((c.x-(q.y-p.y)/d*h,c.y+(q.x-p.x)/d*h));R_.append((c.x+(q.y-p.y)/d*h,c.y-(q.x-p.x)/d*h))
        g=Polygon(L_+R_[::-1]).buffer(0)
        if pool: e=new.coords[-1];g=unary_union([g,Polygon([(e[0]+9*(1+.2*math.sin(2*t+k))*math.cos(t),e[1]+7*(1+.15*math.cos(3*t+k))*math.sin(t)) for t in np.arange(0,6.28,.25)]).buffer(0)])
        a['g']=max(poly(g),key=lambda u:u.area);a.pop('m',None)
        e=Point(new.coords[-1])
        if _sd8(e)<16 or not _L8.contains(e): p=new.interpolate(max(0,new.length-17));a['m']=(p.x,p.y,e.x,e.y)
_Q8=[l for l in LN if l['k'] in('brook','stream','canal','drain') and l['l'].length>30];_t8=0
while _Q8 and _t8<4000:
    l=_Q8.pop(0);_t8+=1;g=l['l'];z=_prof(g);up=_climb(z);dn=_climb(z[::-1])
    if dn<up-.5 and l['k']!='brook' or dn<up-4: g=LineString(list(g.coords)[::-1]);z=z[::-1];up=dn
    c0=g.centroid
    # beside the sea
    if l['k']=='brook':
        n=max(4,int(g.length/12));D=np.array([_sd8(g.interpolate(i/n,normalized=True)) if _L8.contains(g.interpolate(i/n,normalized=True)) else 0 for i in range(n+1)]);st=g.length/n;low=D<62;i=0;hit=None
        while i<=n:
            if low[i]:
                j=i
                while j+1<=n and low[j+1]: j+=1
                if (j-i)*st>165: hit=(i,j);break
                i=j
            i+=1
        if hit:
            i,j=hit;s=i*st;p=g.interpolate(s);best=None
            if s<120 and j<n-6:                          # the shore comes first: the source moves inland, only the last part stays
                pass
            q=_way8((p.x,p.y),lambda X,Y,Z:~shapely.contains_xy(_L8,X,Y),150)
            if q is not None:
                f=q.difference(_L8);cut=q.project(Point(shapely.get_coordinates(f)[0])) if not f.is_empty else q.length;q=_out8(substring(q,0,min(q.length,cut+.5)));head=list(substring(g,0,s).coords) if s>3 else [];new=LineString((head[:-1] if head else [])+list(q.coords))
                if new.length>45 and new.length<g.length+60: _set8(l,new);_cn8['goes straight into the sea']+=1;_log8.append(('sea',round(p.x),round(p.y),round(g.length),round(new.length)));continue
                if new.length<=45:                       # nothing worth keeping: the short brook goes
                    for a in [a for a in _wa8 if a['g'].intersection(g).length>g.length*.5 and a['g'].area<g.length*14]: a['k']='gone8'
                    _gone8.append(g);l['l']=LineString();_cn8['brook along the beach gone']+=1;_log8.append(('gone',round(p.x),round(p.y),round(g.length),0));continue
    if up<7: continue
    P,Q=g.coords[0],g.coords[-1];zq=float(z[-1]);R=min(1500,max(260,math.dist(P,Q)*.75+160));top=int(z.argmax()) if l['k']=='brook' else 0
    qz=[_rv8[i] for i in _rvt8.query(box(P[0]-R,P[1]-R,P[0]+R,P[1]+R))]
    def goal(X,Y,Z):
        G=~shapely.contains_xy(_L8,X,Y)|((X-Q[0])**2+(Y-Q[1])**2<100)
        for u in qz: G|=shapely.contains_xy(u,X,Y)
        return G
    q=_way8(P,goal,R);ok=False
    if q is not None:
        zz=_prof(q);u2=_climb(zz)
        if u2<max(4,up*.4) and q.length<g.length*2.2+400:
            f=q.difference(_L8) if not _L8.contains(Point(q.coords[-1])) else None
            if f is not None and not f.is_empty: q=_out8(substring(q,0,min(q.length,q.project(Point(shapely.get_coordinates(f)[0]))+.5)))
            _set8(l,q);_cn8['led along the low ground']+=1;_log8.append(('low',l['k'],round(P[0]),round(P[1]),round(up,1),round(u2,1),round(g.length),round(q.length)));ok=True
    if not ok:                                            # it ends in a pool where the climb begins
        k=int(np.argmax(z-np.minimum.accumulate(z)>2.5));k=int(z[:k+1].argmin());s=g.length*k/(len(z)-1)
        if s>40:
            k3=k+int(z[k:].argmax());s3=g.length*k3/(len(z)-1);rs=substring(g,s3,g.length) if g.length-s3>90 else None;new=substring(g,0,s);_set8(l,new,True,rs);_cn8['ends in a pool']+=1;_log8.append(('pool',l['k'],round(P[0]),round(P[1]),round(up,1),round(g.length),round(s)))
        else:
            k2=int(z.argmax());s=g.length*k2/(len(z)-1);z3=z[k2:]
            if g.length-s>40 and _climb(z3)<5: _set8(l,substring(g,s,g.length));_cn8['begins at the high point']+=1;_log8.append(('top',l['k'],round(P[0]),round(P[1]),round(up,1),round(g.length),round(g.length-s)))
            else: _cn8['still climbs']+=1;_log8.append(('left',l['k'],round(P[0]),round(P[1]),round(up,1),round(g.length)))
# a brook that reaches neither river, lake nor sea has no business there: the whole piece goes, with its pools
_b10=[l for l in LN if l['k'] in('brook','stream') and not l['l'].is_empty and l['l'].length>1];_t10=STRtree([l['l'] for l in _b10]);_p10=list(range(len(_b10)))
def _f10(i):
    while _p10[i]!=i: i=_p10[i]
    return i
for i,j in zip(*_t10.query([l['l'] for l in _b10],predicate='dwithin',distance=5)): _p10[_f10(int(i))]=_f10(int(j))
_rib10=lambda g:g.area/max(1,g.length)<4 or g.area<900      # a ribbon (the drawn brook itself) or a mere pool
_w10=[a for a in AR if a['k'] in('water','canalw','moat') and a['g'].geom_type=='Polygon' and not a['g'].is_empty];_wt10=STRtree([a['g'] for a in _w10]);_lk10=STRtree([a['g'] for a in _w10 if not _rib10(a['g'])]+_rv8);_k10=collections.defaultdict(list);_in10=_L8.buffer(-14);shapely.prepare(_in10);[_k10[_f10(i)].append(i) for i in range(len(_b10))]
_kn10=STRtree([l['l'] for l in LN if l['k'] in('canal','drain') and not l['l'].is_empty] or [Point(0,0)])
for v in _k10.values():
    q=[_b10[i]['l'] for i in v];n=sum(g.length for g in q)
    if n>2500 or any(len(_lk10.query(g,predicate='dwithin',distance=9)) or not _in10.contains(g) if n<=2500 else True for g in q): continue
    if any(len(_kn10.query(Point(g.coords[-1]),predicate='dwithin',distance=8)) for g in q): continue
    for i in v:
        g=_b10[i]['l'];_gone8.append(g)
        for j in _wt10.query(g.buffer(5),predicate='intersects'):
            a=_w10[j]
            if _rib10(a['g']) and (a['g'].area<900 or a['g'].intersection(g).length>.4*g.length): a['k']='gone8'
        _b10[i]['l']=LineString()
    _cn8['brook to nowhere gone']+=1;_log8.append(('nowhere',round(q[0].centroid.x),round(q[0].centroid.y),round(n)))
LN[:]=[l for l in LN if not l['l'].is_empty];AR[:]=[a for a in AR if a['k']!='gone8']
_g8=unary_union([g for g in _gone8 if not g.is_empty])
if not _g8.is_empty:                                      # bridges, stones and reeds of the old course go with it
    _z8=_g8.buffer(7);shapely.prepare(_z8);_w8=STRtree([a['g'] for a in AR if a['k'] in('water','canalw')]+_rv8+[l['l'] for l in LN if l['k'] in('brook','stream','canal','drain','ditch')]);_n0=len(PT)
    PT[:]=[p for p in PT if p[0] not in('reeds','stone','stepstone','boulder','plank','lily','rush','sluice','fern','pondlily','bridge','heron','egret','duck','log') or not _z8.contains(Point(p[1],p[2])) or len(_w8.query(Point(p[1],p[2]),predicate='dwithin',distance=5))];_cn8['things of the old course gone']=_n0-len(PT)
    for r in RD:
        if r.get('br') and r['l'].intersects(_z8):
            k=[b for b in r['br'] if not b.intersects(_z8) or len(_w8.query(b,predicate='dwithin',distance=1.5))]
            if len(k)<len(r['br']): _cn8['bridge over nothing gone']+=len(r['br'])-len(k);r['br']=k
    WG[:]=[u for a in AR if a['k'] in('water','canalw','moat','pool','pond','lake') for u in poly(a['g'])]+_rv8
json.dump(_log8,open('/tmp/h/brookfix.json','w'));print('brookfix',dict(_cn8),flush=True)
