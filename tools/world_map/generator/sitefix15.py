# more single places from the checking list. exec'd in joints.py after sitefix14.py, before surf.py
if 'LAND' not in globals(): from wl import LAND
import collections as _c15;_n15=_c15.Counter()
@fix(811)
def _():                                                  # the valley road meets the coast road north of the railway, so nothing crosses the rails just before they dive under the road
    H=min((r for r in RD if r['c']=='hw' and r['n']=='峡湾公路'),key=lambda r:r['l'].distance(Point(12850,8670)));r=min((r for r in RD if r['c']=='rural' and r['l'].length>800),key=lambda r:r['l'].distance(Point(12766,8683)));assert r['l'].distance(Point(12766,8683))<8
    c=list(r['l'].coords)
    if Point(c[0]).distance(Point(12831,8703))<Point(c[-1]).distance(Point(12831,8703)): c=c[::-1]
    i=min(range(len(c)),key=lambda i:math.dist(c[i],(12750,8678)));q=H['l'].interpolate(H['l'].project(Point(12866,8662)));r['l']=LineString(c[:i+1]+[(12768,8677),(12790,8664),(12812,8650),(12828,8643),(12842,8643),(12853,8649),(q.x,q.y)])
    z=LineString([(12765,8683),(12831,8703)]).buffer(14);LN[:]=[l for l in LN if not(l['k']=='swale' and l['l'].intersects(z))]
    v=r['l'].buffer(8);PT[:]=[p for p in PT if not v.contains(Point(p[1],p[2]))]
@fix(79)
def _():                                                  # the two farm ponds hang together: a path from the road past the lower pond to the upper one and the pump house
    rd('path',[(25319,7098),(25309,7091),(25303,7078),(25304,7064),(25312,7053),(25322,7050),(25331,7051)],None,2)
@fix(132)
def _():                                                  # in the forest the street becomes a quiet road that follows the slope
    k=0
    for r in RD:
        if r['c']=='street' and r['l'].length>250 and r['l'].distance(Point(21578,12150))<2 and r['l'].bounds[2]-r['l'].bounds[0]<4:
            r['c']='rural';r['w']=6.6;a,b=r['l'].bounds[1],r['l'].bounds[3];x=r['l'].coords[0][0];n=24;c=[(x+(11*math.sin((i/n)*2*math.pi*1.5)+4*math.sin(i/n*2*math.pi*3.2+.4)-4*math.sin(.4)*(1-i/n)-4*math.sin(3.2*2*math.pi+.4)*(i/n))*min(1,i/3,(n-i)/3),a+(b-a)*i/n) for i in range(n+1)];c=c if r['l'].coords[0][1]<r['l'].coords[-1][1] else c[::-1];r['l']=LineString(c);k+=1;v=r['l'].buffer(7);PT[:]=[p for p in PT if not v.contains(Point(p[1],p[2]))]
    assert k
@fix(108)
def _():                                                  # one way from the street over the moat to the gate, no round head between two halves
    P=Point(25490,11564);l=next(r for r in RD if r['n']=='内河路' and r['l'].distance(P)<2);q=min((r for r in RD if r['c']=='path' and r['l'].length<60 and r['l'].distance(P)<2),key=lambda r:r['l'].distance(Point(25498,11528)));a=list(q['l'].coords);c=list(l['l'].coords)
    if math.dist(a[0],(25498,11528))>math.dist(a[-1],(25498,11528)): a=a[::-1]
    if math.dist(c[0],(25490,11564))>math.dist(c[-1],(25490,11564)): c=c[::-1]
    i=next(i for i,p in enumerate(c) if p[1]>11616);g=LineString([a[0],(25498,11545),(25496.5,11562),(25495,11578)]+c[2:i+1]);RD.remove(q);l['l']=LineString(c[i:]);z=g.buffer(3);b=[u for u in l['br'] if u.intersects(z) and u.centroid.y<11622];l['br']=[u for u in l['br'] if u not in b];n=rd('path',g,None,3.6);n['br']=b
