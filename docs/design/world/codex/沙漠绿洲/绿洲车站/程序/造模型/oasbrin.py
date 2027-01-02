# 天桥里面：一间一间的瓷砖长廊。扶壁拱把 34 米分成一间一间，每间一盏铜灯、一块地毯一样的花砖地；中间一间是歇脚的地方
TS_=1.60;RT=BY+3.0;PT=BY+3.42
exec(open('/tmp/t/oaskit.py').read());BF=mesh('bfine');BLN=mesh('bline');BU=mesh('bfurn');BPL=mesh('bplants','leaf');G_=mesh('bglow','paper');FY=FL+.045
exec(_k('def palm(f','def bench2(').replace("mesh('plants','leaf')","mesh('bplants','leaf')").replace('def palm(','def bpalm('))
RIB=[-3.45,-6.43,-9.42,-12.40,-15.95,-18.81,-21.67,-24.53,-27.39,-30.25];TWB=[-4.94,-7.93,-10.91,-17.38,-20.24,-25.96,-28.82];RST=-23.10
TW,TG,TSP,TSL=.70,.14,BY+1.72,BY+.85;EW,ESP=1.62,BY+1.62;VW,VSP,VSL=2.0,BY+1.42,BY+.50;XI0,XI1=BX0+TH,BX1-TH;CLN=col('#f7ead0');BMS=CLN*.99
DOORS={0:[(z,w-.3) for z,w in SZ],1:[(z,LFD['W']+.06) for z in LZ]}
twin=lambda c:[c-(TW+TG)/2,c+(TW+TG)/2]
def winface(put,c,cc):          # 双拱窗的一面：每个小拱一条圆线，中间一根细柱，外面一圈雕花大拱，拱肚里一颗花砖星
    for u in twin(c):BF.tube([put(*p,.010) for p in archl(u,TW,TSL,TSP,.018)],.016,cc,.2,8)
    for u in(c-TW-TG/2-.030,c,c+TW+TG/2+.030):
        h=TSP-TSL;r=.036;P=[(0,0),(r*1.6,0),(r*1.6,r*.7),(r*1.2,r),(r,r*1.9),(r*.94,h-r*3.2),(r*1.25,h-r*3.),(r,h-r*2.5),(r*1.6,h-r*.9),(r*1.6,h),(0,h)];BF.lathe(P,put(u,TSL,.030),cc,.2,14)
    fan(BF,put,[(c+.155*math.cos(a),BY+2.235+.155*math.sin(a)) for a in np.linspace(0,2*PI,25)[:-1]],.006,KC['deep']);fan(BF,put,[(c+.140*math.cos(a),BY+2.235+.140*math.sin(a)) for a in np.linspace(0,2*PI,25)[:-1]],.007,KC['cream']);fan(BF,put,st8(c,BY+2.235,.128),.008,KC['teal'],0.,(c,BY+2.235));fan(BF,put,st8(c,BY+2.235,.075),.009,KC['cream'],0.,(c,BY+2.235));fan(BF,put,st8(c,BY+2.235,.036),.010,KC['clay'],0.,(c,BY+2.235));BF.tube([put(c+.158*math.cos(a),BY+2.235+.158*math.sin(a),.006) for a in np.linspace(0,2*PI,25)],.012,cc,0.,6,False)
def winwood(c):          # 窗里的木格：下面星星格，上面拱扇
    pm=lambda u,h,t:pz(u,h,xm+t)
    for u in twin(c):
        for s in(-1,1):bar(WD,pm,(u+s*(TW/2-.018),TSL),(u+s*(TW/2-.018),TSP),.036,-.022,.022,LOG)
        for h,w in((TSL+.02,.04),(TSL+.44,.045)):bar(WD,pm,(u-TW/2,h),(u+TW/2,h),w,-.026,.026,LOG)
        starlat(WD,pm,u-TW/2+.036,u+TW/2-.036,TSL+.04,TSL+.418,0.,.158,LOG*1.06);fret(WD,pm,u,TW/2,TSP,0.,LOG*1.04,.50,7,.016)
