# python3 查浮.py 旧夹 新夹 名字…   新款里没碰到任何东西、又不着地的零件（旧款里本来就有的不算），和脸对脸叠在一起会发黑闪的面。只印不合格的
import sys,bpy;from 远看 import comps,bvh,dist,sample
from 软的 import *
def float_(path,gap=.012):
    C,_=comps(path);lo=min(c['V'][:,2].min() for c in C);n=len(C);P=[]
    for c in C: c['lo'],c['hi']=c['V'].min(0),c['V'].max(0);c['S']=np.vstack([c['V'],sample(c['V'],c['F'],120)]);c['T']=bvh(c['V'],c['F'])
    g=list(range(n))
    def f(i):
        while g[i]!=i: g[i]=g[g[i]];i=g[i]
        return i
    for i in range(n):
        for j in range(i):
            a,b=C[i],C[j]
            if f(i)==f(j) or (a['lo']>b['hi']+gap).any() or (b['lo']>a['hi']+gap).any(): continue
            if dist(a['S'],b['T']).min()<gap or dist(b['S'],a['T']).min()<gap: g[f(i)]=f(j)
    ok={f(i) for i in range(n) if C[i]['lo'][2]<lo+.02}
    return [C[i] for i in range(n) if f(i) not in ok],C
def overlap(C):
    "两件不同料的平面贴在同一个位置（相差不到 .4 毫米、朝同一边）的面积"
    R=[]
    for c in C:
        V,F=c['V'],c['F'];a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);l=np.linalg.norm(a,axis=1);k=l>2e-4
        if k.any(): R.append((c,V[F[k]].mean(1),a[k]/l[k][:,None],l[k]/2))
    out=0
    for i,(c,m,n,w) in enumerate(R):
        for j,(d,_,_,_) in enumerate(R):
            if i==j or c['m']==d['m'] or (c['lo']>d['hi']+.001).any() or (d['lo']>c['hi']+.001).any(): continue
            for p,q,s in zip(m,n,w):
                h=d['T'].find_nearest(p.tolist(),.0004)
                if h[0] is not None and np.dot(h[1],q)>.999: out+=s
    return out
if __name__=='__main__':
    o,d,*N=sys.argv[1:];bad=0
    for n in N:
        A,C=float_(f'{d}/{n}.glb');B,D=float_(f'{o}/{n}.glb');r=''
        A=[c for c in A if not any(np.abs(c['lo']-b['lo']).max()<.02 and np.abs(c['hi']-b['hi']).max()<.02 for b in B)]
        if A: r+=' 悬空 %d 件 '%len(A)+' '.join('%s~%s'%(c['lo'].round(2).tolist(),c['hi'].round(2).tolist()) for c in A[:3])
        x=overlap(C)
        if x>.002 and x>overlap(D)*1.05+.001: r+=' 叠着的面 %.3f 平方米'%x
        if r: print(n+r,flush=True);bad+=1
    print('查了',len(N),'不合格',bad)
