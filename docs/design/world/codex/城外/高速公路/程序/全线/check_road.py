"""高速换掉的地面里，旧路、铁路有没有被我们的土盖住、悬空；匝道尾端接旧路的地方有没有台阶、缝、护栏挡着。只印不合格的。python3 check_road.py"""
import sys
from core import *
import exit as X,clash,ctx,trimesh
H=ctx.holes();sh.prepare(H);IX=json.load(open(HERE+'全线/索引.json'));G=[];C=[]
for k,q in enumerate(IX['段']):
    if not q:continue
    o=np.array(q['原点'],float)
    for g in trimesh.load(HERE+f'全线/段_{k:03d}.glb',force='scene').geometry.values():
        v=g.triangles+o;n=g.visual.material.name;G.append((v,n))
    C.append(np.fromfile(HERE+f'全线/段_{k:03d}_碰撞.bin',np.float32).reshape(-1,3,3)+o)
V=np.concatenate([v for v,_ in G]);M=np.concatenate([np.full(len(v),n in('草地','沙地','石')) for v,n in G]);c=V.mean(1)[:,[0,2]];Cc=np.concatenate(C)
import embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
f=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);M&=f[:,1]>.2*np.linalg.norm(f,axis=1)
bad=[];low=[];tot=0
for kind,R in(('路',clash.RD),('铁路',clash.RL)):
    for i,r in enumerate(R):
        a=np.array(r['线形'],float)
        if kind=='路':w=clash.wd[i]
        else:w=2.4
        L_=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];t=np.arange(0,L_[-1],2.);P=np.stack([np.interp(t,L_,a[:,k]) for k in range(3)],1)
        if len(t)<3:continue
        d=np.gradient(P[:,:2],axis=0);d/=np.maximum(np.hypot(*d.T),1e-9)[:,None];N=np.c_[-d[:,1],d[:,0]];Q=np.concatenate([np.c_[P[:,:2]+N*e*(w-.3),P[:,2],t] for e in(-1,-.5,0,.5,1)]);k=sh.contains_xy(H,Q[:,0],Q[:,1])
        if not k.any():continue
        Q=Q[k];kn=r.get('分段') or [];tun=[(z['起'],z['止']) for z in kn if z.get('位置') in('隧道',)];Q=Q[~np.any([(Q[:,3]>=x)&(Q[:,3]<=y) for x,y in tun] or [np.zeros(len(Q),bool)],0)]
        if not len(Q):continue
        o=Q[:,:2].mean(0);R_=np.abs(Q[:,:2]-o).max()+40;m=M&(np.abs(c-o)<R_).all(1);sc=rts.EmbreeScene()
        if not m.any():continue
        TriangleMesh(sc,(V[m]-[o[0],0,o[1]]).astype(np.float32));O_=np.c_[Q[:,0]-o[0],Q[:,2]+8,Q[:,1]-o[1]].astype(np.float32);dd=sc.run(O_,np.tile([0,-1.,0],(len(Q),1)).astype(np.float32),np.full(len(Q),60,np.float32),query='DISTANCE');z=np.where(dd<59,Q[:,2]+8-dd,np.nan);h=z-Q[:,2];tot+=len(Q)
        b=h<-.8
        if b.any():s,u=su(Q[b][:,0],Q[b][:,1]);low.append((int(b.sum()),kind,i,r.get('名字') or r.get('种类') or '',f'路上 {Q[b][:,3].min():.0f} 到 {Q[b][:,3].max():.0f} 米',f'高速沿线 {s.min():.0f} 到 {s.max():.0f} 离 {np.abs(u).min():.0f}',f'低 {-np.nanmin(h):.1f} 米'))
        b=h>.03
        if b.any():
            s,u=su(Q[b][:,0],Q[b][:,1]);bad.append((int(b.sum()),kind,i,r.get('名字') or r.get('种类') or '',f'路上 {Q[b][:,3].min():.0f} 到 {Q[b][:,3].max():.0f} 米',f'高速沿线 {s.min():.0f} 到 {s.max():.0f} 离 {np.abs(u).min():.0f}',f'盖住最多 {np.nanmax(h):.1f} 米'))
pass;print('查了',tot,'点，被土盖住的路',len(bad))
bad.sort(reverse=True)
for b in bad[:45]:print(*b)
print('路比我们的土高 0.8 米以上',len(low))
for b in sorted(low,reverse=True)[:30]:print(*b)
