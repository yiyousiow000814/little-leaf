# 310: back yards. Three back lanes behind the outer rows of 星川; every yard gets a back door in the wall of its house and, where a way passes, a gate;
# the things in it follow the trade of the house and stand along the walls, with a free way from door to gate. No more than a few bicycles.
import random,shapely,json,re
from shapely import affinity
from shapely.geometry import Point,Polygon,LineString,box
import shapely.ops
from shapely.ops import unary_union,linemerge,nearest_points
from collections import Counter as _C
_pp=lambda g,a=0:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>a]
_ls=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>.01]
_n=_C();_DD={'后院，放垃圾桶和单车。','只够放单车和花盆的小院。','楼后面的小院，放单车和垃圾桶。','后门口有人歇脚的地方。','堆箱子和放单车的地方。','白天停单车和送货的小车，晚上有人把椅子搬出来吃面。'}
_isY=lambda a:a['k'] in('court','court_d') and a.get('d') in _DD
_BG=[b['g'] for b in BL];_bt=STRtree(_BG)
# ---- 1. back lanes
_SOL=lambda g:unary_union([m for k in S['m'] for m in S['m'][k] if m.distance(g)<1]+[w for w in S['w'] if w.distance(g)<1]+[b for b in _BG if b.distance(g)<1])
_al=next(r for r in RD if not r.get('gone') and r['c']=='alley' and 24900<r['l'].centroid.x<25800 and 9700<r['l'].centroid.y<10800)
_LNS=[]
def _lane(name,pts,w,rows,side,line):
    """rows: box that holds the yards; side: which edge of the yard is the back; line: where the yards end"""
    ax=1 if side in('S','N') else 0;big=1e5
    keep={'S':box(-big,-big,big,line),'E':box(-big,-big,line,big),'W':box(line,-big,big,big)}[side]
    ys=[a for a in AR if a.get('yd') and a['g'].geom_type=='Polygon' and a['g'].area<700 and a['k'] in('court','court_d','garden','jgarden') and rows.contains(a['g'].centroid)];used=unary_union([a['g'] for a in ys]+[b for b in _BG if b.intersects(rows.buffer(5))])
    for a in ys:
        x0,y0,x1,y1=a['g'].bounds;g=a['g']
        e=g.intersection({'S':box(x0,y1-1.5,x1,y1),'E':box(x1-1.5,y0,x1,y1),'W':box(x0,y0,x0+1.5,y1)}[side]);ex=e.bounds
        r={'S':lambda:box(ex[0],y1-1,ex[2],line),'E':lambda:box(x1-1,ex[1],line,ex[3]),'W':lambda:box(line,ex[1],x0+1,ex[3])}[side]
        ok={'S':y1<line,'E':x1<line,'W':x0>line}[side]
        if ok: g=unary_union([g,r().difference(used.difference(g.buffer(.01)))]).buffer(.02,join_style=2).buffer(-.02,join_style=2)
        g=max(_pp(g.intersection(keep)) or [a['g']],key=lambda q:q.area);a['g']=g
        bb=[b for b in (_BG[int(i)] for i in _bt.query(g,'dwithin',distance=.5)) if not keep.buffer(.05).contains(b)]
        if bb: print('house over the line',name,[ [round(q,1) for q in b.bounds] for b in bb])
    l=LineString(pts);l=LineString(l.buffer(.01).exterior.coords) if 0 else l;s=l.buffer(w/2,cap_style=2,join_style=1);s=s.difference(unary_union([_SOL(s)]+[a['g'] for a in AR if a['k']=='quay' and a['g'].intersects(s)]).buffer(-.03));s=max(_pp(s),key=lambda q:q.area);S['f'].append(s)
    r=dict(_al);r.update(l=shapely.ops.substring(l,14,l.length) if name=='海滨后巷' else l,w=w,n=name)      # its first metres lie on the shore ground that the 3D world has fixed;RD.append(r);_LNS.append(s)
    for a in AR:
        if a['k'] in('lawn','garden','jgarden','court','court_d','flowers','park','grass_p') and a['g'].intersects(s) and a['g'].intersection(s).area>.05: a['g']=max(_pp(a['g'].difference(s.buffer(.25,join_style=2))),key=lambda q:q.area)
    d=0;_out=s.buffer(6).difference(unary_union([a['g'] for a in AR if a['g'].distance(s)<7 and a['k'] in('court','court_d','garden','jgarden','park','lawn','plaza','plaza_d','quay')]+[b for b in _BG if b.distance(s)<7]))
    for j in range(len(PT)-1,-1,-1):
        p=PT[j]
        if p[0] in('bike','bin','crate','pottedtree','barrel','vending','bikerack','bench') and _out.contains(Point(p[1:3])): PT.pop(j);d+=1;continue
        if s.buffer(2.4 if p[0] in('round','pine','sakura','birch','orange_t','redmaple','ginkgo','jpine','bush') else .5).contains(Point(p[1:3])) and p[0] not in('tactile','grate','lamp','bollard') and not any(_isY(a) and a['g'].contains(Point(p[1:3])) for a in ys): PT.pop(j);d+=1
    print(name,round(l.length),'yards',len(ys),'things away',d,'still over',[ (a['k'],round(a['g'].intersection(s).area,1)) for a in AR if a['g'].intersects(s) and a['g'].intersection(s).area>.3])
