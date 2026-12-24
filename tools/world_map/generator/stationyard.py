# stations as people use them: a forecourt of its own for every railway station, whole yards for the cable cars, ticket huts at the piers.
exec(open('/tmp/h/sitefix.py').read(),dict(globals()))
# one goes in by the hall (tickets, waiting, gates) and out by a gate of its own; a fence keeps everybody else off the platform. exec'd in joints.py after linkup.py -> stationyard.json
import json as _js
_sn=collections.Counter();_BK=('arcade','canopy','footbridge');SYLOG=[]
_SR=[None,None,-1];_SB=[None,None,-1]
def _blds(g,m=.4):
    if _SB[2]==-1 or len(BL)<_SB[2]: _SB[:]=[list(BL),STRtree([b['g'] for b in BL]),len(BL)]
    return [b for b in BL[_SB[2]:] if b['k'] not in _BK and b['g'].distance(g)<=m]+[_SB[0][i] for i in _SB[1].query(g.buffer(m),predicate='intersects') if _SB[0][i]['k'] not in _BK]
def _roads(g,m=0):
    if _SR[2]==-1 or len(RD)!=_SR[2]: q=[r for r in RD if r['c']!='ghost' and not r.get('tn')];_SR[:]=[q,STRtree([r['l'] for r in q]),len(RD)]
    return [r for r in (_SR[0][i] for i in _SR[1].query(g.buffer(12+m))) if r['l'].distance(g)<r['w']/2+m]
def _lab(h,t,u,v): x,y=h.F(u,v);W['labels'].append(dict(c='part',t=t,x=x,y=y,z=6.2))
def _drop(g,keep=()):                                     # things that stood where something new comes
    x0,y0,x1,y1=g.bounds;PT[:]=[p for p in PT if p[0] in keep or not(x0-1<p[1]<x1+1 and y0-1<p[2]<y1+1 and g.contains(Point(p[1],p[2])))]
def _band(a,b,w,h,k='pkwalk',pri=1.9): AR.append(dict(k=k,g=LineString([a,b]).buffer(w/2,cap_style=2),pri=pri))
def _fence(h,q,cut=()):                                   # never across a way or a building
    l=LineString([h.F(*z) for z in q]);x=l.buffer(30);c=[r['l'].buffer(r['w']/2+1.1) for r in _roads(x)]+[b['g'].buffer(.1) for b in _blds(l,.1)]+[h.box(*z) for z in cut]
    d=l.difference(unary_union(c)) if c else l;[LN.append(dict(k='fence',l=u)) for u in getattr(d,'geoms',[d]) if u.length>1.6]