for k,(x0,x1,s) in enumerate(((BX0,BX0+TH,-1),(BX1-TH,BX1,1))):
    wall=bx_(BZ0,FL,BZ1,PT);D=DOORS[k];H=[archp(z,w,FL-.01,BY+2.55-w/2) if k==0 else bx_(z-w/2,FL-.01,z+w/2,FL+LFD['H']+.03) for z,w in D];xm=(x0+x1)/2
    for c in TWB:H+=[archp(u,TW,TSL,TSP) for u in twin(c)]
    if k==0:H.append(archp(RST,VW,VSL,VSP))
    for h in H:wall=wall.difference(h)
    slab(m,wall,pz,x0,x1,ADB,X_,.02,lambda a,b_,s:(a[1]<FL+.02 and b_[1]<FL+.02) or a[1]>PT-.02 and b_[1]>PT-.02 or (s==(1 if k==0 else -1) and abs(a[0]-b_[0])<1e-4 and (abs(a[0]-BZ0)<.01 or abs(a[0]-BZ1)<.01)))
    xi=x1 if k==0 else x0;xo=x0 if k==0 else x1;pin=lambda u,h,t:np.array([xi-s*t,h,u],float);pout=lambda u,h,t:np.array([xo+s*t,h,u],float)
    # 里面抹一层浅灰泥，跟外面的土墙分开
    ln=bx_(BZ0+TH,BY+.76,BZ1-TH,RT)
    if k==1:
        for z,_ in D:ln=ln.union(bx_(max(z-1.26,BZ0+TH),FY,min(z+1.26,BZ1-TH),RT))
    for h in H:ln=ln.difference(h)
    slab(BLN,ln,pin,-.01,.012,CLN,X_*-s,0.);pl=lambda u,h,t:pin(u,h,t+.012)
    for c in TWB:
        winface(pl,c,KC['carv']);trim(BF,pl,lambda e,c=c:archl(c,EW,TSL,ESP,e),.12);winface(pout,c,ADC*1.05);trim(BF,pout,lambda e,c=c:archl(c,EW,TSL,ESP,e),.14,ADC*1.05);winwood(c)
        mould(BF,pl,c-.98,c+.98,BY+.80,CAPM,KC['carv'],1.05);mould(BF,pout,c-.98,c+.98,BY+.78,CAPM,ADC*1.05,1.3)
        for u in twin(c):BF.quad([pz(u-TW/2,TSL+.002,x0),pz(u+TW/2,TSL+.002,x0),pz(u+TW/2,TSL+.002,x1),pz(u-TW/2,TSL+.002,x1)],ADC*1.03,0.,UP)
    for z,w in D:
        if k==0:sp=BY+2.55-w/2;trim(BF,pl,lambda e:archl(z,w,FY,sp,e),.15);trim(BF,pout,lambda e:archl(z,w,FY,sp,e),.16,ADC*1.05)
        else:          # 电梯门口：一圈花砖做成的门套，两边细线
            for q in(-1,1):vband(BF,pl,z+q*1.14,FY,BY+2.60,.20,.010,0 if q<0 else 1);[BF.tube([pl(z+q*(1.14+e),FY,.010),pl(z+q*(1.14+e),BY+2.60,.010)],.014,KC['carv'],.2,8) for e in(-.115,.115)]
    ex=[(z-w/2-.16,z+w/2+.16) for z,w in D] if k==0 else [(z-1.26,z+1.26) for z,_ in D];EXL=ex[:]
    if k==0:ex.append((RST-VW/2-.14,RST+VW/2+.14))
    u0=BZ0+TH
    for a,b in sorted(ex)+[(BZ1-TH,0)]:dado(BF,pin,u0,a,FY,BY+.80-FY,.25);u0=b
    # 墙头：一条小花砖，上面一道线脚，梁就搁在线脚上
    for a,b in zip([BZ0+TH,*sorted(RIB)],[*sorted(RIB),BZ1-TH]):a_,b_=a+(.18 if a in RIB else 0),b-(.18 if b in RIB else 0);tband(BF,pl,a_,b_,BY+2.645,.10,.006);mould(BF,pl,a_,b_,BY+2.765,CORN,KC['carv']);mould(BF,pl,a_,b_,BY+2.622,[(0,0),(.012,.0),(.016,.008),(.012,.016),(0,.018)],KC['carv'],1.)
    # 外面：蓝绿瓷砖、挑出来的木梁、墙头
    mould(BF,pout,BZ0-.02,BZ1+.02,BY-.29,CAPM,ADC*1.03,1.2);q0=BZ0+.02
    for a,b in sorted([(z-(w/2+.12 if k==0 else TS_),z+(w/2+.12 if k==0 else TS_)) for z,w in D])+[(BZ1-.02,0)]:
        if a-q0>.2:tband(BF,pout,q0,a,BY-.20,.25,.008);mould(BF,pout,q0,a,BY+.06,CAPM,ADC*1.03,1.)
        q0=b
    for z in np.arange(BZ0+.55,BZ1-.3,1.08):pole(WD,(xo-s*.2,RT-.14,z),(xo+s*.42,RT-.14,z),.065,n=18)
    m.beam((xo-s*.2,PT+.02,BZ0-.04),(xo-s*.2,PT+.02,BZ1+.04),.52,.18,ADC,.2,.06)
    # 中间歇脚的地方
    if k==0:          # 大拱窗：看铁轨和沙漠
        pm=lambda u,h,t:pz(u,h,xm+t);trim(BF,pl,lambda e:archl(RST,VW,VSL,VSP,e),.15);trim(BF,pout,lambda e:archl(RST,VW,VSL,VSP,e),.16,ADC*1.05);fret(WD,pm,RST,VW/2,VSP,0.,LOG*1.04,.74,15,.018);h1=VSL+.56
        for q in(-1,0,1):bar(WD,pm,(RST+q*(VW/2-.02),VSL),(RST+q*(VW/2-.02),h1 if q==0 else VSP),.04,-.024,.024,LOG)
        bar(WD,pm,(RST-VW/2,VSL+.02),(RST+VW/2,VSL+.02),.04,-.026,.026,LOG);WD.beam(pz(RST-VW/2+.02,h1,xm),pz(RST+VW/2-.02,h1,xm),.10,.05,LOG*1.05,1.,.014);[starlat(WD,pm,RST+a,RST+b,VSL+.04,h1-.03,0.,.19,LOG*1.06) for a,b in((-VW/2+.04,-.02),(.02,VW/2-.04))]
        BF.quad([pz(RST-VW/2,VSL+.002,x0),pz(RST+VW/2,VSL+.002,x0),pz(RST+VW/2,VSL+.002,x1),pz(RST-VW/2,VSL+.002,x1)],ADC*1.03,0.,UP);mould(BF,pl,RST-1.14,RST+1.14,BY+.45,CAPM,KC['carv'],1.05);mould(BF,pout,RST-1.14,RST+1.14,BY+.43,CAPM,ADC*1.05,1.3)
        mould(BF,pin,RST-1.14,RST+1.14,FY,SKIRT,KC['deep']);starcross(BF,pin,RST-1.14,RST+1.14,FY+.108,BY+.45,.165)
        for q in(-1,1):trim(BF,pin,lambda e:[(RST+q*(1.155),FY),(RST+q*(1.155),BY+.45)],.001,motif=False) if 0 else None
    else:          # 靠墙的软座，背后拱形花砖
        for pp,cc,wd in((pl,KC['carv'],.15),(pout,ADC*1.05,.16)):
            b0=BY+.80 if pp is pl else BY+.50;trim(BF,pp,lambda e:archl(RST,VW,b0,VSP,e),wd,cc);starpanel(BF,pp,RST,VW,b0,VSP,.20)
        f=Loc((xi,FY,RST),0,BU);f.A=np.array([[0,0,-1.],[0,1,0],[-1.,0,0]]) if s>0 else f.A;w=2.3;f.bx(-w/2,w/2,0,.345,0,.50,ADC*1.04,.2,.03,0);pb=lambda u,h,t:f.p(u,h,.50+t);mould(BF,pb,-w/2,w/2,0,SKIRT,KC['deep'],.8);tband(BF,pb,-w/2,w/2,.118,.17,.006);mould(BF,pb,-w/2,w/2,.285,CAPM,KC['carv'],.9)
        for i in range(3):puff(f,-w/2+w/3*i+.01,-w/2+w/3*(i+1)-.01,.335,.455,.02,.51,[CUS[0],CUS[1],CUS[3]][i],7)
        for i,(u,c1,c2) in enumerate(((-.92,CRM,TEAL),(-.50,CUS[2],None),(.52,TEAL,CRM),(.93,CUS[1],CORL))):pillow(f.sub(u,.44,.09,0),.42,.38,.15,c1,c2)
