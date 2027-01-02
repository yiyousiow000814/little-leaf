for k_ in [k for k in OB if k[1]=='洞壁']:             # 洞壁两头贴齐洞口墙的背面，不伸进拱石里
    for a_ in OB[k_]:
        v_=a_[0]
        for p_ in(W,E):
            d_=(v_[:,0]+OX-p_.c[0])*p_.o[0]+(v_[:,2]+OZ-p_.c[1])*p_.o[1];t_=np.where((d_>-TH+.05)&(d_<2)&(np.hypot(v_[:,0]+OX-p_.c[0],v_[:,2]+OZ-p_.c[1])<11),d_+TH-.05,0);v_[:,0]-=t_*p_.o[0];v_[:,2]-=t_*p_.o[1]
# ================= 河岸的石边
jr=np.random.default_rng(12);rc=np.array(river.exterior.coords);BK=[]
for nm,xf in(('护岸_西岸',0),('护岸_东岸',1)):
    ln=[g for g in sh.get_parts(river.boundary.intersection(box(24985,7189,25060,7244)).simplify(.02)) if g.length>10] ;ln=sh.line_merge(sh.union_all(ln));ln=sorted([g for g in sh.get_parts(ln) if g.length>10],key=lambda g:g.centroid.x)[0 if xf==0 else -1];c=np.array(ln.coords);c=c if c[0,1]<c[-1,1] else c[::-1]
    for a,b in zip(c[:-1],c[1:]):
        Lk=np.hypot(*(b-a))
        if Lk<.3:continue
        u=(b-a)/Lk;n_=np.array([-u[1],u[0]]);n_=n_ if river.contains(Point((a+b)/2+n_)) else -n_;u3=np.cross(up,D3(n_));sg=1 if u3@D3(u)>0 else -1;fr=Fr(W3(a,0),u3);zA,zB=float(waterz(a[1])),float(waterz(b[1]));ashlar(nm,'石',Polygon([(0,zA-1.0),(sg*Lk,zB-1.0),(sg*Lk,zB+.56),(0,zA+.56)]).buffer(0),fr,ST,rh=.39,ln=(.8,1.5),depth=.06,rg=jr,z0=min(zA,zB)-1.0,bev=.02);t=0.
        while t<Lk-.01:
            l=min(jr.uniform(1.0,1.5),Lk-t);l=Lk-t if Lk-t-l<.5 else l;m=a+u*(t+l/2)-n_*.24;bx(nm,'石',W3(m,float(waterz(m[1]))+.66),D3(u),up,(l/2-.006,.10,.30),tone(CP,.035,jr),.024);t+=l
        V=[W3(a,zA-1),W3(b,zB-1),W3(b,zB+.75),W3(a,zA+.75)];quad(*V)
        BK.append((a,b,n_))
    for e in(c[0],c[-1]):
        z=float(waterz(e[1]))-1.
        for k in range(4):bx(nm,'石',W3(e,z+.24+k*.48),D3(u),up,(.45,.235,.45),tone(ST[k%5],.03,jr),.025)
        bx(nm,'石',W3(e,z+1.98),D3(u),up,(.52,.07,.52),tone(CP,.02,jr),.03)
def rock(ob,mat,c,r,col,rg):
    from scipy.spatial import ConvexHull
    P=rg.normal(size=(16,3));P/=np.linalg.norm(P,axis=1)[:,None];P*=rg.uniform(.82,1.08,(16,1))*np.array([1.,.62,.8]);P=P@np.linalg.qr(rg.normal(size=(3,3)))[0] if r<.12 else P;h=ConvexHull(P);F=h.simplices.copy();n=h.equations[:,:3];f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);s=(f*n).sum(1)<0;F[s]=F[s][:,::-1];add(ob,mat,np.array(c)+P*r,F,P[:,[0,2]]*r,col,smooth=True)
# 石边两头：散石接到原来的河岸
for a,b,n_ in BK[:0]:pass
for nm,xf in(('护岸_西岸',0),('护岸_东岸',1)):
    g=sorted([g for g in sh.get_parts(sh.line_merge(river.boundary.intersection(box(24980,7184,25062,7250)))) if g.length>10],key=lambda g:g.centroid.x)[0 if xf==0 else -1];c=np.array(g.coords);c=c if c[0,1]<c[-1,1] else c[::-1];g=LS(c)
    for t0,t1 in((0,5.2),(g.length-6,g.length)):
        for _ in range(26):p=np.array(g.interpolate(jr.uniform(t0,t1)).coords[0])+jr.normal(0,.5,2);r=jr.uniform(.22,.62);rock(nm,'石',W3(p,float(waterz(p[1]))+jr.uniform(-.15,.28)),r,tone(ST[int(jr.integers(5))],.05,jr)*.95,jr)