# ---------------------------------------------------------------- railway stations
#  name: ground, far corners (radius left, right), things: l=lawn b=bed t=tree k=hut s=sprite o=lobe added outside; u from -1 to 1 along the hall, v metres from the hall wall
_D={
'半山驿站':('gravelc',7,2,[('l',.72,11,11,6),('t','pine',.6,11,.9),('t','pine',.85,10,.7),('k',-.78,4,5,4,'gable','#7a5a3c','热豆汤的小窗口'),('s','logs',-.55,13),('s','table',-.3,12)]),
'落羽站':('court',2,8,[('o',-.55,16,7),('b',-.55,15,9,5),('t','birch',-.62,15,.8),('t','birch',-.45,16,.7),('k',.8,4,4,4,'hip','#5f7f6f','修单车的小亭'),('s','taps',.55,4)]),
'东岔口站':('court_d',3,3,[('l',0,12.5,14,4.6),('t','round',-.12,12.5,.8),('t','round',.12,12.5,.7),('k',-.84,5,5,6,'gable','#6f8a94','换车等候室，墙上贴着两条线的时刻表'),('s','umbrella',.6,10),('s','table',.6,10)]),
'风沙站':('sandlot',4,4,[('k',.8,5,6,5,'flat','#d8bd8a','挡沙的厚墙茶室'),('t','palm',.55,12,.9),('t','palm',-.55,12,.8),('t','palm',-.8,5,.7),('s','barrel',-.35,3.4),('s','barrel',-.28,3.4),('b',0,13,9,2.6)]),
'西湾站':('court',9,9,[('b',-.45,12,8,3),('b',.45,12,8,3),('t','round',-.45,12,.6),('t','round',.45,12,.6),('k',.86,3.6,4,5,'gable','#4f7f8f','晒干鱼片和海带的小铺'),('s','telescope',-.9,4)]),
'盐田站':('gravelc',2,2,[('s','saltheap',-.62,12),('s','barrow',-.5,11),('k',-.84,4.4,6,5,'gable','#e9e4d6','称盐和寄盐的窗口'),('l',.6,12,12,4),('t','round',.7,12,.6),('s','trolley',.3,6)]),
'渡口站':('court_d',6,2,[('k',.82,5,5,7,'hip','#a5563c','等渡轮的茶亭'),('l',-.6,12.5,13,4),('t','redmaple',-.7,12.5,.7),('t','round',-.5,12.5,.7),('s','cart',.5,11)]),
'风草站':('deck',2,2,[('l',-.7,8,9,10),('t','birch',-.76,6,.6),('s','windsock',.88,12),('s','table',.45,11),('s','table',.62,11),('k',.84,4,4.4,4.4,'gable','#c9984f','借风筝的小屋，还的时候写一句风的样子')]),
'海门站':('court',3,3,[('b',-.5,12.5,16,3),('b',.5,12.5,16,3),('t','pine',-.7,12.5,.6),('t','pine',.7,12.5,.6),('s','anchor',0,12.6),('k',-.86,4,4.6,5,'flat','#7f9aa8','海底电缆和铁路共用的小机房'),('k',.86,4,4.6,5,'gable','#8f5a44','便当铺')]),
'桥头站':('court_d',8,3,[('s','table',-.72,5),('s','table',-.72,9),('k',.8,5,7,5,'gable','#6b625a','桥工的旧工棚，现在借雨伞'),('l',.35,13,10,3),('t','round',.35,13,.8)]),
'湖尾站':('deck',3,9,[('o',.6,15,6),('t','round',.62,16,1),('s','bench',.5,12.5),('s','rowboat',-.7,12.5),('k',-.84,4,5,4.6,'gable','#4f6f7f','租鱼竿')]),
'北角站':('snowlot',3,3,[('k',-.8,4.6,6,6,'gable','#c0533a','烤火和烤鱼的小屋'),('s','snowheap',.8,12),('s','snowheap',.66,13),('s','sled',.4,11.5),('s','fishbox',-.45,12),('s','fishbox',-.38,12)]),
'青榄站':('sandlot',5,5,[('t','round',-.6,8,1.2),('s','bench',-.6,5),('s','bench',-.6,11.4),('k',.84,4.4,5,5,'flat','#e2cfa8','榨橄榄油的小铺'),('s','barrel',.62,3.4),('s','pot',.5,12)]),
'鹭湾站':('court',3,9,[('k',-.82,4.6,5.4,5,'hip','#5d8a86','寄放雨鞋和望远镜的柜台'),('s','telescope',.84,4),('l',-.45,12.6,13,3.6),('t','round',-.6,12.6,.6),('s','reeds',-.3,12.6)]),
'南灯站':('gravelc',9,3,[('k',.82,4.4,5,5,'gable','#e9e2d0','灯塔模型和灯油铺'),('s','lantern',-.3,13),('s','lantern',.3,13),('b',.55,12.4,9,3),('t','palm',.55,12.4,.7)]),
'雪笠站':('snowlot',2,7,[('k',-.82,4.6,6,5,'gable','#4b5560','借雪靴，炉子边可以换袜子'),('s','skirack',-.4,3.2),('s','sled',.8,5),('t','pine',.6,12.4,.8),('t','pine',.78,11.4,.6),('s','snowheap',.4,13)]),
'樱花车站':('court',5,5,[('l',-.72,9,9,9),('l',.72,9,9,9),('t','sakura',-.72,9,1.2),('t','sakura',.72,9,1.2),('k',-.9,2.6,4,4,'gable','#6f4f46','樱饼铺'),('s','blooms',0,13)]),
'茶山站':('gravelc',2,2,[('k',.8,4.6,6,5,'gable','#5b6b4a','试新茶的小店'),('s','table',.5,10),('s','table',.68,11),('s','umbrella',.5,10),('b',-.55,11.6,12,3.4),('s','basket',-.8,4),('s','basket',-.75,5)]),
'雾泉站':('court_d',3,3,[('s','steam',-.64,9),('b',-.64,12.6,9,2.6),('k',.82,4.6,5.6,5,'gable','#5a4a44','温泉蛋和毛巾'),('s','bench',-.7,6.4),('s','bench',-.56,6.4),('t','jpine',.6,12.2,.8)]),
'千层湾站':('gravelc',2,2,[('k',-.84,4.4,5,5,'gable','#7a6a4a','卖当天的米饭团'),('l',.6,12.6,12,3.4),('t','round',.68,12.6,.6),('s','ricerack',-.5,12)]),
'灯河港站':('court',3,3,[('b',-.55,11.6,12,3),('b',.55,11.6,12,3),('s','lantern',-.75,11.6),('s','lantern',.75,11.6),('k',.9,3.4,4.6,5,'hip','#8f5a44','寄行李上船的柜台'),('s','clockpole',0,9)]),
'白鹤城站':('court_d',3,3,[('t','jpine',-.6,11.4,1),('t','jpine',.6,11.4,1),('b',-.6,11.4,8,4),('b',.6,11.4,8,4),('k',-.9,3.4,4.6,5,'hip','#3f4652','城里地图和人力车的柜台')]),
'鹿鸣原站':('gravelc',4,4,[('l',.66,11,14,6),('t','redmaple',.6,11,.9),('s','deer',.75,10.4),('s','deer',.5,12),('k',-.88,3.6,4.6,5,'gable','#6d5a44','鹿饼干'),('s','trough',.8,12.6)]),
'铜栗车站':('snowlot',3,3,[('s','skirack',-.6,3.4),('s','skirack',-.45,3.4),('k',.86,4,4.6,6,'gable','#8b3f35','热栗子和手套'),('t','pine',.5,12,.8),('s','sled',-.8,11)]),
'森林车站':('deck',3,3,[('t','round',-.7,11,1),('s','logs',.7,12.4),('k',.88,3.6,4.6,6,'gable','#5b4a33','松果糖和林中地图'),('s','bench',-.55,9)]),
'海边车站':('court',3,3,[('b',-.5,12,14,3),('s','surfrack',.5,12),('t','palm',-.5,12,.7),('k',.88,3.6,4.6,6,'gable','#4f8a9a','租单车和太阳伞')])}
_RT8=[(r['l'],r) for r in W['rails'] if r['n']]
def _yard8(n,big=False):
    b=next((b for b in BL if b['k']=='station' and b['n']==n),None)
    if b is None: _sn['no hall '+n]+=1;return
    c=b['parts'][0];cp=Point(c[0],c[1]);rl=min(_RT8,key=lambda z:z[0].distance(cp))[0];q=rl.interpolate(rl.project(cp));a=c[4]
    if -(q.x-c[0])*math.sin(a)+(q.y-c[1])*math.cos(a)>0: a+=math.pi          # v grows away from the track
    h=Hub(c[0],c[1],a,0,0,None);hw,hd=c[2]/2,c[3]/2;loc=lambda x,y:((x-c[0])*h.c+(y-c[1])*h.s,-(x-c[0])*h.s+(y-c[1])*h.c)
    pz=[A for A in AR if A['k'] in('plaza','court','court_d','plaza_d','gravelc','deck','snowlot','sandlot') and A['g'].distance(b['g'])<9 and 200<A['g'].area<9000 and loc(A['g'].centroid.x,A['g'].centroid.y)[1]>hd-1]
    if not pz: _sn['no forecourt '+n]+=1;return
    A=max(pz,key=lambda A:A['g'].area);L=[loc(x,y) for x,y in A['g'].exterior.coords];u0,u1,v0,v1=min(p[0] for p in L),max(p[0] for p in L),min(p[1] for p in L),max(p[1] for p in L);uw=(u1-u0)/2;um=(u0+u1)/2;d=v1-v0
    T=[]                                                 # where ways come in
    for r in _roads(A['g'],1.5):
        x=r['l'].intersection(A['g'].buffer(3))
        if x.is_empty: continue
        e=min((Point(r['l'].coords[0]),Point(r['l'].coords[-1])),key=lambda e:e.distance(A['g']));e=e if e.distance(A['g'])<3 else x.interpolate(.5,normalized=True) if hasattr(x,'interpolate') and x.geom_type=='LineString' else e
        T.append((*loc(e.x,e.y),r['w'],r))
    door=(0,hd+(1.5 if len(b['parts'])>1 else 0));cor=[LineString([door,(t[0],min(max(t[1],v0+2),v1))]).buffer(max(2,min(4,t[2]/2+.6))) for t in T]+[box(-3,v0-1,3,v0+5)];cu=unary_union(cor)
    free=lambda g:not g.intersects(cu)
    D=_D.get(n);g=A['g'];things=[]
    if D and not big:
        k,rl_,rr_,things=D;A['k']=k;G=box(u0,v0,u1,v1)
        for sd,r in((-1,rl_),(1,rr_)):                    # far corners rounded each in its own way
            x=u0 if sd<0 else u1;r=min(r,uw*.5,d*.7);sq=box(min(x,x-sd*r),v1-r,max(x,x-sd*r),v1)
            if free(sq): G=G.difference(sq).union(Point(x-sd*r,v1-r).buffer(r,quad_segs=8).intersection(sq))
        for t in things:
            if t[0]=='o':
                z=Point(um+t[1]*uw,v0+t[2]).buffer(t[3],quad_segs=8);gz=Polygon([h.F(*p) for p in z.exterior.coords])
                if not _blds(gz,1) and not _roads(gz,1) and not len(WT.query(gz,predicate='intersects')): G=G.union(z)
        g=Polygon([h.F(*p) for p in max(poly(G),key=lambda u:u.area).exterior.coords]);_drop(g,('bs_pole',)+tuple(p for p in {p[0] for p in PT} if p.startswith('bs_')));A['g']=g;A['a']=a
    A.setdefault('pri',1.7)
    bw,bt=[],[]
    # the way from every road to the door, with the yellow strip for people who feel their way
    for t in T:
        e=(t[0],min(max(t[1],v0+.5),v1-.2));ym=v0+min(5.5,d*.55);m=(0,ym) if abs(e[0])>3 else e;m2=(e[0],ym) if abs(e[0])>3 and abs(e[1]-ym)>1.5 else e
        c9=[h.F(*door)]
        for z in(m,m2,e):
            if math.dist(h.F(*z),c9[-1])>.3: c9.append(h.F(*z))
        if len(c9)<2: continue
        l9=LineString(c9);bw.append(l9.buffer(1.7,cap_style=2,join_style=2));bt.append(l9.buffer(.3,cap_style=2,join_style=2))
    if bw and not big: [AR.append(dict(k='pkwalk',g=q,pri=1.9)) for q in poly(unary_union(bw).buffer(.4).buffer(-.4))]
    if bt: [AR.append(dict(k='tact',g=q,pri=2.2)) for q in poly(unary_union(bt))]
    for t in things:
        k=t[0]
        if k in('l','b'):
            u,v=um+t[1]*uw,v0+t[2];z=box(u-t[3]/2,v-t[4]/2,u+t[3]/2,v+t[4]/2).intersection(box(u0+.8,v0+.4,u1-.8,v1-.8) if not any(q[0]=='o' for q in things) else box(u0+.8,v0,u1-.8,v1+9));z=z.difference(cu.buffer(.6)).buffer(-.8).buffer(.8)
            for q in poly(z):
                if q.area>3: h.ar('pkisle',h.P(*q.exterior.coords[:-1]),1.95);_sn['bed or lawn']+=1;c9=q.centroid;(h.pt('blooms',c9.x,c9.y,0,.8) if k=='b' else 0)
        elif k in('t','s'):
            u,v=um+t[2]*uw,v0+t[3]
            if free(Point(u,v).buffer(1.2)): h.pt('board' if t[1]=='surfrack' else t[1],u,v,0,t[4] if len(t)>4 else 1)
        elif k=='k':
            u,v=um+t[1]*uw,v0+t[2]
            for s in(1,-1):
                z=box(s*u-t[3]/2,v-t[4]/2,s*u+t[3]/2,v+t[4]/2);gz=h.P(*z.exterior.coords[:-1])
                if free(z) and not _blds(gz,.8) and not _roads(gz,.6): h.b(s*u,v,t[3],t[4],t[5],t[6],'shop',None,t[7]);_sn['small shop']+=1;break
    # going in and coming out
    sx=1 if sum(t[0] for t in T)<=0 else -1;hb=b['g'].buffer(.3)
    pf=[P_ for P_ in AR if P_['k']=='platform' and P_['g'].distance(b['g'])<9]
    uo=sx*(max(hw,4)+3.2);pv=min((loc(*P_['g'].centroid.coords[0])[1]+2 for P_ in pf),default=None) if pf else None
    under=any(r.get('tn') for r in W['rails'] if r['l'] is rl and r.get('tn')) and n=='枫林中央站'
    if pv is not None and not under:
        z=box(uo-1.7,min(pv,v0),uo+1.7,v0+2.5);gz=h.P(*z.exterior.coords[:-1])
        if not _blds(gz,.1): h.ar('pkwalk',gz,1.88);h.pt('gates',uo,(pv+v0)/2 if v0-pv>3 else v0-.5,0,.72);_lab(h,'出站',uo,v0+1.6);_sn['exit gates']+=1
        ps=max(pf,key=lambda P_:P_['g'].area)['g'];pu=[loc(x,y) for x,y in ps.exterior.coords];pa,pb=min(p[0] for p in pu),max(p[0] for p in pu);fv=max(p[1] for p in pu)+.25
        _fence(h,[(pa,fv),(pb,fv)],[(uo,fv,3.6,3)]);_sn['platform fence']+=1
    pr=(sx*-5.4,v0+1.2)
    for du in(0,1.7): h.pt('ticketm',-sx*(5+du),v0+.9,0)
    h.pt('mapboard',sx*4.6,v0+3.4);h.pt('bin',-sx*8.4,v0+1);h.b(0,door[1]+1.1,5.6,2.6,'flat','#a9b7a0' if len(n)%2 else '#c9b48a','canopy',None,'进站口：左边买票，里面候车，过了验票口就是站台')
    _lab(h,'进站',0,door[1]+3.6);_lab(h,'买票',-sx*5.8,v0+3)
    # washrooms: a small house of their own, or a door in the hall
    for u,v in((um-sx*uw*.98,v0+3.4),(um+sx*uw*.98,v0+3.4),(um-sx*uw*.7,v0+3.4),(um-sx*(uw+4.2),v0+4),(um+sx*(uw+4.2),v0+4)):
        z=box(u-2.6,v-2,u+2.6,v+2);gz=h.P(*z.exterior.coords[:-1])
        if free(z) and not _blds(gz,.8) and not _roads(gz,.6) and not len(WT.query(gz,predicate='intersects')): h.b(u,v,5.2,4,'hip' if len(n)%2 else 'gable','#7d9a95','public',None,'厕所，有给小孩和翅膀大的人用的隔间');_lab(h,'厕所',u,v+3.2);_drop(gz);h.ar('pkwalk',h.box(u,v,6.4,5.4),1.7);break
    else: _sn['washroom inside the hall']+=1
    for q in(-1,1):
        u=um+q*uw*.42;z=Point(u,v0+1).buffer(1)
        if free(z): h.pt('bench',u,v0+1)
    SYLOG.append(dict(站=n,进站='站房正门，进去先是售票和候车，再过验票口',出站='站房旁边的出口闸门',路口=len(T)))
