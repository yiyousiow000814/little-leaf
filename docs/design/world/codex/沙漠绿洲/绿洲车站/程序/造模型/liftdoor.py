# 电梯门和轿厢，各车站共用。尺寸（米）：净门洞 1.10 x 2.15；门扇 0.58 宽 0.05 厚，一边一扇，开的时候滑进墙后面；井里面半宽 IH=1.18
# put(u,h,t)：u 朝看的人右边，h 高，t 朝外（0 = 墙的外面）；Tw = 墙厚
LFD=dict(W=1.10,H=2.15,LEAF=.58,LT=.05,IH=1.18,SL=.57,K=.60)
LDT1=.045;LDT2=.125;CARW=.17          # 厅门中心、轿门中心、轿厢外壁离墙里面的距离
BTNS=[];LTAG=[1];LMOVE={}          # 会动的零件分开放：lm_第几部_层_厅|轿_左|右，lm_第几部_轿厢；LMOVE 记着往哪里滑多少（米，车站自己的坐标）
def lrail(m,R,s0,s1,h,met,off=.075,r=.019):          # 靠墙扶手：两头弯一个圆弯回到墙里，没有尖头
    A=np.linspace(0,PI/2,9);q=.055;L=[R(s0+q*(1-math.sin(a)) if 0 else s0+q-q*math.cos(a),h,(off-q)+q*math.sin(a)) for a in A];E=[R(s1-q+q*math.sin(a),h,(off-q)+q*math.cos(a)) for a in A];m.tube([R(s0,h,-.002)]+L+E+[R(s1,h,-.002)],r,met,0.,18)
    for s in(s0,s1):m.tube([R(s,h,.0),R(s,h,.006)],r*1.9,met,0.,22)
def lleaves(put,Tw,y,lv,kind,wd,met,opening=0.):
    dk=col('#3b3836');tc=-Tw-(LDT1 if kind=='厅' else LDT2);c=wd if kind=='厅' else wd*1.06
    for s in(-1,1):
        nm=f"lm_{LTAG[0]}_{lv}_{kind}_{'左' if s<0 else '右'}";e=s*opening*LFD['SL'];a,b=sorted((s*.003,s*LFD['LEAF']));d=mesh(nm);lleaf(d,mesh(nm+'_玻璃','glass'),put,a+e,b+e,y,tc,c,met);x=s*.003+e;lbx(d,put,min(x,x-s*.006),max(x,x-s*.006)+.0001,y+.02,y+LFD['H'],tc-.018,tc+.018,dk,0.,0.);LMOVE[nm]=(put(s*LFD['SL'],0,0)-put(0,0,0)).tolist()
def lbx(m,put,u0,u1,h0,h1,t0,t1,c,kd=0.,b=.006):m.beam(put(u0,(h0+h1)/2,(t0+t1)/2),put(u1,(h0+h1)/2,(t0+t1)/2),abs(t1-t0),h1-h0,c,kd,b)
def ltri(m,put,P,t,c,s=1):
    n=unit(put(0,0,1)-put(0,0,0))
    for i in range(1,len(P)-1):m.tri(np.array([put(*P[0],t),put(*P[i],t),put(*P[i+1],t)]),n,c,np.zeros((3,2)),0.)
