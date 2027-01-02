# every works yard, rubbish station, substation, fire and watch house can be reached by a lorry; where not, a drive with a gate is made
import math,shapely
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
pp_=lambda g,m=.3:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
DROP={'oak','olive','round','pine','jpine','birch','redmaple','sakura','palm','bush','shrub','tuft','stone','rock','blooms','bench','table','umbrella','barrel','flowerbed','pot','planter','grass','laundry','boat','barrow','cart','woodpile'}
KEYS=('垃圾站','变电','消防','水龙屋','巡守','水厂','净水','污水','泵','厂','电站','总站','维修','车坊','收集','货场')
YK={'court','court_d','yard','gravelc','asphalt','deck','slab','sandlot','snowlot','flagst','shingle','gravel','sandp','schoolyard','terrace','plaza','cloud','parking'}
WK={'whitewall','lowwall','fence','hedge','mudwall','stonewall','adobewall','hoard','rope','rope2'}
_a=[a for a in AR if a['k'] in YK or a['k'][:2]=='dv'];TA_=STRtree([a['g'] for a in _a]);_m=[u for v in S['m'].values() for u in v];TM_=STRtree(_m);_p=S['w']+S['f'];TP_=STRtree(_p);_w=[l for l in LN if l['k'] in WK];TW_=STRtree([l['l'] for l in _w]);TB_=STRtree([b['g'] for b in BL])
CAN={'canopy'};NEED=[];NO=[];OK_=0
for c in [p for p in W['pois'] if any(k in (p.get('n') or '') for k in KEYS) and '巴士' not in p['n'] and '精灵' not in p['n']]:
    q=Point(c['x'],c['y']);y=[_a[int(i)] for i in TA_.query(q,predicate='dwithin',distance=4) if _a[int(i)]['k'] in YK and 40<_a[int(i)]['g'].area<20000]
    if not y: continue
    y=min(y,key=lambda a:(a['g'].distance(q)>0,a['g'].area))['g'];Z=y.buffer(45)
    A=unary_union([y]+[_a[int(i)]['g'] for i in TA_.query(Z,predicate='intersects') if _a[int(i)]['g'].distance(y)<40]+[_m[int(i)] for i in TM_.query(Z,predicate='intersects')]+[_p[int(i)] for i in TP_.query(Z,predicate='intersects')]).buffer(.35).intersection(Z)
    car=unary_union([_m[int(i)] for i in TM_.query(Z,predicate='intersects')]).intersection(Z)
    if car.is_empty: NO.append((c['n'],round(q.x),round(q.y),'no road'));continue
    bad=unary_union([_w[int(i)]['l'].buffer(.2) for i in TW_.query(Z,predicate='intersects')]+[BL[int(i)]['g'] for i in TB_.query(Z,predicate='intersects') if BL[int(i)]['k'] not in CAN])
    fr=pp_(A.difference(bad).buffer(-1.25),.2);ok=any(f.intersection(y).area>2 and f.intersects(car.buffer(-1.2)) for f in fr)
    if ok: OK_+=1
    else: NEED.append((c,y,q))