_big={'小叶车站','旧城车站','绿洲车站','长桥站','枫林中央站','星川中央站'}
for b in list(BL):
    if b['k']=='station' and b['n'] and (b['n'] in _D or b['n'] in _big): _yard8(b['n'],b['n'] in _big)
print('station yards',dict(_sn),[b['n'] for b in BL if b['k']=='station' and b['n'] and b['n'] not in _D and b['n'] not in _big],flush=True)
# ---------------------------------------------------------------- cable cars
def _clip(G,ends=2.0,kinds=('path','trail','steps','alley','lane','track','ped')):
    """ways stop at the edge of the new yard; pieces inside go"""
    for r in list(RD):
        if r['c'] in kinds and r['l'].intersects(G):
            d=r['l'].difference(G);o=[u for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>6];RD.remove(r)
            for u in o: RD.append({**r,'l':u})
def _ground(h,G):
    _drop(G);AR[:]=[a for a in AR if not(a['k'] in('gravelc','snowlot','court','yard','deck') and a['g'].area<2500 and a['g'].intersection(G).area>a['g'].area*.5)];LN[:]=[l for l in LN if l['k'] in('cable','hv','brook','canal','ferry','cargo') or not l['l'].intersects(G) or l['l'].length>300]
def _box(h,u,v,r=0): return h.box(u,v,*r)
def cableyard(n,x,y,a,ground,plaza,ticket,halls,queue,exitg,ways,cars,extra,labels,outer=None):
    """x,y the cable hall; the frame has v towards the visitors"""
    h=Hub(x,y,a,0,0,None);b=next(b for b in BL if b['n']==n);G=unary_union([h.box(*z) for z in plaza]).buffer(-2.2).buffer(2.2,quad_segs=4);allg=G.union(b['g'].buffer(5))
    if cars: allg=unary_union([allg]+[h.box(*z) for z in cars])
    g_=[q for q in _blds(allg,.5) if q is not b]
    if g_: G=G.difference(unary_union([q['g'].buffer(2) for q in g_]));print(n,'houses in the yard',len(g_))
    _ground(h,allg);_clip(allg.buffer(1.5))
    rs=[r['l'].buffer(r['w']/2+.1) for r in RD if r['c'] in CAR and r['l'].intersects(allg)];G=G.difference(unary_union(rs)) if rs else G
    [h.ar(ground,q,1.72,a=a) for q in poly(G) if q.area>8];h.ar('pkwalk',b['g'].buffer(3.2,join_style=2),1.74)
    for z in cars or []: gz=h.box(*z).buffer(-3).buffer(3,quad_segs=5);h.ar('parking',gz,1.76)
    for u,v,w,d,rf,col,use in halls: h.b(u,v,w,d,rf,col,'chalet',None,use)
    for f in queue: h.pt('queue',*f)
    for u,v,aa in ticket: h.pt('gates',u,v,aa,.8)
    for u,v,aa in exitg: h.pt('gates',u,v,aa,.72)
    for c_,q,w in ways: RD.append(dict(c=c_,l=LineString([h.F(*z) for z in q]),w=w,n='',town=0,br=[],tn=[],**(dict(trk=False,bus=w>6) if c_=='lane' else {})))
    for k,u,v,*r in extra: h.pt(k,u,v,*r)
    for t,u,v in labels: _lab(h,t,u,v)
    SYLOG.append(dict(站=n,进站='售票厅买票，排队，过验票口上车',出站='另一边的出口闸门，直接回到广场'));return h,allg