_px=next(r['l'] for r in RD if not r.get('gone') and r['c']=='path' and r['l'].distance(Point(25012,10706))<4);_jx=_px.intersection(LineString([(25000,10705.9),(25030,10705.9)]));_jx=_jx.x if _jx.geom_type=='Point' else 25011
_lane('河端后巷',[(_jx,10705.9),(25404,10705.9)],3.2,box(25014,10690,25400,10716),'S',10704.1)
_lane('河端后巷',[(25415,10705.9),(25697.8,10705.9),(25699.2,10705.3),(25699.8,10703.9),(25699.8,10686.6)],3.2,box(25414,10690,25698,10716),'S',10704.1)
_lane('站西后巷',[(25706.6,9801.3),(25731.4,9801.3),(25732.7,9801.9),(25733.2,9803.2),(25733.2,10287.8),(25732.6,10289.3),(25731.2,10289.8),(25729.4,10289.8)],3.2,box(25708,9802,25740,10287),'E',25731.4)
_lane('站西后巷',[(25729.4,10412.6),(25731.6,10412.6),(25732.8,10413.1),(25733.2,10414.4),(25733.2,10673.4)],3.2,box(25708,10415,25740,10670),'E',25731.4)
_lane('海滨后巷',[(24972.0,9849.6),(24972.0,10025.)],3.2,box(24966,9848,24992,10023),'W',24973.8)
for j in range(len(PT)-1,-1,-1):
    p=PT[j]
    if p[0]=='bikerack' and abs(p[1]-25728.6)<2.5 and 10262<p[2]<10296: 
        if p[2]<10286: PT.pop(j);_n['station rack away']+=1
        else: PT[j]=(p[0],25726.2,*p[2:])
