# 六 屋里：墙换成干净的奶油白，窗洞有白边和白窗台
rp("WI=col('#eed9c0')","WI=col('#f6ead6')")
rp("yc=lambda x:F1+10.6","""def winrev(ax,pl,a,b,y0,y1,o,dep=.17,sill=True,m=None):          # ax='z'：墙在 z=pl，窗顺着 x；o 朝屋里
    m=m or li;Q=(lambda u,h,q=0.:np.array([u,h,pl+o*q])) if ax=='z' else (lambda u,h,q=0.:np.array([pl+o*q,h,u]));n3=Q(0,0,1)-Q(0,0,0);d=Q(1,0)-Q(0,0)
    for u,e in((a,1),(b,-1)):m.quad([Q(u,y0),Q(u,y1),Q(u,y1,-dep),Q(u,y0,-dep)],WHITE*.98,0.,d*e);m.beam(Q(u-e*.05,y0,.014),Q(u-e*.05,y1+.10,.014),.10,.04,WHITE,0.,.008,up=n3)
    m.quad([Q(a,y1),Q(b,y1),Q(b,y1,-dep),Q(a,y1,-dep)],WHITE*.96,0.,-UP);m.beam(Q(a-.10,y1+.05,.016),Q(b+.10,y1+.05,.016),.045,.10,WHITE,0.,.008)
    if sill:m.quad([Q(a,y0),Q(b,y0),Q(b,y0,-dep),Q(a,y0,-dep)],WHITE*.98,0.,UP);m.beam(Q(a-.14,y0-.022,.05),Q(b+.14,y0-.022,.05),.18,.05,WHITE,0.,.012)
for c in N1:
    if 9<abs(c)<HX-1.2:
        winrev('z',z1_,c-.75,c+.75,F1+.8,F1+3.2,-1)
        if not -15<c<-12:winrev('z',z0_,c-.75,c+.75,F1+.8,F1+3.2,1)
for x_,o_ in((a0,1),(HX-LIN,-1)):[winrev('x',x_,HZ0+s-.75,HZ0+s+.75,F1+.8,F1+3.2,o_) for s in(2.6,6.5,10.4)]
for c in(-5.7,5.7):winrev('z',Z2-LIN,c-.8,c+.8,F1+.9,F1+3.1,-1)
yc=lambda x:F1+10.6""")
# 七 候车厅：沙发角、自动贩卖机、寄物柜、画和散尾葵
rp("BBZ=[10.6,6.0",r"""OW=col('#d9b27c');OWD=col('#b98a5e');CRM=col('#f3e6cc');CORL=col('#d98a66');SUNY=col('#ecc067');SGT=[col(c) for c in('#a9c6b4','#8fb89f','#9dbfa9','#86ad95')]
_g=open('/tmp/t/seafurn.py').read();_k=lambda a,b:_g[_g.index(a):_g.index(b,_g.index(a))]
exec((_k('def pot(f','def palm(')+_k('def palm(f','def bench2(')+_k('def rtab(','rug(wf,')+_k('def swaprun(','BT=(')).replace("mesh('plants','leaf')","mesh('hallpl','leaf')"))
from soft import pillow,sofa_new
def sofa_leaf(f,c,rnd,pil,w=2.0):k=w/1.776;sofa_new(f,'沙发_A@城',[c,c*1.05,c*.72,OW,None,None,rnd,rnd*.8],k);pillow(f.sub(-.50*k,.425*k,.395,0),.44,.42,.15,pil[0],pil[1])
HL=lambda x,z,a:Loc((x,F1,z),a,hf)
sofa_leaf(HL(-23.9,29.95,180),col('#7fae94'),SUNY,(WHITE,IR));sofa_leaf(HL(-23.9,26.45,0),col('#d9a184'),col('#8fb89f'),(CRM,CORL));f=HL(-23.9,28.2,0);rtab(f,.46,.44)
for i,c in enumerate((CORL,SGT[1],CRM)):f.bx(-.26+.01*i,0.-.01*i,.445+.02*i,.463+.02*i,-.11,.08,c,0.,.003)
f.lt([(0,0),(.05,0),(.065,.05),(.05,.12),(.055,.13),(.045,.13),(.04,.12),(0,.02)],.18,.44,.06,WHITE,0.,18);[leafblob(mesh('hallpl','leaf'),f.p(.18+dx,.60,.06+dz),(.07,.06,.07),26,.03) for dx,dz in((0,0),(.05,.03),(-.04,.04))]
rug(hf,-25.35,-22.45,26.9,29.5,F1+.006,(CRM,CRM,SGT[0],CRM))
def vend(f,c,seed):          # 自动贩卖机：玻璃门里一排排瓶子，旁边刷卡
    R=np.random.RandomState(seed);f.bx(-.48,.48,.05,1.86,.0,.70,c,0.,.03,1);f.bx(-.44,.44,.0,.06,.04,.64,SC_,0.,.006);f.bx(-.42,.24,.42,1.66,.690,.704,SC_,0.,.01);f.bx(-.46,.46,1.70,1.83,.695,.712,CREAM,0.,.008)
    for j in range(4):
        f.bx(-.40,.22,.46+.295*j,.475+.295*j,.700,.718,MT_,0.,.002)
        for i in range(6):k=[CORL,SUNY,col('#7fb38f'),col('#8fc8cf'),col('#f3e6cc'),col('#e39a8a')][R.randint(6)];x=-.355+.105*i;f.lt([(0,0),(.034,0),(.034,.13),(.014,.175),(.014,.20),(0,.20)],x,.476+.295*j,.712,k,0.,10);f.lt([(.0345,.05),(.0345,.10)],x,.476+.295*j,.712,WHITE,0.,10)
    f.bx(.275,.425,1.20,1.42,.695,.708,SC_,0.,.005);f.bx(.29,.41,1.27,1.405,.706,.7095,col('#8fd0b4'),0.,0.);f.bx(.29,.41,1.02,1.14,.695,.716,SC_,0.,.01);f.bx(.305,.395,1.045,1.115,.714,.7175,col('#a6e08f'),0.,.0);f.bx(-.40,.22,.16,.34,.692,.708,SC_,0.,.012);f.bx(-.40,.22,.325,.35,.70,.73,MT_,0.,.006)
vend(HL(-26.47,23.2,90),IR,3);vend(HL(-26.47,24.3,90),col('#e9dcc2'),8)
def lock2(f,nx=6,ny=3,w=3.3,h=1.95,d=.48):          # 电子寄物柜：奶油色柜身，绿门，中间一格是屏幕
    f.bx(-w/2,w/2,.07,h,0,d-.02,CREAM,0.,.014);f.bx(-w/2+.03,w/2-.03,0,.08,.02,d-.05,IR2,0.,.004);f.bx(-w/2-.03,w/2+.03,h,h+.05,0,d+.02,RB,1.,.014);cw,ch=(w-.08)/(nx+1),(h-.17)/ny
    for i in range(nx+1):
        for j in range(ny):
            x0=-w/2+.04+cw*i;y0=.11+ch*j
            if i==nx//2:continue
            f.bx(x0+.012,x0+cw-.012,y0+.012,y0+ch-.012,d-.03,d,[col('#a9c6b4'),col('#9dbfa9')][(i+j)%2],0.,.012,1);f.bx(x0+cw-.085,x0+cw-.055,y0+ch*.5-.07,y0+ch*.5+.07,d,d+.014,MT_,0.,.005);f.bx(x0+.05,x0+.13,y0+ch-.13,y0+ch-.07,d,d+.004,WHITE,0.,.002)
    x0=-w/2+.04+cw*(nx//2);f.bx(x0+.012,x0+cw-.012,.122,h-.07,d-.03,d,CREAM*.97,0.,.012,1);f.bx(x0+.06,x0+cw-.06,1.12,1.52,d-.002,d+.012,SC_,0.,.008);f.bx(x0+.08,x0+cw-.08,1.15,1.49,d+.010,d+.0135,col('#8fd0b4'),0.,0.);f.bx(x0+.14,x0+cw-.14,.96,1.05,d-.002,d+.014,SC_,0.,.006)
lock2(HL(19.48,24.65,270))
for o,a,k,w_,h_ in(((-26.98,F1+2.15,29.9),90,0,1.5,1.5),((-26.98,F1+2.15,32.2),90,2,1.5,1.5),((29.48,F1+2.2,31.2),270,1,2.6,1.5)):swaprun(lambda k=k,w_=w_,h_=h_:pic(0,0,0,1,w_,h_,k),o,a)
for x,z,h_,sd in((-26.35,25.6,1.55,1),(28.95,28.6,1.6,2),(28.95,33.8,1.45,3),(8.35,22.75,1.5,4)):f=HL(x,z,0);pot(f,0,0,.25,.42,[CORL,CRM][sd%2]);palm(f,0,0,h_,11,sd)
BBZ=[10.6,6.0""")
rp("for u in(-23.9,-20.5):\n    for v in(5.3,8.3):cbench","for u in(-20.0,):\n    for v in(5.0,8.6):cbench")
# 八 东口里面：原来看得到瓦片的反面和外墙的石头，补上里墙、木天花、护墙板
rp("m.quad([(EX0,F1,EZ0),(EX1,F1,EZ0),(EX1,F1,EZ1),(EX0,F1,EZ1)],col('#dcc3a0'),.4,UP);paving(m,","ei=mesh('east_in');ei.quad([(EX0,F1,EZ0),(EX1,F1,EZ0),(EX1,F1,EZ1),(EX0,F1,EZ1)],col('#dcc3a0'),.4,UP);paving(ei,")
i=s.index("for z in np.linspace(EZ0+1.6,EZ1-1.6,4):");j=s.index("for x_ in(EC-3.8,EC+3.8)",i);s=s[:i]+s[i:j].replace('m.beam','ei.beam')+s[j:]
rp("bench(m,(EC-5.2,-24.6),F1,face=-1);bench(m,(EC+5.2,-24.6),F1,face=-1)\n",r"""bench(ei,(EC-5.2,-24.6),F1,face=-1);bench(ei,(EC+5.2,-24.6),F1,face=-1)
EL=.36;ye_=lambda x:EV2+(ER-EV2)*(1-abs(x-EC)/8.)-.10;xa_,xb_=EX0+EL,EX1-EL
def ingab(z,o,r,h0,k,holes=(),open_=False,dep=.2):
    A=np.linspace(PI,0,25);Q=[(xa_,h0)]+[(EC+r*math.cos(t),h0+r*k*math.sin(t)) for t in A]+[(xb_,h0)];H=[(EC-r-xa_,EC+r-xa_,F1-.01,h0)] if open_ else [(a-xa_,b-xa_,F1-.01,c) for a,b,c in holes]
    panel(ei,(xa_,z),(xb_,z),(0,o),F1-.01,h0,WI,0.,H)
    for (a,p),(b,q) in zip(Q,Q[1:]):
        if b-a>1e-6:ei.quad([(a,p,z),(b,q,z),(b,ye_(b),z),(a,ye_(a),z)],WI,0.,(0,0,o))
    for (a,p),(b,q) in zip(Q[1:-1],Q[2:-1]):ei.quad([(a,p,z),(b,q,z),(b,q,z-o*dep),(a,p,z-o*dep)],WHITE*.97,0.,unit(np.array([EC-(a+b)/2,h0-(p+q)/2,0])));ei.beam((a+(a-EC)*.02,p+(p-h0)*.02,z+o*.014),(b+(b-EC)*.02,q+(q-h0)*.02,z+o*.014),.05,.12,WHITE,0.,.0,up=(0,0,1))
    if open_:
        for s_ in(-1,1):ei.beam((EC+s_*(r+.06),F1,z+o*.014),(EC+s_*(r+.06),h0,z+o*.014),.12,.05,WHITE,0.,.008,up=(0,0,1))
    else:ei.beam((EC-r-.15,h0-.02,z+o*.05),(EC+r+.15,h0-.02,z+o*.05),.18,.05,WHITE,0.,.012)
    for a,b,c in holes:winrev('z',z,a,b,F1,c,o,dep,False,ei)
ingab(EZ0+EL,1,3.7,F1+4.35,.9,[(a,b,c) for a,b,c in DO]);ingab(EZ1-.37,-1,3.1,F1+2.35,.86,(),True,.04)
for x_,o_ in((xa_,1),(xb_,-1)):
    panel(ei,(x_,EZ0+EL),(x_,EZ1-.37),(o_,0),F1-.01,ye_(x_),WI,0.,[(1.25-EL,EZ1-EZ0-1.25-EL,F1+.55,F1+2.95)]);winrev('x',x_,EZ0+1.25,EZ1-1.25,F1+.55,F1+2.95,o_,.26,True,ei)
    ei.quad([(x_,ye_(x_),EZ0+EL),(x_,ye_(x_),EZ1-.37),(EC,ye_(EC),EZ1-.37),(EC,ye_(EC),EZ0+EL)],vary(BOARD,.02),1.3+.14,unit(np.array([(1 if x_<EC else -1)*.66,-1,0])),uv=np.array([(0,0),(9.1,0),(9.1,9.2),(0,9.2)]))
    ei.beam((x_+o_*.05,ye_(x_)-.03,EZ0+EL),(x_+o_*.05,ye_(x_)-.03,EZ1-.37),.12,.16,RB,1.,.012)
ei.beam((EC,ye_(EC)-.08,EZ0+EL),(EC,ye_(EC)-.08,EZ1-.37),.14,.20,RB,1.,.014)
_li=li;li=ei
for a,b in((xa_,EC-5.35),(EC-2.45,EC-1.65),(EC+1.65,EC+2.45),(EC+5.35,xb_)):skirt((a,EZ0+EL),(b,EZ0+EL),(0,1))
for a,b in((xa_,EC-3.25),(EC+3.25,xb_)):skirt((a,EZ1-.37),(b,EZ1-.37),(0,-1))
li=_li
for x_,z_ in((EC-7.1,-32.1),(EC+7.1,-32.1)):f=Loc((x_,F1+.012,z_),0,ei);pot(f,0,0,.25,.42,CORL);palm(f,0,0,1.5,11,int(abs(x_)))
""")
# 九 通天桥厅的门洞包一圈白边；线路图的底切细，不会一角一角发暗
rp("for c in(-5.7,5.7):winrev(","winrev('z',z0_,*BO,F1,F1+3.,1,.40,False)\nfor c in(-5.7,5.7):winrev(")
rp("hf.quad([(mx-1.7,my-.85,mz+.02),(mx+1.7,my-.85,mz+.02),(mx+1.7,my+.85,mz+.02),(mx-1.7,my+.85,mz+.02)],col('#f6efdd'),0.,(0,0,1))","[hf.quad([(mx-1.7+.2*i,my-.85+.17*j,mz+.02),(mx-1.5+.2*i,my-.85+.17*j,mz+.02),(mx-1.5+.2*i,my-.68+.17*j,mz+.02),(mx-1.7+.2*i,my-.68+.17*j,mz+.02)],col('#f6efdd'),0.,(0,0,1)) for i in range(17) for j in range(10)]")