# ================= 洞外的排水沟：出了洞 7 米慢慢往外让开
drn=[]
for nm,T,x0,x1,side in(('水沟_西岸',S,PX0+.5,W.c[0]-.05,1),('水沟_东岸北',R,tR+.05,PX1-.5,-1),('水沟_东岸南',S,pe[0]+.05,25098.,1)):
    L,s=seg(T,x0,x1,1.);s=s if nm!='水沟_西岸' else s[-1]-s;o=2.29+1.25*ss(s/7.);d=np.gradient(L[:,:2],axis=0);d/=np.hypot(*d.T)[:,None];r=np.c_[-d[:,1],d[:,0]]*side;C=L[:,:2]+r*o[:,None];zf=L[:,2]-BED
    for i in range(len(C)-1):
        a,b=C[i],C[i+1];dd=(b-a)/np.hypot(*(b-a));rr_=np.array([-dd[1],dd[0]]);l=np.hypot(*(b-a))/2;z=(zf[i]+zf[i+1])/2
        for e in(-1,1):bx(nm,'石',W3((a+b)/2+rr_*e*.25,z-.10),D3(dd)*l+up*(zf[i+1]-zf[i])/2,up,(l-.006,.145,.08),tone('#c2b9a9',.035,jr),.015)
        bx(nm,'石',W3((a+b)/2,z-.27),D3(dd),up,(l+.01,.02,.18),tone('#8f887c',.03,jr),0)
    drn.append(LS(C).buffer(.27,cap_style=2))
    k=0 if nm!='水沟_西岸' else -1;q=C[k];dd=(C[1]-C[0]) if k==0 else (C[-1]-C[-2]);dd/=np.hypot(*dd);bx(nm,'石',W3(q,zf[k]-.45),D3(dd),up,(.75,.20,.42),hexs('#8f887c'),.01)
    # 沟底一点水
    sweep(nm,'水沟水',np.c_[C,zf],[(-.17,-.215),(.17,-.215)],hexs('#74837a'))
drn=sh.union_all(drn)
# ================= 小路
def smooth(c,n=2.5):g=LS(c);m=int(g.length/.4);q=np.array([g.interpolate(t).coords[0] for t in np.linspace(0,g.length,m)]);p=np.pad(q,((20,20),(0,0)),mode='reflect',reflect_type='odd');return gaussian_filter1d(p,n/.4,axis=0)[20:-20]
PW=smooth([(24976.5,7196.6),(24984,7201.5),(24991.5,7208.),(24995.6,7216),(24998.3,7224),(25001.3,7232.5)]);PE=smooth([(25030.5,7177.5),(25030.2,7186),(25031.3,7195),(25035.4,7206),(25038.6,7215),(25041.5,7224),(25043.4,7230)])
def wob(L,w,rg):
    d=np.gradient(L,axis=0);d/=np.hypot(*d.T)[:,None];r=np.c_[-d[:,1],d[:,0]];f=lambda:gaussian_filter1d(rg.normal(0,.35,len(L)+20),2.)[10:-10];return Polygon(np.r_[L+r*(w+f())[:,None],(L-r*(w+f())[:,None])[::-1]]).buffer(0)
pathp=[]
for L in(PW,PE):pathp.append(sh.union_all([wob(L,1.05,jr),Point(L[-1]).buffer(2.5)]).simplify(.03))
path=sh.union_all(pathp).intersection(PATCH).difference(river.buffer(.7))
# ================= 地面
ear=toe.buffer(-.55);c=sh.get_coordinates(sh.segmentize(ear,.6))
def wobble(g,a,rg):
    o=[]
    for q in sh.get_parts(sh.segmentize(g,.7)):
        e=sh.get_coordinates(q.exterior)[:-1];f=gaussian_filter1d(rg.normal(0,a*2.5,len(e)),1.6,mode='wrap');i=inset(fix(e),0.0);nn=inset(fix(e),1.)-fix(e);o.append(Polygon(fix(e)+nn*f[:,None]).buffer(0))
    return sh.union_all(o)
