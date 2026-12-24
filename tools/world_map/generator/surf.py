for _p in W['pois']:                                      # poi texts that were put in the wrong place
    if isinstance(_p['x'],str): _p['x'],_p['y'],_p['d']=float(_p['y']),float(_p['d']),str(_p['x'])
# one surface for all roads that meet: strips are joined first, corners rounded, then the material is laid once; pavements grow from the outer edge of the whole.
# exec'd in joints.py (needs RD BL AR LN WG WT NT poly) -> W['surf']
import time as _time
_t0=_time.time()
def _tick(s): print('surf',s,round(_time.time()-_t0,1),flush=True)
def _sd(a,b):
    try: return a.difference(b)
    except Exception: return shapely.difference(shapely.make_valid(a),shapely.make_valid(b),grid_size=.001)
def _uu(g): return unary_union(g) if len(g) else Polygon()
def softl(l):                                            # the curve the page draws
    c=list(l.coords)
    if len(c)<5: return l
    c=[(round(x,1),round(y,1)) for x,y in c];o=[c[0]];m=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(c,c[1:])];p=c[0]
    for i in range(1,len(c)-1):
        q=m[i] if i<len(c)-2 else c[-1]
        for t in(.25,.5,.75,1.): o.append(((1-t)**2*p[0]+2*t*(1-t)*c[i][0]+t*t*q[0],(1-t)**2*p[1]+2*t*(1-t)*c[i][1]+t*t*q[1]))
        p=q
    return LineString(o)
SOFT=('path','ped','alley');RKS=dict(hw=6,ramp=5,main=4,rural=3,street=2,lane=1)
_hb=[b['g'] for b in BL if b['k'] not in('arcade','canopy','footbridge')];_ht=STRtree(_hb)
_ya=[a for a in AR if a['k'] in('plaza','parking','asphalt','court','yard','quay','plaza_d','court_d','gravelc','snowlot','schoolyard','sandlot','site','platform','grass_p','deck','pier','slab') and not a.get('us')];_yg=[a['g'] for a in _ya];_yt=STRtree(_yg);_rl=[u for r in W['rails'] for u in lns_(r['l'].difference(unary_union([b.buffer(6) for b in r['tn']])) if r.get('tn') else r['l'])];_rt=STRtree(_rl)
def tdir(l,e,d=8): q=l.interpolate(min(d,l.length*.6) if e==0 else l.length-min(d,l.length*.6));z=l.coords[e];return math.atan2(q.y-z[1],q.x-z[0])      # from the end into the road
def blocked(s,w):
    g=s.buffer(w/2+.4,cap_style=2);return len(_ht.query(g,predicate='intersects')) or len(WT.query(g,predicate='intersects')) or len(_rt.query(s,predicate='intersects'))
# ---- 1. roads that end nowhere: joined to a way close by, else cut back to the last house
def ends():
    WY=[r for r in RD if r['c']!='ghost'];T=STRtree([r['l'] for r in WY]);n=0
    for r in WY:
        if r['c'] not in CAR+SOFT or r['c']=='ramp' or r['l'].length<8: continue
        if r['c'] in CAR and r['c']!='ramp' and not r.get('br') and not r.get('n') and r['l'].length<48:            # a stub nobody lives on
            j=[any(WY[i] is not r and WY[i]['l'].distance(Point(r['l'].coords[e]))<2.4 for i in T.query(Point(r['l'].coords[e]).buffer(2.4))) for e in(0,-1)];g=r['l'].buffer(r['w']/2+10)
            if sum(j)<2 and not len(_ht.query(g,predicate='intersects')) and not len(_yt.query(r['l'].buffer(r['w']/2+3),predicate='intersects')): r['c']='ghost';r['_x']=1;NT['stub gone']+=1;continue
        for e in(0,-1):
            l=r['l'];p=Point(l.coords[e])
            if r['c'] in CAR and l.length>40 and not any((b.distance(p)<9) for k in('br','tn') for b in(r.get(k) or [])) and not any(WY[i] is not r and WY[i]['c'] in CAR and WY[i]['l'].distance(p)<2.4 for i in T.query(p.buffer(2.4))):
                n_=0
                while n_<9 and len(WT.query(Point(l.coords[e]).buffer(r['w']/2+3.6),predicate='intersects')): l=substring(l,2,l.length) if e==0 else substring(l,0,l.length-2);n_+=1
                if 0<n_<9:
                    r['l']=l;z=l.coords[e];NT['end taken back from the water']+=1
                    for i in T.query(p.buffer(2.4)):
                        o=WY[i]
                        if o is r or o['c'] not in SOFT: continue
                        for f in(0,-1):
                            if Point(o['l'].coords[f]).distance(p)<2.4: c=list(o['l'].coords);o['l']=LineString([z]+c if f==0 else c+[z])
            l=r['l'];p=Point(l.coords[e])
            if r['c'] in CAR and not any(WY[i] is not r and WY[i]['c'] in CAR and WY[i]['l'].distance(p)<2.4 for i in T.query(p.buffer(2.4))) and not len(_yt.query(p.buffer(2.5),predicate='intersects')) and not any((b.distance(p)<4) for k in('br','tn') for b in(r.get(k) or [])):
                t=tdir(l,e)+math.pi;best=None               # a road that stops just short of a square or a yard goes on into it
                for i in _yt.query(p.buffer(17),predicate='intersects'):
                    g=_yg[i];ray=LineString([p,(p.x+19*math.cos(t),p.y+19*math.sin(t))]).intersection(g);q=Point(min((c for u in getattr(ray,'geoms',[ray]) for c in u.coords),key=lambda c:math.dist(c,(p.x,p.y)))) if not ray.is_empty else g.exterior.interpolate(g.exterior.project(p)) if g.geom_type=='Polygon' else None
                    if q is None or g.area<60: continue
                    d=q.distance(p);cs=math.cos(math.atan2(q.y-p.y,q.x-p.x)-t)
                    if cs<.15 or blocked(LineString([p,q]),r['w']-.8): continue
                    if best is None or d/cs<best[0]: best=(d/cs,q)
                if best:
                    q=best[1];c=list(l.coords);n_=(q.x+(q.x-p.x)/max(.1,p.distance(q))*1.2,q.y+(q.y-p.y)/max(.1,p.distance(q))*1.2);r['l']=LineString([n_]+c if e==0 else c+[n_]);NT['road taken on into the yard']+=1;continue
            if any(WY[i] is not r and WY[i]['l'].distance(p)<2.4 for i in T.query(p.buffer(2.4))) or len(_yt.query(p.buffer(2.5),predicate='intersects')): continue
            t=tdir(l,e);car=r['c'] in CAR;best=None
            if any((b.distance(p)<4) for k in('br','tn') for b in(r.get(k) or [])): continue
            for i in T.query(p.buffer(46 if car else 26)):
                o=WY[i]
                if o is r or o['c'] in('hw','ramp') or(car and o['c'] in('steps','trail','track')): continue
                if any(b.distance(p)<50 for k in('br','tn') for b in(o.get(k) or [])): continue
                q=o['l'].interpolate(o['l'].project(p));d=q.distance(p);a=math.atan2(q.y-p.y,q.x-p.x);tn=math.cos(a-t)
                if d<2.4 or tn>.35: continue
                c=d*(1.25+tn)+(12 if car and o['c'] not in CAR else 0)
                if (best is None or c<best[0]) and not blocked(LineString([p,q]),r['w']): best=(c,q)
            if best:
                c=list(l.coords);q=(best[1].x,best[1].y);r['l']=LineString([q]+c if e==0 else c+[q]);NT['dead end joined: '+('road' if car else 'path')]+=1;continue
            if not car: continue
            L=l.length;S=np.arange(0,L,4);last=0         # distance from the dead end back to the last house, side road or yard
            for s in S:
                z=l.interpolate(s if e==0 else L-s);g=z.buffer(r['w']/2+11)
                if len(_ht.query(g,predicate='intersects')) or len(_yt.query(z.buffer(r['w']/2+2),predicate='intersects')) or any(WY[i] is not r and WY[i]['l'].distance(z)<3 for i in T.query(z.buffer(3))): last=s;break
            else: last=0
            if last>16 and L-last>20 and not r.get('bus'):
                r['l']=substring(l,last-5,L) if e==0 else substring(l,0,L-last+5);NT['dead end cut back']+=1
