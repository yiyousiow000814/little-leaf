import math,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring
_a=open('/tmp/h/list274.py').read();exec(_a[_a.index('_src=open'):_a.index("kerb([(10974.4")])
_a=open('/tmp/h/list275.py').read();exec(_a[_a.index('def lend('):_a.index("lend((3279.3")])
_BU=lambda q,R:unary_union([b['g'].buffer(.1) for b in BL if b['g'].distance(q)<R]+[g for v in S['m'].values() for g in v if g.distance(q)<R])
def pav(q,near):
    # new paving joined to the pavements it touches
    q=q.difference(_BU(q,2));js=[j for j,g in enumerate(S['w']) if g.distance(q)<.15 and g.distance(Point(near))<12]
    u=max(_pp(unary_union([S['w'][j].buffer(.06) for j in js]+[q.buffer(.06)]).buffer(-.06)),key=lambda q:q.area);S['w'][js[0]]=u
    for j in sorted(js[1:],reverse=True): del S['w'][j]
# 老林路二巷: paved round its end, two scraps of fence go
_z=box(3275.5,7543.5,3281.5,7550.5)
S['w']=[g for g in S['w'] if not(g.area<40 and g.within(box(3274,7542,3283,7552)))]
pav(Polygon([(3279.2,7544.5),(3281.0,7545.3),(3279.2,7549.6),(3276.0,7549.8),(3277.4,7548.1)]).buffer(.5).buffer(-.5),(3278,7546))
for l in LN:
    if l['k']=='fence' and l['l'].within(_z.buffer(.6)): l['k']='gone_';print('fence out')
LN[:]=[l for l in LN if l['k']!='gone_']
# 贩卖机巷五巷: square end
lend((25557.8,10266.1),(25562.2,10266.1),(25560,10272),D=2.5,F=1.5)
for i,a in enumerate(AR):
    if a['k']=='court' and a['g'].distance(Point(25566,10262))<.1: a['g']=max(_pp(unary_union([a['g'].buffer(.05),box(25557.9,10264.45,25562.4,10266.15)]).buffer(-.05)),key=lambda q:q.area);print('court');break
# 锦街市场: one easy line instead of a kink
kerb([(24672.5,6669.1),(24678.5,6669.2),(24684.8,6668.4)],1.9,2.6);kerb([(24672.5,6674.6),(24678.5,6674.7),(24684,6673.5)],1.2,1.9)
for r in RD:
    if r.get('n')=='锦街市场':
        c=list(r['l'].coords);n=[(24678.6,6671.8) if q[0]>24676 and q[0]<24679.5 and 6671<q[1]<6675 else q for q in c];n=[q for q in n if not(24680<q[0]<24683 and 6671<q[1]<6674)]
        if n!=c: r['l']=LineString(n);print('line')
for i,p in enumerate(PT):
    if 24676<p[1]<24681.5 and 6667.2<p[2]<6668.6 and p[0]=='woodpost': PT[i]=(p[0],p[1],6666.75)+tuple(p[3:])
for l in LN:
    if l['k']=='whitewall' and l['l'].within(box(24676,6666.8,24681,6668.6)): l['l']=shapely.affinity.translate(l['l'],0,-.85);print('wall')
# brook under the main road: pavement and parapet run straight over it
pav(Polygon([(13495.1,7746.7),(13499.0,7747.2),(13499.3,7752.9),(13500.2,7754.7)]).buffer(.05),(13498,7748))
for q,g in enumerate(S['pa']):
    if g.distance(Point(13499,7750))<.5 and g.length<20: S['pa'][q]=LineString([(13493.9,7745.2),(13500.2,7754.7)]);print('parapet')
# a patchy gravel place under a meeting of paths goes
for a in AR:
    if a['k'].startswith('gravelc') and a['g'].distance(Point(9985,914))<1.5 and a['g'].area<60: a['k']='gone_';print('gravel',a['g'].area)
AR[:]=[a for a in AR if a['k']!='gone_']
# boat yard: the path ends at the yard, the doubled strip round its corner goes
_r=min((r for r in RD if r['c']=='path' and not r.get('gone')),key=lambda r:r['l'].distance(Point(3482.8,10413.0)))
_j=min(range(len(S['f'])),key=lambda j:S['f'][j].distance(Point(3486,10416)))
_yd=[a['g'] for a in AR if a['k']=='yard' and a['g'].distance(Point(3482,10413))<3][0]
_g=S['f'][_j].difference(Polygon([(3476,10404.5),(3480,10401.5),(3492,10401.5),(3492,10424.4),(3474,10424.4)]))
_n=unary_union([_g,_r['l'].intersection(box(3470,10395,3490,10420)).buffer(1.5,cap_style=2,join_style=1).difference(_yd)]).buffer(.05).buffer(-.05)
_q=_pp(_n,1);print('path',[round(q.area) for q in _q]);S['f'][_j]=_q[0];S['f'].extend(_q[1:])
# 风沙驿: rough side of the footpath made even
_j=min(range(len(S['f'])),key=lambda j:S['f'][j].distance(Point(12208,6802)))
_z=Polygon([(12196,6789),(12206,6789),(12217.5,6803.2),(12217.3,6807.8),(12200,6808),(12196,6800)])
_rs=[r['l'].intersection(_z.buffer(1)) for r in RD if not r.get('gone') and r['c'] in('path','trail') and r['l'].distance(Point(12208,6801.5))<3]
S['f'][_j]=max(_pp(unary_union([S['f'][_j].difference(_z)]+[l.buffer(1.75) for l in _rs]).buffer(1.2).buffer(-1.8).buffer(.6)),key=lambda q:q.area);print('fs',len(_rs))
