# decks and jetties that stopped in the grass get a short path to the way beside them
import copy,math
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union,nearest_points
_a=open('/tmp/h/list271.py').read();exec(_a[_a.index('def _pp'):_a.index("def ease(")])
def link(at,to=None,via=(),w=2.2,cls=('path','trail','track')):
    D=min((a['g'] for a in AR if a['k']=='deck' and a['g'].area>12),key=lambda g:g.distance(Point(at)))
    R=min((r for r in RD if not r.get('gone') and r['c'] in cls+(('steps','lane','trail','alley','step','stair') if via else ()) and r['l'].length>3),key=lambda r:r['l'].distance(Point(to or at)))
    c=list(D.minimum_rotated_rectangle.exterior.coords) if D.area<200 else list(D.exterior.coords)
    e=min(((a,b) for a,b in zip(c,c[1:]) if math.dist(a,b)>1.6),key=lambda s:LineString(s).distance(Point(at))+.01*Point((s[0][0]+s[1][0])/2,(s[0][1]+s[1][1])/2).distance(Point(at)))
    s=LineString(e);m=s.interpolate(min(max(s.project(Point(at)),w/2),s.length-w/2)) if s.length>w else s.centroid
    q=R['l'].interpolate(R['l'].project(Point(to) if to else (Point(via[-1]) if via else m)))
    L=LineString([m.coords[0]]+list(via)+[q.coords[0]]);_u=L.coords[1];_d=math.dist(m.coords[0],_u);_p=(m.x-(_u[0]-m.x)/_d,m.y-(_u[1]-m.y)/_d);g=LineString([_p]+list(L.coords)).buffer(w/2,cap_style=2,join_style=1)
    i=min(range(len(S['f'])),key=lambda i:S['f'][i].distance(q)) 
    big=_big(R['w']/2 if R.get('w') else 1.5,R['l'],q)
    u=unary_union([g,big]);u=u.buffer(1.0).buffer(-1.0)
    u=u.difference(D)
    if S['f'][i].distance(q)<1: S['f'][i]=max(_pp(unary_union([S['f'][i],u.buffer(.02)])),key=lambda q:q.area)
    else: S['f'].append(max(_pp(u),key=lambda q:q.area))
    r={k:copy.copy(v) for k,v in R.items()};r['l']=L;r['c']='path';r['w']=w;r['n']=None
    for k in('br','tn','bt','ov','oa','un'): r[k]=[]
    RD.append(r);h=[b for b in BL if b['g'].distance(g)<.3];print('link',[round(v) for v in m.coords[0]],round(L.length,1),R['c'],R.get('n'),'house!' if h else '')
def _big(h,l,q): return l.intersection(q.buffer(4)).buffer(h)
link((26723.1,9982.6),w=3.8);link((3063,4096.8));link((6411.9,14843.9));link((7307,14851))
_k=Polygon([(26725.05,9982.75),(26725.05,9981),(26725.9,9978.4),(26727.5,9978.4),(26727.5,9983)])
S['f']=[max(_pp(g.difference(_k)),key=lambda q:q.area) if g.intersects(_k) else g for g in S['f']]
for r in RD:
    if not r.get('gone') and r['c']=='path' and Point(r['l'].coords[-1]).distance(Point(26725.1,9980.7))<.3: r['l']=LineString(list(r['l'].coords)[:-1]+[(26723.3,9980)]) if len(r['l'].coords)>2 else r['l'];print('trim')
    elif not r.get('gone') and r['c']=='path' and Point(r['l'].coords[0]).distance(Point(26725.1,9980.7))<.3: r['l']=LineString([(26723.3,9980)]+list(r['l'].coords)[1:]);print('trim')
link((15906.2,5999.0),(15913.7,6009.4),[(15913.6,6004)])
link((3300.7,10404.2),(3303.5,10412),[(3303.3,10405.9),(3303.4,10409.5)],w=2)
