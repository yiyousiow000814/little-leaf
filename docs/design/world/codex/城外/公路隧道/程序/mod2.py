# ================= 洞口：石墙、拱石、压顶、两头墩子、翼墙、灯笼
from shapely.geometry import LineString as LS,Point
ST=C['石'];CP=C['压顶'];K=[]
ell=lambda t,o=0.:np.c_[(W)*np.cos(t)+o*np.cos(t)/W/np.hypot(np.cos(t)/W,np.sin(t)/RISE),SPR+RISE*np.sin(t)+o*np.sin(t)/RISE/np.hypot(np.cos(t)/W,np.sin(t)/RISE)]
tt=np.linspace(0,np.pi,2001);al=np.r_[0,np.cumsum(np.hypot(*np.diff(ell(tt),axis=0).T))];tof=lambda a:np.interp(a,al,tt)
WG=[]
for p in PO:
    ob='洞口_'+p.nm;n3=D3(p.o);u3=np.cross(up,n3);fr=Fr(W3(p.c,p.z),u3);rg=np.random.default_rng(5);cut=[];n=25 if not NAR else 17;a=al[-1]/n
    for i in range(n):
        key=i==n//2;o=.86 if key else .66;T=tof(np.linspace(i*a+.006,(i+1)*a-.006,5));q=np.r_[ell(T),ell(T[::-1],o)];block(ob,'石',q,fr,.13 if key else .07+rg.uniform(-.004,.004),TH,.018,tone(CP,.03,rg),back=True);T=tof(np.linspace(i*a,(i+1)*a,6));cut.append(Polygon(np.r_[ell(T,-.3),ell(T[::-1],o+.009)]))
    z0=-.45;m=8;h=(SPR-z0)/m
    for e in(-1,1):
        for k in range(m):
            l=.92 if k%2 else .62;x0,x1=sorted((e*W,e*(W+l)));z=z0+k*h;block(ob,'石',np.array([(x0,z+.006),(x1,z+.006),(x1,z+h-.006),(x0,z+h-.006)]),fr,.07+rg.uniform(-.004,.004),TH,.018,tone(CP,.03,rg),back=True);cut.append(B2(x0-.009,z-.001,x1+.009,z+h+.001))
    hole=Polygon(np.r_[[(W,-2.5)],ell(np.linspace(0,np.pi,60),.02),[(-W,-2.5)]]);full=B2(-PW,-1.6,PW,COP);reg=full.difference(sh.union_all([hole]+cut).buffer(.003));ashlar(ob,'石',reg,fr,ST,rh=.46,ln=(.62,1.25),depth=.06,rg=rg,mort=C['灰缝'])
    for g in sh.get_parts(full.difference(hole)):
        for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):t=sh.get_coordinates(q)[:3];put(ob,'石',fr.p(t,-.03),[(0,1,2)],t,hexs(C['灰缝']),n3);put(ob,'石',fr.p(t,-TH),[(0,1,2)],t,hexs(C['灰缝']),-n3);COL.append(fr.p(t,0.))
    x=-PW+.45                                       # 压顶
    while x<PW-.46:
        l=min(rg.uniform(.95,1.35),PW-.45-x);l=PW-.45-x if PW-.45-x-l<.5 else l;bx(ob,'石',fr.p([(x+l/2,COP+.12)],-.38)[0],u3,up,(l/2-.005,.12,.50),tone(CP,.03,rg),.022);x+=l
    for e in(-1,1):
        z=-1.6;k=0;H_=COP+.55
        while z<H_-.02:
            h=min(.46,H_-z);h=H_-z if H_-z-h<.25 else h
            if k%2:bx(ob,'石',fr.p([(e*PW,z+h/2)],-.30)[0],u3,up,(.46,h/2-.005,.50),tone(ST[int(rg.integers(5))],.035,rg),.02)
            else:
                for q in(-1,1):bx(ob,'石',fr.p([(e*PW+q*.231,z+h/2)],-.30)[0],u3,up,(.226,h/2-.005,.50),tone(ST[int(rg.integers(5))],.035,rg),.02)
            z+=h;k+=1
        bx(ob,'石',fr.p([(e*PW,H_+.07)],-.30)[0],u3,up,(.55,.07,.59),tone(CP,.02,rg),.025);bx(ob,'石',fr.p([(e*PW,H_+.19)],-.30)[0],u3,up,(.41,.05,.45),tone(CP,.02,rg),.03)
        # 灯笼：跟隧28 里面同一种
        c=fr.p([(e*(W+1.62),3.35)],.0)[0];dk=hexs('#4a4744');bx(ob,'漆',c+n3*.02,u3,up,(.10,.20,.03),dk,.008);bar(ob,'漆',c+up*.13,c+n3*.34+up*.13,.04,.04,dk,.006);g=c+n3*.34-up*.05
        tube(ob,'漆',[g+up*.15,g+up*.19,g+up*.23,g+up*.26],[.14,.14,.08,.03],dk,12);tube(ob,'灯罩',[g-up*.20,g-up*.18,g+up*.13,g+up*.15],[.075,.10,.10,.09],hexs('#ffe0ac'),12);tube(ob,'漆',[g-up*.23,g-up*.20],[.08,.115],dk,12)
        for a_ in np.linspace(0,2*np.pi,6,endpoint=False):r_=(u3*np.cos(a_)+n3*np.sin(a_))*.113;tube(ob,'漆',[g+r_+up*.16,g+r_-up*.21],.009,dk,5)
        LAMPS.append(dict(洞口=p.nm,位置=[round(float(v),3) for v in g+np.array([OX,0,OZ])]));GLOW.append(g)
        # 翼墙
        u2=(p.r*e*WA+p.o);u2/=np.hypot(*u2);n2=p.o*WA-p.r*e;n2/=np.hypot(*n2);L=p.WL*math.hypot(1,WA);o0=p.xy(e*(PW+.1),-.10);w3=np.cross(up,D3(n2));sg=1 if w3@D3(u2)>0 else -1;f2=Fr(W3(o0,p.z),w3);h0,h1=COP-.05,1.05;nm_=f'翼墙_{p.nm}_{"左" if e<0 else "右"}'
        q=[(0,-1.6),(sg*L,-2.3),(sg*L,h1-.10),(0,h0-.10)];ashlar(nm_,'石',Polygon(q).buffer(0),f2,ST,rh=.46,ln=(.62,1.25),depth=.06,rg=rg,z0=-2.3,mort=C['灰缝'])
        V=f2.p(np.array([(0,-1.6),(sg*L,-2.3),(sg*L,h1-.1),(0,h0-.1)]),-.48);put(nm_,'石',V,[(0,1,2),(0,2,3)],None,hexs(C['灰缝']),-D3(n2));V=f2.p(np.array(q),0);COL.append(V[[0,1,2,0,2,3]])
        dv=D3(u2)*L+up*(h1-h0);LL=np.linalg.norm(dv);dv/=LL;nr=np.cross(D3(n2),dv);nr*=np.sign(nr[1]);A0=W3(o0,p.z+h0-.02);N_=10
        for k in range(N_):bx(nm_,'石',A0+dv*LL*(k+.5)/N_-D3(n2)*.20,dv,nr,(LL/N_/2-.005,.10,.36),tone(CP,.03,rg),.022)
        t=o0+u2*L;z=-2.3;H_=h1+.30
        while z<H_-.02:h=min(.46,H_-z);h=H_-z if H_-z-h<.2 else h;bx(nm_,'石',W3(t-n2*.16,p.z+z+h/2),D3(u2),up,(.40,h/2-.005,.44),tone(ST[int(rg.integers(5))],.03,rg),.02);z+=h
        bx(nm_,'石',W3(t-n2*.16,p.z+H_+.06),D3(u2),up,(.47,.06,.51),tone(CP,.02,rg),.03);WG.append((p,e,o0,o0+u2*L,n2))
    # 走道和路缘的两头：1.6 米的斜坡，轮椅上得去
    for e in(-1,1):
        for x0,x1,mat,col in((RH,KB,'石',C['路缘']),(KB,W-.03,'铺石',C['走道'])):
            a=TH+G;q=[(e*x0,a,HK),(e*x1,a,HK),(e*x1,a+1.6,-.02 if mat=='石' else -.15),(e*x0,a+1.6,-.01 if mat=='石' else -.02),(e*x0,a,-.3),(e*x1,a,-.3),(e*x1,a+1.6,-.3),(e*x0,a+1.6,-.3)]
            V=X3(np.array([p.s-p.sg*t for _,t,_ in q]),np.array([x*p.sg for x,_,_ in q]),np.array([h for _,_,h in q]));c0=V.mean(0);F=[(0,1,2),(0,2,3),(0,3,7),(0,7,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6)];nd=np.array([V[list(f)].mean(0)-c0 for f in F]);nd[:2]=up;put(f'洞口_{p.nm}',mat,V,F,np.array([(t,x) for x,t,_ in q]),hexs(col),nd)
            COL.append(V[[0,1,2,0,2,3]])
    # 石墙背面和洞身中间的一圈：石墙是正的，洞身跟着坡和弯走，斜坡上两边错开，中间用石头接起来，不漏光
    tq=np.linspace(0,np.pi,49);pr_=lambda d:np.r_[[(W+d,z) for z in(-.35,1.,2.2)],np.c_[(W+d)*np.cos(tq),SPR+(RISE+d)*np.sin(tq)],[(-W-d,z) for z in(2.2,1.,-.35)]]
    a_=pr_(.03);q0=fr.p(a_,-.30);q1=fr.p(pr_(.02),-TH+.01);b_=pr_(-.07);sd=p.s+p.sg*(TH+.16)
    q2=X3(np.full(len(b_),sd),b_[:,0],b_[:,1]);q2=q2 if np.abs(q2[0]-q1[0]).sum()<np.abs(q2[-1]-q1[0]).sum() else X3(np.full(len(b_),sd),-b_[:,0],b_[:,1])
    m=len(a_);V=np.concatenate([q0,q1,q2]);ct=W3(p.c,p.z+2.6)-n3*TH;F=[];D=[]
    for k in range(2):
        for i in range(m-1):
            j=k*m+i;f=[(j,j+1,j+m+1),(j,j+m+1,j+m)];F+=f;D+=[ct-V[j]]*2
    put(ob,'石',V,F,np.array([(x,k*.6) for k in range(3) for x in np.linspace(0,21,m)]),hexs(C['石圈']),D)
