# sizes: boat houses of 千层湾 as in reality (about 12 m deep, cut on the land side, the water gate stays); the corner shop 船见坡 8 from 206 to about 125 m2
import math
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
def _rp(p): c,s=math.cos(p[4]),math.sin(p[4]);return Polygon([(p[0]+c*a-s*b,p[1]+s*a+c*b) for a,b in((-p[2]/2,-p[3]/2),(p[2]/2,-p[3]/2),(p[2]/2,p[3]/2),(-p[2]/2,p[3]/2))])
_fy=[b for b in BL if b['k']=='funaya'];_rd=[r['l'] for r in RD if r['c'] in('street','lane','main','rural') and not r.get('gone') and any(r['l'].distance(b['g'])<60 for b in _fy)];_n=0;_ar=[]
for i,b in enumerate(_fy):
    p=b['parts'][0]
    if len(b['parts'])>1: print('parts',len(b['parts']));continue
    ax=(-math.sin(p[4]),math.cos(p[4]));d=p[3];w=p[2]
    if d<w: print('wide',w,d);continue
    e=[(p[0]+ax[0]*s*d/2,p[1]+ax[1]*s*d/2) for s in(1,-1)];r=[min(l.distance(Point(q)) for l in _rd) for q in e];s=1 if r[0]>r[1] else -1      # the end farther from the road is the water gate
    nd=min(d,11.4+(i*37%9)*.15);
    if d-nd<.4: continue
    q=(p[0]+ax[0]*s*(d-nd)/2,p[1]+ax[1]*s*(d-nd)/2,w,nd,*p[4:]);b['parts']=[q];b['g']=_rp(q);_n+=1;_ar.append(round(b['g'].area))
print('boat houses',_n,min(_ar),max(_ar))
b=min(BL,key=lambda b:b['g'].distance(Point(23720,13195)));old=b['g'];P1,P2=b['parts'];ax=(-math.sin(P1[4]),math.cos(P1[4]))
_cut=lambda p,nd:(p[0]-ax[0]*(p[3]-nd)/2,p[1]-ax[1]*(p[3]-nd)/2,p[2],nd,*p[4:])
b['parts']=[_cut(P1,11),_cut(P2,7.45)];b['g']=unary_union([_rp(q) for q in b['parts']]);b['g']=max(getattr(b['g'],'geoms',[b['g']]),key=lambda q:q.area);print('corner shop',round(old.area),round(b['g'].area),'door on wall',round(b['g'].distance(Point(b['door'])),2))
left=old.buffer(.1,join_style=2).difference(unary_union([q['g'].buffer(.02) for q in BL if q['g'].distance(old)<8]+[g for g in S['w'] if g.distance(old)<2]))
ys=[a for a in AR if a.get('yd') and a['g'].distance(old)<.6 and a['g'].area<900];y=max(ys,key=lambda a:a['g'].buffer(.5).intersection(left).area);u=y['g'].union(left.buffer(.05)).buffer(.3,join_style=2).buffer(-.3,join_style=2).difference(unary_union([a['g'] for a in AR if a is not y and a['g'].distance(old)<3 and a['g'].area<900]+[q['g'].buffer(.02) for q in BL if q['g'].distance(old)<12]+[g for g in S['w'] if g.distance(old)<2]));y['g']=max(getattr(u,'geoms',[u]),key=lambda q:q.area);print('yard',y['k'],round(y['g'].area))
_nb=b['g'];PT[:]=[t for t in PT if not(t[0] in('roofgear','roofsun','watertank','chimney','skylight','cat') and old.contains(Point(t[1:3])) and not _nb.contains(Point(t[1:3])))] if False else PT
