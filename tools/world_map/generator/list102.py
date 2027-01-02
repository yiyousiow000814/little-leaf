# park paths of 长桥镇 stop before the railway; one joins the pavement of the street that goes under it
from shapely.geometry import box as _bx2
from shapely.ops import unary_union as _u2
def _near2(P,area): return min((a for a in AR if a['k']=='pkwalk' and a['g'].distance(Point(P))<3 and abs(a['g'].area-area)<14),key=lambda a:abs(a['g'].area-area))
def _keep2(a,z): g=a['g'].difference(z);a['g']=max(getattr(g,'geoms',[g]),key=lambda q:q.area);print('path',round(a['g'].area),[round(v) for v in a['g'].bounds])
_a=_near2((21554,7561),68);_keep2(_a,_bx2(21540,7540,21600,7566.4))
_b=_near2((21408,7530),117);_keep2(_b,_bx2(21395,7517,21420,7545))
_c=_near2((21409,7560),289);_keep2(_c,_bx2(21395,7550,21420.5,7567))
_u=min((a for a in AR if a['k']=='pkwalk' and a['g'].distance(Point(21552.5,7546))<2),key=lambda a:a['g'].distance(Point(21552.5,7546)))
_w=min(S['w'],key=lambda g:g.distance(Point(21567,7547)));_l=LineString([(21551.6,7547.5),(21570,7549.2)]).buffer(1.05,cap_style=2).difference(_w)
_l=max(getattr(_l,'geoms',[_l]),key=lambda q:q.area);_u['g']=_u2([_u['g'].difference(_bx2(21545,7548.6,21560,7562)),_l.buffer(.03)]);print(_u['g'].geom_type,round(_l.area))
if _u['g'].geom_type!='Polygon': _u['g']=max(_u['g'].geoms,key=lambda q:q.area)
_tr={'tree','round','palm','sakura','redmaple','pine','bush','bench','flowerbed','blooms','tuft'};_n=len(PT);PT[:]=[p for p in PT if not(p[0] in _tr and _l.buffer(.8).contains(Point(p[1:3])))];print(_n-len(PT))

# the walks between the towers of 云端城市 end at the tower walls, not on top of the domes
for l in LN:
    if l['k']=='bridge' and 13900<l['l'].coords[0][0]<14600 and l['l'].length>90:
        T_=[b['g'] for b in BL if b['k']=='tower' and b['g'].intersects(l['l'])];d=l['l'].difference(_u2([g.buffer(-.7) for g in T_]));l['l']=max(getattr(d,'geoms',[d]),key=lambda q:q.length);l['k']='skyb';print('sky walk',round(l['l'].length))
# a turning place on 椰影岛 with a stump of a path
for q_ in(Point(8635.3,15830.6),):
    for a in list(AR):
        if a['k']=='pkwalk' and a['g'].distance(q_)<3 and a['g'].area<30: AR.remove(a);print('stump',round(a['g'].area))
    c=[(i,g) for i,g in enumerate(S['f']) if g.distance(q_)<2.5];print('f',[(i,round(g.area),[round(v) for v in g.bounds]) for i,g in c]);print([(k,round(g.area)) for k,v in S['m'].items() for g in v if g.distance(q_)<2.5],[round(g.area) for g in S['w'] if g.distance(q_)<2.5],[(r['c'],r['n'],round(r['l'].length)) for r in RD if r['l'].distance(q_)<4])
# short stumps of paths that lead nowhere (looked at one by one)
for q_,L_ in(((22165,13054),12.3),((6051,10928),8.9),((24116,6318),8),((25136,11081),7),((21171,7736),7)):
    r=min((r for r in RD if r['c']=='path' and abs(r['l'].length-L_)<1),key=lambda r:r['l'].centroid.distance(Point(q_)));d=r['l'].centroid.distance(Point(q_));l=r['l']
    if d>2: print('not found',q_,d);continue
    z=l.buffer((r['w'] or 2)/2+.9);oth=_u2([o['l'].buffer((o['w'] or 2)/2) for o in RD if o is not r and o['c'] in('path','trail','track') and o['l'].distance(l)<4]+[Point(0,0)]);z=z.difference(oth)
    k=0
    for i,g in enumerate(S['f']):
        if g.intersects(z): g2=g.difference(z);S['f'][i]=max(getattr(g2,'geoms',[g2]),key=lambda q:q.area) if not g2.is_empty else Point(0,0).buffer(.01);k+=1
    S['f'][:]=[g for g in S['f'] if g.area>.5]
    from shapely.ops import substring as _ss2
    r['l']=_ss2(l,0,.4);r['w']=.3;r['n']='';r['br']=[];r['oa']=[];r['bt']=[];print('stump gone',q_,k)
