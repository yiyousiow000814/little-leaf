# single places and kinds of places from the checking list: yards of warehouses, houses under a viaduct, farmyards on the rails, brooks that end nowhere. exec'd in joints.py after sitefix15.py
import collections as _c16;_n16=_c16.Counter();from shapely import STRtree
@fix(19)
def _():                                                  # a warehouse has a paved yard before its doors where a lorry can turn, and a way in from the street
    SR=[r for r in RD if r['c'] in('street','main','lane','rural','hw') and not r.get('tn')];ST=STRtree([r['l'] for r in SR]);HK=[a['g'] for a in AR if a['k'] in('court','court_d','asphalt','yard','slab','gravelc','parking')];HT=STRtree(HK)
    KEEP=unary_union([r['l'].buffer(r['w']/2+1.2) for r in SR]);KP=list(getattr(KEEP,'geoms',[KEEP]));KT=STRtree(KP);BT=STRtree([b['g'] for b in BL]);WA=[a['g'] for a in AR if a['k'] in('water','canalw','moat')];WT=STRtree(WA);RT=STRtree([r['l'] for r in W['rails'] if not r.get('tn')]);k9=0;N=[]
    for b in BL:
        g=b['g']
        if b['k']!='ware' or g.area<480 or b.get('use') and '仓' not in b['use']: continue
        ring=g.buffer(6).difference(g)
        if sum(HK[int(i)].intersection(ring).area for i in HT.query(ring))/ring.area>.25: continue
        q=list(g.minimum_rotated_rectangle.exterior.coords);best=None
        for i in range(4):
            a,c=q[i],q[i+1];L=math.dist(a,c)
            if L<16: continue
            m=((a[0]+c[0])/2,(a[1]+c[1])/2);cx,cy=g.centroid.x,g.centroid.y;nx,ny=-(c[1]-a[1])/L,(c[0]-a[0])/L
            if (m[0]-cx)*nx+(m[1]-cy)*ny<0: nx,ny=-nx,-ny
            j=ST.query_nearest(Point(m[0]+nx*6,m[1]+ny*6))[0];r=SR[int(j)];d=r['l'].distance(Point(m[0]+nx*6,m[1]+ny*6))-r['w']/2;dep=max(9.,min(16.,d+4.5))
            ux,uy=(c[0]-a[0])/L,(c[1]-a[1])/L;P=Polygon([(a[0]-nx*1,a[1]-ny*1),(c[0]-nx*1,c[1]-ny*1),(c[0]+nx*dep,c[1]+ny*dep),(a[0]+nx*dep,a[1]+ny*dep)])
            hit=sum(BL[int(u)]['g'].intersection(P).area for u in BT.query(P) if BL[int(u)]['g'] is not g)+sum(WA[int(u)].intersection(P).area for u in WT.query(P))*3+(400 if len(RT.query(P,predicate='intersects')) else 0)
            s=hit*3+max(0,d)*4-L*.8
            if best is None or s<best[0]: best=(s,P,m,nx,ny,ux,uy,L,dep,r,d,hit)
        if not best or best[11]>60 or best[10]>70: _n16['warehouse without room']+=1;continue
        s,P,m,nx,ny,ux,uy,L,dep,r,d,hit=best;t=(m[0]+nx*dep*.6,m[1]+ny*dep*.6);z=r['l'].interpolate(r['l'].project(Point(t)));A=P
        if d>dep-7: A=unary_union([P,LineString([t,(z.x,z.y)]).buffer(3.4,cap_style=2)])
        A=A.buffer(-1).buffer(1);A=A.difference(unary_union([KP[int(u)] for u in KT.query(A)]+[BL[int(u)]['g'].buffer(1) for u in BT.query(A) if BL[int(u)]['g'] is not g]+[WA[int(u)].buffer(2) for u in WT.query(A)]))
        A=max(getattr(A,'geoms',[A]),key=lambda u:u.area)
        if A.area<60 or A.distance(r['l'])>r['w']/2+2.5: _n16['yard without a way']+=1;continue
        N.append((A,b));v=(k9*7)%5;k9+=1;ar(('asphalt','slab','court')[v%3],A,a=math.atan2(uy,ux));an=math.atan2(uy,ux)
        nopt(A.buffer(.6));LN[:]=[l for l in LN if not(l['k'] in('fence','hedge','swale','wall') and l['l'].intersects(A))]
        for s_ in((-.3,.3) if L<34 else(-.34,0,.34)):         # loading doors, and what stands before them today
            x,y=m[0]+ux*L*s_,m[1]+uy*L*s_
            for e in range((v+int(s_*10))%3):
                X,Y=x+nx*1.8+ux*(e*1.7-1),y+ny*1.8+uy*(e*1.7-1)
                if A.buffer(-1).contains(Point(X,Y)): pt(('crate','barrel','crate')[(v+e)%3],X,Y,an)
        X,Y=m[0]+nx*5.6+ux*L*(.3 if v%2 else -.3),m[1]+ny*5.6+uy*L*(.3 if v%2 else -.3)
        if v!=2 and A.contains(Point(X,Y).buffer(3.6)): pt('lorry',X,Y,math.atan2(ny,nx) if dep>13 else an)
    _n16['warehouse yards']=k9