ear=wobble(ear,.16,jr).intersection(PATCH);solid=[]
for p in(W,E):solid.append(Polygon([p.xy(p.a-.2,.0),p.xy(p.b+.2,.0),p.xy(p.b+.2,-TH+.05),p.xy(p.a-.2,-TH+.05)]))
front2=sh.union_all([Polygon([g[0]['o'],g[0]['tip'],g[1]['tip'],g[1]['o']]) for g in((WG[0],WG[1]),(WG[2],WG[3]))])
ear=ear.union(front2).buffer(0);ear=ear.buffer(2.2).buffer(-2.2).difference(sh.union_all([Polygon([w['o'],w['tip'],w['tip']-w['n']*3,w['o']-w['n']*3]) for w in WG]+[Polygon([p.xy(p.a-9,-.0),p.xy(p.b+9,-.0),p.xy(p.b+9,-9),p.xy(p.a-9,-9)]) for p in(W,E)])).difference(drn)
front2=front2.buffer(0)
rg_=[river.intersection(PATCH),front2,ear,path,drn.intersection(PATCH)]
lines=sh.union_all([sh.segmentize(g.boundary,.7) for g in(PATCH,*rg_)],grid_size=.004);sg=[];pt_={};PV=[]
def vid(p):
    k_=(round(p[0],3),round(p[1],3))
    if k_ not in pt_:pt_[k_]=len(PV);PV.append(p)
    return pt_[k_]
for g in sh.get_parts(lines):
    q=sh.get_coordinates(g)
    for a,b in zip(q[:-1],q[1:]):
        i,j=vid(a),vid(b)
        if i!=j:sg.append((i,j))
T_=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),'pq22a.55');V2=T_['vertices']+[OX,OZ];F2=T_['triangles'];cen=V2[F2].mean(1);pc=sh.points(cen)
ok=sh.contains_properly(PATCH,pc)&~sh.contains_properly(drn,pc);F2,cen,pc=F2[ok],cen[ok],pc[ok];cr=(V2[F2[:,1]]-V2[F2[:,0]]);ce_=(V2[F2[:,2]]-V2[F2[:,0]]);fl=cr[:,0]*ce_[:,1]-cr[:,1]*ce_[:,0]>0;F2[fl]=F2[fl][:,::-1]
isr=sh.contains_xy(river,cen);isf=sh.contains_xy(front2,cen);isp=sh.contains_xy(path,cen)&~isr;ise=(sh.contains_xy(ear,cen)|isf)&~isr;isg=~(isr|isp|ise)
nz=np.random.default_rng(1)
def noise(x,y,s,sd):
    q=np.random.default_rng(sd).normal(size=(160,160));q=gaussian_filter(q,1.,mode='wrap');q/=q.std();return map_coordinates(q,[np.mod(y/s,160),np.mod(x/s,160)],order=1,mode='wrap')
zt_,zf_,zb_=top(V2[:,0],V2[:,1]),frt(V2[:,0],V2[:,1]),bedf(V2[:,0],V2[:,1]);tipl=sh.union_all([LS([WG[0]['tip'],WG[1]['tip']]),LS([WG[2]['tip'],WG[3]['tip']])]);nt=sh.distance(tipl,sh.points(V2));wt_=ss(nt/2.5);pass
zb_=zb_+.05*noise(V2[:,0],V2[:,1],.8,3)
GM='#899e5c';G1,G2,G3=hexs('#7b9353'),hexs('#96a865'),hexs('#b8ae72');br=noise(V2[:,0],V2[:,1],3.4,5);sm_=noise(V2[:,0],V2[:,1],1.1,6);big=noise(V2[:,0],V2[:,1],9.,7);t=np.clip(.5+.30*br+.16*sm_,0,1)[:,None];cg=G1*(1-t)+G2*t;t=np.clip(.55*big+.25*br-.35,0,.55)[:,None];cg=cg*(1-t)+G3*t
n_e=noise(V2[:,0],V2[:,1],1.3,8)[:,None];ce2=hexs(EARTH)*(1+.035*n_e+.03*br[:,None]);cp=hexs(PATHC)*(1+.03*n_e);cb=hexs('#8d9082')*(1+.06*n_e+.05*br[:,None])
Gz={}
for nm,mk_,z,col,mat in(('地面_坡和草地',isg,zt_,cg,'草地'),('地面_路堑的土',ise&~isf,zt_,ce2,'土'),('地面_洞口前的土',isf,zf_,ce2,'土'),('地面_河边小路',isp,zt_,cp,'土'),('河床',isr,zb_,cb,'河床')):
    V=np.c_[V2[:,0]-OX,z,V2[:,1]-OZ];add(nm,mat,V,F2[mk_],V[:,[0,2]]/2.4,np.clip(col,0,1),smooth=True);col3(V,F2[mk_]);Gz[nm]=(V,F2[mk_])