# ---- 2. what a way is, and what a wall is
_WAY=[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] not in('hw','ramp','motorway','rail')]+list(S['w'])+list(S['f'])+[a['g'] for a in AR if a['k'] in('pkwalk','walk','plaza','plaza_d','platform','asphalt','parking')]
_open=[a['g'] for a in AR if a['k'] in('court','court_d','park','lawn','sandlot') and a['g'].geom_type=='Polygon' and a['g'].area>(380 if a['k'] in('court','court_d') else 60)];_w0=STRtree(_WAY)
_OPEN=[g for g in _open if len(_w0.query(g,'dwithin',distance=.6))];_WAY+=_OPEN;_opn={g.wkb for g in _OPEN};_wt=STRtree(_WAY);print('open courts and greens',len(_OPEN))
_HW={'lowwall':.68,'mudwall':.68,'whitewall':.85,'stonewall':1.35,'hedge':.65,'wall':.7,'wall2':.7,'adobewall':.7,'moorl':.6}
_PL=[a['g'] for a in AR if a['k'] in('garden','jgarden','court','court_d','lawn','yard','sandlot','snowlot','water','parking') or a.get('yd')]+_BG;_plt=STRtree(_PL)
_FK={'fence','hedge','lowwall','whitewall','mudwall','moorl','rope','wall','wall2','stonewall','adobewall'};_FI=[i for i,l in enumerate(LN) if l['k'] in _FK];_FL=[LN[i]['l'] for i in _FI];_FB=[LN[i]['l'].buffer(_HW.get(LN[i]['k'],.16),cap_style=2) for i in _FI];_ft=STRtree(_FL);_cut={}
_T=json.JSONDecoder().raw_decode(open('/tmp/h/site/things.js',encoding='utf8').read().split('const THINGS = ')[1])[0]
_NEW={'bstep':(1.3,.8),'bgate':(1.5,.7),'gasb':(1.3,.6),'cartons':(1.5,1.),'chairs2':(1.9,.9),'seat_b':(1.5,.9),'seat_c':(1.9,.8),'seat_d':(2.1,.7),'hosec':(1.,.7),'mops':(1.2,.5),'crst':(1.7,1.1),'bik2':(1.7,1.9),'bik3':(2.6,1.9),'lean':(2.6,1.4),'washtub':(1.5,.9),'herbs':(2.,.8),'acfl':(1.9,.6),'boxes':(1.6,1.1),'dolly':(1.5,.8),'bins2':(1.8,.9),'stump3':(1.8,1.2),'potrow':(2.2,.7),'birdt':(.9,.9)}
_sz=lambda p:max(.35,.5*max(_NEW.get(p[0]) or tuple((_T.get(p[0]) or ['','',1.2,1.2])[2:4]))*(p[4] if len(p)>4 else 1))
_GEN={'bike','bikerack','bin','crate','pottedtree','bench','barrel','vending','cloth','greens','table'}
FOOD={'餐厅','拉面店','小吃铺','咖啡馆','茶馆','面包店','便当店','早餐店','食堂','面馆','点心铺','甜点店','居酒屋','椰枣铺'};GOOD={'杂货店','便利店','超市','药妆店','电器行','服装店','书店','旧书店','唱片行','游戏厅','文具店','布店','帽子店','渔具店','药铺'};WORK={'修理铺','手工作坊','木匠铺','工坊','铜器铺','陶器铺','藤编工坊','修车铺'};FLOW={'花店'};HAIR={'理发店','牙科诊所','洗衣店','澡堂'}
# (kind, scale, against the wall?, how often it may stand there)
KIT={'food':[('gasb',1,1,1),('crst',1,1,2),('sacks',.55,1,1),('herbs',1,1,1),('SEAT',1,0,1),('bins2',1,1,1),('washtub',1,1,1),('barrel',.9,1,1),('hosec',1,1,1),('lean',1,1,1),('mops',1,1,1),('acfl',1,1,1)],
 'good':[('cartons',1,1,2),('boxes',1,1,2),('dolly',1,1,1),('SEAT',1,0,1),('bins2',1,1,1),('acfl',1,1,1),('potrow',.9,1,1),('mops',1,1,1),('ladder',.7,1,1),('lean',1,1,1)],
 'work':[('trestles',.5,0,1),('stump3',1,1,1),('lumber',.5,1,1),('paintpots',.9,1,1),('barrel',.9,1,1),('ladder',.8,1,1),('lean',1,1,1),('SEAT',1,0,1),('bins2',1,1,1),('boxes',1,1,1)],
 'flow':[('potrow',1,1,2),('herbs',1,1,2),('jars',.7,1,1),('pot',.9,1,2),('hosec',1,1,1),('washtub',1,1,1),('blooms',.45,0,1),('lean',1,1,1),('bins2',1,1,1)],
 'hair':[('cloth_w',.42,0,2),('washtub',1,1,1),('SEAT',1,0,1),('mops',1,1,1),('potrow',.9,1,1),('acfl',1,1,1),('bins2',1,1,1)],
 'office':[('acfl',1,1,2),('bins2',1,1,1),('SEAT',1,0,1),('bench',.9,1,1),('potrow',1,1,1),('cartons',1,1,1),('birdt',1,0,1),('ladder',.7,1,1),('hosec',1,1,1)],
 'home':[('cloth',.38,0,2),('potrow',1,1,2),('herbs',1,1,1),('washtub',1,1,1),('SEAT',1,0,1),('table',.6,0,1),('greens',.7,1,1),('mops',1,1,1),('barrel',.85,1,1),('birdt',1,0,1),('stump3',1,1,1),('pottedtree',.9,1,1),('hosec',1,1,1),('bins2',1,1,1)]}
