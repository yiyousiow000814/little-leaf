# 每块零件的面朝不朝外：从 60 个方向看，先看到的是正面还是背面。python3 facing.py 模型 [改好存到]
import sys
from paint3d import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def dirs(n=60):
  for k in range(n):y=1-2*(k+.5)/n;a=k*2.399963;yield np.array([np.sqrt(1-y*y)*np.cos(a),y,np.sqrt(1-y*y)*np.sin(a)])
def tally(P):   # 每个三角形：正面被看到几点、背面几点
  f=np.zeros(len(P));b=np.zeros(len(P));N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])
  for d in dirs():
    r=unit(np.cross(d,[0,1,0] if abs(d[1])<.95 else [1,0,0]));u=np.cross(r,d);a=P.reshape(-1,3);x0,y0=(a@r).min(),(a@u).min();k=900/max((a@r).max()-x0,(a@u).max()-y0);w,h=int(((a@r).max()-x0)*k)+2,int(((a@u).max()-y0)*k)+2
    ib=ras(np.stack([(P@r-x0)*k,(P@u-y0)*k,P@d],-1),w,h)[1];c=np.bincount(ib[ib>=0],minlength=len(P));s=N@d;f+=c*(s>0);b+=c*(s<0)
  return f,b
def comps(P):
  _,v=np.unique(P.reshape(-1,3).round(4),axis=0,return_inverse=True);v=v.ravel().reshape(-1,3);n=v.max()+1;g=coo_matrix((np.ones(len(v)*2),(np.r_[v[:,0],v[:,1]],np.r_[v[:,1],v[:,2]])),(n,n));return connected_components(g,directed=False)[1][v[:,0]]
def both(f,out):   # 薄薄一片、两面都看得到的：背面再补一层
  g=G(f)
  for lod in('近','中','远'):
    L=[(i,t,q) for l,i,nm,t in g.nodes() if l==lod for q in g.M[g.j['nodes'][i]['mesh']]];Ps=[q['POSITION'][0][g.T(q)].astype(float)+t for i,t,q in L];F,B=tally(np.concatenate(Ps));o=0;c=0
    for (i,t,q),p in zip(L,Ps):
      n=len(p);m=(B[o:o+n]>40)&(B[o:o+n]>.25*F[o:o+n]);o+=n
      if not m.any():continue
      T=g.T(q);ix=T[m][:,::-1].ravel();n0=len(q['POSITION'][0]);c+=m.sum()
      for a,(r,inf) in list(q.items()):
        if a!='I':q[a]=(np.r_[r,-r[ix] if a=='NORMAL' else r[ix]],inf)
      g.setT(q,np.r_[T,np.arange(n0,n0+len(ix)).reshape(-1,3)])
    print(lod,'补背面',c)
  g.tidy();g.save(out)
def run(f,out=None):
  g=G(f);rep=[]
  for lod in('近','中','远'):
    L=[(i,nm,t,k,q) for l,i,nm,t in g.nodes() if l==lod for k,q in enumerate(g.M[g.j['nodes'][i]['mesh']])]
    if not L:continue
    Ps=[q['POSITION'][0][g.T(q)].astype(float)+t for i,nm,t,k,q in L];P=np.concatenate(Ps);F,B=tally(P);o=0;tot=[F.sum(),B.sum()];fl=0
    for (i,nm,t,k,q),p in zip(L,Ps):
      n=len(p);ff,bb=F[o:o+n],B[o:o+n];o+=n;c=comps(p);T=g.T(q).copy();A=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)/2;mat=g.j['materials'][g.j['meshes'][g.j['nodes'][i]['mesh']]['primitives'][k]['material']]
      fb=np.bincount(c,bb);fs=np.bincount(c,ff);ar=np.bincount(c,A);bad=fb>fs*1.0
      for z in np.where(bad&(ar>.05))[0]:rep.append((lod,nm,k,mat['name'],'%.2f平方米'%ar[z],int(fs[z]),int(fb[z]),p[c==z].reshape(-1,3).min(0).round(2).tolist(),p[c==z].reshape(-1,3).max(0).round(2).tolist()))
      m=bad[c];fl+=m.sum()
      if out:
        T[m]=T[m][:,::-1];g.setT(q,T)
        # 法线跟着面走
        pp=p.copy();pp[m]=pp[m][:,::-1];N=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);VN=q['NORMAL'][0][T];s=np.einsum('ijk,ik->ij',VN,N);w=(s<0).sum(1)>=2
        # 共用的点有人要翻有人不要：拆开
        if w.any():
          idx=T[w].ravel();n0=len(q['POSITION'][0])
          for a,(r,inf) in list(q.items()):
            if a!='I':e=r[idx].copy();e=-e if a=='NORMAL' else e;q[a]=(np.r_[r,e],inf)
          T=T.copy();T[w]=np.arange(n0,n0+len(idx)).reshape(-1,3);g.setT(q,T)
    print(f.split('/')[-1],lod,'背面被看到 %.1f%%'%(100*tot[1]/sum(tot)),'翻',fl,'/',len(P))
  for r in rep[:14]:print('  ',*r)
  if out:g.tidy();g.save(out)
if __name__=='__main__':
  run(*sys.argv[1:])
  if len(sys.argv)>2:
    import slim;slim.run(sys.argv[2],sys.argv[2])   # 先减面，再补背面
    both(sys.argv[2],sys.argv[2]);run(sys.argv[2])