@fix(15)
def _():                                                  # no house under the eaves of a viaduct or right on the sleepers
    TR=[(p,r) for r in W['rails'] for p in[r['l'].difference(unary_union(r['tn'])) if r.get('tn') else r['l']]];T=STRtree([t[0] for t in TR]);o=[]
    for b in BL:
        if b['k'] in('platform','freight','depot','shed9') or b.get('st') or b['g'].area>420 or b.get('use') and 'house' not in b['k']: continue
        j=T.query(b['g'],predicate='dwithin',distance=4.2)
        if not len(j): continue
        if b['k'] not in('house','cabin','row','farm','thatch','town','hut','villa'): continue
        g=b['g'];l=TR[int(j[0])][0];d=l.distance(g);o.append((round(g.centroid.x),round(g.centroid.y),b['k'],round(d,1)));b['_x']=1
    BL[:]=[b for b in BL if not b.pop('_x',0)];_n16['houses under a viaduct gone']=len(o);print('  on the rails',o[:30])
@fix(768)
def _():                                                  # a farmyard keeps six metres from the rails
    T=STRtree([r['l'] for r in W['rails']]);R=[r['l'] for r in W['rails']]
    for a in AR:
        if a['k'] not in('yard','court','court_d','garden','gravelc') or a['g'].area>6000: continue
        j=T.query(a['g'],predicate='dwithin',distance=5.5)
        if not len(j) or a.get('n') or a.get('st'): continue
        m=a['g'].difference(unary_union([R[int(i)] for i in j]).buffer(5.5));m=max(getattr(m,'geoms',[m]),key=lambda u:u.area) if not m.is_empty else m
        if m.area>.55*a['g'].area and m.area<a['g'].area-3: a['g']=m.buffer(-1).buffer(1);_n16['yards off the rails']+=1
@fix(1085)
def _():                                                  # a brook ends in the sea, not at the fence of the port
    l=min((l for l in LN if l['k']=='brook'),key=lambda l:l['l'].distance(Point(12057,10047)));c=list(l['l'].coords);assert l['l'].distance(Point(12057,10047))<6
    if math.dist(c[0],(12057,10047))<math.dist(c[-1],(12057,10047)): c=c[::-1]
    o=LineString([c[-1],(12066,10060),(12079,10071),(12096,10079),(12112,10086),(12135,10095)]).difference(LAND.buffer(-1)) if 0 else LineString([c[-1],(12066,10060),(12079,10071),(12096,10079),(12112,10086),(12126,10092)]);l['l']=LineString(c+list(o.coords)[1:]);nopt(o.buffer(2.5))
@fix(797)
def _():                                                  # the ditch goes under the motorway through a culvert instead of ending in half a pond
    P=Point(10312,8431);AR[:]=[a for a in AR if not(a['k']=='water' and a['g'].area<500 and a['g'].distance(P)<9)];l=min((l for l in LN if l['k'] in('canal','brook')),key=lambda l:l['l'].distance(P));c=list(l['l'].coords);i=-1 if math.dist(c[-1],P.coords[0])<math.dist(c[0],P.coords[0]) else 0;q,p=c[i],c[i+(1 if i==0 else -1)]
    t=math.atan2(q[1]-p[1],q[0]-p[0]);pt('culvert',q[0]+math.cos(t)*.6,q[1]+math.sin(t)*.6,t)