for g in sh.get_parts(river.buffer(.22,join_style=2).boundary.intersection(PATCH)):          # 河边：从岸顶到河底的一条边，护岸两头也不露空
    if g.length<1:continue
    e=sh.get_coordinates(sh.segmentize(g,.6));z1=top(e[:,0],e[:,1]);z0=waterz(e[:,1])-1.4;V=np.r_[np.c_[e[:,0]-OX,z1,e[:,1]-OZ],np.c_[e[:,0]-OX,z0,e[:,1]-OZ]];n=len(e);F=[(i,i+1,i+1+n) for i in range(n-1)]+[(i,i+1+n,i+n) for i in range(n-1)];add('地面_坡和草地','土',V,F+[f[::-1] for f in F],np.c_[np.r_[np.arange(n),np.arange(n)]*.25,V[:,1]/2.4],hexs('#9a8f74'))
# 四周往下接一条边，跟老地面相接不露缝
e=sh.get_coordinates(sh.segmentize(PATCH.exterior,1.));z=top(e[:,0],e[:,1]);V=np.r_[np.c_[e[:,0]-OX,z+.0,e[:,1]-OZ],np.c_[e[:,0]-OX,z-1.2,e[:,1]-OZ]];n=len(e);F=[(i,i+1,i+1+n) for i in range(n-1)]+[(i,i+1+n,i+n) for i in range(n-1)];add('地面_坡和草地','草地',V,F+[f[::-1] for f in F],V[:,[0,2]]/2.4,hexs(GM))
gnd=lambda x,y:float(frt(x,y)) if front2.contains(Point(x,y)) else float(top(x,y))
# ================= 栏杆：沿着洞口顶和河边小路，一直接到两头
def railing(nm,L,h=1.08,sp=2.2):
    L=np.array(L);g=LS(L);n=max(1,int(round(g.length/sp)));cs=[0.];Lc=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))];T=np.linspace(0,g.length,n+1);P=[]
    for t in T:p=np.array(g.interpolate(t).coords[0]);P.append(W3(p,gnd(*p)))
    P=np.array(P);P[1:-1,1]=.5*P[1:-1,1]+.25*(P[:-2,1]+P[2:,1]);IR=hexs(IRON)
    for i,p in enumerate(P):
        bx(nm,'铁',p+up*(h/2-.06),(1,0,0) if len(P)<2 else P[min(i+1,n)]-P[max(i-1,0)],up,(.032,h/2+.08,.032),IR,.006);bx(nm,'铁',p+up*(h+.035),(1,0,0) if len(P)<2 else P[min(i+1,n)]-P[max(i-1,0)],up,(.044,.018,.044),IR*1.05,.008);bx(nm,'石',p-up*.02,(1,0,0) if len(P)<2 else P[min(i+1,n)]-P[max(i-1,0)],up,(.13,.09,.13),tone(CP,.03),.02)
    for a,b in zip(P[:-1],P[1:]):
        bar(nm,'铁',a+up*(h-.02),b+up*(h-.02),.052,.034,IR,.008);bar(nm,'铁',a+up*(h-.17),b+up*(h-.17),.03,.024,IR,.005);bar(nm,'铁',a+up*.13,b+up*.13,.034,.026,IR,.005);l=np.linalg.norm(b-a);m=max(2,int(round(l/.135)))
        for k in range(1,m):q=a+(b-a)*k/m;tube(nm,'铁',[q+up*.13,q+up*(h-.17)],.0085,IR*.97,6,False)
        quad(a,b,b+up*h,a+up*h)
def railend(nm,p,c):pass
d_=lambda L,k,o:(lambda e:L[k]+np.array([-e[1],e[0]])*o)((L[min(k+1,len(L)-1)]-L[k-1])/np.hypot(*(L[min(k+1,len(L)-1)]-L[k-1])))
U0=-1.14
for p,L,nm,side in((W,PW,'栏杆_西岸',1),(E,PE,'栏杆_东岸',-1)):
    i0=np.argmin(np.hypot(*(L-p.xy(p.a if p is E else p.b,U0)).T));A1=[d_(L,k,side*1.55) for k in range(4,len(L)-1,5)];A1=np.array(A1);q0,q1=p.xy(p.a,U0),p.xy(p.b,U0);qs=[q0,q1] if q0[1]<q1[1] else [q1,q0]
    h1=[v for v in A1 if v[1]<qs[0][1]-3.2];h2=[v for v in A1 if v[1]>qs[1][1]+3.2];c=np.r_[np.array(h1).reshape(-1,2),[qs[0]],[qs[1]],np.array(h2).reshape(-1,2)];railing(nm,c)
    # 尽头的小平台：河边一侧也有一段栏杆
    e=L[-1];v=L[-1]-L[-4];v/=np.hypot(*v);r_=np.array([-v[1],v[0]])*(-side);an=np.linspace(-1.9,1.35,9);railing(nm,[e+2.35*(v*np.cos(t)+r_*(-np.sin(t))) for t in an][::1])
    # 长椅，背对铁路看河
    be=e+v*.3-r_*1.25;zz=gnd(*be)+.02;f=D3(r_);sd=D3(v)
    for h in(0,1,2,3):bx('长椅','木',W3(be,zz+.44)+f*(-.17+.115*h),sd,up,(.80,.016,.05),tone('#a07a52',.04),.008)
    for h in(0,1,2):bx('长椅','木',W3(be,zz+.60+.115*h)-f*(.235+.035*h),sd,up+-f*.3,(.80,.045,.014),tone('#a07a52',.04),.008)
    for q in(-.62,.62):
        o=W3(be,zz)+sd*q;tube('长椅','铁',[o+f*.2,o+f*.2+up*.42,o-f*.2+up*.42,o-f*.34+up*.90],.018,hexs(DARK),7);tube('长椅','铁',[o-f*.2+up*.42,o-f*.26],.018,hexs(DARK),7)
