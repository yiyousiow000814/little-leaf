# water for the fields: taken from a river, brook or pond, carried in an even main canal, shared out through sluices and small ditches, and led away again (exec'd at the end of fields.py)
from skimage.graph import MCP_Geometric
_ir=rng_(4411);_IS=12;_iN,_iM=H[::2,::2].shape;_ih=ndi.gaussian_filter(H,1.5)[::2,::2]
def _ras(gs,v=1,w=0):
    im=Image.new('L',(_iM,_iN),0);d=ImageDraw.Draw(im)
    for g in gs:
        for u in getattr(g,'geoms',[g]):
            if u.geom_type=='Polygon' and not u.is_empty: d.polygon([(x/_IS,y/_IS) for x,y in u.exterior.coords],fill=1,outline=1)
            elif u.geom_type=='LineString': d.line([(x/_IS,y/_IS) for x,y in u.coords],fill=1,width=w)
    return np.asarray(im)>0
_brl=[l['l'] for l in lines if l['k']=='brook'];_fresh=[LAKES]+RIVS+[l.buffer(2) for l in _brl];_src=_ras(_fresh);_sea=(Z['sd'][::2,::2][:_iN,:_iM]>0)
_solid=_ras([b['g'].buffer(9) for b in blds]+[a['g'] for a in areas if a['k'] in('yard','court_d','plaza','plaza_d','schoolyard','asphalt','lawn','saltpan','cemetery','track')]+[r['l'].buffer(4) for r in rails]);_town=_ras([p.hull.buffer(12) for p in PL.values()]+[_TW]);_soft=_ras([a['g'] for a in areas if a['k'] in('wheat','veg','green','flower','orch','fallow','terr1','terr2','terr3','vine','pasture')])|_ras([a['g'] for a in areas if a['k'] in('palmgrove','tea','teab')]);_soft2=_ras([a['g'] for a in areas if a['k'] in('palmgrove','tea','teab','vine')]);_rdr=_ras([r['l'] for r in roads if r['c'] not in('trail','ghost')],w=1)
_ic=1+_solid*400.+_town*30.+_soft*11.+_soft2*30.+_rdr*2.+SLOPE[::2,::2][:_iN,:_iM]*9;_ic[_sea]=60
def _lead(p,ok,maxc,up):                     # way from p to the best water: `up` = the water has to lie higher than p
    j,i=int(p[1]/_IS),int(p[0]/_IS);y0,y1,x0,x1=max(0,j-230),min(_iN,j+230),max(0,i-230),min(_iM,i+230);z=_ih[j,i];sub=_ic[y0:y1,x0:x1]+(np.maximum(0,(z-_ih[y0:y1,x0:x1]) if up else (_ih[y0:y1,x0:x1]-z))*1.6);m=MCP_Geometric(sub);cum,_=m.find_costs([(j-y0,i-x0)])
    t=ok[y0:y1,x0:x1]&((_ih[y0:y1,x0:x1]>z-2.5) if up else (_ih[y0:y1,x0:x1]<z+.8));c=np.where(t,cum,1e9);k=np.unravel_index(c.argmin(),c.shape)
    if c[k]>maxc: return None
    q=[((b+x0)*_IS+6,(a+y0)*_IS+6) for a,b in m.traceback(k)];q[0]=p;co=np.array(q,float)
    if len(co)>5: g=np.stack([ndi.gaussian_filter1d(co[:,i_],2,mode='nearest') for i_ in(0,1)],1);g[0]=co[0];g[-1]=co[-1];co=g[::2] if len(g)%2 else np.vstack([g[::2],g[-1:]])
    e=Point(co[-1]);w_=min((f for f in _fresh+([Polygon(o) for o in()]) if not f.is_empty),key=lambda f:f.distance(e)) if ok is _src else None
    if w_ is not None and w_.distance(e)<40:
        bd=min(_brl,key=lambda l:l.distance(e)) if _brl and min(l.distance(e) for l in _brl)<25 else None;z_=bd.interpolate(bd.project(e)) if bd is not None else w_.boundary.interpolate(w_.boundary.project(e));co=np.vstack([co[:-1],[(z_.x,z_.y)]])
    co=[tuple(v) for v in co]
    if len(co)<2 or LineString(co).length<2: return None
    return LineString(smooth(co,3) if len(co)>3 else co).simplify(.5)
IRR=[];_cut=[];ALLD=LineString()
def ALLD_(g):
    global ALLD
    ALLD=unary_union([ALLD,g])
def _ln(k,l,m=0):
    if l is not None and l.length>1.5: lines.append(dict(k=k,l=l));_cut.append(l.buffer(dict(canal=3.2,drain=2.3,ditch=1.7,notch=0)[k]+m)) if k!='notch' else None