def _bays(h,u0,v,n,st=3.1,aa=math.pi/2,p=.6,rr=__import__('random').Random(5)):
    for i in range(n):
        h.pt('baya' if i==0 else 'bay',u0+i*st,v,aa-math.pi/2)
        if i and rr.random()<p: h.pt(rr.choice(('car','car2','car_g','car_r','car_y')),u0+i*st,v,aa-math.pi/2)
# 雾泉: the big one in the valley. v grows to the south, u to the east
if any(b['n']=='雾泉缆车站' for b in BL):
    _r0=[r for r in RD if r['c'] in('path','trail') and r['l'].distance(Point(23200,6760))<60];_ends=[]
    h,ag=cableyard('雾泉缆车站',23200,6760,0,'court_d',[(-6,21,56,26),(-24,8,18,18)],[(-3.6,11.6,0)],[(-4,18.5,20,8.4,'hip','#4b4f56','售票厅：买票、看山上的天气，里面有暖炉和候车的长凳'),(-27,16.5,6,4.6,'gable','#7a5a44','登山杖和热汤，山里人自己开的小铺'),(-27,9.5,5.4,4,'gable','#7d9a95','厕所，有给小孩和翅膀大的人用的隔间')],
     [(2.6,11.8,0),(-9.6,11.8,0)],[(12.4,8.6,math.pi/2)],[],[(46,19,46,31)],
     [('board',6.6,24),('mapboard',-14.6,24.6),('ticketm',1,23.6),('ticketm',2.8,23.6),('bench',-18,31),('bench',-10,31),('bench',8,31),('bin',12,30.6),('clockpole',14,24),('lamp',-20,32.6),('lamp',0,32.6),('lamp',18,32.6),('lamp',18,16),('bikerack',-20,20,math.pi/2),('redmaple',-30.4,28,0,.9),('jpine',-22,27,0,.8),('blooms',-6,30.6),('blooms',2,30.6),('signpost',-31,21)],[('售票厅',-4,24.4),('排队上车',-3,13.4),('出口',14.4,11.4),('厕所',-27,12.6),('下车和接人',4,36)])
    _bays(h,27.6,9.6,13);_bays(h,27.6,28.6,7);h.pt('bayb',58,28.4,0);h.pt('bus',58,28.4,0);h.pt('bs_pole',51.4,30.6);h.pt('arrow',40,19,math.pi)
    h.ar('pkisle',h.box(23.9,19,1.6,28).buffer(-.6).buffer(.6),1.9);[h.pt('round',23.9,v,0,.6) for v in(9,17,25)];h.ar('pkwalk',h.box(20.5,20,5,26),1.86);h.pt('zebra',25.6,21,math.pi/2,.35)
    _fence(h,[(-15,-12),(-15,14.6),(-14.6,14.6)]);_fence(h,[(-15,-12),(13,-12),(13,6.4)]);_fence(h,[(6.6,14.6),(12.6,14.6),(12.6,11)])
    # the road: a lane from 雾坡 along the foot of the slope
    _w=[r for r in RD if r['c'] in('path',) and r['l'].distance(Point(23372,6777))<6 and r['l'].length>40]
    for r in _w: RD.remove(r)
    q=min((r for r in RD if r['c'] in('street','rural','lane','main') and r['l'].distance(Point(23380,6795))<60),key=lambda r:r['l'].distance(Point(23372,6777)));p=q['l'].interpolate(q['l'].project(Point(23385,6783)))
    RD.append(dict(c='lane',l=LineString(smooth([(p.x,p.y),(23352,6779),(23312,6781),h.F(68,19),h.F(60,19)],4)) if 'smooth' in globals() else LineString([(p.x,p.y),(23352,6779),(23312,6780),h.F(68,19),h.F(60,19)]),w=6.4,n='缆车路',town=0,bus=True,trk=False,br=[],tn=[]))
    PT[:]=[z for z in PT if not RD[-1]['l'].buffer(5).contains(Point(z[1],z[2]))]
    _low=min((r for r in RD if r['c']=='path' and r['l'].distance(Point(23160,6785))<30),key=lambda r:r['l'].distance(Point(*h.F(-35,25))),default=None)
    for r in [r for r in RD if r['c'] in('path','steps','trail') and r['l'].distance(Point(23200,6740))<34]:   # the mountain path passes outside, west of the yard
        e=min((r['l'].coords[0],r['l'].coords[-1]),key=lambda c:math.dist(c,(23200,6745)))
        if math.dist(e,(23200,6745))<34:
            z=LineString([e,h.F(-21,-15),h.F(-35.5,-6),h.F(-36,10),h.F(-33,18)]);RD.append({**r,'l':z,'n':None,'st':None});_sn['mountain path led round the yard']+=1;break
    for r in RD:
        if r['c']=='path' and r['l'].distance(ag)<4 and r['l'].length>30: _sn['path meets the yard']+=1
