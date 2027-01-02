# python3 查破洞.py 夹 [名字…]   找模型面上的洞：连在一起的一片里有没封口的边圈。只印：名字、洞的大小(米)和中心；只报圈得进 1 平方厘米以上、又平的洞。不写名字就查整个夹
import sys,os,glob,collections,numpy as np,trimesh
def holes(path,least=1e-4):
    S=trimesh.load(path,process=False);out=[]
    for g in(S.dump() if hasattr(S,'dump') else[S]):
        if not hasattr(g,'faces'): continue
        u,inv=np.unique(g.vertices.round(5),axis=0,return_inverse=True);F=inv.reshape(-1)[g.faces];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
        C=collections.Counter();D={}
        for a,b in np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]).tolist(): C[(min(a,b),max(a,b))]+=1;D[(min(a,b),max(a,b))]=(a,b)
        N=collections.defaultdict(list)
        for k,c in C.items():
            if c==1: a,b=D[k];N[b].append(a)          # 反着走，新面才朝外
        used=set()
        for s0 in list(N):
            if s0 in used: continue
            L=[s0];used.add(s0);p=N[s0][0]
            while p in N and p not in used: L.append(p);used.add(p);p=N[p][0]
            if p!=s0 or len(L)<3: continue
            P=u[L];n=np.cross(P-P[0],np.roll(P,-1,0)-P[0]).sum(0)/2;ar=np.linalg.norm(n)
            if ar>least and np.abs((P-P.mean(0))@(n/ar)).max()<.004: out.append((g,P,n/ar,ar))
    return out
if __name__=='__main__':
    d,*N=sys.argv[1:];N=N or sorted(os.path.basename(p)[:-4] for p in glob.glob(d+'/*.glb'));k=0
    for n in N:
        H=holes(f'{d}/{n}.glb')
        if H: k+=1;print(n,' '.join(f'{h[3]:.3f}@{",".join("%.2f"%q for q in h[1].mean(0))}朝{"右左上下前后"[int(np.abs(h[2]).argmax())*2+(h[2][np.abs(h[2]).argmax()]<0)]}' for h in H[:6]),f'共{len(H)}' if len(H)>6 else '')
    print('查了',len(N),'有洞',k)
