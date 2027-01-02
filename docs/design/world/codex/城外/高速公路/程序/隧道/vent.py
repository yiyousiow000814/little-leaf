# ================= 1000 米以上：通风井。洞顶各开一个长风口，用竖井通到山坡上的石头小塔。位置在 cfg.py 的「井」
VS=cfg.Q.get('井')
if VS:
    gy_v=hexs('#5d665f');dk=hexs('#23282a');vh=lambda x:SPR+RISE*math.sqrt(max(0,1-(x/W)**2))
    for T.k,T.n in((-1,'左'),(1,'右')):
        e=-T.k;ob=f'设备{T.n}_{CH(VS)+1}';x0,x1=sorted((e*.75,e*2.95));xs=np.linspace(x0,x1,7)          # 风口靠中间那一边，在电缆架和灯带之间
        V=np.array([at_(VS+d,x,vh(x)-.012) for d in(-3,3) for x in xs]);put(ob,'漆',V,[f for i in range(6) for f in((i,i+1,i+8),(i,i+8,i+7))],None,dk,-up)
        for x in(x0,x1):bar(ob,'漆',at_(VS-3.06,x,vh(x)-.03),at_(VS+3.06,x,vh(x)-.03),.10,.07,gy_v,.008)
        for d in np.linspace(-3,3,4):
            for a,b in zip(xs[:-1],xs[1:]):bar(ob,'漆',at_(VS+d,a,vh(a)-.03),at_(VS+d,b,vh(b)-.03),.08,.07,gy_v,.006)
        for x in np.linspace(x0,x1,13)[1:-1]:
            for d in(-3,-1,1):bar(ob,'漆',at_(VS+d+.04,x,vh(x)-.028),at_(VS+d+1.96,x,vh(x)-.028),.035,.045,gy_v*1.12,.004)
        for x in(x0,x1):
            for d in np.linspace(-2.7,2.7,7):bx(ob,'漆',at_(VS+d,x,vh(x)-.068),frame(VS)[0],up,(.018,.008,.018),gy_v*.7,.003)
    # 山坡上的小塔：沙石色的石墙，四面百叶，平顶压顶，背路那面一扇铁门
    ob='通风井';T_,N_=frame(VS);o0=yt_(VS,0,0);hq=[float(hm(o0[0]+OX+T_[0]*a+N_[0]*b,o0[2]+OZ+T_[2]*a+N_[2]*b)) for a in(-3.6,0,3.6) for b in(-3,0,3)];gd=lambda n_,h_:float(hm(o0[0]+OX+n_[0]*(h_+.9),o0[2]+OZ+n_[2]*(h_+.9)));DN=max([(gd(n_,h_),i) for i,(n_,h_) in enumerate(((T_,3.0),(-T_,3.0),(N_,2.4),(-N_,2.4)))]);g0=min(hq);g1=DN[0]-.02;C0=np.array([o0[0],g1,o0[2]]);rv=np.random.default_rng(77);A_,B_=3.0,2.4;Hv=5.6
    pal=['#d8b48a','#cda67b','#e0c19b','#c79c70','#d3ad83']
    bx(ob,'石',C0+up*((g0-g1)/2-.35),T_,up,(A_+.45,(g1-g0)/2+.55,B_+.45),hexs('#b79a78'),.04)
    for i_n,(n_,u_,h_,w_) in enumerate(((T_,N_,A_,B_),(-T_,N_,A_,B_),(N_,T_,B_,A_),(-N_,T_,B_,A_))):
        u3=np.cross(up,n_);f=Fr(C0+n_*h_,u3);vw=w_-.55;hole=sh.box(-vw,3.05,vw,5.0);door=sh.box(-.55,.2,.55,2.35) if i_n==DN[1] else sh.Point(0,-9).buffer(.01);ashlar(ob,'石',sh.box(-w_,.15,w_,Hv).difference(hole).difference(door),f,pal,rh=.40,ln=(.55,1.15),depth=.07,bev=.016,joint=.011,rg=rv,mort=hexs('#a98a66') if False else '#a98a66')
        V=f.p(np.array([(-w_,.1),(w_,.1),(w_,Hv),(-w_,Hv)]),-.30);put(ob,'石',V,[(0,1,2),(0,2,3)],None,dk*1.2,n_)
        for a,b in(((-w_+.01,0),(-w_+.01,Hv)),((w_-.01,0),(w_-.01,Hv))):pass
        for h in np.arange(3.14,4.95,.235):c=f.p((0,h),-.12)[0];d=up*.80-n_*.0;q=(n_*.72-up*.55);q/=np.linalg.norm(q);bx(ob,'漆',c,u3,q,(vw-.03,.135,.014),hexs('#8a6a4e'),.004)
        for x in(-vw+.02,0,vw-.02):bar(ob,'漆',f.p((x,3.05),-.05)[0],f.p((x,5.0),-.05)[0],.07,.09,hexs('#6e543f'),.008,up=n_)
        bx(ob,'石',f.p((0,3.0),.03)[0],u3,up,(vw+.16,.07,.16),hexs('#e6cda9'),.015);bx(ob,'石',f.p((0,5.08),.03)[0],u3,up,(vw+.16,.09,.14),hexs('#e6cda9'),.015)
        if i_n==DN[1]:
            bx(ob,'漆',f.p((0,1.27),-.14)[0],u3,up,(.53,1.06,.03),hexs('#4f7f7a'),.008);bx(ob,'石',f.p((0,2.44),.03)[0],u3,up,(.72,.09,.12),hexs('#e6cda9'),.015);bx(ob,'石',f.p((0,.10),.28)[0],u3,up,(.75,.10,.34),hexs('#c9ab86'),.02)
            for s_ in(-1,1):bar(ob,'石',f.p((s_*.60,.2),-.02)[0],f.p((s_*.60,2.35),-.02)[0],.10,.20,hexs('#e0c6a2'),.012,up=n_)
            for h in(.55,2.0):bx(ob,'漆',f.p((-.44,h),-.095)[0],u3,up,(.07,.05,.014),hexs('#3d6661'),.004)
            bar(ob,'漆',f.p((.40,1.16),-.07)[0],f.p((.40,1.34),-.07)[0],.03,.03,hexs('#c9a24e'),.006,up=n_);bx(ob,'漆',f.p((.40,1.25),-.10)[0],u3,up,(.035,.12,.012),hexs('#3d6661'),.004)
            for h in np.arange(.5,.95,.11):bx(ob,'漆',f.p((0,h),-.105)[0],u3,up,(.30,.022,.010),hexs('#3d6661'),.003)
        COL.append(f.p(np.array([(-w_-.4,-1.),(w_+.4,-1.),(w_+.4,Hv+.4),(-w_-.4,-1.),(w_+.4,Hv+.4),(-w_-.4,Hv+.4)]),.05))
    for h,w_,t,c in((Hv+.10,.16,.10,'#e6cda9'),(Hv+.32,.42,.13,'#c46f45'),(Hv+.52,.20,.08,'#d98b5f')):bx(ob,'石',C0+up*h,T_,up,(A_+w_,t,B_+w_),hexs(c),.03)
    GEAR['通风井']=dict(离起点=VS,中心=[round(float(C0[0]+OX),2),round(float(C0[2]+OZ),2)],地面高=round(g1,2),高=round(Hv+.6,2))