ends();RD[:]=[r for r in RD if not r.get('_x')];_tick('ends')
# ---- 2. where ways meet
RN={k:r for k,r in enumerate(RD) if r['c'] in CAR+SOFT and r['l'].length>.5};SL={k:softl(r['l']) for k,r in RN.items()};KK=list(RN);ST=STRtree([SL[k] for k in KK])
off=lambda r,p:any(b.distance(p)<1.5 for k in('br','tn','ov') for b in(r.get(k) or []))
ND={};OPEN=[]
def node(p,ks):
    q=(round(p.x/2.5),round(p.y/2.5))
    for a in(-1,0,1):
        for b in(-1,0,1):
            if (q[0]+a,q[1]+b) in ND: ND[(q[0]+a,q[1]+b)][1].update(ks);return
    ND[q]=[p,set(ks)]
for k in KK:
    l=SL[k]
    for e in(0,-1):
        p=Point(l.coords[e]);o={KK[i] for i in ST.query(p.buffer(2.4)) if KK[i]!=k and SL[KK[i]].distance(p)<2.3}
        if o: node(p,o|{k})
        else: OPEN.append((k,e,p))
    for i in ST.query(l,predicate='intersects'):
        j=KK[i]
        if j<=k: continue
        x=l.intersection(SL[j])
        for p in getattr(x,'geoms',[x]):
            p=p if p.geom_type=='Point' else p.centroid
            if not p.is_empty and not((off(RN[k],p) or off(RN[j],p)) and any((b.distance(p)<1.5) for z in(k,j) for f in('tn','ov') for b in(RN[z].get(f) or []))) and not any(b.crosses(SL[j]) and b.distance(p)<1.5 and min(p.distance(Point(SL[j].coords[0])),p.distance(Point(SL[j].coords[-1])))>3 and min(p.distance(Point(l.coords[0])),p.distance(Point(l.coords[-1])))>3 for b in(RN[k].get('br') or [])+(RN[j].get('br') or [])): node(p,{k,j})
_cty=[(l['x'],l['y'],{'星川':1250,'小叶镇':1250}[l['t']]) for l in W['labels'] if l.get('t') in('星川','小叶镇')] if W['labels'] and 't' in W['labels'][0] else []
_xy9=next(((l['x'],l['y']) for l in W['labels'] if l.get('t')=='小叶镇'),None)
def mat(r):
    c=r['c']
    if c in('hw','ramp'): return 5
    if r.get('rbm'): return r['rbm']                         # a ring has the ground of the road it lies on
    if c=='main': return 4
    if c=='lane' and not r.get('asp') and not (_xy9 and r.get('town') and r['l'].distance(Point(_xy9))<1250): return 1          # a back lane has the ground of the lanes of its town, or it cuts through the street it comes from
    if c=='rural' or r.get('town') or r.get('asp'): return 3
    return 3 if any(r['l'].distance(Point(x,y))<R for x,y,R in _cty) else 2