def ldisc(m,put,u,h,r,t,c,n=28):ltri(m,put,[(u+r*math.cos(a),h+r*math.sin(a)) for a in np.linspace(0,2*PI,n,endpoint=False)],t,c)
def lleaf(m,g,put,u0,u1,y,tc,wd,met,inner=0):          # 一扇门：木框、上面长玻璃、下面凹进去的木板；两面都做
    T=LFD['LT']/2;y0,y1=y+.012,y+LFD['H']+.03;st=.095
    if LFD.get('STEEL') is not None:          # 现代的：细钢框，整块磨砂玻璃，中间两条白色的防撞线
        k=LFD['STEEL'];st=.045;n=unit(put(0,0,1)-put(0,0,0))
        for a,b in((u0,u0+st),(u1-st,u1)):lbx(m,put,a,b,y0,y1,tc-T,tc+T,k,0.,.005)
        for a,b in((y0,y0+.16),(y1-.07,y1)):lbx(m,put,u0+st-.004,u1-st+.004,a,b,tc-T,tc+T,k*.97,0.,.005)
        for s in(-1,1):
            q=tc+s*.008;g.quad([put(u0+st,y0+.15,q),put(u1-st,y0+.15,q),put(u1-st,y1-.06,q),put(u0+st,y1-.06,q)],col('#cfe0e3'),0.,n*s)
            for h in(1.02,1.10):lbx(m,put,u0+st,u1-st,y+h,y+h+.028,tc+s*.009,tc+s*.011,col('#fbf8f0'),0.,0.)
        return
    for a,b in((u0,u0+st),(u1-st,u1)):lbx(m,put,a,b,y0,y1,tc-T,tc+T,wd,1.,.005)
    for a,b in((y0,y0+.20),(y+.86,y+.98),(y1-.16,y1)):lbx(m,put,u0+st-.004,u1-st+.004,a,b,tc-T,tc+T,wd*1.03,1.,.005)
    lbx(m,put,u0+st-.004,u1-st+.004,y0+.19,y+.87,tc-T*.45,tc+T*.45,wd*.90,1.,0.);lbx(m,put,u0+st+.05,u1-st-.05,y0+.25,y+.81,tc-T*.75,tc+T*.75,wd*1.02,1.,.012)
    n=unit(put(0,0,1)-put(0,0,0))
    for s in(-1,1):
        q=tc+s*.008;a,b,c,d=u0+st,u1-st,y+.98,y1-.16;g.quad([put(a,c,q),put(b,c,q),put(b,d,q),put(a,d,q)],col('#a9c4cc'),0.,n*s)
        for (e,f,k,l) in((a,a+.014,c,d),(b-.014,b,c,d),(a,b,c,c+.014),(a,b,d-.014,d)):lbx(m,put,e,f,k,l,tc+s*T*.5-.006,tc+s*T*.5+.006,met,0.,0.)
        lbx(m,put,u0+.02,u1-.02,y0+.01,y0+.15,tc+s*T,tc+s*(T+.003),met,0.,0.)          # 脚踢板
def ldigit(m,put,k,u,h,s,t,c):
    u=u-(s*.25 if k==1 else 0)
    for a in {1:'bc',2:'abged'}[k]:
        w,l,q=s*.14,s*.5,s*.07;r={'a':(-l/2,l/2,l-q,l+q),'g':(-l/2,l/2,-q,q),'d':(-l/2,l/2,-l-q,-l+q),'b':(l/2-q,l/2+q,0,l),'c':(l/2-q,l/2+q,-l,0),'e':(-l/2-q,-l/2+q,-l,0),'f':(-l/2-q,-l/2+q,0,l)}[a];ltri(m,put,[(u+r[0],h+r[2]),(u+r[1],h+r[2]),(u+r[1],h+r[3]),(u+r[0],h+r[3])],t,c)
def lwheel(m,put,u,h,s,t,bg,wh,bd):          # 无障碍标志：蓝底白人
    lbx(m,put,u-s*.56,u+s*.56,h-s*.56,h+s*.56,t,t+.012,bd,.2,.004);lbx(m,put,u-s*.5,u+s*.5,h-s*.5,h+s*.5,t,t+.018,bg,0.,.003);q=t+.020;P=lambda a,b:put(u+a*s,h+b*s,q)
    ldisc(m,put,u-.06*s,h+.33*s,.062*s,q+.002,wh)
    for L in([(-.06,.22),(-.04,-.06),(.16,-.06),(.25,-.29),(.33,-.26)],[(-.05,.10),(.13,.10)],[(.13*0-.13+.0,.02)]+[(-.02+.235*math.cos(a),-.14+.235*math.sin(a)) for a in np.linspace(2.3,5.75,18)]):m.tube([P(*v) for v in L],.030*s,wh,0.,8)
