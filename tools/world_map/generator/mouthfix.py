# where fresh water runs into the sea (exec'd in export.py). River and sea become one water: the coast itself turns in along both banks,
# the river's own colour thins out along its course, and nothing (shore line, foam, bank, patch of colour) crosses the opening.
from shapely.ops import substring as _sub, linemerge as _lm
from shapely.strtree import STRtree
from shapely.geometry import MultiPolygon
_mp=[Point(b['m'][2:4]) for b in areas if b.get('m')]
areas[:]=[a for a in areas if a['k']!='shoal' or not any(a['g'].distance(p)<45 for p in _mp)]
areas[:]=[a for a in areas if a['k']!='sandbar' or not any(a['g'].distance(p)<130 for p in _mp) or int(a['g'].centroid.x*7+a['g'].centroid.y*3)%6==0]
# a little bar of sand off a coast where no water runs out any more goes, and the notch behind it is closed
_wa7=STRtree([a['g'] for a in areas if a['k'] in('water','canalw') and not a['g'].is_empty]);_dead7=[a for a in areas if a['k']=='sandbar' and a['g'].area<270 and not any(a['g'].distance(p)<130 for p in _mp) and not len(_wa7.query(a['g'].buffer(55),predicate='intersects'))]
if _dead7:
    _id7={id(a) for a in _dead7};areas[:]=[a for a in areas if id(a) not in _id7];_z7=unary_union([a['g'].centroid.buffer(75) for a in _dead7]);_l7=LAND.intersection(_z7.buffer(40));LAND=make_valid(unary_union([LAND,_l7.buffer(11).buffer(-11).intersection(_z7).buffer(.02)]));LAND=MultiPolygon([g for g in getattr(LAND,'geoms',[LAND]) if g.geom_type=='Polygon'])
print('sandbars without a brook gone',len(_dead7))
_BIG9=max(LAND.geoms,key=lambda g:g.area)
def _bandw(l,s0,s1,wf,n=2.):
    a=[];b=[];S=np.linspace(s0,s1,max(6,int((s1-s0)/n)))
    for s in S:
        p,q=l.interpolate(max(0,s-2)),l.interpolate(min(l.length,s+2));d=math.hypot(q.x-p.x,q.y-p.y) or 1;nx,ny=-(q.y-p.y)/d,(q.x-p.x)/d;c=l.interpolate(s);h=wf(s);h,h2=h if isinstance(h,tuple) else (h,h);a.append((c.x+nx*h,c.y+ny*h));b.append((c.x-nx*h2,c.y-ny*h2))
    return make_valid(Polygon(a+b[::-1])).buffer(0)
def _wid(P,l,s):                              # half-width of the water P across l at s
    p,q=l.interpolate(max(0,s-3)),l.interpolate(min(l.length,s+3));d=math.hypot(q.x-p.x,q.y-p.y) or 1;nx,ny=-(q.y-p.y)/d,(q.x-p.x)/d;c=l.interpolate(s);x=LineString([(c.x-nx*260,c.y-ny*260),(c.x+nx*260,c.y+ny*260)]).intersection(P)
    g=[u for u in getattr(x,'geoms',[x]) if u.length>0 and u.distance(c)<1];return g[0].length/2 if g else None
def _widlr(P,l,s):                            # the same, for each bank by itself
    p,q=l.interpolate(max(0,s-1.5)),l.interpolate(min(l.length,s+1.5));d=math.hypot(q.x-p.x,q.y-p.y) or 1;nx,ny=-(q.y-p.y)/d,(q.x-p.x)/d;c=l.interpolate(s);o=[]
    for e in(1,-1):
        x=LineString([(c.x,c.y),(c.x+nx*260*e,c.y+ny*260*e)]).intersection(P);g=[u for u in getattr(x,'geoms',[x]) if u.length>0 and u.distance(c)<.3];o.append(g[0].length if g else None)
    return o
def _ext(l,d):                                # the centre line carried on straight out to sea
    a,b=l.interpolate(max(0,l.length-14)),l.interpolate(l.length);n=math.hypot(b.x-a.x,b.y-a.y) or 1;return LineString(list(l.coords)+[(b.x+(b.x-a.x)/n*d,b.y+(b.y-a.y)/n*d)])
