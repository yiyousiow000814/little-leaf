exec(open('side.py').read())
# ================= 洞口：一面墙两个洞，墙顶是一条大弧线。挖坡、护坡格、护栏、隔离带的头
ST=C['石'];CP=C['压顶'];T.n='外';IN={}
def pathq(n=400):          # 洞口外形的参数：腿 + 拱，按长度排
    z0=-.38;t=np.linspace(0,np.pi,2001);al=np.r_[0,np.cumsum(np.hypot(*np.diff(ell(t),axis=0).T))];L=SPR-z0
    def f(q,o):          # q：从右脚量起的长度
        q=np.atleast_1d(q).astype(float);o=np.broadcast_to(o,q.shape);e=ell(np.interp(q-L,al,t),0);th=np.interp(q-L,al,t);d=np.hypot(np.cos(th)/W,np.sin(th)/RISE);e=np.c_[e[:,0]+o*np.cos(th)/W/d,e[:,1]+o*np.sin(th)/RISE/d];a=q<L;b=q>L+al[-1];e[a]=np.c_[W+o[a],z0+q[a]];e[b]=np.c_[-W-o[b],SPR-(q[b]-L-al[-1])];return e
    return f,2*L+al[-1],L,al[-1]
PF,PL,LEG,ARC=pathq()
COLLAR=[(.0,-.06),(.015,.0),(.07,.35),(.17,.65),(.30,.88),(.38,.97),(.46,1.0),(.66,1.0),(.75,.96),(.80,.87),(.82,.70),(.82,-.02)]          # (往外放多少, 伸出墙多少)：喇叭口
slit=[];PW=WX;_x=np.arange(CU0,WX,.02);XE=float(_x[np.argmax(cutf(_x)>COPF(_x)+.16)])          # 坡盖过压顶的地方，再往外墙就埋在土里
for p in PO:
    ob='洞口_'+p.nm;n3=D3(p.o);u3=np.cross(up,n3);fr=Fr(W3(p.c,p.z),u3);rg=np.random.default_rng(5);hl=[]
    sgx=1 if np.dot(u3[[0,2]],p.r)>0 else -1          # 平面里的横 = p.r 的方向？
    for c in(-TCU,TCU):
        sh_=lambda q,c=c:np.asarray(q)+[c,0];hl.append(Polygon(sh_(PF(np.linspace(0,PL,90),.80))))
        nl,na=3,21;jt=np.r_[np.linspace(0,LEG,nl+1),LEG+np.linspace(0,ARC,na+1)[1:],LEG+ARC+np.linspace(0,LEG,nl+1)[1:]];oo=np.array([a for a,_ in COLLAR]);dd=np.array([b for _,b in COLLAR]);m=len(oo)
        for a,b in zip(jt[:-1],jt[1:]):          # 一块一块接起来，中间一条细缝
            q=np.linspace(a+.007,b-.007,4);V=np.concatenate([fr.p(sh_(PF(np.full(m,v),oo)),dd) for v in q]);i,j=np.meshgrid(np.arange(3),np.arange(m-1),indexing='ij');z=(i*m+j).ravel();F=np.r_[np.c_[z,z+m+1,z+1],np.c_[z,z+m,z+m+1]];ct=fr.p(sh_(PF(np.array([(a+b)/2]),.42)),.3)[0]
            ND_=V[F].mean(1)-ct;put(ob,'石',V,F,np.array([(v,w_) for v in q for w_ in np.r_[0,np.cumsum(np.hypot(np.diff(oo),np.diff(dd)))]]),tone(C['石圈'],.016,rg),ND_,smooth=True)
        q=np.linspace(0,PL,110);o2=np.where(dd>.9,oo,oo);d2=np.where(dd>.02,dd-.025,dd);V=np.concatenate([fr.p(sh_(PF(np.full(m,v),np.clip(oo,.02,.80))),d2) for v in q]);i,j=np.meshgrid(np.arange(109),np.arange(m-1),indexing='ij');z=(i*m+j).ravel();F=np.r_[np.c_[z,z+m+1,z+1],np.c_[z,z+m,z+m+1]];cc=np.repeat(fr.p(sh_(PF((q[1:]+q[:-1])/2,.42)),.3),m-1,0);put(ob,'石',V,F,None,hexs(C['灰缝']),V[F].mean(1)-np.r_[cc,cc])
        q=PF(np.linspace(0,PL,30),.1)+[c,0];
        for a,b in zip(q[:-1],q[1:]):V=fr.p(np.array([a,b,b,a]),np.array([0.,0,1.,1.]));COL.append(V[[0,1,2,0,2,3]])
    # ---- 墙面
    X=np.linspace(-PW,PW,95);top=np.c_[X,COPF(X)-.02];g_=np.maximum(cutf(np.abs(X))-.9,-1.);full=Polygon(np.r_[top,np.c_[X,np.minimum(g_,COPF(X)-.3)][::-1]]).buffer(0);holes=sh.union_all(hl);GB=1.30;reg=full.difference(holes.buffer(.012));band=Polygon(np.r_[np.c_[X,COPF(X)-GB+.28],np.c_[X,COPF(X)-GB][::-1]])
    ashlar(ob,'石',reg.difference(band.buffer(.01)),fr,ST,rh=.50,ln=(.8,1.6),depth=.06,rg=rg,mort=C['灰缝'])
    for a,b in zip(X[:-1],X[1:]):          # 绿线：跟洞里那条绿横条同一个颜色
        q=np.array([(a+.004,COPF(a+.004)-GB),(b-.004,COPF(b-.004)-GB),(b-.004,COPF(b-.004)-GB+.28),(a+.004,COPF(a+.004)-GB+.28)])
        if Polygon(q).intersection(holes).area<.01:block(ob,'漆',q,fr,.035,.05,.008,hexs(C['腰线']))
    for g in sh.get_parts(full.difference(holes)):
        for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):t=sh.get_coordinates(q)[:3];put(ob,'石',fr.p(t,-.03),[(0,1,2)],t,hexs(C['灰缝']),n3);put(ob,'石',fr.p(t,-TH),[(0,1,2)],t,hexs(C['灰缝']),-n3);COL.append(fr.p(t,0.))
    n=int(round(2*PW/1.25));x=np.linspace(-PW,PW,n+1)          # 压顶：顺着弧一块一块
    for a,b in zip(x[:-1],x[1:]):
        A,B=np.array([a,COPF(a)]),np.array([b,COPF(b)]);d=B-A;L=np.hypot(*d);c=fr.p([(A+B)/2+np.array([0,.13])],-TH/2+.06)[0];bx(ob,'石',c,fr.u*d[0]/L+fr.v*d[1]/L,up,(L/2-.005,.15,TH/2+.20),tone(CP,.025,rg),.028)
    COL.append(np.concatenate([fr.p(np.array([(a,COPF(a)+.28),(b,COPF(b)+.28),(b,COPF(b)+.28),(a,COPF(a)+.28)]),np.array([.2,.2,-TH-.1,-TH-.1]))[[0,1,2,0,2,3]] for a,b in zip(x[:-1],x[1:])]))
    # ---- 名牌、灯
    bx(ob,'石',fr.p([(0,7.42)],.05)[0],u3,up,(2.45,.46,.07),hexs(C['石圈']),.025);GEAR['名牌'].append(dict(洞口=p.nm,位置=[round(float(v),3) for v in fr.p([(0,7.42)],.126)[0]],朝=[round(float(v),4) for v in p.o]));dk=hexs('#4a4744')
    for x_ in(-1.25,1.25):          # 照名牌的两盏小灯
        c=fr.p([(x_,8.02)],0.)[0];bx(ob,'漆',c+n3*.03,u3,up,(.05,.06,.03),dk,.006);tube(ob,'漆',[c+n3*.05,c+n3*.28+up*.10,c+n3*.48+up*.06,c+n3*.56-up*.04],.014,dk,7);tube(ob,'漆',[c+n3*.56-up*.02,c+n3*.56-up*.10,c+n3*.55-up*.17],[.03,.07,.10],dk,12);tube(ob,'灯罩',[c+n3*.55-up*.165,c+n3*.55-up*.19],[.085,.07],hexs('#ffe0ac'),12);GLOW.append((c+n3*.55-up*.3,1.7,4.))
    for x_ in(-15.1,15.1):          # 洞口两边的壁灯：细长的灯条，离墙一点，照墙也照地
        c=fr.p([(x_,3.5)],0.)[0];g=c+n3*.14;bx(ob,'漆',c+n3*.012,u3,up,(.055,.40,.018),dk,.006)
        for q in(-.22,.22):bar(ob,'漆',c+n3*.02+up*q,c+n3*.10+up*q,.030,.030,dk,.004)
        bx(ob,'漆',c+n3*.105,u3,up,(.070,.50,.018),dk,.010);bx(ob,'灯罩',c+n3*.128,u3,up,(.050,.465,.016),hexs('#ffe0ac'),.012)
        LAMPS.append(dict(洞口=p.nm,位置=[float(v) for v in g]));GLOW.append((g,1.3,9.))
    u_s=1 if np.dot(p.r,at(p.s)[1])>0 else -1;xe=lambda q:float(_x[np.argmax(cutf(_x,np.full(len(_x),True))>COPF(_x)+.16)]) if q*u_s in STP else XE;slit.append(LS([p.xy(-xe(-1),-TH/2),p.xy(xe(1),-TH/2)]).buffer(TH/2-.14,cap_style=2))
    # ================= 洞口外面，路上的东西。t：离洞口多远
    so=lambda t,p=p:p.s-p.sg*np.asarray(t,float);f3=Y3
    sm=lambda a,b,t:(lambda v:v*v*(3-2*v))(np.clip((np.asarray(t,float)-a)/(b-a),0,1))
    ts=np.r_[TH+.02,np.arange(2,EXT+.1,1.)];Uo=lambda t:RO+(12.90-RO)*sm(1.1,20,t);Ho=lambda t:.80+.25*sm(20,31,t)
    ow='路边_'+p.nm
    for e in(-1,1):          # 两边护栏：从洞里的矮护墙接到外面的高速护栏
        pf=lambda t:np.array([(Uo(t),-.10),(Uo(t),.09),(Uo(t)+.06,.34),(Uo(t)+.075,Ho(t)-.02),(Uo(t)+.095,Ho(t)),(Uo(t)+PAR-.02,Ho(t)),(Uo(t)+PAR,Ho(t)-.02),(Uo(t)+PAR,-.25)]);Z=[pf(t) for t in ts];m=8;V=np.concatenate([Y3(np.full(m,so(t)),e*z[:,0],z[:,1]) for t,z in zip(ts,Z)]);i,j=np.meshgrid(np.arange(len(ts)-1),np.arange(m-1),indexing='ij');a=(i*m+j).ravel();F=np.r_[np.c_[a,a+m+1,a+1],np.c_[a,a+m,a+m+1]];cc=np.array([V[q*m:(q+1)*m].mean(0) for q in range(len(ts))]);D=V[F].mean(1)-np.r_[cc[i.ravel()],cc[i.ravel()]];put(ow,'护墙',V,F,np.array([(t,h) for t,z in zip(ts,Z) for h in np.cumsum(np.r_[0,np.hypot(*np.diff(z,axis=0).T)])]),hexs(C['护墙']),D);COL.append(V[F].reshape(-1,3))
        q=V[-m:];put(ow,'护墙',q,[(0,1,2),(0,2,7),(2,3,7),(3,4,7),(4,5,7),(5,6,7)],None,hexs(C['护墙']),n3)
        t_=np.arange(TH-.24,19.6,1.);P=Y3(so(t_),e*(Uo(t_)+.16),np.full(len(t_),1.05));d=P[-1]-P[-2];P=np.r_[P,[P[-1]+d*.35-up*.03,P[-1]+d*.5-up*.14,P[-1]+d*.52-up*.27]];tube(ow,'漆',P,.032,hexs(C['栏杆']),10)
        for t in np.arange(1.6,19,2.45):tube(ow,'漆',[yt_(so(t),e*(Uo(t)+.16),.79),yt_(so(t),e*(Uo(t)+.16),1.04)],.020,hexs(C['栏杆']),8,False)
        for t in np.arange(4,EXT,8.):c=yt_(so(t),e*(Uo(t)+.066),.60);T_,N_=frame(float(so(t)));bx(ow,'反光',c-N_*e*.004,T_,up,(.05,.035,.004),hexs(C['反光']),.001)
        # 走道出来：一小段斜坡，再接护栏后面的石板路
        a0=TH+.02;L=6.;t_=np.array([a0,a0+2.,a0+L]);hh=[HK,-.02,-.05]
        for (ta,ha),(tb,hb) in zip(zip(t_[:-1],hh[:-1]),zip(t_[1:],hh[1:])):
            for z0,z1 in run(ta,tb,1.):
                h0,h1=np.interp([z0,z1],[ta,tb],[ha,hb]);xa=lambda t:Uo(t)+PAR+.01;V=np.array([yt_(so(z0),e*xa(z0),h0),yt_(so(z0),e*13.62,h0),yt_(so(z1-.008),e*13.62,h1),yt_(so(z1-.008),e*xa(z1),h1)]);quad(ow,'铺石',V,tone(C['走道'],.025,rg),up,np.array([(z0,0),(z0,1.4),(z1,1.4),(z1,0)]));COL.append(V[[0,1,2,0,2,3]])
                V2_=V[[1,2]];quad(ow,'铺石',[V2_[0],V2_[1],V2_[1]-up*.5,V2_[0]-up*.5],hexs(C['走道'])*.9,D3(p.r)*e*(1 if (yt_(so(5),5,0)-yt_(so(5),0,0))[[0,2]]@p.r>0 else -1))
        # 坡脚水沟
        t_=np.r_[.0,np.arange(1,EXT+.1,1.5)];prof=[(DI0-.10,-.5),(DI0-.10,-.05),(DI0+.04,-.05),(DI0+.10,-.40),(DI1-.10,-.40),(DI1-.04,-.05),(DI1+.12,-.05),(DI1+.12,-.5)];strip(ow,'石',[(e*x,h) for x,h in prof],np.sort(so(t_)),C['水沟'],[(-e,0),(0,1),(e,.2),(0,1),(-e,.2),(0,1),(e,0)],f3=Y3,nc=False,coll=True)
        strip(ow,'石',[(e*12.2,-.03),(e*(DI0-.09),-.03)],np.sort(so(np.array([TH-.2,TH+.06]))),hexs('#aca799'),(0,1),f3=Y3,nc=False)
        _q=so(np.array([TH-.15,4.,a0+L+.2]));COL.append(np.array([Y3(np.array([a,a,b,b]),np.array([12.,DI0,DI0,12.])*e,np.full(4,-.055)) for a,b in zip(_q[:-1],_q[1:])])[:,[0,1,2,0,2,3]].reshape(-1,3))
        if e>0:clean(ow,np.sort(so(t_)),np.sort(so(np.r_[a0+L-.02,t_[t_>a0+L+.1]])))
    # ---- 中间：防撞头、石岛、16 米缺口（活动护栏）、绿篱的头
    isl=lambda t0,t1,r,round0,round1:[(x,t) for x,t in(([(-r,t0),(r,t0)] if not round0 else [(r*math.cos(a),t0+r*math.sin(a)+r) for a in np.linspace(np.pi,2*np.pi,13)])+([(r,t1),(-r,t1)] if not round1 else [(r*math.cos(a),t1-r+r*math.sin(a)) for a in np.linspace(0,np.pi,13)]))]
    def raise_(q,h0,h1,mat,col,b=.03,ring=None):
        q=np.array(q);w=lambda q,h:np.array([yt_(so(t),x,h) for x,t in q]);c=fix(q);i=inset(c,b);V=np.r_[w(c,h0),w(c,h1-b),w(i,h1)];n=len(c);j=np.arange(n);k_=(j+1)%n;ct=w([c.mean(0)],h0)[0];F=np.r_[np.c_[j,k_,k_+n],np.c_[j,k_+n,j+n],np.c_[j+n,k_+n,k_+2*n],np.c_[j+n,k_+2*n,j+2*n]];D=V[F].mean(1)-ct;D[:,1]=.05;U=np.r_[c,c+[0,h1-h0],i];put(ow,mat,V,F,U,col,D);v,f=tri(i);V=w(v,h1);put(ow,mat,V,f,v,col,up);COL.append(np.concatenate([V[f].reshape(-1,3),np.r_[w(c,h0),w(c,h1)][np.r_[np.c_[j,k_,k_+n],np.c_[j,k_+n,j+n]]].reshape(-1,3)]));return i
    raise_(isl(.02,9.,1.20,False,True),-.2,.16,'石',hexs(C['路缘']));raise_(isl(.02,8.72,.98,False,True),.1,.172,'铺石',hexs(C['走道']),.004)
    gy=hexs('#aeb5b2');yl=hexs('#e3b23a')          # 防撞头：真的那种，镀锌波形板一节套一节，里面一格一格会压扁，头上黄黑圆鼻子
    Yp=lambda t,x,h:yt_(so(t),x,h)
    def wave(ta,tb,xa,xb,h0,rows,ob_2,sd_,col=gy,n=7):          # 波形板，朝 x 的 sd_ 那边鼓；两面都有
        pr=[(0.,-.165),(.004,-.15)];[pr.extend([(.052,h-.045),(.056,h-.025),(.056,h+.025),(.052,h+.045),(.006,h+.075)]) for h in rows];pr+=[(.004,rows[-1]+.088),(0.,rows[-1]+.10)];pr[0]=(0.,rows[0]-.10);pr[1]=(.004,rows[0]-.088)
        pr=np.array(pr);tt=np.linspace(ta,tb,n);m_=len(pr);V=np.concatenate([[Yp(t,np.interp(t,[min(ta,tb),max(ta,tb)],[xa,xb] if ta<tb else [xb,xa])+sd_*a,h0+b) for a,b in pr] for t in tt]);i_2,j_2=np.meshgrid(np.arange(n-1),np.arange(m_-1),indexing='ij');a=(i_2*m_+j_2).ravel();F=np.r_[np.c_[a,a+m_+1,a+1],np.c_[a,a+m_,a+m_+1]];s_=D3(at(so(3.))[1])*sd_
        put(ob_2,'漆',V,F,None,col,s_);put(ob_2,'漆',V-s_*.004,F,None,col*.8,-s_)
    for i in range(5):
        t0=1.20+i*1.0;w_=.47-.022*i
        for e in(-1,1):wave(t0-.05 if i else t0,t0+1.12,e*(w_+.004*(i%2)),e*(w_-.014+.004*(i%2)),.505,(-.19,0.,.19),ow,e);[tube(ow,'漆',[Yp(t0+.10,e*(w_-.002),h),Yp(t0+.10,e*(w_+.022),h)],.016,gy*.7,8) for h in(.40,.60)]
        bx(ow,'漆',Yp(t0+.03,0,.50),u3,up,(w_-.01,.285,.025),hexs('#7d8683'),.006);bx(ow,'漆',Yp(t0+.03,0,.195),u3,up,(w_+.02,.025,.07),hexs('#565f5c'),.006)          # 横隔板、滑脚
        a,b=Yp(t0+.04,0,.765),Yp(t0+.99,0,.765);bx(ow,'漆',(a+b)/2,b-a,up,(.490,.012,w_-.05),hexs('#4a5250'),.006)          # 盖板
    bar(ow,'漆',Yp(1.2,0,.19),Yp(6.3,0,.19),.20,.05,hexs('#565f5c'),.006)          # 地上的轨
    n_2=17;th_=np.linspace(0,np.pi,n_2);V=[];UV=[]
    for h,g_ in((.20,0),(.80,1)):
        for v in th_:V.append(Yp(6.18+.40*math.sin(v),.40*math.cos(v),h));UV.append(((7.02+.96*v/np.pi)/8.,(.62 if g_ else 1.05)/NR))
    V=np.array(V);F=[f for q in range(n_2-1) for f in((q,q+1,n_2+q+1),(q,n_2+q+1,n_2+q))];ct=Yp(6.0,0,.5);put(ow,'牌',V,F,np.array(UV),(1,1,1),V[np.array(F)].mean(1)-ct,smooth=True);tp=np.r_[V[n_2:],[Yp(6.18,0,.80)]];put(ow,'漆',tp,[(q,q+1,n_2) for q in range(n_2-1)],None,yl,up)
    for q in(-.27,.27):bar(ow,'漆',Yp(6.02,q,.17),Yp(6.02,q,1.05),.05,.05,gy*.8,.006)          # 大箭头牌的两根柱子
    c=Yp(6.06,0,1.50);bx(ow,'漆',c,u3,up,(.355,.66,.018),gy,.006);sgn(ow,c+n3*.0195,u3,up,.68,1.29,(7,0,1,1.9));COL.append(fr.p(np.array([(-.5,0),(.5,0),(.5,1.8),(-.5,0),(.5,1.8),(-.5,1.8)]),6.4))
    gr_=hexs(C['栏杆'])          # 活动护栏：一节一节的钢护栏，平时锁在一起，修路、救援时拆开，两边的车可以换过去
    for t in np.arange(9.9,24.6,2.1):
        t2_=min(t+2.1,25.);L_=t2_-t;a,b=Yp(t,0,0),Yp(t2_,0,0)
        for q in(.28,L_-.28):
            bx(ow,'漆',Yp(t+q,0,.022),u3,up,(.235,.018,.09),hexs('#565f5c'),.006);bar(ow,'漆',Yp(t+q,0,.03),Yp(t+q,0,.80),.085,.11,gr_,.008,up=n3)
            for e in(-1,1):bar(ow,'漆',Yp(t+q,e*.20,.045),Yp(t+q,e*.045,.26),.05,.02,gr_*.9,.003);bx(ow,'漆',Yp(t+q,e*.060,.52),u3,up,(.022,.11,.04),gr_*.9,.004);bx(ow,'反光',Yp(t+q,e*.0445,.755),n3,up,(.030,.022,.003),hexs(C['反光']),.001);tube(ow,'漆',[Yp(t+q,e*.088,.52),Yp(t+q,e*.104,.52)],.015,gy*.7,8)
        for e in(-1,1):wave(t+.012,t2_-.012,e*.080,e*.080,.52,(-.085,.085),ow,e,gy,4)
        tube(ow,'漆',[a+up*.815,b+up*.815],.034,gr_,12);tube(ow,'漆',[b+up*.815-(b-a)*.035,b+up*.815+(b-a)*.035],.040,gr_*.85,12)
        V=np.array([a,b,b+up*.9,a+up*.9]);COL.append(V[[0,1,2,0,2,3]])
    raise_(isl(25.3,EXT,1.50,True,False),-.2,.18,'石',hexs(C['路缘']))
    # 绿篱：一格一格，顶上圆一点
    q=isl(25.62,EXT-.02,1.20,True,False);c=fix(np.array(q));rr=np.random.default_rng(9);lv=[(0,.18),(.05,.5),(.04,.78),(-.10,.92),(-.35,.99)];V=[];n=len(c)
    for b,h in lv:i=inset(c,max(-b,0)+.02) if b<0.02 else c;V.append(np.array([yt_(so(t),x,h) for x,t in i]))
    V=np.concatenate(V);ct=V.mean(0);F=[];
    for a in range(len(lv)-1):
        for j in range(n):j2=(j+1)%n;F+=[(a*n+j,a*n+j2,(a+1)*n+j2),(a*n+j,(a+1)*n+j2,(a+1)*n+j)]
    F=np.array(F);put(ow,'草地',V,F,V[:,[0,1]]/1.2,hexs('#47703a'),V[F].mean(1)-ct,smooth=True);v,f=tri(inset(c,.37));put(ow,'草地',np.array([yt_(so(t),x,.99) for x,t in v]),f,v/1.2,hexs('#47703a'),up)
    LF=[]          # 叶子面：绿篱不是一块平板
    for a in range(len(c)):
        A,B=c[a],c[(a+1)%n];L=np.hypot(*(B-A))
        for _ in range(int(L*46)):
            z=A+(B-A)*rr.uniform();h=rr.uniform(.2,.97);LF.append((yt_(so(z[1]),z[0],h),D3(p.r)*0+((yt_(so(z[1]),z[0]*1.2+1e-6,h)-yt_(so(z[1]),0,h)))))
    ins=Polygon(c)
    for _ in range(int(ins.area*60)):
        x,t=rr.uniform(-1.15,1.15),rr.uniform(25.7,EXT-.05)
        if ins.contains(Point(x,t)):LF.append((yt_(so(t),x,1.0),up))
    HEDGE=[(a,b/np.linalg.norm(b)) for a,b in LF];IN.setdefault('叶',[]).append((ow,HEDGE,['#4f7c3c','#5f8f49','#72a354','#8ab965'],.100))
    ta=np.r_[TH+.02,np.arange(2,12,1.),np.arange(12,EXT+.1,2.)];sa=np.sort(so(ta));strip(ow,'柏油',[(x,0.) for x in np.r_[-13,-11.5,-10,-8.5,-7,-5.5,-4,-2.5,-1,1,2.5,4,5.5,7,8.5,10,11.5,13]],sa,(lambda f:np.repeat(hexs(C['柏油'])*(1-f)+hexs('#83878e')*f,18,0))(np.clip((np.abs(sa-p.s)-1)/14,0,1)[:,None]),(0,1),uvx=True,f3=Y3,nc=False,smooth=True,coll=True);strip(ow,'柏油',[(-13,-.03),(13,-.03)],np.sort(so(np.array([EXT-.1,EXT+.25]))),hexs('#83878e'),(0,1),uvx=True,f3=Y3,nc=False)          # 压在外面的路下面，接口不露缝
    for e in(-1,1):
        strip(ow,'石',[(e*13.,.0),(e*13.01,-.4)],sa,C['土'],(e,0),f3=Y3,nc=False)
        for u,w_ in zip(LN_,(.15,.13,.15)):strip(ow,'标线',[(e*u-w_/2,.006),(e*u+w_/2,.006)],sa,C['标线'],(0,1),uvx=True,f3=Y3,nc=False)
    # ---- 标线：路肩收窄的斜条（进洞那边的外侧）
    en=-1 if p.sg>0 else 1;rx=lambda t,x,h=.008:yt_(so(t),x,h)
    for t in np.arange(5,20,2.):
        a,b=10.95,Uo(t)-.12
        if b-a>.3:V=[rx(t,en*a),rx(t+.45,en*a),rx(t+.45+(b-a)*.6,en*(Uo(t+1)-.12)),rx(t+(b-a)*.6,en*(Uo(t+1)-.12))];quad(ow,'标线',V,hexs(C['标线']),up)
    # ---- 进洞那边：三角牌 + 长度
    c=yt_(so(23.),en*13.42,0);tube(ow,'漆',[c-up*.3,c+up*3.38],.045,hexs('#a9afa5'),12)
    bx(ow,'漆',c+up*2.90+n3*.056,u3,up,(.10,.34,.014),IR,.004);extr(ow,'漆',[[(-.52,2.545),(.52,2.545),(0,3.465)]],lambda a,h,d:c+u3*a+up*h+n3*d,.068,.0785,GY,.003);
    V=[c+up*(2.98+h)+u3*x+n3*.0800 for x,h in((-.50,-.42),(.50,-.42),(0,.46))];uv=np.array([(x,y) for x,y in((2+.10,2-.10),(4-.10,2-.10),(3,.10))])/[8.,NR];put(ow,'牌',V,[(0,1,2)],uv,(1,1,1),n3)
    bx(ow,'漆',c+up*2.36+n3*.055,u3,up,(.40,.17,.012),hexs(C['白']),.005);sgn(ow,c+up*2.36+n3*.0685,u3,up,.76,.32,(0,2,2,1))
