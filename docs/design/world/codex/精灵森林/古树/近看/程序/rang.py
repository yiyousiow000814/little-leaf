"""树皮让开:洞口旁边沉到木头里,路上的高出 2.1 米或沉到踏面下面。三种精细程度用同一个算法,所以不会错开"""
import json,numpy as np
from scipy.spatial import cKDTree
D=json.load(open('/mnt/project-files/story/精灵古树_树形/第十四次_定稿/位置.json'));P=[];W=[]
for y in D['走法']:
    m=np.array(y['中线']);t=np.arange(0,m[-1,0]+.1,.25);P.append(np.stack([np.interp(t,m[:,0],m[:,k]) for k in(1,2,3)],1));W.append(np.full(len(t),y['宽']/2))
P=np.vstack(P);W=np.concatenate(W);K=cKDTree(P)
DR=[(np.array(q,float)[:3]+[0,0,h['高']*.5],max(h['宽'],h['高'])*.5) for h in D['屋'] if h['凹处']!='枝下面' for q in(h['地板中心'],h['门前的点'])]
AX=[np.load(f's_{n}.npz') for n in('wB','wG')];Pc,Rc,T=(np.concatenate([a[k] for a in AX]) for k in('Pc','Rc','T'));KP=cKDTree(Pc)
def rang(v):
    v=v.astype(float).copy();KV=cKDTree(v) if len(v) else None;lo,hi=v.min(0)-20,v.max(0)+20
    for q,h in DR:
        if (q<lo).any() or (q>hi).any():continue
        z=np.array(KV.query_ball_point(q,h+5.5),int);dd=np.linalg.norm(v-q,axis=1) if len(z) else 0
        if not len(z):continue
        w=np.clip((h+5.5-dd[z])/4.5,0,1);w=w*w*(3-2*w);jq=KP.query(q)[1];rq=np.linalg.norm(np.cross(q-Pc[jq],T[jq]));j=KP.query(v[z])[1];r=v[z]-Pc[j];r-=T[j]*(r*T[j]).sum(1)[:,None];ra=np.linalg.norm(r,axis=1);ok=ra<Rc[j]*1.45
        v[z]-=(r/np.maximum(ra,1e-6)[:,None]*(np.maximum(ra-np.clip(rq-h-1.,Rc[j]*.5,Rc[j]*.84),0)*w*ok)[:,None])
    c=np.flatnonzero(np.isfinite(K.query(v+[0,0,-1.],distance_upper_bound=2.9)[0]))
    if not len(c):return v
    u=v[c];d,j=K.query(u+[0,0,-1.],k=12,distance_upper_bound=2.9);j2=np.where(np.isfinite(d),j,0);dz=u[:,None,2]-P[j2][...,2];h=np.hypot(u[:,None,0]-P[j2][...,0],u[:,None,1]-P[j2][...,1]);w=np.where(np.isfinite(d)&(dz>-.3)&(dz<2.15),np.clip((W[j2]*1.35+.15-h)/.45,0,1),0);b=w.argmax(1);i=np.arange(len(u));w=w[i,b];dz=dz[i,b];to=np.where(dz>1.15,2.15,-.32);v[c,2]+=np.where(w>0,(to-dz)*w,0);return v