# ================= 电线杆
WIR=[];PO=[]
def pole(c,zg,arms,dd):
    PO.append((c[0],c[1],zg));nm='接触网';b=W3(c,zg);bx(nm,'混凝土',b+up*.06,D3(dd),up,(.34,.36,.34),hexs(CON),.03);tube(nm,'铁',[b+up*.3,b+up*7.1,b+up*7.16],[.125,.095,.05],hexs(POLE),10)
    for t,tz in arms:
        t3=W3(t,tz);h=t3-b;h[1]=0;L_=np.linalg.norm(h);h/=L_;y=tz-b[1];a=b+up*(y+6.35);e=b+h*(L_-.15)+up*(y+6.35);tube(nm,'铁',[a,e],.028,hexs(POLE),8);tube(nm,'铁',[b+up*(y+5.55),b+h*(L_*.62)+up*(y+6.33)],.022,hexs(POLE),8);m=b+h*(L_*.8)+up*(y+6.33);tube(nm,'瓷',[m,m-up*.05,m-up*.1,m-up*.15,m-up*.2],[.03,.065,.035,.065,.03],hexs('#e7e2d6'),10);tube(nm,'铁',[m-up*.2,m-up*.42,t3+up*5.52],.012,hexs(POLE),6)
xp=25057.;y1,y2=at(R,xp)[0],at(S,xp)[0];m=(y1[:2]+y2[:2])/2;pole(m,float(top(*m)),[(y1[:2],y1[2]),(y2[:2],y2[2])],np.array([1,0]))
xq=25099.5;q=at(R,xq)[0];m=q[:2]-[0,2.85];pole(m,float(top(*m)),[(q[:2],q[2])],np.array([1,0]))
q=at(S,24975.)[0];d9=at(S,24975.)[1];qa=at(A,24975.)[0];m=q[:2]+np.array([-d9[1],d9[0]])*2.84;pole(m,float(top(*m)),[(q[:2],q[2])],d9)
def wire(P,r=.008):tube('接触线','铁',P,r,hexs(WIRE),5,False)
for T,xa,xb,h0,h1 in((S,W.c[0],pe[0],5.1,5.1),(R,24986.,tR,5.1,5.1),(R,tR,xp,5.1,5.5),(R,xp,xq,5.5,5.5),(R,xq,PX1,5.5,5.5),(S,pe[0],xp,5.1,5.5),(S,xp,25097,5.5,5.5),(S,24975.,W.c[0],5.5,5.1),(S,PX0,24975.,5.5,5.5)):
    L,s=seg(T,xa,xb,2.);f=s/s[-1];wire([W3(q[:2],q[2]+h0+(h1-h0)*u_) for q,u_ in zip(L,f)],.009)
def mess(a,b,n=14,sag=.35):t=np.linspace(0,1,n);P=a+(b-a)*t[:,None];P[:,1]-=sag*4*t*(1-t);wire(P,.007);return P
for T,p,s_ in((R,E,sR),(S,E,sS),(S,W,0.)):
    a=W3(p.xy(s_,.16),p.rail+7.15);x=xp if p is E else 24975.;q=at(T,x)[0];b=W3(q[:2],q[2]+6.38);P=mess(a,b);bx('接触网','铁',a-D3(p.o)*.05,D3(p.r),up,(.11,.16,.02),hexs(DARK),.005);tube('接触网','瓷',[a+(b-a)*t for t in(.01,.02,.03,.04,.05)],[.03,.06,.03,.06,.03],hexs('#e7e2d6'),8)
