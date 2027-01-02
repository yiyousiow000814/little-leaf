# small streams that follow the real fall of the ground (exec'd in build2.py before the houses are placed)
from shapely.ops import substring
import wl as _w0;_band=_w0._band;_RW=_w0._RW
MOUTH2=[];SRC9=[(h['p'][0],math.atan2(h['p'][3][1]-h['p'][0][1],h['p'][3][0]-h['p'][0][0]),1.2,LineString(h['p'])) for h in HEADS]
_COAST=unary_union([g.exterior for g in getattr(LAND,'geoms',[LAND])]);_AX=[LineString(p) for p,_ in WAT['rl']];_BIG=[(g,(_AX[i] if i!=0 else None)) for i,g in enumerate(RIVS)]+[(g,None) for g in getattr(LAKES,'geoms',[LAKES])]
def _brooks():
    q=3;cs=6*q;h=ndi.gaussian_filter(H,2.5)[::q,::q].astype(np.float64);N,M_=h.shape
    from PIL import ImageDraw
    def ras(gs,w=0):
        im=Image.new('L',(M_,N),0);d=ImageDraw.Draw(im)
        for g in gs:
            for u in getattr(g,'geoms',[g]):
                if u.geom_type=='Polygon': d.polygon([(x/cs,y/cs) for x,y in u.exterior.coords],fill=1,outline=1)
                elif u.geom_type=='LineString': d.line([(x/cs,y/cs) for x,y in u.coords],fill=1,width=w)
        return np.asarray(im)>0
    sd=Z['sd'][::q,::q][:N,:M_];wet=(sd>0)|ras([LAKES]+RIVS)
    built=ras(KEEP9+[p.hull.buffer(40) for p in PL.values()]+[box(OX-40,OY-40,OX+2040,OY+1540)]+[Point(p).buffer(290) for p in hc.values()]+[b['g'].buffer(24) for b in blds]+[g.buffer(20) for g in RES[-VN_:]])
    h=h+built*400+ras([r['l'] for r in roads if r.get('isl')]+[r['l'] for r in rails],2)*4.
    par=np.full(N*M_,-1,np.int64);seen=wet.copy();hp=[];order=[]
    ed=ndi.binary_dilation(seen)&seen
    for j,i in zip(*np.nonzero(ndi.binary_erosion(seen)^seen)): hp.append((h[j,i],j*M_+i))
    heapq.heapify(hp);D8=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]
    while hp:
        z,k=heapq.heappop(hp);j,i=divmod(k,M_)
        if not wet[j,i]: order.append(k)
        for a,b in D8:
            y,x=j+a,i+b
            if 0<=y<N and 0<=x<M_ and not seen[y,x]: seen[y,x]=True;par[y*M_+x]=k;heapq.heappush(hp,(max(h[y,x],z+1e-4*(1.4 if a and b else 1)),y*M_+x))
    acc=(1-Z['des'][::q,::q][:N,:M_].clip(0,1)*.97).ravel().astype(np.float64)*(cs*cs/1e6)
    for k in reversed(order): 
        if par[k]>=0: acc[par[k]]+=acc[k]
    W_=wet.ravel();des=Z['des'][::q,::q][:N,:M_].ravel();B_=built.ravel();st=(acc>.20)&~W_&(des<.3);up=np.zeros(N*M_,np.int32)
    for k in np.nonzero(st)[0]:
        if par[k]>=0: up[par[k]]+=1
    used=set();n=0;L=0
    def _len(k):
        c=0
        while k>=0 and not W_[k]: c+=1;k=par[k]
        return c
    got=[]
    for k in sorted(np.nonzero(st&(up==0))[0],key=lambda k:-_len(k)):
        c=[];a=[]
        while k>=0:
            c.append(((k%M_)*cs+3,(k//M_)*cs+3));a.append(acc[k])
            if W_[k] or k in used or des[k]>.3: break
            used.add(k);k=par[k]
        if len(c)<9: continue
        near=None                     # a side stream joins as soon as it comes close, instead of running beside the larger one
        for i in range(4,len(c)):
            p_=Point(c[i]);b_=min(got,key=lambda l:l.distance(p_)) if got else None
            if b_ is not None and b_.distance(p_)<40: q_=b_.interpolate(b_.project(p_)+18);c=c[:i-1]+[(q_.x,q_.y)];a=a[:i];near=1;break
        if len(c)<9: continue
        co=np.array(c);g=np.stack([ndi.gaussian_filter1d(co[:,0]+9*np.sin(np.arange(len(co))*.55+co[0,0]),1.7,mode='nearest'),ndi.gaussian_filter1d(co[:,1]+9*np.cos(np.arange(len(co))*.47+co[0,1]),1.7,mode='nearest')],1);g[-1]=co[-1];w=np.clip(1.3+2.6*np.sqrt(np.minimum(a,3)),1.6,5.4)
        p=LineString(smooth([tuple(v) for v in g],3));wl_=float(w[-1]);S_=np.linspace(0,p.length,len(w));w_at=lambda s:float(np.interp(s,S_,w))*min(1,.35+s/70)
        # ---- how it ends: leaning into the larger water, or opening onto the shore
        big=[(R9.distance(p.interpolate(p.length)),R9,q9) for R9,q9 in _BIG]+[(l.distance(p.interpolate(p.length)),l,l) for l in got];sea_=_COAST.distance(Point(p.coords[-1]));d0,T_,ax=min(big,key=lambda z:z[0]);m_=None
        if sea_<min(45,d0):
            s1=p.length
            for s in np.arange(p.length*.3,p.length,4):
                if not LAND.contains(p.interpolate(s)): s1=s;break
            s2=max(0,s1-55);b=p.interpolate(s2);u=p.interpolate(min(p.length,s2+6));u=np.array([u.x-b.x,u.y-b.y]);u/=np.hypot(*u)+1e-9;q=_COAST.interpolate(_COAST.project(p.interpolate(s1)));v=np.array([q.x-b.x,q.y-b.y]);dl=np.hypot(*v)+1e-9;v/=dl;e=np.array([q.x,q.y])+v*9;B=np.array([b.x,b.y]);T=np.linspace(0,1,16)[1:,None];Q=(1-T)**2*B+2*(1-T)*T*(B+u*dl*.45)+T**2*e
            P=[c_ for c_ in substring(p,0,s2).coords]+[tuple(v_) for v_ in Q];l=LineString(P);D=l.length;SS=np.array([l.project(Point(c_)) for c_ in P]);t9=np.clip((SS-(D-62))/62,0,1);W9=np.array([w_at(s) for s in SS])*(1+2.8*t9**2)+3.2*t9**2;m_=(*l.interpolate(max(0,D-17)).coords[0],*l.interpolate(D).coords[0]);MOUTH2.append((q.x,q.y,math.atan2(v[1],v[0]),wl_))
        else:
            near=T_ if T_.geom_type!='LineString' else T_.buffer(1.5);R0=20 if T_.geom_type!='LineString' else 15;s1=p.length
            for s in np.arange(min(40,p.length*.4),p.length,3):
                if near.distance(p.interpolate(s))<R0+wl_: s1=s;break
            b=p.interpolate(max(0,s1-2));u=p.interpolate(max(0,s1-8));u=np.array([b.x-u.x,b.y-u.y]);u/=np.hypot(*u)+1e-9;B=np.array([b.x,b.y])
            if ax is not None:           # running water: join at a slant, a little way downstream
                k9=ax.project(b);f=ax.interpolate(min(ax.length,k9+7));h_=ax.interpolate(min(ax.length,k9)-1 if k9+7>=ax.length else k9);v=np.array([f.x-h_.x,f.y-h_.y]);v/=np.hypot(*v)+1e-9;X9=ax.interpolate(min(ax.length-1,k9+R0*.9+wl_));tg=near.exterior if near.geom_type=='Polygon' else near;q=near.boundary.interpolate(near.boundary.project(Point((X9.x+(b.x-h_.x)*.5,X9.y+(b.y-h_.y)*.5))));n9=np.array([X9.x-q.x,X9.y-q.y]);n9/=np.hypot(*n9)+1e-9;e=np.array([q.x,q.y])+n9*(2.5 if T_.geom_type!='LineString' else .8)+v*(2 if T_.geom_type!='LineString' else .5);c2=e-(v*.8+n9*.6)*12
                CONF.append((float(q.x),float(q.y),math.atan2(v[1],v[0]),0,0,wl_,-1,-1)) if T_.geom_type!='LineString' else None
            else: q=near.boundary.interpolate(near.boundary.project(b));v=np.array([q.x-b.x,q.y-b.y]);v/=np.hypot(*v)+1e-9;e=np.array([q.x,q.y])+v*5;c2=e-v*12
            T=np.linspace(0,1,14)[1:,None];Q=(1-T)**3*B+3*(1-T)**2*T*(B+u*8)+3*(1-T)*T*T*c2+T**3*e;P=[c_ for c_ in substring(p,0,max(1,s1-2)).coords]+[tuple(v_) for v_ in Q];l=LineString(P);D=l.length;SS=np.array([l.project(Point(c_)) for c_ in P]);t9=np.clip((SS-(D-16))/16,0,1);W9=np.array([w_at(s) for s in SS])*(1+(1.3 if T_.geom_type!='LineString' else .3)*t9**2)
        poly=_band(P,W9)
        if any(poly.intersects(b['g']) for b in blds) or any(PL[q_].hull.buffer(30).intersection(l).length>.3*l.length or PL[q_].hull.buffer(-90).intersects(l) for q_ in JPN if q_ not in('雾泉乡','千层湾','雪笠村')): continue
        area('water',poly.simplify(.2),brook=1,**({'m':m_} if m_ else {}));RES.append(poly.buffer(3));OCC.add(poly.buffer(2));lines.append(dict(k='brook',l=l));got.append(l);n+=1;L+=l.length;SRC9.append((P[0],math.atan2(P[3][1]-P[0][1],P[3][0]-P[0][0]),float(w[0]),l))
    print('brooks',n,round(L/1000),'km',round(time.time()-t0))
_brooks()
exec(open('/tmp/h/springs.py').read())
