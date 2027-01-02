R7=random.Random(5)
def jarwall(a,b,z0f,h,seed=1,th=.34,r_=.155,cop=True):   # 装坏的坛子一层一层横着垒起来的墙
    a,b=np.array(a,float),np.array(b,float);Ln=np.linalg.norm(b-a)
    if Ln<.3:return
    d=(b-a)/Ln;nn=np.array([-d[1],d[0]]);R=random.Random(seed);f=lambda t,o,z:L(*(a+d*t+nn*o),z);rows=max(1,round(h/(r_*1.78)));far=DC(*((a+b)/2))>38
    zb=lambda t:z0f(t) if callable(z0f) else z0f
    lo=lambda t:zb(t)
    n=max(1,round(Ln/.5))
    for i in range(n):                                      # 中间的泥
        t0,t1=Ln*i/n,Ln*(i+1)/n
        q=[f(t0,-th*.36,lo(t0)-.35),f(t1,-th*.36,lo(t1)-.35),f(t1,-th*.36,lo(t1)+rows*r_*1.78),f(t0,-th*.36,lo(t0)+rows*r_*1.78)];p=[f(t0,th*.36,lo(t0)-.35),f(t1,th*.36,lo(t1)-.35),f(t1,th*.36,lo(t1)+rows*r_*1.78),f(t0,th*.36,lo(t0)+rows*r_*1.78)]
        for w in(q,p,[q[3],q[2],p[2],p[3]]):face('w3',w)
        for w in([q[0],p[0],p[3],q[3]],[q[1],p[1],p[2],q[2]]):face('w3',w)
    for k in range(rows):
        t=r_+(k%2)*r_
        while t<Ln-r_*.6:
            z=lo(t)+r_*.98+k*r_*1.78;m=R.choice(['ter','ter2','ter','ter2','raw2','gl2','gl0' if R.random()<.4 else 'ter','ter2']);rr=r_*R.uniform(.92,1.)
            for o in(-1,1):
                cyl(m,f(t,o*th*.30,z),f(t,o*th*.5,z),rr,10 if far else 16)
                if not far:cyl('dark',f(t,o*th*.502,z),f(t,o*th*.506,z),rr*R.uniform(.50,.68),12)
            t+=r_*2
    if cop:
        n=max(1,round(Ln/.42))
        for i in range(n):
            t0,t1=Ln*i/n+.006,Ln*(i+1)/n-.006;z=lo((t0+t1)/2)+rows*r_*1.78;g=Fr((a+d*t0)[0]-OX,(a+d*t0)[1]-OY,math.atan2(d[1],d[0]),z);g.box(R.choice(['ro','ro1','ro2']),0,-th*.62,-.01,t1-t0,th*.62,.07)
def brick(a,b,top,bot,seed=1,cop=True,th=.17):                # 挡土的红岩砖墙，a 到 b；一层砖一层泥
    a,b=np.array(a,float),np.array(b,float);Ln=np.linalg.norm(b-a);d=(b-a)/Ln;R=random.Random(seed);tf=top if callable(top) else (lambda t:top);n=max(1,round(Ln/.46))
    for i in range(n):
        t0,t1=Ln*i/n,Ln*(i+1)/n;tt=tf((t0+t1)/2);z=bot;k=0;g=Fr((a+d*t0)[0]-OX,(a+d*t0)[1]-OY,math.atan2(d[1],d[0]),0)
        while z<tt-.02:
            hh=min(.235,tt-z);e=.006
            for j,(p,q) in enumerate(((0,.5),(.5,1)) if k%2 else ((0,1),)):g.box('sr%d'%R.randrange(4),(t1-t0)*p+e,-th+R.uniform(0,.014),z+e,(t1-t0)*q-e,th-R.uniform(0,.014),z+hh-e)
            z+=hh;k+=1
        g.box('snr',0,-th+.02,bot,t1-t0,th-.02,tt-.01)
        if cop:g.box(R.choice(['ro','ro1','ro2']),.004,-th-.05,tt,t1-t0-.004,th+.05,tt+.07)
for i_,c_ in enumerate(('#a9684e','#b5745a','#9c5d46','#bb7f62')):mat('sr%d'%i_,c_,var=.05)
mat('snr','#7d4a39')
def mwall(a,b,h=1.05):                                    # 街边的矮墙：下面砖，上面坛子
    a,b=np.array(a,float),np.array(b,float);Ln=np.linalg.norm(b-a)
    if Ln<.3:return
    d=(b-a)/Ln;m=max(1,round(Ln/1.9))                      # 上坡时一段一段升高
    for i in range(m):
        p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m;z=[H(*(p+(q-p)*k)) for k in(0,.5,1)];zt=max(z)+.16;brick(p,q,zt,min(z)-.35,int(p[0]*7+i),False,.19);jarwall(p,q,zt,h-.2,int(p[1]*5+i))
