# places put back on the checker's list: bus yards of the stations, yard gates, loose ends (after list28; uses its helpers)
from shapely.geometry import box
_Q29=_c28.Counter()
def _busyard29():                                             # buses stand on their own yard with a way in and a way out, not among the people on the square
    M=[(m,g) for m,v in S['m'].items() for g in v];MT=STRtree([g for _,g in M]);bt=STRtree([b['g'] for b in BL])
    for a in list(AR):
        if a['k']!='plaza' or a['g'].area<1500: continue
        B=[p for p in PT if p[0]=='bus' and a['g'].contains(Point(p[1:3]))]
        if len(B)<3: continue
        t=(math.cos(B[0][3]),math.sin(B[0][3]));n=(-t[1],t[0]);o=B[0][1:3];uv=[((p[1]-o[0])*n[0]+(p[2]-o[1])*n[1],(p[1]-o[0])*t[0]+(p[2]-o[1])*t[1]) for p in B];P=lambda u,v:(o[0]+n[0]*u+t[0]*v,o[1]+n[1]*u+t[1]*v)
        u0,u1=min(u for u,_ in uv)-6.5,max(u for u,_ in uv)+6.5;v0,v1=min(v for _,v in uv)-8,max(v for _,v in uv)+8;s=None
        for f in range(8,60):
            for e in(1,-1):
                q=Point(P((u0+u1)/2,(v0+v1)/2+e*f))
                if len(MT.query(q,predicate='within')): s=(e,f,M[int(MT.query(q,predicate='within')[0])][0]);break
            if s: break
        if s is None: continue
        e,f,m=s;vm=(v0+v1)/2;edge=v1 if e>0 else v0;far=vm+e*(f+.6);x0,x1=u0,u1
        ap=edge+e*7                                             # room to turn in front of the bays
        def bx(ua,ub,va,vb): return Polygon([P(ua,va),P(ub,va),P(ub,vb),P(ua,vb)])
        yard=bx(x0,x1,v0-1 if e>0 else v1+1,ap);Y=[yard]
        for k in(x0,x1-7): Y.append(bx(k,k+7,ap-e*.5,far))
        g=unary_union(Y).buffer(2.4,join_style=1).buffer(-2.4).buffer(-1.4,join_style=1).buffer(1.4,join_style=1).difference(unary_union([z for _,z in M if z.distance(yard)<60]).buffer(-.02))
        if len(bt.query(g,predicate='intersects')): _Q29['no room for a bus yard']+=1;continue
        g=unary_union(_pg(g,20));AR[:]=[x for x in AR if not(x['k']=='asphalt' and x['g'].area<90 and x['g'].distance(g)<.5)];AR.append(dict(k='asphalt',g=g,pri=1.95))
        z=g.buffer(.5);PT[:]=[p for p in PT if p[0]=='bus' or not z.contains(Point(p[1:3])) or str(p[0]).startswith('zeb')];LN[:]=[q for l in LN for q in([l] if not l['l'].intersects(z) or l['k'] in('pipe','cable') else [dict(l,l=w) for w in _ln(l['l'].difference(z),1.5)])];_clip28(g.buffer(-.02),('f','pa','ed'))
        w=[y for y in S['w'] if y.intersects(g)];i={id(y) for y in w};S['w'][:]=[y for y in S['w'] if id(y) not in i]+[c for y in w for c in _pg(y.difference(g),.4)]
        us=sorted(u for u,_ in uv)                            # islands to wait on between the buses
        for p,q in zip(us,us[1:]):
            if q-p>6.5: c=(p+q)/2;AR.append(dict(k='platform',g=bx(c-1.2,c+1.2,v0+1.5,v1-1.5).buffer(.0),pri=2.1))
        _Q29['bus yard']+=1