q=at(R,xp)[0];q2=at(R,xq)[0];mess(W3(q[:2],q[2]+6.38),W3(q2[:2],q2[2]+6.38),20,.5)
# ================= 藤、灌木
def leafy(ob,P,N_,size,cols,rg,star=True):
    V=[];F=[];C=[];NN=[]
    for p,n_ in zip(P,N_):
        n_=n_/np.linalg.norm(n_);j=n_+rg.normal(0,.38,3);j/=np.linalg.norm(j);a=np.cross(j,[.3,1.,.2]);a/=np.linalg.norm(a);b=np.cross(j,a);t=rg.uniform(0,6.28);a,b=a*np.cos(t)+b*np.sin(t),-a*np.sin(t)+b*np.cos(t);s=size*rg.uniform(.7,1.25);o=len(V)
        q=[(0,-.5),(.5,-.1),(.22,.18),(0,.62),(-.22,.18),(-.5,-.1)] if star else [(0,-.5),(.3,0),(0,.55),(-.3,0)];V+=[p+(a*x+b*y+j*.10*(abs(x)))*s for x,y in q];F+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+5)] if star else [(o,o+1,o+2),(o,o+2,o+3)];c=cols[int(rg.integers(len(cols)))];c=tone(c,.06,rg);C+=[c]*len(q);NN+=[n_]*len(q)
    add(ob,'叶',V,F,None,np.array(C),N=np.array(NN))
IV=['#6f8f45','#7fa04d','#5f7f40','#8fa551','#a8552f','#b9663a']
def ivy(p,s0,z0,wd,drop,n,rg):     # 从墙顶挂下来的爬山虎
    P=[];N_=[]
    while len(P)<n:
        x=rg.uniform(-1,1);y=rg.uniform(0,1);e=(1-.75*y**1.3)*(.72+.28*np.sin(x*5+y*7));
        if abs(x)<e:P.append(W3(p.xy(s0+x*wd,.0),z0-y*drop)+D3(p.o)*(rg.uniform(.05,.20)+.10*(1-y)));N_.append(D3(p.o)+up*.35)
    leafy('藤_'+p.nm,P,N_,.17,IV,rg)
    T=[]
    for k in range(5):
        x=rg.uniform(-.6,.6)*wd;q=[W3(p.xy(s0+x*(1-.5*t)+.10*np.sin(t*6+k),.035),z0-t*drop*.9) for t in np.linspace(0,1,9)];tube('藤_'+p.nm,'木',q,np.linspace(.022,.006,9),hexs('#6b5138'),5)
jr=np.random.default_rng(77);ivy(E,E.b-1.25,COP+.05,1.25,3.5,900,jr);ivy(E,E.a+.35,COP+.5,.55,1.7,260,jr);ivy(W,W.b-.95,COP+.05,1.05,2.9,620,jr);ivy(W,W.a+.35,COP+.45,.5,1.5,220,jr)
BU=['#7d9a4c','#8dab57','#6f8c45','#9db45f']
def bush(c,r,rg):
    P=[];N_=[]
    for _ in range(int(420*r*r/.3)):
        v=rg.normal(size=3);v/=np.linalg.norm(v);v[1]=abs(v[1])*.9-.12;k=1+.14*np.sin(v[0]*5+c[0])+.1*np.sin(v[2]*6);P.append(c+v*np.array([r,r*.78,r])*k*rg.uniform(.78,1.));N_.append(v+up*.25)
    leafy('灌木',P,N_,.15,BU,rg,False);rock('灌木','叶',c+up*r*.2,r*.72,hexs('#5d7539'),rg)
for x,y,r in((25061,7193.2,.75),(25063.4,7191.9,.55),(25069,7192.6,.6),(25060.5,7224.5,.7),(25066,7219.8,.5),(25075,7217.9,.65),(24972,7213.9,.55),(24966,7212.6,.7),(24976.8,7234.3,.7),(24973.6,7234.9,.5),(24962,7236.5,.65),(25083,7191,.6)):bush(W3((x,y),gnd(x,y)+.05),r,jr)
# ================= 草丛、落叶（重复件）
V,F=Gz['地面_坡和草地'];c=V[F].mean(1);ar=.5*np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);cx=c[:,0]+OX;cy=c[:,2]+OZ;n_=ar*4.6*np.clip(.5+.55*noise(cx,cy,2.6,21),.05,1.6);jr=np.random.default_rng(6)
bnk=sh.distance(river,sh.points(cx,cy))
wgd=sh.distance(sh.union_all([LS([w['o'],w['tip']]) for w in WG]+[LS([p.xy(p.a-.5,-.45),p.xy(p.b+.5,-.45)]) for p in(W,E)]),sh.points(cx,cy))
for i in range(len(F)):
    if bnk[i]<.75 or wgd[i]<1.1:continue
    for _ in range(int(jr.poisson(n_[i]))):
        a,b=jr.uniform(size=2);a,b=(1-a,1-b) if a+b>1 else (a,b);p=V[F[i,0]]*(1-a-b)+V[F[i,1]]*a+V[F[i,2]]*b;col=cg[F[i,0]];INST.append((1,p[0],p[1]-.01,p[2],jr.uniform(0,6.28),jr.uniform(.9,1.6),jr.uniform(.6,1.3),*np.clip(col*jr.uniform(.97,1.08),0,1)))
