"""洞身两边 25 米以内有没有别的路，跟隧道的路差多高"""
from lay import *
import shapely as sh
st=np.arange(0,LEN,2.);c,n,_=at(st);L=sh.LineString(c[:,:2])
for j,r in enumerate(ROADS):
    if j in(ROAD,cfg.Q.get('接')):continue
    z=np.array(r['线形'],float)
    if len(z)<2:continue
    g=sh.LineString(z[:,:2]);d=g.distance(L)-r['宽']/2
    if d<W+6:
        i=cKDTree(c[:,:2]).query(z[:,:2])[0].argmin();s,x,h=sx(z[i:i+1,0],z[i:i+1,1]);print(KEY,'路',j,r['种类'],r['宽'],'离中线',round(d,1),'在第',round(float(s[0])),'米 右',round(float(x[0]),1),'比洞里的路高',round(float(z[i,2]-h[0]),1),'是端点' if i in(0,len(z)-1) else '')