MT={k:mat(r) for k,r in RN.items() if r['c'] in CAR}
for k in list(MT):
    if MT[k]<3 and SL[k].length<48:
        q=[MT[j] for j in (KK[i] for i in ST.query(SL[k].buffer(1.5))) if j!=k and j in MT and min(SL[j].distance(Point(SL[k].coords[e])) for e in(0,-1))<2.4]
        if q and min(q)>=3 and (len(q)<2 or 1) and any(len(_yt.query(Point(SL[k].coords[e]).buffer(2.6),predicate='intersects')) for e in(0,-1)): MT[k]=3
def strip(k,x=0): return SL[k].buffer(RN[k]['w']/2+x,cap_style=2,quad_segs=5)
REG={k:strip(k) for k in KK}
for k in KK:
    t=RN[k].get('tn')
    if t: REG[k]=REG[k].difference(_uu([b.buffer(RN[k]['w']/2+.6,cap_style=2) for b in t]))
BND=[];APN=[];ADD={1:[],2:[],3:[],4:[],5:[]};FAD=[];WIN=[];NDC=[]
def pline(k,e,L): l=SL[k];g=substring(l,0,min(L,l.length)) if e==0 else substring(l,max(0,l.length-L),l.length);c=list(g.coords);return c if e==0 else c[::-1]
def taper(k,e,W0,L):                                     # from W0 at the node to the road's own width
    l=SL[k];w=RN[k]['w'];a=[];b=[]
    for i in range(13):
        s=L*i/12;q=l.interpolate(s if e==0 else l.length-s);t=dirat(l,s if e==0 else l.length-s)+(0 if e==0 else math.pi);f=i/12;h=(W0+(w-W0)*f*f*(3-2*f))/2;a.append((q.x-math.sin(t)*h,q.y+math.cos(t)*h));b.append((q.x+math.sin(t)*h,q.y-math.cos(t)*h))
    return Polygon(a+b[::-1]).buffer(0)
CUT=collections.defaultdict(list);FARS=collections.defaultdict(list);TURN=[]
for p,ks in list(ND.values()):
    ks=[k for k in ks if SL[k].distance(p)<2.9];arms=[]
    if len(ks)<2: continue
    for k in ks:
        l=SL[k];s=l.project(p)
        if s<3.2 and s<=l.length/2: arms.append((k,0,tdir(l,0)))
        elif l.length-s<3.2: arms.append((k,-1,tdir(l,-1)))
        else:
            a,b=l.interpolate(max(0,s-8)),l.interpolate(min(l.length,s+8));arms+=[(k,1,math.atan2(a.y-p.y,a.x-p.x)),(k,2,math.atan2(b.y-p.y,b.x-p.x))]
    for grp in(CAR,SOFT):
        A=[a for a in arms if RN[a[0]]['c'] in grp];car=grp is CAR
        if len(A)<2: continue
        w=lambda a:RN[a[0]]['w'];rk=lambda a:RKS.get(RN[a[0]]['c'],0)
        best=None
        for i in range(len(A)):
            for j in range(i):
                o=-math.cos(A[i][2]-A[j][2])
                if o<.6: continue
                v=o*3+min(rk(A[i]),rk(A[j]))*1.2+max(rk(A[i]),rk(A[j]))*.5+(1.5 if A[i][0]==A[j][0] else 0)
                if best is None or v>best[0]: best=(v,A[i],A[j])
        add=(lambda k,g:ADD[MT[k]].append(g)) if car else (lambda k,g:FAD.append(g))
        if best:
            _,a,b=best;m=min(w(a),w(b));pa=p.x+30*math.cos(a[2]),p.y+30*math.sin(a[2]);pb=p.x+30*math.cos(b[2]),p.y+30*math.sin(b[2])
            q=lambda z:(p.x+4*math.cos(z[2]),p.y+4*math.sin(z[2]));lo=a if rk(a)<rk(b) else b
            if a[0]!=b[0] or a[1]<1: add(lo[0],LineString([q(a),(p.x,p.y),q(b)]).buffer(m/2-.02,cap_style=2,join_style=1))
            if car and len(A)==2 and a[0]!=b[0] and -math.cos(a[2]-b[2])<.985: BND.append((p,m,(a[0],b[0]),max(w(a),w(b))))
            if abs(w(a)-w(b))>.35:
                n=a if w(a)<w(b) else b;W0=max(w(a),w(b))
                if n[1]<1: L=min(SL[n[0]].length*.7,(26 if W0>10 else 6)+4*(W0-w(n)));add(n[0],taper(n[0],n[1],W0,L))
            for z in A:
                if z[0] in(a[0],b[0]) or z[1]>0: continue
                sd=1 if math.sin(z[2]-a[2])>0 else -1;c=LineString([pa,(p.x,p.y),pb]);off_=c.buffer(-40*sd if False else 40*(-1 if sd>0 else 1),single_sided=True).intersection(p.buffer(w(z)*1.6+max(w(a),w(b))))
                if off_.contains(Point(p.x+3*math.cos(z[2]),p.y+3*math.sin(z[2]))): off_=c.buffer(40*(1 if sd>0 else -1),single_sided=True).intersection(p.buffer(w(z)*1.6+max(w(a),w(b))))
                CUT[z[0]].append(off_);FARS[z[0]].append(c.buffer((30 if off_.representative_point().distance(Point(p.x+3*math.cos(a[2]+math.pi/2),p.y+3*math.sin(a[2]+math.pi/2)))<off_.representative_point().distance(Point(p.x-3*math.cos(a[2]+math.pi/2),p.y-3*math.sin(a[2]+math.pi/2))) else -30)*-1,single_sided=True).intersection(p.buffer(w(z)/2+9)))
                if car and MT[z[0]]>=min(MT[a[0]],MT[b[0]]): CUT[z[0]].append(_uu([REG[a[0]],REG[b[0]]]).intersection(p.buffer(w(z)*1.6+max(w(a),w(b)))))
        else: m=min(w(a) for a in A);z=min(A,key=rk);add(z[0],p.buffer(m/2,quad_segs=8))
        cs={a[0] for a in A};mx=max(w(a) for a in A)
        if car: NDC.append((p,mx,cs))
        hv=any(RN[k].get('bus') or RN[k].get('trk') for k in cs);hi=max(rk(a) for a in A);lo=min(A,key=rk)
        R=1.3 if not car else 8 if hi>=6 else 6.5 if hv else 4.5 if rk(lo)>1 else 3.
        WIN.append((p,R,mx/2+R*2.2+3,(max(MT[k] for k in cs),len(APN)) if car else 0));APN.append((p,cs)) if car else None