TXT={'food':['厨房后面的院子，备菜和洗锅都在这里。','后厨的院子，客人少的时候有人坐在门口剥豆子。','放食材和煤气瓶的后院，墙边种着做菜用的香草。'],'good':['店后面收货的院子，拆开的纸箱压平了等人来收。','进货走这个院子，箱子当天就搬进屋。','放货箱的后院，午休时有人在这里坐一会儿。'],'work':['做活的后院，长一点的木料在这里锯。','修东西的后院，等零件的都放在棚子底下。'],'flow':['花店的后院，刚到的花先在水盆里泡一晚。','育苗的后院，花盆比店里还多。'],'hair':['洗好的毛巾都晾在这个院子里。'],'office':['楼的后院，放空调外机，也有人出来透气。','后门口的院子，下午有人出来晒太阳。'],'home':['住家的后院，晾衣服，也种几盆花。','后院不大，洗衣盆和花盆各占一边。','吃完饭坐一坐的后院，椅子是凑来的。']}
_rdt=STRtree([r['l'] for r in RD]);_ptG=[Point(p[1:3]) for p in PT];_ptT=STRtree(_ptG);_GT=[];_gone=set();_add=[];_REP=[]
def _wall(g,bs):
    s=unary_union([g.boundary.intersection(b.buffer(.55,join_style=2)) for b in bs]) if bs else None
    if s is not None and s.geom_type=='MultiLineString': s=linemerge(s)
    if s is None or s.is_empty: return []
    out=[]
    for l in _ls(s):
        c=list(shapely.simplify(l,.03).coords)
        out+=[(math.hypot(q[0]-p[0],q[1]-p[1]),p,q) for p,q in zip(c,c[1:])]
    return sorted(out,reverse=True)
def _segs(g):
    c=list(shapely.simplify(shapely.remove_repeated_points(g.exterior,.02),.05).coords);return [(math.hypot(q[0]-p[0],q[1]-p[1]),p,q) for p,q in zip(c,c[1:]) if math.hypot(q[0]-p[0],q[1]-p[1])>.6]
def _in(g,x,y,p,q):      # angle that points from the edge into the yard
    a=math.atan2(q[1]-p[1],q[0]-p[0])+math.pi/2
    return a if g.contains(Point(x+.25*math.cos(a),y+.25*math.sin(a))) else a+math.pi
