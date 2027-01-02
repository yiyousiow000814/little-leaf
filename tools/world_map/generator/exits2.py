# The exits of the motorway (exec'd in highway.py). Traffic keeps left. A ramp never ends at a corner of the old road: it runs beside it for a while and then merges into the lane that goes the same way;
# the way onto the motorway leaves the old road just as gently. Whoever wants the other direction takes a loop, or goes on to a ring on the old road and comes back under the bridge.
# side sd (+1 right of the line, -1 left of it): the carriageway there runs towards -sd. 'out' = away from the motorway along the old road, 'in' = towards it.
_left=lambda t:(math.sin(t),-math.cos(t))                 # left of a heading, y grows downwards
EXWISH={'红岩口':('C','C'),'绿洲北口':('C','C'),'东岬口':('C','R'),'麦丘西口':('R','C'),'旧城港口':('R','C'),'小叶北口':('C','R'),'海边口':('C','R'),'盐田口':('R','R')}
EXLINK={'枫林西口','森林口','海门口','渡口村口','盐田口','海边口','鹿鸣口','白鹤东口','灯河东口'}
ONLY=open('/tmp/bt/only_exits').read().split() if __import__('os').path.exists('/tmp/bt/only_exits') else []
# form of the far side, where the new road ends: 'on'/'off' = a trumpet with that ramp as the loop, 'B' = two loops; radii
LKSTY={'枫林西口':('off',(34,30)),'森林口':('on',(36,32)),'海门口':('off',(34,30)),'白鹤东口':('on',(42,36)),'海边口':('B',(40,34),(30,28)),'渡口村口':('off',(32,28)),'盐田口':('B',(34,30),(42,36)),'鹿鸣口':('on',(30,))}
_CW=('hw','main','rural','street')
def _walk(R,s0,e,far=640):                                # the old road from the crossing outwards, over the joints between its pieces: line, its pieces [(from,to,road)]
    l=R['l'];g=_sub(l,s0,l.length) if e>0 else LineString(list(_sub(l,0,s0).coords)[::-1]);c=list(g.coords);use=[R];pc=[(0,g.length,R)]
    while LineString(c).length<far:
        E=Point(c[-1]);t=math.atan2(c[-1][1]-c[-2][1],c[-1][0]-c[-2][0]);best=None
        for i in _carT.query(E.buffer(3)):
            q=_carr[i]
            if q['c'] not in _CW or any(q is u for u in use) or q['c']=='ghost': continue
            for f in(0,-1):
                k=list(q['l'].coords)
                if math.dist(k[f],c[-1])>3 or q['l'].length<12: continue
                k=k if f==0 else k[::-1];d=math.cos(math.atan2(k[1][1]-k[0][1],k[1][0]-k[0][0])-t)
                if d>.45 and (best is None or d>best[0]): best=(d,q,k)
        if not best: break
        L=LineString(c).length;c+=best[2][1:];use.append(best[1]);pc.append((L,LineString(c).length,best[1]))
    return LineString(c),pc
_FW=dict(hw=12.,rural=7.,main=9.,street=8.)
def _wat(pc,u): r=next((r for a,b,r in pc if a<=u<=b),pc[-1][2]);return max(r['w'],_FW.get(r['c'],0))      # the width the road will have after joints.py has widened it
def _th(l,u): a,b=l.interpolate(max(0,u-3)),l.interpolate(min(l.length,u+3));return math.atan2(b.y-a.y,b.x-a.x)
def _beside(l,pc,u,sg,h):                                 # beside the old road: sg=+1 on the left of outward traffic
    q=l.interpolate(u);t=_th(l,u);n=_left(t);o=(_wat(pc,u)/2+h)*sg;return (q.x+n[0]*o,q.y+n[1]*o)
def _build(mid,s,ba,sd,l,pc,u0,du,sg,run,tap,rr,rt,he=1.9,ld=1):      # mid: curve from the motorway to the old road; then the lane beside the old road from u0 in the direction du
    P,H,ns=_mouthed(mid,ba*ld,sd,run,tap);n=len(P);MOUTH.pop()
    for i in range(n): H[i]=min(H[i],he+(3.3-he)*_sm((n-1-i)*4/40)) if i>=ns else H[i]
    for k in range(4,rr+rt+1,4):
        u=u0+du*k
        if not 1<u<l.length-1: return None
        h=he if k<=rr else he*(1-_sm((k-rr)/rt));P.append(_beside(l,pc,u,sg,h if he==1.9 else -_wat(pc,u)/4));H.append(h)
    for a_,b_,c_ in zip(P,P[1:],P[2:]):                      # on the inside of a tight bend of the old road the lane would fold back on itself
        if (b_[0]-a_[0])*(c_[0]-b_[0])+(b_[1]-a_[1])*(c_[1]-b_[1])<.86*math.dist(a_,b_)*math.dist(b_,c_): return None
    return P,H,ns
