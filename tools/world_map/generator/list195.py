# kerb lines that lie loose in a road or in a pavement, away from every edge, go
import json,shapely,numpy as np
from collections import Counter
_sg=[]
for u in S['w']+[v for q in S['m'].values() for v in q]+S['f']:
    for R_ in (u.exterior,*u.interiors) if u.geom_type=='Polygon' else ():
        c=list(R_.coords);_sg+=[LineString(c[i:i+13]) for i in range(0,len(c)-1,12)]
_b=STRtree(_sg);_z=[];_n=0
for k_ in('ed','pa','mo'):
    U=S[k_];cnt=[max(2,int(u.length/.5)+1) for u in U];P_=np.concatenate([shapely.line_interpolate_point(u,np.linspace(0,u.length,n)) for u,n in zip(U,cnt)]);ok=np.zeros(len(P_),bool);ok[_b.query(P_,predicate='dwithin',distance=.38)[0]]=True;s=0;o=[]
    for u,n in zip(U,cnt):
        m=ok[s:s+n];s+=n
        if m.all(): o.append(u);continue
        t=np.linspace(0,u.length,n);i=0;cut=[]
        while i<n:
            if not m[i]:
                j=i
                while j+1<n and not m[j+1]: j+=1
                if t[j]-t[i]>=.9 or (i==0 and j==n-1): cut.append((max(0,t[i]-.3),min(u.length,t[j]+.3)));p=u.interpolate((t[i]+t[j])/2);_z.append((k_,round(float(t[j]-t[i]),1),round(p.x),round(p.y)))
                i=j
            i+=1
        if not cut: o.append(u);continue
        a=0;_n+=1
        for x,y in cut+[(u.length,u.length)]:
            if x-a>.7: o.append(shapely.ops.substring(u,a,x))
            a=y
    S[k_][:]=o
_z.sort(key=lambda a:-a[1]);print('loose lines',_n,Counter(a[0] for a in _z),_z[:30]);json.dump([[a[2],a[3],11] for a in _z],open('/tmp/x/z195.json','w'))
