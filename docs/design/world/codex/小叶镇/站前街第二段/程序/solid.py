# 从货和家具算出挡人的盒子，顺便查门口走得进去、店里转得开
import json,numpy as np,os
T={h['编号']:h for h in json.load(open('twelve.json'))};F=json.load(open('floors.json'));J=json.load(open('/tmp/pk/station/street.json'));C=.15
for h in J['房子']:
    w=h['编号'];f=F[str(w)];RM=T[w]['里面'][0]['房间'][0]['范围'];dr=[d for d in T[w]['外观']['门'] if d['面']=='S'][0]['中'];V=[np.load(f'out/g{w}.npz')['v']]
    if os.path.exists(f'out/l{w}.npz') and w not in(17450,):V.append(np.load(f'out/l{w}.npz')['v'])
    v=np.concatenate(V).reshape(-1,3,3);e=np.linalg.norm(v.max(1)-v.min(1),axis=1);P=[]
    for lo,hi,n in((0,.1,1),(.1,.4,4),(.4,99,24)):
        t=v[(e>=lo)&(e<hi)]
        if n==1:P.append(t.mean(1));continue
        for a in range(n+1):
            for b in range(n+1-a):P.append((t[:,0]*a+t[:,1]*b+t[:,2]*(n-a-b))/n)
    P=np.concatenate(P);g=np.where(P[:,1]<.0,f['a']+f['b']*P[:,0],0.);z=P[:,2]-g
    ins=(P[:,1]>.10)&(P[:,1]<RM[3]-.09)&(P[:,0]>RM[0]+.09)&(P[:,0]<RM[2]-.09);out=P[:,1]<-.06
    m=(z>.14)&(z<1.7)&(ins|out);Q=P[m];zz=z[m];x0=RM[0]-.6;nx=int((RM[2]-RM[0]+1.2)/C)+1;y0=-1.5;ny=int((RM[3]+1.6)/C)+1
    ix=((Q[:,0]-x0)/C).astype(int).clip(0,nx-1);iy=((Q[:,1]-y0)/C).astype(int).clip(0,ny-1);H=np.zeros((nx,ny));np.maximum.at(H,(ix,iy),zz);cn=np.zeros((nx,ny));np.add.at(cn,(ix,iy),1);H[cn<3]=0;O=H>0;left=O.copy();B=[]
    while left.any():
        i,j=np.argwhere(left)[0];a=i
        while a+1<nx and left[a+1,j]:a+=1
        b=j
        while b+1<ny and left[i:a+1,b+1].all():b+=1
        left[i:a+1,j:b+1]=False;hh=H[i:a+1,j:b+1].max();yy=y0+C*(j+b+1)/2;gr=f['a']+f['b']*(x0+C*(i+a+1)/2) if yy<0 else 0
        if (a-i+1)*(b-j+1)>1:B.append([round(x0+C*(i+a+1)/2,3),round(gr+hh/2,3),round(-yy,3),round(C*(a-i+1),2),round(float(hh),2),round(C*(b-j+1),2)])
    h['挡人的盒子']=B
    # 走路：人半径 .25，从门外 1.4 米走进去能到多少地方
    from collections import deque
    k=2;blk=np.zeros_like(O)
    for i,j in np.argwhere(O):blk[max(0,i-k+1):i+k,max(0,j-k+1):j+k]=True
    X=x0+C*(np.arange(nx)+.5);Y=y0+C*(np.arange(ny)+.5)
    for i in range(nx):
        for j in range(ny):
            if -.05<Y[j]<.32 and abs(X[i]-dr)>.33:blk[i,j]=True
            if Y[j]>.1 and not(RM[0]+.2<X[i]<RM[2]-.2 and Y[j]<RM[3]-.15):blk[i,j]=True
    s=(int((dr-x0)/C),0);seen={s};q=deque([s])
    while q:
        i,j=q.popleft()
        for a,b in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if 0<=a<nx and 0<=b<ny and not blk[a,b] and (a,b) not in seen:seen.add((a,b));q.append((a,b))
    inn=[c for c in seen if Y[c[1]]>.4];dp=max([Y[c[1]] for c in inn] or [0]);od=[-c[2]+c[5]/2 for c in B]
    print(w,h['用途'],'盒子',len(B),'店里走得到 %.1f 平米'%(len(inn)*C*C),'最深 %.1f / %.1f'%(dp,RM[3]),'门口的货最远伸出 %.2f'%max([b[2]+b[5]/2 for b in B if b[2]>0] or [0]))
json.dump(J,open('/tmp/pk/station/street.json','w'),ensure_ascii=False,indent=1)
