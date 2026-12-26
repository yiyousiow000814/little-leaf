# warehouses, shops, office blocks and barns that stood bare on the grass get the ground they work on: a loading yard with lorries, a paved court with bins and bikes, a farmyard. exec'd by footsync.py after plots25 (uses its helpers and counts)
_WK26={'ware':'ware','barn':'barn','shop':'shop','public':'shop','market':'shop','shop_b':'office','tower_b':'office','flats':'office','chapel':'garden','greenhouse':'barn'}
def plots26():
    _n=collections.Counter();pol=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.5];lin=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>.6]
    HA_=[a for a in AR if a['k'] in _HAVE25|{'gravel','plaza_d','snowlot','track'}];HV=STRtree([a['g'] for a in HA_]);drop=set();HG=[b['g'] for b in BL];HT=STRtree(HG);import pickle as pk
    wet=[g.buffer(1.) for r in pk.load(open('/tmp/h/coast9.pkl','rb'))['RIVS'] for g in getattr(r,'geoms',[r])]
    ob=[a['g'] for a in AR if a['k'] not in _WIDE25 and a['g'].area<60000]+[r['l'].buffer(r['w']/2+.7) for r in RD]+[r['l'].buffer(4) for r in W['rails'] if not r.get('tn')]+list(W['surf']['f'])+list(W['surf']['w'])+[g for v in W['surf']['m'].values() for g in v]+wet;OT=STRtree(ob)
    ST_=[r for r in RD if r['c'] in('street','main','lane','hw','rural','alley','ped')];SL=STRtree([r['l'] for r in ST_]);PP=STRtree([Point(p[1:3]) for p in PT]);SOL=[p[0] not in('grate','roofgear','lamp','roofsun','roofgarden','helipad','watertank') for p in PT];fen=[]
    for i,b in enumerate(list(BL)):
        th=_WK26.get(b['k'])
        if not th or not b.get('parts') or b['g'].area<60: continue
        near=[HA_[int(j)] for j in HV.query(b['g'].buffer(.5),predicate='intersects')];own=[a for a in near if a['g'].intersection(b['g']).area>4]
        if sum(a['g'].area for a in own)>(.5 if th=='ware' else .3)*b['g'].area or len(near)>len(own) and th!='shop' and sum(a['g'].area for a in near)>.8*b['g'].area: continue
        x,y,w,d,a=max(b['parts'],key=lambda p:p[2]*p[3])[:5];c=b['g'].centroid;R=_r25.Random(int(x*11+y*5))
        if 1400<c.x<4900 and 1000<c.y<5300 or 13900<c.x<14700 and 2600<c.y<3500: continue
        s=SL.query_nearest(c,max_distance=70)
        if not len(s): continue
        l=ST_[int(s[0])]['l'];q=l.interpolate(l.project(c));U=(math.cos(a),math.sin(a));V=(-U[1],U[0]);dx,dy=q.x-x,q.y-y;pu,pv=dx*U[0]+dy*U[1],dx*V[0]+dy*V[1]
        B_=(-U[0]*math.copysign(1,pu),-U[1]*math.copysign(1,pu)) if abs(pu)/w>abs(pv)/d else (-V[0]*math.copysign(1,pv),-V[1]*math.copysign(1,pv));A_=(-B_[1],B_[0])
        co=[((p-x)*A_[0]+(r-y)*A_[1],(p-x)*B_[0]+(r-y)*B_[1]) for p,r in max(pol(b['g']),key=lambda q:q.area).exterior.coords];u0,u1,v0,v1=min(p[0] for p in co),max(p[0] for p in co),min(p[1] for p in co),max(p[1] for p in co);at=lambda u,v:(x+A_[0]*u+B_[0]*v,y+A_[1]*u+B_[1]*v);rc=lambda a0,a1,b0,b1:Polygon([at(a0,b0),at(a1,b0),at(a1,b1),at(a0,b1)])
        sd,bk,fr={'ware':(R.uniform(6,9),R.uniform(9,13),12),'barn':(R.uniform(4,7),R.uniform(7,10),6),'shop':(R.uniform(2.5,4),R.uniform(6,9),7),'office':(2.2,R.uniform(5,8),5),'garden':(5,8,8)}[th];g=rc(u0-sd,u1+sd,v0-fr,v1+bk)
        for j in HT.query(g.buffer(2)):
            j=int(j)
            if j==i or BL[j]['k']=='shed': continue
            n=HG[j];p,r=nearest_points(b['g'],n);e=p.distance(r)
            if e>34: continue
            if e<.4: nx,ny=n.centroid.x-c.x,n.centroid.y-c.y;k=(nx*A_[0]+ny*A_[1],nx*B_[0]+ny*B_[1]);z=A_ if abs(k[0])>=abs(k[1]) else B_;m=math.copysign(1,k[0] if abs(k[0])>=abs(k[1]) else k[1]);nx,ny=z[0]*m,z[1]*m
            else:
                nx,ny=(r.x-p.x)/e,(r.y-p.y)/e
                for z in(A_,B_):
                    t=nx*z[0]+ny*z[1]
                    if abs(t)>.86: nx,ny=z[0]*math.copysign(1,t),z[1]*math.copysign(1,t);break
            mx,my=(p.x+r.x)/2,(p.y+r.y)/2;g=g.difference(Polygon([(mx-ny*90,my+nx*90),(mx+ny*90,my-nx*90),(mx+ny*90+nx*90,my-nx*90+ny*90),(mx-ny*90+nx*90,my+nx*90+ny*90)]))
            if g.is_empty: break
        if g.is_empty: continue
        cut=unary_union([ob[int(j)].buffer(.02) for j in OT.query(g,predicate='intersects') if not any(ob[int(j)] is a['g'] for a in own)]+[HG[int(j)].buffer(.1) for j in HT.query(g,predicate='intersects') if int(j)!=i]);g=g.difference(cut).union(b['g'].buffer(.05)).buffer(-1.,join_style=2).buffer(1.,join_style=2).difference(cut);ps=[p for p in pol(g) if p.distance(b['g'])<.1]
        if not ps: continue
        g=max(ps,key=lambda p:p.area);yd=g.difference(b['g'].buffer(.02))
        if yd.area<30: _n['no room']+=1;continue
        free=[yd.buffer(-.7)];pt=[]
        for j in PP.query(yd,predicate='intersects'):
            if SOL[int(j)]: free[0]=free[0].difference(Point(PT[int(j)][1:3]).buffer(1.5))
        an=math.atan2(A_[1],A_[0])
        def put(k,u,v,ro=0,z=.9,r=1.):
            p=at(u,v);k_=Point(p).buffer(r)
            if not free[0].contains(k_): return 0
            free[0]=free[0].difference(k_);pt.append((k,p[0],p[1],an+ro,z));return 1
        def spot(k,r,z=.9,n=1,ro=0):
            m=0
            for _ in range(24):
                if m>=n: break
                m+=put(k,R.uniform(u0-sd,u1+sd),R.uniform(v1,v1+bk) if R.random()<.7 else R.uniform(v0-fr,v1),ro,z,r)
            return m
        if th=='ware':
            kd,tx='asphalt',R.choice(('装货的场地，早上六点前最忙','卸货的场地，叉车来回跑','货从后门进，从前门出'));put(R.choice(('lorry','van','gtruck')),u1+sd*.55,(v0+v1)/2+R.uniform(-3,3),1.57,1,2.4) or put('van',u0-sd*.55,(v0+v1)/2,1.57,1,1.8)
            for k in range(4): put('palletrow',u0+3+k*4.6,v1+1.8,0,.9,1.6)
            for k in range(3): put(R.choice(('cont_w','cont_b','cont_g','cont_r')) if k<2 else 'van',u0-sd*.55,v1-4-k*8,1.57,.9,1.7)
            spot('crates',1.1,.95,3);spot('forklift',1.2,1);spot(R.choice(('barrelrow','sacks','cablereel','bricks')),1.3,.9);spot('bin',.6,.9);spot('pottedtree',.6,.9,2)
        elif th=='barn': kd,tx='yard',R.choice(('踩得很硬的院子，角落堆着干草','拖车停在谷仓边'));spot('hay',1.2,.95,3);spot('cart',1.6,.95);spot('barrow',.9,.9);spot('crate',.7,.9,2);spot('trough',1.1,.9);spot('hen',.5,.9,3)
        elif th=='shop': kd,tx='plaza',R.choice(('店门口铺了石板，后面收货','门口有长椅，后院放箱子','下雨天，客人的伞插在门口'));put('bikerack',u0-sd*.3,v0-2.2,0,.9,1.4);put('bench',(u0+u1)/2+3.4,v0-1.8,0,.9,1.);put('flowerbed',(u0+u1)/2-3.6,v0-1.8,0,.85,1.2);spot('crates',1.,.9,2);spot('bin',.6,.9,2);spot('pottedtree',.6,.9,3);spot('round' if th=='shop' else 'pine',2.,.68)
        elif th=='office': kd,tx='court',R.choice(('楼后面的小院，放单车和垃圾桶','后门口有人歇脚的地方'));spot('bikerack',1.3,.9);spot('bin',.6,.9,2);spot('vending',.7,.9);spot('pottedtree',.6,.95,3);spot('bench',.9,.9)
        else: kd,tx='garden','教堂边的小花园';spot('blooms',1.,.9,4);spot('bench',.9,.9,2);spot('birch',2,.75,2)
        drop.update(id(a) for a in own)
        nm=(b['n'] or (f"{b['a'][0]} {b['a'][1]} 号" if b.get('a') else {'ware':'仓库','barn':'谷仓'}.get(th,'店')))+({'ware':'的装卸场'}.get(th,'的院子'));AR.append(dict(k=kd,g=yd,a=an,pri=1.95,t=nm,d=tx+'。',yd=1));PT.extend(pt);_n[th]+=1;_n['things']+=len(pt)
        if th in('ware','barn'): fen.append(_lm25(lin(g.exterior.difference(b['g'].buffer(.5)).difference(rc(-199,199,-199,v0+2)))))
    AR[:]=[a for a in AR if id(a) not in drop];_n['small aprons taken in']=len(drop)
    FT=STRtree(fen) if fen else None
    for i,f in enumerate(fen):
        nb=[fen[int(j)] for j in FT.query(f.buffer(.8)) if int(j)<i];g=f.difference(unary_union([q.buffer(.7) for q in nb])) if nb else f
        LN.extend(dict(k='fence',l=q) for q in lin(_lm25(lin(g))))
    print('plots26',dict(_n))