MAP=[(24998,7211),(25031.7,7218.8),(25027.9,7209.1),(25022.4,7195.1),(24992.1,7195.8),(25018.8,7185.9)];LF=['#c8452b','#d9642f','#b93a28','#e0893a','#cf5230']
for mx,my in MAP:
    for _ in range(190):
        q=np.array([mx,my])+jr.normal(0,2.6,2)
        if river.distance(Point(q))<.1 or not PATCH.contains(Point(q)) or front2.contains(Point(q)):continue
        INST.append((2,q[0]-OX,gnd(*q)+.045,q[1]-OZ,jr.uniform(0,6.28),jr.uniform(.075,.12),jr.uniform(-.3,.3),*tone(LF[int(jr.integers(5))],.05,jr)))
m_=ar*1.7*np.clip(noise(cx,cy,3.4,77)*1.5-.35,0,1.4)          # 风吹到坡上的落叶，一片一片聚着
for i in range(len(F)):
    for _ in range(int(jr.poisson(m_[i]))):
        a,b=jr.uniform(size=2);a,b=(1-a,1-b) if a+b>1 else (a,b);p=V[F[i,0]]*(1-a-b)+V[F[i,1]]*a+V[F[i,2]]*b
        INST.append((2,p[0],p[1]+.05,p[2],jr.uniform(0,6.28),jr.uniform(.12,.19),jr.uniform(-.3,.3),*tone(LF[int(jr.integers(5))],.05,jr)))
# ================= 明暗：挡光（AO）、天光能照到多深、灯照到多亮
import embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
skip=('挡光壳',);tris=np.concatenate([np.concatenate([a[0] for a in v]).reshape(-1,3,3) for k_,v in OB.items() if k_[0] not in skip and k_[1] not in('叶','灯罩') and not k_[0].startswith(('藤','灌木'))]).astype(np.float32);print('三角形',len(tris));sc=rts.EmbreeScene();TriangleMesh(sc,tris)
LPOS={};[LPOS.setdefault(l['线'],[]).append((np.array(l['位置'])-[OX,0,OZ],np.array(l['朝']))) for l in LAMPS]
g_=np.arange(28);ph=g_*2.39996;ct=np.sqrt(1-(g_+.5)/28);st_=np.sqrt(1-ct*ct);HEM=np.c_[st_*np.cos(ph),st_*np.sin(ph),ct]
def bake(P,N,ob):
    key=np.round(np.c_[P,N],3);_,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();p,n=P[ix],N[ix];t=np.cross(n,np.where(np.abs(n[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]));t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None];b=np.cross(n,t);ao=np.zeros(len(p))
    for h in HEM:
        d=(t*h[0]+b*h[1]+n*h[2]).astype(np.float32);o=(p+n*.02).astype(np.float32);ds=sc.run(o,d,np.full(len(p),2.6,np.float32),query='DISTANCE');ao+=np.clip(ds/2.6,0,1)
    ao=(ao/len(HEM))**.9
    # 离洞口多深
    day=np.ones(len(p));lam=np.zeros(len(p));X_,Y_=p[:,0]+OX,p[:,2]+OZ
    for nm,L0,xa,xb,side in GL:
        q=np.c_[X_,Y_];f,_,i=off(q,L0);h=p[:,1]-L0[i,2];sW=(q-W.c)@-W.o;sE=(q-E.c)@-E.o;ins_=(np.abs(f)<RI+1.05)&(h<SPR+RI+.06)&(h>-1.2)&((X_>(24960 if nm[0]=='下' else 24985.9))&(X_<25070));dp=np.minimum(sE,sW if nm[0]=='下' else 99.);ins_&=dp>0.02
        dv=np.exp(-np.maximum(dp-.2,0)/4.2);day=np.where(ins_,np.minimum(day,dv),day);l=np.zeros(len(p))
        for c_,fw in LPOS[nm]:
            v=c_+fw*.05-p;r=np.linalg.norm(v,axis=1);cs=np.clip((v*n).sum(1)/np.maximum(r,.05)*.72+.28,0,1);l+=cs/(1+(r/1.75)**2)*np.clip(1-(r/13.)**4,0,1)**2
        lam=np.where(ins_,l,lam)
    if ob.startswith(('地面_坡','地面_河','地面_路','河床','栏杆','护岸')):day[:]=1;lam[:]=0
    return ao[inv],day[inv],lam[inv]
