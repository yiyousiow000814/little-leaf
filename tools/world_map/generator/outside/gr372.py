exec(open('/tmp/cw/q372.py').read().split("if __name__")[0])
from collections import defaultdict
from shapely.strtree import STRtree
bad=defaultdict(list)
for i,q in enumerate(R):
    P=np.array(q['线形'],float)
    if len(P)<2: continue
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]
    for t in np.arange(0,s[-1],3.):
        if any(g['位置']!='地面' and g['起']-6<t<g['止']+6 for g in q['分段']): continue
        x,y,z=(np.interp(t,s,P[:,k]) for k in(0,1,2));r,c=int(y//6),int(x//6)
        if math.hypot(c*6+3-x,r*6+3-y)<q['宽']/2+1 and abs(H[r,c]-z)>2.5: bad[i].append((round(x),round(y),round(z,1),round(H[r,c],1)))
L=sorted(bad.items(),key=lambda v:-len(v[1]));print(len(L),sum(len(v) for v in bad.values()))
for i,v in L[:40]: print(i,R[i].get('名字'),R[i]['种类'],len(v),max(v,key=lambda p:abs(p[2]-p[3])))
import json as J
g=J.load(open('/tmp/h/gamedata/高速.json'));print(g['每100米的路面高度'][-8:],[v for v in g['分段'] if v['到']>39300]);hw=W['hwy'];print(len(hw['z']),hw['l'].length,hw['seg'][-4:],[r for r in hw['ramps']][:0])
for s in range(39800,int(hw['l'].length)+1,40): p=hw['l'].interpolate(s);print(s,round(p.x),round(p.y),hz(p.x,p.y),end=' | ')
print(R[2543]['人行道宽'],R[2542]['人行道宽'])
