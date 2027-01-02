# 绿洲车站：oasst_0.py（第 1 版）-> oasst.py（新画面）。换哪几处都写在这里；两间屋里面在 oasin.py
s=open('/tmp/t/oasst_0.py').read()
def rp(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
rp("import lkit\n_ir=lkit.irail","import lkit\nexec(open('/tmp/t/calm.py').read());CALM['块差']=.75;lkit.LIFT['gap']=2.6;lkit.LSM.update(STEEL=col('#c3cfd0'),MIR2=1)\n_q=open('/tmp/t/forin.py').read();exec(_q[_q.index('class Loc'):_q.index('def ring(')]);from soft import puff,pillow,sofa_new\nSIGN3=[];MT_=col('#c3cfd0');SC_=col('#1f2f33');LGLASS=getattr(lkit,'LGLASS',col('#dcecee'))\n_ir=lkit.irail")
rp("def irail(*a,**k):k['leaf']=False;return _ir(*a,**k)","RLOG=[]\ndef irail(m,path,h=1.10,*a,**k):\n    k['leaf']=False;RLOG.append(([[float(v) for v in p] for p in path],float(h)));return _ir(m,path,h,*a,**k)")
# 一 栅门也挡路
rp("exec(cut(\"def plat(\",\"plat('west'\"));exec(cut(\"def gate(\",\"LX=34.6\"))","exec(cut(\"def plat(\",\"plat('west'\"));exec(cut(\"def gate(\",\"LX=34.6\"))\n_g0=gate\ndef gate(x,z0,z1):RLOG.append(([[x,0.,z0],[x,0.,z1]],1.1));_g0(x,z0,z1)")
# 土墙的颜色：灰一点、淡一点，晒到太阳才跟设计图一样，不会太橙
rp("ADB=col('#ddb07a');ADC=col('#e8c593')","ADB=col('#dbb78c');ADC=col('#e8cda4')")
# 门窗洞：外面的土色只到窗框，里面那一截是白的（两层叠在一起会一条一条）

rp("            p,q=E(t0),E(t1);W.quad([P(*p,0),P(*q,0),P(q[0],y+t,0),P(p[0],y+t,0)],c,.2,n3);W.quad([P(*p,0),P(*q,0),P(*q,-dp),P(*p,-dp)]","            dq=.25 if CLR and kind in('win','door') else dp;p,q=E(t0),E(t1);W.quad([P(*p,0),P(*q,0),P(q[0],y+t,0),P(p[0],y+t,0)],c,.2,n3);W.quad([P(*p,0),P(*q,0),P(*q,-dq),P(*p,-dq)]")
rp("W.quad([P(u+e*r,y,0),P(u+e*r,sp,0),P(u+e*r,sp,-dp),P(u+e*r,y,-dp)]","W.quad([P(u+e*r,y,0),P(u+e*r,sp,0),P(u+e*r,sp,-dq),P(u+e*r,y,-dq)]")
# 墙面从拱边的凸圈底下才开始，圈边不会有一点一点的暗；穿堂两层墙的拱只留外面那层的洞边
rp("H=[(q[0]-q[1]/2,q[0]+q[1]/2,q[3],q[3]+q[2]) for q in holes]","RG=.19;H=[(q[0]-q[1]/2-RG,q[0]+q[1]/2+RG,q[3],q[3]+q[2]+RG) for q in holes]")
rp("W.quad([P(*p,0),P(*q,0),P(q[0],y+t,0),P(p[0],y+t,0)],c,.2,n3)","p2,q2=E(t0,RG),E(t1,RG);W.quad([P(*p2,0),P(*q2,0),P(q2[0],y+t+RG,0),P(p2[0],y+t+RG,0)],c,.2,n3)")
rp("dp=.55 if kind=='open'","dp=REV if kind=='open'")
rp("    aw((-9.2,z),(9.2,z),(0,o),HH,","    REV=.002;aw((-9.2,z),(9.2,z),(0,o),HH,");rp("for s in(-1,1):aw((s*9.02,.5)","REV=.55\nfor s in(-1,1):aw((s*9.02,.5)")
rp("def aw(a,b,o,h,","REV=.55\ndef aw(a,b,o,h,")
# 花盆不挤进长椅里
rp("(13.6,13.6,1.),(-13.6,13.6,1.)","(14.62,13.55,1.),(-14.62,13.55,1.)");rp("for x in(-21.5,-12.5,12.8,21.5)","for x in(-21.5,-12.7,13.0,21.5)")
# 二 窗和门：两间屋和穿堂用透明玻璃，门开着；窗台跟窗框一个颜色
rp("GL=mesh('fglass','glass');","GL=mesh('fglass','glass');CLR=False;PAN=mesh('wglass','clear');DRL=mesh('doors');INN=mesh('inwall');DEEP=.42;WIC=col('#f6ecd8');")
rp("dp=REV if kind=='open' else .34","dp=REV if kind=='open' else DEEP if CLR else .34")
rp("zz=-dp*.8;bb=","zz=-.25 if CLR else -dp*.8;bb=")
i=s.index("Q=[E(t) for t in A];[GL.tri(");j=s.index("            for p,q in zip(Q,Q[1:]):bb(p,q,.09)",i)
s=s[:i]+"""Q=[E(t) for t in A];GM,gc_=(PAN,LGLASS) if CLR else (GL,col('#7f9aa6'));[GM.tri([P(u,sp,zz),P(*p,zz),P(*q,zz)],n3,gc_,np.zeros((3,2)),0.) for p,q in zip(Q,Q[1:])]
            if CLR and kind=='win':W.quad([P(u-r,y,0),P(u+r,y,0),P(u+r,y,zz-.02),P(u-r,y,zz-.02)],ADC,.2,UP)          # 窗洞的底：没有它，太阳会从窗框下面漏进屋里一条线
            if CLR:iwin(P,d,n3,u,r,y,sp,zz,dp,kind)
            if CLR and kind=='door':
                [bb(p,q,.09) for p,q in zip(Q,Q[1:])];bb((u-r,sp),(u+r,sp),.09);bb((u,sp),(u,sp+r),.06);[bb((u+e*(r-.03),y),(u+e*(r-.03),sp),.07) for e in(-1,1)];continue
            GM.quad([P(u-r,y,zz),P(u+r,y,zz),P(u+r,sp,zz),P(u-r,sp,zz)],gc_,0.,n3)
"""+s[j:]
rp("W.beam(P(u-r-.16,y-.05,.05),P(u+r+.16,y-.05,.05),.18,.10,ADC*1.03,.2,.03)","W.beam(P(u-r-.16,y-.05,.05),P(u+r+.16,y-.05,.05),.18,.10,IR,0.,.012)")
rp("for h in np.arange(y+.28,sp,.28):bb((u-r,h),(u+r,h),.022,.02,zz+.05)","for h in ((y+.72,) if CLR else np.arange(y+.28,sp,.28)):bb((u-r,h),(u+r,h),.030 if CLR else .022,.03,zz+(.03 if CLR else .05))")
rp("# ---- 土墙：厚","""exec(open('/tmp/t/oaskit.py').read());WFI=mesh('wfine')
def iwin(P,d,n3,u,r,y,sp,zz,dp,kind):          # 透明窗和门的屋里那一面：洞口抹白、一圈边、蓝窗台；门扇往里开着
    A=np.linspace(PI,0,33);E=lambda q,e=0.:(u+(r+e)*math.cos(q),sp+(r+e)*math.sin(q));t=-dp
    for a,b in zip(A,A[1:]):
        p,q=E(a),E(b);p1,q1=E(a,.11),E(b,.11);INN.quad([P(*p,zz),P(*q,zz),P(*q,t),P(*p,t)],WIC*.985,0.,unit(P(u,sp,0)-(P(*p,0)+P(*q,0))/2));INN.quad([P(*p,t-.016),P(*q,t-.016),P(*q1,t-.016),P(*p1,t-.016)],WHITE,0.,-n3);INN.quad([P(*p1,t-.016),P(*q1,t-.016),P(*q1,t),P(*p1,t)],WHITE,0.,unit((P(*p1,0)+P(*q1,0))/2-P(u,sp,0)))
        p2,q2=E(a,.10),E(b,.10);INN.quad([P(*p2,t),P(*q2,t),P(q2[0],sp+r+.10,t),P(p2[0],sp+r+.10,t)],WIC,0.,-n3)
    for e in(-1,1):
        INN.quad([P(u+e*r,y,zz),P(u+e*r,sp,zz),P(u+e*r,sp,t),P(u+e*r,y,t)],WIC*.985,0.,-e*np.array(d));INN.beam(P(u+e*(r+.055),y,t-.008),P(u+e*(r+.055),sp,t-.008),.11,.016,WHITE,0.,0.,up=n3)
    if kind!='door':INN.quad([P(u-r,y,zz),P(u+r,y,zz),P(u+r,y,t),P(u-r,y,t)],WIC,0.,UP);DRL.beam(P(u-r-.13,y-.02,t-.05),P(u+r+.13,y-.02,t-.05),.05,.16,IR,0.,.010,up=UP) if 0 else DRL.box(tuple(np.abs(np.array(d)*(2*r+.28)+n3*.17+UP*.045)),P(u,y+.0,t-.035),IR,0.,.012);return
    for e in(-1,1):          # 门扇：开到跟墙垂直，贴着洞边往里
        L=r-.06;b0=t-.03;q=lambda a,h:P(u+e*(r-.045),h,b0-a);w_=np.array(d);B=lambda a,ha,b,hb,w,k=.046,c=IR:DRL.beam(q(a,ha),q(b,hb),w,k,c,0.,.006,up=w_)
        for a in(.045,L-.045):B(a,y+.03,a,sp-.02,.09)
        for h in(y+.085,y+.86,sp-.065):B(0,h,L,h,.10 if h<sp-.2 else .09)
        DRL.box(tuple(np.abs(n3*(L-.1)+w_*.026+UP*.72)),q(L/2,y+.47),IR*.95,0.,.004);PAN.quad([q(.07,y+.9),q(L-.07,y+.9),q(L-.07,sp-.1),q(.07,sp-.1)],LGLASS,0.,w_)
        for s_ in(-1,1):DRL.tube([q(L-.10,y+.93)+w_*s_*.06,q(L-.10,y+1.28)+w_*s_*.06],.014,COP,0.,10);[DRL.tube([q(L-.10,h),q(L-.10,h)+w_*s_*.06],.010,COP,0.,8) for h in(y+.95,y+1.26)]
# ---- 土墙：厚""")
# 三 两间屋：开圆洞给圆顶，门窗透明，里面另外做
rp("    W.quad([(x0,h+.05,z0),(x1,h+.05,z0),(x1,h+.05,z1),(x0,h+.05,z1)],c*.96,.2,UP)","    if CLR and h<6:hroof(x0,x1,z0,z1,h+.05,c*.96)\n    else:W.quad([(x0,h+.05,z0),(x1,h+.05,z0),(x1,h+.05,z1),(x0,h+.05,z1)],c*.96,.2,UP)")
rp("H_=5.0\n","""from shapely.geometry import Point as _Pt,box as _bx0
from shapely import constrained_delaunay_triangles as _cdt
def hroof(x0,x1,z0,z1,y,c,m=None,n=UP,r=None,k=.2):          # 平面上挖一个圆洞
    cx=(x0+x1)/2;r=r or(3.35 if cx>0 else 2.35);m=m or W
    for t in _cdt(_bx0(x0,z0,x1,z1).difference(_Pt(cx,7.).buffer(r,24))).geoms:m.tri(np.array([(a,y,b) for a,b in t.exterior.coords[:3]]),n,c,np.zeros((3,2)),k)
H_=5.0;CLR=True
""")
rp("# 中间的穿堂：前后各三个大拱","CLR=False\n# 中间的穿堂：前后各三个大拱")
# 穿堂西边的假窗改成通进候车厅的拱门（门洞两面墙都开）
rp("[(9.6,1.7,2.9,0,'door')])\nq=sw(-25.)","[(9.6,1.7,2.9,0,'door'),(3.25,2.0,3.0,0,'pass')])\nq=sw(-25.)")
rp("[(3.75,2.0,3.0,0.,'win')] if s>0 else []","[(3.75,2.0,3.0,0.,'pass')] if s>0 else []")
rp("        if kind!='open':\n            zz=","        if kind=='pass':\n            if CLR:iwin_pass(P,d,n3,u,r,y,sp,dp)\n            continue\n        if kind!='open':\n            zz=")
rp("def iwin(P,d,n3","def iwin_pass(P,d,n3,u,r,y,sp,dp):\n    A=np.linspace(PI,0,33);E=lambda q,e=0.:(u+(r+e)*math.cos(q),sp+(r+e)*math.sin(q));t=-dp\n    for a,b in zip(A,A[1:]):\n        p,q=E(a),E(b);p1,q1=E(a,.11),E(b,.11);INN.quad([P(*p,t-.016),P(*q,t-.016),P(*q1,t-.016),P(*p1,t-.016)],WHITE,0.,-n3);p2,q2=E(a,.10),E(b,.10);INN.quad([P(*p2,t),P(*q2,t),P(q2[0],sp+r+.10,t),P(p2[0],sp+r+.10,t)],WIC,0.,-n3)\n    for e in(-1,1):INN.beam(P(u+e*(r+.055),y,t-.008),P(u+e*(r+.055),sp,t-.008),.11,.016,WHITE,0.,0.,up=n3)\ndef iwin(P,d,n3")
# 四 圆顶的小窗透明；屋外售票机换新款
rp("GL.quad([p-u*.22-UP*.22,p+u*.22-UP*.22,p+u*.22+UP*.22,p-u*.22+UP*.22],col('#7f9aa6'),0.,n)","PAN.quad([p-u*.22-UP*.22,p+u*.22-UP*.22,p+u*.22+UP*.22,p-u*.22+UP*.22],LGLASS,0.,n)")
i=s.index("for x in(11.2,10.2):T_.box((.72,1.75,.55)");j=s.index("# ---- 院子：井",i);s=s[:i]+"exec(open('/tmp/t/oasin.py').read())\n"+s[j:]
# 五 洗手间的玻璃保持看不进去
rp("n0={k:len(M[k].v) for k in('walls','wood','fglass')}","CLR=False;n0={k:len(M[k].v) for k in('walls','wood','fglass')}")
# 院子西头补一道栏杆，跟东头一样，走不出去
rp("irail(R_,[(-29.85,0,.2),(-29.85,0,SZ0)],1.10)","irail(R_,[(-29.85,0,.2),(-29.85,0,SZ0)],1.10);irail(R_,[(39.85,0,.2),(39.85,0,19.35)],1.10)")
# 广场四个石圈里的椰枣树，跟设计图一样做进成品
rp("for x in(-8.6,8.6,-32.,33.):pit(x,26.9,1.15)","for x,h_ in((-8.6,6.3),(8.6,5.9),(-32.,5.6),(33.,6.2)):pit(x,26.9,1.15);palm(x,26.9,.05,h_,int(x*3+80)%97,1.)")
# 洗手间：门开着，后墙换成两扇小窗，里面在 oaswc.py
rp("N=[(2.6,.8,1.6,.9,'win')],S=[(1.3,1.0,2.15,0,'door'),(3.9,1.0,2.15,0,'door')]","N=[(.93,.46,.83,1.42,'win'),(2.035,.46,.83,1.42,'win'),(3.9,.70,1.01,1.30,'win')],S=[(1.3,1.1,2.15,0,'pass'),(3.9,1.2,1.22,1.0,'pass')]")
rp("WD.box((1.06,.34,.05),(-37.,3.32,21.43),col('#f4e8cc'),0.,.01)","from wcsign import wcsign")
rp("T_=_T\n# ---- 轨道","T_=_T\nexec(open('/tmp/t/oaswc.py').read())\n# ---- 轨道")
# 六 桥用新的一份；不存旧格式
rp("exec(open('/tmp/t/adbr.py').read())","_WFI=WFI;WFI=mesh('bfine');exec(open('/tmp/t/oasbr.py').read());WFI=_WFI")          # 塔上的窗边要跟着桥一起翻过去
rp('track(z,-1.10,-190,190,','track(z,-1.10,-78,78,')
rp("    for x in(-5.4,0.,5.4):pend(WD" if 0 else "for x in(-5.4,0.,5.4):pend(WD,(x,3.7,4.2),2.2,1.5)","")
i=s.index("FX=-8.98;m=mesh('tile')");j=s.index("# 圆顶：蓝瓷砖的大圆顶",i);s=s[:i]+"FX=-8.98\n"+s[j:]
rp("n0={k:len(M[k].v) for k in('walls','wood','fglass')}","n0={k:len(M[k].v) for k in('walls','wood','fglass','wfine')}")
rp("pole(WD,(x,HH-.16,.6),(x,HH-.16,7.9),.09,n=10)","pole(WD,(x,HH-.16,.6),(x,HH-.16,7.9),.09,col('#c9a273'),n=14)")          # 穿堂的顶梁跟天花一个颜色
# 七 洞口外圈换成雕花边；洗手间前面不伸木梁（有遮阳廊）
rp("        if kind=='pass':\n            if CLR","        trim(WFI,P,lambda q_:archl(u,w,y,sp,q_),.20,ADC*1.05,.028,.020,.165,lip=(.011,.05))\n        if kind=='pass':\n            if CLR")
rp("        if vig:","        if vig and not(nm=='S' and h<3):")
s=s[:s.index("bad=[k for k,q in M.items()")]
open('/tmp/t/oasst.py','w').write(s)
b=open('/tmp/t/oasbr_0.py').read()
_a="            for g_ in CDT_(q).geoms:U=g_.exterior.coords[:3];m.tri("          # 大墙先切成半米多一格再分三角，晚上灯照着不会有一条条斜纹
assert b.count(_a)==1;i=b.index(_a);j=b.index('\n',i);ln=b[i:j]
b=b[:i]+"            X0_,Y0_s,X1_,Y1_=q.bounds;GC=.55\n            for i_ in range(int(X0_//GC),int(X1_//GC)+1):\n                for j_ in range(int(Y0_s//GC),int(Y1_//GC)+1):\n                    k_=q.intersection(bx_(i_*GC,j_*GC,(i_+1)*GC,(j_+1)*GC))\n                    for w_ in getattr(k_,'geoms',[k_]):\n                        if w_.geom_type!='Polygon' or w_.area<1e-5:continue\n                        for g_ in CDT_(w_).geoms:"+ln[ln.index('U=g_'):]+b[j:]
_a="pole(WD,(BX0+.3,RT-.14,z),(BX1-.3,RT-.14,z),.07,n=8)";assert b.count(_a)==1;b=b.replace(_a,"W.tube([(BX0+q,RT-.14,z) for q in(.38,.415,*[.415+.292*i for i in range(1,10)],BX1-BX0-.415,BX1-BX0-.38)],.085,vary(col('#d3b385'),.03),1.,16)");_a="ring(px,x,1.16,ys,zf,d,Z_,2.72)";assert b.count(_a)==1;b=b.replace(_a,"""pf_=lambda u,h_,t:np.array([u,h_,zf+d*t],float);trim(BF,pf_,lambda e:archl(x,1.16,2.72,ys,e),.16,ADC*1.05);[vband(BF,pf_,x+q*1.14,.0,2.39,.20,.010,0 if q<0 else 1) for q in(-1,1)];tband(BF,pf_,x-1.24,x+1.24,2.39,.20,.010,ph=1);[BF.tube([pf_(x+q*(1.14+e),.0,.010),pf_(x+q*(1.14+e),2.39 if e*q*q<0 else 2.60,.010)],.014,ADC*1.05,.2,8) for q in(-1,1) for e in(-.113,.113)];[BF.tube([pf_(x-1.25,y_,.010),pf_(x+1.25,y_,.010)],.014,ADC*1.05,.2,8) for y_ in(2.38,2.60)]""")
_a="if q==s:ring(px,39.55,4.2,1.0,t_,q,Z_,0)";assert b.count(_a)==1;b=b.replace(_a,_a+"""
            if q==s:pq_=(lambda u,h_,t,t_=t_,q=q:np.array([u,h_,t_+q*t],float));trim(BF,pq_,lambda e:archl(39.55,4.2,.0,1.0,e),.24,ADC*1.05,.026,.022,.27);starround(BF,pq_,39.55,3.86,.27,fr=ADC*1.06)""")
i=b.index("    m.quad([(BX1,TP-.02,z-TS)");j=b.index("\n",i);b=b[:j]+"""
    for ft,sp_ in((lambda u,h_,t:np.array([x+u,h_,z+d*(TS+t)],float),((-1.38,-.80),(.80,1.38))),(lambda u,h_,t:np.array([x+u,h_,z-d*(TS+t)],float),((-1.40,1.38),)),(lambda u,h_,t:np.array([x+TS+t,h_,z+u],float),((-1.38,1.38),))):
        for a_,b_ in sp_:tband(BF,ft,a_,b_,BY-.20,.25,.008);mould(BF,ft,a_,b_,BY+.06,CAPM,ADC*1.03,1.);mould(BF,ft,a_,b_,BY-.29,CAPM,ADC*1.03,1.2)"""+b[j:]
i=b.index("n=int((BZ1-BZ0)/.6)");j=b.index("# 桥身上半",i);b=b[:i]+b[j:]
i=b.index("DOORS={0:");j=b.index("# 楼梯\n",i);b=b[:i]+"exec(open('/tmp/t/oasbrin.py').read())\n"+b[j:]
b=b.replace("exec(open('/tmp/t/liftdoor.py').read())","exec(open('/tmp/t/liftdoor.py').read().replace('met*.92','RVC'));RVC=ADC*1.02")
open('/tmp/t/oasbr.py','w').write(b);print('换好')
