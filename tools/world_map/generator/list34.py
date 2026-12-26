# car parks: tiny ones under a zebra or at the end of an alley become pocket gardens, cars leave the pavement, the station car park of 风草村 gets a real aisle
_Q34=_c28.Counter();_CAR34=('car','car2','car_r','car_w','car_y','car_g','car_b','car_v','van')
_LOT34=('bay','baya','bayg','bayh','evpost','paypost','psign','giveway','solcan','arrow','booth','boom','blooms','bikeshed')+_CAR34
def _off34(z,names): n=len(PT);PT[:]=[p for p in PT if not(p[0] in names and z.contains(Point(p[1:3])))];return n-len(PT)
def _pocket34(x,y,sign=9.5):                                 # a car park with no room for one: a small garden with trees and seats
    C=Point(x,y);t=[a for a in AR if a['k'] in('stall_a','stall_b','stall_g','stall_k','stall_s','pkisle','pkwalk') and a['g'].distance(C)<11 and a['g'].area<300];t+=[a for a in AR if a['k']=='asphalt' and a['g'].area<300 and a['g'].distance(C)<6]
    if not t: _Q34['not found']+=1;return
    U=unary_union([a['g'] for a in t]).buffer(.6,join_style=2).buffer(-.6,join_style=2);i={id(a) for a in t};AR[:]=[a for a in AR if id(a) not in i];z=U.buffer(1.);_off34(Point(x,y).buffer(sign).union(z),_LOT34);_off34(C.buffer(18),('psign',))
    M=unary_union([g for v in S['m'].values() for g in v if g.distance(C)<15]+list(b['g'] for b in BL if b['g'].distance(C)<15)+[a['g'] for a in AR if a['k'] in('walk','court') and a['g'].distance(C)<15])
    for g in _pg(U.difference(M.buffer(.05)),6):
        AR.append(dict(k='park',g=g,pri=1.72));b=g.bounds;R=__import__('random').Random(int(x));m=0
        for _ in range(80):
            q=Point(R.uniform(b[0],b[2]),R.uniform(b[1],b[3]))
            if m<4 and g.buffer(-1.6).contains(q) and all(math.dist(p[1:3],(q.x,q.y))>3.4 for p in PT if abs(p[1]-q.x)<4 and abs(p[2]-q.y)<4): PT.append((('ginkgo','flowerbed','bench','ginkgo')[m],q.x,q.y,0 if m==2 else R.uniform(0,6),.6 if m in(0,3) else 1));m+=1
    W['labels'][:]=[l for l in W['labels'] if not('停车场' in l.get('t','') and C.distance(Point(l['x'],l['y']))<14)];_Q34['tiny car park now a pocket garden']+=1
def _curb34():                                                # no car stands on a pavement or a roof
    WT=STRtree(S['w']);bt=STRtree([b['g'] for b in BL]);P_=STRtree([a['g'] for a in AR if a['k'].startswith('stall')]);out=set()
    for i,p in enumerate(PT):
        if p[0] not in _CAR34 and p[0]!='bay': continue
        g=Point(p[1:3]).buffer(1.3)
        if len(P_.query(g,predicate='intersects')): continue
        if any(WT.geometries[int(j)].intersection(g).area>1.6 for j in WT.query(g,predicate='intersects')) or len(bt.query(Point(p[1:3]),predicate='within')): out.add(i)
    for i in list(out): out|={j for j,q in enumerate(PT) if q[0] in('bay','baya') and math.dist(q[1:3],PT[i][1:3])<1.5}
    z=unary_union([Point(PT[i][1:3]).buffer(3.4) for i in out]) if out else None
    if z is not None: AR[:]=[a for a in AR if not(a['k']=='asphalt' and a['g'].area<70 and z.contains(a['g'].centroid))]
    PT[:]=[p for i,p in enumerate(PT) if i not in out];_Q34['car or bay off the pavement']+=len(out)
