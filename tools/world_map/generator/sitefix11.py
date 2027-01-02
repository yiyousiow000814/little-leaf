# more single places from the checking list, and four faults of the whole map. exec'd in joints.py after fieldways.py
_n11=collections.Counter()
if 'LAND' not in globals(): from wl import LAND
def _stayside(L,M,off,pad=25):                            # a line that wriggles over another one and back crosses it once at most; the rest runs along its own side
    x=L.intersection(M);X=sorted(L.project(q.centroid) for q in getattr(x,'geoms',[x])) if not x.is_empty else []
    if len(X)<2: return None
    a,b=(X[0],X[-1]) if len(X)%2==0 else (X[1],X[-1])
    def sg(q): u=M.project(q);p,r=M.interpolate(max(0,u-2)),M.interpolate(u+2);return (r.x-p.x)*(q.y-p.y)-(r.y-p.y)*(q.x-p.x)
    a0=(X[0]+X[1])/2 if len(X)%2 else max(0,a-pad);S0=1 if sg(L.interpolate(a0))>0 else -1;S0=S0 if len(X)%2 else S0;o=[];s=0.
    while s<=L.length:
        q=L.interpolate(s)
        if max(a-pad,a0 if len(X)%2 else 0)<=s<=b+pad:
            u=M.project(q);d=M.distance(q)*(1 if sg(q)*S0>0 else -1)
            if d<off: p,r=M.interpolate(max(0,u-2)),M.interpolate(u+2);h=math.hypot(r.x-p.x,r.y-p.y);m=M.interpolate(u);q=Point(m.x-(r.y-p.y)/h*off*S0,m.y+(r.x-p.x)/h*off*S0)
        o.append((q.x,q.y));s+=6
    o.append(L.coords[-1]);i0,i1=int(max(0,a-pad-60)/6),int((b+pad+60)/6)
    for _ in range(9): o=[o[0]]+[((p[0]+2*q[0]+r[0])/4,(p[1]+2*q[1]+r[1])/4) if i0<=i<=i1 else q for i,(p,q,r) in enumerate(zip(o,o[1:],o[2:]),1)]+[o[-1]]
    m=list(LineString(o[i0:i1+1]).simplify(9).coords) if i1-i0>4 else o[i0:i1+1]
    for _ in range(3): m=[m[0]]+[q for p,r in zip(m,m[1:]) for q in((p[0]*.75+r[0]*.25,p[1]*.75+r[1]*.25),(p[0]*.25+r[0]*.75,p[1]*.25+r[1]*.75))]+[m[-1]]
    return LineString(o[:i0]+m+o[i1+1:]).simplify(.5),a,b,len(X)
@fix(39)
def _():                                                  # a railway over a stream always has a small bridge
    B=[l['l'] for l in LN if l['k'] in('brook','drain','canal','ditch')];T=STRtree(B)
    for r in W['rails']:
        ok=[b for k in('br','tn') for b in(r.get(k) or [])];L=r['l']
        for i in T.query(L,predicate='crosses'):
            x=L.intersection(B[i])
            for p in getattr(x,'geoms',[x]):
                p=p.centroid;s=L.project(p)
                if any(b.distance(p)<7 for b in ok): continue
                b=substring(L,max(0,s-7),min(L.length,s+7));r['br']=list(r.get('br') or [])+[b];ok.append(b);_n11['small railway bridges']+=1
@fix(283)
def _():                                                  # a short viaduct over nothing is a bank of earth
    w=[a['g'] for a in AR if a['k']=='water'];WT9=STRtree(w);RL=STRtree([r['l'] for r in RD if r['c']!='ghost']);TL=STRtree([r['l'] for r in W['rails']]);B=STRtree([l['l'] for l in LN if l['k'] in('brook','canal','drain','ditch')])
    for r in W['rails']:
        if r.get('vs') is None: continue
        o=[]
        for b in r.get('br') or []:
            a,e=sorted((r['l'].project(Point(b.coords[0])),r['l'].project(Point(b.coords[-1]))));m=(r['vs']>=a)&(r['vs']<=e);z=(r['vz']-r['vg'])[m]
            if b.length<30 or b.length>340 or not len(z) or np.median(z)>8.4 or z.max()>13 or any(len(t.query(b,predicate='crosses')) for t in(RL,TL,B)) or len(WT9.query(b,predicate='intersects')): o.append(b);continue
            r['bk']=list(r.get('bk') or [])+[b];k=np.array(r['vk']);k[m&(k==3)]=1;r['vk']=k;_n11['viaducts turned into banks']+=1
        r['br']=o
