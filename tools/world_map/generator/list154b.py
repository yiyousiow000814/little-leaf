t9=time.time()
# ---- garages: the paving in front of the door reaches from the wall to the pavement
gd=[i for i,p in enumerate(PT) if p[0]=='gdoor'];GA=[]
for i in gd:
    p=PT[i];F=frame(p);z=Point(p[1:3]).buffer(14);W_=near(WT,S['w'],z);M_=near(MT,HARD,z);B_=near(BT,bg,z);hard=uu([W_,M_]);r=random.Random(int(p[1]*10)*31+int(p[2]*10));xs=None;kx=None
    for k in range(3,100):
        q=Point(F(-k*.1,0))
        if xs is None and hard.contains(q): xs=-k*.1
        if M_.contains(q): kx=-k*.1;break
    ps=[int(j) for j in PTt.query(Point(F(-3,0)).buffer(8.5),predicate='contains') if PT[int(j)][0]=='dropk' or PT[int(j)][0].startswith('cway')]
    me=[j for j in ps if abs(math.sin(PT[j][3]-p[3]))<.05 and math.cos(PT[j][3]-p[3])>0 and abs(-(PT[j][1]-p[1])*math.sin(p[3])+(PT[j][2]-p[2])*math.cos(p[3]))<.35]
    drop|={j for j in me if PT[j][0].startswith('cway')}
    if kx is not None:
        for j in me:
            if PT[j][0]=='dropk': mv[j]=F(kx+.1+1.5,0)
        if not [j for j in me if PT[j][0]=='dropk']: newP.append(('dropk',*F(kx+.1+1.5,0),p[3],1))
    if xs is None or xs>-.45: continue
    m=min(1.4,max(.4,-xs*.3));h=1.6;f=.65 if xs<-1.2 else .25
    side=lambda s:[F(xs-.9,s*(h+f)),F(xs,s*(h+f)),F(xs+m*.3,s*(h+f*.42)),F(xs+m*.65,s*(h+f*.12)),F(xs+m,s*h),F(.3,s*h)]
    g=Polygon(side(-1)+side(1)[::-1]).buffer(0);dd=g.difference(B_);q=[u for u in _p(dd) if u.distance(Point(F(xs,0)))<.3]
    if q: GA.append(dict(g2=max(q,key=lambda u:u.area),r=r,F=F,p=p,xs=xs))
st5=[(p[1],p[2],p[0][-1]) for p in(d['p'] for d in D)];sT=STRtree([Point(q[:2]) for q in st5])
for d in GA: d['k']=st5[int(sT.nearest(Point(d['p'][1:3])))][2];d['mat']=SK[d['k']][d['r'].randrange(6)];d['mat']='dvf' if d['mat']=='dvw' else d['mat']
_c['aprons before garages']=len(GA)
for d in GA:
    for j in YT.query(d['g2'].buffer(.15),predicate='intersects'):
        j=int(j);(addY if AR[YI[j]]['k'] in('court','court_d','yard','sandlot','snowlot') else cutY)[j].append(d['g2'])
        if AR[YI[j]]['k'] in('court','court_d','yard','sandlot','snowlot'): d['yard']=j
    for j in LT.query(d['g2'].buffer(.4),predicate='intersects'): wc[wi[int(j)]].append(d['g2'].buffer(.4,join_style=2))
print('garages',len(GA),round(time.time()-t9),flush=True)
# ---- doors for the homes that have none, and the way from the door to the street, to the drive or over the yard
AD=D+GA;AT=STRtree([d['g2'] for d in AD]);FA=[g for g in S['f']]
def edges(g):
    q=list(shapely.geometry.polygon.orient(g.simplify(.05),1).exterior.coords)
    for a,b in zip(q,q[1:]):
        L=math.dist(a,b)
        if L>=1.9: yield a,b,L,((b[1]-a[1])/L,-(b[0]-a[0])/L)
