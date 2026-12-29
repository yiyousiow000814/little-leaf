for i,(j,f,da,k_,ln) in FORK.items():
    Pj,rj,zj=ROOT[j];Rj_=np.hypot(*Pj[:,:2].T);m=int(np.argmax(Rj_>150+f*(Rj_[-1]-150)));_oth=[v for v in _oth];d=Pj[min(m+4,len(Pj)-1),:2]-Pj[m-4,:2];a0=np.degrees(np.arctan2(d@T[:2],d@S[:2]));o=[(q,r) for q,r in _oth if np.hypot(*(q[0]-Pj[m,:2]))>70];P,r,x=plan(Pj[m,:2].copy(),a0+da,rj[m]*k_*1.05,ln,24,o);r=np.minimum(r,rj[m]*k_*1.05);z0=zj[m]-.12*rj[m];zz=z0*np.exp(-x*6)+(1-np.exp(-x*6))*shape(i,x,r,r*(.3-1.5*x**1.4)+.25*r*np.sin(x*9+i)*(1-x));lp=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];lj=np.r_[0,np.cumsum(np.hypot(*np.diff(Pj[m:,:2],axis=0).T))];Ls_=min(5.2*rj[m],.55*lp[-1],.8*lj[-1]);e_=ease(lp/Ls_);par=np.column_stack([np.interp(lp,lj,Pj[m:,c]) for c in(0,1)]);zp_=np.interp(lp,lj,zj[m:]-.12*rj[m:]);rq=np.interp(lp,lj,rj[m:])
    P=par*(1-e_[:,None])+P*e_[:,None];zz=zp_*(1-e_)+zz*e_;r=.84*rq*(1-e_)+r*e_;r=np.minimum(r,np.maximum(np.linalg.norm(P[:,None]-HP[None],axis=2).min(1)-7,2.5))
    a0_=m
    while a0_>3 and np.hypot(*(Pj[a0_,:2]-Pj[m,:2]))<1.3*rj[m]:a0_-=1
    y=np.linspace(0,1,m-a0_)[:,None];Pp=Pj[a0_:m].copy();Pp[:,2]-=.12*rj[a0_:m];rp=(.5+.5*y[:,0])*r[0];P3=np.vstack([Pp,np.column_stack([P,ground(P)+zz])]);r3=np.r_[rp,r];P3=smooth(P3,4.);r3=gaussian_filter1d(r3,3,mode='nearest');ROOT[i]=(P3,r3,P3[:,2]-ground(P3[:,:2]));r=r3;P=P3[:,:2];PAR[i]=j;_oth+=[(P[::4][k:k+1],r[::4][k]) for k in range(0,len(P[::4]),6)];print('岔根',i,'从',j,'粗',r[[0,len(r)//2]].round())

# 从大根侧面钻出来的小根,粗细长短都不一样,弯着进土里
_g=np.random.default_rng(8)
for i,(P,r,z) in list(ROOT.items()):
    L_=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];s_=_g.uniform(90,150)
    while s_<.8*L_[-1]:
        k=int(np.searchsorted(L_,s_))
        if not -.35*r[k]<z[k]<.9*r[k] or np.hypot(*P[k,:2])<190:s_+=9;continue
        sg=_g.choice([-1,1]);d=P[min(k+3,len(P)-1),:2]-P[k-3,:2];d/=np.hypot(*d);n=np.array([-d[1],d[0]])*sg;rr=min(max(r[k]*_g.choice([.12,.17,.24,.34],p=[.35,.3,.22,.13]),1.1),9);ln=rr*_g.uniform(9,17)+12+.75*r[k];t=np.linspace(0,1,34);b=_g.uniform(.5,1.1);w_=_g.uniform(-.5,.5)
        a=b*(1-.55*t)+w_*np.sin(t*4);D=np.cos(a)[:,None]*d+np.sin(a)[:,None]*n;q=P[k,:2]+n*r[k]*.25+np.r_[[[0,0]],np.cumsum(D[1:]*ln/33,axis=0)];R_=rr*(1-t)**.8+.25;z0=z[k]+r[k]*_g.uniform(-.25,.3);zz=np.maximum(z0*np.exp(-t*ln/max(r[k]*.75,4)),0)+R_*(.35-1.7*t**1.3)+.35*R_*np.sin(t*9+k)*(1-t)
        if HP.size and np.linalg.norm(q[:,None]-HP[None],axis=2).min()>rr+6.5 and POOL.distance(sh.Point(*q[-1]))>4:SIDE.append((np.column_stack([q,ground(q)+zz]),R_))
        s_+=_g.uniform(22,85)
print('小根',len(SIDE))
