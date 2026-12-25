# no island on the tracks of a tram: there the crossing goes over in one stretch
import math
from shapely.geometry import Point
from shapely.strtree import STRtree
_t9=STRtree([l['l'] for l in LN if l['k'] in('tram','tram1')]);Z=[p for p in PT if p[0][:3]=='zeb'];kl=set();nw=[];zt=STRtree([Point(p[1:3]) for p in Z]);n9=0;lone=0
for p in PT:
    if p[0]!='refuge': continue
    X=Point(p[1:3]);nr=[Z[int(i)] for i in zt.query(X,predicate='dwithin',distance=8)];a=p[3]+math.pi/2;f=[]
    for z in nr:
        dx,dy=z[1]-X.x,z[2]-X.y;o=dx*math.cos(a)+dy*math.sin(a);s=abs(-dx*math.sin(a)+dy*math.cos(a))
        if s<1.2 and abs(math.sin(z[3]-a))<.2: f.append((o,z))
    f.sort(key=lambda q:q[0]);A=[q for q in f if q[0]<0][-1:];B=[q for q in f if q[0]>0][:1]
    if not A or not B: lone+=1;continue
    if not len(_t9.query(X,predicate='dwithin',distance=4.6)): continue
    L=lambda z:int(z[0][3:])*z[4];u0=A[0][0]-L(A[0][1])/2;u1=B[0][0]+L(B[0][1])/2;T=u1-u0;m=max(4,min(16,round(T)));c=(u0+u1)/2
    nw.append((f'zeb{m}',X.x+math.cos(a)*c,X.y+math.sin(a)*c,A[0][1][3],T/m));kl|={id(p),id(A[0][1]),id(B[0][1])};n9+=1
PT[:]=[p for p in PT if id(p) not in kl]+nw;print('islands off the tram tracks',n9,'crossings with an odd angle kept',lone,'left',sum(p[0]=='refuge' for p in PT))