rp('(x_,F1+.08,z_+o_*.06),IR2,0.,.012)','(x_,F1+.08,z_+o_*.06),CREAM,0.,.012)')   # 壁柱的脚跟柱子同色

# 十 大厅和东口的屋架：比天花深的木色，跟设计图一样一根根分得清；贴着梁的天花暗一点
rp("RB=BOARD*.985;","RB=col('#b58352');",1)
rp("# RB：屋架跟天花木板同一个颜色","# RB：屋架，比天花木板深")
rp("GP=mesh('glow','paper')\n","GP=mesh('glow','paper')\n",1)
_ca="        li.quad([(s_*7.7,yc(7.7),a),(s_*7.7,yc(7.7),b),(0,yc(0),b),(0,yc(0),a)],vary(BOARD,.02),1.3+.14,unit(np.array([-s_*.7125,-1,0])),uv=np.array([(a,0),(b,0),(b,7.7*kk),(a,7.7*kk)]))"
rp(_ca,"        bceil(li,lambda u,z:(s_*(7.7-u/kk),yc(7.7-u/kk),z),a,b,7.7*kk,(z0_+.25,25.3,28.4,31.5,z1_+.2,Z2-LIN-.2),(0.,7.7*kk*.34,7.7*kk*.67,7.7*kk),unit(np.array([-s_*.7125,-1,0])))")
rp("yc=lambda x:F1+10.6","""def bceil(m,P,z0,z1,W,ZB,UB,n,bw=.08):          # 木天花：贴着梁的地方暗一圈
    of=(0,.05,.12,.22,.36);c0=vary(BOARD*.97,.02)
    def cut(a,b,B):return np.unique(np.round([a,b]+[q+s*(bw+o) for q in B for s in(-1,1) for o in of if a<q+s*(bw+o)<b],4))
    d=lambda v,B:max(0,min([abs(v-q) for q in B]+[9.])-bw)
    Zs,Us=cut(z0,z1,ZB),cut(0,W,UB)
    for a,b in zip(Zs,Zs[1:]):
        for p,q in zip(Us,Us[1:]):
            k=(1-.36*math.exp(-d((a+b)/2,ZB)/.11))*(1-.28*math.exp(-d((p+q)/2,UB)/.09));m.quad([P(p,a),P(p,b),P(q,b),P(q,a)],c0*np.array([k,k**1.08,k**1.12]),1.3+.14,n,uv=np.array([(a,p),(b,p),(b,q),(a,q)]))
yc=lambda x:F1+10.6""",1)
rp("    ei.quad([(x_,ye_(x_),EZ0+EL),(x_,ye_(x_),EZ1-.37),(EC,ye_(EC),EZ1-.37),(EC,ye_(EC),EZ0+EL)],vary(BOARD,.02),1.3+.14,unit(np.array([(1 if x_<EC else -1)*.66,-1,0])),uv=np.array([(0,0),(9.1,0),(9.1,9.2),(0,9.2)]))",
"    _W=math.hypot(EC-x_,ye_(EC)-ye_(x_));bceil(ei,lambda u,z:(x_+(EC-x_)*u/_W,ye_(x_)+(ye_(EC)-ye_(x_))*u/_W,z),EZ0+EL,EZ1-.37,_W,(),(0.,_W),unit(np.array([(1 if x_<EC else -1)*.66,-1,0])))")