for z0,z1,s in((BZ0,BZ0+TH,-1),(BZ1-TH,BZ1,1)):          # 两头
    c=(BX0+BX1)/2;h=archp(c,1.7,BY+.85,BY+1.55);slab(m,bx_(BX0+TH,FL,BX1-TH,PT).difference(h),px,z0,z1,ADB,Z_,.02,lambda a,b_,s:max(a[0],b_[0])<BX0+TH+.01 or min(a[0],b_[0])>BX1-TH-.01 or (a[1]<FL+.02 and b_[1]<FL+.02));zo=z0 if s<0 else z1;zi=z1 if s<0 else z0;zm=(z0+z1)/2
    pin=lambda u,h,t:np.array([u,h,zi-s*t],float);pout=lambda u,h,t:np.array([u,h,zo+s*t],float);pl=lambda u,h,t:pin(u,h,t+.012);pm=lambda u,h,t:px(u,h,zm+t);slab(BLN,bx_(XI0,BY+.76,XI1,RT).difference(h),pin,-.01,.012,CLN,Z_*-s,0.);L=lambda e:archl(c,1.7,BY+.85,BY+1.55,e);trim(BF,pl,L,.14);trim(BF,pout,L,.16,ADC*1.05);dado(BF,pin,XI0,XI1,FY,BY+.80-FY,.25);mould(BF,pl,c-1.05,c+1.05,BY+.80,CAPM,KC['carv'],1.05);mould(BF,pout,c-1.05,c+1.05,BY+.78,CAPM,ADC*1.05,1.3)
    tband(BF,pl,XI0,XI1,BY+2.645,.10,.006);mould(BF,pl,XI0,XI1,BY+2.765,CORN,KC['carv']);fret(WD,pm,c,.85,BY+1.55,0.,LOG*1.04,.70,13,.018)
    for q in(-1,0,1):bar(WD,pm,(c+q*.83,BY+.85),(c+q*.83,BY+1.36 if q==0 else BY+1.55),.04,-.024,.024,LOG)
    bar(WD,pm,(c-.85,BY+.87),(c+.85,BY+.87),.04,-.026,.026,LOG);WD.beam(px(c-.83,BY+1.36,zm),px(c+.83,BY+1.36,zm),.09,.045,LOG*1.05,1.,.012);[starlat(WD,pm,c+a,c+b,BY+.89,BY+1.34,0.,.158,LOG*1.06) for a,b in((-.81,-.02),(.02,.81))]
    m.beam((BX0-.06,PT+.02,zo-s*.2),(BX1+.06,PT+.02,zo-s*.2),.52,.18,ADC,.2,.06);tband(BF,pout,BX0+.02,BX1-.02,BY-.20,.25,.008);mould(BF,pout,BX0,BX1,BY+.06,CAPM,ADC*1.03,1.);mould(BF,pout,BX0,BX1,BY-.29,CAPM,ADC*1.03,1.2)
