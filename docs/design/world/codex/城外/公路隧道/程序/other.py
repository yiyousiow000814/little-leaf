"""盖土范围里有没有高速、铁路：它们不在 道路高度.json 里。TUN=名字 python3 other.py"""
from lay import *
import shapely as sh
r=json.load(open('rail.json'))['铁路分段'];h=json.load(open('hw.json'));X=[]
C=np.array([(p if isinstance(p,list) else list(p.values()))[:2] for p in h['中线']],float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))];c=CubicSpline(d,C);s=np.arange(0,d[-1],5.);q=c(s);Z=np.array(h['每100米的路面高度'],float)
for g in h['分段']:
    k=(s>=g['从'])&(s<=g['到']);X.append(('高速',g['样子'],26,np.c_[q[k],np.interp(s[k],np.arange(len(Z))*100,Z)]))
for g in r:X.append((g['线'],g['类型'],8,np.array(g['线形'],float)))
c0=at(np.arange(0,LEN,2.))[0];T=sh.LineString(c0[:,:2])
for n,t,w,P in X:
    if len(P)<2:continue
    L=sh.LineString(P[:,:2]).buffer(w/2,cap_style=2);a=L.intersection(PATCH).area
    if a>1:
        k=sh.contains_xy(PATCH.buffer(5),P[:,0],P[:,1]);Q=P[k] if k.any() else P[:1];print(KEY,n,t,'重叠',round(a),'离洞身',round(L.distance(T),1),'它的高',Q[:,2].min().round(1),Q[:,2].max().round(1),'原地面',hm(Q[:,0],Q[:,1]).min().round(1),hm(Q[:,0],Q[:,1]).max().round(1),'第几米',sx(Q[:,0],Q[:,1])[0].round()[[0,-1]],'右',sx(Q[:,0],Q[:,1])[1].round()[[0,-1]])