@fix(1067)
def _():                                                  # a scrap of ditch that starts at the road and dries up in the sand
    P=Point(15250,9110);n=len(AR);AR[:]=[a for a in AR if not(a['k']=='water' and a['g'].area<700 and a['g'].distance(P)<20)];_n16['scrap of ditch gone']=n-len(AR)
@fix(280)
def _():                                                  # the lake path crosses the outflow above the fall, on a level footbridge, not through the falling water
    r=min((r for r in RD if r['c']=='path' and 60<r['l'].length<95),key=lambda r:r['l'].distance(Point(5816,5548)));c=list(r['l'].coords)
    if c[0][0]>c[-1][0]: c=c[::-1]
    f=[p for p in PT if 'fall' in p[0] and math.dist(p[1:3],(5815,5530))<40];print('  falls',f[:3],[(l['k'],[round(v) for v in l['l'].bounds]) for l in LN if 'fall' in l['k'] and l['l'].distance(Point(5815,5530))<40])
@fix(289)
def _():                                                  # every farmhouse among the rice fields has a footpath along a bund to the next way
    WY=[r['l'] for r in RD if r['c'] in('path','lane','rural','street','main','hw') and not r.get('tn')];T=STRtree(WY);B=STRtree([b['g'] for b in BL]);PY=STRtree([a['g'] for a in AR if a['k'].startswith('paddy')])
    for b in list(BL):
        if b['k'] not in('thatch','house','farm','gassho','cabin') or b['g'].area<60 or not box(21300,5950,22300,6700).contains(b['g']): continue
        if len(T.query(b['g'],predicate='dwithin',distance=9)): continue
        i=int(T.query_nearest(b['g'])[0]);d=WY[i].distance(b['g'])
        if d>70: continue
        from shapely.ops import nearest_points as _np
        q,p=_np(WY[i],b['g']);l=LineString([(p.x,p.y),((p.x+q.x)/2+(q.y-p.y)*.09,(p.y+q.y)/2-(q.x-p.x)*.09),(q.x,q.y)])
        if any(BL[int(j)] is not b for j in B.query(l.buffer(1),predicate='intersects')): continue
        rd('path',list(l.coords),w=1.6);_n16['farmhouse paths']+=1
@fix(1309)
def _():                                                  # a track that runs along the edge of a field runs outside the hedge, not under it
    TK=[r for r in RD if r['c'] in('track','path','lane','rural') and not r.get('tn')];T=STRtree([r['l'] for r in TK]);CR=[a for a in AR if a['k'] in('veg','wheat','bean','fallow','herb','vine','tea','flw_p','flw_r','flw_y','flw_b','flw_w','hayfield','mown') or a['k'].startswith('fr_')];CT=STRtree([a['g'] for a in CR])
    for a in AR:
        if a['k']!='farm': continue
        q=T.query(a['g'],predicate='dwithin',distance=2)
        if not len(q): continue
        g=a['g'].buffer(0);band=g.exterior.buffer(4.6) if g.geom_type=='Polygon' else g.boundary.buffer(4.6);cut=[]
        for i in q:
            r=TK[int(i)];x=r['l'].intersection(band)
            for u in getattr(x,'geoms',[x]):
                if u.geom_type=='LineString' and u.length>19: cut.append(u.buffer(r['w']/2+2.7,cap_style=2))
        if not cut: continue
        cut=unary_union(cut);m=g.difference(cut);m=max(getattr(m,'geoms',[m]),key=lambda u:u.area)
        if m.area<.8*g.area or m.area>g.area-8: continue
        a['g']=m.buffer(-1.2).buffer(1.2);_n16['fields drawn back from a track']+=1
        for k in CT.query(cut,predicate='intersects'):
            c=CR[int(k)];z=c['g'].buffer(0).difference(cut.buffer(1.6))
            if z.is_empty: continue
            z=max(getattr(z,'geoms',[z]),key=lambda u:u.area)
            if z.area>.4*c['g'].area: c['g']=z
@fix(1310)
def _():
    P=Point(7134,11381);n=len(RD);RD[:]=[r for r in RD if not(r['l'].length<30 and r['l'].distance(P)<10 and r['c'] in('path','track','lane','rural','alley'))];_n16['stub gone']=n-len(RD)