def _ends29():                                                # an alley does not run out into empty sand
    A=[r for r in RD if r['c']=='alley'];E=STRtree([r['l'] for r in RD]);H=STRtree([b['g'] for b in BL]);X=STRtree([a['g'] for a in AR if a['k'] in('plaza','court','court_d','yard','park','pier','quay','deck','farm','asphalt','platform')])
    for r in A:
        if r['l'].length<14: continue
        for e in(0,1):
            l=r['l'] if e==0 else LineString(list(r['l'].coords)[::-1]);q=Point(l.coords[0][:2])
            if len(E.query(q,predicate='dwithin',distance=2.6))>1 or len(X.query(q,predicate='dwithin',distance=4)) or len(H.query(q,predicate='dwithin',distance=8)): continue
            s=0
            while s<l.length and not len(H.query(l.interpolate(s),predicate='dwithin',distance=5)): s+=1
            if s<9 or s>45 or s>l.length-6: continue
            gone=substring(l,0,s);keep=substring(l,s,l.length);_clip28(gone.buffer(r['w']/2+.4,cap_style=2),('f','pa','ed'));r['l']=keep if e==0 else LineString(list(keep.coords)[::-1]);r['br']=[b for b in r.get('br') or [] if b.distance(r['l'])<1];_Q29['alley into nothing cut']+=1;print('alley cut',[round(v) for v in q.coords[0]],s)
