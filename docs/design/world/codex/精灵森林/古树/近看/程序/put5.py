import sys,json,numpy as np,zlib,struct
from pathlib import Path
R=Path('/tmp/rigz/town/sylvan');old=json.load(open('/tmp/rig10/town/sylvan/fixtures.json'));st=old['streams'][:6]
from scipy.spatial import cKDTree
AXS=[np.load(f's_{n}.npz') for n in('wB','wG')];Pc,Rc,T,dn,sd,WK,HS=(np.concatenate([a[k] for a in AXS]) for k in('Pc','Rc','T','dn','sd','WK','HS'));EDGE=np.concatenate([np.minimum(np.arange(len(a['Pc'])),len(a['Pc'])-1-np.arange(len(a['Pc']))) for a in AXS])
DR=[(np.array(q_,float)[:3]+[0,0,h['高']*.5],max(h['宽'],h['高'])*.5+4.5) for h in json.load(open('/mnt/project-files/story/精灵古树_树形/第十四次_定稿/位置.json'))['屋'] if h['凹处']!='枝下面' for q_ in(h['地板中心'],h['门前的点'])];DK=cKDTree([a[0] for a in DR]);DRr=np.array([a[1] for a in DR])
ZQ=np.load('b2.npz');KK=set(ZQ['条'][:,0].astype(int));QP=cKDTree(ZQ['路']);KW=cKDTree(WK);KW2=cKDTree(WK[:,:2]);KP=cKDTree(Pc)
f=open(R/'fixtures06.bin','wb')
def bl(a):
    b=a.tobytes();z=zlib.compress(b,3);f.write(struct.pack('<II',len(b),len(z)));f.write(z)
tri=0
# 旧的光滑底面拿掉,路旁边的大片粗叶子也拿掉
def rd(b,o):
    a,c=struct.unpack('<II',b[o:o+8]);return b[o:o+8+c],zlib.decompress(b[o+8:o+8+c]) if a else b'',o+8+c
