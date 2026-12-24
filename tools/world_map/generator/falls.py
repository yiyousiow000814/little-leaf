# waterfalls: exactly as wide as the river, square to the current, between two rock walls (exec'd in export.py once the heights are known)
_fw=[u for a in areas if a['k']=='water' for u in getattr(a['g'],'geoms',[a['g']]) if u.geom_type=='Polygon']+[u for g in RIVS for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon'];_ft=STRtree(_fw);_ax=[LineString([tuple(map(float,q)) for q in c]) for c in W['rivers']]+[l['l'] for l in lines if l['k'] in('brook','stream')];_at=STRtree(_ax)
_ax_=_ax;FALL=[];_fz=[];_fc=[0,0];_fs=[]
def _hf(x,y): i,j=min(HF.shape[0]-1,max(0,int(y/6))),min(HF.shape[1]-1,max(0,int(x/6)));return float(HF[max(0,i-1):i+2,max(0,j-1):j+2].min())
def _cut(U,x,y,a,R):                                     # the two banks on a line across the current
    n=(-math.sin(a),math.cos(a));s=U.intersection(LineString([(x-n[0]*R,y-n[1]*R),(x+n[0]*R,y+n[1]*R)]));s=[u for u in getattr(s,'geoms',[s]) if u.geom_type=='LineString' and len(u.coords)>1]
    if not s: return None
    s=min(s,key=lambda u:u.distance(Point(x,y)));p,q=s.coords[0],s.coords[-1];return (p,q) if (q[0]-p[0])*n[0]+(q[1]-p[1])*n[1]>0 else (q,p)
_rw19=STRtree([r['l'].buffer(r['w']/2) for r in roads if r['c']!='ghost']+[b['g'] for b in blds]);_mid=lambda c:((c[0][0]+c[1][0])/2,(c[0][1]+c[1][1])/2)
for p in [p for p in pts_ if p[0]=='fall']:
    x,y,a=p[1],p[2],p[3];big=p[4]>1.4;R=46 if big else 9;U=unary_union([_fw[i] for i in _ft.query(Point(x,y).buffer(R+45),predicate='intersects')]);c=_cut(U,x,y,a,R)
    if c is None: _fc[1]+=1;continue
    for _ in range(3):                                   # settle on the middle of the river and on its real direction
        m=_mid(c);w=math.dist(*c);h=max(3,w*.5);A,B=_cut(U,m[0]-math.cos(a)*h,m[1]-math.sin(a)*h,a,R),_cut(U,m[0]+math.cos(a)*h,m[1]+math.sin(a)*h,a,R)
        if A is None or B is None: break
        A,B=_mid(A),_mid(B);a=math.atan2(B[1]-A[1],B[0]-A[0]);c=_cut(U,*m,a,R) or c
    # look a little up and down the river for the steepest step
    best=None
    for s in np.arange(-40,41,5) if big else np.arange(-8,9,2):
        q=(m[0]+math.cos(a)*s,m[1]+math.sin(a)*s);cc=_cut(U,*q,a,R)
        if cc is None: continue
        q=_mid(cc);d=_hf(q[0]-math.cos(a)*11,q[1]-math.sin(a)*11)-_hf(q[0]+math.cos(a)*13,q[1]+math.sin(a)*13);d-=abs(s)*.02+max(0,math.dist(*cc)/max(w,2)-1.15)*3
        if best is None or d>best[0]: best=(d,q,cc)
    if best is None or best[0]<2.6: _fc[1]+=1;continue
    d,m,c=best;w=math.dist(*c);L=min(9.,max(1.8,d*.42));n=6;lip=[];base=[];S=[]
    for i in range(5):
        cc=_cut(U,m[0]+math.cos(a)*L*i/4,m[1]+math.sin(a)*L*i/4,a,R)
        if cc is None or math.dist(*cc)>w*1.7: cc=S[-1] if S else c;cc=tuple((q[0]+math.cos(a)*L/4,q[1]+math.sin(a)*L/4) for q in cc) if S else c
        S.append(cc)
    F=[];E_=min(12.,w*.55+3)
    for i in range(6):
        cc=_cut(U,m[0]+math.cos(a)*(L+E_*i/5),m[1]+math.sin(a)*(L+E_*i/5),a,R)
        if cc is None or math.dist(*cc)>w*2.4: break
        F.append(cc)
    foam=[q[0] for q in F]+[q[1] for q in F[::-1]] if len(F)>1 else [];ex=min(26.,max(5.,w*.55+d*1.1)) if big else min(9.,3.5+d*.4);cl=[]
    for sd,k in((-1,0),(1,1)):                           # the rock wall runs on from the lip into the hillside and dies away
        top=[S[0][k]];bot=[S[-1][k]];rr=np.random.default_rng(int(x*7+y+k));T=9
        for i in range(1,T+1):
            f=i/T;o=ex*f;b=.18*o*(1 if i%2 else .8)+rr.uniform(-.5,.5)*min(1,d*.12);th=L*(1-f)**.8*(rr.uniform(.8,1.15))+.25;u=(S[0][k][0]-math.sin(a)*sd*o-math.cos(a)*b,S[0][k][1]+math.cos(a)*sd*o-math.sin(a)*b);
            if len(_rw19.query(Point(u).buffer(3.),predicate='intersects')): break
            top.append(u);bot.append((u[0]+math.cos(a)*th,u[1]+math.sin(a)*th))
        if len(top)<3: continue
        cl.append((top,bot));_fz.append(Polygon(top+bot[::-1]).buffer(2.6))
    _fz.append(Polygon([q[0] for q in S]+[q[1] for q in S[::-1]]).buffer(3.2));_fz+= [Polygon(foam).buffer(3)] if len(foam)>3 else []
    e=lambda P:[round(v,2) for q in P for v in q];FALL.append(dict(l=e([q[0] for q in S]),r=e([q[1] for q in S]),f=e(foam),c=[[e(t),e(b)] for t,b in cl],a=round(a,3),d=round(d,1),w=round(w,1),x=round(m[0],1),y=round(m[1],1)));_fc[0]+=1;_fs.append((m[0],m[1],w,a))
_ff=STRtree([Point(p[1],p[2]) for p in pts_ if p[0]=='fall']) ;_ix=[k for k,p in enumerate(pts_) if p[0]=='fall'];_drop=set(_ix);_fzU=STRtree(_fz) if _fz else None
for k,p in enumerate(pts_):
    if p[0]=='fall': continue
    q=Point(p[1],p[2])
    if p[0]=='stone' and len(_ff.query(q.buffer(26),predicate='intersects')) and p[4]<1: _drop.add(k)
    elif _fzU is not None and len(_fzU.query(q,predicate='intersects')) and p[0] not in('board','lantern','bench','telescope'): _drop.add(k)
pts_[:]=[p for k,p in enumerate(pts_) if k not in _drop]
for x,y,w,a in _fs:                                      # boulders at the foot, close to the banks
    rr=np.random.default_rng(int(x+y*3))
    for sd in(-1,1):
        for _ in range(3 if w>8 else 2): u,v=rr.uniform(3,7+w*.5),sd*(w/2+rr.uniform(.6,2.4));pts_.append(('rocks',x+math.cos(a)*u-math.sin(a)*v,y+math.sin(a)*u+math.cos(a)*v,rr.uniform(0,6),rr.uniform(.4,.8)*(1.3 if w>8 else .8)))
for g in _fz: areas.append(dict(k='_nofall',g=g))
print('waterfalls drawn',_fc[0],'only rapids now',_fc[1])
