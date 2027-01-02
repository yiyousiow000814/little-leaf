# ================= 洞里真用得上的设备。短的（150 米内）只有检修门、反光片、检查井；中的加喇叭、摄像头、距离牌；长的（300 米以上）再加顶上的电缆架、风机、车道灯
IR=hexs(C['铁']);GY=hexs('#a3aaa0');VH=lambda x:SPR+RISE*math.sqrt(1-(x/W)**2)
GEAR=dict(名字=cfg.Q.get('名',''),风机=[],名牌=[],设备=dict(检修门=[],检查井=[],喇叭=[],摄像头=[],距离牌=[],车道灯=[]))
ORG={};DV=GEAR['设备'];busy=lambda s,e,r:any(abs(s-c)<r+1.4 for c,k in NS if k==e) or any(abs(s-a)<r+.75 for a,_,_ in cells) or any(abs(s-b)<r+.45 for b in BEND)
def spot(s,e,r):          # 往旁边挪到墙上空的地方
    for d in(0,1.2,-1.2,2.4,-2.4,3.6,-3.6,4.8,-4.8,6,-6):
        if not busy(s+d,e,r):return float(s+d)
    return float(s)
def inner(ob,mat,P,r,col,n=24):          # 管子里面那一面
    P=np.array(P,float);ax=P[-1]-P[0];ax/=np.linalg.norm(ax);u=np.cross(ax,up);u/=np.linalg.norm(u);v=np.cross(u,ax);t=np.linspace(0,2*np.pi,n+1)
    for i in range(len(P)-1):
        V=np.concatenate([P[k]+(u*np.cos(t)[:,None]+v*np.sin(t)[:,None])*r[k] for k in(i,i+1)]);F=[q for k in range(n) for q in((k,k+1,n+1+k+1),(k,n+1+k+1,n+1+k))];F=np.array(F);m=V[F].mean(1);c=(P[i]+P[i+1])/2;d=-(u*((m-c)@u)[:,None]+v*((m-c)@v)[:,None])+(P[i]-P[i+1])*.3;put(ob,mat,V,F,None,col,d,smooth=True)
def at_(s,x,h):return X3(np.array([float(s)]),np.array([float(x)]),np.array([float(h)]))[0]
mk.TAG[0]='检修门'
# ---- 检修门：灰绿铁门，门框贴着墙
for s,e in([(36.,1)] if LONG==0 else [(38.,-1),(LEN-38.,1)] if LONG==1 else [(38.,-1),(LEN/2,1),(LEN-38.,-1)]):
    if LEN<90:s=LEN*.3
    s=spot(s,e,.75);T_,N_=frame(s);o=-N_*e;O=at_(s,e*W,HK);u=np.cross(up,o);tz=T_*(1 if u@T_>0 else -1);tz=at_(s+.5*(1 if u@T_>0 else -1),e*W,HK)-at_(s-.5*(1 if u@T_>0 else -1),e*W,HK);tz/=np.linalg.norm(tz);ob=f'检修门_{CH(s)+1}';P=lambda a,h,d:O+u*a+up*h+o*d;g=hexs('#7f8f83')
    rise=abs(float((at_(s+.6,e*W,HK)-at_(s-.6,e*W,HK))[1]))/2;O=O+up*(rise+.015);lf=f'门扇_{len(DV["检修门"])+1}'          # 门框和门槛是平的，抬到走道高的那一头
    bx(ob,'石',P(0,-.16,.02),u,up,(.60,.16,.10),hexs(C['石圈']),.012)
    for q in(-1,1):bx(ob,'漆',P(q*.53,1.06,.035),u,up,(.045,1.06,.065),IR*1.15,.008)
    bx(ob,'漆',P(0,2.14,.035),u,up,(.575,.045,.066),IR*1.15,.008);bx(lf,'漆',P(0,1.049,.022),u,up,(.482,1.043,.05),g,.006)
    for k in range(6):bx(lf,'漆',P(0,.42+k*.055,.078),u,up*.9+o*.45,(.26,.018,.006),g*.86,.002)          # 百叶
    bx(lf,'漆',P(.37,1.05,.080),u,up,(.028,.085,.010),IR,.004);bar(lf,'漆',P(.37,1.08,.115),P(.25,1.08,.115),.02,.022,IR*.9,.004);bar(lf,'漆',P(.37,1.08,.075),P(.37,1.08,.12),.02,.022,IR*.9,.004)
    for h in(.35,1.06,1.78):tube(ob,'漆',[P(-.484,h-.06,.085),P(-.484,h+.06,.085)],.014,IR,8)
    ORG[lf]=P(-.484,0,.085);V=[P(-.58,0,.10),P(.58,0,.10),P(.58,2.18,.10),P(-.58,2.18,.10)];COL.append(np.array(V)[[0,1,2,0,2,3]]);V=[P(-.6,0,0),P(.6,0,0),P(.6,0,.12),P(-.6,0,.12),P(.6,-.2,.12),P(-.6,-.2,.12)];COL.append(np.array(V)[[0,1,2,0,2,3,3,2,4,3,4,5]])
    DV['检修门'].append(dict(离东口=round(s,1),哪边='右' if e>0 else '左',门扇=lf,转轴=[round(float(v),3) for v in ORG[lf]+np.array([OX,0,OZ])],门宽=.97,锁着=True))