rem=[0,0];ncard=0
for q in range(6):
    ent2=[]
    b=open('/tmp/rig10/town/sylvan/fixtures%02d.bin'%q,'rb').read();o=0;g=open(R/('fixtures%02d.bin'%q),'wb')
    for key,_ in st[q]:
        bk=[];
        for _k in range(4):r,dt,o=rd(b,o);bk.append([r,dt])
        if key in('ElderBark','ElderLeaves','ElderGlow','Props'):
            v=np.frombuffer(bk[0][1],'<f4').reshape(-1,3)[:,[0,2,1]];ix=np.frombuffer(bk[3][1],'<i4');F=ix.reshape(-1,3) if len(ix) else np.arange(len(v)).reshape(-1,3);m=v[F].mean(1)
            if len(m) and True:
                if key=='ElderBark':
                    dq,j=KP.query(m,distance_upper_bound=125.);j=np.where(np.isfinite(dq),j,0);w=m-Pc[j];x=np.abs((w*T[j]).sum(1));th=np.arctan2((w*sd[j]).sum(1),(w*dn[j]).sum(1));z=(dq>Rc[j]*.75)&(dq<Rc[j]*1.25)&(np.abs((np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])*w).sum(1))>.25*np.linalg.norm(np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]),axis=1)*np.maximum(np.linalg.norm(w,axis=1),1e-6))&(x<4)&(abs(th)<1.85)&(EDGE[j]>150);zi=np.flatnonzero(z);dk,jk=DK.query(m[zi]) if len(zi) else (np.zeros(0),np.zeros(0,int));z[zi]=dk>DRr[jk]
                    e=KW.query(m,distance_upper_bound=20.)[0];ex=np.max(np.ptp(v[F],axis=1),axis=1);z&=(ex>1.2)&(e>1.5);t_=v[F];thin=(np.ptp(t_[...,2],axis=1)>2.5)&(np.hypot(np.ptp(t_[...,0],axis=1),np.ptp(t_[...,1],axis=1))<1.6);nr=(np.hypot(m[:,None,0]-HS[None,:,0],m[:,None,1]-HS[None,:,1])<HS[None,:,3]+4).any(1);nr|=KW2.query(m[:,:2],distance_upper_bound=9.)[0]<6.;hm=np.hypot(m[:,None,0]-HS[None,:,0],m[:,None,1]-HS[None,:,1])<HS[None,:,3]+4;z|=(hm&(m[:,None,2]>HS[None,:,2]+1.5)&(m[:,None,2]<HS[None,:,2]+45)).any(1)&(np.linalg.norm(np.ptp(t_,axis=1),axis=1)<9)&(np.linalg.norm(np.cross(t_[:,1]-t_[:,0],t_[:,2]-t_[:,0]),axis=1)<1.6);hh_=np.hypot(np.ptp(t_[...,0],axis=1),np.ptp(t_[...,1],axis=1));tz_=np.ptp(t_[...,2],axis=1);cv_=np.frombuffer(bk[2][1],'<f4').reshape(-1,4)[F[:,0]];thin|=(tz_>1.2)&(hh_<.45)&(hh_<.3*tz_)&(cv_[:,1]>cv_[:,0]);z|=thin&nr;rem[0]+=z.sum()
                elif key=='ElderGlow':z=KW.query(m,distance_upper_bound=20.)[0]<3.
                elif key=='Props':z=np.zeros(len(m),bool)
                else:z=KW.query(m,distance_upper_bound=20.)[0]<17.;rem[1]+=z.sum()
                if key!='ElderLeaves': # 旧的板子、扶手、柱子、灯
                    dq_,jq=QP.query(m,distance_upper_bound=2.4);ok_=np.isfinite(dq_);w_=np.zeros((len(m),3));w_[ok_]=m[ok_]-ZQ['路'][jq[ok_]];sm=np.linalg.norm(np.ptp(v[F],axis=1),axis=1)<3.2;hd=np.hypot(w_[:,0],w_[:,1]);hw_=np.zeros(len(m));hw_[ok_]=ZQ['宽'][jq[ok_]];zo=ok_&sm&(hd<hw_+.55)&(w_[:,2]>-.9)&(w_[:,2]<(2.3 if key=='ElderGlow' else 1.5))
                    if key=='Props':z=zo
                    else:z|=zo
                if z.any():
                    F2=F[~z].astype('<i4')
                    if not len(F2):F2=np.zeros((1,3),'<i4')
                    if not len(ix) and False:pass
                    dt=F2.tobytes();c=zlib.compress(dt,3);bk[3][0]=struct.pack('<II',len(dt),len(c))+c
        ent2.append([key,_]);crd=[]
        if key=='ElderLeaves':
            v0=np.frombuffer(bk[0][1],'<f4').reshape(-1,3);ix=np.frombuffer(zlib.decompress(bk[3][0][8:]) if len(bk[3][0])>8 else b'','<i4')
            if len(ix)>=6:
                F=ix.reshape(-1,3);use=np.bincount(F.ravel(),minlength=len(v0));w0=np.flatnonzero((use[F]==1).all(1))
                n1=np.frombuffer(bk[1][1],'<f4').reshape(-1,3);c1=np.frombuffer(bk[2][1],'<f4').reshape(-1,4);keep=np.ones(len(F),bool)
                if len(w0):
                    P3=v0[F[w0]];full=keep.copy();full[w0]=0;sel=(np.abs(np.sin(P3[:,0,0]*12.9898+P3[:,0,2]*78.233))*43758.5)%1<.5;w1=w0[sel];P3=P3[sel];e_=np.stack([np.linalg.norm(P3[:,(k+1)%3]-P3[:,(k+2)%3],axis=1) for k in range(3)],1);ap=e_.argmin(1);I_=np.arange(len(P3));A0=P3[I_,ap];B1=P3[I_,(ap+1)%3];B2=P3[I_,(ap+2)%3];mb=(B1+B2)/2;hv=mb-A0;hl=np.linalg.norm(hv,axis=1)[:,None];sw=B2-B1;sw-=hv*((sw*hv).sum(1)[:,None]/np.maximum(hl**2,1e-6));sw/=np.maximum(np.linalg.norm(sw,axis=1),1e-6)[:,None];mid=(A0+mb)/2;q_=hl*.74;hv=hv/np.maximum(hl,1e-6)*q_;w_=sw*q_;P3=np.stack([mid-hv-w_,mid-hv+w_,mid+hv+w_,mid+hv-w_],1);w0_=w0;w0=w1
                    # 近处的大片拆成七小片,各歪一点,不再是一张平的圆饼
                    cc=P3.mean(1);nz_=KP.query(cc[:,[0,2,1]],distance_upper_bound=340.)[0]<330;gr=np.random.default_rng(q*7+1);ii=np.r_[np.flatnonzero(~nz_),np.repeat(np.flatnonzero(nz_),7)];M_=len(ii);big_=nz_[ii];a1=(P3[ii,1]-P3[ii,0])/2;a2=(P3[ii,3]-P3[ii,0])/2;h_=np.linalg.norm(a1,axis=1)[:,None];nn_=np.cross(a1,a2);nn_/=np.maximum(np.linalg.norm(nn_,axis=1),1e-9)[:,None]
                    an=gr.uniform(0,6.28,M_)[:,None];ra=np.sqrt(gr.random(M_))[:,None]*.62;of=(a1*np.cos(an)+a2*np.sin(an))*ra+nn_*h_*gr.normal(0,.2,(M_,1));rt=gr.uniform(0,6.28,M_)[:,None];u1=a1/h_*np.cos(rt)+a2/h_*np.sin(rt);u2=np.cross(nn_,u1);ti=gr.normal(0,.5,(M_,2));u1=u1+nn_*ti[:,:1];u2=u2+nn_*ti[:,1:];u1/=np.linalg.norm(u1,axis=1)[:,None];u2/=np.maximum(np.linalg.norm(u2,axis=1),1e-9)[:,None];sz_=h_*gr.uniform(.34,.60,(M_,1));cn=cc[ii]+of;sm_=np.stack([cn-u1*sz_-u2*sz_,cn+u1*sz_-u2*sz_,cn+u1*sz_+u2*sz_,cn-u1*sz_+u2*sz_],1);P3=np.where(big_[:,None,None],sm_,P3[ii]);w0=w0[ii]
                    sh_c=c1[F[w0,0]].copy();sh_c[:,3]+=np.where(big_,gr.normal(0,.13,M_),0);nr_=n1[F[w0,0]].copy();ncut=globals().get('ncut',0)+int(big_.sum())
                    crd.append(('ElderFoliage',P3.reshape(-1,3).astype('<f4'),(lambda q_:(q_/np.linalg.norm(q_,axis=1)[:,None]).astype('<f4'))(np.repeat(nr_*.55,4,0)+((P3-P3.mean(1)[:,None])/np.maximum(np.linalg.norm(P3-P3.mean(1)[:,None],axis=2),1e-6)[...,None]).reshape(-1,3)*.85),np.repeat(sh_c,4,0).astype('<f4'),(np.arange(len(w0))[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3).astype('<i4')));keep=full
                # 菱形的小片
                h=F[:-1];k=F[1:];w0=np.flatnonzero((h[:,0]==k[:,0])&(k[:,1]==h[:,2])&(use[h[:,0]]==2)&(use[h[:,2]]==2)&(use[h[:,1]]==1)&(use[k[:,2]]==1)&(h[:,1]==h[:,0]+1)&(k[:,2]==h[:,0]+3))
                if len(w0):
                    P4=v0[F[w0,0][:,None]+np.arange(4)];ax=(P4[:,2]-P4[:,0])/2;c=(P4[:,2]+P4[:,0])/2;sdv=(P4[:,1]-P4[:,3])/2;ls=np.linalg.norm(ax,axis=1)[:,None];sdv=sdv/np.maximum(np.linalg.norm(sdv,axis=1),1e-9)[:,None]*ls*1.3;ax=ax*1.55;a=F[w0,0]
                    crd.append(('ElderSpray',np.stack([c-ax-sdv,c-ax+sdv,c+ax+sdv,c+ax-sdv],1).reshape(-1,3).astype('<f4'),np.repeat(n1[a],4,0),np.repeat(c1[a],4,0),(np.arange(len(a))[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3).astype('<i4')));keep[w0]=0;keep[w0+1]=0
                ncard+=(~keep).sum();F2=F[keep].astype('<i4');F2=F2 if len(F2) else np.zeros((1,3),'<i4');dt=F2.tobytes();z_=zlib.compress(dt,3);bk[3][0]=struct.pack('<II',len(dt),len(z_))+z_
        for r,_d in bk:g.write(r)
        for nm_,*xs in crd:
            ent2.append([nm_,_])
            for x in xs:dt=x.tobytes();z_=zlib.compress(dt,3);g.write(struct.pack('<II',len(dt),len(z_))+z_)
    g.close();st[q]=ent2
print('小片',ncut,'拿掉旧的',rem,'叶片换成小枝',ncard)
f.close();old['streams']=st;json.dump(old,open(R/'fixtures.json','w'))
