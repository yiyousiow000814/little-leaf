import numpy as np,json
from ramps import *
R=[]
for o in OUT:
    r=o['r'];
    if r['n']=='风口立交':continue
    L=o['L'];ns=o['ns'];fd=min(r.get('fd') or 44,44)
    # 匝道离开高速边的地方到开始并进旧路的地方
    a=L[ns]-6;b=L[-1]-fd*.6
    tail=[road(q,13) for q in o['p'][L>=b-1]];tail=[t for t in tail if t]
    zt=tail[0][2] if tail else None
    if zt is None:R.append((r['n'],o['i'],None));continue
    dz=float(cz(o['s'][ns]))-zt;free=b-a;g=abs(dz)/free;need=abs(dz)/.08*1.15          # 两头要弧一点
    R.append((r['n'],o['i'],'入' if r['i'] else '出',round(float(dz),1),round(float(free)),round(g*100,1),round(max(0,need-free))))
import collections;D=collections.defaultdict(list);[D[x[0]].append(x[1:]) for x in R]
for k,v in D.items():print(k,v)
print('能用',sum(1 for x in R if x[-1] is not None and x[-1]==0),'/',len(R))