_AW=[a for a in AR if a['k'] in('court','court_d') and _isY(a) and not box(5480,15720,6170,16300).intersects(a['g'])]      # 贝壳岛 is already with the 3D world;
_shut=[]
for a in _AW:
    g=a['g']
    if g.geom_type!='Polygon' or g.area<6: _n['tiny']+=1;_gone.update(int(j) for j in _ptT.query(g,predicate='contains') if PT[int(j)][0] in('bikerack','vending'));continue
    rng=random.Random(int(g.centroid.x*7)*99991+int(g.centroid.y*13));js=[int(j) for j in _bt.query(g,'dwithin',distance=.55)]
    js.sort(key=lambda j:-_BG[j].buffer(.6).intersection(g).area);js=[j for j in js if BL[j]['k'] not in('shed','ware')] or js
    b=BL[js[0]] if js else None;use=(b.get('use') or '') if b else ''
    th='food' if any(u in use for u in FOOD) else 'good' if use in GOOD else 'work' if use in WORK else 'flow' if use in FLOW else 'hair' if use in HAIR else None
    if th is None:
        us=[BL[j].get('use') or '' for j in js[1:]];th=next((t for u in us for t,Q in(('food',FOOD),('good',GOOD),('work',WORK),('flow',FLOW),('hair',HAIR)) if u in Q),None)
    if th is None: th='good' if '店铺' in use and rng.random()<.6 else 'office' if b and b['k'] in('tower_b',) and rng.random()<.6 else 'home'
    I=[int(j) for j in _ptT.query(g,predicate='contains')];old=[j for j in I if PT[j][0] in _GEN];_gone.update(old);stay=[PT[j] for j in I if PT[j][0] not in _GEN]
    near=[PT[int(j)] for j in _ptT.query(g.buffer(1.5),predicate='contains') if int(j) not in I]
    busy=[Point(p[1:3]).buffer(min(2.7,_sz(p)) if p[0] not in('round','ginkgo','palm','orange_t','pine','redmaple','sakura','bush') else .6) for p in stay+near]
    wl_=[_FB[int(k)] for k in _ft.query(g,'dwithin',distance=1.4)];big=g.wkb in _opn
    # back door
    _o=(b.get('dr') or (0,))[0] if b else 0;front=b is not None and b.get('door') and g.distance(Point(b['door'][0]+1.2*math.cos(_o),b['door'][1]+1.2*math.sin(_o)))<.15;door=None
    if front: door=Point(b['door'][:2]);_n['front yard']+=1
    elif js:
        for dep,(L,p,q) in [(d_,w_) for d_ in(3.2,2.2,1.4) for w_ in _wall(g,[_BG[js[0]]])]:      # the side where the yard is deep, not the gap beside the house
            if door is not None: break
            if L<1.6: continue
            for t in rng.sample([.22,.32,.5,.68,.78],5):
                if min(t,1-t)*L<.8: continue
                x,y=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t
                if any(z.distance(Point(x,y))<.8 for z in busy): continue
                o=_in(g,x,y,p,q)
                if not g.buffer(.1).contains(LineString([(x+.2*math.cos(o),y+.2*math.sin(o)),(x+dep*math.cos(o),y+dep*math.sin(o))])): continue
                w=nearest_points(_BG[js[0]],Point(x,y))[0];door=Point(x+.9*math.cos(o),y+.9*math.sin(o));_add.append(('bstep',round(w.x+.42*math.cos(o),2),round(w.y+.42*math.sin(o),2),round(o-math.pi/2,4),1));_n['door']+=1;break
            if door is not None: break
    # gate
    gate=None;W_=[_WAY[int(i)] for i in _wt.query(g,'dwithin',distance=1.3)];reach=1.3
    if not W_ and not front:
        W_=[_WAY[int(i)] for i in _wt.query(g,'dwithin',distance=9)];reach=9
    W_=[q_ for q_ in W_ if q_.wkb!=g.wkb]
    if W_ and not front:
        U=unary_union(W_);nob=unary_union([_BG[j] for j in js] or [Point(0,0)]);best=None
        for L,p,q in _segs(g):
            m=int(max(1,L//.5))
            for i in range(m):
                t=(i+.5)/m
                if min(t,1-t)*L<.85: continue
                x,y=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t;P=Point(x,y)
                if nob.distance(P)<.9: continue
                o=_in(g,x,y,p,q)
                if not g.contains(LineString([(x+.1*math.cos(o),y+.1*math.sin(o)),(x+1.3*math.cos(o),y+1.3*math.sin(o))])): continue
                R=LineString([(x-.1*math.cos(o),y-.1*math.sin(o)),(x-reach*math.cos(o),y-reach*math.sin(o))]);h=R.intersection(U)
                if h.is_empty: continue
                d=P.distance(h);r=LineString([(x-.15*math.cos(o),y-.15*math.sin(o)),(x-(d+.05)*math.cos(o),y-(d+.05)*math.sin(o))])
                if reach>2 and any(_PL[int(k)].intersection(r.buffer(.7,cap_style=2)).area>.12 for k in _plt.query(r.buffer(.7),predicate='intersects') if _PL[int(k)] is not g and not(_PL[int(k)].contains(g.centroid))): continue
                if reach<2 and any(_BG[int(k)].intersects(r) for k in _bt.query(r)): continue
                if any(z.distance(P)<.7 for z in busy) or any(math.hypot(x-q_[0],y-q_[1])<2 for q_ in _GT): continue
                r2=LineString([(x-.3*math.cos(o),y-.3*math.sin(o)),(x-1.7*math.cos(o),y-1.7*math.sin(o))]).buffer(.55,cap_style=2);r3=LineString([(x-.8*math.cos(o),y-.8*math.sin(o)),(x-1.7*math.cos(o),y-1.7*math.sin(o))])
                if any(_BG[int(k)].intersects(r2) for k in _bt.query(r2)) or any(int(k) not in _gone and PT[int(k)][0] not in('tactile','grate','lamp') and r2.distance(_ptG[int(k)])<.6*_sz(PT[int(k)]) for k in _ptT.query(r2.buffer(2.6))) or any(_FL[int(k)].intersects(r3) for k in _ft.query(r3)): continue
                s=(door.distance(P) if door is not None else 0)+d*2+rng.random()*2.5
                if best is None or s<best[0]: best=(s,x,y,o,d)
        if best:
            _,x,y,o,d=best;gate=Point(x,y);_GT.append((x,y,o,g,js));_n['gate']+=1
            hole=affinity.rotate(box(x-.72,y-.75,x+.72,y+.75),o-math.pi/2,origin=(x,y),use_radians=True)
            for k in _ft.query(hole,predicate='intersects'): _cut.setdefault(_FI[int(k)],[]).append(hole)
            if d>1.25 or (reach<2 and d>.25):
                r=LineString([(x,y),(x-(d+.06)*math.cos(o),y-(d+.06)*math.sin(o))]).buffer(.7,cap_style=2);AR.append(dict(k='pkwalk',g=r.difference(g),a=o,pri=2.3));_n['short path']+=1
    if not gate and not front: _n['no way out']+=1
    A=g.buffer(-.18,join_style=2);A=A.difference(unary_union(wl_).buffer(.05)) if wl_ else A;way=LineString([door,gate]).buffer(.62) if door is not None and gate is not None else door.buffer(.9) if door is not None else gate.buffer(.9) if gate is not None else None
    if gate is not None and way is not None: way=way.union(gate.buffer(1.))
    if way is not None: busy.append(way)
    if front and b.get('door'): busy.append(Point(b['door'][:2]).buffer(1.4))
    out=gate is not None or front;nmax=max(1,min(9,round(g.area/11*rng.choice([.45,.75,1,1,1.2])+rng.uniform(-.6,1.4))));K=[k for k in KIT[th] for _ in range(k[3])];K=[k if k[0]!='cloth' or rng.random()<.6 else ('cloth_w',.42,0,2) for k in K if (k[0]!='table' or rng.random()<.22) and (k[0] not in('cloth','cloth_w') or rng.random()<.3) and (k[0] not in('greens','stump3','birdt','pottedtree') or rng.random()<.6)];rng.shuffle(K);K.sort(key=lambda k:0 if k[0] in('cloth','cloth_w','table') else 1 if rng.random()<.5 else 2)
    # bicycles: one or two leant to a wall in one yard of six, a small rack only where there is room and a way
    z=rng.random()
    if out and z<.035 and g.area>70: K.insert(0,('bik3',1,1,1))
    elif out and z<.07 and g.area>40: K.insert(0,('bik2',1,1,1))
    elif out and z<.2: K.insert(1,('bike',.95,1,1))
    K=[(rng.choice(['chairs2','seat_b','seat_c','seat_d','bench']),1 if k[0]=='SEAT' else k[1],0,1) if k[0]=='SEAT' else k for k in K if not(k[0]=='SEAT' and rng.random()<.62) and not(k[0] in('washtub','mops','hosec','potrow','herbs','bins2','birdt') and rng.random()<(.62 if k[0]=='potrow' else .45))]
    if not out: K=[k for k in K if k[0] not in('dolly','bins2')]
    E=_segs(g);wl=sum(e[0] for e in E);put=0;seen=_C()
    for kd,sc,wa,_ in K:
        if put>=nmax: break
        if seen[kd]>=(2 if kd in('crst','potrow','boxes','cartons') else 1): continue
        w,h=[q*sc for q in(_NEW.get(kd) or tuple(_T[kd][2:4]))];hit=None
        for _t in range(26):
            e=rng.uniform(0,wl)
            for L,p,q in E:
                if e<L: break
                e-=L
            t=e/L;x,y=p[0]+(q[0]-p[0])*min(1,t),p[1]+(q[1]-p[1])*min(1,t);o=_in(g,x,y,p,q);z0=Point(x,y);v=h/2+.24+max([0]+[.75 if q_.distance(z0)<.05 and q_.area/max(.1,q_.length)>.28 else 0 for q_ in wl_]) if wa else h/2+rng.uniform(.8,3.2);x+=v*math.cos(o);y+=v*math.sin(o);r=o-math.pi/2+(rng.uniform(-.07,.07) if wa else rng.uniform(-.2,.2))
            B=affinity.rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),r,origin=(x,y),use_radians=True)
            if not A.contains(B) or any(B.distance(z_)<.12 for z_ in busy): continue
            hit=(x,y,r);break
        if hit: busy.append(B.buffer(.12));_add.append((kd,round(hit[0],2),round(hit[1],2),round(hit[2],4),sc));put+=1;seen[kd]+=1;_n['things']+=1;_n.update(['bikes '+kd] if kd in('bike','bik2','bik3') else [])
    t=TXT[th];a['d']=rng.choice(t) if put else '窄窄的一条后院。';a['k']=rng.choice(['court','court','court','court','court_d']) if a.get('pri') else a['k'];_n['theme '+th]+=1
    if big and gate is None: out=True
    if not out: _shut.append((a,g,js,door,busy))
    if not gate and not front: _REP.append((round(g.centroid.x),round(g.centroid.y)))