@fix(1311)
def _():                                                  # hedge and trees keep off every farm track
    TK=[r['l'].buffer(r['w']/2+1.3) for r in RD if r['c'] in('track','path') and not r.get('tn')];T=STRtree(TK);o=[]
    for l in LN:
        if l['k']=='hedge' and len(j:=T.query(l['l'],predicate='intersects')):
            m=l['l'].difference(unary_union([TK[int(i)] for i in j]))
            if m.length>l['l'].length-.5: continue
            _n16['hedges off a track']+=1
            for u in getattr(m,'geoms',[m]):
                if u.geom_type=='LineString' and u.length>3: o.append(dict(l,l=u))
            l['_x']=1
    LN[:]=[l for l in LN if not l.pop('_x',0)]+o;TR={'round','pine','orange_t','redmaple','palm','sakura','bamboo_t','olive','birch'};n=len(PT)
    T2=STRtree([r['l'].buffer(r['w']/2+1.) for r in RD if r['c'] in('track','path') and not r.get('tn')]);PT[:]=[p for p in PT if p[0] not in TR or not len(T2.query(Point(p[1],p[2]),predicate='intersects'))];_n16['trees off a track']=n-len(PT)
def _clr(l,w,own=()):                                     # nothing in the way: houses, gardens, water, rails
    v=l.buffer(w/2+1.2)
    return not any(b['g'].intersects(v) for b in BL) and not any(r['l'].intersects(v) for r in W['rails'] if not r.get('tn')) and not any(a['g'].intersects(v) for a in AR if a['k'] in('water','canalw','moat','farm','paddy','garden','court','schoolyard','yard'))
def lk16(p,c='lane',w=4.6,far=170,to=None,n=None):        # a street that ends in the grass goes on to the next one
    P=Point(p);e=min((r for r in RD if r['c'] in('street','lane','main','alley','rural') and not r.get('tn')),key=lambda r:min(math.dist(r['l'].coords[0][:2],p),math.dist(r['l'].coords[-1][:2],p)));q=min((e['l'].coords[0][:2],e['l'].coords[-1][:2]),key=lambda c:math.dist(c,p))
    if math.dist(q,p)>18: print('  no street end at',p);return
    best=[];CK=set(c.strip() for c in('street lane main rural alley hw'+(' path track' if c=='path' else '')).split())
    for r in RD:
        if r is e or r['c'] not in CK or r.get('hwy') or r['l'].distance(Point(q))>far or r['l'].length<20: continue
        if to and not(r['n'] and to in r['n']): continue
        for t in range(6,int(r['l'].length)-4,6):
            z=r['l'].interpolate(t);d=z.distance(Point(q))
            if 12<d<far: best.append((d+(0 if e['l'].distance(z)>25 else 60),(z.x,z.y)))
    for d,z in sorted(best)[:160]:
        for b in(.0,.12,-.12):
            m=((q[0]+z[0])/2+(z[1]-q[1])*b,(q[1]+z[1])/2-(z[0]-q[0])*b);l=LineString([q,((q[0]+m[0])/2+(z[1]-q[1])*b*.35,(q[1]+m[1])/2-(z[0]-q[0])*b*.35),m,((z[0]+m[0])/2+(z[1]-q[1])*b*.35,(z[1]+m[1])/2-(z[0]-q[0])*b*.35),z])
            if _clr(substring(l,3,l.length-6),w): rd(c,list(l.coords),n=n,w=w);nopt(l.buffer(w/2+1.4));_n16['street ends joined']+=1;return l
    BB=STRtree([b['g'] for b in BL]);o=None                # a closed row of houses: one gives way
    for d,z in sorted(best)[:220]:
        l=LineString([q,z]);v=substring(l,3,max(4,l.length-6)).buffer(w/2+.9);h=[BL[int(i)] for i in BB.query(v,predicate='intersects')]
        if len(h)<=2 and all(b['g'].area<230 and not b.get('n') for b in h) and (o is None or d+45*len(h)<o[0]) and not any(a['g'].intersects(v) for a in AR if a['k'] in('water','canalw','moat','farm','paddy','schoolyard')) and not any(r['l'].intersects(v) for r in W['rails'] if not r.get('tn')): o=(d+45*len(h),l,h)
    if o:
        i={id(b) for b in o[2]};v=o[1].buffer(w/2+.4);BL[:]=[b for b in BL if id(b) not in i]
        for a in AR:
            if a['k'] in('garden','court','yard','green') and a['g'].intersects(v) and not a.get('n'):
                m=a['g'].buffer(0).difference(v);a['g']=max(getattr(m,'geoms',[m]),key=lambda u:u.area) if not m.is_empty else a['g']
        rd(c,list(o[1].coords),n=n,w=w);nopt(v.buffer(1));LN[:]=[l for l in LN if not(l['k'] in('fence','hedge','wall') and l['l'].intersects(v))];_n16['street ends joined, a house gave way']+=1;return
    print('  no way on from',p)