@fix(971)
def _():                                                  # a pool never bites into a paved yard: the pool gives way, the edge follows the yard
    Y=[a['g'] for a in AR if a['k'] in('yard','asphalt','parking','plaza','court','court_d','snowlot','gravelc','schoolyard')];T=STRtree(Y)
    for a in AR:
        if a['k']!='water' or a['g'].area>3500 or a['g'].area<150 or a['g'].area<.7*a['g'].convex_hull.area or a.get('brook') or a.get('canal') or a.get('join'): continue
        I=[Y[i] for i in T.query(a['g'],predicate='intersects') if Y[i].area>a['g'].area*1.3 and .02*a['g'].area<Y[i].intersection(a['g']).area<.98*a['g'].area]
        if not I: continue
        g=a['g'].difference(unary_union(I).buffer(3.2));g=max(poly(g),key=lambda u:u.area,default=None)
        g=g or a['g'];c=a['g'].centroid;y=min(I,key=lambda y:y.distance(c));q=y.exterior.interpolate(y.exterior.project(c));ins=y.contains(c);d=math.hypot(c.x-q.x,c.y-q.y) or 1;s=(-1 if ins else 1);k=(math.sqrt(a['g'].area/math.pi)+4-s*d if not ins else math.sqrt(a['g'].area/math.pi)+4+d);t=shapely.affinity.translate(a['g'],s*(c.x-q.x)/d*k,s*(c.y-q.y)/d*k)
        t=t.difference(unary_union(Y).buffer(3));t=max(poly(t),key=lambda u:u.area,default=g);a['g']=(t if t.area>.6*a['g'].area and not any(b['g'].intersects(t) for b in BL if b['g'].distance(t)<1) and not any(r['l'].distance(t)<r['w']/2+1 for r in RD if r['c']!='ghost') and t.distance(g)<30 else g if g is not a['g'] else a['g']).buffer(-2.5).buffer(2.5);_n11['pools moved off yards']+=1
        for l in LN:                                        # the stream ends where the pool now lies
            if l['k']=='brook' and not a['g'].is_empty and l['l'].distance(a['g'])<1 and any(Y_.contains(Point(l['l'].coords[e])) for e in(0,-1) for Y_ in I):
                v=l['l'].difference(a['g']);v=max(getattr(v,'geoms',[v]),key=lambda u:u.length);l['l']=v
                for A in AR:
                    if A.get('brook') and A['g'].distance(a['g'])<30: A['g']=A['g'].difference(unary_union(I))
        print('   pool',round(c.x),round(c.y))
@fix(577)
def _():
    g=[r for r in RD if r['c']=='track' and r['l'].length<60 and r['l'].distance(Point(20410,13043))<6]
    for r in g: RD.remove(r)
    print('  stub',len(g))
@fix(674)
def _():                                                  # the ghost of an old lane in the long grass
    n=len(AR);AR[:]=[a for a in AR if not(a['k']=='swath' and abs(a['g'].bounds[0]-12149)<6 and abs(a['g'].bounds[1]-5711)<8)];LN[:]=[l for l in LN if not(l['k']=='fence' and [round(v/8) for v in l['l'].bounds[:2]]==[round(12173/8),round(5604/8)])];print('  old lane strip',n-len(AR))
