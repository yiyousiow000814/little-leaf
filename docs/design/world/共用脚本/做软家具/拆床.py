# 把旧床拆成一件一件，认出哪件是褥子、被子、翻边、枕头。给 全部床.py 用；单独跑就印每款认到什么：python3 拆床.py 夹 [名…]
import sys,os,re;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'.'))
from 软的 import *
from 换垫 import im,hexs,cc,coo_matrix
def parts(path):
    O=[]
    for i,(V,F,N,U,t,sz,c) in enumerate(load(path)):
        A=im(t) if t is not None else None;cl=A is not None and min(A.std(0).max(),A.std(1).max())<.5;col=hexs(np.median(A.reshape(-1,3),0)/255) if A is not None else hexs([1.055*max(q,1e-4)**(1/2.4)-.055 for q in (c or [1,1,1])[:3]])
        st=A is not None and cl and A.reshape(-1,3).std(0).max()>20
        _,a,inv=np.unique(np.round(V,4),axis=0,return_index=True,return_inverse=True);G=inv.ravel()[F];k=cc(coo_matrix((np.ones(len(G)*2),(np.r_[G[:,0],G[:,1]],np.r_[G[:,1],G[:,2]])),(len(a),)*2))[1][G[:,0]]
        for q in np.unique(k):
            I=np.where(k==q)[0];L=[I]
            if len(I)>12 and len(I)%12==0 and all(len(np.unique(G[I[j:j+12]]))==8 for j in range(0,len(I),12)): L=[I[j:j+12] for j in range(0,len(I),12)]
            for I in L:
                P=V[F[I]].reshape(-1,3);u,g=np.unique(F[I],return_inverse=True);O.append(dict(i=i,V=V[u],F=g.reshape(-1,3),N=N[u],U=U[u],t=t,sz=sz,col=col,cloth=cl,strip=st,A=A,lo=P.min(0),hi=P.max(0),n=len(I),white=A is None and rgb(col).min()>.6,tex=A is not None))
    return O
def roles(C):
    "回 dict：褥[], 被[], 条[], 枕[], 别[]；每件多一个 d（三边）"
    R=dict(褥=[],被=[],条=[],枕=[],别=[]);al=np.vstack([c['V'] for c in C]);W=np.ptp(al[:,:2],axis=0);S=[]
    for c in C:
        c['d']=c['hi']-c['lo'];d=c['d'];soft=c['cloth'] or c['white'];big=max(d[0],d[1]);sm=min(d[0],d[1])
        if soft and c['n'] in(12,236) and d[2]<.30 and sm>.10 and big>.30 : S.append(c)
        elif soft and c['n']>60 and .05<d[2]<.28 and .18<sm<.60 and .28<big<.85 and big/sm<2.6: c['圆']=1;S.append(c)
        else: R['别'].append(c)
    return R,S
if __name__=='__main__':
    d,*N=sys.argv[1:]
    for n in N:
        R,S=roles(parts(f'{d}/{n}.glb'));print('##',n,'别',len(R['别']))
        for c in sorted(S,key=lambda c:c['lo'][2]): print('  ',c['n'],'布' if c['cloth'] else '白','条' if c['strip'] else '',c['col'],c['lo'].round(2).tolist(),c['hi'].round(2).tolist())