m.box((BX1-BX0-.1,.22,BZ1-BZ0-.1),((BX0+BX1)/2,RT+.07,(BZ0+BZ1)/2),CLN*.99,.2,0.)
# 扶壁拱：两边的扁柱，顶上一道弯拱
PD=.13;RW=.32;XC=(BX0+BX1)/2;RO=XI1-XI0-2*PD;RSP=BY+1.98;RRI=.84
for z in RIB:
    sh=bx_(XI0-.01,FL,XI1+.01,RT).difference(archp(XC,RO,FL-.1,RSP,RRI,36));slab(W,sh,px,z-RW/2,z+RW/2,CLN*1.0,Z_,.016,lambda a,b_,s:max(a[0],b_[0])<XI0+.02 or min(a[0],b_[0])>XI1-.02 or (a[1]>RT-.02 and b_[1]>RT-.02))
    for s in(-1,1):
        pr=lambda u,h,t:np.array([u,h,z+s*(RW/2+t)],float);E=lambda e:archl(XC,RO,RSP,RSP,e,RRI);
        trim(BF,pr,lambda e:archl(XC,RO+.10,RSP,RSP,e,RRI+.05),.085,KC['carv'],-.008,.010,.12)
    for s,xw in((1,XI0),(-1,XI1)):          # 柱脚、腰线、柱头：三面都绕过去
        xf=xw+s*PD;F=[(lambda u,h,t,xf=xf:np.array([xf+s*t,h,z+u],float),-RW/2,RW/2)]+[(lambda u,h,t,g=g:np.array([xw+s*u,h,z+g*(RW/2+t)],float),0,PD) for g in(-1,1)]
        for pp,a,b in F:
            mt_=(1,1) if a<-.01 else (0,1);mould(BF,pp,a,b,FY,SKIRT,KC['deep'],1.05,mit=mt_);mould(BF,pp,a,b,BY+.748,CAPM,KC['carv'],.8,mit=mt_);mould(BF,pp,a,b,RSP-.10,CAPM,KC['carv'],1.3,mit=mt_);a<-.01 and startile(BF,pp,0.,BY+.665,.15,.006,1)
        pp=F[0][0];trim(BF,pp,lambda e:[(-RW/2+.07-e,BY+.86),(-RW/2+.07-e,RSP-.16+e),(RW/2-.07+e,RSP-.16+e),(RW/2-.07+e,BY+.86)],.022,KC['carv'],-.006,.007,.1,False)