@fix(1096)
def _():                                                  # the small light of the tide has a jetty, steps and a way to the door
    b=next(b for b in BL if b.get('n')=='小潮灯塔');c=b['g'].centroid;R=LAND
    isl=min(poly(R),key=lambda u:u.distance(c));best=None
    for i in range(36):
        t=math.tau*i/36;l=LineString([(c.x,c.y),(c.x+300*math.cos(t),c.y+300*math.sin(t))]);x=l.intersection(isl.exterior);x=min((Point(u.coords[0]) for u in getattr(x,'geoms',[x])),key=lambda u:u.distance(c),default=None)
        if x is None: continue
        d=x.distance(c);o=LineString([(x.x+4*math.cos(t),x.y+4*math.sin(t)),(x.x+60*math.cos(t),x.y+60*math.sin(t))])
        if o.intersects(isl): continue
        if best is None or d<best[0]: best=(d,t,x)
    d,t,x=best;ux,uy=math.cos(t),math.sin(t);j=LineString([(x.x-ux*4,x.y-uy*4),(x.x+ux*26,x.y+uy*26)]);k=(x.x+ux*26,x.y+uy*26)
    ar('pier',unary_union([j.buffer(1.7,cap_style=2),LineString([(k[0]-uy*8,k[1]+ux*8),(k[0]+uy*8,k[1]-ux*8)]).buffer(2.2,cap_style=2)]))
    m=((c.x+x.x)/2-uy*d*.12,(c.y+x.y)/2+ux*d*.12);rd('path',[(c.x+ux*6,c.y+uy*6),m,(x.x-ux*3,x.y-uy*3)],None,2.2);pt('rowboat',k[0]+ux*5,k[1]+uy*5,t+1.57);pt('lifering',x.x+ux*3-uy*1.2,x.y+uy*3+ux*1.2);pt('lamp',k[0]-uy*6,k[1]+ux*6)
@fix(1098)
def _():                                                  # the new classrooms of the seaside school are built beside the school
    p=next(p for p in W['pois'] if p['n']=='海边小学新教室');s=[q for q in W['pois'] if '海风小学' in q['n'] and q is not p];o=Point(p['x'],p['y']);print('  school',[(q['n'],q['x'],q['y']) for q in s])
    if not s: return
    S=Point(s[0]['x'],s[0]['y']);z=o.buffer(32);A=[a for a in AR if a['g'].centroid.within(z)];B=[b for b in BL if b['g'].centroid.within(z)];L=[l for l in LN if l['l'].centroid.within(z)];Q=[i for i,q in enumerate(PT) if z.contains(Point(q[1],q[2]))]
    g=unary_union([a['g'] for a in A]+[b['g'] for b in B]);hard=STRtree([b['g'] for b in BL]+[a['g'] for a in AR if a['k'] in('water','court','yard','plaza','asphalt','parking','schoolyard','platform','quay')]+[r['l'].buffer(r['w']/2+3) for r in RD if r['c']!='ghost']+[r['l'].buffer(8) for r in W['rails']]);best=None
    for d in range(20,190,6):
        for i in range(0,60):
            t=math.tau*i/60;dx,dy=S.x+d*math.cos(t)-o.x,S.y+d*math.sin(t)-o.y;h=shapely.affinity.translate(g.convex_hull,dx,dy)
            if not len(hard.query(h,predicate='intersects')) and LAND.contains(h.buffer(8)): best=(dx,dy,d);break
        if best: break
    print('  moved to',best)
    if not best: return
    dx,dy,_d=best;mv=lambda v:shapely.affinity.translate(v,dx,dy)
    for a in A: a['g']=mv(a['g'])
    for l in L: l['l']=mv(l['l'])
    for b in B: b['g']=mv(b['g']);b['parts']=[(q[0]+dx,q[1]+dy,*q[2:]) for q in b['parts']];[b.__setitem__(k,b[k]+v) for k,v in(('x',dx),('y',dy)) if k in b]
    for i in Q: q=PT[i];PT[i]=(q[0],q[1]+dx,q[2]+dy,*q[3:])
    p['x']+=dx;p['y']+=dy;c=mv(g).convex_hull;r=min((r for r in RD if r['c'] in('street','lane','main','rural')),key=lambda r:r['l'].distance(c));l=shapely.shortest_line(c,r['l']);rd('path',l,None,2.8)