# ================= 地面：挖坡
SLIT=sh.union_all(slit);VGA=[];PTS=[]
def mesh(P,p,area,step,ob,q):
    PV=[];idx={};sg=[]
    def vid(c):
        k=(round(c[0],3),round(c[1],3))
        if k not in idx:idx[k]=len(PV);PV.append(k)
        return idx[k]
    lines=[P.exterior]+[sh.segmentize(g.boundary,step) for g in sh.get_parts(SLIT) if g.intersects(P)];t=np.arange(-46,EXT+.1,1.5);s=p.s-p.sg*t;c,n,_=at(s)
    for a in BRK:
        for e in(-1,1):lines.append(LS((c[:,:2]+n*e*a)[t>(-TH if a<16 else -99)]).intersection(P.buffer(-.02)))
    lines.append(LS([p.xy(x,-TH-2.4) for x in np.arange(-40,41,2.)]))
    for g in sh.get_parts(sh.union_all([g.intersection(P) for g in lines],grid_size=.004)):
        if g.geom_type!='LineString':continue
        z=sh.get_coordinates(g)
        for a,b in zip(z[:-1],z[1:]):
            i,j=vid(a),vid(b)
            if i!=j:sg.append((i,j))
    r=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),f'pq{q}a{area}YY');V2=r['vertices']+[OX,OZ];F=r['triangles'];ct=V2[F].mean(1);_,d_c,_=sx(ct[:,0],ct[:,1]);_,t_c=p.loc(ct[:,0],ct[:,1]);a_c=np.abs(d_c);F=F[sh.contains_xy(P.difference(SLIT),ct[:,0],ct[:,1])&~((a_c<APR)&(t_c>0))];return V2,F
