# 把旧件分成一块一块，列出每块离哪家多近（本家坐标 u 右、v 屋里、y 相对一楼地板）
import json,numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as CC
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
O=json.load(open('/tmp/n/left.json'));HB=[b for b in json.load(open('/tmp/mq/麦丘村.json')) if b['编号'] in (11063,11065,11057,11058,11060,11061,11062,11064,11067,13607,11059)]
AI={b['编号']:unary_union([Polygon(p).buffer(0) for p in json.load(open(f'/tmp/n/g9/mqyard/areas_{b["编号"]}.json'))['inner']]) for b in HB}
rows=[]
for k,L in O.items():
    T=np.array(L).reshape(-1,3,3);q=np.round(T.reshape(-1,3)/.01).astype('i8');_,iv=np.unique(q,axis=0,return_inverse=True);iv=iv.reshape(-1,3);n=iv.max()+1
    _,lb=CC(coo_matrix((np.ones(len(iv)*2),(np.r_[iv[:,0],iv[:,1]],np.r_[iv[:,1],iv[:,2]])),shape=(n,n)),False);c=lb[iv[:,0]]
    for g in np.unique(c):
        P=T[c==g].reshape(-1,3);m=P.mean(0);d,h=min((AI[b['编号']].distance(Point(m[0],m[2])),b['编号']) for b in HB)
        b=[x for x in HB if x['编号']==h][0]['位置'];o,r,i=map(np.array,(b['门面正中'],b['往右'],b['往屋里']));X=P[:,[0,2]]-o;u=X@r;v=X@i;y=P[:,1]-b['一楼地板海拔']
        rows.append((h,round(d,2),k,len(P)//3,*[round(float(f),2) for z in(u,v,y) for f in(z.min(),z.max())]))
json.dump(rows,open('/tmp/n/left_rows.json','w'))
from collections import Counter
for h in sorted({r[0] for r in rows}):
    R=[r for r in rows if r[0]==h];print('==',h,len(R),Counter(r[2].split('/')[-1] for r in R).most_common(12))