@fix(733)
def _():                                                  # a stream crosses the motorway once at most: where it wriggles under the deck and back it stays on its own side
    M=W['hwy']['l']
    for l in LN:
        if l['k']!='brook': continue
        L=l['l'];z=_stayside(L,M,27)
        if not z: continue
        n,a,b,X=z;oldw=[A for A in AR if A.get('brook') and A['g'].intersects(L.buffer(1))]
        if any(b['g'].distance(n)<4 for b in BL if b['g'].distance(n)<6): print('   stream at the motorway: a house in the way',[round(v) for v in L.interpolate(a).coords[0]]);continue
        w=2.6
        for A in oldw:                                      # the water itself is laid new along the changed stretch
            z=substring(L,max(0,a-96),min(L.length,b+96)).buffer(6);A['g']=A['g'].difference(z)
        t0=n.project(L.interpolate(max(0,a-99)));t1=n.project(L.interpolate(min(L.length,b+99)));AR.append(dict(k='water',brook=1,g=substring(n,min(t0,t1),max(t0,t1)).buffer(w)));l['l']=n;_n11['streams kept on one side of the motorway']+=1;print('   stream',[round(v) for v in L.interpolate(a).coords[0]],X)
@fix(690)
def _():                                                  # the elves' path crosses under the motorway once
    r=max((r for r in RD if r.get('n')=='精灵小径'),key=lambda r:r['l'].length);z=_stayside(r['l'],W['hwy']['l'],24,60);n=z[0];r['l']=n;w=[a['g'] for a in AR if a['k']=='water' and a['g'].distance(Point(7720,6210))<300];keep=[b for b in r.get('br') or [] if b.distance(Point(7725,6205))>260];x=n.intersection(unary_union(w).buffer(1.5)).intersection(Point(7725,6205).buffer(260))
    r['br']=keep+[u for u in getattr(x,'geoms',[x]) if u.length>1];print('  trail bridges',[round(b.length) for b in r['br']])
@fix(47)
def _():                                                  # 炉火街 has one clean junction instead of a knot of loops: the northern lane joins the western road before it reaches the street
    r=next(r for r in RD if r['c']=='rural' and r['l'].distance(Point(11471,3482))<3 and Point(r['l'].coords[0]).distance(Point(r['l'].coords[-1]))<3);c=list(r['l'].coords);i=max(k for k,p in enumerate(c) if math.dist(p,(11466,3466))<6);j=max(k for k,p in enumerate(c) if math.dist(p,(11320,3499))<14)
    k=next(k for k in range(i,len(c)) if c[k][1]<3400);west=LineString([p for p in c[j:]]);q=west.interpolate(west.project(Point(11428,3480)));r['l']=LineString([(q.x,q.y),(q.x+1,q.y-14),(q.x+9,q.y-34),(c[k][0]+3,c[k][1]+18)]+c[k:]);r['br']=[];z=Polygon([(11409,3444),(11462,3444),(11466,3474),(11409,3478)])
    for a in AR:
        if a['k'] in('walk','snowlot','gravelc') and a['g'].intersects(z): a['g']=a['g'].difference(z.buffer(-1))
    AR[:]=[a for a in AR if not a['g'].is_empty];[pt('pine',x,y,0,s_) for x,y,s_ in((11450,3458,1.),(11444,3466,.8),(11455,3466,.9),(11447,3447,1.1),(11412,3462,.9),(11404,3455,1.))]
