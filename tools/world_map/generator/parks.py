# car parks: every one gets its own plan. Bays 4.4 x 6.3 m as in the game, aisles 6.4 m (one way with slanted bays 4.8). exec'd in joints.py after surf.py
import random as _rp
_pr2=_rp.Random(4177);BW,BD=4.4,6.3;_rot=lambda x,y,a:(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a))
def bayrect(x,y,a): return Polygon([(x+_rot(u,v,a)[0],y+_rot(u,v,a)[1]) for u,v in((-BW/2,-BD/2),(BW/2,-BD/2),(BW/2,BD/2),(-BW/2,BD/2))])      # +v is the head of the bay
def _curve(f,n=40): return LineString([f(i/n) for i in range(n+1)])
def plans(L,D,mu,sd):
    """aisle lines for a plot L wide, D deep, entrance at (mu,-D/2). name -> list of (line, bays on which sides, bays per group)"""
    P={};e=9.9;lo,hi=-D/2,D/2;x0,x1=-L/2,L/2;S=lambda *c:LineString(c);cl=lambda v,a,b:max(a,min(b,v));m=cl(mu,x0+4,x1-4)
    if D>=17:
        v=lo+e;P['一条直路']=[(S((m,lo),(m,v)),0,9),(S((x0+1.5,v),(x1-1.5,v)),2,6)]
        P['一条弯路']=[(S((m,lo),(m,lo+e+2)),0,9),(_curve(lambda t:(x0+2+(L-4)*t,lo+e+max(0,min(D-19.6,9))*math.sin(math.pi*t))),2,5)]
    if D>=36:
        n=int((D-1.2+6.3*0)//19.2);q=(D-1.2)/n;P['横排']=[(S((m,lo),(m,hi-e)),0,9)]+[(S((x0+1.5,lo+q*(i+.5)+.2),(x1-1.5,lo+q*(i+.5)+.2)),2,5+i%2) for i in range(n)]
        P['两头相通']=[(S((m,lo),(m,lo+e)),0,9),(S((x0+4,lo+e),(x1-4,lo+e)),2,7),(S((x0+4,hi-e),(x1-4,hi-e)),2,7),(S((x0+4,lo+e),(x0+4,hi-e)),0,9),(S((x1-4,lo+e),(x1-4,hi-e)),0,9)]
        P['错开的短巷']=[(S((m,lo),(m,hi-3)),0,9)]+[(S((m,v),(x1-1.5 if i%2 else x0+1.5,v)),2,4) for i,v in enumerate(np.arange(lo+e,hi-8,max(9.8,D/5)))]
    if L>=36 and D>=26:
        n=max(1,int((L-1)//19.2));q=(L-1)/n;P['竖排']=[(S((m,lo),(m,lo+4.4)),0,9),(S((x0+q/2+.5,lo+4.4),(x1-q/2-.5,lo+4.4)),0,9)]+[(S((x0+.5+q*(i+.5),lo+4.4),(x0+.5+q*(i+.5),hi-1.5-(i%2)*4)),2,6-i%2) for i in range(n)]
        P['环路']=[(S((m,lo),(m,lo+e)),0,9),(LineString(box(x0+e,lo+e,x1-e,hi-e).buffer(-min(6,(D-2*e)/2-.3)).buffer(min(6,(D-2*e)/2-.3),quad_segs=6).exterior.coords) if D-2*e>2 and L-2*e>2 else S((x0+e,0),(x1-e,0)),2,6)]
        P['椭圆环']=[(S((m,lo),(m*.6,0)),0,9),(_curve(lambda t:((L/2-e)*math.cos(6.2832*t),(D/2-e)*math.sin(6.2832*t)),64),2,5)]
        P['丁字']=[(S((m,lo),(m,hi-e)),2,5),(S((x0+1.5,hi-e),(x1-1.5,hi-e)),2,6)]
        P['人字']=[(S((m,lo),(m,lo+7)),0,9),(S((m,lo+7),(x0+8,hi-6)),2,5),(S((m,lo+7),(x1-8,hi-6)),2,5)]
        P['扇形']=[(S((m,lo),(m,lo+12)),0,9)]+[(_curve(lambda t,r=r:(m+r*math.cos(math.pi*(.06+.88*t)),lo-4+r*math.sin(math.pi*(.06+.88*t)))),2,5) for r in np.arange(17,max(D,L*.6),20.5)]+[(S((m,lo+12),(m,hi-6)),0,9)]
        P['大弯路']=[(S((m,lo),(m,lo+5)),0,9),(_curve(lambda t:(x0+9+(L-18)*(t),lo+e+(D-2*e)*(.5-.5*math.cos(math.pi*2*t)))),2,5)]
        P['斜街']=[(S((m,lo),(m,lo+5)),0,9),(S((x0+3,lo+7),(x1-3,hi-7)),2,6),(S((x0+3,hi-11),(0,0)),2,4),(S((x1-3,lo+11),(0,0)),2,4)]
        P['半环']=[(S((m,lo),(m,lo+e)),0,9),(_curve(lambda t:((L/2-e)*math.cos(math.pi*t),lo+e+(D-2*e)*math.sin(math.pi*t))),2,5),(S((x0+e,lo+e),(x1-e,lo+e)),2,6)]
    if D>=12.8:
        v=lo+3.6;P['单排']=[(S((x0+1.5,v),(x1-1.5,v)),1,6),(S((m,lo),(m,v)),0,9)]
        P['隔树单排']=[(S((x0+1.5,v),(x1-1.5,v)),1,2),(S((m,lo),(m,v)),0,9)]
        if D>=15: P['弧形单排']=[(S((m,lo),(m,v)),0,9),(_curve(lambda t:(x0+2+(L-4)*t,v+min(D-12.6,4.5)*(1-(2*t-1)**2))),1,4)]
        if D>=15: P['斜线单排']=[(S((m,lo),(m,v)),0,9),(S((x0+2,v),(x1-2,v+min(D-12.6,6))),1,5)]
    if L>=18:
        u=cl(m,x0+e,x1-e);P['直进']=[(S((m,lo),(u,lo+5),(u,hi-1.5)),2,5)]
        P['直进隔树']=[(S((m,lo),(u,lo+5),(u,hi-1.5)),2,2)]
        if D>=19:
            w1,w2=x0+e,x1-e;far=w1 if m>0 else w2;P['转角']=[(S((m,lo),(m,lo+4)),0,9),(S((m,lo+4),(far,lo+4),(far,hi-1.5)) if abs(far-m)>3 else S((m,lo+4),(m,hi-1.5)),2,4)]
            P['弯进']=[(_curve(lambda t:(m+(far-m)*(.5-.5*math.cos(math.pi*t)),lo+(D-1.5)*t)),2,3)]
    return P
def lay(P,lot,th,aw):
    A=unary_union([l.buffer(aw/2+(.0 if s else .0),cap_style=1 if s else 2) for l,s,_ in P]).intersection(lot);St=[];used=[]
    for l,s,grp in P:
        if not s: continue
        st=BW/math.sin(th);c=(BD*math.sin(th)+BW*math.cos(th))/2+aw/2+.05
        for sg in((1,-1) if s==2 else (1,)):
            n=int((l.length+3)/st);i=0;pos=(l.length-(n-1)*st)/2;run=0;tag=len(used)*0+id(l)%9973*2+(sg>0)
            for i in range(n):
                q=pos+i*st+0
                if grp and i%(grp+1)==grp: continue
                q=min(max(q,0),l.length);p=l.interpolate(q);t=dirat(l,q);x,y=p.x-math.sin(t)*c*sg,p.y+math.cos(t)*c*sg;h=t+(math.pi/2 if sg>0 else -math.pi/2)-(math.pi/2-th)*sg*1.;a=h-math.pi/2;r=bayrect(x,y,a)
                if not lot.contains(r) or r.intersection(A).area>.7 or any(r.intersection(z[0]).area>.08 for z in used if abs(z[1]-x)<8 and abs(z[2]-y)<8): continue
                f=(x-math.cos(h)*(BD/2+.9),y-math.sin(h)*(BD/2+.9))
                if A.distance(Point(f))>.6: continue
                used.append((r,x,y,a,(tag,i//(grp+1)),i))
    return A,used
def sty(x,y,nm):
    T=dict(snow=('雪','北角','铜栗'),desert=('绿洲','风沙','岔口','驼'),old=('旧城','盐田'),tile=('枫','樱','灯河','白鹤','雾泉','千层','茶山','鹿鸣','杉','花见'),sea=('西湾','南灯','鹭湾','青榄','渡口','海边','海门','椰'),wood=('森林','半山','落羽','桥头','风草'),town=('小叶','长桥','满篮'))
    for k,v in T.items():
        if any(z in (nm or '') for z in v): return k
    return 'city' if 24600<x<26400 and 9500<y<11600 else 'tile' if x>22000 else 'town'
SY=dict(snow=('snowcan',('pine',),('stall_s','stall_a'),'parking'),desert=('clothcan',('palm','olive'),('stall_k','stall_s'),'sandp'),old=('tilecan',('round','olive'),('stall_s','stall_b'),'sandp'),tile=('woodcan',('redmaple','sakura','jpine'),('stall_b','stall_g','stall_k'),'parking'),sea=('solcan',('palm','round'),('stall_k','stall_g','stall_b'),'sandp'),wood=('solcan',('birch','round','pine'),('stall_g','stall_k'),'parking'),town=('solcan',('round','sakura'),('stall_a','stall_b','stall_g'),'parking'),city=('solcan',('ginkgo','round'),('stall_a','stall_b'),'parking'))
_hbp=[b['g'] for b in BL if b['k'] not in('arcade','footbridge','canopy')];_htp=STRtree(_hbp);TAKEN=collections.Counter();TK2=set();PKREC=[];_ml=W['surf']['mo'];_mlt=STRtree(_ml) if _ml else None;_new=[];_dropA=[];_cars=('car','car2','car_r','car_g','car_y','car_w','car_v')
_KEEPX=('trolley','snowheap','bus','lorry','van','bs_pole','wellhead','skip_g','skip_b','skip_r','skip_y')
LOTS.sort(key=lambda L:-L['a']['g'].area)
for L in LOTS:
    a=L['a'];g=a['g'];c=g.centroid;r=list(g.minimum_rotated_rectangle.exterior.coords);q=_mlt.query(g.buffer(.7),predicate='intersects') if _mlt else [];gate=None;gd=None
    if len(q): z=max((_ml[i] for i in q),key=lambda l:l.length);gate=z.interpolate(.5,normalized=True);gd=math.atan2(z.coords[-1][1]-z.coords[0][1],z.coords[-1][0]-z.coords[0][0])
    else:
        j=UT.query_nearest(g,max_distance=9)
        if len(j): gate=shapely.shortest_line(g,UP[int(j[0])]).interpolate(0)
    if gate is None or(not len(q) and not any(UP[int(i)].intersection(gate.buffer(9)).area>45 and UP[int(i)].distance(g)<2.5 for i in UT.query(g.buffer(2.5)))):
        NT['car park without a way in']+=1;print('car park without a way in',[round(v) for v in c.coords[0]]);a['k']='court' if a['k']!='grass_p' else a['k'];PT[:]=[p for p in PT if not((p[0] in('bay','baya','evpost','arrow','giveway') or p[0] in _cars) and g.contains(Point(p[1],p[2])))];continue
    e=min(range(4),key=lambda i:LineString([r[i],r[i+1]]).distance(gate)+(7*abs(math.sin(gd-math.atan2(r[i+1][1]-r[i][1],r[i+1][0]-r[i][0]))) if gd is not None else 0));p0,p1=r[e],r[e+1];Lw=math.dist(p0,p1);t=math.atan2(p1[1]-p0[1],p1[0]-p0[0]);nx,ny=-math.sin(t),math.cos(t)
    if (c.x-p0[0])*nx+(c.y-p0[1])*ny<0: p0,p1=p1,p0;t+=math.pi;nx,ny=-nx,-ny
    Dp=math.dist(r[(e+1)%4],r[(e+2)%4]);cx,cy=(p0[0]+p1[0])/2+nx*Dp/2,(p0[1]+p1[1])/2+ny*Dp/2
    F=lambda u,v:(cx+_rot(u,v,t)[0],cy+_rot(u,v,t)[1]);I=lambda x,y:_rot(x-cx,y-cy,-t);toL=lambda G:affinity.rotate(affinity.translate(G,-cx,-cy),-t,origin=(0,0),use_radians=True);toW=lambda G:affinity.translate(affinity.rotate(G,t,origin=(0,0),use_radians=True),cx,cy)
    mu,ly=I(gate.x,gate.y);base=toL(g);odd=base.area<.93*Lw*Dp;ly=ly if abs(ly+Dp/2)>1.2 or odd else -Dp/2;nm=L['st'] or L.get('rest') or min(W['pois'],key=lambda p:math.dist((p['x'],p['y']),(c.x,c.y)))['n'];S=sty(c.x,c.y,nm);can,trees,pav,apron=SY[S];big=L['st'] is not None or bool(L.get('rest'))
    hs=[toL(_hbp[i]) for i in _htp.query(g,predicate='intersects')];ob=_uu([h.buffer(2.2,join_style=2) for h in hs]);hx=_uu(hs);x0,x1,lo,hi=-Lw/2,Lw/2,-Dp/2,Dp/2;far=x1 if mu<0 else x0;s_=1 if far>0 else -1
    SHAPE={'方':base.buffer(-2.5).buffer(2.5),'斜角':base.difference(Polygon([(far,hi),(far-s_*min(15,Lw*.3),hi),(far,hi-min(13,Dp*.35))])),'大圆角':base.buffer(-min(9,Dp*.24,Lw*.24)).buffer(min(9,Dp*.24,Lw*.24),quad_segs=10).union(base.intersection(box(mu-9,lo-1,mu+9,lo+12))),'缺角':base.difference(box(*sorted((far-s_*Lw*.2,far+s_*.1)),hi-Dp*.28,hi+1)) .buffer(-1.5).buffer(1.5),'斜边':base.difference(Polygon([(far+s_,lo),(far+s_,hi+1),(far-s_*Lw*.16,hi+1),(far-s_*.2,lo)]))} if not hs else {'方':base}
    if L['ex']:                                          # the footpath may stop a little short of the plot
        _d=g.distance(Point(L['ex']))
        if _d>.8: L['ex']=shapely.shortest_line(Point(L['ex']),g).coords[-1] if _d<9 else None
    ex=I(*L['ex']) if L['ex'] else None;cand=[]
    for sh,lot in SHAPE.items():
        if lot.geom_type!='Polygon' or lot.distance(Point(mu,ly))>(2.2 if odd else 1.2): continue
        if ex and lot.distance(Point(ex))>(1 if sh!='方' else 3): continue
        fr=lot.difference(ob) if hs else lot;hq=hs or odd;fr=max(poly(fr),key=lambda z:z.area,default=None)
        if fr is None: continue
        if hq:                                           # plan inside the largest free block that touches the way in
            b=[];xs=np.linspace(x0,x1,17);ys=np.linspace(lo,hi,13);fb=fr.buffer(.4)
            for i in range(17):
                for j in range(i+3,17):
                    for k in range(13):
                        for m in range(k+2,13):
                            z=(xs[i],ys[k],xs[j],ys[m]);w_=(z[2]-z[0])*(z[3]-z[1])
                            if w_>150 and (not b or w_>b[0]) and fb.contains(box(*z)): b=[w_,z]
            if not b: continue
            z=b[1]
        else: z=(x0,lo,x1,hi)
        LL,DD=z[2]-z[0],z[3]-z[1];ox,oy=(z[0]+z[2])/2,(z[1]+z[3])/2;pm=max(z[0]+4,min(z[2]-4,mu))-ox
        for nm_,P in plans(LL,DD,pm,s_).items():
            for th in(90,60,45,75):
                if th<90 and nm_ in('环路','椭圆环','扇形','一条弯路','大弯路','半环') and th==45: continue
                P_=[(affinity.translate(l,ox,oy),s,n) for l,s,n in P]
                if hq or z[1]>lo+.5 or abs(pm+ox-mu)>.5: P_.append((LineString([(mu,ly),(pm+ox,z[1]+4)]),0,9))
                zone=fr.buffer(-.55,join_style=2)
                if ex:                                   # the footpath goes on into the plot, past the first bays
                    ce=lot.centroid;dl=math.dist(ex,(ce.x,ce.y)) or 1;f=min(1,(BD+7.5)/dl);wk=LineString([ex,(ex[0]+(ce.x-ex[0])*f,ex[1]+(ce.y-ex[1])*f)]).buffer(1.5,cap_style=2);zone=_uu(poly(zone.difference(wk)))
                else: wk=None
                A,B_=lay(P_,zone if zone.geom_type=='Polygon' else zone,math.radians(th),6.4 if th==90 else 5.)
                if hq and (A.is_empty or max(poly(A),key=lambda u:u.area).distance(Point(mu,ly))>2.6 or any(max(poly(A),key=lambda u:u.area).distance(b[0])>.5 for b in B_)): continue
                if len(B_)>=(2 if g.area<260 else 3): cand.append((len(B_),nm_,th,sh,lot,fr,A,B_,wk,P_))
    if not cand: NT['car park left as it was']+=1;print('left as it was',[round(v) for v in c.coords[0]],a['k'],round(g.area),'bays',L['n0'],'gate',round(mu,1),round(lo,1),'size',round(Lw),round(Dp),'ex',ex,'houses',len(hs),{s:(round(z.distance(Point(mu,lo)),1),round(z.distance(Point(ex)),1) if ex else 0) for s,z in SHAPE.items()});continue
    mx=max(q[0] for q in cand);fre=[q for q in cand if (q[1],q[2],q[3]) not in TK2];ok=[q for q in fre if q[0]>=mx*(.84 if L['n0']>=60 else .72)] or [q for q in fre if q[0]>=mx*.4] or fre or cand
    k=min(ok,key=lambda q:(3.2*TAKEN[q[1]]+4*((q[1],q[2]) in TK2)+(9 if (q[1],q[2],q[3]) in TK2 else 0)-2.2*q[0]/mx+_pr2.random()*.8));TAKEN[k[1]]+=1;TK2|={(k[1],k[2]),(k[1],k[2],k[3])}
    n,plan,th,sh,lot,fr,A,B_,wk,P_=k
    PT[:]=[p for p in PT if not((p[0] in('bay','baya','arrow','evpost','lamp','psign','bikerack','blooms','bench','bin','tyre','flowerbed','van','trolley','cone','shrub','hedge','grate') or p[0] in _cars or p[0] in('round','palm','pine','sakura','redmaple','jpine','ginkgo','birch','olive','cypress','bamboo_t')) and abs(p[1]-c.x)<90 and abs(p[2]-c.y)<90 and g.buffer(.4).contains(Point(p[1],p[2])))]
    BL[:]=[b for b in BL if not(b['k']=='canopy' and b['g'].intersects(g) and g.contains(b['g'].centroid) and big)]
    inn=lot.buffer(-.35);sb=_uu([b[0] for b in B_]).buffer(.03);aa=A.buffer(1.6).buffer(-1.6).intersection(inn);aa=aa.difference(sb);w_=wk.intersection(inn).difference(A).difference(sb) if wk is not None else Polygon()
    am=[Point(I(p[1],p[2])).buffer(3.4) for p in PT if p[0] in('ambulance','firetruck','lorry','bus') and abs(p[1]-c.x)<90 and abs(p[2]-c.y)<90 and g.contains(Point(p[1],p[2]))];bz=_uu([h.buffer(1.8,join_style=2) for h in hs]+am) if hs or am else Polygon();green=inn.difference(_uu([sb,aa,w_,bz,wk if wk is not None else Polygon()]));green=[u.buffer(-.25).buffer(.25) for u in poly(green.buffer(-.55).buffer(.4))];green=[v for u in green for v in poly(u) if v.area>1.6]
    a['g']=toW(lot);a['k']=apron if a['k']!='grass_p' else 'grass_p';a['pri']=1.7;pk=_pr2.choice(pav);put=lambda kd,G,pr:[AR.append(dict(k=kd,g=toW(u),pri=pr)) for u in poly(G) if u.area>.3]
    put(pk,_uu([b[0] for b in B_]),1.75)
    for u in green: put('pkisle',u,1.8)
    if not w_.is_empty: put('pkwalk',w_,1.85)
    def pt(nm,u,v,a_,s=1): x,y=F(u,v);_new.append((nm,x,y,a_+t,s))
    tgt=ex or (mu,ly);dis=set(sorted(range(n),key=lambda i:math.dist(B_[i][1:3],tgt))[:max(1,round(n*.045))]);rest=[i for i in range(n) if i not in dis];evs=set(sorted(rest,key=lambda i:math.dist(B_[i][1:3],tgt))[:max(1,n//11)]);runs=collections.defaultdict(list);late=[]
    for i,b in enumerate(B_): runs[b[4]].append(i)
    fl=_pr2.uniform(.45,.75);share=_pr2.choice((.35,.45,.55,.65)) if n>7 else .4;cov=0;RR=[q for q in runs.values() if len(q)>1] or list(runs.values());_pr2.shuffle(RR);covd=set()
    for q in RR:
        if cov<n*share: covd|=set(q);cov+=len(q)
    for i,(rc,x,y,a_,tg,_) in enumerate(B_):
        pt('bayh' if i in dis else 'bayg',x,y,a_)
        if i in evs: pt('evpost',x+_rot(BW/2-.3,BD/2-.3,a_)[0],y+_rot(BW/2-.3,BD/2-.3,a_)[1],a_)
        if _pr2.random()<fl*(.4 if i in dis else 1): pt(_pr2.choice(_cars),x+_rot(0,-.25,a_)[0],y+_rot(0,-.25,a_)[1],a_+math.pi/2+(math.pi if _pr2.random()<.3 else 0))
        if i in covd: late.append((can,*F(*[p+q for p,q in zip((x,y),_rot(0,.55,a_))]),a_+t,1))
    for u in green:
        q=u.representative_point()
        if u.buffer(-1.3).is_empty: continue
        z=list(poly(u.buffer(-1.3)));m=0
        for v in z:
            cs=[v.representative_point()] if v.area<16 else [];tr=0
            while v.area>=16 and tr<60 and len(cs)<min(9,v.area/22+1):
                tr+=1;bb=v.bounds;o=Point(_pr2.uniform(bb[0],bb[2]),_pr2.uniform(bb[1],bb[3]))
                if v.contains(o) and all(o.distance(w)>5.2 for w in cs): cs.append(o)
            for j,o in enumerate(cs):
                if (j+m)%4==3: pt('lamp',o.x,o.y,0,.9)
                elif u.area>5: pt(_pr2.choice(trees),o.x,o.y,_pr2.uniform(0,6),_pr2.uniform(.5,.72))
            m+=1
        if u.area>14:
            for _ in range(int(u.area/16)):
                bb=u.bounds;o=Point(_pr2.uniform(bb[0],bb[2]),_pr2.uniform(bb[1],bb[3]))
                if u.buffer(-.7).contains(o): pt('blooms',o.x,o.y,_pr2.uniform(0,6),.6)
    for l,s,_ in P_:                                     # which way to drive
        for q in np.arange(8,l.length-5,21):
            p=l.interpolate(q);w=dirat(l,q)
            if s and A.contains(p): pt('arrow',p.x,p.y,w,.8)
    d=dirat(P_[0][0],0) if math.dist(P_[0][0].coords[0],(mu,ly))<3 else math.pi/2;side=1 if mu<0 else -1;pt('giveway',mu,ly+.75,0) if not odd else None
    if n>=16:
        z=Point(mu+side*4.6,ly+3.2);pt('booth',z.x,z.y,0);pt('boom',mu+side*3.1,ly+3.4,math.pi if side>0 else 0)
    else: pt('paypost',mu+side*3.9,ly+1.7,0)
    pt('psign',mu-side*4.2,ly+.7,-t)
    if ex and wk is not None:
        l_=LineString([ex,(lot.centroid.x,lot.centroid.y)]);h_=math.atan2(l_.coords[1][1]-ex[1],l_.coords[1][0]-ex[0]);z=l_.interpolate(3.4);pt('bikeshed',z.x-math.sin(h_)*4.4,z.y+math.cos(h_)*4.4,h_+math.pi/2) if not _uu([sb,aa]).intersects(Point(z.x-math.sin(h_)*4.4,z.y+math.cos(h_)*4.4).buffer(1.6)) else None
    _new+=late
    for l in W['labels']:
        if '停车场' in l.get('t','') and '位' in l['t'] and g.buffer(3).contains(Point(l['x'],l['y'])): l['t']=f'停车场 {n} 位'
    PKREC.append(dict(名=(L['st'] or nm)+'停车场',x=round(c.x),y=round(c.y),车位=n,无障碍=len(dis),充电位=len(evs),排法=plan,车位角度=th,地块=sh,棚下车位=len(covd),棚=dict(solcan='太阳能板',snowcan='斜的太阳能板，雪会自己滑下来',clothcan='布棚，布上缝着软太阳能片',tilecan='瓦棚，不装板',woodcan='木棚，板子装在朝南的一面')[can],千瓦=round(len(covd)*(0 if can=='tilecan' else 2.4 if can in('clothcan','woodcan') else 4.4))));NT['car park laid out']+=1
PT.extend(_new);json.dump(PKREC,open('/tmp/h/parks.json','w'),ensure_ascii=False,indent=1)
print('car parks',len(PKREC),'bays',sum(r['车位'] for r in PKREC),collections.Counter(r['排法'] for r in PKREC),'same plan, angle and plot',[k for k,v in collections.Counter((r['排法'],r['车位角度'],r['地块']) for r in PKREC).items() if v>1])