def postjar(f,z,kind=0):                                   # 门柱上的坛子：矮脚、鼓肚、短颈、翻口、黑坛口、两只提耳；同一家左右一样
    body,glz=(('ter','gl0'),('ter2','gl1'))[kind%2];n=22
    pr=[(0,.095),(.025,.10),(.07,.145),(.14,.188),(.21,.200),(.27,.186),(.32,.148),(.35,.108),(.375,.092),(.415,.090),(.435,.112),(.455,.130),(.475,.130)]
    for (z0,r0),(z1,r1) in zip(pr,pr[1:]):f.cyl(glz if z0>=.205 else body,(0,0,z+z0),(0,0,z+z1),r0,n,r1)
    f.cyl('dark',(0,0,z+.470),(0,0,z+.4765),.102,n)
    f.cyl('ro1',(0,0,z+.196),(0,0,z+.214),.2045,n)
    for e in(-1,1):                                       # 提耳，朝左右，街上看得见
        A=[(e*.088,.408),(e*.150,.418),(e*.190,.385),(e*.196,.335),(e*.168,.292)]
        for (y0,z0),(y1,z1) in zip(A,A[1:]):f.cyl(glz,(0,y0,z+z0),(0,y1,z+z1),.017,8)
def pier(q,z,ht,seed=1,w=.23,pot_=True,jar=0):
    f=Fr(q[0]-OX,q[1]-OY,math.atan2(u_[1],u_[0]),z);R=random.Random(seed);zz=-.6;k=0
    while zz<ht-.02:
        hh=min(.23,ht-zz)
        if zz>.5 and k%4==2:f.box('b1',-w+.01,-w+.01,zz,w-.01,w-.01,zz+.10);zz+=.10
        else:
            c=R.uniform(-.08,.08);[f.box('sr%d'%R.randrange(4),p,-w,zz+.006,r1,w,zz+hh-.006) for p,r1 in((-w,c-.005),(c+.005,w))];f.box('snr',-w+.015,-w+.015,zz,w-.015,w-.015,zz+hh);zz+=hh
        k+=1
    f.box('ro1',-w-.05,-w-.05,ht,w+.05,w+.05,ht+.08)
    if pot_:postjar(f,ht+.08,jar)
def gate(a,b,inw,op,k='rd0',ch=True):     # 一整片推拉门，走在一条平的铁轨上；op=(0 关/1 开, 往哪边推)
    a,b=np.array(a,float),np.array(b,float);W=np.linalg.norm(b-a);d=(b-a)/W;inw=np.array(inw,float);mid=(a+b)/2;zc=H(*(mid+inw*1.6))
    for i,q in enumerate((a-d*.25,b+d*.25)):pier(q,zc,1.5,int(q[0]*3)+i,jar=0 if k=='rd0' else 1)
    lw=W+.44;s=op[1];sh_=(W+.06) if op[0] else 0;c_=mid+d*s*sh_+inw*.34;p=c_-d*lw/2;f=Fr(p[0]-OX,p[1]-OY,math.atan2(d[1],d[0]),zc+.012)
    x0,x1=(-.24,2*W+.35) if s>0 else (-W-.35,W+.24);r=Fr((a+inw*.34)[0]-OX,(a+inw*.34)[1]-OY,math.atan2(d[1],d[0]),zc)
    r.box('iron',x0,-.022,-.01,x1,.022,.022)
    top=lambda u:1.04+.17*math.sin(math.pi*u/lw);n=22;z0=.085
    for i in range(n):
        u0,u1=lw*i/n+.004,lw*(i+1)/n-.004;t0,t1=top(u0),top(u1);mm=k if i%3 else k+'b';A_=[f(u0,-.022,z0),f(u1,-.022,z0),f(u1,.022,z0),f(u0,.022,z0)];B_=[f(u0,-.022,t0),f(u1,-.022,t1),f(u1,.022,t1),f(u0,.022,t0)];face(mm,B_)
        for q in range(4):j=(q+1)%4;face(mm,[A_[q],A_[j],B_[j],B_[q]])
    for z in(.20,.80):
        for e in(-1,1):
            f.box('po',.0,min(e*.022,e*.04),z,lw,max(e*.022,e*.04),z+.09)
            for i in range(0,n,2):f.ball('iron',(lw*(i+.5)/n,e*.042,z+.045),.017,1,8)
    for u in(.42,lw-.42):f.cyl('iron',(u,-.03,.062),(u,.03,.062),.05,14)
    h=.42 if s>0 else lw-.42                               # 拉手在关门那一头
    for e in(-1,1):f.cyl('iron',(h,e*.085,.48),(h,e*.085,.68),.016,8);[f.cyl('iron',(h,e*.02,z),(h,e*.085,z),.012,6) for z in(.5,.66)]