def _windgrass34():
    a=next((a for a in AR if a['k']=='grass_p' and a['g'].contains(Point(16950,7770))),None)
    if a is None: _Q34['not found']+=1;return
    L=a['g'];AR[:]=[b for b in AR if b is a or not(b['k'] in('asphalt','stall_k','pkisle','pkwalk','gravelc') and L.buffer(1).contains(b['g'].representative_point()))]
    PT[:]=[p for p in PT if not L.contains(Point(p[1:3])) or p[0] in('giveway','psign')];S['f'][:]=[u for g in S['f'] for u in(_pg(g.difference(L)) if g.intersects(L) else [g])]
    r=_rd28((16950.8,7763.6),(16980.,7759.3))
    if r is not None: r['l']=LineString([(16964.4,7763.2),(16966.5,7762.8),(16980.,7759.3)])
    for v in S['m'].values(): v[:]=[u for g in v for u in(_pg(g.difference(L)) if g.intersects(L) else [g])]
    S['ed'][:]=[u for g in S['ed'] for u in(_ln(g.difference(L.buffer(.1))) if g.intersects(L.buffer(.1)) else [g])]
    bx=lambda *b:box(*b);aisle=unary_union([bx(16943.9,7750.3,16950.9,7776.7),bx(16949,7758.6,16966.6,7765.4)]).buffer(1.4).buffer(-2.8).buffer(1.4).union(bx(16960,7758.6,16966.4,7765.4)).intersection(L.buffer(.3))
    B=[(16940.7,7752.5+4.4*i,1) for i in range(6)]+[(16954.1,y,-1) for y in(7752.5,7768.7,7773.1)]
    st=[bx(x-3.2,y-2.2,x+3.2,y+2.2) for x,y,_ in B];AR.append(dict(k='asphalt',g=aisle,pri=1.76));[AR.append(dict(k='stall_k',g=g,pri=1.75)) for g in _pg(unary_union([q.buffer(.02) for q in st]))]
    wk=LineString([(16966,7749),(16962,7751.5),(16960,7758.8)]).buffer(.9,cap_style=2).intersection(L.buffer(.5));AR.append(dict(k='pkwalk',g=wk,pri=1.85))
    for g in _pg(L.buffer(-.5).difference(unary_union(st+[aisle,wk]).buffer(.15)).buffer(-.5).buffer(.5),5): AR.append(dict(k='pkisle',g=g,pri=1.8))
    h=math.pi/2
    for i,(x,y,s) in enumerate(B):
        PT.append(('bayh' if i==6 else 'bayg',x,y,h*s,1))
        if i in(1,3,7): PT.append((('car2','car_v','car_w')[i%3],x-.2*s,y,0 if s>0 else math.pi,1))
    PT.extend([('solcan',16940.2,7752.5+4.4*i,h,1) for i in(1,2,3,4)]+[('evpost',16938.3,7754.7,h,1),('paypost',16963.2,7757.6,0,1),('arrow',16961,7763.7,math.pi,.8),('arrow',16961,7760.4,0,.8),('lamp',16959.8,7767,0,.9),('birch',16961.8,7772.5,1,.62),('round',16959.6,7778.2,2,.6),('pine',16946,7779.4,3,.55),('birch',16957.2,7750,.4,.5),('blooms',16962.5,7768,1,.6),('blooms',16961,7775.4,2,.6),('blooms',16952.5,7779,2,.6)])
    for l in W['labels']:
        if '停车场' in l.get('t','') and L.contains(Point(l['x'],l['y'])): l['t']='停车场 9 位'
    _Q34['station car park with an aisle']+=1
def _heron34():                                               # the footpath goes round the car park of 鹭湾村, not under the parked cars
    l=_drop28((16681.4,10984.),(16660.3,10983.8),c='path')
    if l is not None: _clip28(l.buffer(1.7,cap_style=2),('pa','f','ed'))
    r=_rd28((16681.4,10984.),(16701.2,11004.3),c='path')
    if r is None: _Q34['not found']+=1;return
    old=r['l'];C=[p[:2] for p in old.coords];C=C if math.dist(C[0],(16681.4,10984))<3 else C[::-1];_clip28(LineString([C[0],old.interpolate(6 if C[0]==old.coords[0][:2] else old.length-6).coords[0][:2]]).buffer(1.8),('pa','f','ed'))
    N=LineString([(16692,10972.6),(16689.6,10978),(16688.6,10984),(16690.6,10991),C[1]]);r['l']=LineString(list(N.coords)+C[2:]);_way28(N,r['w']);_Q34['path round the car park']+=1
def _misc34():
    for p in[(25427,10011),(25688,10011),(25659,10549)]: _pocket34(*p)
    for i,p in enumerate(PT):
        if p[0]=='car2' and math.dist(p[1:3],(3918,10163))<2: PT[i]=(p[0],3919.6,10165.6,0,*p[4:])
for _f in(_misc34,_curb34,_windgrass34,_heron34):
    try: _f()
    except Exception as _e: import traceback;print('list34',_f.__name__,'failed',traceback.format_exc()[-500:])
print('list34',dict(_Q34))