for k,g in CUT.items(): REG[k]=REG[k].difference(_uu(g))
_tick('nodes %d'%len(ND))
# ---- 3. loose ends: into a yard with a wide mouth, or a turning place
MOUTH=[];_op={(k,e) for k,e,_ in OPEN}
for k in MT:                                             # where only a foot path goes on, a car still has to turn round
    for e in(0,-1):
        p=Point(SL[k].coords[e])
        if (k,e) not in _op and RN[k]['c'] not in('hw','ramp') and not any(KK[i]!=k and KK[i] in MT and SL[KK[i]].distance(p)<2.6 for i in ST.query(p.buffer(2.6))): OPEN.append((k,e,p));NT['road that goes on as a path']+=1
for k,e,p in OPEN:
    r=RN[k];w=r['w'];car=k in MT;ys=[_yg[i] for i in _yt.query(p.buffer(2.6),predicate='intersects')];t=tdir(SL[k],e)+math.pi
    if ys:
        Y=_uu(ys);q=Point(p.x-6*math.cos(t),p.y-6*math.sin(t));g=REG[k]
        if not Y.contains(p): g=g.union(LineString([q,(p.x+3*math.cos(t),p.y+3*math.sin(t))]).buffer(w/2,cap_style=2))
        Yw=Y.intersection(p.buffer(60));REG[k]=_uu([u for u in poly(g.difference(Yw)) if u.area>2]);MOUTH.append(Yw)
        if car:
            z=REG[k].intersection(p.buffer(40)).union(Yw.intersection(p.buffer(30)));v=z.buffer(2.6).buffer(-2.6).difference(z.buffer(.01)).difference(Yw).intersection(p.buffer(w/2+16)).buffer(-.12).buffer(.14).difference(Yw);ADD[MT[k]]+= [u for u in poly(v) if u.area>.3 and u.distance(REG[k])<.3];NT['mouth into a yard']+=1
        continue
    if any(b.distance(p)<4 for f in('br','tn') for b in(r.get(f) or [])): continue
    if not car: FAD.append(p.buffer(w/2));continue
    if r['c']=='ramp': continue
    if SL[k].length>30 and Point(SL[k].coords[0]).distance(Point(SL[k].coords[-1]))<3: ADD[MT[k]].append(p.buffer(w/2,quad_segs=8));continue
    nb=[(SL[KK[i]].distance(p),KK[i]) for i in ST.query(p.buffer(15)) if KK[i]!=k and KK[i] in MT and SL[KK[i]].distance(p)<15]
    if nb:
        d,j=min(nb);q=SL[j].interpolate(SL[j].project(p));s_=LineString([p,q])
        if d>.05 and not blocked(s_,w-.8): ADD[MT[k]].append(_uu([s_.buffer(w/2,cap_style=1),p.buffer(w/2)]));WIN.append((q,5,RN[j]['w']/2+14,(max(MT[k],MT[j]),-1)));NT['two ends that almost met']+=1;continue
    R=min(6.2,max(w*.95,4.2)) if r['c']!='lane' else max(3.6,w*.9);R=max(R,w/2+.8)
    while R>w/2+.4 and (len(_ht.query(p.buffer(R+.4),predicate='intersects')) or len(WT.query(p.buffer(R+.5),predicate='intersects'))): R-=.3
    if R>w/2+.5 and SL[k].length>18: ADD[MT[k]].append(Point(p.x-math.cos(t)*R*.35,p.y-math.sin(t)*R*.35).buffer(R,quad_segs=10));TURN.append((k,ADD[MT[k]][-1]));WIN.append((Point(p.x-math.cos(t)*R,p.y-math.sin(t)*R),4,R*2.5,(MT[k],-1)));NT['turning place']+=1
    else: ADD[MT[k]].append(p.buffer(w/2,quad_segs=8).difference(_uu([_hb[i].buffer(.2) for i in _ht.query(p.buffer(w/2),predicate='intersects')])))
for k in MT:
    for g in RN[k].get('bay') or []: ADD[MT[k]].append(_uu([g,REG[k].intersection(g.buffer(14))]).buffer(9).buffer(-9))
_mgs=[r for r in(W.get('hwy') or {}).get('ramps',[]) if r.get('mg') is not None]           # a motorway ramp runs beside the old road before it merges: that lane is part of the road
for r in(W.get('hwy') or {}).get('ramps',[]):
    if r.get('mx') is not None and r.get('mg') is None: ADD[5].append(r['mx'])
for r in _mgs:
    q=[(MT[KK[i]]>=0 and -SL[KK[i]].intersection(r['mg'].buffer(4)).length,KK[i]) for i in ST.query(r['mg'].buffer(4)) if KK[i] in MT and not RN[KK[i]].get('rb')]
    if not q: print('merge lane without a road',r['n']);continue
    k=min(q)[1];r['mk_']=k;ADD[MT[k]]+=[r['mg'],r['mx']];NT['merge lanes']+=1
# ---- 4. one surface, round corners
BRZ=[];BRL=[]
for k in KK:
    for b in RN[k].get('br') or []: BRL.append((k,b));BRZ.append(b.buffer(12))