# ================= 盖土：山不够高的地方补土，拱顶上至少 65 厘米
slit=[]
for p in PO:slit.append(LS([p.xy(-PW-.1,-.45),p.xy(PW+.1,-.45)]).buffer(.30,cap_style=2))
for p,e,a,b,n2 in WG:slit.append(LS([p.xy(e*PW,-.45),a-n2*.21,b-n2*.21]).buffer(.10,cap_style=2))
SLIT=sh.union_all(slit)
def ground(x,y,side=None):
    x,y=np.ravel(x).astype(float),np.ravel(y).astype(float);nat=hm(x,y);s,d,rz=sx(x,y);ad=np.abs(d);g=nat.copy()
    k=(s>0)&(s<LEN);de=np.minimum(s,LEN-s);top=CR+.65+(COP-.35-CR-.65)*np.clip(1-de/7,0,1);F=rz+top-.62*np.maximum(ad-W-1.2,0);g=np.where(k,np.maximum(nat,F),g)
    if not cfg.Q.get('旧范围'):cap=rz+COP-.42+np.maximum(de-.5,0)*.85+np.maximum(ad-PW-.85,0)*.75;g=np.where(k,np.minimum(g,np.maximum(cap,F)),g)          # 山比洞口高的，洞口后面削出一道坡
    for p in PO:
        u,t=p.loc(x,y);near=(t>-.45)&(t<p.ext+10)&(np.abs(u)<(90 if p.deep or not cfg.Q.get('旧范围') else 45))&((np.abs(s-p.s)<LEN*.5) if not cfg.Q.get('旧范围') else True);au=np.abs(u);xw=PW+.1+WA*(t+.1);ver=rz-.10-.03*np.maximum(ad-RH,0);dn=np.maximum(t-p.WL-.5,0)*.9 if p.deep else 0;emb=ver-dn-np.maximum(ad-RH-3,0)/1.6;tp=p.z+(COP-.42)+(1.05-COP)*np.maximum(t,0)/p.WL
        xs_=xw+.32;out=(t<p.WL+.2)&(au>xs_);inn=(t<p.WL+.2)&(au<=xs_)
        cut=np.where(out,tp+np.maximum(au-xw-.75,0)*.75,ver+np.maximum(ad-RH-7.5,0)*.75+.4*np.clip((ad-RH-3)/4,0,1));M=np.where(out,tp-.60*np.maximum(au-xw-1.,0),-99.);M=np.where(t>=p.WL,p.z+.63-(.9 if p.deep else .45)*(t-p.WL)-.6*np.abs(au-xw),M)
        v=np.maximum(np.minimum(np.maximum(nat,emb),cut),M);v=np.where(inn,ver,v);v=np.where(ad<RH+1.6,np.minimum(v,ver),v);g=np.where(near,v,g)
    w=np.clip(sh.distance(PATCH.exterior,sh.points(x,y))/5,0,1);w=w*w*(3-2*w);rd=np.clip((ad-RH-1)/3,0,1)*1.;q=(s<=0)|(s>=LEN);w=np.where(q,np.maximum(w,1-np.clip((ad-RH-3)/5,0,1)),w);return nat*(1-w)+g*w