CUTS=[];SEAM=[]                                       # (fading piece, gradient, kind, opening x y r)
def open_mouth(P,l,s0,kind,w=None,Lf=None):
    """P water polygon, l centre line running out to sea, s0 where it meets the old coast. returns the part of P that keeps its full colour"""
    global LAND
    w=w or _wid(P,l,max(0,s0-30)) or 3.;w=float(np.clip(w,1.2,60));Lf=Lf or float(np.clip(w*3.2,20,150));Lw=float(np.clip(w*2.4,16,110));l=_ext(l,60+w*5)
    ws=[(_wid(P,l,s) or w) for s in np.linspace(max(0,s0-Lf-Lw),s0-4,9)];ws=[min(v,w*2.6) for v in ws];hw=lambda s:float(np.interp(s,np.linspace(max(0,s0-Lf-Lw),s0-4,9),ws))
    a=max(0,s0-Lf-Lw);c=max(1,s0-Lf);sm=np.arange(a,c+.01,min(2.,max(.4,(c-a)/12)));lr=[_widlr(P,l,s) for s in sm];lr=np.array([[v if v is not None and v<w*2.6 else hw(s) for v in t] for s,t in zip(sm,lr)])
    def hb(s,k=1.):                           # each bank follows the stream exactly up to c, then eases into the smooth funnel
        if s<=c: return tuple(float(np.interp(s,sm,lr[:,i]))*k for i in(0,1))
        u=np.clip((s-c)/(Lf*.45),0,1);u=u*u*(3-2*u);return tuple((float(lr[-1,i])*(1-u)+hw(s)*u)*k for i in(0,1))
    fl=lambda s:1+1.1*np.clip((s-(s0-Lf*.7))/(Lf*.7+w),0,1.3)**2          # banks open like a trumpet
    cut=_bandw(l,a,s0+w*2.5+16,lambda s:hb(s,float(np.clip((s-a)/max(1,(c-a)*.8),0.02,1)**1.3*fl(s))),1. if w<8 else 2)
    if kind=='water': CUTS.append(cut)
    q=l.interpolate(s0);R=max(26,w*4.2);zone=q.buffer(R);LD=LAND.difference(cut);r=float(np.clip(w*1.1,3.5,34));near=LD.intersection(q.buffer(R*2.2))
    tip=near.difference(near.buffer(-r,quad_segs=12).buffer(r*1.01,quad_segs=12));tip=[u for u in getattr(tip,'geoms',[tip]) if u.geom_type=='Polygon' and u.area>.3 and zone.contains(u.representative_point()) and u.distance(cut)<r*2]
    if tip: LD=LD.difference(unary_union(tip).buffer(.03))                    # the two corners become round points
    LAND=make_valid(unary_union([g for g in getattr(LD,'geoms',[LD]) if g.geom_type=='Polygon' and (g.area>400 or not g.intersects(zone.buffer(5)))]))
    e=s0+w*.15+1;f=_bandw(l,max(0,c-6),e+3,lambda s:(hw(s)+3+w*.2)*(1+4*np.clip((s-c)/max(1,e-c),0,1)**1.3),1.5 if w<8 else 3)
    g0,g1=l.interpolate(c+2),l.interpolate(e);keep=P.difference(_bandw(l,c,l.length-1,lambda s:hw(s)*2.2+20,3));ks=[u for u in getattr(keep,'geoms',[keep]) if u.geom_type=='Polygon' and u.area>2]
    bank=LineString([l.interpolate(s) for s in np.arange(max(0,c-8),e,3)]);SEAM.append(dict(g=f,m=(g0.x,g0.y,g1.x,g1.y),k=kind,q=(q.x,q.y,max(16,w*2.6+9)),i=len(SEAM)))
    return ks
def _coastat(l,L0):                           # how far along l the old coast is
    x=l.intersection(L0.boundary);c=[l.project(Point(v)) for u in getattr(x,'geoms',[x]) for v in getattr(u,'coords',[])];return max(c) if c else l.length