# 铜栗: hall on the slope; v to the south
if any(b['n']=='铜栗缆车站' for b in BL):
    b=next(b for b in BL if b['n']=='铜栗缆车站');a=b['parts'][0][4];st=min((r for r in RD if r['c']=='street' and r['n']=='缆车坡'),key=lambda r:r['l'].distance(Point(11606,2809)))
    h=Hub(11606,2809,a,0,0,None);cars=[(17,30,44,20)]
    h,ag=cableyard('铜栗缆车站',11606,2809,a,'snowlot',[(-2,0,54,34),(-20,20,18,20)],[(-15.4,-3,math.pi/2)],[(-20.5,6.8,9,7,'gable','#6b4a36','售票的小木屋，窗口挂着山顶今天的颜色'),(20,13,6,4.4,'gable','#7d9a95','厕所，门口有拍雪的刷子'),(4,-13,14,4.6,'gable','#8f6f5a','放滑雪板和雪橇的长棚')],[(-19,-3,math.pi/2),(-19,-7.4,math.pi/2)],[(-15.4,4,math.pi/2)],[],cars,
     [('mapboard',-10,13.6),('ticketm',-14.8,8),('board',-26,1),('bench',-4,13.6),('bench',2,13.6),('bin',6,13.6),('lamp',-26,-10),('lamp',-26,12),('lamp',12,15),('skirack',14,-10.6),('sled',18,-8.6),('snowheap',26,-12),('clockpole',-22,14)],[('售票',-20.5,12),('排队上车',-20,-9.6),('出口',-11.6,6),('厕所',20,16.6)])
    _bays(h,-1,35.2,8);h.pt('bayb',30,35.4,0);h.pt('bs_pole',23.4,37);h.pt('bus',30,35.4,0);h.pt('arrow',6,27,0)
    e=min((st['l'].coords[0],st['l'].coords[-1]),key=lambda c:math.dist(c,h.F(-20,10)));o=e==st['l'].coords[0];q=[h.F(-22,29),h.F(-3,29)];c=list(st['l'].coords);st['l']=LineString(q[::-1]+c if o else c+q) if math.dist(e,h.F(-22,29))>4 else st['l'];print('缆车坡 end',[round(v) for v in e],'to',[round(v) for v in h.F(-22,29)])
    _fence(h,[(-13.6,-9.4),(-13.6,-6)]);_fence(h,[(-13.6,-9.4),(14.6,-9.4),(14.6,9.6),(-10,9.6)])
