# 只画正面也不会看穿：从 60 个方向看，背面看得到的面再补一层背面（布不补，布本来就两面画）。python3 补背面.py 模型 存到 [档…]
import sys
from facing import *
def run2(f,out,lods):
  g=G(f)
  for lod in lods:
    L=[(i,t,k,q) for l,i,nm,t in g.nodes() if l==lod for k,q in enumerate(g.M[g.j['nodes'][i]['mesh']])]
    if not L:continue
    Ps=[q['POSITION'][0][g.T(q)].astype(float)+t for i,t,k,q in L];F,B=tally(np.concatenate(Ps));o=0;c=0
    for (i,t,k,q),p in zip(L,Ps):
      n=len(p);m=(B[o:o+n]>0) if '货轮' in f else (B[o:o+n]>6)&(B[o:o+n]>.04*F[o:o+n]);o+=n
      pr=g.j['meshes'][g.j['nodes'][i]['mesh']]['primitives'];hull='湖尾村' in f and g.j['nodes'][i]['name']=='船身' and (k==0 or g.j['materials'][pr[k]['material']]['name']=='paint')
      if hull:z=comps(p);A=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2;m|=(np.bincount(z,A)[z]>1.)&(p[:,:,0].min(1)>-1.9)   # 船壳整个补一层里面：舱底和内板之间有细缝
      if g.j['materials'][g.j['meshes'][g.j['nodes'][i]['mesh']]['primitives'][k]['material']]['name'] in('cloth','glass','light') or not m.any():continue
      T=g.T(q);ix=T[m][:,::-1].ravel();n0=len(q['POSITION'][0]);c+=int(m.sum())
      # 面本来就反了的（法线跟绕向相反）：新的那一层用原来的法线
      for a,(r,inf) in list(q.items()):
        if a=='I':continue
        e=r[ix].copy()
        if a=='NORMAL':
          P=p[m][:,::-1].reshape(-1,3,3);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);s=np.einsum('ijk,ik->ij',e.reshape(-1,3,3),N).sum(1)<0;e=e.reshape(-1,3,3);e[s]*=-1;e=e.reshape(-1,3)
        if a=='POSITION':P=e.astype(float).reshape(-1,3,3);N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;e=(P+N[:,None]*.0015).reshape(-1,3).astype(r.dtype)   # 离开 1.5 毫米，两面都画时也不闪
        if a=='NORMAL':e=e.astype(r.dtype)
        q[a]=(np.r_[r,e],inf)
      g.setT(q,np.r_[T,np.arange(n0,n0+len(ix)).reshape(-1,3)])
    F,B=tally(np.concatenate([q['POSITION'][0][g.T(q)].astype(float)+t for i,t,k,q in L]));print(f.split('/')[-1],lod,'补',c,'现在共',len(F))
  g.tidy();g.save(out)
def near_net(f,out):   # 湖尾村：中档的网有些网眼被填满，改用近档的网
  g=G(f);N={(l,nm):i for l,i,nm,t in g.nodes()};A,B=(g.j['nodes'][N[l,'抄网']]['mesh'] for l in('近','中'));mat=lambda m,k:g.j['materials'][g.j['meshes'][m]['primitives'][k]['material']]['name']
  a=[k for k in range(len(g.M[A])) if mat(A,k)=='cloth'][0];b=[k for k in range(len(g.M[B])) if mat(B,k)=='cloth'][0];g.M[B][b]={k:(r.copy(),dict(i)) for k,(r,i) in g.M[A][a].items()};g.j['meshes'][B]['primitives'][b]['attributes']=dict(g.j['meshes'][A]['primitives'][a]['attributes']);g.tidy();g.save(out)
def ends(f,out):   # 湖尾村：甲板下面，两边的内板和舱底没有接到尾板、船头板，看得到天空。补上，两面都有
  g=G(f);m=lambda v:[v[0],v[1],-v[2]]
  for l,i,nm,t in g.nodes():
    if nm!='船身':continue
    u=g.j['nodes'][i]['mesh'];L=[q for k,q in enumerate(g.M[u]) if g.j['materials'][g.j['meshes'][u]['primitives'][k]['material']]['name']=='wood']
    for c,(a,b,d,e) in(([-2.409,.204,.458],([-2.29,.206,.46],[-2.43,.597,.55],[-2.55,.597,.55],[-2.414,.203,.46])),([2.373,.239,.345],([2.2,.168,.374],[2.40,.64,.468],[2.675,.69,.413],[2.505,.246,.338]))):
      q=min(L,key=lambda q:np.linalg.norm(q['POSITION'][0]+t-np.array(c),axis=1).min());P=q['POSITION'][0]+t;s=q['COLOR_0'][0][:,:3].sum(1) if 'COLOR_0' in q else np.ones(len(P));ref=np.where(np.abs(P[:,0]-c[0])<.5)[0];ref=ref[s[ref]>=np.median(s[ref])]   # 颜色照附近亮的那一半，不要照角落里的暗色
      V=[a,b,d,e,m(a),m(b),m(d),m(e)];F=[[0,1,2],[0,2,3],[4,5,6],[4,6,7],[0,3,7],[0,7,4]]+([[3,2,6],[3,6,7]] if c[0]>0 else []);g.add(q,V,F+[x[::-1] for x in F],ref,t)
  g.save(out)
if __name__=='__main__':
  f,o=sys.argv[1:3]
  if '网' in sys.argv:near_net(f,o);ends(o,o);f=o
  run2(f,o,[x for x in sys.argv[3:] if x!='网'] or ['近','中','远'])
