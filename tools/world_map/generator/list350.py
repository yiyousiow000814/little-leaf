# 星川, all other blocks (user, 2026-12-28 15:38, card: 可以,全部放进地图): 272 narrow houses along the back lanes, 146 old houses higher or lower, nine car towers 12 m higher
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_m9=Counter();_P9=json.load(open('/tmp/h/plan_星川其余街块.json'));_S9=W['surf'];_X=[h['门'] for h in _P9['新房子']];_B9=box(min(x for x,_ in _X)-40,min(y for _,y in _X)-40,max(x for x,_ in _X)+40,max(y for _,y in _X)+40)
_rt=lambda p:affinity.rotate(box(p['x']-p['w']/2,p['y']-p['d']/2,p['x']+p['w']/2,p['y']+p['d']/2),p['angle'],origin=(p['x'],p['y']),use_radians=True)
_pg=lambda g,a=.3:[u for u in getattr(g,'geoms',[g]) if u.geom_type=='Polygon' and u.area>a]
def _ln(g,a=.5):
    g=[u for u in getattr(g,'geoms',[g]) if u.geom_type=='LineString' and u.length>.01]
    if len(g)>1: g=shapely.ops.linemerge(g);g=list(getattr(g,'geoms',[g]))
    return [u for u in g if u.length>a]
for h in _P9['改房子']: BL[int(h['旧编号'])]['h']=h['层数'];_m9['new height']+=1
_way=unary_union([a['g'] for a in AR if a['k'] in('pkwalk','walk','gravelc') and a['g'].intersects(_B9)]+[g for g in _S9['w'] if g.intersects(_B9)]+[g for v in _S9['m'].values() for g in v if g.intersects(_B9)]+[r['l'].buffer(r['w']/2,cap_style=2) for r in RD if not r.get('gone') and r['c'] in('alley','path','ped') and r['l'].intersects(_B9)]);_grn=unary_union([a['g'] for a in AR if a['k'] in('park','lawn') and a['g'].intersects(_B9)])
_HS=[];_FR=[];_new=[];_n0=len(BL)
for h in _P9['新房子']:
    p=h['块'][0];g=unary_union([_rt(q) for q in h['块']]);d=Point(h['门']);c=g.centroid
    E=[LineString(e) for e in zip(g.exterior.coords,g.exterior.coords[1:])];e=min(E,key=lambda e:e.distance(d));m=e.centroid;(ax,ay),(bx,by)=e.coords;l=e.length;nx,ny=(by-ay)/l,-(bx-ax)/l
    if nx*(m.x-c.x)+ny*(m.y-c.y)<0: nx,ny=-nx,-ny
    far=0
    for t in range(0,33):                              # how far the lane is: the whole front opens on it
        s=t*.25;q=LineString([(ax+nx*s,ay+ny*s),(bx+nx*s,by+ny*s)])
        if q.intersection(_way).length>.92*l: far=s;break
    else: print('  no lane before',h['编号'],[round(v,1) for v in h['门']],round(d.distance(_way),1));_m9['NO LANE']+=1;far=d.distance(_way)
    f=Polygon([(ax,ay),(bx,by),(bx+nx*(far+.1),by+ny*(far+.1)),(ax+nx*(far+.1),ay+ny*(far+.1))]).buffer(.01)
    b=dict(parts=[(q['x'],q['y'],q['w'],q['d'],q['angle'],q['roof'],q['color']) for q in h['块']],k=h['种类'],n=None,a=None,h=h['层数'],g=g,door=(m.x if abs(d.distance(e))>1 else d.x,d.y),dr=(math.atan2(ny,nx),2),town=None,use=h['用途'])
    BL.append(b);_HS.append(g);_FR.append(f);_new.append((h,e,(nx,ny),l,far));_m9['new house']+=1
_HU=unary_union(_HS);_FU=unary_union(_FR).difference(_HU);_cut=unary_union([_HU.buffer(.06),_FU]);shapely.prepare(_cut)
for i,g in enumerate(_HS):                            # checks
    o=[j for j in range(len(BL)) if j!=_n0+i and BL[j]['g'].distance(g)<30 and BL[j]['g'].intersection(g).area>.05]
    if o: print('  on a house',_P9['新房子'][i]['编号'],o);_m9['ON A HOUSE']+=1
    if g.intersection(_way).area>.05: print('  on a way',_P9['新房子'][i]['编号'],round(g.intersection(_way).area,2));_m9['on a way']+=1
# ---- yards, fences
_o=[]
for a in AR:
    if a['k'] in('court','court_d','park','lawn','garden') and a['g'].intersects(_cut):
        z=_HU if a['k'] in('park','lawn') else unary_union([_HU,_FU]);P=_pg(a['g'].difference(z),.8);_o+=[{**a,'g':u,**({} if n==0 else {k:None for k in()})} for n,u in enumerate(sorted(P,key=lambda u:-u.area))];_m9['yard redrawn']+=1
    else: _o.append(a)