# 沟边、坡脚那几条线上的点，往里外各取一边会跳：用三角形中间的位置决定
def hground(V2,F):
    g=ground(V2[:,0],V2[:,1]);_,d,rz=sx(V2[:,0],V2[:,1]);return g
for p,P in zip(PO,PATCH):
    V2,F=mesh(P,p,1.6,.5,'盖土',25);g=hground(V2,F);VG=np.c_[V2[:,0]-OX,g,V2[:,1]-OZ];put('盖土_'+p.nm,GM,VG,F,V2/2.4,GC(V2[:,0],V2[:,1],g,np.clip(sh.distance(P.exterior,sh.points(V2[:,0],V2[:,1]))/7,0,1)),up,smooth=True);COL.append(VG[F].reshape(-1,3));VGA.append((VG,F,V2));PTS.append(VG[np.unique(F)])
    from collections import Counter
    ec=Counter(tuple(sorted(q)) for f in F for q in((f[0],f[1]),(f[1],f[2]),(f[2],f[0])));on=sh.distance(P.exterior,sh.points(V2[:,0],V2[:,1]))<.02
    for (i,j),n_ in ec.items():          # 裙边：往下 0.9，接缝不露光
        if n_==1 and on[i] and on[j]:
            t_=V2[j]-V2[i];o_=np.array([t_[1],-t_[0]])/max(np.linalg.norm(t_),1e-6);o_=-o_ if P.contains(Point(*((V2[i]+V2[j])/2+o_*.2))) else o_;q_=[VG[i],VG[j],VG[j]+[o_[0]*.3,-.9,o_[1]*.3],VG[i]+[o_[0]*.3,-.9,o_[1]*.3]];put('盖土_'+p.nm,GM,np.array(q_),[(0,1,2),(0,2,3)],np.array([(a[0],a[2]) for a in q_])/2.4,GC(np.array(q_)[:,0]+OX,np.array(q_)[:,2]+OZ,np.array(q_)[:,1],0.),up)
    # ---- 坡脚的矮石墙、平台的排水沟、急流槽（side.py，整条高速一样）
    ow='护坡_'+p.nm;rg_=np.random.default_rng(31);so=lambda t,p=p:p.s-p.sg*t
    for e in(-1,1):stonewall(ow,so(.01),so(EXT),e,rg_);benchdrain(ow,so(2.),so(EXT),e);gridbars(ow,so(.5),so(EXT),e,rg_);chute(ow,so(26.),e,rg_)