reg=PATCH.difference(SLIT)
sg=[];PV=[];idx={}
def vid(q):
    k=(round(q[0],3),round(q[1],3))
    if k not in idx:idx[k]=len(PV);PV.append(k)
    return idx[k]
lines=[sh.segmentize(PATCH.exterior,1.5),*[sh.segmentize(g.boundary,.5) for g in sh.get_parts(SLIT)]]
for s0_ in(-1,1):
    for r0 in(RH,RH+1.6,RH+3,RH+7.5):
        for a,b in((-PO[0].ext,-TH-.2),(LEN+TH+.2,LEN+PO[1].ext)):
            z=np.arange(a,b,1.);c,n_,_=at(z);lines.append(LS(c[:,:2]+n_*s0_*r0))
_b=PATCH.bounds
for k in range(PGX(_b[0]),PGX(_b[2])+2):lines.append(LS([(k*768+3,_b[1]-5),(k*768+3,_b[3]+5)]))
for k in range(PGX(_b[1]),PGX(_b[3])+2):lines.append(LS([(_b[0]-5,k*768+3),(_b[2]+5,k*768+3)]))
ln=sh.union_all([g.intersection(PATCH) for g in lines],grid_size=.004)
def soil(V,F,U,N,**kw):          # 盖土的一批面，照游戏的地面分页
    V=np.asarray(V,float);F=np.asarray(F);ct=V[F].mean(1);pg=np.c_[PGX(ct[:,0]+OX),PGX(ct[:,2]+OZ)]
    if kw.pop('smooth',False):          # 页和页中间也要平顺，法线先整块算好
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fn*=np.where(fn[:,1:2]<0,-1,1);vn=np.zeros_like(V)
        for j in range(3):np.add.at(vn,F[:,j],fn)
        kw['N']=vn/np.maximum(np.linalg.norm(vn,axis=1),1e-9)[:,None]
    for k in np.unique(pg,axis=0):put(f'盖土_{k[0]}_{k[1]}',GMAT,V,F[(pg==k).all(1)],U,gcol(V[:,0]+OX,V[:,2]+OZ),N,**kw)
