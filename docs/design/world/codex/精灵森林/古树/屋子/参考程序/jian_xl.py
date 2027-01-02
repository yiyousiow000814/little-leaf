# 独立再查一次：只看写出来的数字，每根小梁压在几根大梁上（长的方向和高度都要碰到），穿不穿过气根
import json,sys,math
from shapely.geometry import LineString,Point,Polygon
n=bad=hit=0;hz=[]
L=[s for s in (lambda d:d.values() if isinstance(d,dict) else d)(json.load(open(sys.argv[1]))) if s['凹处']=='枝下面']
for s in L:
    T=s['外观']['托'];B=[(LineString([b['从'][:2],b['到'][:2]]),b['从'][2]+b['粗']) for b in T['大梁']];R=T['小梁粗'];ls=[]
    for (a,b),r in zip(T['小梁'],R):
        n+=1;l=LineString([a[:2],b[:2]]);ls.append(l);k=sum(l.crosses(q) and -.13<=t-(a[2]-r)<=.2 for q,t in B);bad+=k<2;hit+=any(l.distance(Point(g['下'][:2]))<g['粗']+r-.05 for g in T['气根'])
        if k<2:print(s.get('古树上',s.get('凹处编号')),a,b,r,k)
    assert len(R)==len(T['小梁'])
    F=Polygon(s['外观']['屋身'][0]['边']).union(Polygon(s['外观']['门前']['边']).buffer(0));x0,y0,x1,y1=F.bounds;m=max(min(q.distance(Point(x0+.2*i,y0+.2*j)) for q in ls) for i in range(int((x1-x0)/.2)+1) for j in range(int((y1-y0)/.2)+1) if F.contains(Point(x0+.2*i,y0+.2*j)));hz.append((round(m,2),s.get('古树上',s.get('凹处编号'))))
print(len(L),'间 小梁',n,'少于两根托',bad,'穿过气根',hit,'地板离小梁最远',sorted(hz)[-6:])