# yards shut in by neighbours: a small gate to the neighbour's yard that has a way out, as in shared back passages
_outG=[a['g'] for a in _AW if a['g'].geom_type=='Polygon' and not any(a is q[0] for q in _shut) and a['g'].area>=6];_hop=0
_ix={id(q[0]):q for q in _shut}
_CL={'bin','crate','bench','barrel','pottedtree','planter','bush','flowerbed','blooms','greens','table','bike','woodpost','rack'};_lv=0;_gd=[]
for _hop in range(14):
    if _lv and not _gd:      # second round: through a neighbour's garden that reaches the street, small things there make room
        _gd=[a['g'] for a in AR if a['k'] in('garden','jgarden','lawn','park','court','court_d','grass_p') and a['g'].geom_type=='Polygon' and a['g'].area>8 and len(_w0.query(a['g'],'dwithin',distance=.8))];_outG+=_gd
    _ot=STRtree(_outG);new=[]
    for a,g,js,door,busy in list(_ix.values()):
        N=[_outG[int(k)] for k in _ot.query(g,'dwithin',distance=2.6 if _lv else 1.5) if _outG[int(k)].wkb!=g.wkb]
        if not N: continue
        U=unary_union(N);nob=unary_union([_BG[int(k)] for k in _bt.query(g,'dwithin',distance=1.5)] or [Point(0,0)]);best=None
        for L,p,q in _segs(g):
            m=int(max(1,L//.4))
            for i in range(m):
                t=(i+.5)/m
                if min(t,1-t)*L<.8: continue
                x,y=p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t;P=Point(x,y)
                if nob.distance(P)<(.72 if _lv else .85) or any(math.hypot(x-q_[0],y-q_[1])<2 for q_ in _GT): continue
                o=_in(g,x,y,p,q);_d=1.7 if not _lv else max(1.2,min(3.2,U.distance(P)+.7));E_=Point(x-_d*math.cos(o),y-_d*math.sin(o));r2=LineString([(x+1.*math.cos(o),y+1.*math.sin(o)),(E_.x,E_.y)]).buffer(.55,cap_style=2)
                if not U.contains(E_) or nob.intersects(r2) or any(int(k) not in _gone and not(_lv and PT[int(k)][0] in _CL) and r2.distance(_ptG[int(k)])<.6*_sz(PT[int(k)]) for k in _ptT.query(r2.buffer(2.6))): continue
                r3=LineString([(x-1.*math.cos(o),y-1.*math.sin(o)),(E_.x,E_.y)])
                if any(_FL[int(k)].intersects(r3) for k in _ft.query(r3)): continue
                s_=door.distance(P) if door is not None else 0
                if best is None or s_<best[0]: best=(s_,x,y,o)
        if best:
            _,x,y,o=best;_GT.append((x,y,o,g,js));new.append((a,g));_n['gate to a neighbour']+=1
            _z=LineString([(x,y),(x-1.7*math.cos(o),y-1.7*math.sin(o))]).buffer(.6);_gone.update(int(k) for k in _ptT.query(_z.buffer(1)) if PT[int(k)][0] in _CL and _z.distance(_ptG[int(k)])<.4*_sz(PT[int(k)]))
            hole=affinity.rotate(box(x-.72,y-1.1,x+.72,y+.75),o-math.pi/2,origin=(x,y),use_radians=True)
            for k in _ft.query(hole,predicate='intersects'): _cut.setdefault(_FI[int(k)],[]).append(hole)
    if not new:
        if _lv: break
        _lv=1;continue
    for a,g in new: _outG.append(g);_ix.pop(id(a))
print('still shut in',len(_ix),'in 星川',sum(24850<g.centroid.x<25950 and 9700<g.centroid.y<11300 for a,g,*_ in _ix.values()));_REP=[(round(g.centroid.x),round(g.centroid.y)) for a,g,*_ in _ix.values() if not g.buffer(-1.3).is_empty and g.buffer(-1.3).area>3];print('of these wide enough to use',len(_REP))
# a gate needs a fence beside it: yards that had only an edge get one along it; where cars stand the yard stays open and has no gate
_CARK={'car','car2','car_r','car_g','car_y','car_w','car_v','car_b','gdoor','cport_w','cport_v','cport_g','sp_25','cwayb','dropk','van'};_gb=[affinity.rotate(box(x-.72,y-1.1,x+.72,y+.9),o-math.pi/2,origin=(x,y),use_radians=True) for x,y,o,*_ in _GT];_gbt=STRtree(_gb);_newF=[];_NF=[]
for x,y,o,g,js in _GT:
    P=Point(x,y);hasf=len(_ft.query(P,'dwithin',distance=.9))>0
    if not hasf:
        cs=[_ptG[int(k)] for k in _ptT.query(g.buffer(.5),predicate='contains') if PT[int(k)][0] in _CARK]
        if any(c_.distance(P)<3.6 for c_ in cs): _n['open yard, no gate']+=1;continue
        e=g.exterior;cl=[_BG[int(k)].buffer(.5,join_style=2) for k in _bt.query(g,'dwithin',distance=.6)]+[_FL[int(k)].buffer(.8) for k in _ft.query(g,'dwithin',distance=.9)]+[_gb[int(k)] for k in _gbt.query(g,'dwithin',distance=1)]+[f_.buffer(.6) for f_ in _NF if f_.distance(g)<.7]
        cl+=[Point(b['door'][:2]).buffer(1.2) for b in (BL[int(k)] for k in _bt.query(g,'dwithin',distance=1)) if b.get('door')]
        cl+=[r['l'].buffer(r['w']/2+.1) for r in (RD[int(k)] for k in _rdt.query(g)) if not r.get('gone') and r['c'] in('path','alley','lane','ped') and r['l'].intersection(g).length>1]
        cl+=[c_.buffer(3.4) for c_ in cs]
        fr=e.difference(unary_union(cl))
        fr=linemerge(fr) if fr.geom_type=='MultiLineString' else fr
        for l in _ls(fr):
            if l.length>.7: _NF.append(l);_newF.append(dict(k='fence',l=l));_n['fence']+=1
    _add.append(('bgate',round(x,2),round(y,2),round(o-math.pi/2,4),1))
# nothing stands in a gateway
_gw=[affinity.rotate(box(x-.7,y-1.5,x+.7,y+1.4),o-math.pi/2,origin=(x,y),use_radians=True) for x,y,o,*_ in _GT];_gwt=STRtree(_gw);_k=[]
for p in _add:
    if p[0] not in('bgate','bstep') and len(_gwt.query(Point(p[1:3]),'dwithin',distance=.42*_sz(p))): _n['cleared from a gateway']+=1;continue
    _k.append(p)
_add=_k;_k=[];_nft=STRtree(_NF)
for p in _add:
    if p[0]=='bgate' and not len(_ft.query(Point(p[1:3]),'dwithin',distance=1.35)) and not len(_nft.query(Point(p[1:3]),'dwithin',distance=1.35)): _n['lone gate away']+=1;continue
    if p[0] in _NEW and p[0] not in('bgate','bstep'):
        w,h=[q*p[4] for q in _NEW[p[0]]];B=affinity.rotate(box(p[1]-w/2,p[2]-h/2,p[1]+w/2,p[2]+h/2),p[3],origin=(p[1],p[2]),use_radians=True)
        if any(_FB[int(k)].distance(B)<=0 and _FL[int(k)].distance(B)<_HW.get(LN[_FI[int(k)]]['k'],.16)-.05 for k in _ft.query(B.buffer(1.5))) or any(_BG[int(k)].intersects(B.buffer(-.08)) for k in _bt.query(B)): _n['off a wall']+=1;continue
    _k.append(p)
_add=_k
_nl=[]
for i,H in _cut.items():
    r=_ls(LN[i]['l'].difference(unary_union(H)))
    r=[q for q in r if q.length>.25]
    if r:
        LN[i]['l']=r[0];_nl+=[{**LN[i],'l':q} for q in r[1:]]
    else: LN[i]['l']=LineString([(0,0),(0,.01)]);_n['fence gone']+=1;_nl.append(i)
_dead={i for i in _nl if isinstance(i,int)};LN[:]=[l for i,l in enumerate(LN) if i not in _dead]+[l for l in _nl if not isinstance(l,int)]+_newF
PT[:]=[p for j,p in enumerate(PT) if j not in _gone]+_add
print(dict(_n),'taken out',len(_gone),'put',len(_add),'yards',len(_AW));print('no way',_REP[:20]);json.dump([_REP,[[list(map(float,q)) for q in [a['g'].centroid.coords[0]]] for a,*_ in _ix.values()]],open('/tmp/bt/noway310.json','w'))
