# one boardwalk drawn evenly along its line; a wall that ended in a fork
import math,re
from shapely.geometry import LineString,Point,box
from shapely.ops import unary_union
b=box(6239,14845,6283.5,14870);j=next(i for i,g in enumerate(S['f']) if g.intersects(b) and g.area>2000)
r=next(t for t in RD if t['l'].distance(Point(6277.1,14863.2))<.2);k=LineString([(6233,14855.0),(6239,14856.35),(6245,14857.45),(6254,14858.95),(6263,14860.4),(6277.1,14863.2)]);z=unary_union([k,r['l'].intersection(box(6277,14850,6300,14900))]).buffer(.97,join_style=1).intersection(b)
u=unary_union([S['f'][j].difference(b),z]).buffer(.04).buffer(-.04);u=[q for q in getattr(u,'geoms',[u]) if q.area>.5];S['f'][j]=max(u,key=lambda q:q.area);S['f'].extend(q for q in u if q is not S['f'][j]);n=len(LN)
LN[:]=[l for l in LN if not((l['k']=='whitewall' and l['l'].distance(Point(26125.0,11998.4))<.3 and l['l'].length<6) or (l['k']=='hedge' and l['l'].distance(Point(26127.3,11999.0))<.2 and l['l'].length<1.5))]
print('boardwalk',len(u),'wall ends gone',n-len(LN))
# small bare holes inside a yard are closed
import shapely
from shapely.geometry import Polygon
_o=[b['g'] for b in BL]+[a['g'] for a in AR if .3<a['g'].area<150]+[g for g in S['f']+S['w'] if g.area<200];_oT=shapely.STRtree(_o);c=0
for a in AR:
    g=a['g']
    if not(a.get('yd') or a['k'] in('garden','court','jgarden','lawn','court_d','sandlot','snowlot','yard','asphalt','plaza')) or g.geom_type!='Polygon' or not g.interiors or g.area>6000: continue
    k=[]
    for q in g.interiors:
        h=Polygon(q);bare=h.area<14 and not any(_o[int(j)].intersection(h).area>.15*h.area for j in _oT.query(h,'intersects') if _o[int(j)] is not g)
        if bare: c+=1
        else: k.append(q)
    if len(k)<len(g.interiors): a['g']=Polygon(g.exterior,k)
print('bare holes closed',c)
# two yards with a pond close to the edge
for x,y in((9248,7765),):
    p=Point(x,y);js=[i for i,a in enumerate(AR) if a['k'] in('garden','court','jgarden','lawn') and a['g'].distance(p)<4 and a['g'].area>30];i=max(js,key=lambda i:AR[i]['g'].area);g=AR[i]['g'];g=Polygon(g.exterior)
    ob=[AR[j]['g'] for j in range(len(AR)) if j!=i and AR[j]['k'][:2]=='dv' and AR[j]['g'].distance(p)<12]+[b['g'].buffer(.02) for b in BL if b['g'].distance(p)<12]
    u=g.union(p.buffer(6).intersection(g.buffer(4,join_style=2).buffer(-4,join_style=2))).difference(unary_union(ob));u=max(getattr(u,'geoms',[u]),key=lambda q:q.area);AR[i]['g']=Polygon(u.exterior);print('yard',round(g.area),round(u.area))
n=len(LN);k=[];near=lambda l,x,y,d:l['l'].distance(Point(x,y))<d
WK3={'hedge','fence','lowwall','whitewall','wall','bamboo','picket'}
for l in LN:
    if l['k'] in WK3 and near(l,21205.6,7756.4,.9) and l['l'].length<8: continue
    if l['k']=='hedge' and near(l,9249.7,7767.3,1.2) and l['l'].length>8:
        c=[q[:2] for q in l['l'].coords];print('hedge',[(round(a,1),round(b,1)) for a,b in c])
        e=c if Point(c[-1]).distance(Point(9249.7,7767.3))<Point(c[0]).distance(Point(9249.7,7767.3)) else c[::-1]
        e=e[:-1];a,b=e[-2],e[-1];d=math.dist(a,b);t=((b[0]-a[0])/d,(b[1]-a[1])/d);l=dict(l,l=LineString(e[:-1]+[(b[0]+t[0]*10.2,b[1]+t[1]*10.2)]))
    k.append(l)
LN[:]=k;print('gone',n-len(k))
# four car parks get one floor more: people nearby had no bay
for m in W['marks']:
    if m.get('n') in('枫林中央站停车楼','枫林旧宫地下停车场','枫林中学地下停车场','年轮小学地下停车场') and m['t'] in('pug','pdeck'):
        f=m['cap']//m['lev'];m['lev']+=1;m['cap']+=f
        if m['t']=='pdeck':
            for b in BL:
                if b['g'].distance(Point(m['x'],m['y']))<1 and b.get('k')=='pdeck': b['h']=m['lev']-1;print('deck',b['h'])
        for q in W['labels']:
            if q.get('c')=='bay' and abs(q['x']-m['x'])<3 and abs(q['y']-m['y'])<3 and '位' in q['t']: print(q['t']);q['t']=re.sub(r'\d+ 位',f"{m['cap']} 位",q['t'])
        print(m['n'],m['lev'],m['cap'])
