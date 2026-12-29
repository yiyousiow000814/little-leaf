R("    SPOT.append((ph,h,w,hh));BODY.append((o,w*.6));reg(nm,cat,grp,'树干表面'","    w=LAST['w'];SPOT.append((ph,h,w,hh));BODY.append((o,w*.6));reg(nm,cat,grp,'树干表面'")
# 树根旁边:门前到地面有台阶
R("    if h<3.4 or rr<4:return False\n    fl=2","    if h<3.4 or rr<5:return no('根太细')\n    fl=2")
R("    Bq=niche(o,d,nn,w,h,fl,kd,cat,0.)\n    if Bq is None:return False\n    fs=","    ok_=None\n    for s_ in(5.8,7.,8.5,10.5,13.,16.):\n        for t_ in(0.,3.,-3.,6.,-6.):\n            q_=o+nn*s_+d*t_;q_=np.r_[q_[:2],float(ground(q_[None,:2])[0])+.03]\n            s1_=o+nn*3.6+d*t_*.3;lh=float(np.hypot(*(q_-s1_)[:2]))\n            if abs(gd-q_[2])<=.38*(lh-1.) and inwood(q_+[0,0,1.5])[0]>.5:ok_=q_;break\n        if ok_ is not None:break\n    if ok_ is None:return no('地面接不上')\n    Bq=niche(o,d,nn,w,h,fl,kd,cat,0.,None,4.)\n    if Bq is None:return False\n    w=LAST['w'];rec('门前%d'%(len(HOME)+1),w*.95,[0,3.],np.array([o+nn*1.,o+nn*4.]),[[0,3.,gd,gd,0]],'门前');linkto(o+nn*3.6+d*float((ok_-o)[:2]@d[:2])*.3,ok_,1.8,'门阶%d'%(len(HOME)+1),'门阶',sm=.6)\n    fs=")
R("dp=(3.4 if cat=='住家' else 5.)*(1-np.abs(uu/(w*.6))**2.6)+.2","dp=(4.2 if cat=='住家' else 5.)*(1-np.abs(uu/(w*.6))**2.6)+.2")
R("fs(uu,0*uu-.05,dp),fs(uu,0*uu-1.2,dp+.5)","fs(uu,0*uu,dp),fs(uu,0*uu-1.4,dp+.3)")
R("fs(uu,0*uu,-1+0*uu),fs(uu,0*uu,dp*.6)","fs(uu,0*uu,-1.4+0*uu),fs(uu,0*uu,dp*.6)")
i=s.index("    for q in range(1500):\n        i=int(g.choice(BR_))");s=s[:i]+"    WHY.clear()\n    for q in range(2600):"+s[i+len("    for q in range(1500):"):]
# ==== 大枝:路先走到枝上,屋子再跟着路
R("枝下面'],p=[.3,.7]) if rr>9 else '枝下面');L_=g.uniform(6,13);W_=g.uniform(3.8,6);","枝下面'],p=[.3,.7]) if rr>9 else '枝下面');L_=g.uniform(7,13);W_=g.uniform(5.2,7);LAST.clear();")
cut("        if abs(sl)>.5:return False\n","        # 顺着枝长的一间","""        if l_<ZE[K_]+6:return False
        y=g.choice([-1,1])*g.uniform(W_*.5+3.6,max(W_*.5+4,.42*rr));y0=float(np.interp(l_,LP[K_][:,0],LP[K_][:,1]))
        if abs(y)>.5*rr:return False
        sd=-np.sign(y);o=np.r_[p[:2]+nn[:2]*y,p[2]+np.sqrt(rr*rr-y*y)+.3];c_=np.array([o+d*L_*.42*i_+nn*W_*.42*j_ for i_ in(-1,0,1) for j_ in(-1,0,1)]);zt_=barktop(c_-[0,0,3.],.6,12.);o[2]=zt_.max()+.1
        if np.ptp(zt_)>4.5:return False
        if any(np.linalg.norm(o-q_)<L_*.6+w2+13 for q_,w2 in BODY):return False
        j=int(np.argmin(np.hypot(*(LP[K_][:,2:4]-(o+nn*sd*(W_*.5+2.4))[:2]).T)));e=LP[K_][j,2:5];f_=e-o;s2=1 if f_[:2]@nn[:2]*sd>0 else -1
        if s2<0:return False
        a_=o+nn*sd*(W_*.52+1.6);b_=e.copy()
        if not linkto(a_,b_,1.6,'','',False,.34):return False
        rec('门前%d'%(len(HOME)+1),2,[0,2.],np.array([a_-nn*sd*.6,a_+nn*sd*.4]),[[0,2.,a_[2],a_[2],0]],'门前');linkto(a_,b_,1.6,'到%d'%(len(HOME)+1),'家路');u_=np.linspace(-1.6,1.6,5);sheet_(np.stack([a_-nn*sd*1.4+np.outer(u_,d),a_+nn*sd*.5+np.outer(u_,d)],1),'a98a5c','Props');LAST['door']=a_;LAST['more']={'最大宽':round(L_*1.05,1),'最大深':round(W_*1.05,1)}
""")
R("L_=g.uniform(4.6,8.5)*(1.25 if cat!='住家' else 1);W_=L_*g.uniform(.62,1.);h=g.uniform(4.4,10);z=rr*1.02+g.uniform(3,9);y=g.uniform(-.9,.9)*rr;","L_=g.uniform(5.4,8.5)*(1.25 if cat!='住家' else 1);W_=max(L_*g.uniform(.7,1.),4.6);h=g.uniform(4.6,10);y=g.uniform(-.95,.95)*rr;")
cut("        t0=p[2]-np.sqrt(rr*rr-y*y);shell(o,d,nn,[(.2,.2","        for a in(0,2.1,4.2)","""        t0=p[2]-np.sqrt(rr*rr-y*y);f=nn*sd;H=(grp,l_,o,L_*.5,W_*.5,d,f,np.r_[p[:2],p[2]+rr*.93])
        J=hangjoin(H,K_)
        if J is None:return False
        shell(o,d,nn,[(.2,.2,-h*.28,0,0),(L_*.36,W_*.36,-h*.12,0,0),(L_*.5,W_*.5,.15,0,0),(L_*.53,W_*.53,h*.38,0,0),(L_*.4,W_*.4,h*.72,.2*sd,0)],wall,.06);shell(o,d,nn,[(L_*.62,W_*.62,h*.6,0,0),(L_*.45,W_*.45,h*.84,.2*sd,0),(.25,.25,h*1.12,0,0)],lf,.08)
""")
R("        f=nn*sd;fr=o+f*W_*.55;HANG.append((grp,l_,o,L_*.5,W_*.5,d,f,np.r_[p[:2],p[2]+rr*.93]))\n","        fr=o+f*W_*.55;HANG.append(H);t_=np.linspace(0,tau,25);C_=o+np.outer(np.cos(t_)*L_*.66,d)+np.outer(np.sin(t_)*W_*.68,nn);rec('门前%d'%(len(HOME)+1),1.4,np.r_[0,np.cumsum(np.hypot(*np.diff(C_[:,:2],axis=0).T))],C_,[[0,1,o[2],o[2],0]],'门前');J();LAST['door']=fr+f*.9;LAST['more']={'最大宽':round(L_*1.06,1),'最大深':round(W_*1.06,1),'桥接到':(JP[0]+O3).round(2).tolist()}\n")
R("(L_*.78,W_*.8,-.3,0,0),(L_*.8,W_*.82,.08,0,0),(.1,.1,.1,0,0)","(L_*.78,W_*.8,-.35,0,0),(L_*.8,W_*.84,.0,0,0),(.1,.1,.0,0,0)")
R("tube(o+np.outer(np.cos(t_)*L_*.78,d)+np.outer(np.sin(t_)*W_*.8,nn)+[0,0,1.1],.1,4,0,'6f8f4a')","tube(o+np.outer(np.cos(t_)*L_*.78,d)+np.outer(np.sin(t_)*W_*.82,nn)+[0,0,1.1],.1,4,0,'6f8f4a')")
R("reg(nm,cat,grp,'大枝',o,f,L_,h,2 if h>5.6 else 1,kd,","reg(nm,cat,grp,'大枝',o,f,L_,h,2 if h>6.8 else 1,kd,")
# 枝侧面的屋
R("        if kd=='枝下面':l_=L[-1]*g.uniform(.03,.27);p=","        if kd=='枝下面':l_=float(np.clip(g.choice(CL[K_])+g.normal(0,38),12,L[-1]*.7));p=")
R("    fl=2 if h>6.1 else 1;v0=rr*g.uniform(-.1,.35);o=np.r_[p[:2],p[2]+v0]+nn*rr*1.05","    if l_<ZE[K_]*.6:return False\n    fl=2 if h>6.1 else 1;v0=rr*g.uniform(.0,.4);o=np.r_[p[:2],p[2]+v0]+nn*rr*1.05")
R("    Bq=niche(o,d,nn,w,h,fl,kd,cat,g.uniform(2.,3.4))\n    if Bq is None:return False\n","""    X=None
    for s_ in((1,-1) if g.random()<.5 else (-1,1)):
        X=sidepath(K_,sg,l_-s_*(w*.5+1.6),o[2],s_)
        if X is not None:break
    if X is None:return False
    Bq=niche(o,d,nn,w,h,fl,kd,cat,g.uniform(2.6,3.4),None,4.5)
    if Bq is None:return False
    w=LAST['w'];dr_=LAST['door'];X=np.vstack([X,dr_[None]]);drawside(X,'到%d'%(len(HOME)+1),K_)
""")
R("def limbspot(P,Rr,L,l_,sg,cat,nm,sz,grp):\n","def limbspot(P,Rr,L,l_,sg,cat,nm,sz,grp):\n    global K_\n    K_=grp[-1]\n")
helpers='''
# ---- 大枝上的路。枝陡的地方来回折着上去;到枝侧面和枝下面的屋,沿着枝的侧面慢慢绕下去
LG={};LP={};ZE={};CL={};JP=[None];K_='B'
def LQ(k,l):
    a=LG[k];return np.stack([np.interp(l,a[:,0],a[:,j]) for j in range(1,7)],-1) # x,y,zc,rho,nx,ny
TOPG={}
def topgrid(k):
    # 枝背真正的高度:几股木头叠在一起时,走在最上面那一股上
    ls=np.arange(0,LG[k][-1,0],3.);t=np.linspace(-.6,.6,25);q=LQ(k,ls);Y=q[:,3:4]*t;X=q[:,None,:2]+q[:,None,4:6]*Y[:,:,None];Z0=q[:,2:3]+np.sqrt(q[:,3:4]**2-Y**2);Z=Z0.copy();W=WOODP
    for i in range(len(ls)):
        w=W[np.hypot(W[:,0]-q[i,0],W[:,1]-q[i,1])<W[:,3]+q[i,3]];d2=((X[i,:,None]-w[None,:,:2])**2).sum(2);r2=(.95*w[:,3])**2;hh=np.sqrt(np.maximum(r2-d2,0));T_=w[None,:,2]+hh;B_=w[None,:,2]-hh
        for _ in range(12):
            m=(d2<r2)&(B_<Z[i][:,None]+.3)&(T_>Z[i][:,None]+.02);n=np.where(m,T_,-1e9).max(1);u_=n>Z[i]
            if not u_.any():break
            Z[i][u_]=n[u_]
    ex=(Z-Z0).max(1);Z=np.stack([barktop(np.column_stack([X[i],Z[i]-1.]),.9,12.) for i in range(len(ls))]);TOPG[k]=(ls,t,gaussian_filter(Z,(1.2,1.)),ex)
def topz(k,l,y):
    ls,t,Z,_=TOPG[k];r=np.interp(l,LG[k][:,0],LG[k][:,4]);return float(map_coordinates(Z,[[l/3.],[np.clip((y/r+.6)/.05,0,24)]],order=1,mode='nearest')[0])
def zig(k,start,wd=2.4):
    a=LG[k];Lm=a[-1,0]*.8;l,y,dr=float(start),0.,1;P_=[];top=lambda l,y:topz(k,l,y);z=top(l,y);ze=start;P_.append((l,y,z));n=0
    while l<Lm and n<9000:
        n+=1;hit=None
        for al in range(0,104,4):
            dl=cos(np.radians(al))*.8;dy=dr*sin(np.radians(al))*.8 if al else -float(np.clip(y*.05,-.3,.3));z1=top(l+dl,y+dy)
            if abs(z1-z)<=.35*.8:hit=(al,dl,dy,z1);break
        if hit is None or (hit[0]>8 and abs(y+hit[2])>.3*LQ(k,l)[3] and (y*dr>0)):dr=-dr;ze=l;continue
        l+=hit[1];y+=hit[2];z=hit[3];P_.append((l,y,z));
    q=np.array(P_);g_=LQ(k,q[:,0]);xy=g_[:,:2]+g_[:,4:6]*q[:,1:2];xy=np.column_stack([gaussian_filter1d(xy[:,j],1.6,mode='nearest') for j in(0,1)]);S_=strip(np.column_stack([xy,q[:,2]+.25]),wd,'枝路'+k,'枝路',UPS if ze>start+30 else LOWS,lampd=30,lift=True);u0=np.linspace(0,1,len(q));Q=S_[0];u1=np.linspace(0,1,len(Q))
    d2,i2=cKDTree(xy).query(Q[:,:2]);LP[k]=np.column_stack([q[i2,0],q[i2,1],Q]);tz=np.array([top(v,0) for v in a[:,0]]);sl_=(tz[15:]-tz[:-15])/30.;st_=np.flatnonzero((sl_>.42)&(a[:-15,0]<Lm*.6));ze=float(a[st_[-1],0]+20) if len(st_) else 0.;ZE[k]=ze;print('枝路',k,'折着上到',round(ze),'到',round(l),'长',round(float(np.hypot(*np.diff(Q[:,:2],axis=0).T).sum())),'抬高最多',round(float((Q[:,2]-q[i2,2]).max()),1))
for k in 'BG':
    P,Rr=[(t[1],t[2]) for t in TUBE if t[0]==k+str(PRI[k][3][0])][0];b=int(np.argmax((P[:,2]-F>(440 if k=='G' else 520))&(np.hypot(P[:,0],P[:,1])>(190 if k=='G' else 110))));P,Rr=P[b:],Rr[b:];l=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];u=np.arange(0,l[-1],2.);a=np.column_stack([u]+[gaussian_filter1d(np.interp(u,l,v),2,mode='nearest') for v in(P[:,0],P[:,1],P[:,2],Rr*.95)]);d=np.gradient(a[:,1:3],axis=0);d/=np.hypot(*d.T)[:,None];LG[k]=np.column_stack([a,-d[:,1],d[:,0]])
    topgrid(k);ls,t_,Z,ex=TOPG[k];w_=np.flatnonzero((ex>30)&(ls<330));st=float(ls[w_[-1]]+6) if len(w_) else 0.;print('枝',k,'从',st,'高',(Z[::12,12]-F).round()[:26],'别的木头高出',ex[::12].round(1)[:26])
    zig(k,st);CL[k]=[ZE[k]+30,ZE[k]+175,ZE[k]+330]
SP=[0,0.,Counter()]
def sidepath(*a,**k):
    t=time.time();r=sidepath_(*a,**k);SP[0]+=1;SP[1]+=time.time()-t;SP[2]['ok' if r is not None else 'none']+=1
    if SP[0]%25==0:print('侧路次数',SP,flush=True)
    return r
def sidepath_(k,sg,l1,z1,way=0,gap=1.5,skipchk=False):
    # 从枝背的路,沿着侧面,走到 (l1, 侧面, z1)
    for D_ in list(range(12,120,9))+list(range(120,420,18)):
        for s_ in((way,) if way else (1,-1)):
            l0=l1-s_*D_
            if not ZE[k]+4<l0<LG[k][-1,0]*.74:SP[2]['c1']+=1;continue
            j=int(np.argmin(np.abs(LP[k][:,0]-l0)));y0=LP[k][j,1]*sg;z0=LP[k][j,4]
            if z0<z1:SP[2]['c2']+=1;continue
            n=max(int(D_/.7),20);t=np.linspace(0,1,n);l=l0+(l1-l0)*t;q=LQ(k,l);z=z0+(z1-z0)*t
            for _ in range(3):
                e=np.clip(z-q[:,2],0,q[:,3]);y=np.sqrt(np.maximum(q[:,3]**2-e**2,0))+gap*np.minimum(1,t*n/12);y=np.maximum(np.maximum.accumulate(y),y0);y=y0+(y-y0)*np.minimum(1,t*n/10);y=np.maximum(gaussian_filter1d(y,2.5,mode='nearest'),0);xy=q[:,:2]+q[:,4:6]*(sg*y)[:,None];u=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];z=z0+(z1-z0)*np.clip((u-1)/(u[-1]-2),0,1)
            if abs(z1-z0)>.355*(1.2*u[-1]-2):SP[2]['c3']+=1;continue
            X=np.column_stack([xy,z])
            if BODY and min(np.linalg.norm(X-b,axis=1).min()-w for b,w in BODY)<1.5:SP[2]['c4']+=1;continue
            e_=np.minimum(1,(n-1-np.arange(n))/5.)
            for _3 in range(3):
                for _ in range(14):
                    X=np.column_stack([q[:,:2]+q[:,4:6]*(sg*y)[:,None],z]);df=1.3-np.minimum(inbark(X+[0,0,1.1]),inbark(X+[0,0,2.]));m=(df>0)&(e_>=1);m[:3]=False
                    if not m.any():break
                    y=np.where(m,y+np.clip(df,.35,6),y)
                ii=np.arange(n);yc=(y[None,:]-.55*np.abs(ii[:,None]-ii[None,:])).max(1);y=np.where(e_>=1,np.maximum(gaussian_filter1d(yc,1.5,mode='nearest'),y),np.maximum(y,yc-(1-e_)*9));X=np.column_stack([q[:,:2]+q[:,4:6]*(sg*y)[:,None],z]);u=np.r_[0,np.cumsum(np.hypot(*np.diff(X[:,:2],axis=0).T))];z=z0+(z1-z0)*np.clip((u-1)/(u[-1]-2),0,1);X[:,2]=z
            y[:16]=np.minimum(y[:16],y0+.85*np.arange(16));X=np.column_stack([q[:,:2]+q[:,4:6]*(sg*y)[:,None],z]);bt=barktop(X[:26],cap=5.);X[:26,2]=np.maximum(X[:26,2],bt);X[:,2]=np.maximum.accumulate(X[::-1,2])[::-1]
            X[0]=LP[k][j,2:5];uu=np.r_[0,np.cumsum(np.hypot(*np.diff(X[:,:2],axis=0).T))];X[:,2]=np.minimum(X[:,2],z0+np.clip((uu-1.2)*.3,0,.6))
            if abs(z1-z0)>.355*(u[-1]-2):SP[2]['c5']+=1;continue
            if (inbark(X[3:-5]+[0,0,1.2])<.1).sum()>1 or np.hypot(*np.diff(X[:,:2],axis=0).T).max()>6:SP[2]['bur' if (inbark(X[3:-5]+[0,0,1.2])<.1).sum()>1 else 'jump']+=1;continue
            if BODY and min(np.linalg.norm(X-b,axis=1).min()-w for b,w in BODY)<2.6:SP[2]['c7']+=1;continue
            bad=False
            for Y in PATHS:
                if Y['kind'] not in('侧路','家路','木桥') or np.abs(Y['P']-X.mean(0)).min(0).max()>150:continue
                d,i=cKDTree(Y['P'][:,:2]).query(X[4:,:2])
                if ((d<2.6)&(np.abs(Y['P'][i,2]-X[4:,2])<2.8)).any():bad=True;break
            o_=cKDTree(LP[k][:,2:4]);d,i=o_.query(X[14:,:2])
            if bad or ((d<2.3)&(np.abs(LP[k][i,4]-X[14:,2])<2.8)).any():SP[2]['c8']+=1;continue
            return X
    return None
def drawside(X,nm,k):
    Q,N3,W,u=strip(X,1.7,nm,'侧路',UPS,rail=2,lampd=16,fix=False)
    for j in range(8,len(Q)-2,16):
        a=LG[k];i=int(np.argmin(np.hypot(*(a[:,1:3]-Q[j,:2]).T)));c=a[i,1:4];v=Q[j]-c;yy=np.hypot(*v[:2]);w_=v/np.linalg.norm(v);e=c+np.r_[v[:2]/max(yy,.1)*a[i,4]*.9,(-.2 if v[2]<a[i,4]*.5 else .3)*a[i,4]];tube(np.array([Q[j]-[0,0,.5],(Q[j]+e)/2-[0,0,.8],e]),[.22,.3,.5],5,0,'6b5136')
def bridge(a,b,w=1.6,nm='木桥'):
    ln=np.hypot(*(b-a)[:2]);n=max(int(ln/.6),8);x=np.linspace(0,1,n);d=(b-a)[:2]/max(ln,.1);nn=np.array([-d[1],d[0],0]);sl=abs(b[2]-a[2])/ln;sag=max(0,.012 if sl<.03 else 0);P=a+(b-a)*x[:,None]+nn*(np.sin(pi*x)*g.uniform(-.04,.04)*ln)[:,None]-np.array([0,0,1.])*(4*x*(1-x)*sag*ln)[:,None]
    Q,N3,W,u=strip(P,w,nm,'木桥',LOWS,rail=2,lampd=13,fix=False,skirt=.16)
    for s_ in(-1,1):tube((Q+N3*s_*w*.5-[0,0,.2])[::3],.13,4,0,'6b5136')
    BR.append(Q);return Q
def clearline(a,b,m=1.6,skip=3.,own=(),k=1.):
    kr=k
    ln=np.linalg.norm(b-a);n=max(int(ln/1.5),4);x=np.linspace(0,1,n);P=a+(b-a)*x[:,None]+[0,0,1.];k=(x*ln>skip)&((1-x)*ln>skip)
    if not k.any():return True
    if inwood(P[k],kr).min()<m:return False
    return all(np.linalg.norm(P[k]-q,axis=1).min()>w+1.5 for q,w in BODY if not any(np.linalg.norm(q-o)<1 for o in own))
def rim(H,q):
    v=q-H[2];n2=np.array([-H[5][1],H[5][0],0]);u=np.array([v@H[5]/H[3],v@n2/H[4]]);u/=max(np.hypot(*u),1e-6);return H[2]+H[5]*u[0]*H[3]*1.5+n2*u[1]*H[4]*1.55
STAIR={}
def hangjoin(H,k):
    # 先接旁边吊着的屋;附近没有,就从枝背绕一条路下来
    c=[]
    for H2 in HANG:
        if H2[0]!=H[0]:continue
        a,b=rim(H2,H[2]),rim(H,H2[2]);ln=np.hypot(*(b-a)[:2])
        if 9<ln<95 and abs(b[2]-a[2])<.28*(ln-4):c.append((ln,a,b,H2))
    for ln,a,b,H2 in sorted(c,key=lambda t:t[0])[:4]:
        if clearline(a,b,own=(H[2],H2[2])) and not any(crossb(a,b,q) for q in BR):JP[0]=b;return lambda:bridge(a,b)
    if len(STAIR.get(k,[]))>=3 or any(abs(H[1]-q)<110 for q in STAIR.get(k,[])):return None
    for sg in(1,-1):
        for l1 in(H[1]-18,H[1]+18,H[1]):
            X=sidepath(k,sg,l1,H[2][2]+2.)
            if X is None:continue
            e=X[-1];b=rim(H,e);ln=np.hypot(*(b-e)[:2])
            if ln>7 and 2.<.28*(ln-4) and clearline(e,b,own=(H[2],)):
                JP[0]=b
                def go():STAIR.setdefault(k,[]).append(H[1]);drawside(X,'绕到枝%s下面'%k,k);bridge(PATHS[-1]['P'][-1],b)
                return go
    return None
def crossb(a,b,q):
    n=max(int(np.linalg.norm(b-a)/2),3);P=(a+(b-a)*np.linspace(0,1,n)[:,None])[1:-1];d,i=cKDTree(q[:,:2]).query(P[:,:2]);m=np.minimum(np.linalg.norm(P-a,axis=1),np.linalg.norm(P-b,axis=1))>5;return bool(((d<2.4)&(np.abs(q[i,2]-P[:,2])<2.8)&m).any())
BR=[]
# 主路的最高处接到大枝:在木头碰不到的地方找最短的木桥
def overwood(P):
    # 一条线碰到木头的地方,抬到木头上面
    P=np.array(P,float);c=P.mean(0);R=np.hypot(*(P[:,:2]-c[:2]).T).max();W=WOODP[np.hypot(WOODP[:,0]-c[0],WOODP[:,1]-c[1])<WOODP[:,3]+R+3];d2=((P[:,None,:2]-W[None,:,:2])**2).sum(2);r2=(.95*W[:,3])**2;hh=np.sqrt(np.maximum(r2-d2,0));T_=W[None,:,2]+hh;B_=W[None,:,2]-hh;z=P[:,2].copy()
    for _ in range(20):
        m=(d2<r2)&(B_<z[:,None]+.3)&(T_+.2>z[:,None]+.01);n=np.where(m,T_+.2,-1e9).max(1);u_=n>z
        if not u_.any():break
        z[u_]=n[u_]
    P[:,2]=z;return P
def joinlimb(k,src,lim=190):
    A=[]
    for Y in PATHS:
        if Y['kind'] in src or Y['nm'] in src:
            f=flat_(Y['u'],Y['segs']);A+=[Y['P'][i]+0. for i in np.flatnonzero(f)[::3]]
    A=np.array(A);A=A[A[:,2]-F>380];q=LP[k];q=q[q[:,0]<ZE[k]+160][::3];B=q[:,2:5];d=np.linalg.norm(A[:,None,:2]-B[None,:,:2],axis=2);dz=np.abs(A[:,None,2]-B[None,:,2]);sc=np.where((dz<.3*d)&(d<lim),d+1.2*dz,1e9)
    for t in np.argsort(sc.ravel())[:90000:11]:
        i,j=np.unravel_index(t,sc.shape)
        if sc[i,j]>1e8:break
        a,b=A[i],B[j];ln=d[i,j]
        if ln<60:
            n=max(int(ln/.8),6);x=np.linspace(0,1,n);P=overwood(a+(b-a)*x[:,None]);P[0]=a;P[-1]=b;P[1:-1,2]=gaussian_filter1d(P[1:-1,2],1.5,mode='nearest');u=x*ln;z=maj(u,P[:,2],.36)
            if abs(z[0]-a[2])<.05 and abs(z[-1]-b[2])<.05 and (z-P[:,2]).max()<12:P[:,2]=z;strip(P,2.,'接到大枝'+k,'木桥',LOWS,lampd=12,fix=False);BR.append(PATHS[-1]['P']);print('大枝',k,'沿着木头接上 长',round(float(ln)),'高低差',round(float(dz[i,j])));return True
            continue
        if clearline(a,b,.35,5.,k=.95) and not any(crossb(a,b,Y['P']) for Y in PATHS if Y['kind'] in('主路','枝路')):bridge(a,b,2.,'接到大枝'+k);print('大枝',k,'接上了 桥长',round(float(d[i,j])),'高低差',round(float(dz[i,j])));return True
    t=int(np.argmin(sc));i,j=np.unravel_index(t,sc.shape);a,b=A[i],B[j];0 and print('试',(a-[0,0,F]).round(),(b-[0,0,F]).round(),inwood(a+(b-a)*np.linspace(0,1,12)[:,None]+[0,0,1.],.95).round(1));print('大枝',k,'接不上',float(sc.min()));return False
'''
R("HANG=[]\ndef onlimb",helpers+"HANG=[]\ndef onlimb")
R("HS={'B':['鸟食铺'],'E':['斗篷铺'],'D':['颜料铺'],'G':[],'A':[]}","_p=[Y for Y in PATHS if Y['nm']=='主路' and abs(Y['P'][-1,2]-F-540)<2][0]['P'][-1];_m=voxroute((-290,300,-240,300,F+530,F+640),[(_p,None)],{k:LP[k][0,2:5] for k in 'BG'},'接到大枝',2.,(2.1,15.));print('大枝没接上',_m)\nHS={'B':['鸟食铺','斗篷铺'],'G':['颜料铺']}")
cut("for k,cs2,pub in(('B',((.18","for k,P,Rr,L,cs2,pub in LM:\n    if pub:","""for k,cs2,pub in(('B',((.26,.3),(.46,.3),(.6,.15)),(('鸟信屋',1),('看云屋',2))),('G',((.25,.3),(.46,.3),(.62,.1)),(('守夜屋',2),))):
    a=LG[k];q=LQ(k,a[:,0]);P=np.column_stack([a[:,1:3],a[:,3]]);Rr=a[:,4]/.95;LM.append((k,P,Rr,a[:,0],cs2,pub))
""")
cut("    if pub:\n        for q in range(500):","    for nm in HS[k]:","""    for pb in pub or ():
        for q in range(900):
            if limbspot(P,Rr,L,np.clip(cs2[-1][0]+g.normal(0,.05)*(1+q/90),.05,.72)*L[-1],g.choice([-1,1]),'公共',pb[0],pb[1],'大枝'+k):break
        else:HS[k].append(pb[0])
""")
R("        for q in range(900):\n            l_=g.uniform(.05,.27)*L[-1];","        K_=k\n        for q in range(900):\n            l_=float(np.clip(g.choice(CL[k])+g.normal(0,35),12,L[-1]*.7));")
R("for q in range(400):\n        (k,P,Rr,L,_c,_p)","for q in range(500):\n        (k,P,Rr,L,_c,_p)")
R(",.04,.85)*L[-1]",",.04,.72)*L[-1]")
i=s.index("BR=[]\ndef bridge(a,b,w=1.5,sag=.07)");j=s.index("# 藤篮:老人和货物不用爬",i);s=s[:i]+"print('木桥',len(BR),'长',[round(float(np.linalg.norm(b[-1]-b[0]))) for b in BR],'吊着',len(HANG))\n"+s[j:]
R("print('屋',Counter(","print('太陡排不下',len(BAD),BAD[:12]);print('屋',Counter(")
R("'台阶':[(q+O3)[::3].round(1).tolist() for q in CLIMB],","'走法':[{'名':Y['nm'],'类':Y['kind'],'宽':round(Y['w'],2),**({'外边':(Y['out']+O3).round(2).tolist()} if 'out' in Y else {}),'中线':np.column_stack([Y['u'],Y['P']+O3]).round(2).tolist(),'段':[[round(float(a),2),round(float(b),2),round(float(p),3),round(float(q),3),int(n)] for a,b,p,q,n in Y['segs']]} for Y in PATHS],'台阶':[(q+O3)[::3].round(1).tolist() for q in CLIMB],")
R("        kd=str(g.choice(['枝背上','枝下面'],p=[.3,.7]))","        kd=str(g.choice(['枝背上','枝下面'],p=[.35,.65]));kd='枝背上' if len(HANG)>=33 else kd")