def _rad(c):                                              # the smallest radius on a curve
    p=[c.interpolate(z) for z in np.arange(0,c.length,6)];r=1e9
    for a,b,d in zip(p,p[1:],p[2:]):
        A=abs((b.x-a.x)*(d.y-a.y)-(b.y-a.y)*(d.x-a.x))/2;r=min(r,a.distance(b)*b.distance(d)*a.distance(d)/max(4*A,1e-6))
    return r
def _poly2(P,H,i0,i1):
    a=[];b=[]
    for i in range(i0,i1+1):
        p,q=P[max(0,i-1)],P[min(len(P)-1,i+1)];t=math.atan2(q[1]-p[1],q[0]-p[0]);a.append((P[i][0]-math.sin(t)*H[i],P[i][1]+math.cos(t)*H[i]));b.append((P[i][0]+math.sin(t)*H[i],P[i][1]-math.cos(t)*H[i]))
    return Polygon(a+b[::-1]).buffer(0)
def _free(P,H,ns,l,pc,mine,sd,why,own):
    L=LineString(P[max(0,ns-1):]);full=LineString(P)
    if min(HL.distance(Point(p))-h for p,h in zip(P[ns:],H[ns:]))<_EDG+.3: why['over the motorway']+=1;return False
    for i in _bt.query(full.buffer(7)):
        if BL[i]['g'].distance(full)<5.6: why['house']+=1;why['h '+str(BL[i].get('n') or BL[i]['k'])]+=1;return False
    if not _dryh(L.buffer(4)).buffer(.1).contains(L): why['water']+=1;return False
    if len(_ykt.query(L.buffer(7),predicate='intersects')): why['yard']+=1;return False
    z=L.buffer(4)
    for i in _railT.query(z):
        r=W['rails'][i]
        if r['l'].intersects(z) and not any(b.distance(r['l'].intersection(z))<1 for b in(r.get('tn') or [])): why['rail']+=1;return False
    for i in _carT.query(L.buffer(9)):
        r=_carr[i]
        if any(r is u for u in own) or r['c']=='ghost' : continue
        if r['l'].distance(L)<r['w']/2+3.4: why['road '+str(r['n'] or r['c'])]+=1;return False
    for o,oh in mine:
        if o.distance(LineString(P))<7.6: why['another ramp']+=1;return False
    return True
def _slip(kind,s,sd,l,pc,mine,why,own,outer=0):
    off=kind=='off';ba=sd if off else -sd;sg=1 if off else -1
    C=((200,340),(230,340),(180,320),(170,300),(200,280),(200,200),(230,230),(200,250),(250,200),(260,260),(170,220),(220,170)) if outer else ((60,90),(70,100),(80,110),(60,120),(50,80),(95,130)) if own[0]['c']=='link' else ((80,110),(95,130),(80,150),(110,110),(120,160),(70,100),(140,140),(100,190),(150,200),(60,90),(180,180),(130,240),(200,240),(170,110),(210,140),(160,280),(240,200),(240,300),(280,240),(50,90),(45,110),(60,140),(40,70),(100,60),(120,60),(120,90))
    for (rr,rt),(D,L) in((q,c) for q in((60,60),(48,52),(36,40),(24,32),(12,28)) for c in C):     # four seconds beside the old road at 50 km/h, then the taper; shorter only where there is no room
        if D+rr+rt+4>l.length or not 130<s+ba*L<HL.length-130: why['end']+=1;continue
        if abs(s-_IC)<900 and abs(s+ba*L-_IC)<335: why['too near the big crossing']+=1;continue
        A=_off(s+ba*L,sd*(_EDG+2.1));h=_hd(s+ba*L);q=_beside(l,pc,D,sg,1.9);t=_th(l,D)
        for f in((.42,) if outer else (.62,.45,.8,.54)):
            m=bez(A,(A[0]-math.cos(h)*ba*L*f,A[1]-math.sin(h)*ba*L*f),(q[0]-math.cos(t)*D*f,q[1]-math.sin(t)*D*f),q,48)
            if _rad(m)<(19 if own[0]['c']=='link' else 24): why['too tight']+=1;continue
            for _ in(0,):
                b=_build(m,s,ba,sd,l,pc,D,1,sg,52,46,rr,rt)
                if b and _free(b[0],b[1],b[2],l,pc,mine,sd,why,own): return dict(P=b[0],H=b[1],ns=b[2],u=D+rr+rt,D=D,sg=sg,ba=ba,off=off,loop=0)
    return None