def _reservoir(p,name=None):                 # a village pond with a treadle pump, where no stream is near enough
    for d in range(0,160,8):
        for a in np.arange(0,6.28,.4):
            q=(p[0]+d*math.cos(a),p[1]+d*math.sin(a));g=affinity.translate(ell(0,0,27,18,22,a,.1,int(p[0])%99),*q);h=g.buffer(5)
            if g.distance(Point(p))<5 or WP.intersects(h) or not LP.contains(h) or slp(*q)>.2 or any(b['g'].intersects(h) for b in blds if math.dist(b['parts'][0][:2],q)<70) or any(r['l'].intersects(h) for r in roads if r['c']!='trail'): continue
            area('water',g);_cut.append(h);[pt('reeds',*off(*q,t,24+2*math.cos(2*t),0),0,1.1) for t in(.3,1.4,3,4.4,5.3)];pt('pondpump',*off(*q,math.atan2(p[1]-q[1],p[0]-q[0]),24,0),0,1.1);RES.append(h);return g
    return None
def supply(p,tail,name=''):
    """bring water to p, take it away from tail"""
    s=_lead(p,_src,420,1);src='stream'
    if s is None:
        g=_reservoir(p);src='pond'
        if g is not None: e=g.exterior.interpolate(g.exterior.project(Point(p)));s=LineString([p,((p[0]+e.x)/2+2,(p[1]+e.y)/2-2),(e.x,e.y)])
    if s is not None: _ln('canal',s);e=s.interpolate(max(0,s.length-9));z=s.interpolate(max(0,s.length-12));pt('sluice',e.x,e.y,math.atan2(e.y-z.y,e.x-z.x),1.1);IRR.append(s)
    o=_lead(tail,_src|_sea,520,0) if tail else None
    if o is not None: _ln('drain',o);IRR.append(o)
    print('water',name,src,round(s.length) if s is not None else None,'out',round(o.length) if o is not None else None)
def _cross(l,k,w):                           # a sluice where a branch leaves, planks where people step over
    pass
# ---- the block farms: main canal beside a farm track, a ditch down the middle of every row of blocks
def blockwater(D):
    acc,use_,cx,cy,ang,name=D
    if not use_: return
    served=set();first=True
    for _round in range(60):
        left={k:v for k,v in use_.items() if k not in served}
        if len(left)<(1 if first else 3): break
        got=_mainline(left,use_,cx,cy,ang,name if first else name+' +')
        if got is None: break
        served|=got;first=False
def _mainline(left,use_,cx,cy,ang,name):
    P_=lambda i,j,du=0,dv=0:off(cx,cy,ang,i*(BW+GP)+du,j*(BH+GP)+dv)
    U=unary_union([u.buffer(4.5) for u in use_.values()]).buffer(.1);obs=unary_union([b['g'].buffer(3) for b in blds if b['g'].distance(U)<5]+[g.buffer(1) for g in getattr(WATER,'geoms',[WATER]) if g.distance(U)<5]+[l.buffer(2) for l in _brl if l.distance(U)<5])
    V=U.difference(obs);best=None
    js=sorted({j for _,j in left})
    for i in range(min(i for i,_ in left)-1,max(i for i,_ in left)+1):      # the column gap that serves most blocks
        l=LineString([P_(i,js[0],BW/2+GP/2+5.2,-BH/2),P_(i,js[-1],BW/2+GP/2+5.2,BH/2)]).intersection(V);g=max((g for g in getattr(l,'geoms',[l]) if g.geom_type=='LineString'),key=lambda g:g.length,default=None)
        if g is not None and g.length>90:
            sc=g.length+160*sum(1 for (a,b) in left if abs(a-i-.5)<2.6 and g.distance(use_[a,b])<620)
            if best is None or sc>best[0]: best=(sc,i,g)
    if best is None: return None
    _,i0,M=best;got={k for k in left if abs(k[0]-i0-.5)<1 and left[k].distance(M)<20};n0_=len(lines)
    if not got: return None
    if ALLD.buffer(9).intersection(M).length>60: return got
    a,b=M.coords[0],M.coords[-1];M=LineString([a,b]) if hz(*a)>=hz(*b) else LineString([b,a]);_ln('canal',M);n=0
    for j in js:                             # laterals both ways from the canal
        for sd in(1,-1):
            c=M.intersection(LineString([P_(i0,j,-9e2,0),P_(i0,j,9e2,0)]))
            if c.is_empty: continue
            c=c.centroid;l=LineString([(c.x,c.y),off(c.x,c.y,ang,sd*BW*2.6,0)]).intersection(V.union(Point(c).buffer(8)));g=min((g for g in getattr(l,'geoms',[l]) if g.geom_type=='LineString'),key=lambda g:g.distance(c),default=None)
            if g is None or g.distance(c)>1 or g.length<40: continue
            co=list(g.coords);co=co if Point(co[0]).distance(c)<Point(co[-1]).distance(c) else co[::-1];L=max(co,key=lambda q:Point(q).distance(c));m_=[(co[0][0]+(L[0]-co[0][0])*t,co[0][1]+(L[1]-co[0][1])*t) for t in np.linspace(0,1,max(3,int(g.length/70)))];m_=[m_[0]]+[off(*q,ang,0,_ir.uniform(-.5,.5)) for q in m_[1:]]
            g=LineString(m_);got|={k for k,v in left.items() if v.intersection(g).length>40};
            if ALLD.intersection(g.buffer(3)).length>20: continue
            ALLD_(g);_ln('ditch',g);n+=1;pt('sluice',*off(c.x,c.y,ang,sd*3.4,0),ang,.62)
            for t in np.arange(26,g.length-8,_ir.uniform(29,37)):
                q=g.interpolate(t);
                for e in(1,-1):
                    z=off(q.x,q.y,ang,0,e*4.2)
                    if U.contains(Point(z)): lines.append(dict(k='notch',l=LineString([(q.x,q.y),z])))
            for t in np.arange(70,g.length-20,150): q=g.interpolate(t);pt('plank',q.x,q.y,ang,.8)
    for t in np.arange(60,M.length-10,120): q=M.interpolate(t);pt('plank',q.x,q.y,ang+1.5708,1.25)
    supply(M.coords[0],M.coords[-1],name);_brl.append(M);_src[:]|=_ras([M.buffer(2)]);return got or None