R("any(k!=i and np.linalg.norm(Q2[:,:2]-(o+nn*3.5)[:2],axis=1).min()<5.5 for k,Q2 in WALK.items()):return False","any(k!=i and np.linalg.norm(Q2[:,:2]-(o+nn*3.5)[:2],axis=1).min()<5.5 for k,Q2 in WALK.items()):return no('太挤')")
R("    else:print('根湾放不下',nm)","    else:print('根湾放不下',nm,dict(WHY))")

R("(Q[8:-10,:2]-b_).T)+4*np.maximum(0,8-(Q[8:-10,2]-ground(Q[8:-10,:2])))).min() for Q in WALK.values())","(q_-b_).T)).min() for q_ in TH.values())"); R("cand.append((min(m_,22)","cand.append((min(m_,17)")
R("cand=[]\nfor a in range(10,175,3)","cand=[];TH={}\nfor i,Q in WALK.items():\n    P,R_=RAD[i];r_=R_[cKDTree(P[:,:2]).query(Q[:,:2])[1]];k_=(r_>8.5)&(Q[:,2]-ground(Q[:,:2])>7);TH[i]=Q[k_,:2] if k_.any() else np.full((1,2),9e3)\nfor a in range(10,175,3)")
R(".min()<95];print('根湾旁的根'",".min()<130];print('根湾旁的根'")
R("<w*.6+w2+9 for q_,w2 in BODY)","<w*.6+w2+(5 if grp=='根湾' else 9) for q_,w2 in BODY)")
R("if np.hypot(*(Q[j,:2]-bay))<45+q*.09","if np.hypot(*(TH[i]-Q[j,:2]).T).min()<3 and np.hypot(*(Q[j,:2]-bay))<45+q*.05")
R("j=int(g.integers(8,len(WALK[i])-10));Q=WALK[i]\n","j=int(g.integers(8,len(WALK[i])-10)) if len(TH[i])<2 else int(np.argmin(np.hypot(*(WALK[i][:,:2]-TH[i][g.integers(len(TH[i]))]).T)));Q=WALK[i]\n")