mk.TAG[0]='反光片'
# ---- 墙上的反光片：每 10 米，矮矮的一排，晚上车灯照到才看得出墙在哪里
for s in np.arange(8,LEN-5,10.):
    for e in(-1,1):
        if min(abs(s-TILE0),abs(s-LEN+TILE0))<.35 or any(abs(s-c)<1.5 for c,k in NS if k==e) or any(abs(s-d['离东口'])<.9 and (d['哪边']=='右')==(e>0) for d in DV['检修门']):continue
        T_,N_=frame(s);o=-N_*e;O=at_(s,e*W,.80);ob=f'设备_{CH(s)+1}';grp('反光片',O,np.cross(up,o),up,o);bx(ob,'漆',O+o*.012,T_,up,(.075,.055,.014),IR,.005);bx(ob,'反光',O+o*.026,T_,up,(.058,.038,.004),hexs('#f4efdc'),.002)
grp();mk.TAG[0]=''
# ---- 路上的检查井盖：靠边，不压在车道中间
for i,s in enumerate(np.arange(42,LEN-10,50.) if LEN>70 else [LEN*.6]):
    e=1 if i%2 else -1;T_,N_=frame(s);c=at_(s,e*(RH-1.25),0);ob=f'洞身_{CH(s)+1}';t=np.linspace(0,2*np.pi,33)[:-1];grp('井盖',c,T_,up,N_)
    for r0,r1,h,co in((.40,.345,.004,hexs('#6f6c66')),(.335,.0,.006,hexs('#7f7b74'))):
        V=[v for r in(r0,r1) for v in X3(s+r*np.cos(t),e*(RH-1.25)+r*np.sin(t),np.full(32,h))];n_=32;F=[q for k in range(n_) for q in((k,(k+1)%n_,n_+(k+1)%n_),(k,n_+(k+1)%n_,n_+k))];put(ob,'铁',V,F,np.array([(v[0],v[2]) for v in V]),co,up)
    for k in range(-3,4):
        l=math.sqrt(max(.30**2-(k*.085)**2,0));a=at_(s-l,e*(RH-1.25)+k*.085,.006);b=at_(s+l,e*(RH-1.25)+k*.085,.007);bar(ob,'铁',a,b,.022,.006,hexs('#96918a'),.001)
    DV['检查井'].append(dict(离东口=round(float(s),1),哪边='右' if e>0 else '左'))