def _single29():
    i={id(a) for a in AR if a['k']=='asphalt' and a.get('yd') and a['g'].distance(Point(13739,6517))<2 and a['g'].area<1500};AR[:]=[a for a in AR if id(a) not in i]
    g=Polygon([(25423,7181.5),(25414,7180),(25401,7180),(25401,7173.8),(25414,7173.8),(25425,7177.5)]);AR.append(dict(k='asphalt',g=g));LN[:]=[q for l in LN for q in([l] if not l['l'].intersects(g) else [dict(l,l=u) for u in _ln(l['l'].difference(g.buffer(.3)),1.)])];PT[:]=[p for p in PT if not g.buffer(.6).contains(Point(p[1:3]))]
    PT.extend([('woodpost',25405,7173.2,0,1),('woodpost',25405,7180.7,0,1)]);_Q29['gate of the goods yard']+=1
    for a in AR:                                              # moss at a spring has no corners
        if a['k']=='mossbed' and a['g'].geom_type=='Polygon' and a['g'].area>60:
            q=a['g'];r=min(6.,math.sqrt(q.area)*.22);z=q.buffer(-r).buffer(r*2,quad_segs=10).buffer(-r,quad_segs=10);
            if z.geom_type!='Polygon' or z.is_empty: continue
            c=list(z.exterior.segmentize(2.).coords)[:-1];n=len(c);x0,y0=z.centroid.coords[0];ph=x0%6.28;o=[]
            for i,(x,y) in enumerate(c): f=1+.055*math.sin(5*i/n*2*math.pi+ph)+.035*math.sin(11*i/n*2*math.pi+ph*2);o.append((x0+(x-x0)*f,y0+(y-y0)*f))
            a['g']=Polygon(o).buffer(0);_Q29['moss without corners']+=1
    y=next((a['g'] for a in AR if a['k']=='yard' and a['g'].distance(Point(10015,5796))<1 and 5500<a['g'].area<7000),None)
    if y is not None:
        for i,p in enumerate(PT):
            if str(p[0]).startswith('cont_') and math.dist(p[1:3],(9944,5760))<24: d=14. if p[1]<9938 else 7.;PT[i]=(p[0],p[1]-.371*d,p[2]+.928*d,*p[3:]);_Q29['containers inside the yard']+=1
        C=[Point(p[1:3]) for p in PT if str(p[0]).startswith('cont_') and math.dist(p[1:3],(9944,5766))<26];PT[:]=[p for p in PT if not(str(p[0]).split('_')[0] in _TREES28 and any(c.distance(Point(p[1:3]))<6.5 for c in C))] if C else PT
    c=[a['g'] for a in AR if a['k'] in('court','lawn') and a['g'].distance(Point(22150,7314))<16 and 800<a['g'].area<2900]
    if len(c)>1:
        U=max(_pg(unary_union([q.buffer(.4) for q in c])),key=lambda q:q.area);gap=None
        for l in LN:
            if l['k']=='fence' and l['l'].distance(Point(22150,7300))<36 and 150<l['l'].length<180: e=U.exterior;p=l['l'].coords[0];s=e.project(Point(p[:2]));q=LineString([e.interpolate((s+d)%e.length).coords[0] for d in [x*.5 for x in range(int((e.length-1)*2))]]).simplify(.05);l['l']=q;_Q29['fence of the waterworks']+=1;break
        R=[r for r in RD if r['l'].distance(U)<3 and r['c'] in('lane','rural','street','path','alley')];z=unary_union([r['l'].buffer(r['w']/2+.5) for r in R]) if R else None
        if z is not None: LN[:]=[w for l in LN for w in([l] if l['k']!='fence' or l['l'].distance(Point(22150,7300))>40 or not l['l'].intersects(z) else [dict(l,l=u) for u in _ln(l['l'].difference(z),1.)])]
    i={id(a) for a in AR if a['k']=='quarry' and a['g'].area<700 and min(math.dist(a['g'].centroid.coords[0],q) for q in((13799,5242),(13791,5213)))<3};AR[:]=[a for a in AR if id(a) not in i];_Q29['heaps without a use']+=len(i)
    r=_rd28((21746.1,12266.5),(21764.2,12419.4))
    if r: C=[p[:2] for p in r['l'].coords];r['l']=LineString([C[0]]+[p for p in C[1:] if p[1]>12266.6]);_clip28(Polygon([(21742,12256),(21750,12256),(21750,12264.9),(21742,12264.9)]),('f','pa','ed'));_Q29['overshoot cut']+=1
    # the second-hand car yard: in through its gate
    G=Point(11307.6,9893.8);m=next((m for m,v in S['m'].items() if any(u.contains(G) for u in v)),None)
    if m is not None:
        old=box(11279.5,9903.2,11291,9913);road=LineString([(11279,9897.8),(11293.8,9895.6),(11297.4,9895)]).buffer(6.02);S['m'][m][:]=[u for g in S['m'][m] for u in(_pg(g.difference(old.difference(road)),.5) if g.intersects(old) else [g])]
        c=Polygon([(11305,9912.6),(11305,9903.5),(11303.4,9901),(11300.5,9899.3),(11300.5,9897),(11316,9895.5),(11316,9897.6),(11313.2,9899.6),(11311.4,9902.5),(11311,9912.6)]);t=[u for u in S['m'][m] if u.distance(c)<.1];i={id(u) for u in t};S['m'][m][:]=[u for u in S['m'][m] if id(u) not in i]+_pg(unary_union([u.buffer(.03) for u in t]+[c.buffer(.03)]).buffer(-.03))
        z=c.buffer(.3);LN[:]=[q for l in LN for q in([l] if not l['l'].intersects(z) or l['k'] in('pipe','cable','string') else [dict(l,l=u) for u in _ln(l['l'].difference(z),1.)])];PT[:]=[p for p in PT if not c.buffer(1).contains(Point(p[1:3]))];LN.append(dict(k='lowwall',l=LineString([(11282.3,9912.6),(11290,9912)])));_Q29['in through the gate']+=1
    c=Polygon([(10844.8,6868),(10851.2,6868),(10851.3,6872.4),(10852.6,6875),(10855.5,6876.6),(10855.5,6880),(10840.5,6880.6),(10840.5,6877.4),(10843.4,6875.7),(10844.7,6873)]);G=Point(10848,6880.5);m=next((m for m,v in S['m'].items() if any(u.contains(G) for u in v)),None)      # the garage of the crossroads: in from the big road
    if m is not None:
        t=[u for u in S['m'][m] if u.distance(c)<.3];i={id(u) for u in t};S['m'][m][:]=[u for u in S['m'][m] if id(u) not in i]+_pg(unary_union([u.buffer(.05) for u in t]+[c.buffer(.05)]).buffer(-.05));w=[y for y in S['w'] if y.intersects(c)];i={id(y) for y in w};S['w'][:]=[y for y in S['w'] if id(y) not in i]+[q for y in w for q in _pg(y.difference(c),.4)]
        for b in AR:
            if b['k']=='walk' and b['g'].intersects(c): b['g']=b['g'].difference(c)
        z=c.buffer(.6);LN[:]=[q for l in LN for q in([l] if not l['l'].intersects(z) or l['k'] in('pipe','cable') else [dict(l,l=u) for u in _ln(l['l'].difference(z),1.)])];PT[:]=[p for p in PT if not c.buffer(1.4).contains(Point(p[1:3]))];_Q29['garage with a way in']+=1
    # the car place at the maple valley walk: beside the road, not on the path
    H=[r for r in RD if r['c'] in('hw','main','rural','street') and r['l'].distance(Point(6325.9,4587.6))<14]
    if H and any(p[0]=='van' and math.dist(p[1:3],(6350.7,4552.9))<3 for p in PT):
        h=H[0];l=h['l'];s=l.project(Point(6325.9,4587.6));A,B=l.interpolate(s+17),l.interpolate(s+19);t=(B.x-A.x,B.y-A.y);k=math.hypot(*t);t=(t[0]/k,t[1]/k);n=(-t[1],t[0]);sg=1 if (6350-A.x)*n[0]+(4555-A.y)*n[1]>0 else -1;n=(n[0]*sg,n[1]*sg)
        if (A.x-6325.9)*(6350-6325.9)+(A.y-4587.6)*(4555-4587.6)<-150: s-=36;A,B=l.interpolate(s+17),l.interpolate(s+19)
        P=lambda u,v:(A.x+t[0]*u+n[0]*v,A.y+t[1]*u+n[1]*v);w=h['w']/2
        i={id(a) for a in AR if a['k']=='court' and a['g'].distance(Point(6352,4556))<12 and a['g'].area<400};AR[:]=[a for a in AR if id(a) not in i];PT[:]=[p for p in PT if not(p[0] in('van','car','car2','bay','bayg','psign','signpost') and math.dist(p[1:3],(6352,4556))<20)]
        g=Polygon([P(-11,w+3.5),P(11,w+3.5),P(11,w+17),P(-11,w+17)]).buffer(-1.5).buffer(1.5);d=Polygon([P(-3,w+4),P(3,w+4),P(3,w+1.8),P(5.2,w-.2),P(-5.2,w-.2),P(-3,w+1.8)]);g=unary_union([g,d]);pt=unary_union([r['l'].buffer(r['w']/2+1) for r in RD if r['c'] in('path','trail') and r['l'].distance(g)<1] or [Point(0,0).buffer(.1)]);g=max(_pg(g.difference(pt)),key=lambda q:q.area);AR.append(dict(k='asphalt',g=g))
        z=g.buffer(1.5);PT[:]=[p for p in PT if not z.contains(Point(p[1:3]))];LN[:]=[q for l in LN for q in([l] if not l['l'].intersects(z) else [dict(l,l=u) for u in _ln(l['l'].difference(z),1.5)])];a=math.atan2(-n[1],-n[0])
        for j in range(4):
            if g.contains(Point(P(-7+j*4.6,w+13.4)).buffer(2)): PT.append(('bayg',*P(-7+j*4.6,w+13.4),a+math.pi/2,1));j in(0,2) and PT.append(('van' if j else 'car2',*P(-7+j*4.6,w+13.4),a,1))
        PT.append(('psign',*P(8.5,w+4.6),0,1));_Q29['car place beside the road']+=1
for _f in(_ends29,_busyard29,_single29):
    try: _f()
    except Exception as _e: import traceback;print('list29 failed',_f.__name__,traceback.format_exc()[-500:])
print('list29',dict(_Q29))