FILES=dict(洞口和翼墙=('洞口','翼墙'),洞身=('下行线_洞身','环线_洞身'),轨道=('轨道','扳道器','接触网','接触线'),地面和河岸=('地面','河床','护岸','水沟','栏杆','长椅'),藤和灌木=('藤','灌木'),挡光壳=('挡光壳',))
tot={}
for fn,pre in FILES.items():
    o={}
    for (ob,mat),v in OB.items():
        if not ob.startswith(pre):continue
        P,N,U,C=[np.concatenate([a[i] for a in v]) for i in range(4)]
        if mat in('叶',):_,day,lam=bake(P,N,ob) if 0 else (0,np.ones(len(P)),np.zeros(len(P)));ao=np.ones(len(P))
        elif mat=='影':ao,day,lam=np.ones((3,len(P)))
        else:ao,day,lam=bake(P,N,ob)
        o.setdefault(ob,{})[mat]=(P,N,U,np.c_[np.clip(lam/1.6,0,1),day],np.c_[C,ao]);tot[ob]=tot.get(ob,0)+len(P)//3
    save(OUT+fn+'.glb',o,None);print(fn,os.path.getsize(OUT+fn+'.glb')//1024,'KB',flush=True)
V=np.concatenate(K['v']).astype(np.float32);V.tofile(OUT+'碰撞.bin');IA=np.array(INST);q=IA[:,0]==0;ex=np.c_[np.zeros(len(IA)),np.ones(len(IA))];a_,d_y,l_m=bake(IA[q,1:4]+[0,.03,0],np.tile([0.,1,0],(q.sum(),1)),'石子');ex[q]=np.c_[np.clip(l_m/1.6,0,1),d_y];np.c_[IA,ex].astype(np.float32).tofile(OUT+'重复件.bin')
json.dump(dict(灯=LAMPS,一共=len(LAMPS)),open(OUT+'灯.json','w'),ensure_ascii=False,indent=1);print(tot,'重复件',len(INST),'碰撞',len(V)//3)
json.dump(dict(范围=[[round(a,2) for a in p] for p in PATCH.exterior.coords]),open(OUT+'挖掉老地面的范围.json','w'),ensure_ascii=False)

np.savez(OUT+'高.npz',z=GZ_.astype(np.float32),ox=ox,oy=oy)

# ================= 查：火车过得去吗（车身半宽 1.75 米、轨面上 0.25 到 4.7 米里面不能有东西）
bad={}
for (ob,mat),v in OB.items():
    if ob in('挡光壳','接触网') and mat=='影':continue
    P=np.concatenate([a[0] for a in v]);q=np.c_[P[:,0]+OX,P[:,2]+OZ]
    for nm,T in TR_:
        x0,x1=PX[nm];k=(q[:,0]>x0)&(q[:,0]<x1)
        if k.any():
            f,nr,i=off(q[k],T);h=P[k,1]-T[i,2];m=nr&(np.abs(f)<1.75)&(h>.25)&(h<4.7)
            if m.any():bad[(ob,nm)]=(int(m.sum()),np.round(q[k][m][:2],1).tolist())
print('挡住火车的东西',bad)

json.dump(dict(西岸洞口=dict(中心=W.c.tolist(),朝外=W.o.tolist(),左端=W.a,右端=W.b,轨面高=float(W.rail),压顶顶=COP),东岸洞口=dict(中心=E.c.tolist(),朝外=E.o.tolist(),左端=float(E.a),右端=float(E.b),两个洞=[[float(a),float(b)] for a,b in E.cs],压顶顶=COP),翼墙=[dict(在=w['por'].nm,起点=w['o'].tolist(),终点=w['tip'].tolist(),起点顶高=w['z0'],终点顶高=w['z1'],长=w['L']) for w in WG],轨道中线={k:np.round(seg(T,*PX[k],2.)[0],3).tolist() for k,T in TR_},小路=[np.round(PW[::4],2).tolist(),np.round(PE[::4],2).tolist()],电线杆=[[round(float(v),2) for v in m_] for m_ in PO]),open(OUT+'尺寸和位置.json','w'),ensure_ascii=False,indent=1)