grp()
if LONG>=1:
    mk.TAG[0]='喇叭'
    # ---- 喇叭：每 50 米一个，左右轮流，挂在线槽上面
    for i,s in enumerate(np.arange(20,LEN-12,50.)):
        e=1 if i%2==0 else -1;s=s+2.5;T_,N_=frame(s);o=-N_*e;ob=f'设备_{CH(s)+1}';B=at_(s,e*(W-.10),3.62);a=B+o*.16;grp('喇叭',B,np.cross(up,o),up,o);dr_=(T_*.0+o*.85-up*.52);dr_/=np.linalg.norm(dr_)
        bx(ob,'漆',B+o*.03,T_,up,(.05,.07,.06),IR,.008);bar(ob,'漆',B+o*.05,a,.03,.03,IR,.005);tube(ob,'漆',[a-dr_*.10,a-dr_*.02,a+dr_*.05,a+dr_*.14,a+dr_*.24,a+dr_*.255],[.055,.06,.05,.085,.17,.178],GY,18,False);bx(ob,'漆',a-dr_*.10,T_,np.cross(dr_,T_),(.045,.045,.012),GY*.9,.006);inner(ob,'漆',[a+dr_*.255,a+dr_*.14,a+dr_*.05],[.172,.085,.045],GY*.8,18);DV['喇叭'].append(dict(离东口=round(float(s),1),哪边='右' if e>0 else '左'))
    grp();mk.TAG[0]='摄像头'
    # ---- 摄像头：约 100 米一个
    for i,s in enumerate(np.linspace(32.5,LEN-32.5,max(2,int(round(LEN/105))))):
        e=-1 if i%2==0 else 1;s=round(s/10)*10+3.5;s+=3. if any(abs(s-c)<1.6 and k==e for c,k in NS) else 0;T_,N_=frame(s);o=-N_*e;ob=f'设备_{CH(s)+1}';B=at_(s,e*(W-.10),3.66);w=T_*(1 if s<LEN/2 else -1);a=B+o*.34+up*.02;d=w*.93+o*.18-up*.22;d/=np.linalg.norm(d);sd=np.cross(d,up);sd/=np.linalg.norm(sd);v=np.cross(sd,d)
        bx(ob,'漆',B+o*.02,T_,up,(.06,.08,.05),IR,.008);bar(ob,'漆',B+o*.04,a-v*.07,.035,.035,IR,.006);bx(ob,'漆',a,d,v,(.17,.055,.06),hexs(C['白'])*.95,.018);bx(ob,'漆',a+v*.062+d*.03,d,v,(.20,.006,.072),hexs(C['白'])*.9,.004);tube(ob,'漆',[a+d*.165,a+d*.185],[.042,.040],hexs('#23282a'),14);DV['摄像头'].append(dict(离东口=round(float(s),1),哪边='右' if e>0 else '左'))
    mk.TAG[0]='距离牌'
    # ---- 距离牌：离东口 50、100、150……，数字后面写 m，不会当成限速
    im2=im;ft2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',118);KM=[v for v in range(50,int(LEN)-20,50)];R0=4+len(EXS);
    for i,v in enumerate(KM):
        x0=(i%4)*2*K;y0=(R0+i//4)*K;dr.rectangle((x0,y0,x0+2*K-1,y0+K-1),fill=wh);dr.rectangle((x0+12,y0+12,x0+2*K-13,y0+K-13),fill='#4b5a55');dr.text((x0+K,y0+K/2),f'{v} m',font=ft2,fill=wh,anchor='mm')
        for e in(-1,1):
            s=v
            if any(abs(s-c)<8 for c,k in NS if k==e):continue          # 离凹洞近的那边不放，免得被电话牌挡住；对面墙上还有一块
            s=spot(s,e,.3) if s==v else s;T_,N_=frame(s);o=-N_*e;u=np.cross(up,o);O=at_(s,e*W,2.32);ob=f'牌子_{CH(s)+1}';grp('距离牌',O,u,up,o);bx(ob,'漆',O+o*.014,u,up,(.27,.14,.014),hexs(C['白']),.006);sgn(ob,O+o*.030,u,up,.50,.25,((i%4)*2,R0+i//4,2,1))
        grp();DV['距离牌'].append(v)
if LONG>=2:
    mk.TAG[0]='电缆架'
    # ---- 顶上的电缆架：梯子形，正中间，每 2.5 米吊一次
    a0,a1=12.5,LEN-12.5;ht=6.30;sg=np.arange(a0,a1+.01,1.25)
    TY=hexs('#a9afa5')
    for k in range(NC):
        z=sg[[CH(v)==k for v in sg]];z=np.r_[z,z[-1]+1.25] if len(z) and z[-1]+1.25<=a1 else z
        if len(z)<2:continue
        strip('设备T','漆',[(.19,ht),(.19,ht+.10),(.175,ht+.10),(.175,ht+.012),(-.175,ht+.012),(-.175,ht+.10),(-.19,ht+.10),(-.19,ht),(.19,ht)],z,TY,[(1,0),(0,1),(-1,0),(0,1),(1,0),(0,1),(-1,0),(0,-1)]) if 0 else strip('设备T','漆',[(.19,ht),(.19,ht+.10),(.175,ht+.10),(.175,ht+.012),(-.175,ht+.012),(-.175,ht+.10),(-.19,ht+.10),(-.19,ht),(.19,ht)],z,TY,[(1,0),(0,1),(-1,0),(0,1),(1,0),(0,1),(-1,0),(0,-1)])
        for x,r,co in((-.11,.032,'#4a524f'),(-.035,.026,'#5a635f'),(.045,.034,'#4a524f'),(.12,.024,'#7a6858')):tube(f'设备_{k+1}','漆',X3(z,np.full(len(z),x),np.full(len(z),ht+.02+r)),r,hexs(co),7)
    for s in np.arange(a0,a1+.01,5.):
        T_,N_=frame(s);ob=f'设备_{CH(s)+1}';grp('吊架',at_(s,0,ht),T_,up,N_)
        for x in(-.205,.205):bar(ob,'漆',at_(s,x,ht-.03),at_(s,x,VH(x)+.02),.022,.022,TY*.85,.003,up=T_)
        bar(ob,'漆',at_(s,-.23,ht-.022),at_(s,.23,ht-.022),.045,.03,TY*.85,.005)
    grp();mk.TAG[0]='风机'
    # ---- 风机：一对一对，离洞口和彼此都超过 60 米，管子 .80 粗、3.4 米长，底下离路 5.2 米以上
    n=max(2,int(round(LEN/140)));FS=[round((LEN*(i+.5)/n-2.5)/5)*5+2.5 for i in range(n)]
    for s in FS:
        for x in(-1.55,1.55):
            T_,N_=frame(s);ob=f'设备_{CH(s)+1}';hc=5.70;c=at_(s,x,hc);t3=at_(s+1,x,hc)-at_(s-1,x,hc);t3/=np.linalg.norm(t3);v=np.cross(N_,t3);v*=np.sign(v[1]);R=.40;grp('风机',c,t3,v,N_)
            seg=[(-1.70,.425),(-1.67,.435),(-1.62,.425),(-1.60,R),(-.62,R),(-.60,.43),(-.55,.43),(-.53,R+.012),(.53,R+.012),(.55,.43),(.60,.43),(.62,R),(1.60,R),(1.62,.425),(1.67,.435),(1.70,.425)]
            tube(ob,'漆',[c+t3*a for a,_ in seg],[r for _,r in seg],GY,40,False);
            for q in(-1,1):          # 喇叭口里面、护网
                inner(ob,'漆',[c+t3*q*1.70,c+t3*q*1.58,c+t3*q*.0],[.425,.365,.35],GY*.72,40)
                # 里面那一面要翻过来
                for r in(.13,.24,.35):
                    a=np.linspace(0,2*np.pi,25);V=[c+t3*q*1.665+(N_*math.cos(b)+v*math.sin(b))*r for b in a];tube(ob,'漆',V,.007,IR*1.2,5,False)
                for b in np.arange(3)*np.pi/3:bar(ob,'漆',c+t3*q*1.668+(N_*math.cos(b)+v*math.sin(b))*.41,c+t3*q*1.668-(N_*math.cos(b)+v*math.sin(b))*.41,.014,.012,IR*1.2,.002,up=t3)
            for q in(-.58,.58):          # 两副吊架，加一条保险链
                b=c+t3*q
                for z in(-1,1):
                    a=b+N_*z*.30+v*.33;s_,x_,rz=sx(np.array([a[0]+OX]),np.array([a[2]+OZ]));tp=a.copy();tp[1]=rz[0]+VH(x_[0])+.03;bar(ob,'漆',a-v*.12,tp,.05,.05,IR,.006,up=T_);bx(ob,'漆',tp-up*.05,T_,up,(.09,.02,.07),IR,.005)
                bar(ob,'漆',b+N_*.34+v*.28,b-N_*.34+v*.28,.06,.05,IR,.006)
            bx(ob,'漆',c-v*.43+t3*.0,t3,v,(.14,.05,.10),IR,.012)          # 接线盒
            GEAR['风机'].append(dict(离东口=round(s,2),离中线=x,位置=[round(float(p),3) for p in c+np.array([OX,0,OZ])],沿线=[round(float(p),4) for p in t3],叶离中心=1.02))
    grp();mk.TAG[0]='车道灯'
    # ---- 车道灯：对着自己这边的车，绿箭头；对面那条的背面不亮。洞口进去 30 米和每两对风机中间
    for s in [30.]+[(a+b)/2 for a,b in zip(FS[:-1],FS[1:])]+[LEN-30.]:
        s=round((s-2.5)/5)*5+2.5
        if round(s/5)%2==0:s+=1.6
        T_,N_=frame(s);ob=f'设备_{CH(s)+1}'
        for x in(-1.8,1.8):
            w=-T_ if x<0 else T_;c=at_(s,x,5.28);grp('车道灯',c,np.cross(up,w),up,w)          # 靠左走：左边车道的车往 s 大的方向开，看到的是朝 s 小的一面
            bx(ob,'漆',c,N_,up,(.30,.30,.09),hexs('#2c3231'),.02);u=np.cross(up,w)
            for q in(-1,1):bx(ob,'漆',c+N_*q*.31+w*.05,N_,up,(.012,.31,.15),hexs('#2c3231'),.004)
            bx(ob,'漆',c+up*.31+w*.05,N_,up,(.32,.012,.15),hexs('#2c3231'),.004)
            GA=[(-.045,.17),(.045,.17),(.045,-.02),(.13,-.02),(0,-.19),(-.13,-.02),(-.045,-.02)];V=[c+w*.097+u*a+up*b for a,b in GA];put(ob,'反光',V,[(0,1,2),(0,2,6),(3,4,5),(2,3,5),(2,5,6)],None,hexs('#6fe0a0'),w)
            for q in(-.2,.2):bar(ob,'漆',c+N_*q+up*.30,at_(s,x+q,VH(x+q)+.02),.03,.03,IR,.004,up=T_)
        grp();DV['车道灯'].append(round(s,1))
    bd={round(a['离东口'],1) for a in GEAR['风机']};GEAR['风机间距']=[round(b-a,1) for a,b in zip(FS[:-1],FS[1:])]
mk.TAG[0]='名牌'
# ---- 洞口名牌：拱心石上面一块石板，字由场景自己写
for p in PO:
    if not GEAR['名字']:break
    n3=D3(p.o);u3=np.cross(up,n3);c=W3(p.c,p.z)+up*(CR+1.20);c=c+n3*.085;bx('洞口_'+p.nm,'石',c,u3,up,(1.55,.27,.075),hexs(C['石圈'])*1.0,.02)
    GEAR['名牌'].append(dict(洞口=p.nm,位置=[round(float(v),3) for v in c+n3*.082+np.array([OX,0,OZ])],朝=[round(float(p.o[0]),4),round(float(p.o[1]),4)]))