# 谷口: a small one for skiers
if any(b['n']=='谷口缆车站' for b in BL):
    b=next(b for b in BL if b['n']=='谷口缆车站');a=b['parts'][0][4]
    h,ag=cableyard('谷口缆车站',b['parts'][0][0],b['parts'][0][1],a,'snowlot',[(4,0,24,30)],[(1,-7.6,0)],[(9,-10,6.4,5,'gable','#9a5b43','售票和租滑雪板的窗口'),(9.4,11,5,4,'gable','#7d9a95','厕所和换靴子的长凳')],[(-3,-10.2,0)],[(1,7.4,0)],[],None,
     [('skirack',3,-13),('mapboard',14,-6),('bench',14,2),('bench',14,6),('lamp',15,-13),('lamp',15,13),('sled',2,12),('snowheap',-5,13),('board',5,-13.4)],[('售票',9,-6.4),('上车',0,-10.4),('出口',1,10)])
    _fence(h,[(-8,-6),(-8,-7.6),(-3.4,-7.6)]);_fence(h,[(-8,6),(-8,7.4),(-3,7.4)])
# 云端: a terrace of cloud stone, no cars at all
if any(b['n']=='云端缆车站' for b in BL):
    b=next(b for b in BL if b['n']=='云端缆车站');a=b['parts'][0][4]
    h,ag=cableyard('云端缆车站',b['parts'][0][0],b['parts'][0][1],a,'court',[(5,14.5,32,13),(18.5,2,11,34)],[(-7,9.6,0)],[(19,-10,7,6,'dome','#8fa3cf','售票的圆亭，屋顶上有一颗会转的星'),(22,12,4.6,4,'gable','#7d9a95','厕所')],[(-3,13,0)],[(8,9.6,0)],[],None,
     [('mapboard',13.6,16),('ticketm',19,-5.6),('bench',0,19.6),('bench',6,19.6),('telescope',22,4),('chime',-9,18),('chime',13.6,-13),('lamp',-9,14),('lamp',22,-15),('lamp',22,18),('cloudtree',19,16,0,.7),('blooms',19,5)],[('售票',19,-5),('上车',-7,12),('出口',9,12)])