# ---- 洞身中间山太薄的地方：补的土
for k_f,P in enumerate(FPATCH):
    r=TR.triangulate(dict(vertices=np.array(P.exterior.coords)[:-1]-[OX,OZ],segments=[(i,(i+1)%(len(P.exterior.coords)-1)) for i in range(len(P.exterior.coords)-1)]),'pq25a3YY');V2=r['vertices']+[OX,OZ];F=r['triangles'];g=ground(V2[:,0],V2[:,1]);VG=np.c_[V2[:,0]-OX,g,V2[:,1]-OZ];nm_='盖土_补'+str(k_f+1)
    put(nm_,GM,VG,F,V2/2.4,GC(V2[:,0],V2[:,1],g,np.clip(sh.distance(P.exterior,sh.points(V2[:,0],V2[:,1]))/7,0,1)),up,smooth=True);COL.append(VG[F].reshape(-1,3));PTS.append(VG[np.unique(F)]);b_=np.array(P.exterior.coords);c_f=np.array(P.representative_point().coords[0]);hb=ground(b_[:,0],b_[:,1])
    for i in range(len(b_)-1):
        t_=b_[i+1]-b_[i];o_=np.array([t_[1],-t_[0]])/max(np.linalg.norm(t_),1e-6);o_=-o_ if P.contains(Point(*((b_[i]+b_[i+1])/2+o_*.1))) else o_;A,B=(np.array([b_[j][0]-OX,hb[j],b_[j][1]-OZ]) for j in(i,i+1));w_=np.array([o_[0]*.3,-.9,o_[1]*.3]);q_=[A,B,B+w_,A+w_];put(nm_,GM,np.array(q_),[(0,1,2),(0,2,3)],np.array([(a[0],a[2]) for a in q_])/2.4,GC(np.array(q_)[:,0]+OX,np.array(q_)[:,2]+OZ,np.array(q_)[:,1],0.),up)