BZT=STRtree(BRZ)
def grow(U0,wins):
    ps=poly(U0);T=STRtree(ps);add=[]
    for p,R,lim,m in wins:
        D=p.buffer(lim+R+4);u=_uu([ps[i].intersection(D) for i in T.query(D)]);v=u.buffer(R,quad_segs=8).buffer(-R,quad_segs=8).difference(u).intersection(p.buffer(lim));v=v.buffer(-.04).buffer(.06)
        for i in _ht.query(v,predicate='intersects'): v=v.difference(_hb[i].buffer(.25))
        if not len(BZT.query(p,predicate='intersects')):
            for i in WT.query(v,predicate='intersects'): v=v.difference(WG[i].buffer(.2))
        add+=[(m,u) for u in poly(v) if u.area>.12]
    return add
# where one road bends into the next the outer corner is round, not the square end of a strip that sticks out
_ad=[(m,i) for m,v in ADD.items() for i in range(len(v))];_adt=STRtree([ADD[m][i] for m,i in _ad])
for p,m_,ks_,mx_ in BND:
    D_=p.buffer(mx_*1.5+4);q=[_ad[i] for i in _adt.query(p.buffer(mx_/2+3),predicate='intersects')];g=_uu([REG[k].intersection(D_) for k in ks_]+[ADD[m][i].intersection(D_) for m,i in q]).buffer(.05).buffer(-.05);R_=m_/2-.25
    c_=g.difference(g.buffer(-R_,quad_segs=8).buffer(R_+.02,quad_segs=8)).intersection(p.buffer(mx_*1.1))
    if c_.area<.15: continue
    c_=c_.buffer(.02);NT['corner of a bend made round']+=1
    for k in ks_: REG[k]=REG[k].difference(c_)
    for m,i in q: ADD[m][i]=ADD[m][i].difference(c_)
U0=_uu([REG[k] for k in MT]+[g for v in ADD.values() for g in v]);_tick('union')
_gr=grow(U0,[w for w in WIN if w[3]]);_gt=STRtree([g for _,g in _gr])             # a rounded corner is made of the same material as the bigger road
_fn=collections.defaultdict(list)
for i_,((m,nd_),g) in enumerate(_gr):
    q=[_gr[i][1] for i in _gt.query(g,predicate='intersects') if _gr[i][0][0]>m or(_gr[i][0][0]==m and i<i_)]
    ADD[m]+=[u for u in poly(g.difference(_uu(q).buffer(.02)))if u.area>.03] if q else [g]
    if nd_>=0: _fn[nd_].append(g)
FLUSH=[]                                                 # where the material changes: one straight line right across the mouth, behind the rounded corners
for nd_,(p,cs) in enumerate(APN):
    M=max(MT[k] for k in cs);big=[k for k in cs if MT[k]==M];Z=p.buffer(34);bg=_uu([REG[k] for k in big]).intersection(Z)
    for k in cs:
        if MT[k]==M: continue
        l=SL[k];s0=l.project(p);w=RN[k]['w']
        for d in(1,-1):
            rest=l.length-s0 if d>0 else s0
            if rest<3: continue
            arm=substring(l,s0,min(l.length,s0+34)) if d>0 else substring(l,max(0,s0-34),s0);A=arm.buffer(w/2+.3,cap_style=2);S_=[]
            for g in [bg.intersection(A)]+[g for g in _fn[nd_] if g.distance(A)<.3]:
                for u in poly(g): S_+=[abs(l.project(Point(c))-s0) for c in u.exterior.coords if arm.distance(Point(c))<w/2+(9 if g is not bg else 1)]
            if not S_: continue
            s1=max(S_)+.15
            if s1>rest-2.5: s1=rest
            s1=min(s1,30,rest);q=l.interpolate(s0+d*s1);t=dirat(l,s0+d*max(0,s1-.5));ap=(substring(l,s0,s0+s1) if d>0 else substring(l,s0-s1,s0))
            if ap.length<.3: continue
            ADD[M].append(ap.buffer(w/2+.05,cap_style=2));NT['mouth in the material of the bigger road']+=1
            if s1<rest: n_=w/2+.6;FLUSH.append((k,MT[k],M,LineString([(q.x-math.sin(t)*n_,q.y+math.cos(t)*n_),(q.x+math.sin(t)*n_,q.y-math.cos(t)*n_)])))
U=_uu([U0]+[g for v in ADD.values() for g in v]);U=_uu([u.buffer(.7,quad_segs=4).buffer(-1.3,quad_segs=4).buffer(.6,quad_segs=4) for u in poly(U)]);_mo=_uu(MOUTH);U=U.difference(_mo.intersection(U)) if False else U
_yd=STRtree(MOUTH) if MOUTH else None
def noyard(g): q=[MOUTH[i] for i in _yd.query(g,predicate='intersects')];return g.difference(_uu(q)) if q else g
U=_uu([Polygon(u.exterior,[h for h in u.interiors if Polygon(h).area>45 or Polygon(h).buffer(-2.2).area>4]) for u in poly(U)]);_tick('corners')
# ---- 5. pavements: a band round the outer edge of the joined roads, never cut at a corner
PB=[];RBK=[]
for k in MT:
    r=RN[k];c=r['c'];l=SL[k];r.pop('sw',None);ws=0
    near=len(_ht.query(l.buffer(r['w']/2+13),predicate='intersects'))
    if r.get('rb'): RBK.append(k);continue
    if c in('main','street'): ws=3.
    elif c=='lane' and near>=2 and near/max(l.length,40)*100>=3.4: ws=2.
    elif c in('hw','rural') and near:
        z=_uu([_hb[i].buffer(24) for i in _ht.query(l.buffer(r['w']/2+11),predicate='intersects')]).buffer(14).buffer(-14);x=l.intersection(z)
        for u in getattr(x,'geoms',[x]):
            if u.geom_type=='LineString' and u.length>26: PB.append(u.buffer(r['w']/2+3,cap_style=2));r['sw']=3.
        continue
    if ws: g=l.buffer(r['w']/2+ws,cap_style=1,quad_segs=6);g=g.difference(_uu(FARS[k])) if k in FARS else g;r['sw']=ws;PB.append(g if not r.get('tn') else g.difference(_uu([b.buffer(12,cap_style=2) for b in r['tn']])))