AR[:]=_o
for u in _pg(_FU.difference(_way).difference(_grn),.1): AR.append(dict(k='pkwalk',g=u.buffer(.04,join_style=2),pri=2.25));_m9['front paved m2']+=round(u.area,1)
for (h,e,n,l,far),f in zip(_new,_FR):                 # over a green strip only the way to the door
    if f.intersection(_grn).area>.3:
        x,y=h['门'];u=LineString([(x,y),(x+n[0]*(far+.1),y+n[1]*(far+.1))]).buffer(.7,cap_style=2)
        for v in _pg(u.difference(_way).difference(_HU),.2): AR.append(dict(k='pkwalk',g=v,pri=2.3));_m9['way over green']+=1
_o=[]
for l in LN:
    if l['k'] in('fence','lowwall','hedge') and l['l'].intersects(_cut):
        P=_ln(l['l'].difference(_cut),.45);_m9['fence m gone']+=round(l['l'].length-sum(u.length for u in P),1);_o+=[{**l,'l':u} for u in P]
    else: _o.append(l)
LN[:]=_o
# ---- small things step aside, those fixed to a wall or a fence go with it
_wh={'acfl','ladder','lean','woodpost','crst','bgate','cloth','cloth_w'};_fx={'dropk','dropw','tactile','grate','lid'};_ft=STRtree([l['l'] for l in LN if l['k'] in('fence','lowwall','hedge') and l['l'].intersects(_B9)]);_bt9=STRtree([b['g'] for b in BL]);_cy=STRtree(_c9:=[a['g'] for a in AR if a['k'] in('court','court_d') and a['g'].intersects(_B9)]);_hz=STRtree(_HS);shapely.prepare(_way);_CR={'car','car_w','car_g','car_v','car2','car_a','car_b','car_c'}
_kp=[];_mvd=[]
for p in PT:
    q=Point(p[1],p[2])
    if not _B9.contains(q) or not(_cut.distance(q)<=.25 or (p[0]!='lamp' and len(_hz.query(q,'dwithin',distance=2. if p[0] in _CR else .55))>0)): _kp.append(p);continue
    if p[0] in('bgate',):
        if _ft.query(q,'dwithin',distance=.5).size and _cut.distance(q)>.7: _kp.append(p);continue
        _m9['gate gone']+=1;continue
    if p[0] in _fx: _kp.append(p);continue
    _mvd.append(p)
_occ=[Point(p[1],p[2]) for p in _kp if _B9.contains(Point(p[1],p[2]))]
ot=STRtree(_occ);_late=[]
for p in _mvd:
    if p[0] in _wh: _m9['went with its wall']+=1;continue
    if p[0] in('round','orange_t','ginkgo','redmaple'): print('  TREE in the way',p);_m9['TREE']+=1
    ok=None;L=p[0]=='lamp';_c=p[0] in _CR
    for r in range(1,40):
        for e in range(16):
            q=Point(p[1]+math.cos(e*.3927)*r*.3,p[2]+math.sin(e*.3927)*r*.3)
            if _cut.distance(q)<.7 or len(_bt9.query(q,'dwithin',distance=2.7 if _c else .75)) or len(ot.query(q,'dwithin',distance=2.4 if _c else 1.2)) or any(q.distance(u)<(2.6 if _c else 1.2) for u in _late): continue
            if L:
                if _way.contains(q) and .3<_way.boundary.distance(q)<.8 and all(not g.contains(q) for v in _S9['m'].values() for g in v if g.distance(q)<1): ok=q;break
            elif len(_cy.query(q,'within')) and not len(_ft.query(q,'dwithin',distance=1.6 if _c else .55)) and _way.distance(q)>(1. if _c else .4): ok=q;break
        if ok: break
    if ok: _kp.append((p[0],round(ok.x,2),round(ok.y,2),*p[3:]));_late.append(ok);_m9['moved '+('lamp' if L else 'thing')]+=1
    else: _m9['no room: '+p[0]]+=1
PT[:]=_kp
# ---- a small awning over the front of a shop, a step before the door of a home
_no={'住家','仓库','工坊','公用洗衣房'}
for i,(h,e,n,l,far) in enumerate(_new):
    m=e.centroid;t=math.atan2(n[1],n[0])-math.pi/2
    if h['用途'] not in _no: PT.append(('aws_%d'%((i*5+l*3)%8//1),m.x+n[0]*.02,m.y+n[1]*.02,t,round(min(1.,(l-.9)/3.5),2)));_m9['awning']+=1
for t in _P9['停车塔加高']:                           # three floors of lifts more: 24 m to 36 m, 36 cars to 54
    m=min((m for m in W['marks'] if m.get('t')=='ptw'),key=lambda m:math.dist((m['x'],m['y']),(t['x'],t['y'])));assert math.dist((m['x'],m['y']),(t['x'],t['y']))<1,t
    b=BL[int(t['旧编号'])];assert b['k']=='pdeck' and b['g'].distance(Point(t['x'],t['y']))<6,t;b['h']=12;m['cap']=54;m['hh']=36
    l=min((l for l in W['labels'] if '停车塔' in str(l.get('t'))),key=lambda l:math.dist((l['x'],l['y']),(t['x'],t['y'])));near_=math.dist((l['x'],l['y']),(t['x'],t['y']))<9;W['labels'].append(dict(t='停车塔 54 位',x=t['x'],y=t['y'],c='bay')) if not near_ else l.update(t='停车塔 54 位');_m9['tower higher']+=1
print('350',dict(_m9))