@fix(28)
def _(): lk16((10697,9908),'path',2.6,260)
@fix(82)
def _(): lk16((25031,7168),'path',2.4,260)
@fix(93)
def _(): lk16((24933,10032),'lane',4.6,120)
@fix(99)
def _(): lk16((24934,10628),'lane',4.6,130)
@fix(118)
def _(): lk16((26092,11766),'lane',4.6,130)
@fix(20)
def _():                                                  # the goods streets open on to the ring road, wide enough for a lorry
    q=(9596,7279);e=min((r for r in RD if r['c'] in('street','lane')),key=lambda r:min(math.dist(r['l'].coords[0][:2],q),math.dist(r['l'].coords[-1][:2],q)));c=list(e['l'].coords);H=min((r for r in RD if r['n']=='环岛公路'),key=lambda r:r['l'].distance(Point(q)))
    if math.dist(c[0][:2],q)<math.dist(c[-1][:2],q): c=c[::-1]
    assert math.dist(c[-1][:2],q)<14;z=H['l'].interpolate(H['l'].project(Point(c[-1])));e['l']=LineString(c+[(z.x,z.y)]);RD[:]=[r for r in RD if not(r['c'] in('path','track','alley') and r['l'].length<60 and r['l'].distance(Point((c[-1][0]+z.x)/2,(c[-1][1]+z.y)/2))<4)];nopt(LineString([c[-1],(z.x,z.y)]).buffer(7))
@fix(26)
def _():                                                  # where the street meets the inside of the town wall, stone steps climb to the wall walk
    q=(10424,10117);w=min((r for r in RD if r['c'] in('path','ped','wallwalk','alley','street','lane') and r['l'].length>200 and r['l'].distance(Point(10434,10112))<14),key=lambda r:r['l'].distance(Point(10434,10112)),default=None);print('  wall',w and (w['c'],w['n'],round(w['l'].distance(Point(q)),1)))
    if w:
        z=w['l'].interpolate(w['l'].project(Point(q)));t=w['l'].interpolate(w['l'].project(Point(q))+15);rd('steps',[q,((q[0]+z.x)/2,(q[1]+z.y)/2),(t.x-(z.x-q[0])*.22,t.y-(z.y-q[1])*.22),(t.x,t.y)],w=2.2,n=None)
@fix(27)
def _():                                                  # the monastery is closed by a wall with a gatehouse to the street, and has a cloister garth
    G=min((a for a in AR if a['k'] in('green','garden','lawn','park','court','mown') and 400<a['g'].area<6000 and a['g'].distance(Point(10182,10412))<4),key=lambda a:a['g'].distance(Point(10182,10412)));g=G['g'].buffer(0);H=unary_union([b['g'].buffer(1.6) for b in BL if b['g'].distance(g)<8]);x=g.exterior.difference(H)
    ps=[u for u in getattr(x,'geoms',[x]) if u.length>8];
    if ps:
        lg=max(ps,key=lambda u:u.length);S=min((r for r in RD if r['c'] in('street','lane') and not r.get('tn')),key=lambda r:r['l'].distance(lg));d,t=min((S['l'].distance(lg.interpolate(t)),t) for t in range(5,int(lg.length)-4,2));p=lg.interpolate(t);q=lg.interpolate(t+1);an=math.atan2(q.y-p.y,q.x-p.x);bl(p.x,p.y,7,4.2,an,'gable','#8d6f5c','stone',use='修道院的门房');z=S['l'].interpolate(S['l'].project(p));rd('path',[(p.x,p.y),(z.x,z.y)],w=2.6);P=p.buffer(3.6)
        for u in ps:
            m=u.difference(P)
            for k in getattr(m,'geoms',[m]):
                if k.length>2: LN.append(dict(k='stonewall',l=k))
        c=g.centroid;ar('pkwalk',LineString([(p.x,p.y),(c.x,c.y)]).buffer(1.1).union(c.buffer(6).difference(c.buffer(4.2))));pt('well',c.x,c.y,0)