for r in _mgs:
    if r.get('mk_') is None: continue
    if RN[r['mk_']].get('sw') and _uu(PB).intersection(r['mg']).area>30: PB.append(r['mg'].buffer(3));NT['pavement led round a merge lane']+=1
for r in _mgs: r.pop('mk_',None)
exec(open('/tmp/h/footlink.py').read(),globals())
_pt9=STRtree(PB);RBZ=[]                                   # a roundabout has a pavement only between two roads that have one; elsewhere only the paved strip round its middle
def _paved(k,e):
    p=Point(SL[k].coords[e])
    for j in ST.query(p.buffer(4)):
        j=KK[j]
        if j in MT and not RN[j].get('rb') and SL[j].distance(p)<3.5:
            f=0 if Point(SL[j].coords[0]).distance(p)<Point(SL[j].coords[-1]).distance(p) else -1;L=SL[j].length;s=min(13,L*.6);s=s if f==0 else L-s;q=SL[j].interpolate(s);t=dirat(SL[j],s);o=RN[j]['w']/2+1.4
            if any(len(_pt9.query(Point(q.x-math.sin(t)*o*d,q.y+math.cos(t)*o*d),predicate='intersects')) for d in(1,-1)): return j
    return None
for k in RBK:
    r=RN[k];l=SL[k];a,b=_paved(k,0),_paved(k,-1);z=min(W['rbt'],key=lambda z:math.dist((z['x'],z['y']),l.coords[0]));D_=Point(z['x'],z['y']).buffer(z['半径'],64);g=l.buffer(r['w']/2+3,cap_style=1,quad_segs=8)
    if a is not None and b is not None: PB.append(g);r['sw']=3.
    else: PB.append(g.intersection(D_)); RBZ+=[j for j in(a,b) if j is not None]
NT['ring sections without a pavement']=sum(1 for k in RBK if not RN[k].get('sw'))
PB+=[g.buffer(RN[k]['sw']) for k,g in TURN if RN[k].get('sw')];P=_uu(PB);P=_uu([u.buffer(2.5,quad_segs=5).buffer(-2.5,quad_segs=5) for u in poly(P)])
def tiles(u,s=300):
    x0,y0,x1,y1=u.bounds
    for x in np.arange(math.floor(x0/s)*s,x1,s):
        for y in np.arange(math.floor(y0/s)*s,y1,s): yield box(x,y,x+s,y+s)
def shard(U,s=300,m=1.2):                                # small pieces that overlap by a metre, so that no seam can show; halved again and again, so that it stays quick
    o=[]
    def cut(u,b):
        c=u.bounds;x0,y0,x1,y1=max(b[0],c[0]-.1),max(b[1],c[1]-.1),min(b[2],c[2]+.1),min(b[3],c[3]+.1)
        if x1-x0<=s and y1-y0<=s:
            if u.area>.05: o.append(u)
            return
        if x1-x0>=y1-y0: h=(x0+x1)/2;P2=((x0,y0,h+m,y1),(h-m,y0,x1,y1))
        else: h=(y0+y1)/2;P2=((x0,y0,x1,h+m),(x0,h-m,x1,y1))
        for q in P2:
            for v in poly(shapely.make_valid(u.intersection(box(q[0]-.2 if q[0]==x0 else q[0],q[1]-.2 if q[1]==y0 else q[1],q[2]+.2 if q[2]==x1 else q[2],q[3]+.2 if q[3]==y1 else q[3])))): cut(v,q)
    for u in poly(U): cut(u,u.bounds)
    return o
UP=shard(U,300,6);UT=STRtree(UP);DZ=[]
for k,b in BRL:
    if k in MT and b.length<90: DZ.append(b.buffer(RN[k]['w']/2+(RN[k].get('sw') or 0)+.3,cap_style=2))
DT=STRtree(DZ);WK=[];_us=[a['g'].buffer(.6) for a in AR if a.get('us')]   # a street that stands on a sea wall keeps its pavement there
_pf=[r['l'].buffer(r['w']/2+4,cap_style=2) for r in RD for b in [1] if r.get('ov')];_ovz=[b.buffer(r['w']/2+3.2,cap_style=2) for r in RD if r['c'] in CAR for k in('ov','tn') for b in(r.get(k) or [])]+[b.buffer(r['w']/2+4,cap_style=2) for r in RD if r['c'] in CAR for b in(r.get('br') or []) if b.length>=90];_ot=STRtree(_ovz)
for g in shard(P,300,6):
    z=[UP[i] for i in UT.query(g,predicate='intersects')]+[_hb[i].buffer(.12,join_style=2) for i in _ht.query(g,predicate='intersects')]+[MOUTH[i] for i in _yd.query(g,predicate='intersects')]+[_ovz[i] for i in _ot.query(g,predicate='intersects')]+[_rl[i].buffer(2.4) for i in _rt.query(g,predicate='intersects')]
    q=[WG[i] for i in WT.query(g,predicate='intersects')]
    if q:
        d=[DZ[i] for i in DT.query(g,predicate='intersects')];z.append(_uu(q).buffer(.3).difference(_uu(d)) if d else _uu(q).buffer(.3))
    h=g.difference(_uu(z))
    if h.is_empty: continue
    h=h.intersection(_uu([SEA.intersection(box(*h.bounds).buffer(9))]+_us)) if not SEA.contains(h) else h;h=h.buffer(-.42,join_style=2).buffer(.42,join_style=2).intersection(g);WK+=[v for v in poly(h) if v.area>3]
