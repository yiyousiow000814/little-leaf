"""盖土的外边要正好接在原来的地面上（游戏里外面就是原来的地）。洞口往外那条边接高速全线，不算。TUN=名字 python3 edge.py"""
from lay import *
bad=0
for p,P in zip(PO+[None]*9,PATCH+FPATCH):
    q=sh.get_coordinates(sh.segmentize(P.exterior,1.));d=ground(q[:,0],q[:,1])-hm(q[:,0],q[:,1]);k=np.abs(d)>.12
    if p:u,t=p.loc(q[:,0],q[:,1]);k&=(t<EXT-1)&~((t>-60)&(np.abs(u)<1))
    k&=~np.any([sh.distance(z,sh.points(q))<.6 for z in PATCH+FPATCH if z is not P],0)
    if k.any():
        bad+=1;u,t=(p.loc(q[:,0],q[:,1]) if p else sx(q[:,0],q[:,1])[1::-1]);i=np.flatnonzero(k);print('不合格',KEY,p.nm if p else '补土','外边没接上',len(i),'最多',round(float(np.abs(d[k]).max()),2),[(round(float(u[j])),round(float(t[j])),round(float(d[j]),1)) for j in i[::max(1,len(i)//6)]])
print(KEY,'外边检查完，不合格',bad)