R("for nm,cat,sz in Sx(('热汤小馆',1),","for nm,cat,sz in Sx(('橡果面包铺',2),)+Ux(('大桌屋',2),('跳舞屋',1),('玩具屋',2))+Sx(('热汤小馆',1),")
R("('果干坚果铺',0))+Ux(('大桌屋',2),('跳舞屋',1),('玩具屋',2)):","('果干坚果铺',0)):")
R("range(2500)","range(7000)")
R("print('缺',[n for","""for Y in PATHS:
    if Y['kind'] in('木桥','门前','台'):continue
    q=Y['P'];db=inbark(q+[0,0,1.2]);gd=q[:,2]-ground(q[:,:2]);k_=(db<-.1);f_=(db>8)&(gd>2.5)
    if k_.sum()*.6>1.5 or f_.sum()*.6>5:print('检查',Y['nm'],Y['kind'],'长',round(float(Y['u'][-1])),'埋',round(k_.sum()*.6,1),round(float(db.min()),1),'悬空',round(f_.sum()*.6,1),round(float(db.max())),(q[np.argmax(f_ if f_.any() else k_)]-[0,0,F]).round())
print('缺',[n for""")

R("    else:print('根湾放不下',nm,dict(WHY))","""    else:
        for q in range(22000):
            D2=DK[str(g.choice(['二段','背面低','木湾','过水','背面路']))] if q<7000 else DECKS[int(g.integers(len(DECKS)))];k=int(g.integers(4,D2.n-4));lv=0 if q%3==0 else g.uniform(7,14)*g.choice([-1,1],p=[.35,.65]);MIND[0]=None if q<1500 else 4.5
            if trunk(D2.name,float(D2.PH[k])+.31*lv,float(D2.HH[k])+lv,cat,nm,sz,3. if lv else 0.,5.):print('换地方',nm,D2.name);break
        else:print('根湾放不下',nm,dict(WHY))
        MIND[0]=None""")



R("Sx(('热汤小馆',1),('橡果面包铺',2),","Sx(('热汤小馆',1),")

R("shell(o,d,nn,[(L_*.56,W_*.6,-1.6,0,0)","shell(o,d,nn,[(L_*.52,W_*.55,-5.,0,0),(L_*.56,W_*.6,-1.6,0,0)")
