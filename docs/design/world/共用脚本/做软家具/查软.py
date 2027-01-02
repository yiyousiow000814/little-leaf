# python3 查软.py 旧夹 新夹 目录.json 名字…    新款跟旧款比：占地、高、着地、坐高、两边扶手中间的宽、悬空的零件、互相插进去多深。只印不合格的和一行总数
import sys,json,bpy;from 软的 import *
from mathutils.bvhtree import BVHTree as B
from mathutils import Vector as Vc
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
old,new,cat,*names=sys.argv[1:];D={e['型号']:e for e in json.load(open(cat))};bad=0;OLD=[]
def merge(L):
    V=[];F=[];n=0;M=[]
    for i,(v,f,*_) in enumerate(L): V.append(v);F.append(f+n);n+=len(v);M+=[i]*len(f)
    V=np.concatenate(V);F=np.concatenate(F);_,a,inv=np.unique(np.round(V,4),axis=0,return_index=True,return_inverse=True);return V[a],inv.ravel()[F],np.array(M)
def hit(t,o,d,m=9):
    r=t.ray_cast(Vc(o),Vc(d),m);return r[0]
for n in names:
    E=[];e=D[n];Vo,Fo,_=merge(load(f'{old}/{n}.glb'));V,F,M=merge(load(f'{new}/{n}.glb'));lo,hi=V.min(0),V.max(0);ol,oh=Vo.min(0),Vo.max(0)
    if hi[0]>max(e['宽']/2,oh[0])+.012 or -lo[0]>max(e['宽']/2,-ol[0])+.012: E.append(f'宽 {hi[0]-lo[0]:.3f} > {e["宽"]}')
    if hi[1]>max(e['深']/2,oh[1])+.012 or -lo[1]>max(e['深']/2,-ol[1])+.012: E.append(f'前后 {lo[1]:.3f} {hi[1]:.3f} 出了 {e["深"]}')
    if hi[2]>max(e['高'],oh[2])+.012: E.append(f'高 {hi[2]:.3f} > {max(e["高"],oh[2]):.3f}')
    if lo[2]>.002 and lo[2]>ol[2]+.002 or lo[2]<min(0,ol[2])-.002: E.append(f'最低 {lo[2]:.3f}')
    k=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),)*2))[1][F[:,0]];K=[F[k==c] for c in np.unique(k)]
    t0,t1=B.FromPolygons(Vo.tolist(),Fo.tolist()),B.FromPolygons(V.tolist(),F.tolist());xs=(0,) if e['宽']<1.2 else(-.4,.4)
    for x in xs:
        a=hit(t0,(x,-.17,1.5),(0,0,-1));b=hit(t1,(x,-.17,1.5),(0,0,-1))
        if a and b and abs(a.z-b.z)>.035 and a.z<.75: E.append(f'坐高 旧 {a.z:.3f} 新 {b.z:.3f}')
    def span(t,z): h=[hit(t,(xs[-1 if d>0 else 0],-.12,z),(d,0,0)) for d in(-1,1)];return h[1].x-h[0].x if all(h) else None
    if a and b and a.z<.75: w,wo=span(t1,b.z+.08),span(t0,a.z+.08);w and wo and w<wo-.08 and E.append(f'坐的宽 旧 {wo:.2f} 新 {w:.2f}')
    def loose(V,F):
        k=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),)*2))[1][F[:,0]];K=[F[k==c] for c in np.unique(k)];TR=[B.FromPolygons(V.tolist(),f.tolist()) for f in K];BX=[(V[f].reshape(-1,3).min(0),V[f].reshape(-1,3).max(0)) for f in K];m=len(K);G=np.zeros((m,m))
        for i in range(m):
            for j in range(i+1,m):
                if (BX[i][0]>BX[j][1]+.006).any() or (BX[j][0]>BX[i][1]+.006).any(): continue
                if TR[i].overlap(TR[j]): G[i,j]=1;continue
                a,b=(i,j) if len(K[i])<len(K[j]) else (j,i)
                if min(TR[b].find_nearest(Vc(v))[3] for v in V[np.unique(K[a])])<.006 or min(TR[a].find_nearest(Vc(v))[3] for v in V[np.unique(K[b])][::2])<.006: G[i,j]=1
        c=cc(coo_matrix(G),False)[1];g={c[i] for i in range(m) if BX[i][0][2]<.003 or BX[i][1][2]>2.5};return K,TR,BX,G,[i for i in range(m) if c[i] not in g]
    K,TR,BX,G,LS=loose(V,F);m=len(K)
    if LS:
        _,_,bo,_,lo_=loose(Vo,Fo)
        for i in LS:
            if not any(np.abs(bo[j][0][:2]-BX[i][0][:2]).max()<.06 for j in lo_): E.append(f'悬空的零件 {len(K[i])} 面 {BX[i][0].round(2)} {BX[i][1].round(2)}')
            else: OLD.append(n)
    # 大件互插：架子和垫子接头的地方藏着几公分是正常的，超过 14 公分才印
    for i in range(m):
        if len(K[i])<100: continue
        for j in range(m):
            if i==j or len(K[j])<100 or not(G[min(i,j),max(i,j)]): continue
            q=0
            for v in V[np.unique(K[i])][::2]:
                if (v<BX[j][0]).any() or (v>BX[j][1]).any(): continue
                cnt=0;o=Vc(v)
                while cnt<9:
                    h=TR[j].ray_cast(o,Vc((.0131,.0172,1)))
                    if h[0] is None: break
                    cnt+=1;o=h[0]+Vc((0,0,1e-5))
                if cnt%2: q=max(q,TR[j].find_nearest(Vc(v))[3])
            if q>.14: E.append(f'插进去 {q*100:.0f} 公分：{len(K[i])} 面 {BX[i][0].round(2)}~{BX[i][1].round(2)} 在 {len(K[j])} 面 {BX[j][0].round(2)}~{BX[j][1].round(2)}')
    if E: bad+=1;print(n,*E,sep='\n   ')
print(len(names),'款，不合格',bad)
if OLD: print('旧款本来就有悬空的小件：',*sorted(set(OLD)))
