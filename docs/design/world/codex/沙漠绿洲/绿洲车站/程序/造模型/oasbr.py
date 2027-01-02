# 绿洲车站的土桥：厚土墙、大圆拱、木格窗；楼梯是实心的土台阶，上半段下面开一个大拱；电梯在小土塔里
from shapely.geometry import Polygon as PG_,box as bx_
from shapely import constrained_delaunay_triangles as CDT_
_sv=(W,GL,WD);W=mesh('bridge');GL=mesh('bglass','glass');WD=mesh('bwood')
BY=5.45;BX0,BX1=42.1,45.85;BZ0,BZ1=-34.7,-.05;TH=.40;SZ=[(-1.95,2.4),(-14.2,3.0),(-31.9,2.8)];LZ=[-1.75,-14.2,-31.9]
exec(open('/tmp/t/liftdoor.py').read().replace('met*.92','RVC'));RVC=ADC*1.02;OPEN=float(__import__('os').environ.get('DOOR','0'));MIR=int(__import__('os').environ.get('MIR','0'));LFD['MIR']=MIR
def slab(m,poly,put,t0,t1,c,nrm,r=.045,sharp=None,far=()):          # 一块有洞的厚墙；put(u,h,t)。边都有很小的圆角，大小沿着边轻轻变，不会齐得像刀切；far = 不要圆角的那一面（-1 或 1）
    S_=lambda a,b,s:r<=0 or s in far or (a[1]<-.2 and b[1]<-.2) or bool(sharp and sharp(a,b,s))
    for p in getattr(poly,'geoms',[poly]):
        p=PG_(p.exterior.coords,[i.coords for i in p.interiors]).simplify(1e-4);rings=[]
        for q,inner in [(p.exterior,0)]+[(i,1) for i in p.interiors]:
            C=[np.array(v) for v in q.coords][:-1]
            if q.is_ccw==bool(inner):C=C[::-1]          # 外圈逆时针、洞顺时针：里面永远在左边
            D_=[]
            for a,b_ in zip(C,C[1:]+C[:1]):
                L=np.hypot(*(b_-a));n=max(1,int(L/.55)) if r>0 else 1;D_+=[a+(b_-a)*k/n for k in range(n)]
            rings.append(D_)
        ins={-1:[],1:[]}
        for C in rings:
            N=len(C);E=[C[(i+1)%N]-C[i] for i in range(N)];LN=[max(np.hypot(*e),1e-9) for e in E];I=[np.array([-e[1],e[0]])/l for e,l in zip(E,LN)]
            rv=[r*(1+.22*math.sin(2.3*v[0]+1.1)+.16*math.sin(3.7*v[1]+2.9*v[0])) for v in C]
            for t,s in((t0,-1),(t1,1)):
                sh=[S_(C[i],C[(i+1)%N],s) for i in range(N)];mv=[]
                for i in range(N):
                    a,b_=I[i-1]*(0 if sh[i-1] else 1),I[i]*(0 if sh[i] else 1)
                    if sh[i-1] and sh[i]:mv.append(np.zeros(2));continue
                    if sh[i-1] or sh[i]:n_=I[i] if sh[i-1] else I[i-1];e=-E[i-1]/LN[i-1] if sh[i-1] else E[i]/LN[i];k=e@n_;mv.append(e/k if k>.3 else n_);continue
                    mt=a+b_;k=1+a@b_;mv.append(mt/max(k,.45))
                ins[s].append([v+w*q for v,w,q in zip(C,mv,rv)])
                K=3;TH_=np.linspace(0,PI/2,K+1)
                for i in range(N):
                    j_=(i+1)%N
                    if sh[i]:continue
                    en=-I[i]
                    for a0,a1 in zip(TH_,TH_[1:]):
                        V=lambda w,a:put(*(C[w]+mv[w]*rv[w]*(1-math.cos(a))),t-s*rv[w]*(1-math.sin(a)));NN=lambda a:unit((put(*en,0)-put(0,0,0))*math.cos(a)+nrm*s*math.sin(a));m.quad([V(i,a0),V(j_,a0),V(j_,a1),V(i,a1)],c,.2,[NN(a0),NN(a0),NN(a1),NN(a1)])
                if s<0:low_=[0 if x else 1 for x in sh]
                else:
                    for i in range(N):
                        j_=(i+1)%N;en=-I[i];n=unit(put(*en,0)-put(0,0,0));A0=lambda w:t0+rv[w]*low_[i];A1=lambda w:t1-rv[w]*(0 if sh[i] else 1)
                        if LN[i]<1e-6:continue
                        m.quad([put(*C[i],A0(i)),put(*C[j_],A0(j_)),put(*C[j_],A1(j_)),put(*C[i],A1(i))],c*(.95 if n[1]<-.1 else 1.),.2,n)
        for t,s in((t0,-1),(t1,1)):
            q=PG_(ins[s][0],ins[s][1:]);q=q if q.is_valid else q.buffer(0)
            X0_,Y0_s,X1_,Y1_=q.bounds;GC=.55
            for i_ in range(int(X0_//GC),int(X1_//GC)+1):
                for j_ in range(int(Y0_s//GC),int(Y1_//GC)+1):
                    k_=q.intersection(bx_(i_*GC,j_*GC,(i_+1)*GC,(j_+1)*GC))
                    for w_ in getattr(k_,'geoms',[k_]):
                        if w_.geom_type!='Polygon' or w_.area<1e-5:continue
                        for g_ in CDT_(w_).geoms:U=g_.exterior.coords[:3];m.tri(np.array([put(u,h,t) for u,h in U]),nrm*s,c,np.array(U,float),.2)
def archp(c,w,y0,sp,rise=None,n=48):r=w/2;rise=rise or r;return PG_([(c-r,y0)]+[(c-r*math.cos(t),sp+rise*math.sin(t)) for t in np.linspace(0,PI,n+1)]+[(c+r,y0)])
m=W;X_=np.array([1.,0,0]);Z_=np.array([0,0,1.])
pz=lambda u,h,t:np.array([t,h,u],float)          # 沿 z 的墙
px=lambda u,h,t:np.array([u,h,t],float)          # 沿 x 的墙
FL=BY-.0
# 桥身下半：三个墩、两个跨铁轨的大拱，墩里也留着拱，人能穿过去
low=bx_(BZ0,-.3,BZ1,FL)
for z0,z1,sp in((-11.8,-4.2,2.5),(-28.8,-16.6,2.2)):c=(z0+z1)/2;low=low.difference(archp(c,z1-z0,-1,sp,4.75-sp,36))
FL_=lambda a,b_,s:a[1]>FL-.02 and b_[1]>FL-.02
slab(m,low,pz,BX0,BX1,ADB,X_,.05,FL_)
for z0,z1,sp in((-11.8,-4.2,2.5),(-28.8,-16.6,2.2)):          # 拱边一圈浅色
    c=(z0+z1)/2;r=(z1-z0)/2;ry_=4.75-sp
    for x,s in((BX0,-1),(BX1,1)):
        for t0,t1 in zip(*(lambda q:(q,q[1:]))(np.linspace(0,PI,65))):
            E=lambda t,e:(x+s*.03,sp+(ry_+e)*math.sin(t),c+(r+e)*math.cos(t));m.quad([E(t0,0),E(t1,0),E(t1,.26),E(t0,.26)],ADC*1.04,.2,X_*s)
m.box((BX1-BX0-.1,.05,BZ1-BZ0-.1),((BX0+BX1)/2,FL+.012,(BZ0+BZ1)/2),col('#d9b98a'),.2,0.)
# 桥身上半：两面厚墙，一排圆拱窗，下半截是木格
TS_=1.60;RT=BY+3.0;PT=BY+3.42;SW_,SP_=1.35,BY+1.75
def lattice(put,c,w,y0,y1,t,nrm):
    bb=lambda a,b,wd,k=.05,cc=LOG:WD.beam(put(*a,t),put(*b,t),wd,k,cc,1.,.004,up=nrm)
    for u in np.arange(c-w/2+.14,c+w/2-.08,.14):bb((u,y0),(u,y1),.035)
    for h in np.arange(y0+.14,y1-.05,.14):bb((c-w/2,h),(c+w/2,h),.03,.035,LOG*1.08)
    bb((c-w/2,y1),(c+w/2,y1),.11,.09);bb((c-w/2,y0+.03),(c+w/2,y0+.03),.10,.08)
    for s in(-1,1):bb((c+s*(w/2-.03),y0),(c+s*(w/2-.03),y1),.08,.08)
def ring(put,c,w,sp,t,s,nrm,y0):
    r=w/2
    for a,b in zip(*(lambda q:(q,q[1:]))(np.linspace(0,PI,49))):
        E=lambda q,e:put(c+(r+e)*math.cos(q),sp+(r+e)*math.sin(q),t+s*.025);m.quad([E(a,0),E(b,0),E(b,.15),E(a,.15)],ADC*1.05,.2,nrm*s)
    for e in(-1,1):u0,u1=sorted((c+e*r,c+e*(r+.15)));m.quad([put(u0,y0,t+s*.025),put(u1,y0,t+s*.025),put(u1,sp,t+s*.025),put(u0,sp,t+s*.025)],ADC*1.05,.2,nrm*s)
exec(open('/tmp/t/oasbrin.py').read())
# 楼梯
STP=mesh('bstep');FOOT=0;NS=16;RUN=.30;RI=BY/(2*NS);LD=1.4
def stairs(zc,w):
    global FOOT
    x=BX0;h=BY;prof=[(x,h)];tops=[];hw=w/2
    for f in range(2):
        for i in range(NS):
            if i%4==0:tops.append([x,h+1.02])
            h-=RI;STP.box((RUN+.03,.07,w),(x-RUN/2,h-.035,zc),vary(SG,.04),.2,.008,None,2);STP.box((.05,.006,w-.1),(x-RUN+.03,h+.001,zc),YELLOW*.97,0.,0.);STP.box((.02,RI,w),(x-.005,h+RI/2-.03,zc),(BLU if i%2 else TILE)*1.02 if i in(3,7,11,15) else ADC*.96,.2,0.);x-=RUN
        prof.append((x,h-.06))
        if f==0:STP.box((LD,.10,w),(x-LD/2,h-.05,zc),SG,.2,.01);tops.append([x,h+1.02]);x-=LD;prof.append((x,h-.06))
    FOOT=x;xe=x+.28
    ah=archp(39.55,4.2,-1,1.0)
    body=PG_([(BX0,-.3),(BX0,BY-.08)]+[(a,b-.05) for a,b in prof[1:-1]]+[(prof[-1][0],-.3)]).difference(ah)
    slab(m,body,px,zc-hw,zc+hw,ADB,Z_,0.)
    T=tops+[[xe,0]];out=[(BX0+.02,-.3),(BX0+.02,tops[0][1])]
    for (a,b),(a2,_) in zip(T,T[1:]):out+=[(a,b),(a2,b)]
    wp=PG_(out+[(xe,-.3)]).buffer(0);wp=wp.difference(ah)
    for s in(-1,1):
        a,b=sorted((zc+s*hw,zc+s*(hw+.35)));slab(m,wp,px,a,b,ADB,Z_,.045,lambda p,q_,s:min(p[0],q_[0])>BX0-.03,(-s,));zm=(a+b)/2
        for (x0,t),(x1,_) in zip(T,T[1:]):m.beam((x1-.05,t+.05,zm),(x0-.02,t+.05,zm),.45,.14,ADC*1.03,.2,.05)
        for t_,q in((a,-1),(b,1)):
            if q==s:ring(px,39.55,4.2,1.0,t_,q,Z_,0)
            if q==s:pq_=(lambda u,h_,t,t_=t_,q=q:np.array([u,h_,t_+q*t],float));trim(BF,pq_,lambda e:archl(39.55,4.2,.0,1.0,e),.24,ADC*1.05,.026,.022,.27);starround(BF,pq_,39.55,3.86,.27,fr=ADC*1.06)
        zr=zc+s*(hw-.07);R=[(BX0-.1,BY+.92),(prof[1][0],prof[1][1]+.98),(prof[2][0],prof[2][1]+.98),(prof[3][0]+.35,prof[3][1]+1.12)]
        WD.tube([(u,v,zr) for u,v in R],.028,COP,0.,10)
        for (u,v),(u2,v2) in zip(R,R[1:]):
            for k in np.linspace(.08,.92,4):p=(u+(u2-u)*k,v+(v2-v)*k);WD.tube([(p[0],p[1],zr),(p[0],p[1]-.05,zr+s*.07)],.012,COP,0.,6)
        zo=zc+s*(hw+.36);xs_=FOOT+1.9          # 指电梯的瓷砖牌：上下两个小三角，一支箭头朝塔那边
        m.box((1.02,.52,.03),(xs_,1.15 if 0 else .95,zo),ADC*1.04,.2,.01);WD.box((.92,.42,.05),(xs_,.95,zo),BLU,0.,.01);zt=zo+s*.03;tri=lambda *P:WD.tri([(xs_+u,.95+v,zt) for u,v in P],Z_*s,WHITE,np.zeros((3,2)),0.)
        tri((-.34,-.01),(-.18,-.01),(-.26,.13));tri((-.34,-.05),(-.18,-.05),(-.26,-.17));tri((.40,0),(.24,.13),(.24,-.13));WD.quad([(xs_-.02,.95-.035,zt),(xs_+.25,.95-.035,zt),(xs_+.25,.95+.035,zt),(xs_-.02,.95+.035,zt)],WHITE,0.,Z_*s)
        # 脚下一根方墩，上面一盏小灯
        m.box((.56,1.42,.56),(FOOT+.18,.66,zm),ADB,.2,.05);m.box((.68,.14,.68),(FOOT+.18,1.42,zm),ADC*1.03,.2,.05);G_.box((.20,.30,.20),(FOOT+.18,1.68,zm),col('#ffe2a8'),0.,.02);[WD.beam((FOOT+.18+e*.12,1.49,zm+g*.12),(FOOT+.18+e*.12,1.86,zm+g*.12),.03,.03,COP,0.,.004) for e in(-1,1) for g in(-1,1)];WD.lathe([(.20,0),(.16,.05),(.03,.16),(0,.20)],(FOOT+.18,1.86,zm),COP,0.,4)
for z,w in SZ:stairs(z,w)
# 电梯小塔：里面 2.36 x 2.36，墙厚 .30，外面 2.96 宽；朝月台的门往两边滑进墙后面，门上面一整条玻璃
IH=LFD['IH'];TW_=.30;TS=IH+TW_;TP=BY+4.4;CR=.10;DW=col('#9a6a47');BRS=col('#cdb37c')
def tower(z,d):
    OP_=OPEN if abs(z+14.2)<.1 else 0.;MI_=MIR if abs(z+14.2)<.1 else 0;LFD['MIR']=MI_          # 画图时只开中间那座塔的门
    x=BX1+IH;zf=z+d*TS;o=(0,d);ys=BY+2.0
    for a,b,o_ in(((BX1-.02,z+TS),(x+TS,z+TS),(0,1)),((BX1-.02,z-TS),(x+TS,z-TS),(0,-1)),((x+TS,z-TS),(x+TS,z+TS),(1,0)),((BX1,z-TS),(BX1,z+TS),(-1,0))):
        if o_[0]<0:slab(m,bx_(a[1]+.012,PT-.3,b[1]-.012,TP),pz,BX1+.01,BX1+.3,ADB,X_,0.);continue
        if o_==o:
            h=LFD['H']+.03;face=bx_(a[0],-.3,b[0],TP).difference(bx_(x-.58,-.01,x+.58,h)).difference(archp(x,1.16,2.72,ys));t0,t1=sorted((zf,zf-d*TW_));face=face.intersection(bx_(0,-1,x+TS-CR,99));slab(m,face,px,t0,t1,ADB,Z_,.035,lambda p,q_,s:max(p[0],q_[0])<BX1 or min(p[0],q_[0])>x+TS-CR-.02 or min(p[1],q_[1])>TP-.02,(-d,));pf_=lambda u,h_,t:np.array([u,h_,zf+d*t],float);trim(BF,pf_,lambda e:archl(x,1.16,2.72,ys,e),.16,ADC*1.05);[vband(BF,pf_,x+q*1.14,.0,2.39,.20,.010,0 if q<0 else 1) for q in(-1,1)];tband(BF,pf_,x-1.24,x+1.24,2.39,.20,.010,ph=1);[BF.tube([pf_(x+q*(1.14+e),.0,.010),pf_(x+q*(1.14+e),2.39 if e*q*q<0 else 2.60,.010)],.014,ADC*1.05,.2,8) for q in(-1,1) for e in(-.113,.113)];[BF.tube([pf_(x-1.25,y_,.010),pf_(x+1.25,y_,.010)],.014,ADC*1.05,.2,8) for y_ in(2.38,2.60)];m.beam((x-.80,2.66,zf+d*.05),(x+.80,2.66,zf+d*.05),.16,.11,ADC*1.03,.2,.03)
            zz=zf-d*.16;nn=Z_*d;r=.58;Q=[(x-r*math.cos(t),ys+r*math.sin(t)) for t in np.linspace(0,PI,49)];g=mesh('bclear','clear');g.quad([(x-r,2.72,zz),(x+r,2.72,zz),(x+r,ys,zz),(x-r,ys,zz)],LGLASS,0.,nn)
            for p,q in zip(Q,Q[1:]):g.tri([(x,ys,zz),(*p,zz),(*q,zz)],nn,LGLASS,np.zeros((3,2)),0.);WD.beam((*p,zz),(*q,zz),.08,.07,IR,0.,0.,up=nn)
            for u in(-r+.02,0,r-.02):WD.beam((x+u,2.72,zz),(x+u,ys+(r if u==0 else 0),zz),.06,.07,IR,0.,.008,up=nn)
            for h in np.linspace(2.75,ys,6):WD.beam((x-r,h,zz),(x+r,h,zz),.07,.06,IR,0.,.008)
            put=lambda u,h,t:np.array([x-u*d,h,zf+d*t],float);ldoor(put,TW_,0.,1,DW,ADC*1.03,BRS,TILE,BLU,OP_,True)
            WD.box((.46,.46,.04),(x,BY+3.35,zf+d*.03),BLU,0.,.01)
            for u,k in((-.09,1),(.09,-1)):WD.tri([(x+u-.07,BY+3.35-k*.07,zf+d*.06),(x+u+.07,BY+3.35-k*.07,zf+d*.06),(x+u,BY+3.35+k*.09,zf+d*.06)],nn,WHITE,np.zeros((3,2)),0.)
            continue
        if MI_ and o_[0]==0:continue
        if o_[0]>0:a,b=(a[0],a[1]+CR),(b[0],b[1]-CR)
        else:b=(b[0]-CR,b[1])
        L=math.dist(a,b);H=[(L/2,.5,1.1,h,'win') for h in(3.9,6.3)];P,dd,_=aw(a,b,o_,TP,H,-.3)
    for s in(-1,1):m.tube([(x+TS-CR,h,z+s*(TS-CR)) for h in np.linspace(-.3,TP,10)],CR,ADB,.2,40,False)
    put=lambda u,h,t:np.array([BX1-TH-t,h,z-u],float);ldoor(put,TH,BY+.045,2,DW,ADC*1.03,BRS,TILE,BLU,0.,False)
    # 桥上那道门上面：一排八角星花砖，方方正正，外面一圈石边
    y0=BY+.045+LFD['H']+.24;e=.30;n=4;w=n*e;lbx(m,put,-w/2-.06,w/2+.06,y0-.01,y0+e+.075,0.,.03,ADC*1.05,.2,.012)
    for i in range(n):
        u0=-w/2+(i+.5)*e;h0=y0+.015+e/2+.005;q=e/2-.005;bg=BLU if i%2 else TILE;lbx(m,put,u0-q,u0+q,h0-q,h0+q,.028,.040,vary(bg,.03),.35,.005)
        for a0 in(0,PI/4):ltri(m,put,[(u0+.118*math.cos(a0+PI/4+k*PI/2),h0+.118*math.sin(a0+PI/4+k*PI/2)) for k in range(4)],.0405+a0*.0006,ADC*1.10)
        ltri(m,put,[(u0+.062*math.cos(k*PI/4+PI/8),h0+.062*math.sin(k*PI/4+PI/8)) for k in range(8)],.0418,TILE if i%2 else BLU);ltri(m,put,[(u0+.026*math.cos(k*PI/4+PI/8),h0+.026*math.sin(k*PI/4+PI/8)) for k in range(8)],.0424,ADC*1.10)
    lcar((x,z),0.,(0,d),(-1,0),TW_,col('#f3e6c8'),DW,BRS,SG,OP_)
    bp=lambda u,h,t:np.array([BX1-TH-t,h,z-u],float)          # 轿厢朝桥的那道门，关着
    lleaves(bp,TH,0.,2,'轿',DW,BRS);LTAG[0]+=1
    for a,b,o_ in(((BX1,z+TS),(x+TS,z+TS),(0,1)),((BX1,z-TS),(x+TS,z-TS),(0,-1)),((x+TS,z-TS),(x+TS,z+TS),(1,0)),((BX1,z-TS),(BX1,z+TS),(-1,0))):
        n3=V3(o_);A=np.array([a[0],0,a[1]]);L=math.dist(a,b);D_=unit(np.array([b[0]-a[0],0,b[1]-a[1]]));P=lambda s,h,t:A+D_*s+UP*h+n3*t;m.beam(P(-.1,TP+.05,.0),P(L+.1,TP+.05,.0),.36,.18,ADC,.2,.06)
        for s in(.55,L/2,L-.55):pole(WD,P(s,TP-.34,-.1),P(s,TP-.34,.38),.055,n=18)
    m.quad([(BX1,TP-.02,z-TS),(x+TS,TP-.02,z-TS),(x+TS,TP-.02,z+TS),(BX1,TP-.02,z+TS)],ADB,.2,UP)
    for ft,sp_ in((lambda u,h_,t:np.array([x+u,h_,z+d*(TS+t)],float),((-1.38,-.80),(.80,1.38))),(lambda u,h_,t:np.array([x+u,h_,z-d*(TS+t)],float),((-1.40,1.38),)),(lambda u,h_,t:np.array([x+TS+t,h_,z+u],float),((-1.38,1.38),))):
        for a_,b_ in sp_:tband(BF,ft,a_,b_,BY-.20,.25,.008);mould(BF,ft,a_,b_,BY+.06,CAPM,ADC*1.03,1.);mould(BF,ft,a_,b_,BY-.29,CAPM,ADC*1.03,1.2)
for i,z in enumerate(LZ):tower(z,-1 if i==0 else 1)
W,GL,WD=_sv