# 半山 and 山顶: a yard, a warm shelter and one gate each way
for n,use,ex in(('半山站','换车的人在这里喝一杯热水，窗边有借书架',[('table',-12,9),('table',-8,10),('telescope',12.4,-9),('signpost',-13,-8),('mapboard',-4,10.6),('bench',12.4,4),('bin',12.6,8),('blooms',12,-4)]),('白绒山顶站','避风的小屋，墙上写着今天的风有多大',[('telescope',12.6,-6),('telescope',12.6,0),('flag',-13,-9),('mapboard',-4,10.6),('bench',12.4,6),('stone',-13,9),('snowheap',12,10)])):
    b=next((b for b in BL if b['n']==n),None)
    if b is None: continue
    p=b['parts'][0];h=Hub(p[0],p[1],p[4],0,0,None);h.pt('gates',-10.6,3,math.pi/2,.62);h.pt('gates',-10.6,-3,math.pi/2,.62);_lab(h,'上车',-13,3);_lab(h,'出口',-13,-3)
    z=h.box(8,9.4,6,4.4)
    if not [q for q in _blds(z,.3) if q is not b]: h.b(8,9.4,6,4.4,'gable','#8a6a48','chalet',None,use)
    for q in ex: h.pt(*q)
    _fence(h,[(-10.6,6),(-10.6,6.8),(-9,6.8)]);SYLOG.append(dict(站=n,进站='一边上车，一边出口',出站='出口闸门'))