WKU=_uu(WK);WK=[u for u in poly(WKU) if u.area>9];WKU=_uu(WK);_tick('pavements %d'%len(WK))
# ---- 6. paths for people: joined, and they stop at the pavement or the kerb
F0=_uu([REG[k] for k in RN if k not in MT]+FAD);F0=_uu([F0]+[g for m,g in grow(F0,[w for w in WIN if not w[3]])])
WP=shard(WKU,300,3);WPT=STRtree(WP);FP=[]
DOOR=[];_lnk=STRtree([a['g'] for a in AR if a['k'] in('court','jgarden','garden','yard','court_d','sandlot','step','deck','plaza','asphalt','snowlot','platform','quay','boardwalk','pier','gravelc','gravel','terrace')]);_fp=poly(F0);_ft=STRtree(_fp);_all=UP+WP+_fp;_at=STRtree(_all)
for b in BL:                                             # a short path from the door to the street
    if b['k'] not in('house','stone','cabin','hut','chalet','machiya','adobe','shop','shop_b','cloud','public','gassho') or b['g'].geom_type!='Polygon': continue
    d=Point(b['door']) if b.get('door') else b['g'].centroid;i=_at.query_nearest(d,max_distance=26)
    if not len(i): continue
    g=_all[int(i[0])]
    if b.get('door'): p=d
    else:
        c=list(b['g'].exterior.coords);m=[((x[0]+y[0])/2,(x[1]+y[1])/2) for x,y in zip(c,c[1:]) if math.dist(x,y)>2.5]
        if not m: continue
        p=Point(min(m,key=lambda z:g.distance(Point(z))))
    s=shapely.shortest_line(p,g)
    if not .5<s.length<16: continue
    q=s.coords[-1];s=LineString([p,(q[0]+(q[0]-p.x)/s.length*.4,q[1]+(q[1]-p.y)/s.length*.4)]);z=s.buffer(.7,cap_style=2)
    if any(_hb[j] is not b['g'] and not _hb[j].contains(p) for j in _ht.query(z,predicate='intersects') if _hb[j].intersection(z).area>.25) or len(WT.query(z,predicate='intersects')) or len(_lnk.query(s.interpolate(.5,normalized=True),predicate='intersects')): continue
    DOOR.append(z.difference(b['g']));NT['path to a door']+=1
F0=_uu([F0]+DOOR)
for g in shard(F0,300,1.2):
    z=[UP[i] for i in UT.query(g,predicate='intersects')]+[WP[i] for i in WPT.query(g,predicate='intersects')]
    h=noyard(g.difference(_uu(z)) if z else g);FP+=[v for v in poly(h) if v.area>.2]
