# 盐田站: the platform no longer lies across the road at the level crossing; it runs on to the south. Trees, stones and a ticket booth off pavements and rails
import math
from shapely.geometry import Point,Polygon,LineString,box
from shapely.affinity import translate
from shapely.ops import unary_union,substring
from shapely.strtree import STRtree
_P=Point(8939,9995);t=.9432265629488888;ux,uy=math.cos(t),math.sin(t)
_n=[a for a in AR if a['k']=='platform' and a['g'].distance(_P)<25];_no=min(_n,key=lambda a:a['g'].centroid.y);_so=max(_n,key=lambda a:a['g'].centroid.y);assert _no is not _so
_old=_no['g'];AR[:]=[a for a in AR if a is not _no]
g=_so['g'];_so['g']=unary_union([g,translate(g,ux*8,uy*8),translate(g,ux*16,uy*16)]).buffer(.02);_road=next(r for r in RD if not r.get('gone') and r['c']=='rural' and abs(r['l'].length-461)<2)
_z=_road['l'].buffer(_road['w']/2+2.4,cap_style=2);_so['g']=_so['g'].difference(_z);_so['g']=max(getattr(_so['g'],'geoms',[_so['g']]),key=lambda q:q.area);print('platform',round(_so['g'].area),[round(v) for v in _so['g'].bounds])
_c=min((b for b in BL if b['k']=='canopy'),key=lambda b:b['g'].distance(Point(8935.4,9991.7)));d=46.5;q=_c['parts'][0];_c['parts']=[(q[0]+ux*d,q[1]+uy*d,*q[2:])];_c['g']=translate(_c['g'],ux*d,uy*d)
print('lines',[(l['k'],round(l['l'].length),[(round(x),round(y)) for x,y in l['l'].coords][:3]) for l in LN if l['l'].distance(_old)<1.5 or l['l'].distance(g)<1])
_mv=0
for l in LN:
    if l['k'] in('fence','platfence','rail','guard','lowfence','railing','handrail') and l['l'].distance(_old)<.6 and l['l'].length<60: l['l']=translate(l['l'],ux*47,uy*47);_mv+=1
for i,p in enumerate(PT):
    if p[0] in('lamp','lift','bench') and (Point(p[1:3]).distance(_old)<.5 or p[0]=='lift' and Point(p[1:3]).distance(_P)<3): PT[i]=(p[0],p[1]+ux*47,p[2]+uy*47,*p[3:]);_mv+=1
print('moved along',_mv)
# plants and stones on pavements, a tree on the rails
_WT=STRtree([g.buffer(-.35) for g in S['w']]);_RT=STRtree([r['l'] for r in W['rails']]);_k={'pine','bamboo_t','stone','hedge','tuft','reed','rocks','seesaw','blooms','orange_t'};_tr={'sakura','pine','redmaple','oak','tree','birch','orange_t','ginkgo'};n=len(PT)
PT[:]=[p for p in PT if not(p[0] in _k and len(_WT.query(Point(p[1:3]),predicate='intersects'))) and not(p[0] in _tr and len(_RT.query(Point(p[1:3]),predicate='dwithin',distance=2.6)) and p[0]=='sakura')];print('off the pavement',n-len(PT))
b=next(b for b in BL if b.get('use')=='门票小屋' and b['g'].distance(Point(24766,6904.5))<6);dy=-3.6;b['g']=translate(b['g'],0,dy);b['parts']=[(q[0],q[1]+dy,*q[2:]) for q in b['parts']]
if b.get('door'): b['door']=(b['door'][0],b['door'][1]+dy)
