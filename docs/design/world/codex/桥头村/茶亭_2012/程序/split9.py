# 一整层的导出按房间拆开：位置表、光（只拿自己这一间的格子）、碰撞；一楼 T8、二楼 T9
import json,os,shutil,sys
import numpy as np
from scipy.ndimage import distance_transform_edt,map_coordinates
sys.path.insert(0,'/室内/k');from regs9 import *
G='/室内/k/give/';W=json.load(open('/室内/gd/win_2012.json'));W={k:v for k,v in W.items() if len(k)==2};TH=.13
for F in sys.argv[1:]:
    J=json.load(open(G+F+'/位置.json'));q=np.load(f'/室内/k/vol_{F}.npz');V=q['v'];lo,hi=q['lo'],q['hi'];n=V.shape[:3];D=(hi-lo)/(np.array(n)-1);ax=[np.linspace(lo[i],hi[i],n[i]) for i in range(3)]
    U,Y,Z=np.meshgrid(*ax,indexing='ij')
    for r,L in REG[F].items():
        R=F+r;x0,y0,x1,y1=min(a[0] for a in L),min(a[1] for a in L),max(a[2] for a in L),max(a[3] for a in L)
        wn=[w for w in W[F]['win'] if (w[1]=='S' and y0<.41 and x0<w[2]<x1) or (w[1]=='N' and y1>9.19 and x0<w[2]<x1) or (w[1]=='W' and x0<-4.9 and y0<w[2]<y1) or (w[1]=='E' and x1>4.9 and y0<w[2]<y1)]
        E=[.30 if any(w[1]==s for w in wn) else 0 for s in'WSEN'];W[R]=dict(box=[x0,y0,x1,y1],win=wn)
        # 本间里面的格子才算数：离隔墙 13 厘米以内的不用（那里混了隔壁的光），拿最近的补
        ins=np.zeros(n,bool)
        gx0=lambda a,b,c,d:None
        for a,b,c,d in L:
            e=[0 if a<-4.95 else TH,0 if b<.45 else TH,0 if c>4.95 else TH,0 if d>9.15 else TH]
            # 跟同一间另一块接着的边不缩
            for a2,b2,c2,d2 in L:
                if (a2,b2,c2,d2)==(a,b,c,d):continue
                if abs(c2-a)<.13 and b2<d and d2>b:e[0]=-.13 if (b2<=b+.01 and d2>=d-.01) else e[0]
                if abs(a2-c)<.13 and b2<d and d2>b:e[2]=-.13 if (b2<=b+.01 and d2>=d-.01) else e[2]
                if abs(d2-b)<.13 and a2<c and c2>a:e[1]=-.13 if (a2<=a+.01 and c2>=c-.01) else e[1]
                if abs(b2-d)<.13 and a2<c and c2>a:e[3]=-.13 if (a2<=a+.01 and c2>=c-.01) else e[3]
            ins|=(U>a+e[0]-1e-6)&(U<c-e[2]+1e-6)&(Y>b+e[1]-1e-6)&(Y<d-e[3]+1e-6)
        for w in wn:
            u=U if w[1] in'SN' else Y;ot=dict(S=Y<y0+.01,N=Y>y1-.01,W=U<x0+.01,E=U>x1-.01)[w[1]];ins|=ot&(abs(u-w[2])<w[4]/2+.05)&(Z>w[3]-.1)&(Z<w[3]+w[5]+.05)
        ix=distance_transform_edt(~ins,sampling=tuple(D),return_distances=False,return_indices=True);V2=V[tuple(ix)]
        bl=np.array([x0-E[0],y0-E[1],0]);bh=np.array([x1+E[2],y1+E[3],hi[2]]);m=[max(3,int(round((bh[i]-bl[i])/.12))+1) for i in range(3)];P=np.stack(np.meshgrid(*[np.linspace(bl[i],bh[i],m[i]) for i in range(3)],indexing='ij'),-1).reshape(-1,3);c=((P-lo)/D).T
        v=np.stack([map_coordinates(V2[...,k],c,order=1,mode='nearest') for k in range(6)],-1).reshape(*m,6).astype('f4');np.savez(f'/室内/k/vol_{R}.npz',v=v,lo=bl,hi=bh)
        A=[o for o in J['东西'] if o['间']==r];ks={o['东西'] for o in A};Q=dict(J);Q['东西']=A;Q['每件']={k:x for k,x in J['每件'].items() if k in ks}
        ck=lambda u,w:where(F,u,w)==r
        Q['灯']=[l for l in J['灯'] if ck(l[0],l[1])];Q['房间']=NM[R];Q['编号_房间']=R
        first=r==list(REG[F])[0];Q['墙盒']=J['墙盒'] if first else [];Q['斜面']=J.get('斜面',[]) if first else []
        Q['范围']=[x0,y0,x1,y1];Q['光盒']=[bl[0],bl[1],bh[0],bh[1]];md=float(np.median(v[...,:3]));Q['亮度']=round(.058*(md/.0287)**.78*.7,4)
        if wn:w=max(wn,key=lambda w:w[4]);Q['主窗']=[float(z) for z in dict(S=(w[2],.25,w[3]+w[5]/2),N=(w[2],9.35,w[3]+w[5]/2),W=(-5.15,w[2],w[3]+w[5]/2),E=(5.15,w[2],w[3]+w[5]/2))[w[1]]]
        os.makedirs(G+R,exist_ok=True)
        for d in('模型','材质','色号.csv'):
            p=G+R+'/'+d
            if not os.path.lexists(p):os.symlink(G+F+'/'+d,p)
        for a in('fm_%s.bin','fm_%s.json'):
            if os.path.exists('/室内/gd/'+a%F):shutil.copy('/室内/gd/'+a%F,'/室内/gd/'+a%R)
        json.dump(Q,open(G+R+'/位置.json','w'),ensure_ascii=False);print(R,len(A),'件 灯',len(Q['灯']),'亮度',Q['亮度'],'三角',sum(J['每件'][o['东西']]['三角形'] for o in A))
json.dump(W,open('/室内/gd/win_2012.json','w'))
