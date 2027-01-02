import ast,sys
s=open('/tmp/w12/base.py').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
# 六股主木:粗细差很多。A0 树脚 A1 上面,RHO 离树心
R("def rho(k):return 104+(62-PRI[k][2])*.35","""A0={'B':106,'D':84,'G':60,'H':49,'E':37,'C':27};A1={'B':80,'D':62,'G':45,'H':43,'E':31,'C':22};RHO={'B':86,'D':98,'G':112,'H':128,'E':136,'C':150}
WOB={'B':(.05,95,0.),'D':(.07,80,1.),'G':(.09,70,2.3),'H':(.12,62,4.),'E':(.13,52,5.2),'C':(.16,46,.7)}
def aa(k,h):h=np.asarray(h,float);a,l,p=WOB[k];return (A0[k]+(A1[k]-A0[k])*np.clip((h-40)/420,0,1)**.8)*(1+a*np.sin(h/l+p))
def rho(k):return RHO[k]
R1={14:19,3:33,8:7,7:15,12:10};R2={0:8,5:30,9:12,11:21};RF={14:1.1,3:1.45,8:.7,7:.9,12:.7,0:.65,5:1.45,9:.8,11:1.05,1:.75,2:1.5,4:.95,6:1.35,10:1.1,13:.8}""")
R("PRI={'C':(47,132,52,[1,14]),'B':(80,191,74,[2,0]),'H':(135,261,70,[4,3,5]),'D':(180,330,70,[6]),'G':(254,387,52,[10,9,8,7]),'E':(340,439,60,[13,11,12])}",
"PRI={'C':(44,150,22,[1,14]),'B':(84,186,80,[2,0]),'H':(141,254,43,[4,3,5]),'D':(188,322,62,[6]),'G':(262,392,45,[10,9,8,7]),'E':(330,446,31,[13,11,12])}")
R("[62,46,33,21,4])","[70,50,35,21,4])");R("[42,31,20,4])","[20,15,10,3])");R("[58,48,38,28,17,3])","[56,46,35,24,14,3])");R("[43,33,22,3])","[42,33,22,3])");R("[48,37,26,4])","[28,22,15,3])");R("[56,44,28,4])","[41,33,21,3])")
R("if kind==0:return cyl(rho(k)+0*h,phi(k,h),h),PRI[k][2]+0*h","if kind==0:return cyl(rho(k)+0*h,phi(k,h)+1.5*WOB[k][0]*40*np.sin(h/(WOB[k][1]*1.3)+WOB[k][2]),h),aa(k,h)")
R("(17+i%3*2)*(1-.72*ease((h-180)/290.))","R2[i]*(1-.72*ease((h-180)/290.))*(1+.1*np.sin(h/37+i))")
R("PRI[k][2]*.55*(1-.45*ease((h-130)/110.))","R1[i]*(1-.5*ease((h-130)/110.))")
R("rad=w*(1.1+2.7*np.exp(-(R-132)/66));","rad=w*RF[i]*(1.1+2.7*np.exp(-(R-132)/66))*(1+.13*np.sin(R/41+i*2.1));")
R("(PRI[k][2]/(PRI[k][2]+PRI[k2][2]))","(A0[k]/(A0[k]+A0[k2]))")
R("(('C','B',150,470,17),('B','H',165,455,19),('E','C',120,440,22),('H','D',150,460,18),('D','G',130,450,20),('G','E',140,430,18))","(('C','B',180,470,7),('B','H',150,470,15),('E','C',105,432,32),('H','D',210,440,9),('D','G',120,455,26),('G','E',150,400,12))")
R("for a in((33,275,460,178,12),(163,165,325,180,11),(300,120,330,180,13)):loop(*a)","for a in((33,275,460,190,6),(163,165,325,205,19),(300,120,330,190,9),(215,300,470,190,4.5),(20,110,250,200,5),(345,250,450,185,3.6)):loop(*a)")
R("cyl(80+64*np.sin(pi*x)**.55,ph,h)","cyl(48+96*np.sin(pi*x)**.5,ph,h)")
R("k_=3.;P=smooth(P,k_)","k_=3.\n        if j==0:P0_=P.copy();c_=ease((np.arange(len(P))-(len(q)-26))/12.)*ease(((len(q)+34)-np.arange(len(P)))/14.);P=P*(1-c_[:,None])+smooth(P,9.)*c_[:,None]\n        P=smooth(P,k_)")
# 树皮的筋:有宽有窄,不是一条条一样
R("nl=int(np.clip(round(3+big_/9),3,8));","nl=int(np.clip(round(3+big_/8),3,12));ws_=np.exp(g.normal(0,.75,nl));ws_=np.maximum(ws_/ws_.sum(),.03);ws_=ws_/ws_.sum()*tau;cs0=np.cumsum(ws_)-ws_/2;hs_=np.clip(.62+.5*np.sqrt(ws_/ws_.max())+g.normal(0,.09,nl),.5,1.12);")
R("cj=j*W0+g.uniform(-.28,.28)*W0+","W0=ws_[j];cj=cs0[j]+");R("+.3*W0*np.sin(x/g.uniform(70,130)+g.random()*6);wj=W0*g.uniform(.62,.95)*","+.22*np.sin(x/g.uniform(70,130)+g.random()*6)*min(1,W0/.6);wj=W0*g.uniform(.6,.85)*");R("hj=g.uniform(.75,1.05)*","hj=hs_[j]*")
R("cr_=54+36*ease((h-28)/62.)-14*ease((h-420)/140.)","cr_=54+54*ease((h-28)/80.)-32*ease((h-400)/160.)")
# 起点被夹住的路,换到往下一点的地方接
R("""'树根到主路');print('没接上的根',_m)""","""'树根到主路')
for _k in(14,30,50,75,105,140):
    if _m:print('再试',_m,_k);_m=voxroute((-330,330,-330,330,F-8,F+112),decksrc(['二段','木湾','背面低']),{i:WALK[i][_k] for i in _m if len(WALK[i])>_k+20},'树根到主路')
def _land(skip):
    r=[]
    for Y in PATHS:
        if Y['kind']!='树根' and Y['nm']!='树根到主路' or any(Y['nm']=='树根的路%d'%j for j in skip):continue
        for a_,b_,z0_,z1_,n_ in Y['segs']:
            if not n_ and b_-a_>=1.15 and abs(z1_-z0_)<.03:
                p=np.array([np.interp((a_+b_)/2,Y['u'],Y['P'][:,c]) for c in range(3)]);p[2]=z0_
                if not r or np.linalg.norm(r[-1][0]-p)>7:r.append((p,None))
    return r
for _k in(0,14,30,50,75,105):
    if _m:_m=voxroute((-330,330,-330,330,F-8,F+150),decksrc([d for d in DK if DK[d].HH.max()<150])+_land(_m),{i:WALK[i][_k] for i in _m if len(WALK[i])>_k+20},'树根到主路',2.,(1.8,9.));print('从旁边的根再试',_k,_m)
print('没接上的根',_m)""")
R("""'接到大枝',2.,(2.1,15.));print('大枝没接上',_m)""","""'接到大枝',2.,(2.1,15.))
for _k in(12,25,40,60,85,110):
    if _m:print('再试',_m,_k);_m=voxroute((-290,300,-240,300,F+500,F+650),[(_p,None)],{k:LP[k][_k,2:5] for k in _m},'接到大枝',2.,(2.1,20.))
print('大枝没接上',_m)""")
R("for dn in('木湾','木湾中','二段','过水','西段','避风弯','中段'):","for dn in DK:")
R("sorted(cc_,reverse=True)[:120]:","sorted(cc_,reverse=True)[:420]:")
R("for a in range(10,175,3):","for a in range(0,360,3):");R("for r_ in range(150,300,6):","for r_ in range(150,340,6):")
R("SMALL.append((q,w,zz))","SMALL.append((q,w,zz))") 
R("_d={id(t) for t,k in zip(_s,_k) if not k}","_d={id(t) for t,k in zip(_s,_k) if not k}|{id(t) for t in _s if np.abs(np.diff(t[1][:,2])/np.maximum(np.hypot(*np.diff(t[1][:,:2],axis=0).T),.1)).max()>1.3}")
# ==== 树冠里面也住人
R("CROWN=(cc,cr,cs,cl);","""CROWN=(cc,cr,cs,cl);_CC,_CR,_CS,_CO,_CE=[np.array(v) for v in(cc,cr,cs,co,ce)];_CT=cKDTree(_CC);NEED=[False];_NU=len(unit)
def incr(p,lim=.04):
    # 这个点在不在叶团里面
    p=np.asarray(p,float);j=_CT.query_ball_point(p,360.)
    if not j:return False
    d=p-_CC[j];o=_CO[j];a=d[:,0]*o[:,0]+d[:,1]*o[:,1];b=-d[:,0]*o[:,1]+d[:,1]*o[:,0];z=d[:,2]+.22*a;z=np.where(z<0,z/.7,z);return bool((np.sqrt((a/(_CR[j]*_CE[j]))**2+(b/_CR[j])**2+(z/(_CR[j]*_CS[j]))**2)-1).min()<lim)
""")
i=s.index("def onlimb(");j=s.index("_p=[Y for Y in PATHS if Y['nm']=='主路'",i);b=s[i:j]
assert b.count("if any(np.linalg.norm(o-q_)")==3
b=b.replace("if any(np.linalg.norm(o-q_)","if NEED[0] and not incr(o+np.array([0,0,3.])) or any(np.linalg.norm(o-q_)")
b=b.replace("g.choice(CL[K_])+g.normal(0,38),12,L[-1]*.7","g.choice(CLC[K_] if NEED[0] else CL[K_])+g.normal(0,38),12,L[-1]*.8").replace("if len(HANG)>=33","if len(HANG)>=(12 if NEED[0] else 40)")
b=b.replace("if not linkto(a_,b_,1.6,'','',False,.34):return False","if not linkto(a_,b_,1.6,'','',False,.34):return False\n        if (inbark(a_+(b_-a_)*np.linspace(0,1,24)[2:-2,None]+[0,0,1.2])<.15).any():return False")
s=s[:i]+"CLC={'B':[700,800,900,990],'G':[700,790]}\n"+b+s[j:]
R("for _ in range(want):\n    for q in range(500):\n        (k,P,Rr,L,_c,_p),c,f=wt[g.choice(len(wt),p=pw)]\n","""for _ in range(want):
    NEED[0]=_<30
    for q in range(900):
        (k,P,Rr,L,_c,_p),c,f=wt[g.choice(len(wt),p=pw)]
        if NEED[0]:
            k,P,Rr,L,_c,_p=LM[0 if g.random()<.8 else 1]
            if limbspot(P,Rr,L,g.uniform(.42,.8)*L[-1],g.choice([-1,1]),'住家','',0,'大枝'+k):break
            if q<700:continue
            NEED[0]=False
""")
R("    else:print('枝上住家放不下');break\n","    else:print('枝上住家放不下');break\nNEED[0]=False;print('树冠里',sum(bool(h.get('树冠里')) for h in HOME),'吊着',len(HANG))\n")
R("HOME.append({'门前的点'","HOME.append({**({'树冠里':True} if '大枝' in on and incr(o+np.array([0,0,3.])) else {}),'门前的点'")
R("    if len(HOME)>n0:print('盖在'","    if len(HOME)>n0:joinup(np.array(HOME[-1]['门前的点'])-O3,None,1.8,12.,('台',),'门前')\n    if len(HOME)>n0:print('盖在'")
R("'木桥':[(q+O3)","'叶门':GATES,'木桥':[(q+O3)")
LEAFY=open('/tmp/w14/leafy.py').read()
R("cc,cr,cs,cl=CROWN;N=np.concatenate(NODE)",LEAFY+"\ncc,cr,cs,cl=CROWN;N=np.concatenate(NODE)")
R("if len(STAIR.get(k,[]))>=3","if len(STAIR.get(k,[]))>=(5 if NEED[0] else 3)")
R("L_=g.uniform(5.4,8.5)*","L_=g.uniform(6.5,9.2)*");R("-g.uniform(5,26)-h]","-g.uniform(7,26)-h]")
R("    LAST['door']=surf(np.array([ud])","    LAST['wall']=(float(fw),float(fr))\n    LAST['door']=surf(np.array([ud])")
R("fl,kind,B=None,dp=None):HOME.append(","fl,kind,B=None,dp=None):\n    if 'dep' in LAST:QIANG_[len(HOME)+1]=dict(fw=round(LAST['wall'][0],3),fr=round(LAST['wall'][1],3))\n    HOME.append(")
R("CLC={'B'","QIANG_=globals().get('QIANG_',{});CLC={'B'")
R("DECKS=[];SPOT=[]","QIANG_={};DECKS=[];SPOT=[]")
R("(Path(__file__).parent/'位置.json').write_text(","(Path(__file__).parent/'墙的位置.json').write_text(json.dumps(QIANG_,ensure_ascii=False,indent=0));(Path(__file__).parent/'位置.json').write_text(")
R("np.maximum(0,-d[:,2])).argmin())","np.maximum(0,-d[:,2])+90*(N[:,3]<4)).argmin())")
i_=s.index("ROOT={};HG=");j_=s.index("# ---- 一笔到底");s=s[:i_]+open('/tmp/w14/rootsA.py').read()+s[j_:]
R("# 中间一根,往上变成最高的那枝",open("/tmp/w14/rootsB.py").read()+"for i,j in PAR.items():TUBE.append(('r'+str(i),ROOT[i][0].copy(),ROOT[i][1].copy(),1))\nfor q_,r_ in SIDE:TUBE.append(('s',q_,r_,2))\n# 中间一根,往上变成最高的那枝")
R("for i in ROOT:\n","for i in ROOT:\n    if i in PAR:continue\n")
R("b=min(((np.linalg.norm(P[:,:2]-q[0],axis=1)+0*Rr).min(),j) for j,(P,Rr,z) in ROOT.items())[1]","b=min(((np.linalg.norm(P[:,:2]-q[0],axis=1)-Rr).min(),j) for j,(P,Rr,z) in ROOT.items())\n    if b[0]>12:continue\n    b=b[1]")
R("# ---- 水:树杈上","""for h_ in range(0,300,20):print('量',h_,[int(env(a,h_)) for a in range(70,146,5)],'芯',int(np.hypot(*(axis(float(h_))))))
print('池',POOL.centroid.coords[0],[(int(r),int(a)%360) for r,a in zip(*pf(np.array(POOL.exterior.coords)[::4]))])
# ---- 水:树杈上""")
R("def emitbark():",open('/tmp/w14/water.py').read()+"def emitbark():")
i_=s.index("cs_=['d9f2ef'");j_=s.index("# ---- 接到大叶团的枝",i_);s=s[:i_]+open('/tmp/w14/water2.py').read()+s[j_:]
R("strip(p,np.clip(r_*.5,1.5,4.2),'树根的路%d'%i","strip(p,np.clip(r_*.5,1.5,6.5),'树根的路%d'%i")
R("HOME=[];BODY=[]","# 找一个水能干净落下的地方:不碰木头,不碰路,洞口附近的树皮要平顺,落点在池子里\nVW=8.6;_zp=float(ground(np.array([[POOL.centroid.x,POOL.centroid.y]]))[0])\ndef _wpath(f,hh,v=VW):\n    hl=hh-7.2;r0=float(np.max([env(f+a_,hl+b_) for a_ in(-1,0,1) for b_ in(-2,0,2)]))+1.2;t=np.sqrt((F+hl-_zp-.7)/4.9)*np.linspace(0,1,60)**.75;z=hl-4.9*t*t;return r0+v*t,z\ndef _wscore(f0,hh):\n    bad=0.\n    for df in(-3.,-1.5,0,1.5,3.):\n        r,z=_wpath(f0+df,hh);P=cyl(r,np.full(60,f0+df),z);bad+=np.clip(1.6-inwood(P)[6:],0,3).sum()\n        for D in DECKS:\n            dp=np.abs((D.PH[None]-(f0+df)+180)%360-180)<1.5;dz=(D.HH[None]-z[:,None]<3)&(D.HH[None]-z[:,None]>-5);m_=dp&dz&(D.RO[None]+1.8>r[:,None]);bad+=3*m_.any(1).sum()\n        if not POOL.buffer(-6).contains(sh.Point(*P[-1,:2])):bad+=25\n    E_=np.array([[float(env(f0+a_,hh+b_)) for a_ in range(-5,6)] for b_ in range(-9,11,3)]);hd=min([abs(float(D.HH[k])-hh) for D in DECKS for k in np.flatnonzero(np.abs((D.PH-f0+180)%360-180)<6)] or [99]);bad+=1.2*np.abs(np.diff(E_,axis=1)).max()+.5*np.ptp(E_)+(40 if hd<13 else 0);return bad\n_b=min((_wscore(f_,h_),f_,h_) for f_ in np.arange(96.,122.,1.5) for h_ in range(140,200,6));WF,WH=float(_b[1]),float(_b[2]);print('瀑布出口',_b)\n_r,_z=_wpath(WF,WH);HOME=[];BODY=[(cyl(_r[k_:k_+1],np.array([WF]),_z[k_:k_+1])[0],9.) for k_ in range(0,60,3)]+[(cyl(np.array([float(env(WF,WH))-4]),np.array([WF]),np.array([WH]))[0],14.)]")
R("def joinup(p,skip","JF=[]\ndef joinup(p,skip")
R("print('头接不上',p.round(1),b[0]);return","print('头接不上',p.round(1),b[0]);JF.append(np.array(p));return")
R("_m=voxroute((-330,330,-330,330,F-8,F+112),decksrc(['二段','木湾','背面低']),{i:Q[0]","""for j_,p_ in enumerate(list(JF)):
    if p_[2]-F>530:continue
    _s=[(q_,o_) for q_,o_ in decksrc(list(DK),3) if np.hypot(*(q_-p_)[:2])<75 and abs(q_[2]-p_[2])<16]
    if _s:print('补断开的头',p_.round(),len(_s),voxroute((p_[0]-90,p_[0]+90,p_[1]-90,p_[1]+90,p_[2]-24,p_[2]+24),_s,{'头%d'%j_:p_},'补路',2.,(1.8,9.)))
def lian():
    Y_=[Y for Y in PATHS if Y['kind'] in('台','主路','接头')];X=[];I=[]
    for i,Y in enumerate(Y_):
        u=np.r_[0,np.cumsum(np.hypot(*np.diff(Y['P'][:,:2],axis=0).T))];n=max(int(u[-1]),2);v=np.linspace(0,u[-1],n);X.append(np.column_stack([np.interp(v,u,Y['P'][:,k]) for k in range(3)]));I.append(np.full(n,i))
    I=np.concatenate(I);X=np.vstack(X);W_=np.array([Y['w'] for Y in Y_]);par=list(range(len(Y_)))
    def fd(a):
        while par[a]!=a:a=par[a]
        return a
    for a,b in cKDTree(X[:,:2]).query_pairs(7.):
        i,j=I[a],I[b]
        if i!=j and abs(X[a,2]-X[b,2])<.24 and np.hypot(*(X[a,:2]-X[b,:2]))<(W_[i]+W_[j])/2+.3:par[fd(i)]=fd(j)
    lab=np.array([fd(i) for i in range(len(Y_))]);sd=[DK[n] for n in('二段','木湾','背面低')];ok_=set()
    for D in sd:p=cyl(D.RO[D.n//2:D.n//2+1]-1,D.PH[D.n//2:D.n//2+1],D.HH[D.n//2:D.n//2+1])[0];ok_.add(lab[I[np.argmin(np.linalg.norm(X-p,axis=1))]])
    return Y_,X,I,lab,ok_
for it_ in range(8):
    Y_,X_,I_,lab_,ok_=lian();g1=np.isin(lab_[I_],list(ok_));print('主路断开的块',len(set(lab_)-ok_),[ (Y['nm'],Y['P'][0].round().tolist()) for Y,l_ in zip(Y_,lab_) if l_ not in ok_ and Y['kind']=='台'])
    if g1.all():break
    d_,k_=cKDTree(X_[g1]).query(X_[~g1]);
    if len(d_)==0:break
    S0=X_[g1];U0=X_[~g1];od=np.argsort(d_);done=False;used=[]
    for q_ in od:
        if d_[q_]>60:break
        p_=U0[q_]
        if any(np.linalg.norm(p_-v)<9 for v in used):continue
        used.append(p_);s_=S0[(np.hypot(*(S0-p_)[:,:2].T)<60)&(np.abs(S0[:,2]-p_[2])<15)][::4]
        if len(s_) and not voxroute((p_[0]-85,p_[0]+85,p_[1]-85,p_[1]+85,p_[2]-22,p_[2]+22),[(v,None) for v in s_],{'接%d'%it_:p_},'补路',2.,(1.6,9.)):done=True;print('补上',p_.round());break
        if len(used)>9:break
    if not done:break
_m=voxroute((-330,330,-330,330,F-8,F+112),decksrc(['二段','木湾','背面低']),{i:Q[0]""")
R("p[:,2]=np.maximum(p[:,2]+.86*r_+.16,ground(p[:,:2])+.3);p[:,2]=gaussian_filter1d(p[:,2],1.5,mode='nearest')","p[:,2]=np.maximum(p[:,2]+.86*r_+.16,ground(p[:,:2])+.3);p[:,2]=gaussian_filter1d(p[:,2],1.5,mode='nearest');d_=p[-1,:2]-p[-4,:2];d_/=np.hypot(*d_);t_=np.arange(1.,13.,1.5)[:,None];e_=p[-1,:2]+d_*t_;zz_=p[-1,2]+(ground(e_)+.1-p[-1,2])*np.clip(t_[:,0]/9.,0,1);p=np.vstack([p,np.column_stack([e_,zz_])]);r_=np.r_[r_,np.full(len(t_),r_[-1])];t9=p[:,2].copy()\n    \n    for q9 in range(14):t9=t9+np.clip(.25-inwood(np.column_stack([p[:,:2],t9+1.]),.98),0,5)\n    t9=t9+0.\n    j9=t9-p[:,2];j9=np.where(j9>25.5,0,j9);p[:,2]+=np.where(j9>.5,1,0)*0+gaussian_filter1d(maximum_filter1d(j9,5),3.,mode='nearest');b_=np.flatnonzero(inwood(p+np.array([0,0,1.]))<-(.14*r_+5.));b_=b_[b_<.6*len(p)];cu_=int(b_[-1])+3 if len(b_) else 0;p=p[cu_:];r_=r_[cu_:];print('根',i,'被别的木头压住,从外面一点开始',cu_)")
R("for nm,p,r_,lv in TUBE:bark(nm,p,r_,lv if nm!='s' else 2)",open('/tmp/w14/guo.py').read()+"for nm,p,r_,lv in TUBE:bark(nm,p,r_,lv if nm!='s' else 2)")
R("def emitbark():",open('/tmp/w14/guo2.py').read()+"def emitbark():")
R("HOME=[];BODY=[(cyl(","HOME=[];BODY=[(np.r_[p_[k_,:2],p_[k_,2]+1.],3.2) for p_ in PASS for k_ in range(0,len(p_),6)]+[(cyl(")
i_=s.index("for sc_,dn,k in sorted(cc_,reverse=True)[:420]:");j_=s.index("\n",s.index("print('盖在'",i_));b_=s[i_:j_]
b_=b_.replace("[:420]","").replace("else dn,4)","else dn,fl_)").replace(";break",";DONE_=1;break").replace("\n","\n    ");s=s[:i_]+"DONE_=0\nfor fl_ in(4,3,2):\n    if DONE_:break\n    "+b_+s[j_:]
R("ROOT={};_oth=[]","""HP0=HP;_sp=[np.asarray(p_,float)[:2] for n_,p_ in SPOT if np.hypot(*np.asarray(p_,float)[:2])>140];HP1=np.vstack([HP]+[p_+np.array([[0,0],[8,0],[-8,0],[0,8],[0,-8]]) for p_ in _sp])
_DA=_D0;_DB=np.minimum(cKDTree(HP1).query(_Q)[0]-7.5,sh.distance(sh.points(_Q),POOL)-3)
def pick(i):
    global HP,_D0
    b=i in(2,6,7,11,24,25,26,27,28,29);HP=HP1 if b else HP0;_D0=_DB if b else _DA
ROOT={};_oth=[]""")
R("for i,(a_,r0,ln) in MAIN.items():\n","for i,(a_,r0,ln) in MAIN.items():\n    pick(i)\n")
R("for i,(j,f,da,k_,ln) in FORK.items():\n","for i,(j,f,da,k_,ln) in FORK.items():\n    pick(i)\n")
R("def sweep(i,k,kind):\n","def sweep(i,k,kind):\n    pick(i)\n")
R("# 中间一根,往上变成最高的那枝","HP=HP0\n# 中间一根,往上变成最高的那枝")
R("json.dumps({'中心':[*C,F],","json.dumps({'中心':[*C,F],'根下的路':PASSI,'瀑布':dict(洞口中心=(_o+O3).round(2).tolist(),洞口宽=29,洞口高=19,水落点=[(e_+O3).round(2).tolist() for e_ in ld[::6]],池面海拔=round(zp,2)),'大树根':{n:dict(中线=[[round(float(v),1) for v in (*(p_[:2]+C[:2]),p_[2],r1)] for p_,r1 in list(zip(P_,np.asarray(r_)))[::4] if p_[2]-F<200]) for n,P_,r_,l_ in TUBE if n[0]!='s'},")
R("for q in range(22000):\n            D2=DK[str(g.choice(['二段','背面低','木湾','过水','背面路']))] if q<7000","for q in range(48000):\n            D2=DK[str(g.choice(['二段','背面低','木湾','过水','背面路']))] if q<7000")
R("if trunk(D2.name,float(D2.PH[k])+.31*lv,float(D2.HH[k])+lv,cat,nm,sz,3. if lv else 0.,5.):print('换地方',nm,D2.name);break\n        else:print('根湾放不下'","if trunk(D2.name,float(D2.PH[k])+.31*lv,float(D2.HH[k])+lv,cat,nm,max(sz-int(q>21000),0),3. if lv else 0.,5.):print('换地方',nm,D2.name,q);break\n        else:print('根湾放不下'")
if len(sys.argv)>1: # 只看树
    L=s.split('\n');a=next(i for i,l in enumerate(L) if 'DECKS=[];SPOT=[]' in l);b=next(i for i,l in enumerate(L) if l.startswith('# ---- 把树皮真的'))
    t=ast.parse(s);keep=[]
    for n in t.body:
        if a<n.lineno-1+1<=b+1 and isinstance(n,(ast.FunctionDef,ast.Import,ast.ImportFrom,ast.Assign)):
            c=ast.get_source_segment(s,n)
            keep.append(c if isinstance(n,ast.FunctionDef) else 'try:\n    '+c.replace('\n','\n    ')+'\nexcept Exception as _e:pass')
    s='\n'.join(L[:a])+'\n'+'\n'.join(keep)+'\nCARVE=[];DECKS=[];HOME=[];PATHS=[];WALK={}\n'+'\n'.join(L[b:])
    x=s.index("for nm_,Yn,off,up_ in(");s=s[:x]+s[s.index("\nvf=views",x)+1:]
    x=s.index("vf=views['FootMorn']");s=s[:x]+"_v=lambda r,f:cyl(np.array([r]),np.array([f]),np.array([0.]))[0]\nfor _n,_f in(('BackMorn',255.),('SideMorn',345.)):_e=_v(655.,_f);views[_n]=[[_e[0]+C[0],float(land(_e[0]+C[0],_e[1]+C[1]))+92,_e[1]+C[1]],[2985,F+205,3870]]\n_e=_v(1750.,75.);views['FarMorn']=[[_e[0]+C[0],F+330,_e[1]+C[1]],[2985,F+330,3870]]\n_e=_v(395.,93.);views['PoolMorn']=[[_e[0]+C[0],F+26,_e[1]+C[1]],[2985+74*.55,F+82,3870+175*.55]]\n_P=ROOT[0][0];_u=_P[-1,:2]-_P[-12,:2];_u/=np.hypot(*_u);_e=_P[-1,:2]+_u*16+np.array([-_u[1],_u[0]])*7;views['StepMorn']=[[_e[0]+C[0],float(land(_e[0]+C[0],_e[1]+C[1]))+7.5,_e[1]+C[1]],[_P[len(_P)//3,0]+C[0],F+62,_P[len(_P)//3,1]+C[1]]]\n_e=_v(420.,88.);views['WalkMorn']=[[_e[0]+C[0],F+24,_e[1]+C[1]],[2985,F+120,3870]]\n"+s[s.index('\n',x)+1:]
    x=s.index("(Path(__file__).parent/'位置.json')");s=s[:x]+s[s.index('\n',x)+1:]
open('/tmp/w14/g14.py','w').write(s)