# 细梁：一间里五六根，搁在线脚上，跟天花差一点点颜色
ED=[BZ1-TH,*RIB,BZ0+TH];BAY=[]
for i,(a,b) in enumerate(zip(ED,ED[1:])):
    a_,b_=a-(RW/2 if i else 0),b+(RW/2 if i<len(RIB) else 0);BAY.append((b_,a_));n=max(2,round((a_-b_)/.44))
    for j in range(n):
        z=a_-(a_-b_)*(j+.5)/n;X=np.linspace(XI0-.01,XI1+.01,9);c_=BMS
        for p,q in zip(X,X[1:]):W.beam((p,RT-.085,z),(q,RT-.085,z),.070,.095,c_,.6,0.) if 0 else WD.beam((p,RT-.085,z),(q,RT-.085,z),.070,.095,c_,.2,.0)
        for s,xw in((1,XI0),(-1,XI1)):WD.box((.10,.045,.085),(xw+s*.06,RT-.150,z),c_,.2,.012)
    zc=(a_+b_)/2 if i not in(0,len(ED)-2) else(-2.05 if i==0 else -32.1);lantern(WD,G_,XC,RT-.66,zc,RT-.13 if 0 else RT-.04,1.25 if abs(zc-RST)<.3 else 1.05)
# 地：每间一块花砖毯，扶壁下面一条石头
BF.quad([(XI0-.0,FL+.0395,BZ0+TH),(XI1,FL+.0395,BZ0+TH),(XI1,FL+.0395,BZ1-TH),(XI0,FL+.0395,BZ1-TH)],SG*.9,.2,UP)
for z in RIB:
    for a,b in zip(np.linspace(XI0,XI1,5),np.linspace(XI0,XI1,5)[1:]):fstrip(BF,a+.003,b-.003,z-RW/2,z+RW/2,FY,vary(SG,.04))
for (z0,z1) in BAY:
    r=fborder(BF,XI0,XI1,z0,z1,FY);octfloor(BF,*r,FY,.272);zc=(z0+z1)/2;medal(BF,XC,zc,.86 if abs(zc-RST)<.3 else .58,FY)
for z,w in SZ:          # 楼梯口和电梯口的门槛石
    fstrip(BF,BX0,XI0,z-w/2,z+w/2,FY,vary(SG,.03))
# 窗下的花槽，左右轮着放；歇脚处两边两盆高的
for i,c in enumerate(TWB):
    k=(1,0,1,0,1,0,1)[i];x=XI1 if k else XI0;f=Loc((x,FY,c),0,BU);f.A=np.array([[0,0,-1.],[0,1,0],[-1.,0,0]]) if k else np.array([[0,0,1.],[0,1,0],[1.,0,0]]);planter(BF,BPL,f,1.15,.27,.40,i+3,[col('#e8776a'),col('#f2b25f'),col('#e59ab0')][i%3])
for q in(-1,1):
    f=Loc((XI1-.27,FY,RST+q*1.04 if 0 else RST+q*1.30),0,BU);f.A=np.array([[0,0,-1.],[0,1,0],[-1.,0,0]])
# 楼梯