def _loop(kind,s,sd,l,pc,mine,why,own,T=0):
    off=kind=='off';ba=-sd if off else sd;sg=-1 if off else 1
    ml=_sub(HL,max(0,min(s,s+ba*170)),min(HL.length,max(s,s+ba*170)));ol=_sub(l,0,min(l.length,190))
    for R in((T if type(T) is tuple else (40,34,30)) if T else (36,32,28,25)):
        for w_ in(_wat(pc,40),):
            a=ml.offset_curve(sd*(R+_EDG+2.1));hh=-w_/4 if T else 1.9;b=ol.offset_curve(-sg*(R+w_/2+hh));x=a.intersection(b)   # the middle of the circle
            pts=[p for p in getattr(x,'geoms',[x]) if p.geom_type=='Point']
            if not pts: why['no circle']+=1;continue
            c=pts[0];sm=HL.project(c);um=l.project(c);p0=_off(sm,sd*(_EDG+2.1));q=_beside(l,pc,um,sg,hh)
            t0=math.atan2(p0[1]-c.y,p0[0]-c.x);t1=math.atan2(q[1]-c.y,q[0]-c.x);h=_hd(sm);tr=(math.cos(h)*ba,math.sin(h)*ba)   # it leaves the lane away from the crossing
            d=1 if -math.sin(t0)*tr[0]+math.cos(t0)*tr[1]>0 else -1;sw=((t1-t0)*d)%(2*math.pi)
            if not 3.6<sw<5.6: why['odd loop']+=1;continue
            r0=math.dist(p0,(c.x,c.y));r1=math.dist(q,(c.x,c.y));n=int(sw*R/2.5);m=LineString([(c.x+(r0+(r1-r0)*i/n)*math.cos(t0+d*sw*i/n),c.y+(r0+(r1-r0)*i/n)*math.sin(t0+d*sw*i/n)) for i in range(n+1)])
            fm=abs(sm-s)-9;fo=um-_EDG-3                    # room beside the motorway and beside the old road before the crossing
            if fm<20 or fo<20 and not T: why['no room before the crossing']+=1;continue
            run,tap=(int(fm*.35)//4*4,int(fm*.6)//4*4);rr,rt=(8,0) if T else (int(fo*.35)//4*4,int(fo*.6)//4*4);b=_build(m,s,ba,sd,l,pc,um,-1,sg,run,tap,rr,rt,1.75 if T else 1.9,-1)
            if b and _free(b[0],b[1],b[2],l,pc,mine,sd,why,own): return dict(P=b[0],H=b[1],ns=b[2],u=um+R,ba=ba,off=off,loop=1,R=R,um=um,c=(c.x,c.y),d=d,t1=t1,sg=sg,nt=len(range(4,rr+rt+1,4)),T=bool(T))
    return None
def _merge(g,arm,T):                                      # the part that belongs to the old road: from where the ramp touches it to the end of the taper; r['mg'] is laid with the road in surf.py, the ramp itself is drawn up to there
    P,H=g['P'],g['H'];n8=max(g['ns']+3,len(P)-15)
    if T or not arm: return dict(mx=_poly2(P,H,n8,len(P)-1),fd=min(46,(len(P)-1-n8)*3.6))      # the grey of the ramp fades into the grey of the road
    l,pc=arm;P,H=g['P'],g['H'];i=len(P)-1
    while i>g['ns'] and l.distance(Point(P[i]))-H[i]<_wat(pc,l.project(Point(P[i])))/2+.5: i-=1
    i=min(i+1,len(P)-2);w=_wat(pc,l.project(Point(P[-1])));q=[];a=l.project(Point(P[i]));b=l.project(Point(P[-1]));c=l.interpolate((a+b)/2);tt=_th(l,(a+b)/2);m=P[(i+len(P))//2];n_=_left(tt);sg=1 if (m[0]-c.x)*n_[0]+(m[1]-c.y)*n_[1]>0 else -1
    side=[]
    for u in np.linspace(a,b,max(3,int(abs(b-a)/4))): side.append(_beside(l,pc,u,sg,-.25))
    g_=unary_union([_poly2(P,H,i,len(P)-1),Polygon([*[P[k] for k in range(i,len(P))],*side[::-1]]).buffer(0)]).buffer(.05)
    g_=max(getattr(g_,'geoms',[g_]),key=lambda z:z.area);ol=[]
    for k in range(i,len(P)):
        z,y=P[max(0,k-1)],P[min(len(P)-1,k+1)];t=math.atan2(y[1]-z[1],y[0]-z[0]);o=[(P[k][0]-math.sin(t)*h_,P[k][1]+math.cos(t)*h_) for h_ in(H[k]-.45,-H[k]+.45)];ol.append(max(o,key=lambda z:l.distance(Point(z))))
    return dict(mg=g_,mx=_poly2(P,H,max(g['ns']+3,i-10),i+1),fd=min(46,(i-max(g['ns']+3,i-10))*3.6+8),cutm=LineString(P[:i+1]).length+(9 if i<len(P)-4 else 0),dl=LineString([_beside(l,pc,u,sg,-.1) for u in np.linspace(a,b,max(3,int(abs(b-a)/4)))]),ol=LineString(ol))
def _ring(l,pc,umin,why,own,n,all_):
    best=None
    for u in np.arange(max(umin,60),min(l.length-22,umin+330),5):
        c=l.interpolate(u);cl=min((BL[i]['g'].distance(c) for i in _bt.query(c.buffer(45))),default=60);rl=min((W['rails'][i]['l'].distance(c) for i in _railT.query(c.buffer(45))),default=99)
        js=[r for r in(_carr[i] for i in _carT.query(c.buffer(48))) if not any(r is o for o in own) and r['c']!='ghost'];dj=[(r['l'].distance(c)) for r in js]
        if any(3<d<40 for d in dj): why['ring too near a side road']+=1;continue
        if HL.distance(c)<62 or any(o.distance(c)<34 for o,_ in all_): why['ring too near']+=1;continue
        for R_ in(20,17,14.5):
            if cl>R_+(9 if R_>15 else 4) and _dryh(c.buffer(R_+7)).contains(c.buffer(R_+6)) and rl>R_+13:
                sc=(u-umin)+(20-R_)*5-60*sum(d<=3 for d in dj);best=min(best or (1e9,),(sc,c.x,c.y,R_,u),key=lambda q:q[0]);break
        else: why['ring no room']+=1
    return best
def _drive(F):                                            # F[sd]=dict(offS,offL,onS,onL,ring): can every way be driven without crossing a lane that comes the other way?
    miss=[]
    def go(st,goal):
        seen=set();q=[(st,[])]
        while q:
            (sd,di,at),w=q.pop(0)
            if (sd,di,at) in seen: continue
            seen.add((sd,di,at));f=F[sd]
            if goal(sd,di,at): return w
            if di=='out':
                if at==0: q.append(((sd,'out',1),w))
                elif f['ring']: q.append(((sd,'in',1),w+['圆环']))
            else:
                if at==1: q.append(((sd,'in',0),w))
                else: q.append(((-sd,'out',0),w+['桥下']))
        return None
    R={}
    for sd in(1,-1):
        f=F[sd]
        for to in(1,-1):
            c=[go(st,lambda a,b,z:a==to and b=='out' and z==1) for ok,st in((f['offS'],(sd,'out',1)),(f['offL'],(sd,'in',0))) if ok];c=[z for z in c if z is not None];R['下',sd,to]=min(c,key=len) if c else None
            g=lambda a,b,z:a==sd and (f['onS'] and b=='in' and z==1 or f['onL'] and b=='out' and z==0);R['上',sd,to]=go((to,'in',1),g)
    return R
def _plan(n,s,arms):
    best=None;w0=EXWISH.get(n,('R','R'));W_=[w0]+[w for w in(('R','R'),('C','R'),('R','C'),('C','C')) if w!=w0]
    for od in(('off','on'),('on','off')):
        for wish in W_:
            r=_try(n,s,arms,wish,od)
            if best is None or (len(r[3]),-len(r[1]))<(len(best[3]),-len(best[1])) and len(r[3])<len(best[3]): best=r+(wish,)
            if not best[3]: return best
    return best
def _try(n,s,arms,wish,od):
    why={1:collections.Counter(),-1:collections.Counter()};F={};mine=[];got=[]
    for j,sd in enumerate((1,-1)):
        f=F[sd]=dict(offS=None,offL=None,onS=None,onL=None,ring=None)
        if sd not in arms: why[sd]['no old road']+=1;continue
        l,pc=arms[sd];own=[r for _,_,r in pc];loc=[]
        if wish[j]=='C':
            for k in od:
                g=_loop(k,s,sd,l,pc,mine,why[sd],own)
                if g: f[k+'L']=g;loc.append(g);mine.append((LineString(g['P']),0))
        for k in od:
            # the slip road stands in the quarter where the other loop lies
            g=_slip(k,s,sd,l,pc,mine,why[sd],own,outer=0 if not f[('on' if k=='off' else 'off')+'L'] else 1)
            if g: f[k+'S']=g;loc.append(g);mine.append((LineString(g['P']),0))
        for k in od:
            if not f[k+'S'] and not f[k+'L']:
                g=_loop(k,s,sd,l,pc,mine,why[sd],own)
                if g: f[k+'L']=g;loc.append(g);mine.append((LineString(g['P']),0))
        if not(f['offL'] and f['onL'] and f['offS'] and f['onS']):
            um=max([g['u'] for g in loc if not g['loop']] or [70])+30;f['ring']=_ring(l,pc,um,why[sd],own,n,mine)
        got+=[(sd,g) for g in loc]
    M=_drive(F);bad=[k for k,v in M.items() if v is None]
    # a ring that nobody needs is not built
    for sd in(1,-1):
        if F[sd]['ring']:
            keep=F[sd]['ring'];F[sd]['ring']=None;M2=_drive(F)
            if any(v is None for k,v in M2.items() if k not in bad): F[sd]['ring']=keep
    return F,got,_drive(F),bad,why
def _semi(kind,s,sd,l,pc,lp,why,own):                      # the other half of a trumpet: from the motorway round the outside of the loop lp and into the free lane of the road
    off=kind=='off';ba=sd if off else -sd;cx,cy=lp['c'];d=lp['d'];t1=lp['t1'];R=lp['R']
    for gap in(9,13):
        for fk in(1.7,1.95,2.2):
            r_=lambda f:R+3.5+gap*_sm(f/1.15);pt=lambda f:(cx+r_(f)*math.cos(t1-d*f),cy+r_(f)*math.sin(t1-d*f));arc=[pt(f) for f in np.arange(0,fk+.01,.06)];K=arc[-1];q=arc[-2];m=math.dist(K,q);tk=((K[0]-q[0])/m,(K[1]-q[1])/m)
            for L in(170,200,230,260,300,340):
                if not 130<s+ba*L<HL.length-130: continue
                A=_off(s+ba*L,sd*(_EDG+2.1));h=_hd(s+ba*L);D=math.dist(A,K)
                for k1,k2 in((.45,.3),(.35,.35),(.55,.25),(.3,.45)):
                    b=bez(A,(A[0]-math.cos(h)*ba*D*k1,A[1]-math.sin(h)*ba*D*k1),(K[0]+tk[0]*D*k2,K[1]+tk[1]*D*k2),K,40);mid=LineString(list(b.coords)+arc[::-1][1:])
                    if _rad(b)<34: why['too tight']+=1;continue
                    g=_build(mid,s,ba,sd,l,pc,lp['um'],-1,-1 if off else 1,52,46,8,0,1.75)
                    if not g: continue
                    P,H,ns=g;n9=len(P)-13
                    if _free(P[:n9],H[:n9],ns,l,pc,[(LineString(lp['P']),0)],sd,why,own): return dict(P=P,H=H,ns=ns,u=0,ba=ba,off=off,loop=2,um=lp['um'])
    return None
def _link(n,s0,busy,R0):                                   # houses or rails stand in the way: the exit moves along the motorway to a place with room, and a short road of its own leads to a ring on the old road
    mainr=[r for r in _carr if r['c'] in('hw','rural','main') and not r.get('town') and r['l'].distance(_hp(s0))<1300 and r['l'].length>150];w7=7.
    for ds in sorted(range(-1100,1101,25),key=lambda q:abs(q-{'枫林西口':225,'森林口':-300,'海门口':-775,'渡口村口':-75,'盐田口':525,'海边口':125,'鹿鸣口':50,'白鹤东口':-775}.get(n,0))):   # start where a place was found before
        s=s0+ds
        if not 400<s<HL.length-400 or any(abs(s-z)<520 for z in busy): continue
        P0=_hp(s);h=_hd(s)
        if SEAWET(P0): continue
        for A in(1,-1):
            o=lambda d,sd:(P0.x-math.sin(h)*d*sd,P0.y+math.cos(h)*d*sd);la=LineString([o(0,A),o(60,A),o(130,A)]);pr=dict(c='link',n=None,w=w7,l=la);pa=[(0,130,pr)];wa=collections.Counter()
            if any(r['l'].distance(la)<16 for r in(_carr[i] for i in _carT.query(la.buffer(20)))): continue
            sty=LKSTY.get(n,('B',(38,32),(30,34)))
            g1=_loop('on' if sty[0]=='on' else 'off',s,A,la,pa,[],wa,[pr],sty[1])
            if not g1: LKW['loop '+str(wa.most_common(1))]+=1;continue
            g2=_loop('on',s,A,la,pa,[(LineString(g1['P'][:-8]),0)],wa,[pr],sty[2]) if sty[0]=='B' else _semi('off' if sty[0]=='on' else 'on',s,A,la,pa,g1,wa,[pr])
            if not g2: LKW['loop2 '+str(wa.most_common(1))]+=1;continue
            B=-A;Q=[]
            for r in mainr:
                for z in np.arange(30,r['l'].length-30,10):
                    c=r['l'].interpolate(z);d=c.distance(P0)
                    if not 150<d<620 or (-(c.x-P0.x)*math.sin(h)+(c.y-P0.y)*math.cos(h))*B<140: continue
                    if min((BL[i]['g'].distance(c) for i in _bt.query(c.buffer(40))),default=60)<26 or not _dryh(c.buffer(27)).contains(c.buffer(26)) or min((W['rails'][i]['l'].distance(c) for i in _railT.query(c.buffer(50))),default=99)<34: continue
                    if any(3<_carr[i]['l'].distance(c)<44 for i in _carT.query(c.buffer(48)) if _carr[i] is not r and _carr[i]['c']!='ghost') or HL.distance(c)<80: continue
                    Q.append((d+abs(ds)*.0,r,z,c))
            for d,r,z,c in sorted(Q,key=lambda q:q[0])[::2][:40]:
                t=dirat(r['l'],z);nn=(-math.sin(t),math.cos(t));sg=1 if (P0.x-c.x)*nn[0]+(P0.y-c.y)*nn[1]>0 else -1;e=o(1,B);u=(e[0]-P0.x,e[1]-P0.y)
                lb=bez((P0.x,P0.y),(P0.x+u[0]*d*.45,P0.y+u[1]*d*.45),(c.x+nn[0]*sg*d*.3,c.y+nn[1]*sg*d*.3),(c.x,c.y),60);lc=_sub(lb,0,lb.length-24)
                if _rad(lb)<45: LKW['link bends']+=1;continue
                if any(BL[i]['g'].distance(lc)<9 for i in _bt.query(lc.buffer(9))): LKW['link house']+=1;continue
                wet=lc.difference(_dryh(lc.buffer(9)).buffer(.1));wet=[u for u in getattr(wet,'geoms',[wet]) if u.geom_type=='LineString' and u.length>.2]
                if any(u.length>17 for u in wet) or len(wet)>1: LKW['link water']+=1;continue      # one small bridge over a brook is all right
                if any(W['rails'][i]['l'].distance(lc)<8 for i in _railT.query(lc.buffer(9))): LKW['link rail']+=1;continue
                if any(_carr[i]['l'].distance(lc)<9 and _carr[i]['c']!='ghost' and not(_carr[i] is r and Point(lc.coords[-1]).distance(r['l'])>12 and lc.distance(r['l'])>12) for i in _carT.query(lc.buffer(10))): LKW['link road']+=1;continue
                pb=[(0,lb.length,dict(c='link',n=None,w=w7,l=lb))];wb=collections.Counter();mb=[];ok=[]
                for k in('off','on'):
                    g=_slip(k,s,B,_sub(lb,0,lb.length-24),pb,mb,wb,[pb[0][2]],0)
                    if not g: LKW['slip '+str(wb.most_common(1))]+=1;break
                    ok.append(g);mb.append((LineString(g['P']),0))
                if len(ok)<2: continue
                um=max(g1['um'],g2['um']);full=LineString([o(um,A),o(um*.5,A)]+list(lb.coords));rd=way('ramp',full,n+'引路');rd['w']=w7;rd['lk']=1;rd['br']=[_sub(full,max(0,full.project(u.interpolate(.5,normalized=True))-u.length/2-5),full.project(u.interpolate(.5,normalized=True))+u.length/2+5) for u in wet]
                F={A:dict(offS=None,offL=g1,onS=None,onL=g2,ring=None),B:dict(offS=ok[0],offL=None,onS=ok[1],onL=None,ring=(0,c.x,c.y,20,d))}
                print('LINK',n,'moved',ds,'m, road',round(full.length),'m to',r['n'] or r['c'],[round(c.x),round(c.y)]);LKA.clear();LKA[B]=(lb,pb);return s,F,[(A,g1),(A,g2),(B,ok[0]),(B,ok[1])],B,r
    print('NO LINK',n,LKW.most_common(12));return None
def _across(arms,sd,far=230):                            # the old road as one line through the crossing: from the other side to this one, and where the crossing lies on it
    l,pc=arms[sd]
    if -sd not in arms: return l,pc,0.
    m,pm=arms[-sd];U=min(far,m.length);return LineString(list(_sub(m,0,U).coords)[::-1]+list(l.coords)[1:]),[(U-min(b,U),U-a,r) for a,b,r in pm if a<U][::-1]+[(a+U,b+U,r) for a,b,r in pc],U
def _tail_ok(T,own,mine,wd):
    L=LineString(T)
    if any(BL[i]['g'].distance(L)<4.5 for i in _bt.query(L.buffer(6))): return 'house'
    if not _dryh(L.buffer(3)).buffer(.1).contains(L): return 'water'
    if len(_ykt.query(L.buffer(4),predicate='intersects')): return 'yard'
    if any(W['rails'][i]['l'].distance(L)<5 for i in _railT.query(L.buffer(6))): return 'rail'
    for i in _carT.query(L.buffer(7)):
        r=_carr[i]
        if not any(r is u for u in own) and r['c']!='ghost' and r['l'].distance(L)<r['w']/2+3: return 'road'
    return 'ramp' if any(o.distance(L)<7.6 for o in mine) else ''
def _longer(n,got,arms,F):                               # the lane of a loop beside the old road goes on under the bridge; where the next loop on the other side takes the same lane, the two are one
    for sd,g in got:
        if g['loop']!=1 or g.get('T') or 'nt' not in g or sd not in arms: continue
        l,pc,U=_across(arms,sd);own=[r for _,_,r in pc];f=F.get(-sd,{});face=f.get(('on' if g['off'] else 'off')+'L');same=f.get(('off' if g['off'] else 'on')+'S');u0=U+g['um'];P=g['P'][:len(g['P'])-g['nt']];H=g['H'][:len(g['H'])-g['nt']];g['arm']=(l,pc)
        mine=[LineString(h['P']) for q,h in got if h is not g and h is not face];why=[]
        if U and face and not face.get('T'):
            D=int((g['um']+face['um'])/2)//4*4+4;T=[_beside(l,pc,u0-k,g['sg'],1.9) for k in range(4,D+1,4)];w=_tail_ok(T,own,mine,0)
            if not w: g['P']=P+T;g['H']=H+[1.9]*len(T);g['joined']=1;print('   ',n,'loop lanes joined under the bridge',D*2,'m');continue
            why.append(w)
        for rr,rt in((60,60),(56,48),(44,48),(36,44),(28,40),(24,32)):
            if u0-rr-rt<4: continue
            T=[_beside(l,pc,u0-k,g['sg'],1.9 if k<=rr else 1.9*(1-_sm((k-rr)/rt))) for k in range(4,rr+rt+1,4)];w=_tail_ok(T,own,mine,0)
            if w: why.append(w);continue
            g['P']=P+T;g['H']=H+[1.9 if k<=rr else 1.9*(1-_sm((k-rr)/rt)) for k in range(4,rr+rt+1,4)];print('   ',n,'loop lane on the old road',rr,rt);break
        else: print('   ',n,'loop lane on the old road stays short',g['nt']*4,why)
SEAWET=lambda p:not _dryh(p.buffer(20)).contains(p.buffer(18));LKW=collections.Counter()
EXS={q[0]:HL.project(Point(q[1],q[2])) for q in EX}
LKA={};_rv=[u for g in C9['RIVS'] for u in poly(g)];_rvt=STRtree(_rv);_dry0=_dryh
def _dryh(g):                                             # dry land without the rivers too
    q=[_rv[i] for i in _rvt.query(g,predicate='intersects')];d=_dry0(g);return d.difference(unary_union(q)) if q else d
_yk=[a['g'] for a in AR if a['k'] in('parking','plaza','plaza_d','court','court_d','yard','schoolyard','asphalt','sandlot','platform','pond','gravelc','pool','cemetery','playground') and not a['g'].is_empty];_ykt=STRtree(_yk)
NEWRB=[];EXLOG=[]
# the motorway ends 600 m behind the old exit 灯河东口, at a ring on the road into 灯河港: two ways off so close together make no sense, so there is only the ring
EX=[q for q in EX if q[0]!='灯河东口']
for r in RD:
    if r['c']=='rural' and not r['n'] and r['l'].length<260 and r['l'].distance(Point(24595,13572))<25: r['c']='ghost';_hn2['the short road of the exit that went']+=1
for n,x,y,to in EX:
    if ONLY and n not in ONLY: continue
    s=HL.project(Point(x,y));P0=_hp(s);cand=[r for r in RD if r['c'] in('hw','main','rural','street','track') and r['l'].distance(P0)<8 and r['l'].length>60]
    if not cand: print('exit without a road',n);continue
    R=max(cand,key=lambda r:r['l'].length);pass
    if R['c']=='track': R['c']='rural';R['w']=6;R['br']=[]
    x=R['l'].intersection(HL);x=[q for q in getattr(x,'geoms',[x]) if q.geom_type=='Point' and q.distance(P0)<60]
    if x: s=HL.project(min(x,key=lambda q:q.distance(P0)));P0=_hp(s)
    arms={}
    for e in(1,-1):
        l,pc=_walk(R,R['l'].project(P0),e);h=_hd(s);q=l.interpolate(min(60,l.length));o=-(q.x-P0.x)*math.sin(h)+(q.y-P0.y)*math.cos(h);arms.setdefault(1 if o>0 else -1,(l,pc))
    lk=None
    if n in EXLINK:
        lk=_link(n,s,[v for k,v in EXS.items() if k!=n],R)
    if lk:
        s,F,got,B_,R=lk;P0=_hp(s);M={k:v for k,v in _drive(F).items() if k[2]==B_};bad=[k for k,v in M.items() if v is None];wish='link';why={1:collections.Counter(),-1:collections.Counter()}
    else: F,got,M,bad,why,wish=_plan(n,s,arms)
    print('EXIT',n,wish,{sd:' '.join(k for k,v in F[sd].items() if v) for sd in(1,-1)},'| missing',bad,'|',{sd:dict(why[sd].most_common(7)) for sd in(1,-1)} if bad else '')
    for sd in(arms if wish!='link' else []):
        for a_,b_,r_ in arms[sd][1]:
            if a_<450 and r_['c'] in _FW: r_['w']=max(r_['w'],_FW[r_['c']])
    if wish!='link': _longer(n,got,arms,F)
    for sd,g in got:
        ss=[HL.project(Point(p)) for p in g['P'][:g['ns']+1]];MOUTH.append((min(ss)-1,max(ss)+1,sd))
        RAMP.append(dict(l=LineString(g['P']),h=g['H'],ns=g['ns'],n=n,s=s+g['ba'],sd=sd,inn=int(g['off']),jn=2 if wish=='link' and g['loop'] else 1,loop=g['loop'],**_merge(g,g.get('arm') or (arms[sd] if wish!='link' else LKA.get(sd)),wish=='link' and g['loop'])));_hn2['ramps']+=1
    for sd in(1,-1):
        if F[sd]['ring']: _,cx,cy,R_,_=F[sd]['ring'];NEWRB.append((n,cx,cy,R_,sd))
    EXO.append(dict(名=n,往=to,s=round(s),x=round(P0.x),y=round(P0.y),接的路=R['n'] or '乡道',匝道=len(got),编号=0));EXLOG.append(dict(n=n,F={sd:{k:bool(v) for k,v in F[sd].items()} for sd in F},M={str(k):v for k,v in M.items()},bad=[str(k) for k in bad]))
__import__('pickle').dump(dict(ramps=RAMP,rings=NEWRB,log=EXLOG,HL=HL,ex=EXO,roads=RD,rails=W['rails'],blds=BL),open('/tmp/bt/ex2.pkl','wb'))