@fix(81)
def _():                                                  # the goods yard has a fence, and its gate stands where the road ends
    g=max((a['g'] for a in AR if a['k']=='yard' and a['g'].distance(Point(25380,7180))<2),key=lambda g:g.area);tr=unary_union([r['l'].buffer(4.5) for r in W['rails'] if r['l'].intersects(g.buffer(4))]);x1=g.bounds[2];gate=box(x1-6,7170,x1+6,7181);e=Polygon(g.exterior).buffer(1.2,join_style=2).exterior.difference(tr).difference(gate).difference(unary_union([r['l'].buffer(r['w']/2+1) for r in RD if r['l'].intersects(g.buffer(4))]+[b['g'].buffer(.6) for b in BL if b['g'].intersects(g.buffer(4))]))
    for u in getattr(e,'geoms',[e]):
        if u.length>3: LN.append(dict(k='fence',l=u))
    rd('lane',[(25417,7185),(25409,7177),(x1-4,7175)],None,5);[pt('bollard',x1+1.2,y) for y in(7169.4,7181.4)]
@fix(110)
def _():                                                  # the outer ward of the castle: walled houses of the guards, stores, a hall for archery, stables, each with its gate on the way round
    WY=[r for r in RD if r['c'] in('path','lane','street','ped','alley','rural') and r['l'].intersects(box(25300,11560,25880,12050))];bz=[a['g'] for a in AR if a['k'] in('moat','water','canalw')]+[r['l'].buffer(r['w']/2+2.5) for r in WY]+[b['g'].buffer(2) for b in BL if b['g'].intersects(box(25300,11560,25880,12050))]+[a['g'] for a in AR if a['k'] in('green','sandcourt','sandp','track_','paddock','ring','sandy') and a['g'].intersects(box(25300,11560,25880,12050)) and a['g'].area<30000]
    RP=[a['g'] for a in AR if a['k'] in('pkwalk','walk','gravelw') and a['g'].area<9000 and a['g'].intersects(box(25380,11640,25780,11980)) and a['g'].distance(Point(25580,11800))>1e9];bz+=[g.buffer(1.5) for g in RP];ND_=lambda P:min([w['l'] for w in WY]+RP,key=lambda g:g.distance(P));NP_=lambda g,P:Point(shapely.shortest_line(g,P).coords[0])
    T=STRtree(bz);R=_r3.Random(110);k=0;done=[]
    KS=['house','kura','house','arch','house','well','house','dojo','house','kura','tea','house']
    for px,py in((690,262),(745,262),(800,264),(850,280),(700,197),(850,205),(905,215),(452,470),(450,525),(452,580),(470,640),(560,682),(620,688),(500,672),(925,340),(929,395),(927,450),(922,505),(560,765),(615,768),(670,765),(385,470),(380,520),(382,570),(395,620)):
        x,y=25620+(px-750)/1.5,11830+(py-500)/1.5;P=Point(x,y);w_=ND_(P);z=NP_(w_,P);f=math.atan2(z.y-y,z.x-x);best=None
        for W_,D_ in((29,23),(25,20),(21,17)):
            for sx in(0,-4,4,-8,8):
                for sy in(0,-3,3,-6,6):
                    cx,cy=x-math.sin(f)*sx+math.cos(f)*sy,y+math.cos(f)*sx+math.sin(f)*sy
                    u=lambda a,b:(cx-math.sin(f)*a+math.cos(f)*b,cy+math.cos(f)*a+math.sin(f)*b)      # a along the way, b towards it
                    B=Polygon([u(-W_/2,-D_/2),u(W_/2,-D_/2),u(W_/2,D_/2),u(-W_/2,D_/2)])
                    if not len(T.query(B.buffer(1.5),predicate='intersects')) and all(B.distance(o)>7 for o in done): best=(cx,cy,W_,D_);break
                if best: break
            if best: break
        if not best: continue
        cx,cy,W_,D_=best;u=lambda a,b:(cx-math.sin(f)*a+math.cos(f)*b,cy+math.cos(f)*a+math.sin(f)*b);B=Polygon([u(-W_/2,-D_/2),u(W_/2,-D_/2),u(W_/2,D_/2),u(-W_/2,D_/2)]);done.append(B);K=KS[k%len(KS)];k+=1;t=f+math.pi/2;nopt(B.buffer(1.5));gx=R.choice((-.25,0,.2,.28))*W_
        AR[:]=[a for a in AR if not(a['k'] in('knoll','longgrass') and a['g'].within(B))]
        LN.append(dict(k='whitewall',l=LineString([u(gx-2,D_/2),u(-W_/2,D_/2),u(-W_/2,-D_/2),u(W_/2,-D_/2),u(W_/2,D_/2),u(gx+2,D_/2)])));bl(*u(gx,D_/2),4.6,2.6,t,'gable','#50565e','canopy');ar('gravelc',Polygon([u(-W_/2+.6,-D_/2+.6),u(W_/2-.6,-D_/2+.6),u(W_/2-.6,D_/2-.6),u(-W_/2+.6,D_/2-.6)]),a=0,pri=2.2)
        gp=Point(u(gx,D_/2+.4));q=NP_(ND_(gp),gp);rd('path',[(gp.x,gp.y),(q.x,q.y)],None,2.2);col=R.choice(('#565b60','#4f555c','#5a4d45','#666260'));m=lambda a,b,w,d,ro='hip',c=None,kk='machiya',n=None: bl(*u(a,b),w,d,t,ro,c or col,kk,None,n)
        gr=lambda a,b,ra,rb,s: ar('mossbed',Polygon([u(px_,py_) for px_,py_ in(list(blob(a,b,ra,rb,s).exterior.coords)[:-1])]),pri=2.4)
        S=-1 if gx>0 else 1
        if K=='house':
            m(-S*W_*.06,-D_*.17,W_*.56,D_*.36);m(S*W_*.3,-D_*.02,W_*.2,D_*.3);gr(-S*W_*.3,D_*.22,W_*.13,D_*.16,k);pt('jpine',*u(-S*W_*.32,D_*.24),0,.8);pt('stone',*u(-S*W_*.22,D_*.18),f,.8);pt('toro',*u(-S*W_*.2,D_*.33),f,.8);m(-S*W_*.36,-D_*.32,3.4,2.8,'gable','#8b6a4b','shed')
        elif K=='kura':
            for a in(-.3,0,.3): m(a*W_,-D_*.2,W_*.2,D_*.42,'gable','#e6e1d5','ware','米仓')
            for a in(-.2,.15): pt('crates',*u(a*W_,D_*.2),t,.9)
        elif K=='arch':
            m(-W_*.34,0,W_*.18,D_*.7,'gable',None,'machiya','弓道场');ar('raked',Polygon([u(-W_*.2,-D_*.28),u(W_*.34,-D_*.28),u(W_*.34,D_*.2),u(-W_*.2,D_*.2)]),pri=2.5);[pt('target',*u(W_*.36,b*D_),t,.9) for b in(-.2,-.04,.12)];m(W_*.4,-D_*.04,2.4,D_*.5,'gable','#8b6a4b','shed')
        elif K=='well':
            m(-W_*.22,-D_*.2,W_*.42,D_*.34);pt('well',*u(W_*.18,-D_*.02),0,1);m(W_*.3,-D_*.3,5,3.4,'gable','#8b6a4b','shed');pt('redmaple',*u(W_*.33,D_*.2),0,.8);pt('bench',*u(W_*.08,D_*.2),t,.9)
        elif K=='dojo':
            m(0,-D_*.1,W_*.62,D_*.52,'hip',None,'machiya','练功的道场');pt('stone',*u(-W_*.38,D_*.3),0,.9);pt('jpine',*u(W_*.38,D_*.28),0,.8)
        else:
            m(-W_*.24,-D_*.22,W_*.34,D_*.3,'thatch','#b3a071','machiya','茶室');gr(W_*.2,-D_*.05,W_*.2,D_*.28,k);[pt('jpine' if i%2 else 'redmaple',*u(W_*(.1+.1*i),D_*(-.2+.12*i)),0,.75) for i in range(4)];pt('toro',*u(-W_*.05,D_*.12),f,.8)
    _n15['compounds in the outer ward']=k;assert k>8