def ldoor(put,Tw,y,lv,wd,stone,met,tile,bg,opening=0.,car=False,frame=True,side=1,jw=.16,lh=.24,gl=None):
    """固定的框、门槛、按钮、楼层灯 -> lframe；厅门（和轿门）-> ldoors"""
    f=mesh('lframe');pa=mesh('lglow','paper');W2=LFD['W']/2;H=LFD['H'];wh=col('#fbf6ea');dk=col('#3b3836')
    if frame:
        for s in(-1,1):a,b=sorted((s*W2,s*(W2+jw)));lbx(f,put,a,b,y,y+H+.0,-.06,.045,stone,.2,.014)
        lbx(f,put,-W2-jw-.05,W2+jw+.05,y+H,y+H+lh,-.06,.065,stone*1.03,.2,.016)
    for s in(-1,1):a,b=sorted((s*W2,s*(W2+.03)));lbx(f,put,a,b,y,y+H+.03,-Tw-.005,-.05,met*.92,0.,.004)          # 门洞里的包边
    lbx(f,put,-W2-.03,W2+.03,y+H,y+H+.03,-Tw-.005,-.05,met*.92,0.,.004)
    n=UP;q=lambda a,b,t0,t1,h,c:f.quad([put(a,y+h,t0),put(b,y+h,t0),put(b,y+h,t1),put(a,y+h,t1)],c,0.,n)
    q(-W2,W2,-Tw,0.0,.003,stone*.97);q(-W2,W2,-Tw-.085,-Tw+.02,.004,met);q(-W2,W2,-Tw-.050,-Tw-.040,.005,dk);q(-W2,W2,-Tw-.088,-Tw-.076,.005,dk)          # 门槛齐平：铜条、滑槽、一条细缝
    # 楼层灯
    lbx(f,put,-.27,.27,y+H+lh/2-.075,y+H+lh/2+.075,.06,.085,dk,0.,.006);h=y+H+lh/2
    ltri(pa,put,[(-.20,h-.035),(-.10,h-.035),(-.15,h+.045)],.088,col('#ffd58a') if lv==1 else col('#8a7f6c'));ltri(pa,put,[(.10,h+.035),(.20,h+.035),(.15,h-.045)],.088,col('#ffd58a') if lv==2 else col('#8a7f6c'));ldigit(pa,put,lv,0,h,.085,.088,col('#ffd58a'))
    # 按钮牌和无障碍标志，人和轮椅都按得到
    u=side*(W2+jw+.16);BTNS.append([*[float(v) for v in put(u,y+1.05,.03)],*[float(v) for v in put(u,y+1.05,1.)-put(u,y+1.05,0.)]]);BTNS.append([*[float(v) for v in put(u,y+1.42,.03)],*BTNS[-1][3:]]);lbx(f,put,u-.065,u+.065,y+.88,y+1.22,0.,.014,met,0.,.004);k=(y+1.05,1 if lv==1 else -1)
    f.tube([put(u,k[0],.0),put(u,k[0],.024)],.036,wh,0.,24);ldisc(pa,put,u,k[0],.036,.0245,col('#fff1cf'));f.tube([put(u+.041*math.cos(a),k[0]+.041*math.sin(a),.016) for a in np.linspace(0,2*PI,25)],.005,bg,0.,6);ltri(f,put,[(u-.016,k[0]-k[1]*.010),(u+.016,k[0]-k[1]*.010),(u,k[0]+k[1]*.017)],.026,dk)
    lwheel(f,put,u,y+1.42,.20,0.,bg,wh,stone*1.04)
    lleaves(put,Tw,y,lv,'厅',wd,met,opening)
    if car:lleaves(put,Tw,y,lv,'轿',wd,met,opening)
