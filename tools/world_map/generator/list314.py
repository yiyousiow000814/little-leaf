import math
from shapely.geometry import Point,LineString
from shapely.strtree import STRtree
# 314: small things from the checker's list: 1454 (stones across a junction), 1447 (two tanks on each other)
S['fl'][:]=[l for l in S['fl'] if not l.interpolate(.5,normalized=True).distance(Point(10120.9,10444.6))<2]
for i,p in enumerate(PT):
    if p[0]=='arrow' and math.hypot(p[1]-10121.4,p[2]-10447.2)<.3: PT[i]=(p[0],10125.6,10446.8,*p[3:])
    elif p[0]=='watertank' and math.hypot(p[1]-14219,p[2]-3178)<.3: PT[i]=(p[0],14216.6,3180.6,*p[3:])
# yard fences drawn by 313 that still lie on pavement, road, beds, water or a lane are cut there; ends that stick out over another fence are taken off
import shapely as _s4
_FK4={'fence','hedge','lowwall','whitewall','mudwall'}
_iy4=[k for k,l in enumerate(LN) if l['k'] in _FK4]
_no4=[(g,-.12) for v in S['m'].values() for g in v]+[(g,-.12) for g in S['w']]+[(a['g'],-.15) for a in AR if a['k'] in('water','paddyw','vegbed','flower','veg','paddy','wheat','farm')]+[(r['l'].buffer(1.2 if r['c']=='lane' else .7),0) for r in RD if not r.get('gone') and r['c'] in('path','lane','alley')]
_no4+=[(a['g'],-.45) for a in AR if a['k'][:2]=='dv']
from shapely.affinity import rotate as _r4
from shapely.geometry import box as _b4
_no4+=[(_r4(_b4(p[1]-1.6*p[4],p[2]-.8,p[1]+1.6*p[4],p[2]+.8),p[3],origin=(p[1],p[2]),use_radians=True),0) for p in PT if p[0][:5]=='cgate']
_nT=STRtree([g for g,_ in _no4])
_out4=set();_new4=[];_c4=__import__('collections').Counter()
_isl=__import__('shapely.geometry',fromlist=['box']).box(5480,15700,6170,16300)
_old4=_OLD313
for k in _iy4:
    q=LN[k]['l']
    if q.wkb in _old4 or q.intersects(_isl): continue
    z=q
    for j in _nT.query(q,predicate='intersects'):
        g,b=_no4[int(j)];g=g.buffer(b) if b else g
        if z.intersection(g).length>.2: z=z.difference(g.buffer(.1))
    if z is not q:
        _out4.add(k);_c4['cut']+=1
        _new4+=[{**LN[k],'l':p} for p in getattr(z,'geoms',[z]) if p.geom_type=='LineString' and p.length>.6]
LN[:]=[l for k,l in enumerate(LN) if k not in _out4]+_new4
_iy4=[k for k,l in enumerate(LN) if l['k'] in _FK4];_f4=[LN[k]['l'] for k in _iy4];_fT=STRtree(_f4)
for n,k in enumerate(_iy4):
    q=_f4[n]
    if q.wkb in _old4 or q.intersects(_isl): continue
    for j in _fT.query(q,predicate='crosses'):
        o=_f4[int(j)]
        for a,b,ka in((LN[k]['l'],o,k),(LN[_iy4[int(j)]]['l'],LN[k]['l'],_iy4[int(j)])):
            if not a.crosses(b): continue
            pcs=[p for p in _s4.get_parts(a.difference(b.buffer(.02))) if p.length>0];e=min(pcs[0].length,pcs[-1].length) if len(pcs)>1 else 9
            if len(pcs)>1 and e<2.5:
                pcs.pop(0 if pcs[0].length<=pcs[-1].length else -1);m=[(p.coords[0],p.coords[-1]) for p in pcs]
                if len(pcs)==1: LN[ka]={**LN[ka],'l':pcs[0]};_c4['end off']+=1
                break
        else: _c4['crossing left']+=1
print('314',dict(_c4))
# in the dry places a new yard is bare sandy ground like the old ones there, not lawn
import json as _j4
_dry={'沙漠绿洲','风沙驿','红岩村','盐湾','风草村','青榄村'};_h4=[r for r in _j4.load(open('/tmp/h/homes313.json'))];_hT4=STRtree([Point(r['x'],r['y']) for r in _h4]);_n4=0
for a in AR:
    if a['k'] in('garden','jgarden') and a['g'].wkb not in _OLDA313 and not a['g'].intersects(_isl):
        r=_h4[int(_hT4.nearest(a['g'].centroid))]
        if r['t'] in _dry and a['g'].distance(Point(r['x'],r['y']))<25: a['k']='court_d';_n4+=1
# a small gate opens onto free ground on both sides
_iy4=[k for k,l in enumerate(LN) if l['k'] in _FK4];_fT=STRtree([LN[k]['l'] for k in _iy4]);_cu={}
for p in PT:
    if p[0]!='bgate' or Point(p[1],p[2]).intersects(_isl): continue
    o=p[3]+math.pi/2;c,s=math.cos(o),math.sin(o)
    for sg in(1,-1):
        z=LineString([(p[1]+c*sg*.4,p[2]+s*sg*.4),(p[1]+c*sg*1.5,p[2]+s*sg*1.5)])
        for j in _fT.query(z,predicate='intersects'): _cu.setdefault(_iy4[int(j)],[]).append(z.buffer(.6,cap_style=2))
_add=[]
for k,zs in _cu.items():
    q=LN[k]['l']
    for z in zs: q=q.difference(z)
    _add+=[{**LN[k],'l':w} for w in getattr(q,'geoms',[q]) if w.geom_type=='LineString' and w.length>.6]
LN[:]=[l for k,l in enumerate(LN) if k not in _cu]+_add
print('314 dry yards',_n4,'fences open before a gate',len(_cu))