# ---- 藤
def leafs(ob,P,N,r,cols,rg):
    V=[];Fq=[];cc=[];NN_=[]
    for q,n in zip(P,N):
        j=n+rg.normal(0,.35,3);j/=np.linalg.norm(j);a=np.cross(j,up+rg.normal(0,.3,3));a/=np.linalg.norm(a);b=np.cross(j,a);b=b if b[1]<0 else -b;s=r*rg.uniform(.75,1.25);o=len(V);V+=[q+(a*x+b*y)*s+j*z for x,y,z in((0,-.45,0),(.5,-.15,-.01),(.28,.35,0),(0,.75,-.015),(-.28,.35,0),(-.5,-.15,-.01))];Fq+=[(o,o+i,o+i+1) for i in range(1,5)];cc+=[tone(cols[int(rg.integers(len(cols)))],.05,rg)]*6;NN_+=[n]*6
    add(ob,'叶',V,Fq,None,np.array(cc),N=np.array(NN_))
for ow,H_,cols,r in IN['叶']:leafs(ow,[a for a,_ in H_],[b for _,b in H_],r,cols,np.random.default_rng(3))
for p in PO:
    n3=D3(p.o);u3=np.cross(up,n3);fr=Fr(W3(p.c,p.z),u3)
    for c0,n_ in((-17.6,40),(18.4,26),(-2.2,0)) if not SAND else ():
        rg=np.random.default_rng(int(20+c0));P=[]
        for _ in range(n_):
            x=c0+rg.normal(0,1.5);l=rg.uniform(.5,3.0)*math.exp(-((x-c0)/2.6)**2);m=int(l/.055)+4
            for i in range(m):x+=rg.normal(0,.03);h=COPF(x)+.33-l*i/m;P.append(fr.p([(x+rg.normal(0,.05),h)],.34 if h>COPF(x)-.03 else .12+rg.uniform(0,.05))[0])
            for i in range(9):P.append(fr.p([(x+rg.normal(0,.2),COPF(x)+.31+rg.uniform(0,.05))],rg.uniform(-.9,.25))[0])
        if P:leafs('藤_'+p.nm,np.array(P),np.tile(n3*.8+up*.5,(len(P),1)),.105,['#6f9a4a','#83ab58','#5d8742','#8fb562'],rg)