@fix(550)
def _():                                                  # the boardwalk of the houses on the water is joined to the ring road, round the two ponds
    q=min((r for r in RD if r['c'] in('hw','main','street','rural','lane')),key=lambda r:r['l'].distance(Point(7334,15277)));z=q['l'].interpolate(q['l'].project(Point(7334,15277)));rd('path',[(7278,15294),(7281,15280),(7286,15270),(7299,15267),(7317,15270),(z.x,z.y)],None,2.6);[pt('lamp',x,y) for x,y in((7288,15266),(7316,15267))]
@fix(636)
def _():                                                  # the way up the red valley winds with the ground
    r=min((r for r in RD if r['c']=='trail' and r['l'].length>300),key=lambda r:r['l'].distance(Point(6308,4100)));L=r['l'];n=int(L.length//12);o=[L.coords[0]]
    for i in range(1,n):
        s_=L.length*i/n;p=L.interpolate(s_);u,v=L.interpolate(max(0,s_-25)),L.interpolate(min(L.length,s_+25));h=math.dist(u.coords[0],v.coords[0]) or 1;k=(9*math.sin(s_/47)+5*math.sin(s_/21+1))*min(1,s_/60,(L.length-s_)/60);o.append((p.x-(v.y-u.y)/h*k,p.y+(v.x-u.x)/h*k))
    r['l']=LineString(o+[L.coords[-1]]);b9=[l['l'] for l in LN if l['k']=='brook'];r['br']=[]
    for l in b9:
        x=r['l'].intersection(l)
        for q in getattr(x,'geoms',[x]):
            if not q.is_empty: c=r['l'].project(q.centroid);r['br'].append(__import__('shapely.ops',fromlist=['s']).substring(r['l'],max(0,c-5),c+5))
@fix(576)
def _():                                                  # a lane for the boats through the seaweed racks, from the pier straight out to sea
    A_=LineString([(20372,13418),(20290,13480),(20200,13545)]).buffer(13);n=len(PT);PT[:]=[p for p in PT if not(p[0]=='kelp' and A_.contains(Point(p[1],p[2])))];_n15['racks out of the lane']=n-len(PT)
    assert n>len(PT)
@fix(992)
def _():                                                  # a road bridge has something below it: water, a road, rails or a real dip of the ground
    import pickle as _p,numpy as _n
    from PIL import Image as _I
    a=_n.asarray(_I.open('/tmp/x/site/height.png')).astype(int);HH=(a[...,0]*256+a[...,1])/20.;hz=lambda q:float(HH[min(HH.shape[0]-1,max(0,int((q.y-3)/12))),min(HH.shape[1]-1,max(0,int((q.x-3)/12)))])
    G=[g for g in _p.load(open('/tmp/h/coast9.pkl','rb'))['RIVS']]+[l['l'] for l in LN if l['k'] in('brook','canal','drain','ditch','stream')]+[r['l'] for r in W['rails']]+[x['g'] for x in AR if x['k'] in('water','moat','canalw')];T=STRtree(G);CR=[r for r in RD if r['c']!='ghost'];CT=STRtree([r['l'] for r in CR])
    for r in RD:
        if r['c'] not in('hw','main','street','rural','lane') or not r.get('br'): continue
        o=[]
        for b in r['br']:
            if b is None or b.length<28 or len(T.query(b.buffer(3),predicate='intersects')) or any(CR[int(i)] is not r and CR[int(i)]['l'].crosses(b) for i in CT.query(b,predicate='intersects')): o.append(b);continue
            c=[b.interpolate(t/8,normalized=True) for t in range(9)];h=[hz(q) for q in c]
            if max(h[0]+(h[8]-h[0])*i/8-h[i] for i in range(9))>5.5: o.append(b);continue
            _n15['bridges over nothing gone']+=1;print('  no bridge',r['n'],round(b.length),[round(v) for v in c[4].coords[0]])
        r['br']=o
@fix(1149)
def _():                                                  # huts of the tropics are not all of one straw: old and new thatch, palm, reed, painted tin
    COL=('#d9a447','#c98f3e','#b98a4a','#a8874f','#d8b566','#9c7a48','#c7a35a','#6fa7a0','#b5674a','#8f9a63');n=0
    for b in BL:
        q=b['g'].centroid
        if q.x<8300 and q.y>14000 and b['parts'][0][5] in('thatch','hip','gable') and str(b['parts'][0][6]).lower()[1] in 'bcdef' and b['k'] not in('temple','station'):
            h=(math.sin(q.x*12.9898+q.y*78.233)*43758.5453)%1;c=COL[int(h*len(COL))];b['parts']=[(*p[:6],c) if i==0 or p[6]==b['parts'][0][6] else p for i,p in enumerate(b['parts'])];n+=1
    _n15['huts with a roof of their own']=n
@fix(464)
def _():                                                  # five slipways, five kinds: each as long as its boat needs and no longer
    Z=box(3290,10260,3520,10460);D=[a for a in AR if a['k']=='deck' and a['g'].intersects(Z) and 500<a['g'].area<3000];H=[p for p in PT if p[0]=='hull' and Z.contains(Point(p[1],p[2]))];k=0
    for a in D:
        g=a['g'];h=min(H,key=lambda p:g.distance(Point(p[1],p[2])),default=None)
        if h is None or g.distance(Point(h[1],h[2]))>1: continue
        r=g.minimum_rotated_rectangle;c=list(r.exterior.coords);e=sorted(((math.dist(c[i],c[i+1]),i) for i in range(4)));s0,s1=c[e[0][1]],c[e[0][1]+1];t0,t1=c[e[1][1]],c[e[1][1]+1];A_=((s0[0]+s1[0])/2,(s0[1]+s1[1])/2);B_=((t0[0]+t1[0])/2,(t0[1]+t1[1])/2);sea=lambda p: not any(q.contains(Point(p)) for q in getattr(LAND,'geoms',[LAND]))
        if sea(B_) and not sea(A_): A_,B_=B_,A_                 # A_ is the end in the water
        L_=math.dist(A_,B_);ux,uy=(B_[0]-A_[0])/L_,(B_[1]-A_[1])/L_;sh=(h[1]-A_[0])*ux+(h[2]-A_[1])*uy;ln=11*(h[4] if len(h)>4 else 1);end=min(L_,sh+ln+3);w=[7,10,8.5,12,6][k%5];f=lambda s,v:(A_[0]+ux*s-uy*v,A_[1]+uy*s+ux*v);a['g']=Polygon([f(0,-w/2),f(end,-w/2),f(end,w/2),f(0,w/2)]);a['k']=['deck','quay','deck','quay','deck'][k%5]
        if k%5 in(0,3):                                 # rails with sleepers for the cradle
            for s in range(2,int(end),3): pt('sleeper' if 0 else 'log',*f(s,0),math.atan2(uy,ux)+1.57,.55)
        if k%5==1: [pt('bollard',*f(s,v),0,.8) for s in(4,end-2) for v in(-w/2+.8,w/2-.8)]
        if k%5==2: [ar('gravelc',Polygon([f(end,-w/2-2),f(end+5,-w/2-1),f(end+5,w/2+1),f(end,w/2+2)]),a=0)]
        if k%5==4: bl(*f(end+4.5,0),5,4,math.atan2(uy,ux),'gable','#7d8f8a','shed',None,'绞车小屋')
        k+=1
    _n15['slipways']=k;assert k>=4
print('sitefix15 done',dict(_n15))