@fix(55)
def _():                                                  # 染秋庭: a gate in the wall, a way round the pond, over the bridge and to the tea house
    G=next(a['g'] for a in AR if a['k']=='jgarden' and a['g'].distance(Point(24800,6850))<1 and a['g'].area>9000);w=max((a['g'] for a in AR if a['k']=='water' and a['g'].distance(Point(24810,6850))<2 and a['g'].area<9000),key=lambda g:g.area)
    K=[a['g'] for a in AR if a['k']=='pkwalk' and a['g'].intersects(G)];ring=LineString(w.buffer(4.5,join_style=1).exterior.simplify(.5).coords)
    if not K: K=[ar('pkwalk',ring.buffer(1.4),pri=2.4)['g']]
    KU=unary_union(K)
    b=next(l['l'] for l in LN if l['k']=='bridge' and l['l'].distance(Point(24794,6847))<8);c=list(b.coords);d=math.dist(c[0],c[-1])
    for p,o in((c[0],c[-1]),(c[-1],c[0])): q=(p[0]+(p[0]-o[0])/d*14,p[1]+(p[1]-o[1])/d*14);z=LineString([p,q]).intersection(KU);e=min((v for u in getattr(z,'geoms',[z]) for v in u.coords),key=lambda v:math.dist(v,p)) if not z.is_empty else q;ar('pkwalk',LineString([p,(e[0]+(p[0]-o[0])/d*1.5,e[1]+(p[1]-o[1])/d*1.5)]).buffer(1.2),pri=2.5)
    for p in((24772,6889),(24897,6842)): k=min(poly(KU),key=lambda u:u.distance(Point(p)));q=shapely.shortest_line(Point(p),k).coords[1];h=math.dist(p,q) or 1;ar('pkwalk',LineString([p,(q[0]+(q[0]-p[0])/h*1.5,q[1]+(q[1]-p[1])/h*1.5)]).buffer(1.4),pri=2.5)
    noh=box(24893,6838,24902,6846)
    for l in list(LN):
        if l['k'] in('lowwall','whitewall') and l['l'].intersects(noh): l['l']=l['l'].difference(noh);l['l']=max(getattr(l['l'],'geoms',[l['l']]),key=lambda u:u.length)
    bl(24766,6905,5,4,0,'gable','#4d4a48','shed',None,'门票小屋');[pt('lantern',24772+s*2.6,y) for s in(-1,1) for y in(6904,6893)]
    for i in range(9): q=ring.interpolate((i+.4)/9,normalized=True);a=math.atan2(q.y-6850,q.x-24808);pt(('toro','bench','stone')[i%3],q.x+2.8*math.cos(a),q.y+2.8*math.sin(a),a+1.57,.9)
    for x,y,s in((24745,6806,1.1),(24760,6799,.9),(24869,6812,1.),(24881,6826,.85),(24742,6880,1.),(24838,6890,.9),(24862,6884,1.1),(24776,6810,.8)): pt('redmaple',x,y,0,s)
    pt('jpine',24833,6820,0,1);pt('jpine',24757,6846,0,.9);ar('raked',blob(24866,6868,9,6,3))
@fix(60)
def _():                                                  # 星空塔: four ways to the feet, ticket house, queue, a square to look up from
    for x0,y0,x1,y1 in((25264,10021,25264,10056),(25264,10129,25264,10094),(25211,10075,25245,10075),(25306,10075,25283,10075)): ar('pkwalk',LineString([(x0,y0),(x1,y1)]).buffer(3.6,cap_style=2),pri=2.4)
    ar('pkwalk',box(25250,10096,25278,10112),pri=2.45);bl(25247,10104,7,5,0,'flat','#8a93a3','kiosk',None,'星空塔售票处');bl(25281,10104,6,5,0,'flat','#7f8c99','kiosk',None,'寄存处和纪念品');pt('board',25256,10110);pt('mapboard',25272,10110);[pt('bollard',25258+i*3,10098) for i in range(5)];[pt('bench',x,y,a) for x,y,a in((25254,10054,0),(25274,10054,0),(25243,10066,1.57),(25285,10084,1.57))]
    PT[:]=[p for p in PT if not(p[0] in('round','oak','tree','blooms','flowerbed') and any(b.contains(Point(p[1],p[2])) for b in(box(25259,10020,25269,10057),box(25246,10093,25285,10130),box(25210,10070,25246,10080),box(25282,10070,25308,10080))))]