doorP=[];shp={'house','machiya','cabin','chalet','adobe','stone','shop','gassho','hut','shop_b'};gT=STRtree([Point(d['F'](0,0)) for d in GA] or [Point(0,0)])
PAVY=[g for g,i in zip(YG,YI) if AR[i]['k'] in PAVED];PYT=STRtree(PAVY)
for i,b in enumerate(BL):
    if b['g'].geom_type!='Polygon' or b['k'] not in shp or b['g'].area<18: continue
    has=bool(b.get('door') and b.get('dr'))
    if b.get('door') and not has: continue
    z=b['g'].buffer(20);W_=near(WT,S['w'],z);M_=near(MT,HARD,z);F_=near(FT,S['f'],z);Bo=uu([clp(bg[int(j)],z) for j in BT.query(z,predicate='intersects') if int(j)!=i]);DR=uu([AD[int(j)]['g2'] for j in AT.query(z,predicate='intersects')]);PV=near(PYT,PAVY,z)
    way=uu([W_,F_,M_]);best=None
    if has: cand=[(b['door'],(math.cos(b['dr'][0]),math.sin(b['dr'][0])),0)]
    else:
        cand=[]
        for a,c,L,n in edges(b['g']):
            for f in(.5,.3,.7,.18,.82):
                s=min(max(f*L,.95),L-.95);cand.append(((a[0]+(c[0]-a[0])*s/L,a[1]+(c[1]-a[1])*s/L),n,abs(f-.5)*1.5+(1.5 if L<4 else 0)))
    for q,n,pen in cand:
        o=(q[0]+n[0]*.05,q[1]+n[1]*.05);e=(q[0]+n[0]*16,q[1]+n[1]*16);ray=LineString([o,e]);O=Point(q)
        if not has and (Bo.distance(Point(q[0]+n[0]*1.2,q[1]+n[1]*1.2))<1.05 or any(GA[int(k)]['p'] and O.distance(Point(GA[int(k)]['p'][1:3]))<2.6 for k in gT.query(O,predicate='dwithin',distance=2.6))): continue
        hb=Bo.intersection(ray);lim=O.distance(hb) if not hb.is_empty else 99
        best2=None
        for T,w_,typ in((way,0,'w'),(DR,1.2,'d'),(PV,.6,'p')):
            x=T.intersection(ray) if not T.is_empty else T
            if not x.is_empty and O.distance(x)<lim-.6:
                d_=O.distance(x)
                if best2 is None or d_+w_<best2[0]: best2=(d_+w_,d_,typ,None)
        if best2 is None or best2[1]>9:                              # not straight ahead: out of the door and round to the nearest paving
            for T,w_,typ in((way,2.5,'w'),(DR,2.2,'d')):
                if T.is_empty: continue
                u=Point(q[0]+n[0]*1.5,q[1]+n[1]*1.5);t=shapely.ops.nearest_points(u,T)[1];l=LineString([q,(u.x,u.y),(t.x,t.y)])
                if l.length<18 and LineString([(u.x,u.y),(t.x,t.y)]).distance(Bo)>.75 and LineString([(u.x+n[0]*.1,u.y+n[1]*.1),(t.x,t.y)]).distance(b['g'])>.7 and (best2 is None or l.length+w_<best2[0]): best2=(l.length+w_,l.length,typ,l)
        if best2 is None: continue
        s=best2[0]+pen
        if best is None or s<best[0]: best=(s,q,n,best2)
    if best is None: _c['no way to the door' if has else 'no room for a door']+=1;continue
    s,q,n,(_,d_,typ,l)=best;r=random.Random(int(q[0]*10)*17+int(q[1]*10))
    if not has:
        b['door']=(q[0],q[1]);b['dr']=(math.atan2(n[1],n[0]),3 if d_<.45 else 1 if d_<1.3 or r.random()<.5 else 2);_c['doors made']+=1
    if typ=='p' or d_<.5: continue
    w=.6+.08*r.random();l=l or LineString([q,(q[0]+n[0]*(d_+.35),q[1]+n[1]*(d_+.35))]);g=l.buffer(w,cap_style=2,join_style=1).difference(uu([Bo,b['g']]))
    g=max(_p(g),key=lambda u:u.area) if _p(g) else None
    if g is None: continue
    if has:                                                      # is there one already?
        t=way if typ=='w' else uu([way,DR])
        mid=l.interpolate(.5,normalized=True)
        if len(BT.query(mid,predicate='intersects')): continue
    k=st5[int(sT.nearest(Point(q)))][2];doorP.append(dict(g=g,k=k,r=r));_c['paths to doors']+=1
    for j in LT.query(g.buffer(.25),predicate='intersects'): wc[wi[int(j)]].append(g.buffer(.25,join_style=2))
print('doors',dict(_c),round(time.time()-t9),flush=True)
exec(open('/tmp/h/list154c.py').read())
