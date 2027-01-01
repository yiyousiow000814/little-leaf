# 设计图里的整片树林 -> Godot 测试场景：fo_wide.pkl -> gdc/photo/fw_*.bin 和 fw.json（先跑 DUMP2=1 CFG=c_森林车站 python3 town_s.py 森林小镇 月台 1 4）
# 远近四档：近 <22 米 2.2 万面，中 <72 米 4 千面，更远用几圈锯齿裙做的便宜松树（约 150 面）
import numpy as np,json,pickle,math
d=pickle.load(open('/tmp/t/fo_wide.pkl','rb'));lin=lambda h:np.array([((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(1,3,5))],'f4')
OUT='/tmp/t/gdc/photo/';ST={}
def save(n,v,no,c,a=None):a=np.ones(len(v)) if a is None else a;np.c_[v,no,c,a].astype('<f4').tofile(OUT+f'fw_{n}.bin');ST[n]=len(v)//3
CL={'tkc':'#8d6d5e','tkb':'#8a6a55','lfn0':'#5f9a62','lfn0d':'#3f7054','lfn0h':'#7fb56c','lfn1':'#6ba267','lfn1d':'#46775a','lfn1h':'#8fc074','lfn2':'#578f64','lfn2d':'#3a6852','lfn2h':'#74aa6b','lfg':LFG[0],'lfgd':LFG[1],'lfh':LFH[0],'lfhd':LFH[1]} if 0 else None
def setcl(**k):
    global CL;CL={'tkc':'#8d6d5e','tkb':'#8a6a55','lfn0':'#5f9a62','lfn0d':'#3f7054','lfn0h':'#7fb56c','lfn1':'#6ba267','lfn1d':'#46775a','lfn1h':'#8fc074','lfn2':'#578f64','lfn2d':'#3a6852','lfn2h':'#74aa6b'};CL.update(k)
setcl(lfg='#86b85a',lfgd='#5d8f4e',lfh='#9cc766',lfhd='#6a9a52')
def conv(q):
    v,n,li,mi,ls,lt,nm=q[:7];MW=q[7] if len(q)>7 else np.eye(4);T=[]
    for k in(4,3):
        s=ls[lt==k];m=mi[lt==k]
        for t in(((0,1,2),(0,2,3)) if k==4 else ((0,1,2),)):T.append((s[:,None]+np.array(t),m))
    ix=np.concatenate([a for a,_ in T]);m=np.concatenate([b for _,b in T]);ix=ix.ravel();P=v[li[ix]]@MW[:3,:3].T+MW[:3,3];N=n[ix];C=np.stack([lin(CL[x.split('.')[0]]) for x in nm])[np.repeat(m,3)];f=lambda w:np.stack([w[:,0],w[:,2],-w[:,1]],1);return f(P),f(N),C
for(k,s,l),L in d['TM'].items():
    if l==0:continue
    q=[conv(x) for x in L];save(f't{k}{s}{l}',*[np.concatenate([x[i] for x in q]) for i in range(3)])
def cheap(k,s):          # 便宜的远树
    R=np.random.RandomState(40+s);V=[];N=[];C=[];c0,c1,c2=[lin(CL[x]) for x in((f'lfn{s%3}d',f'lfn{s%3}',f'lfn{s%3}h') if k==0 else (('lfgd','lfg','lfg') if s%2 else ('lfhd','lfh','lfh')))]
    def tri(p,n,c):V.extend(p);N.extend(n);C.extend(c)
    if k==0:
        H=17.;n=11;Z=np.linspace(.27,.90,8)
        for j,z in enumerate(Z):
            q=(1-z)/.73;r=2.7*q**.82+.25;top=min(1.,z+.19);a0=R.uniform(0,6.28);ring=[]
            for i in range(2*n):a=a0+i*math.pi/n;rr=r*(R.uniform(.92,1.14) if i%2==0 else R.uniform(.60,.74));ring.append((np.array([math.cos(a)*rr,z*H-(.75*q if i%2==0 else .1),math.sin(a)*rr]),np.array([math.cos(a),.75,math.sin(a)]),c1*R.uniform(.9,1.12) if i%2==0 else c0))
            t=(np.array([0,top*H,0.]),np.array([0,1.,0]),c0*.9+c1*.1)
            for i in range(2*n):a,b=ring[i],ring[(i+1)%(2*n)];tri((t[0],b[0],a[0]),(a[1],b[1],a[1]),(t[2],b[2],a[2]))
        for i in range(5):a,b=i*1.2566,(i+1)*1.2566;p=lambda a,y,r:np.array([math.cos(a)*r,y,math.sin(a)*r]);tri((p(a,-.5,.33),p(b,-.5,.33),p(a,H*.4,.2)),[p(a,0,1)]*3,[lin(CL['tkc'])]*3);tri((p(b,-.5,.33),p(b,H*.4,.2),p(a,H*.4,.2)),[p(b,0,1)]*3,[lin(CL['tkc'])]*3)
    else:
        for i in range(6):
            a=i*1.2566;o=np.array([math.cos(a)*1.45*(i>0),4.2+(1.1 if i==0 else R.uniform(-.3,.6)),math.sin(a)*1.45*(i>0)]);r=1.5 if i else 1.7;G=[(math.acos(1-2*(u+.5)/5),p) for u in range(5) for p in range(7)]
            g=lambda u,p:(lambda n_:(o+n_*r*(1+.16*math.sin(5*p+3*u+s)),n_,c0*(.5-.5*n_[1])+c2*(.5+.5*n_[1])))(np.array([math.sin(u)*math.cos(p),math.cos(u),math.sin(u)*math.sin(p)]))
            U=np.linspace(0,math.pi,6)
            for a_ in range(5):
                for b_ in range(7):
                    q=[g(U[a_+x],(b_+y)*.8976) for x,y in((0,0),(0,1),(1,1),(1,0))]
                    for t in((0,1,2),(0,2,3)):tri(*[[q[i_][w] for i_ in t] for w in range(3)])
    save(f't{k}{s}3',np.array(V),np.array(N)/np.linalg.norm(N,axis=1)[:,None],np.array(C))
for s in range(6):cheap(0,s)
for s in range(3):cheap(1,s)
# 树：X 东、Y 南、Z 高 -> 站内坐标（高减 76.8）；离月台这条线多远决定用哪一档
T=[]
for k,s,x,y,z,sc,a,sz in d['trees']:
    D=math.hypot(x-min(max(x,-7),6),y-min(max(y,-50),62));l=1 if D<22 else 2 if D<72 else 3;T.append([k,s,l,round(x,2),round(z-76.8,2),round(y,2),round(sc,3),round(-a if 0 else a,2),round(sz,3)])
json.dump(T,open(OUT+'fw.json','w'));print({l:sum(t[2]==l for t in T) for l in(1,2,3)},'三角',sum(ST[f't{t[0]}{t[1]}{t[2]}'] for t in T)/1e6,'M',ST)
# 远处的山坡：6 米一格，近处那一块（fo_ground）挖掉
g=d['g'];W=d['W']-76.8;XX,YY=np.meshgrid(g,g);gy,gx=np.gradient(W,6.);Nn=np.stack([-gx,np.ones_like(W),-gy],-1);Nn/=np.linalg.norm(Nn,axis=-1,keepdims=True)
ns=np.sin(XX*.021+1.7*np.sin(YY*.013))*np.sin(YY*.019+1.3*np.sin(XX*.011));t=np.clip(ns*.5+.25,0,.7)[...,None];C=lin('#a4c272')*(1-t)+lin('#86ad60')*t;P=np.stack([XX,W-.05,YY],-1);V=[];n=len(g);q=[]
for i in range(n-1):
    for j in range(n-1):
        if g[j]>=-84 and g[j+1]<=72.1 and g[i]>=-120 and g[i+1]<=120:continue
        q+=[(i,j),(i,j+1),(i+1,j+1),(i,j),(i+1,j+1),(i+1,j)]
q=np.array(q);save('far',P[q[:,0],q[:,1]],Nn[q[:,0],q[:,1]],C[q[:,0],q[:,1]])