print('yards fine',OK_,'need a way',len(NEED),'no road',NO)
MADE=[]
for c,y,q in NEED:
    zone=y.buffer(46);fire='消防' in c['n'] or '水龙' in c['n'];hw=2.6 if fire else 1.8
    if any(y.distance(o)<1 for o in MADE): continue
    bl=unary_union([BL[int(i)]['g'] for i in TB_.query(zone,predicate='intersects')]);car=unary_union([_m[int(i)] for i in TM_.query(zone,predicate='intersects')]).intersection(zone)
    near=lambda ks:[t for t in PT if ks(t[0]) and zone.contains(Point(t[1:3]))]
    wt=unary_union([a['g'] for a in AR if a['k'] in('water','paddy','paddyw','paddyg','pond','platform','garden','jgarden','veg','lawn') and a['g'].distance(y)<46 and a['g'].intersection(y).area<.3*a['g'].area]+[a['g'].buffer(.3) for a in AR if a['k'][:2]=='dv' and a['g'].distance(y)<46]+[l['l'].buffer(1.2) for l in LN if l['k'] in('brook','canal') and l['l'].distance(y)<46]+[r['l'].buffer(3.2) for r in W['rails'] if not r.get('gone') and not r.get('br') and r['l'].distance(y)<46]+[Polygon()])
    oth=unary_union([a['g'] for a in AR if a['k'] in YK|{'park','wheat','bean','tea','hayfield','vine'} and a['g'].distance(y)<46 and a['g'].area<20000]+[Polygon()]).difference(y.buffer(.3))
    zs=[Point(t[1:3]) for t in near(lambda k:k[:3]=='zeb' or k in('tactile','xing','stopline','giveway'))];st=[Point(t[1:3]) for t in near(lambda k:k[:3]=='bs_')];hy=[Point(t[1:3]) for t in near(lambda k:k in('hydrant','signal','lamp','gaslamp','pylon','pole') or k[:3]=='car' or k=='van')];tr=[Point(t[1:3]) for t in near(lambda k:k in('oak','olive','round','pine','jpine','birch','redmaple','sakura','palm','treepit'))]
    wl=[l for l in LN if l['k'] in WK and l['l'].distance(y)<46];ends=[Point(r['l'].coords[e]) for r in RD if not r.get('gone') and r['c'] in('lane','street','main','rural','avenue') and r['l'].distance(y)<46 for e in(0,-1)]
    hwy=unary_union([r['l'].buffer(r['w']/2+2) for r in RD if not r.get('gone') and r['c'] in('hw','ramp','motorway') and r['l'].distance(y)<46]+[Polygon()]);best=None;ob=unary_union([bl.buffer(.6),wt])
    for rel in(0,1):
        for poly in pp_(car,20):
            for ring in [poly.exterior]+list(poly.interiors):
                for s in range(0,int(ring.length)):
                    p=ring.interpolate(s)
                    if p.distance(y)>40 or zone.exterior.distance(p)<1 or hwy.contains(p): continue
                    a=ring.interpolate(max(0,s-1));d=ring.interpolate(min(ring.length,s+1));t=math.atan2(d.y-a.y,d.x-a.x)
                    if any(z.distance(p)<4+hw for z in zs) or any(z.distance(p)<(9 if not rel else 6.5) for z in st) or any(z.distance(p)<(8 if not rel else 4) for z in ends): continue
                    for sg in(-1,1):
                        for dg in((0,-14,14) if not rel else (0,-14,14,-28,28)):
                            h=t+sg*math.pi/2+math.radians(dg);ux,uy=math.cos(h),math.sin(h)
                            if poly.contains(Point(p.x+ux*1.2,p.y+uy*1.2)): continue
                            L0=LineString([(p.x,p.y),(p.x+ux*44,p.y+uy*44)]).intersection(y)
                            if L0.is_empty: continue
                            L=L0.distance(p)+4.5;l=LineString([(p.x+ux*.4,p.y+uy*.4),(p.x+ux*L,p.y+uy*L)]);z=l.buffer(hw,cap_style=2)
                            if z.intersects(ob) or z.intersection(car).area>2.2 or z.intersection(y).area<hw*4: continue
                            v=L+oth.intersection(z).area*.8+3*sum(z.distance(x)<.8 for x in tr)+9*sum(z.distance(x)<.4 for x in hy)+abs(dg)*.12
                            if best is None or v<best[0]: best=(v,p,ux,uy,L,z)
        if best: break
    if not best: print('  none',c['n'],round(q.x),round(q.y));continue
    v,p,ux,uy,L,z=best;pd=min((a for a in AR if a['k'] in('dvs','dvc','dvb','dvp','dvf') and a['g'].area>9),key=lambda a:a['g'].distance(q));nx,ny=-uy,ux;e=hw+1.3
    fl=Polygon([(p.x+nx*e-ux*.1,p.y+ny*e-uy*.1),(p.x-nx*e-ux*.1,p.y-ny*e-uy*.1),(p.x-nx*hw+ux*1.7,p.y-ny*hw+uy*1.7),(p.x+nx*hw+ux*1.7,p.y+ny*hw+uy*1.7)])
    g=unary_union([z,fl]).difference(unary_union([car,y]+[u for u in S['w']+S['f'] if u.distance(z)<3]));AR.extend(dict(k=pd['k'],g=u,a=math.atan2(uy,ux),pri=pd.get('pri',3.3)) for u in pp_(g))
    for w in wl:
        if w['l'].intersects(z):
            r=w['l'].difference(z.buffer(.3));r=[u for u in getattr(r,'geoms',[r]) if u.length>.6];w['l']=r[0] if r else LineString([(1,1),(2,1)]);LN.extend(dict(w,l=u) for u in r[1:])
    Zb=z.buffer(.6);PT[:]=[t for t in PT if not(t[0] in DROP and Zb.contains(Point(t[1:3])))];MADE.append(y);print('  way',c['n'],'long',round(L-4.5,1),(round(p.x),round(p.y)),'yard',(round(q.x),round(q.y)),'over others',round(oth.intersection(z).area),flush=True)
