# 灯河货港: its two tracks leave the branch line by proper points; names over the land they mean; 大沙丘 stands on real dunes (dunes.py)
_R9=W['rails'];_m9=next(r for r in _R9 if r.get('n')=='灯河货港支线')['l']
def _cur(P,n=4):
    d=list(P)
    for _ in range(n): d=[d[0]]+[z for a,b in zip(d,d[1:]) for z in((a[0]*.75+b[0]*.25,a[1]*.75+b[1]*.25),(a[0]*.25+b[0]*.75,a[1]*.25+b[1]*.75))]+[d[-1]]
    return d
_on=lambda x:min((_m9.interpolate(s) for s in np.arange(0,_m9.length,.5)),key=lambda p:abs(p.x-x)+(0 if p.y<12960 else 999))
import numpy as np
from shapely.ops import substring
for (x0,mid,xj) in((24214,[(24236,12888.6),(24256,12888.0),(24274,12888.6)],24302),(24215,[(24236,12894.2),(24258,12893.0),(24282,12894.4),(24304,12899.0)],24336)):
    r=min((q for q in _R9 if q.get('dep')=='灯河货港'),key=lambda q:q['l'].distance(Point(x0,mid[0][1]+3)));old=r['l'];keep=[c[:2] for c in old.coords if c[0]<x0];keep.sort(key=lambda c:c[0])
    j,j2=_on(xj),_on(xj+7);sl=(j2.y-j.y)/(j2.x-j.x);pre=(j.x-9,j.y-9*sl);new=LineString(keep[:-1]+_cur([keep[-1]]+mid+[pre,(j.x,j.y)]));r['l']=new;n=0
    for i,p in enumerate(PT):
        if p[0].startswith(('wagon','railcar','flatcar','tank','hopper','fw_')) and old.distance(Point(p[1],p[2]))<1.6 and new.distance(Point(p[1],p[2]))<9: s=new.project(Point(p[1],p[2]));a,b=new.interpolate(s-2),new.interpolate(s+2);an=math.atan2(b.y-a.y,b.x-a.x);an+=math.pi*round((p[3]-an)/math.pi);q=new.interpolate(s);PT[i]=(p[0],q.x,q.y,an,p[4]);n+=1
    print('goods track',round(old.length),'->',round(new.length),'wagons',n)
for l in W['labels']:
    if l['c']=='land':
        if l['t']=='大沙丘': l.update(x=14800,y=7600)
        if l['t']=='麦浪平原': l.update(x=5660,y=8390)
        if l['t']=='白桦林': l.update(x=5235,y=9115)