# ---- rice: small ponds with curved bunds, stepping down the slope
RICE=[]
def _clearway(q,F_):
    p=Point(q);z=min((g['l'].interpolate(g['l'].project(p)) for g in roads if g['c'] in('hw','rural','lane','street')),key=lambda z:z.distance(p));return LineString([(z.x,z.y),q]).intersection(F_).length<4
def rice(name,x,y,L,W,ang=None,seed=1,rows=None,shrub='round'):
    r=rng_(seed)
    if ang is None:
        gx=hz(x+60,y)-hz(x-60,y);gy=hz(x,y+60)-hz(x,y-60);ang=math.atan2(-gy,-gx)-math.pi/2 if math.hypot(gx,gy)>.6 else 0.
    big=affinity.translate(affinity.rotate(ell(0,0,L/2,W/2,14,0,.17,seed),math.degrees(ang),origin=(0,0)),x,y).buffer(16).buffer(-32).buffer(16);ob=unary_union([b['g'].buffer(10) for b in blds if b['g'].distance(big)<20]+[q['l'].buffer(q['w']/2+4) for q in roads if q['c']!='ghost' and q['l'].distance(big)<10]+[q['l'].buffer(8) for q in rails if q['l'].distance(big)<10]+[a_['g'].buffer(3) for a_ in areas if a_['k'] not in('urban','glade') and a_['g'].distance(big)<5]+[g.buffer(2) for g in RES if g.distance(big)<5]+[l.buffer(5) for l in _brl if l.distance(big)<9]+[g.buffer(12) for g in getattr(WATER,'geoms',[WATER]) if g.distance(big)<14])
    F_=big.difference(ob).intersection(LAND.buffer(-45)).buffer(-8).buffer(8);F_=max(getattr(F_,'geoms',[F_]),key=lambda g:g.area)
    if F_.area<9000: print('rice: no room',name);return
    c_=F_.centroid;x,y=c_.x,c_.y;sl=max(.004,abs(hz(*off(x,y,ang,0,W*.3))-hz(*off(x,y,ang,0,-W*.3)))/(W*.6));dv=max(15,min(30,1.5/sl));ph=[r.uniform(0,6) for _ in range(4)]
    wob=lambda u,v:7*math.sin(u*.017+ph[0]+v*.006)+3.6*math.sin(u*.041+ph[1]+v*.017)+1.4*math.sin(u*.09+ph[2])
    Pt=lambda u,v:off(x,y,ang,u,v+wob(u,v));N=int(W/2/dv)+2;area('farm',F_.simplify(.6));vs=[0.]
    v=-W/2;vs=[v]
    while v<W/2: v+=dv*r.uniform(.8,1.22);vs.append(v)
    gap=66;cor=[-L/2-30+i*gap+r.uniform(-9,9) for i in range(int(L/gap)+3)];cl=lambda i,v:cor[i]+5*math.sin(v*.03+i*1.7)+2*math.sin(v*.08+i);n=0
    for j in range(len(vs)-1):
        for i in range(len(cor)-1):
            a0,a1=cl(i,vs[j])+2.1,cl(i+1,vs[j])-2.1;b0,b1=cl(i,vs[j+1])+2.1,cl(i+1,vs[j+1])-2.1;m=[0,r.uniform(.4,.6),1] if r.random()<.62 else [0,1]
            for s0,s1 in zip(m,m[1:]):
                top=[Pt(a0+(a1-a0)*t,vs[j]+.45) for t in np.linspace(s0,s1,9)];bot=[Pt(b0+(b1-b0)*t,vs[j+1]-.45) for t in np.linspace(s0,s1,9)][::-1];g=Polygon(top+bot).buffer(0).buffer(-3.0).buffer(2.45)
                g=g.intersection(F_.buffer(-2.5)).buffer(-1.6).buffer(1.6)
                for u in _polys(g):
                    if u.area>110: area(r.choice(('paddy','paddy','paddy','paddyg','paddyw','paddyw')),u.simplify(.12),a=ang+r.uniform(-.06,.06),fd=1);n+=1
    FB=F_.buffer(-1);top=[];bott=[]
    for u in np.arange(-L/2,L/2+1,8):        # contour canal along the upper rim, collecting drain along the lower rim
        l=LineString([Pt(u,-W),Pt(u,W)]).intersection(F_)
        if l.is_empty or l.length<20: continue
        q=[c for g in getattr(l,'geoms',[l]) for c in g.coords];k=sorted(q,key=lambda c:(c[1]-y)*math.cos(ang)-(c[0]-x)*math.sin(ang));top.append(k[0]);bott.append(k[-1])
    sm_=lambda q:LineString(smooth([tuple(v) for v in np.stack([ndi.gaussian_filter1d(np.array(q)[:,i],1.6,mode='nearest') for i in(0,1)],1)[::2]],4)).simplify(.4);T,B=sm_(top),sm_(bott);_ln('canal',T);_ln('drain',B)
    vv=lambda p:(p[1]-y)*math.cos(ang)-(p[0]-x)*math.sin(ang)
    for i in range(len(cor)):
        l=LineString([Pt(cl(i,v),v) for v in np.arange(-W/2-30,W/2+31,7)])
        a,b=l.intersection(T),l.intersection(B)
        if a.is_empty or b.is_empty: continue
        s0,s1=sorted((l.project(a.centroid),l.project(b.centroid)));from shapely.ops import substring
        feed=i%2==0;g=substring(l,s0 if feed else s0+16,s1-14 if feed else s1)
        if g.length<20: continue
        _ln('ditch',g);q=g.interpolate(2.6 if feed else g.length-2);pt('sluice',q.x,q.y,ang+1.5708,.6)
        for j in range(len(vs)-1):
            m=(vs[j]+vs[j+1])/2;p=Pt(cl(i,m),m)
            if g.distance(Point(p))<1.2:
                for e in(-1,1):
                    if r.random()<.85: lines.append(dict(k='notch',l=LineString([p,Pt(cl(i,m)+e*3.4,m+.3)])))
                if j%4==1: pt('plank',*off(*p,ang,0,dv*.3),ang,.8)
    for t in np.arange(30,T.length,95): q=T.interpolate(t);w_=T.interpolate(t+2);pt('plank',q.x,q.y,math.atan2(w_.y-q.y,w_.x-q.x),1.2)
    for _ in range(5):                       # someone at work, birds in the water, a hut for the tools
        q=Pt(r.uniform(-L*.35,L*.35),r.uniform(-W*.3,W*.3))
        if F_.buffer(-6).contains(Point(q)): [pt('egret',q[0]+r.uniform(-8,8),q[1]+r.uniform(-6,6),r.uniform(0,6),1) for _ in range(r.randint(2,5))]
    for d,s_ in [(d,s_) for d in range(10,70,8) for s_ in np.arange(0,1,.04)]:
        e_=F_.exterior.interpolate(s_,normalized=True);t_=math.atan2(e_.y-y,e_.x-x);q=(e_.x+d*math.cos(t_),e_.y+d*math.sin(t_));h=rect(*q,9,7,ang)
        if not blocked(h.buffer(2),.4) and not OCC.hit(h) and T.distance(h)>5 and _clearway(q,F_): bld([(*q,8,6,ang,'thatch' if shrub=='palm' else 'gable','#a57c55')],'shed')['use']='放农具的草棚';pt('cart',*off(*q,ang,8,1),ang);wayto(*off(*q,ang,-6,0),700);break
    a,b=T.coords[0],T.coords[-1];hi,lo=(a,b) if hz(*a)>=hz(*b) else (b,a);c,d_=B.coords[0],B.coords[-1];out=c if hz(*c)<hz(*d_) else d_
    _soft[:]|=_ras([F_.buffer(-10)]);_ic[_ras([F_.buffer(-10)])]+=25;supply(hi,out,name);RICE.append(F_);_cut_r=F_;print('rice',name,'ponds',n,'ha',round(F_.area/1e4,1))
    return F_