def lcar(c,y,A,B,Tw_,cream,wood,met,floor,opening=0.,lit=True):
    """轿厢。c = 井中心 (x,z)；A、B = 两个门朝外的单位方向 (x,z)（B 可以是 None）。里面 1.55 x 1.55，高 2.30"""
    nm=f'lm_{LTAG[0]}_轿厢';m=mesh(nm);pa=mesh(nm+'_灯','paper');g=mesh(nm+'_玻璃','glass');A_=np.array([A[0],0,A[1]],float);B_=np.array([B[0],0,B[1]],float);O=np.array([c[0],y,c[1]],float);IH=LFD['IH'];F=IH-CARW-.04;K=LFD['K'];HH=2.30;W2=LFD['W']/2
    P=lambda a,b,h:O+A_*a+B_*b+UP*h;ca=(F-K)/2;S=F+K
    def box_(a0,a1,b0,b1,h0,h1,cc,kd=0.,bv=.004):
        p,q=P(a0,(b0+b1)/2,(h0+h1)/2),P(a1,(b0+b1)/2,(h0+h1)/2);m.beam(p,q,abs(b1-b0),h1-h0,cc,kd,bv)
    box_(-K,F+.04,-K,F+.04,-.06,-.001,floor*.9,.2)
    n=4
    for i in range(n):
        for j in range(n):s=S/n;a,b=-K+i*s,-K+j*s;m.quad([P(a+.006,b+.006,.003),P(a+s-.006,b+.006,.003),P(a+s-.006,b+s-.006,.003),P(a+.006,b+s-.006,.003)],floor*(1. if (i+j)%2 else .93),.35,UP)
    box_(-K-.04,F+.04,-K-.04,F+.04,HH,HH+.07,cream);box_(-K+.25,F-.25,-K+.25,F-.25,HH-.03,HH-.002,wood,1.)
    pa.quad([P(-K+.32,-K+.32,HH-.034),P(F-.32,-K+.32,HH-.034),P(F-.32,F-.32,HH-.034),P(-K+.32,F-.32,HH-.034)],col('#fff0cc'),0.,-UP)
    for ax in(0,1):          # 两面没有门的墙
        if LFD.get('MIR') and ax==0:continue
        R=(lambda s,h,t:P(-K-.04+.04+t,s,h)) if ax==0 else (lambda s,h,t:P(s,-K+t,h))
        lb=lambda s0,s1,h0,h1,t0,t1,cc,kd=0.,bv=.004:lbx(m,R,s0,s1,h0,h1,t0,t1,cc,kd,bv)
        lb(-K-.04,F+.04,0,HH,-.04,0,cream);k=4;w=S/k
        for i in range(k):lb(-K+i*w+.008,-K+(i+1)*w-.008,.10,.86,0,.014,wood*(1.03 if i%2 else .98),1.,.004)
        lb(-K,F,0,.10,0,.02,wood*.8,1.);lb(-K,F,.86,.90,0,.022,met);lrail(m,R,-K+.14,F-.12,.98,met);lb(-K,F,.09,.87,0,.003,wood*.55)
        for s in(-K+.45,F-.45):m.tube([R(s,.915,-.002)]+[R(s,.95-.035*math.cos(q),.040+.035*math.sin(q)) for q in np.linspace(0,PI/2,8)]+[R(s,.968,.075)],.010,met,0.,12)
        if ax==0:          # 正对门：镜子，轮椅倒着出去看得见后面
            lb(-K+.16,F-.16,1.06,2.06,0,.016,met);nn=unit(R(0,0,1)-R(0,0,0));g.quad([R(-K+.19,1.09,.018),R(F-.19,1.09,.018),R(F-.19,2.03,.018),R(-K+.19,2.03,.018)],col('#c9dbe0'),0.,nn)
        else:          # 侧面：楼层按钮，横着装，坐着也按得到
            R1=R;R=lambda s,h,t:R1(.28-s,h,t);lbx(m,R,-.05,.33,1.06,1.24,0,.016,met);nn=unit(R(0,0,1)-R(0,0,0))
            for i,k_ in enumerate((1,2)):
                u=.06+i*.14;ldisc(pa,R,u,1.15,.038,.0175,col('#fff1cf'));ldigit(m,R,k_,u,1.15,.034,.0185,col('#3b3836'))
    for V,Wd in((A_,B_),(B_,A_)):          # 有门的两面：门两边的窄墙和门楣
        if V is B_ and not LFD.get('TWO',1):lbx(m,lambda s,h,t:O+B_*(F+t)+A_*s+UP*h,-K-.04,F+.04,0,HH,0,.04,cream);continue
        R=lambda s,h,t,V=V,Wd=Wd:O+V*(F+t)+Wd*s+UP*h
        for a,b in((-K-.04,-W2),(W2,F+.04)):
            if b-a>.01:lbx(m,R,a,b,0,HH,0,.04,cream)
        lbx(m,R,-W2,W2,LFD['H'],HH,0,.04,cream);lbx(m,R,-W2,W2,-.06,.002,0,.075,met,0.,0.)
    m=mesh('lframe')
    if LFD.get('MIR'):return
    for s in(-.3,.3):m.tube([P(-IH+.10,s,HH if 0 else .0),P(-IH+.10,s,LFD.get('TOP',7.6))],.03,col('#8b8f8c'),0.,8)          # 导轨
    m=mesh(f'lm_{LTAG[0]}_缆绳')          # 缆绳跟着轿厢变长变短，不能做死
    for s in(-.1,.0,.1):m.tube([P(ca+s,ca,HH+.05),P(ca+s,ca,LFD.get('TOP',7.6)+.3)],.008,col('#6e7a7a'),0.,6)
