# four kerbs with a bump left from an old drive become even
import math,json,shapely
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import unary_union,substring,linemerge
_src=open('/tmp/h/list272.py').read();exec(_src[_src.index('def chord('):_src.index("chord((18570")])
_s2=open('/tmp/h/list271.py').read();exec(_s2[_s2.index('def _pp'):_s2.index("def ease(")])
_c0=chord
def kerb(pts,wd=1.5,R=2.6):
    # one smooth kerb through pts; its ends lie exactly on the kerb that stays
    M=unary_union([shapely.clip_by_rect(g,min(p[0] for p in pts)-15,min(p[1] for p in pts)-15,max(p[0] for p in pts)+15,max(p[1] for p in pts)+15).buffer(0) for v in S['m'].values() for g in v]).boundary
    s=lambda p:M.interpolate(M.project(Point(p))).coords[0]
    global LineString
    c=LineString(_chk([s(pts[0])]+list(pts[1:-1])+[s(pts[-1])]) if len(pts)>2 else [s(pts[0]),s(pts[-1])]);_L=LineString
    LineString=lambda q,_c=c:_c if q=='c' else _L(q)
    try: exec(_K,globals());globals()['_ch'](c,wd,R)
    finally: LineString=_L
_K=_src[_src.index('def chord('):_src.index("chord((18570")].replace('def chord(a,b,','def _ch(c,').replace('c=LineString([a,b]);','a=c.coords[0];')
kerb([(10974.4,10701.95),(10980.5,10703.9),(10986.3,10701.5)]);kerb([(1871.6,2849.2),(1877.6,2846.6)],1.4,2.4);kerb([(5188.6,1133.9),(5184.2,1141.8)],1.4,3.4)
# the path beside the brook meets the kerb square
_M=min((g for v in S['m'].values() for g in v),key=lambda g:g.distance(Point(11280,9900))).boundary;_s=lambda p:_M.interpolate(_M.project(Point(p))).coords[0];a,b=_s((11277.2,9904)),_s((11282.3,9903.3));d=LineString([a,b]).buffer(2.6,cap_style=2)
i=min(range(len(S['f'])),key=lambda i:S['f'][i].distance(Point(11280.5,9908)))
for k,v in S['m'].items():
    for j,g in enumerate(v):
        if g.intersects(d):
            lo=LineString([a,b]).buffer(-2.6,single_sided=True);hi=LineString([a,b]).buffer(2.6,single_sided=True);lo=max((lo,hi),key=lambda q:q.centroid.y);S['m'][k][j]=max(_pp(g.difference(lo)),key=lambda q:q.area)
S['f'][i]=max(_pp(unary_union([S['f'][i].difference(box(11270,9898,11290,9903.3)),Polygon([(11278.95,9903.8),(11281.65,9903.4),(11281.9,9906.4),(11279.27,9906.4)]).buffer(.02)])),key=lambda q:q.area)
for q in range(len(S['ed'])-1,-1,-1):
    if S['ed'][q].intersects(d): S['ed'][q:q+1]=_ls(S['ed'][q].difference(d),.15)
S['ed'].append(LineString([a,b]))
kerb([(16671.4,11036.6),(16672.4,11039.6),(16677.2,11042.3)],1.2,1.6)
kerb([(6536.5,1131.3),(6540.3,1132.4),(6544.5,1134.3)],1.0,1.4)
kerb([(21607,12766.7),(21611.5,12766.95)],1.0,1.3)
kerb([(9202.6,6605.7),(9205.6,6607.9),(9208.6,6610.4)],1.4,1.8);kerb([(9197,6616.9),(9200.6,6618.0),(9204,6619.7)],1.4,1.8)
kerb([(9006,7414.2),(9009.4,7412.4),(9012.2,7409.9)],1.4,1.8);kerb([(9010.5,7422.9),(9014,7422.1),(9018.5,7421.1)],1.4,1.8)
kerb([(9456.95,7612.5),(9457.05,7629)],2.4,2.9)
# a tooth in the grass beside a yard mouth
_t=Polygon([(3403.05,10984.5),(3401.45,10990.9),(3400.5,10990.9),(3400.5,10984.5)])
for k,v in S['m'].items():
    for j,g in enumerate(v):
        if g.intersects(_t): S['m'][k][j]=max(_pp(unary_union([g.difference(_t),Polygon([(3403.1,10984.5),(3401.45,10990.9),(3404,10990)])]).buffer(.01).buffer(-.01)),key=lambda q:q.area)
for q in range(len(S['ed'])-1,-1,-1):
    if S['ed'][q].intersects(box(3400.8,10984.5,3403.3,10990.9)): S['ed'][q:q+1]=_ls(S['ed'][q].difference(box(3400.8,10984.5,3403.3,10990.9)),.15)
S['ed'].append(LineString([(3403.05,10984.5),(3401.45,10990.9)]))
kerb([(27015.9,9358.6),(27016.6,9363.4),(27008,9367.1)],1.6,2.4)
for l in LN:
    if l['k']=='whitewall' and l['l'].distance(Point(27016.7,9363.2))<.3: l['l']=LineString([(27010.7,9356.3),(27013.3,9357.6),(27014.0,9359),(27014.1,9361),(27013.4,9362.5),(27012.2,9363.1)]);print('wall')
kerb([(11470.3,8447.6),(11473.3,8449.9),(11477.5,8452.8)],1.4,1.9);kerb([(11464.7,8451.5),(11466.1,8455.8),(11467.2,8460)],1.4,1.9)
kerb([(10144,10561.3),(10146.9,10566.6),(10144.6,10571.8)],1.4,1.6);kerb([(15640,8570.4),(15642.6,8570.7),(15645,8570)],1.2,1.2)
kerb([(9450.8,6985.2),(9452.5,6989),(9452.45,6997)],1.9,3.8)
_w=[j for j,g in enumerate(S['w']) if g.distance(Point(9451.2,6991))<9 and g.centroid.x<9453 and g.intersects(box(9448,6984,9453,6999))]
if len(_w)>1:
    u=max(_pp(unary_union([S['w'][j].buffer(.03) for j in _w]).buffer(-.03)),key=lambda q:q.area);S['w'][_w[0]]=u
    for j in sorted(_w[1:],reverse=True): del S['w'][j]
# the middle line of the corner follows the carriageway
_N=(10136.0,10576.5)
for r in RD:
    c=list(r['l'].coords)
    if r.get('n')=='葡萄园路' and math.dist(c[-1],(10155,10580))<1: r['l']=LineString(c[:-2]+[(10129.5,10577.6),_N]);print('line')
    if r.get('n')=='修道院街' and math.dist(c[-1],(10155,10580))<1: r['l']=LineString(c[:-2]+_chk([(10141.2,10560.7),(10144.6,10566.5),(10142.2,10572.6),_N]));print('line')
