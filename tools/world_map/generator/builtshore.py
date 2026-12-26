"""Where houses or a street stand close to the sea the shore is built: a walk of stone along the water that starts and ends thin, so it grows out of the beach. World.pkl and coastN.pkl, between slices.py and joinquay.py."""
import pickle,sys,math,shapely,numpy as np
from shapely.geometry import *
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
F=sys.argv[1] if len(sys.argv)>1 else '/tmp/h/world.pkl';W=pickle.load(open(F,'rb'));L=pickle.load(open('/tmp/h/coastN.pkl','rb'));C9=pickle.load(open('/tmp/h/coast9.pkl','rb'))
SEAH={'funaya','lighthouse','stilt','tent','hut9','reedhut'}                    # these belong at the water
RD=[r for r in W['roads'] if r['c'] in('main','street','hw','lane') and not r.get('tn') and not r.get('ov') and r.get('w',4)>=3.5];rg=[r['l'].buffer(r['w']/2+(2.6 if r.get('sw') else .4)) for r in RD];RT=STRtree(rg)
BL=[b['g'] for b in W['blds'] if b['k'] not in SEAH and not b.get('sea')];BT=STRtree(BL)
# one lonely house does not get a sea wall: it needs a neighbour within 45 m
nb=[len(BT.query(g,predicate='dwithin',distance=45))>=4 for g in BL]
HARD=[a['g'] for a in W['areas'] if a['k'] in('quay','pier','riprap','dam','mole','slab','deck') and not a.get('shore')]+[b['g'].buffer(3) for b in W['blds'] if b['k'] in('funaya','stilt')];HT=STRtree(HARD);BR=[u for r in W['roads'] for u in(r.get('br') or [])]+[u for r in W['rails'] for u in(r.get('br') or [])];BR=[u for u in BR if hasattr(u,'length') and u.length>0];BRT=STRtree(BR)
_rv=unary_union([g.buffer(0) for g in C9['RIVS']]);_edge=STRtree([LineString(r.coords) for p in L.geoms for r in [p.exterior]]);L=L.difference(_rv);RV=[];RVT=STRtree(RV)
def near(p):
    if len(HT.query(p,predicate='dwithin',distance=2.5)) or len(BRT.query(p,predicate='dwithin',distance=7)): return None
    for i in BT.query(p,predicate='dwithin',distance=15.5):
        if nb[i]: return True
    for i in RT.query(p,predicate='dwithin',distance=14.5):
        if RD[i]['c'] in('main','street') : return True
    return False