for g in sh.get_parts(ln):
    if g.geom_type!='LineString':continue
    q=sh.get_coordinates(g)
    for a,b in zip(q[:-1],q[1:]):
        i,j=vid(a),vid(b)
        if i!=j:sg.append((i,j))
T_=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),'pq25a1.6');V2=T_['vertices']+[OX,OZ];F=T_['triangles'];ct=V2[F].mean(1);k=sh.contains_xy(reg,ct[:,0],ct[:,1]);F=F[k];g=ground(V2[:,0],V2[:,1])
VG=np.c_[V2[:,0]-OX,g,V2[:,1]-OZ];soil(VG,F,V2/2.4,up,smooth=True);COL.append(VG[F].reshape(-1,3));VG[np.unique(F)].astype(np.float32).tofile(OUT+'盖土点.bin');print('盖土',len(F))
# 裙边：盖土四周往外 0.3、往下 0.9，插进原来的地里，接缝不露光
from collections import Counter
_e=Counter(tuple(sorted(q)) for f in F for q in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])));_on=sh.distance(PATCH.exterior,sh.points(V2[:,0],V2[:,1]))<.02;_c=np.array(PATCH.centroid.coords[0])
for (i,j),n_ in _e.items():
    if n_==1 and _on[i] and _on[j]:
        t_=V2[j]-V2[i];o_=np.array([t_[1],-t_[0]])/max(np.linalg.norm(t_),1e-6)
        if PATCH.contains(sh.Point(*((V2[i]+V2[j])/2+o_*.2))):o_=-o_
        q_=[VG[i],VG[j],VG[j]+[o_[0]*.3,-.9,o_[1]*.3],VG[i]+[o_[0]*.3,-.9,o_[1]*.3]];soil(np.array(q_),[(0,1,2),(0,2,3)],np.array([(p[0],p[2]) for p in q_])/2.4,up)
_sl=sh.distance(SLIT.boundary,sh.points(V2[:,0],V2[:,1]))<.02;_sb=[]
for (i,j),n_ in _e.items():          # 翼墙和洞口石墙背后也一样：草的边往下 0.9，往墙里 10 厘米，从高处看不到缝
    if n_==1 and _sl[i] and _sl[j]:
        t_=V2[j]-V2[i];o_=np.array([t_[1],-t_[0]])/max(np.linalg.norm(t_),1e-6)
        if not SLIT.contains(sh.Point(*((V2[i]+V2[j])/2+o_*.04))):o_=-o_
        q_=[VG[i],VG[j],VG[j]+[o_[0]*.1,-.9,o_[1]*.1],VG[i]+[o_[0]*.1,-.9,o_[1]*.1]];soil(np.array(q_),[(0,1,2),(0,2,3)],np.array([(p[0],p[2]) for p in q_])/2.4,D3(o_));COL.append(np.array(q_)[[0,1,2,0,2,3]])