# ---------------------------------------------------------------- piers of the ferries: tickets and a waiting room on land, gates at the root
_PR=[('樱花码头','hip','#6f4f46','等船室，卖樱花汽水','sakura'),('椰风码头','flat','#d8bd8a','棕榈叶顶的等船棚，卖椰子','palm'),('星川码头','flat','#5a6470','等船室和海上巴士的时刻屏','round'),('灯河港码头','hip','#8f5a44','等船室，墙上挂着三十年的船票','redmaple'),('旧城港','hip','#b5523c','等船厅，窗口卖去热带的船票','round'),('渡口茶房','gable','#7a5a3c','船票和茶在同一个窗口卖','round'),('老渡口','gable','#8a7a5a','摇铃叫船的小亭','round')]
for n,rf,col,use,tr in _PR:
    p=next((p for p in W['pois'] if p['n']==n),None)
    if not p: continue
    P_=Point(p['x'],p['y']);cand=[a for a in AR if a['k'] in('pier','quay','boardwalk') and a['g'].distance(P_)<140];L_=C9['LAND'].intersection(P_.buffer(260));L3,L1=L_.buffer(-3),L_.buffer(-1)
    if not cand: _sn['no pier for '+n]+=1;continue
    pg=min(cand,key=lambda a:a['g'].distance(P_))['g'];w=[r for r in _roads(pg.buffer(14).intersection(P_.buffer(160)),0)];best=None
    for r,(zw,zd,mx) in [(r,q) for q in((17,13,46),(13,10.4,95)) for r in w]:
        if best and zw<17: break
        l=r['l'];n9=max(2,int(l.length/3))
        for i in range(n9+1):
            s=l.length*i/n9;q=l.interpolate(s);dd=q.distance(pg)
            if not(4<dd<mx) or not L_.contains(q): continue
            aa=dirat(l,s)
            for sg in(1,-1):
                for off_ in(r['w']/2+9,r['w']/2+12):
                    x,y=q.x-math.sin(aa)*off_*sg,q.y+math.cos(aa)*off_*sg;t=aa if sg>0 else aa+math.pi;H8=Hub(x,y,t,0,0,None);z=H8.box(0,0,zw,zd)
                    if _blds(z,1) or not L3.contains(z) or len(WT.query(z,predicate='intersects')) or [q2 for q2 in _roads(z,.5)] or z.distance(pg)<1 and 0: continue
                    if best is None or dd<best[0]: best=(dd,H8,z,r)
    if best is None: _sn['no room for tickets at '+n]+=1;print('no room at the pier',n);continue
    dd,h,z,r=best;_drop(z);h.ar('pkwalk',z.buffer(-1.5).buffer(1.5),1.72);h.ar('pkwalk',h.box(0,-9,4,8),1.71);h.b(0,2.2,13,6.4,rf,col,'public',None,use);h.pt('ticketm',-5,-1.9);h.pt('ticketm',-3.3,-1.9);h.pt('mapboard',5,-2);h.pt('bench',2.4,-3.4);h.pt('bench',-1.4,-3.4);h.pt('bin',7.4,-3.4);h.pt('lamp',-7.6,-5.4);h.pt(tr,7.4,-5.2,0,.6);h.b(9.9 if 0 else -0.,7.9,4.6,3.6,'gable','#7d9a95','public',None,'厕所') if not _blds(h.box(0,8,5,4),.2) and L1.contains(h.box(0,8,6,5)) else 0
    _lab(h,'船票和等船',0,-5.4);_sn['pier tickets']+=1
    # gates where the pier begins
    q=min(((x,y) for x,y in LineString(r['l'].coords).coords),key=lambda c:Point(c).distance(pg));e=shapely.shortest_line(Point(q),pg);c0=e.coords[-1];ii=pg.buffer(-1.6);ii=ii if not ii.is_empty else pg;c1=ii.boundary.interpolate(ii.boundary.project(Point(c0))) if ii.geom_type=='Polygon' else Point(c0);PT.append(('gates',c1.x,c1.y,dirat(r['l'],r['l'].project(Point(c0)))+math.pi/2,.7));SYLOG.append(dict(站=n,进站='路边的船票屋买票等船，桥头验票上船',出站='桥头另一边的闸门'))
_js.dump(SYLOG,open('/tmp/h/stationyard.json','w'),ensure_ascii=False,indent=1);print('station yards',dict(_sn),flush=True)