_L0=LAND
_new=[]
for a in areas:                                # small streams
    if a['k']=='water' and a.get('m'):
        b=min((l for l in lines if l['k']=='brook'),key=lambda l:l['l'].distance(Point(a['m'][2:4]))+Point(a['m'][2:4]).distance(Point(l['l'].coords[-1])));l=b['l']
        if a.get('cl') is not None: l=a['cl']                       # a drain that comes out on a beach carries its own middle line
        elif l.intersection(a['g']).length<a['g'].length*.2:          # the end of a field drain: no brook of its own, its middle runs along the little pool on the beach
            q_=a['g'].minimum_rotated_rectangle.exterior.coords;e_=sorted(((math.dist(q_[i],q_[i+1]),i) for i in range(2)));i_=e_[0][1];h_=lambda i:((q_[i%4][0]+q_[(i+1)%4][0])/2,(q_[i%4][1]+q_[(i+1)%4][1])/2);u_,v_=h_(i_),h_(i_+2);l=LineString([u_,v_] if math.dist(v_,a['m'][2:4])<math.dist(u_,a['m'][2:4]) else [v_,u_])
        ks=open_mouth(a['g'],l,min(l.length,_coastat(l,_L0)),'water',w=a.get('hw') or _wid(a['g'],l,max(1,l.length-75)) or 1.6);a.pop('m')
        a['g']=unary_union(ks) if ks else Polygon()
for a in [a for a in areas if a['k']=='canalw' and a.get('cl') is not None]:
    l=a['cl'];ks=open_mouth(a['g'],l,_coastat(_sub(l,0,l.length),_L0),'canalw',w=12.5,Lf=62);a['g']=unary_union(ks)
    if a.get('cl2') is not None: ks=open_mouth(a['g'],a['cl2'],_coastat(a['cl2'],_L0),'canalw',w=12.5,Lf=62);a['g']=max(getattr(unary_union(ks),'geoms',[unary_union(ks)]),key=lambda g:g.area)
_RK={}
for m in MOUTHS: _RK[m['i']]=open_mouth(RIVS[m['i']],m['l'],m['s0'],'river',w=m['w']*.62,Lf=float(np.clip(m['w']*2.6,60,190)))
LAND=make_valid(LAND.buffer(.05).buffer(-.05));LAND=unary_union([g for g in getattr(LAND,'geoms',[LAND]) if g.geom_type=='Polygon'])
# walls of canals and moats: only where there is ground behind them, never across the water
_LB=LAND.buffer(2.5);_allw=unary_union(RIVS+[LAKES]).buffer(.5)
for a in areas:
    if a['k'] in('canalw','moat'):
        fw=[s['g'] for s in SEAM if s['k']=='canalw'];full=unary_union([a['g']]+[f.difference(LAND.intersection(f.envelope.buffer(9))) for f in fw if a['k']=='canalw' and f.distance(a['g'])<2]).buffer(1.2).buffer(-1.2)
        if a['k']=='canalw':
            ed=unary_union([LineString(u_.exterior.coords) for u_ in getattr(full,'geoms',[full]) if u_.area>20]).intersection(_LB).difference(_allw);ends=[(s['m'][2],s['m'][3]) for s in SEAM if s['k']=='canalw'];ed=ed.intersection(a['g'].buffer(9));ed=ed.difference(unary_union([Point(p).buffer(26) for p in ends]))
        else: ed=unary_union([LineString(r.coords) for u in getattr(full,'geoms',[full]) for r in [u.exterior,*u.interiors]]).difference(_allw)
        ed=_lm(ed) if ed.geom_type=='MultiLineString' else ed;cc=full
        for u in getattr(ed,'geoms',[ed]):
            if u.length>4:                    # water always on the right-hand side of the line
                p,q=u.interpolate(u.length/2-.5),u.interpolate(u.length/2+.5);n=Point((p.x+q.x)/2-(q.y-p.y),(p.y+q.y)/2+(q.x-p.x));lines.append(dict(k='cwall',l=u if cc.contains(n) else LineString(list(u.coords)[::-1])))
print('mouths opened',len(SEAM),{k:sum(s['k']==k for s in SEAM) for k in('river','water','canalw')})

# whatever stood on ground that the water has now taken goes too
_gone=_L0.intersection(unary_union([Point(z['q'][:2]).buffer(z['q'][2]*5+60) for z in SEAM])).difference(LAND);_gt=STRtree([u for u in getattr(_gone,'geoms',[_gone]) if u.geom_type=='Polygon' and u.area>3 and not u.buffer(-.35).is_empty]);_gg=_gt.geometries
def _sunk(x,y,r=1.2): p=Point(x,y).buffer(r);return any(_gg[i].intersects(p) for i in _gt.query(p))