S=3;new=[];where=[];tot=0
QW=5.6;PTN=[];RG9=STRtree(rg)
def off(l,d,side):                                        # the shore line moved inland by d, smooth
    n=max(4,int(l.length/1.5));P=np.array([l.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);T=np.gradient(P,axis=0);T/=np.maximum(1e-6,np.hypot(*T.T))[:,None];N=np.c_[-T[:,1],T[:,0]]*side;return P+N*d,T,N
def strip(m,side):
    """a walk of one width along the water. Both ends are round and carry a ramp down to the sand; only the edge at the sea is a wall"""
    sea,T,N=off(m,-.7,side);mid,_,_=off(m,QW/2-.7,side);c=LineString(mid).simplify(.08);body=c.buffer(QW/2,cap_style=1,quad_segs=6)
    wall=LineString(sea).simplify(.08);rp=[(*mid[0],math.atan2(-T[0][1],-T[0][0])),(*mid[-1],math.atan2(T[-1][1],T[-1][0]))];return body,c,wall,rp
def spur(p,used):                                         # a short paved way from the walk to the street
    P=Point(p);q=sorted((rg[i].distance(P),i) for i in RG9.query(P,predicate='dwithin',distance=32) if RD[i]['c']!='lane' or True)[:3]
    for d,i in q:
        if d<QW/2+.2: return None
        z=shapely.shortest_line(P,rg[i]);e=z.buffer(1.7,cap_style=2)
        if len(BT.query(e.buffer(.6),predicate='intersects')) or any(u.distance(z)<14 for u in used): continue
        used.append(z);v=np.array(z.coords[-1])-np.array(p);v=v/max(.1,np.hypot(*v))*.5;return LineString([p,tuple(np.array(z.coords[-1])+v)]).buffer(1.7,cap_style=2)
    return None
for p in L.geoms:
    for hi,ring in enumerate([p.exterior]+list(p.interiors)):
        if ring.length<120: continue
        l=LineString(ring.coords);n=int(l.length/S);_c=np.asarray(ring.coords)[:,:2];_d=np.r_[0,np.cumsum(np.hypot(*np.diff(_c,axis=0).T))];_s=np.arange(n)*S;XY=np.c_[np.interp(_s,_d,_c[:,0]),np.interp(_s,_d,_c[:,1])];_p=shapely.points(XY)
        _q=np.zeros(n,bool)
        for _T,_r in((BT,15.5),(RT,14.5)): _q[np.unique(_T.query(_p,predicate='dwithin',distance=_r)[0])]=True
        _q2=np.zeros(n,bool);_q2[np.unique(BT.query(_p,predicate='dwithin',distance=15.5)[0])]=True
        f=[near(_p[i]) if _q[i] else (None if False else False) for i in range(n)]
        if True in f:
            _se=np.zeros(n,bool);_se[np.unique(_edge.query(_p,predicate='dwithin',distance=170)[0])]=True;f=[v if _se[i] else (False if v else v) for i,v in enumerate(f)]
            for i in np.unique(np.r_[HT.query(_p,predicate='dwithin',distance=2.5)[0],BRT.query(_p,predicate='dwithin',distance=7)[0]]): f[i]=None
        if True not in f: continue
        o=next((i for i in range(n) if not f[i]),0);f=f[o:]+f[:o];i=0;runs=[]
        while i<n:
            if f[i]:
                j=i
                while j+1<n and f[j+1]: j+=1
                if runs and i-runs[-1][1]<=14 and None not in f[runs[-1][1]:i]: runs[-1][1]=j
                else: runs.append([i,j])
                i=j+1
            else: i+=1
        ccw=ring.is_ccw;side=1 if ccw==(hi==0) else -1
        for a,b in runs:
            if (b-a)*S<9: continue
            if (b-a)*S<60 and not any(_q2[(k+o)%n] for k in range(a,b+1)):                     # only the end of a street meets the water here: a street end is not a promenade
                e_=[RD[i] for i in RT.query(Point(XY[((a+b)//2+o)%n]),predicate='dwithin',distance=22)];z_=Point(XY[((a+b)//2+o)%n])
                if e_ and all(min(z_.distance(Point(r_['l'].coords[0])),z_.distance(Point(r_['l'].coords[-1])))<34 for r_ in e_): continue
            a=a-7 if a>7 and None not in f[max(0,a-7):a] else a-(1 if a else 0);b=b+7 if b+7<n and None not in f[b:b+8] else min(n-1,b+1)
            t=[tuple(XY[(k+o)%n]) for k in range(a,b+1)];m=LineString(t);m=m.simplify(.5)
            c=list(m.coords)
            for _ in range(2): c=[c[0]]+[q for u,v in zip(c,c[1:]) for q in((u[0]*.75+v[0]*.25,u[1]*.75+v[1]*.25),(u[0]*.25+v[0]*.75,u[1]*.25+v[1]*.75))]+[c[-1]]
            m=LineString(c);g,mid,wall,rp=strip(m,side);near_=[BL[i].buffer(1.6,join_style=2) for i in BT.query(g.buffer(2),predicate='intersects')]
            used=[];sp=[];k=0
            while k<=mid.length:
                u=spur(mid.interpolate(k).coords[0],used)
                if u is not None: sp.append(u);k+=42
                else: k+=6
            street=unary_union([rg[i] for i in RG9.query(g.buffer(5),predicate='intersects')])   # no sliver of grass between the walk and a pavement
            body=unary_union([g]+sp)
            if not street.is_empty: f_=unary_union([body,street.intersection(g.buffer(9))]).buffer(1.7).buffer(-1.7).difference(street);body=unary_union([body,f_.intersection(g.buffer(6))])
            if near_: body=body.difference(unary_union(near_))
            rv=[RV[i] for i in RVT.query(body,predicate='intersects')]
            if rv: rvu=unary_union(rv).buffer(.3);body=body.difference(rvu);wall=wall.difference(rvu)
            body=body.buffer(-.2).buffer(.2);us=[u for u in getattr(body,'geoms',[body]) if u.geom_type=='Polygon' and u.area>25]
            for u in us:
                w_=wall.intersection(u.buffer(.6));wl=[[(round(x,1),round(y,1)) for x,y in v.coords] for v in getattr(w_,'geoms',[w_]) if v.geom_type=='LineString' and v.length>2]
                new.append(dict(k='quay',us=1,shore=1,g=u.simplify(.08),wl=wl,rp=[(round(x,1),round(y,1),round(a,2)) for x,y,a in rp if u.distance(Point(x,y))<.5]))
            for h,k in enumerate(np.arange(9,mid.length-6,13)):
                p,q=mid.interpolate(k),mid.interpolate(k+1);a=math.atan2(q.y-p.y,q.x-p.x);x,y=p.x-math.sin(a)*side*1.9,p.y+math.cos(a)*side*1.9
                if any(z.distance(Point(x,y))<3 for z in used) or not any(u.contains(Point(x,y)) for u in us): continue
                PTN.append(('bench' if h%2 else 'lamp',x,y,a if h%2 else 0,1))
            tot+=m.length;where.append((round(m.length),*[round(v) for v in m.interpolate(.5,normalized=True).coords[0]]))
# an old platform of stone that was laid under a street or a house in the sea has land round it now
W['areas']=[a for a in W['areas'] if not a.get('shore')]+new;_u=unary_union([a['g'] for a in new]);shapely.prepare(_u);W['pts']=[p for p in W['pts'] if not _u.contains(Point(p[1],p[2]))]+PTN;
# a foot path down to the water stops at the walk; where a paved spur leads the same way it is not needed at all
_o=[];_gone=0
for r in W['roads']:
    if r['c'] in('path','trail','alley') and r['l'].intersects(_u) and not r.get('br'):
        d=r['l'].difference(_u);q=[v for v in getattr(d,'geoms',[d]) if v.geom_type=='LineString' and v.length>2.5]
        for v in q:
            if v.length<40 and not r.get('n') and v.distance(_u)<.6 and any(Point(e).distance(rg[i])<4 for e in(v.coords[0],v.coords[-1]) for i in RG9.query(Point(e),predicate='dwithin',distance=4)): _gone+=1;continue
            _o.append({**r,'l':v})
    else: _o.append(r)
_sf=[];_drop9=[v for r in W['roads'] for v in [r] if r not in _o] if 0 else []
_keep9=STRtree([r['l'] for r in _o])
for g in W['surf']['f']:
    if g.intersects(_u):
        for v in getattr(g.difference(_u),'geoms',[g.difference(_u)]):
            if v.geom_type=='Polygon' and v.area>3 and len(_keep9.query(v.buffer(-.6),predicate='intersects')): _sf.append(v)
    else: _sf.append(g)
W['surf']['f']=_sf
W['roads'][:]=_o;print('paths replaced by the spurs of a walk',_gone)
pickle.dump(W,open(F,'wb'));print('stone shores',len(where),'metres',round(tot),sorted(where,reverse=True)[:60])