_tick('paths, doors %d'%len(DOOR))
# ---- 7. materials, borders, edges, markings, parapets
from shapely.ops import linemerge
def lines(x): x=linemerge([u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString']) if hasattr(x,'geoms') else x;return [u for u in getattr(x,'geoms',[x]) if u.geom_type=='LineString']
SF={1:[],2:[],3:[],4:[],5:[]};BO=[]
_pt={m:[g for g in [REG[k] for k in MT if MT[k]==m]+ADD[m] if not g.is_empty] for m in SF};_pr={m:STRtree(v) for m,v in _pt.items()}
for u in shard(U):                                       # piece by piece: the bigger road keeps its own material, the smaller one ends at its edge
    raw={m:_uu([_pt[m][i] for i in _pr[m].query(u,predicate='intersects')]).intersection(u) for m in SF};raw={m:_uu(poly(g)) for m,g in raw.items()};here=[m for m in raw if not raw[m].is_empty]
    if not here: SF[2].append(u);continue
    if len(here)==1: SF[here[0]].append(u);continue
    raw[min(here)]=raw[min(here)].union(u.difference(_uu(list(raw.values())).buffer(.01)).buffer(.03).intersection(u));top=None;raw[min(here)]=_uu(poly(raw[min(here)]))
    for m in(5,4,3,2,1):
        if raw[m].is_empty: continue
        if top is None: top=raw[m];mt_=m;SF[m]+=poly(top);continue
        d=_uu(poly(_sd(raw[m],top)));d2=_uu(poly(d.buffer(-.6,join_style=2).buffer(.62,join_style=2).intersection(d)));lost=[v for v in poly(d.difference(d2)) if v.area>.01]
        if lost: SF[mt_]+=[v for v in poly(_uu(lost).buffer(.06).intersection(u)) if v.area>.01];top=_uu(poly(top.union(_uu(lost).buffer(.01))));NT['thin tip given to the bigger road']+=len(lost);d=d2
        n_=d.buffer(1.7,join_style=2).buffer(-1.7,join_style=2).difference(d).intersection(top);n_=[v for v in poly(n_) if .1<v.area<12 and not v.buffer(-.18).is_empty]
        if n_:                                           # a notch of the bigger road in the smaller one is filled
            n_=_uu(n_).buffer(.02);d=_uu(poly(d.union(n_).intersection(u)));top=_uu(poly(top.difference(n_)));SF[mt_]=[w_ for v in SF[mt_] for w_ in (poly(v.difference(n_)) if v.intersects(n_) else [v])];NT['notch between two roads filled']+=1
        SF[m]+=[v for v in poly(d.buffer(.12).intersection(u)) if v.area>.05];x=top.boundary.intersection(d.buffer(.06)).intersection(u.buffer(-.3));BO+=[l for l in lines(x) if l.length>1.2];top=_uu(poly(top.union(raw[m])))
_tick('materials')
from pavespec import R as _PR
_pl=[(v['中心'],v['半径'],[v['面'][n]['铺法'] for n in('巷子','街道','大马路')]) for v in list(_PR.values())]
def pat(m,p):                                            # what the material number means at this place
    h=min((v for v in _pl[:-1] if math.dist(v[0],(p.x,p.y))<v[1]),key=lambda v:math.dist(v[0],(p.x,p.y)),default=_pl[-1]);return h[2][0] if m==1 else h[2][1] if m==2 else '柏油' if m==3 else h[2][2]
_old=len(BO);_oldl=sum(l.length for l in BO);BO=[]
for k,a,b,l in FLUSH:
    if pat(a,l.centroid)==pat(b,l.centroid)=='柏油': continue
    l=l.intersection(_uu([u.intersection(l.buffer(3)) for u in poly(U.intersection(l.buffer(3)))]).buffer(-.12))
    BO+=[u for u in lines(l) if u.length>1.2]
print('lines across the road',_old,round(_oldl),'m -> straight strips where the material really changes',len(BO),round(sum(l.length for l in BO)),'m')
ED=[];PA=[];MO=[]
def cutlines(L,s=300):
    o=[]
    for l in L:
        if l.length<s*1.3: o.append(l);continue
        n=math.ceil(l.length/s);o+=[substring(l,l.length*i/n,l.length*(i+1)/n) for i in range(n)]
    return o
_mb=[m.buffer(.35) for m in MOUTH];_mt=STRtree(_mb)
for l in cutlines([LineString(r.coords) for u in poly(U) for r in(u.exterior,*u.interiors)]):
    q=[_mb[i] for i in _mt.query(l,predicate='intersects')]
    if q: M=_uu(q);MO+=[u for u in lines(l.intersection(M)) if u.length>1.5];l=l.difference(M)
    ED+=[u for u in lines(l) if u.length>.3]
_wb=[g.buffer(2.2) for g in WG];_wbt=STRtree(_wb);_dz2=[u for u in poly(_uu([b.buffer(RN[k]['w']/2+(RN[k].get('sw') or 0)+4,cap_style=2) for k,b in BRL if k in MT and b.length<88]))]
for z in _dz2:                                           # one parapet round the whole deck, pavement included, wherever there is water under it
    w=_uu([_wb[i] for i in _wbt.query(z,predicate='intersects')])
    if w.is_empty: continue
    c=z.buffer(9);full=_uu([UP[i].intersection(c) for i in UT.query(c,predicate='intersects')]+[WP[i].intersection(c) for i in WPT.query(c,predicate='intersects')]).buffer(.05)
    for u in poly(full):
        for r in(u.exterior,*u.interiors): PA+=[l for l in lines(LineString(r.coords).intersection(z).intersection(w)) if l.length>3.6]
_wx=[g for g in(w_.difference(_uu([UP[i] for i in UT.query(w_,predicate='intersects')]+[WP[i] for i in WPT.query(w_,predicate='intersects')])) for w_ in WG) if not g.is_empty];_wxt=STRtree(_wx)     # no parapet where no water can be seen beside it
PA=[l for l in PA if sum(_wx[i].intersection(l.buffer(3)).area for i in _wxt.query(l,predicate='dwithin',distance=3))>.35*l.length+1]
_mE=[Point(r['l'].coords[e]) for r in RD if r['c']=='main' for e in(0,-1)];_mT=STRtree(_mE);_cT=STRtree([r['l'] for r in RD if r['c'] in CAR]);_cL=[r for r in RD if r['c'] in CAR]
for r in RD:                                             # a street that is simply the main road going on round a corner keeps its centre line
    if r['c']=='street' and r['w']>=6 and any(len(_mT.query(q,predicate='dwithin',distance=1.5)) and len(_cT.query(q,predicate='dwithin',distance=1.5))==2 for q in(Point(r['l'].coords[0]),Point(r['l'].coords[-1]))): r['cl']=1;NT['centre line goes on into a street']+=1
MK=[];_nd=STRtree([p for p,_,_ in NDC])
for k in MT:
    r=RN[k];c=r['c'];w=r['w'];ty='h' if c in('hw','ramp') else 'm' if c=='main' or r.get('cl') else 'r' if MT[k]==3 and w>=5.4 and not r.get('ow') else None
    if not ty: continue
    l=SL[k];z=[NDC[i][0].buffer(NDC[i][1]/2+5.2) for i in _nd.query(l.buffer(3)) if k in NDC[i][2] and len(NDC[i][2])>1 and not(len(NDC[i][2])==2 and all(min(NDC[i][0].distance(Point(SL[j].coords[0])),NDC[i][0].distance(Point(SL[j].coords[-1])))<3.2 for j in NDC[i][2]))]+[b.buffer(3) for b in r.get('tn') or []]
    for s,o in((ty,0),)+((('e',w/2-.7),('e',-(w/2-.7))) if ty=='h' and w>8 else ()):
        g=l if not o else l.offset_curve(o);g=g.difference(_uu(z)) if z else g;q_=[UP[i] for i in UT.query(g,predicate='intersects')];g=g.intersection(_uu(q_).buffer(-.3)) if q_ else LineString()
        MK+=[(s,u) for q in lines(g) for u in cutlines([q]) if u.length>4]
W['surf']=dict(w=shard(WKU,420,1.2),m=SF,f=FP,ed=ED,pa=PA,bo=BO,mo=MO,mk=MK);W['surfU']=U;W['ringz']=[RN[j] for j in set(RBZ)]
SEAM_={'nodes':ND,'open':OPEN,'SL':SL,'RN':RN,'MT':MT,'WK':WK,'FP':FP,'MOUTH':MOUTH,'BRL':BRL,'PA':PA}
print('surface',{m:(len(v),round(sum(g.area for g in v))) for m,v in W['surf']['m'].items()},'edge',len(ED),'parapet',len(PA),'border',len(BO),'mouth',len(MO),'mark',len(MK));_tick('done')
