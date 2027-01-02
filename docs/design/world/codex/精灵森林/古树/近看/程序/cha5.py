"""检查:树枝有没有挡路、插进屋子;叶簇有没有长在路中间"""
import json,numpy as np
from scipy.spatial import cKDTree
D=json.load(open('/mnt/project-files/story/精灵古树_树形/第十四次_定稿/位置.json'));P=[];W=[];I=[]
for i,y in enumerate(D['走法']):
    m=np.array(y['中线']);t=np.arange(0,m[-1,0]+.1,.25);P.append(np.stack([np.interp(t,m[:,0],m[:,k]) for k in(1,2,3)],1));W.append(np.full(len(t),y['宽']/2));I.append(np.full(len(t),i))
P=np.vstack(P);W=np.concatenate(W);I=np.concatenate(I);K=cKDTree(P[:,:2]);HS=[(np.array(h['地板中心']),max(h['宽'],h.get('最大深') or 0)*.5,h['高'],h['编号']) for h in D['屋'] if h['凹处']=='枝下面']
def walk(v,up=2.0,mar=0.):
    out=[]
    d,j=K.query(v[:,:2],k=6,distance_upper_bound=2.2);z=np.isfinite(d);j=np.where(z,j,0);dz=v[:,2:]-P[j][...,2];b=z&(d<W[j]*.75)&(dz>.15)&(dz<up);return b.any(1),np.where(b.any(1),I[j[np.arange(len(v)),b.argmax(1)]],-1)
import os
from rang import rang
import sys
for n in sys.argv[1:]:
    if not os.path.exists(f's_{n}.npz'):print('缺',n);continue
    Z=np.load(f's_{n}.npz');N=np.load(f'n_{n}.npz') if n[0]!='w' else None;V=np.vstack([Z[k][int(N[k][0]) if N is not None and k in N.files else 0:] for k in Z.files if k.startswith('0_') and k.endswith('ElderBough_v')]);V=rang(V);b,w=walk(V);h=[(H[3],int(((np.hypot(*(V[:,:2]-H[0][:2]).T)<H[1])&(V[:,2]>H[0][2]-.3)&(V[:,2]<H[0][2]+H[2]*.8)).sum())) for H in HS]
    KV=cKDTree(V);dr=[]
    for hh in D['屋']:
        if hh['凹处']!='枝下面':
            z=len(KV.query_ball_point(np.array(hh['门前的点'],float)[:3]+[0,0,1.2],hh['宽']*.4))
            if z:dr.append((hh['编号'],z))
    print(n,'洞口前面',dr)
    if '簇' not in Z.files:print('路里',walk(V)[0].sum(),dict(zip(*np.unique(walk(V)[1][walk(V)[0]],return_counts=True))));continue
    S=Z['簇'];b2,_=walk(S[:,:3]+S[:,3:6]*.9);print(n,'木头点',len(V),'在路里',b.sum(),dict(zip(*np.unique(w[b],return_counts=True))),'进屋子',[x for x in h if x[1]],'叶簇在走路高度内',b2.sum(),'/',len(S))