@fix(68)
def _():                                                  # 枫林旧宫: the outer court is planted: avenue of maples, a water channel, moss gardens round the store houses, raked gravel
    o=[b['g'].buffer(4) for b in BL if b['g'].within(box(24340,6190,24575,6500))];O=unary_union(o) if o else Polygon()
    for g in(box(24368,6206,24406,6270),box(24368,6284,24406,6336),box(24368,6364,24406,6424),box(24368,6436,24406,6480),box(24424,6206,24472,6226),box(24488,6206,24545,6226)):
        g=g.difference(O).buffer(-5).buffer(5);
        for u in poly(g): ar('mossbed',u,pri=2.3);c=u.centroid;b=u.bounds;R=_r3.Random(int(b[0]+b[1]));[pt(R.choice(('redmaple','redmaple','jpine','stone','ginkgo')),x,y,R.uniform(0,6),R.uniform(.7,1.1)) for x,y in((R.uniform(b[0]+4,b[2]-4),R.uniform(b[1]+4,b[3]-4)) for _ in range(9)) if u.buffer(-3).contains(Point(x,y))]
    for y in range(6392,6476,14): [pt('redmaple',24480+s*13,y,0,.95) for s in(-1,1)]
    ar('water',box(24411,6206,24414,6346),canal=1,pri=2.6);ar('water',box(24411,6354,24414,6482),canal=1,pri=2.6)
    for x0 in(24430,24497):
        ar('raked',box(x0,6440,x0+34,6468),pri=2.4);[pt('stone',x0+x,y,0,s) for x,y,s in((8,6450,1.2),(12,6454,.8),(25,6461,1.))]
@fix(6)
def _():                                                  # the nursery: a lane for deliveries, a gate, benches of young plants
    r=min((r for r in RD if r['c'] in('street','lane') and r['l'].distance(Point(8322,6755))<30),key=lambda r:r['l'].distance(Point(8322,6755)));q=r['l'].interpolate(r['l'].project(Point(8308,6756)));P=[(q.x,q.y),(8304,6742),(8300,6722),(8297,6709)];RD[:]=[o for o in RD if not(o['c']=='path' and o['l'].length<60 and o['l'].distance(Point(8312,6716))<4)]
    if any(b['g'].distance(LineString(P))<2.6 for b in BL if b.get('k')!='greenhouse' and b['g'].distance(LineString(P))<3): print('  nursery: house in the way');P=None
    if P: rd('lane',P,None,3.6);ar('gravelc',blob(8296,6706,7,5,4),a=0);pt('cart',8291,6703,.4);pt('crate',8301,6703);pt('greens',8289,6708)
@fix(312)
def _():                                                  # the caravanserai opens to the road with a gate house
    B=[b for b in BL if b['k']=='adobe' and b['g'].distance(Point(12236,6838))<45];n=min(B,key=lambda b:b['g'].centroid.y);c=n['g'].centroid;p=n['parts'][0];print('  gate side',p[:5]);x,y,w,d,a=p[:5]
    if w<d: a+=math.pi/2;w,d=d,w
    ux,uy=math.cos(a),math.sin(a);t,co=p[5],p[6];h=(w-5.2)/2;BL.remove(n);k=dict(n)
    for s in(-1,1): bl(x+s*(5.2/2+h/2)*ux,y+s*(5.2/2+h/2)*uy,h,d,a,t,co,'adobe')
    P=min((r for r in RD if r['c']=='path' and r['l'].distance(Point(x,y))<45),key=lambda r:r['l'].distance(Point(x,y)),default=None);v=(-uy,ux) if (-uy*(12236-x)+ux*(6838-y))>0 else (uy,-ux);i=(x+v[0]*(d/2+4),y+v[1]*(d/2+4));e=(x-v[0]*(d/2+5),y-v[1]*(d/2+5));l=[i,e]
    if P is not None: q=P['l'].interpolate(P['l'].project(Point(e)));l.append((q.x,q.y))
    rd('path',l,None,3.4);[pt('column',x+s*2.9*ux-v[0]*(d/2+.6),y+s*2.9*uy-v[1]*(d/2+.6)) for s in(-1,1)];pt('camel',e[0]+5,e[1]-3)
@fix(35)
def _():                                                  # the reed walk goes through the bank of the motorway in a wide culvert
    M=W['hwy']['l'];
    for r in RD:
        if r['c'] in('path','trail') and (r.get('n') or '').startswith('芦苇') and r['l'].distance(Point(9685,9620))<120: print('  reed walk',[round(v) for v in(*r['l'].coords[0],*r['l'].coords[-1])],round(r['l'].length),r['l'].distance(M))
def _vary(name,items,kinds):                               # sites of one kind side by side do not look alike
    for i,a in enumerate(items): a['k']=kinds[i%len(kinds)]
