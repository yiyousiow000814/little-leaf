# 绿洲停车场: the drivers' house makes room for the southern points; small things from the check of cand14
import numpy as np,math
from shapely.ops import unary_union
from shapely.affinity import translate as _tr3,rotate as _ro3
_h3=min((b for b in BL if b['k']=='house' and b['g'].distance(Point(13397,7486))<4),key=lambda b:b['g'].area);p=list(_h3['parts'][0]);a=p[4];print('house',p[:6])
_rl3=unary_union([r['l'] for r in W['rails'] if r['l'].distance(Point(13397,7486))<60])
_best=None
for w in(18,20,16):
    for s in np.arange(0,9,.5):
        for g in(1,-1):
            for ax in(0,1):
                c=(p[0]+math.cos(a+ax*math.pi/2)*s*g,p[1]+math.sin(a+ax*math.pi/2)*s*g);W_=[p[2],p[3]];W_[1 if p[3]>p[2] else 0]=w;q=_ro3(box(c[0]-W_[0]/2,c[1]-W_[1]/2,c[0]+W_[0]/2,c[1]+W_[1]/2),a,origin=c,use_radians=True)
                d=q.distance(_rl3);e=min(q.distance(r['l'])-r['w']/2 for r in RD if r['l'].distance(q)<40 and r['c']!='ghost')
                if d>4.4 and e>3.2 and (_best is None or s+(20-w)*2<_best[0]): _best=(s+(20-w)*2,c,W_,q,d,e)
if _best: _h3['parts']=[(_best[1][0],_best[1][1],_best[2][0],_best[2][1],a)+tuple(p[5:])];_h3['g']=_best[3];_h3.pop('dr',None);print('house moved',round(_best[0],1),'rail',round(_best[4],1),'road',round(_best[5],1))
else: print('NO ROOM FOR THE HOUSE')
_z3=_rl3.buffer(3.6)
for a_ in AR:
    if a_.get('g') is not None and a_['k'] in('garden','walk','court','parking') and a_['g'].intersects(_z3) and a_['g'].distance(Point(13380,7460))<90: g=a_['g'].difference(_z3).buffer(-.3).buffer(.3);print('cut',a_['k'],round(a_['g'].area),round(g.area));a_['g']=max(getattr(g,'geoms',[g]),key=lambda u:u.area) if not g.is_empty else Point(1,1).buffer(.1)
_n=[]
for l in LN:
    if l['l'].distance(Point(13380,7460))<90 and l['k'] in('mudwall','adobewall','fence') and l['l'].intersects(_z3): d=l['l'].difference(_z3);_n+=[{**l,'l':u} for u in getattr(d,'geoms',[d]) if u.geom_type=='LineString' and u.length>2]
    else: _n.append(l)
LN[:]=_n;_g3=_h3['g'].buffer(.6);PT[:]=[p for p in PT if not(abs(p[1]-13380)<120 and abs(p[2]-7460)<120 and (_g3.contains(Point(p[1],p[2])) and p[0] not in('bufstop',) or (_z3.contains(Point(p[1],p[2])) and p[0] not in('railcar','bufstop','xing','barrier'))))]
for t,x,y in(('oak',26342,9259),):
    n=len(PT);PT[:]=[p for p in PT if not(math.dist(p[1:3],(x,y))<5 and p[0] in('oak','birch','pine','tree','olive','maple','jpine','acacia','fir','bush','shrub'))];print('tree in the way',n-len(PT))
_wd=[g for g in S['f'] if g.distance(Point(6821,15087))<60]+[a['g'] for a in AR if a.get('g') is not None and a['k'] in('boardwalk','deck') and a['g'].distance(Point(6821,15087))<60]
n=len(PT);PT[:]=[p for p in PT if not(p[0]=='banana' and math.dist(p[1:3],(6821,15087))<60 and any(g.distance(Point(p[1:3]))<1.2 for g in _wd))];print('bananas',n-len(PT))
n=len(PT);PT[:]=[p for p in PT if not(p[0] in('redrock','rocks','rock') and math.dist(p[1:3],(13142,5960))<60)];print('red stones at 麦浪坡',n-len(PT))