# ---- 藤：压顶上垂下来两片
def leafs(ob,P,N,r,cols,rg):
    V=[];Fq=[];cc=[];NN=[]
    for q,n in zip(P,N):
        j=n+rg.normal(0,.35,3);j/=np.linalg.norm(j);a=np.cross(j,up+rg.normal(0,.3,3));a/=np.linalg.norm(a);b=np.cross(j,a);b=b if b[1]<0 else -b;s=r*rg.uniform(.75,1.25);o=len(V);V+=[q+(a*x+b*y)*s+j*z for x,y,z in((0,-.45,0),(.5,-.15,-.01),(.28,.35,0),(0,.75,-.015),(-.28,.35,0),(-.5,-.15,-.01))];Fq+=[(o,o+i,o+i+1) for i in range(1,5)];cc+=[tone(cols[int(rg.integers(len(cols)))],.05,rg)]*6;NN+=[n]*6
    add(ob,'叶',V,Fq,None,np.array(cc),N=np.array(NN))
for p,e in((PO[0],-1),(PO[0],1),(PO[1],1)) if GMAT=='草地' else ():          # 沙地、红土上不挂藤
    n3=D3(p.o);u3=np.cross(up,n3);fr=Fr(W3(p.c,p.z),u3);rg=np.random.default_rng(int(20+e+p.sg*3));P=[];c0=e*(W+1.1)
    for _ in range(26 if e<0 else 17):
        x=c0+rg.normal(0,1.0);l=rg.uniform(.5,2.9)*math.exp(-((x-c0)/1.9)**2);m=int(l/.055)+4
        for i in range(m):x+=rg.normal(0,.03);h=COP+.28-l*i/m;P.append(fr.p([(x+rg.normal(0,.05),h)],.17 if h>COP-.03 else .09+rg.uniform(0,.05))[0])
        for i in range(9):P.append(fr.p([(x+rg.normal(0,.2),COP+.27+rg.uniform(0,.05))],rg.uniform(-.8,.1))[0])
    leafs('藤_'+p.nm,np.array(P),np.tile(n3*.8+up*.5,(len(P),1)),.105,['#6f9a4a','#83ab58','#5d8742','#8fb562'],rg)
INST=[];rg=np.random.default_rng(4);A_=np.linalg.norm(np.cross(VG[F[:,1]]-VG[F[:,0]],VG[F[:,2]]-VG[F[:,0]]),axis=1)/2;ct=V2[F].mean(1);s_,d_2,_=sx(ct[:,0],ct[:,1]);dm=np.minimum.reduce([np.hypot(*(ct-p.c).T) for p in PO]);dens=np.where(np.abs(d_2)<RH+1.9,np.where((s_>0)&(s_<LEN),1,0.),1)*np.where(dm<16,13,np.where(dm<30,6,1.2))
dens=dens*(0 if GMAT=='沙地' else .45 if DRY>0 else 1)          # 沙地不长草，干的地方少一半
for i in np.repeat(np.arange(len(F)),rg.poisson(A_*dens)):
    a,b=rg.uniform(size=2);a,b=(1-a,1-b) if a+b>1 else (a,b);q=VG[F[i,0]]*(1-a-b)+VG[F[i,1]]*a+VG[F[i,2]]*b;INST.append((q[0],q[1]-.01,q[2],rg.uniform(0,6.28),rg.uniform(.9,1.7),*np.clip(gcol(q[0]+OX,q[2]+OZ)[0]*rg.uniform(.97,1.06),0,1)))
# ---- 挡光壳
pr=np.r_[[(W+.45,-.3)],np.c_[(W+.45)*np.cos(tt[::90]),SPR+(RISE+.45)*np.sin(tt[::90])],[(-W-.45,-.3)]];s=np.arange(.3,LEN-.2,4.);m=len(pr);n=len(s);V=X3(np.repeat(s,m),np.tile(pr[:,0],n),np.tile(pr[:,1],n));i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');a=(i*m+j).ravel();FF=np.r_[np.c_[a,a+m+1,a+1],np.c_[a,a+m,a+m+1]];add('挡光壳','影',V,np.r_[FF,FF[:,::-1]],None,(0,0,0),N=np.tile(up,(len(V),1)))
exec(open('/home/user/tn/mk/far.py').read())
exec(open('/home/user/tn/mk/bake.py').read())