@fix(518)
def _():                                                  # the dyers' village: three drying greens, each used in its own way
    G=[a for a in AR if a['k']=='park' and 2200<a['g'].area<2500 and a['g'].distance(Point(22230,12960))<150];G.sort(key=lambda a:a['g'].centroid.y);print('  drying greens',len(G))
    for i,a in enumerate(G[:2]):
        g=a['g'];c=g.centroid;PT[:]=[p for p in PT if not(p[0] in('cloth','woodpost') and g.contains(Point(p[1],p[2])))];b=g.minimum_rotated_rectangle.exterior.coords;t=math.atan2(b[1][1]-b[0][1],b[1][0]-b[0][0])
        if i==0:                                           # long bands from tall poles, in a fan
            for k in range(7): u=t+.32*(k-3);[pt('cloth_w',c.x+d*math.cos(u)-14*math.cos(t),c.y+d*math.sin(u)-14*math.sin(t),u,1.) for d in(12,21,30) if g.buffer(-3).contains(Point(c.x+d*math.cos(u)-14*math.cos(t),c.y+d*math.sin(u)-14*math.sin(t)))]
            pt('woodpost',c.x-14*math.cos(t),c.y-14*math.sin(t));pt('basket',c.x-17*math.cos(t),c.y-17*math.sin(t))
        else:                                              # a gravel court with mats, jars and boiling tubs
            ar('gravel',g.buffer(-5).buffer(3),pri=2.2);[pt('mats',c.x+x*math.cos(t)-y*math.sin(t),c.y+x*math.sin(t)+y*math.cos(t),t) for x in(-14,-5,4) for y in(-8,0,8)];[pt('jars',c.x+15*math.cos(t)-y*math.sin(t),c.y+15*math.sin(t)+y*math.cos(t),t) for y in(-9,-3)];[pt('barrel',c.x+15*math.cos(t)-y*math.sin(t),c.y+15*math.sin(t)+y*math.cos(t),t) for y in(3,6,9)]
@fix(1181)
def _():                                                  # the huts on the lake: one boardwalk along the shore ties the landing planks together and leads to the lane
    H=[b['g'].centroid for b in BL if b['k']=='cabin' and b['g'].distance(Point(5700,5500))<140];P=[a['g'] for a in AR if a['k']=='pier' and a['g'].area<60 and any(a['g'].distance(h)<16 for h in H)];w=max((a['g'] for a in AR if a['k']=='water' and any(a['g'].contains(h) for h in H)),key=lambda g:g.area,default=None)
    if w is None: from wl import LAKES;w=max(poly(LAKES),key=lambda u:sum(u.contains(h) for h in H))
    E=[]
    for g in P:
        q=[p for p in g.exterior.coords if not w.contains(Point(p))]
        if q: x=sum(p[0] for p in q)/len(q);y=sum(p[1] for p in q)/len(q);n=w.exterior.interpolate(w.exterior.project(Point(x,y)));d=math.hypot(x-n.x,y-n.y) or 1;E.append((n.x+(x-n.x)/d*4.5,n.y+(y-n.y)/d*4.5) if d>1 else (x,y))
    E.sort();c=[]
    for a,b in zip(E,E[1:]):
        c.append(a);m=LineString([a,b])
        if m.intersects(w): s=w.exterior;u,v=s.project(Point(a)),s.project(Point(b));l=substring(s,min(u,v),max(u,v)) if abs(u-v)<s.length/2 else None;o=w.buffer(4.5).exterior;c+=[o.interpolate(o.project(l.interpolate(f,normalized=True))).coords[0] for f in((.25,.5,.75) if u<v else (.75,.5,.25))] if l is not None else []
    c.append(E[-1]);l=LineString(c);rd('path',l,'湖边木道',2.6);r=min((r for r in RD if r['c'] in('lane','street','rural','path') and r.get('n')!='湖边木道' and r['l'].length>40),key=lambda r:r['l'].distance(l));z=shapely.shortest_line(l,r['l']);print('  hut walk',len(E),round(l.length),'to',r['c'],round(z.length))
    if 2<z.length<260 and not z.crosses(w): rd('path',z,None,2.4)
print('sitefix11',dict(_n11))