# ---- 草
INST=[];rg=np.random.default_rng(4)
for (VG,F,V2),p in zip(VGA,PO):
    A_=np.linalg.norm(np.cross(VG[F[:,1]]-VG[F[:,0]],VG[F[:,2]]-VG[F[:,0]]),axis=1)/2;ct=V2[F].mean(1);u,t=p.loc(ct[:,0],ct[:,1]);_,d,_=sx(ct[:,0],ct[:,1]);a=np.abs(d);dens=(0. if SAND else 1.)*np.where((t>-TH)&(a<WLB+.1),0,np.where(np.hypot(np.maximum(a-16,0),t)<26,7,2.5))
    GT=tint(ct[:,0],ct[:,1],np.clip(sh.distance(PATCH[PO.index(p)].exterior,sh.points(ct[:,0],ct[:,1]))/7,0,1))
    s_g,_,_=sx(ct[:,0],ct[:,1]);e_g=np.sign(d);dens=np.where(np.any([(np.abs(s_g-q)<.75)&(e_g==f)&(a>SHB-.7)&(a<27.3) for q,f in CHUTE] or [np.zeros(len(a),bool)],axis=0)|((a>CU0+CB*CSL+.4)&(a<CU0+CB*CSL+1.35)),0,dens)
    for i in np.repeat(np.arange(len(F)),rg.poisson(A_*dens)):
        a,b=rg.uniform(size=2);a,b=(1-a,1-b) if a+b>1 else (a,b);q=VG[F[i,0]]*(1-a-b)+VG[F[i,1]]*a+VG[F[i,2]]*b;INST.append((q[0],q[1]-.01,q[2],rg.uniform(0,6.28),rg.uniform(.9,1.7),*np.clip(hexs(C['草'])*GT[i]*rg.uniform(.97,1.06),0,1)))