@fix(145)
def _():                                                  # the forecourt of the station and the big square are one paved place
    f=lambda u,v:(21445+(u-225)/2.2,13080+(v-858)/2.2);A=Polygon([f(118,832),(f(190,832)),f(290,846),f(290,866),f(172,866)]);ar('court',A,a=0);nopt(A)
@fix(124)
def _():                                                  # the middle of the craftsmen's quarter: a common with a well, drying racks, fruit trees and a way through between the streets
    P=Polygon([(25805,12215),(25938,12228),(25940,12278),(25890,12285),(25800,12275)]);B=unary_union([b['g'].buffer(7) for b in BL if b['g'].distance(P)<8]+[r['l'].buffer(r['w']/2+4) for r in RD if r['l'].distance(P)<8]+[a['g'].buffer(3) for a in AR if a['k'] in('garden','court','yard','park','green','water') and a['g'].distance(P)<4]);g=P.difference(B).buffer(-3).buffer(3);g=max(getattr(g,'geoms',[g]),key=lambda u:u.area)
    if g.area<900: print('  no common',round(g.area),[round(v) for v in P.bounds]);return
    ar('mown',g);c=g.representative_point();x0,y0,x1,y1=g.bounds;ar('court',c.buffer(7));pt('well',c.x,c.y,0);nopt(g,keep=('lamp',));k=0
    for i in range(int(x0)+6,int(x1)-4,8):
        for j in range(int(y0)+6,int(y1)-4,8):
            q=Point(i+((j//8)%2)*3,j)
            if g.buffer(-3).contains(q) and q.distance(c)>13:
                k+=1
                if (i//8*7+j//8*3)%5<3: pt(('orange_t','round','sakura')[(i//24)%3],q.x,q.y,0,.62+.1*((i+j)%3))
                elif k%4==0: pt('table',q.x,q.y,.3)
    for t in(0.6,2.7,4.4): pt('bench',c.x+8.6*math.cos(t),c.y+8.6*math.sin(t),t+1.57)
    lk=[r for r in RD if r['c'] in('street','lane') and r['l'].distance(g)<30];o=0
    for r in sorted(lk,key=lambda r:r['l'].distance(c)):
        z=r['l'].interpolate(r['l'].project(c));l=LineString([(c.x,c.y),(z.x,z.y)])
        if not any(b['g'].intersects(l.buffer(1.5)) for b in BL): rd('path',list(l.coords),w=2.2);o+=1
        if o==2: break
    if not o:
        for r in lk:
            for t in range(4,int(r['l'].length),5):
                z=r['l'].interpolate(t);l=LineString([(c.x,c.y),(z.x,z.y)])
                if l.length<110 and not any(b['g'].intersects(l.buffer(1.5)) for b in BL): rd('path',list(l.coords),w=2.2);o+=1;break
            if o==2: break
    if o<2:                                                # the row of houses is closed: one house makes room for the passage
        c2=[]
        for r in lk:
            for t in range(6,int(r['l'].length)-3,5):
                z=r['l'].interpolate(t);l=LineString([(c.x,c.y),(z.x,z.y)]);h=[b for b in BL if b['g'].intersects(l.buffer(1.7))]
                if l.length<120 and len(h)==1 and h[0]['g'].area<230 and not h[0].get('n'): c2.append((l.length,l,h[0]))
        u=[]
        for d,l,h in sorted(c2,key=lambda v:v[0]):
            if any(l.interpolate(.8,normalized=True).distance(k)<40 for k in u): continue
            u.append(l);BL[:]=[b for b in BL if b is not h];rd('path',list(l.coords),w=2.2);nopt(l.buffer(1.6));o+=1
            if o>=2: break
    _n16['common ways']+=o
print('sitefix16 done',dict(_n16))