if not INST:INST=[(0,-99.,0,0,.01,0,0,0)]
_I=np.array(INST);_s,_d,_=sx(_I[:,0]+OX,_I[:,2]+OZ);INST=[q for q,k in zip(INST,~((np.abs(_d)<WLB+.06)&((_s<-TH+.2)|(_s>LEN+TH-.2)))&~np.any([(np.abs(_s-q)<.95)&(np.sign(_d)==f)&(np.abs(_d)>SHB-.75)&(np.abs(_d)<27.3) for q,f in CHUTE]+[np.zeros(len(_I),bool)],axis=0)) if k]          # 急流槽里不长草
np.concatenate(PTS).astype(np.float32).tofile(OUT+'盖土点.bin');print('盖土',sum(len(f) for _,f,_ in VGA),'草',len(INST))
# ---- 挡光壳：太阳不会漏进洞里
for T.k,T.n in((-1,'左'),(1,'右')):
    pr=arch(.45,-.3,25);s=np.arange(.3,LEN-.2,4.);m=len(pr);n=len(s);V=X3(np.repeat(s,m),np.tile(pr[:,0],n),np.tile(pr[:,1],n));i,j=np.meshgrid(np.arange(n-1),np.arange(m-1),indexing='ij');a=(i*m+j).ravel();FF=np.r_[np.c_[a,a+m+1,a+1],np.c_[a,a+m,a+m+1]];add('挡光壳','影',V,np.r_[FF,FF[:,::-1]],None,(0,0,0))
