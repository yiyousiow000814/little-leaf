# 风渡村两座停车楼：17277 停车楼（两层48位），17297 停车塔（36位）。z 从一楼地面算，y 正的一边是街
import math,random
from zaoxing import FC,B,face,R2,clamp
CC=['#c94f3d','#3f7c96','#e6b24c','#f3efe4','#6f9058','#8a90a8']
def lp(a,b,t):return tuple(a[i]+(b[i]-a[i])*t for i in range(len(a)))
def sub(E,f,x,y,z,a):
    p=f(x,y,z);return E['Fr'](p[0],p[1],f.a+a,p[2])
def car(E,f,x,y,z,a,i,cover=False):      # 简单的小汽车，长 4.8 宽 2.0 高 1.5（只在图里用）
    g=sub(E,f,x,y,z,a);m=['dr1','dr0','dr2','wh','gn','cv3'][i%6]
    if cover:
        pr=[(-2.5,.1),(-2.35,.85),(-1.3,1.0),(-.8,1.55),(1.2,1.6),(2.0,1.0),(2.5,.1)]
        for p,q in zip(pr,pr[1:]):g.quad('cv1',[(-1.05,p[0],p[1]),(1.05,p[0],p[1]),(1.05,q[0],q[1]),(-1.05,q[0],q[1])])
        for e in(-1.05,1.05):
            for p,q in zip(pr,pr[1:]):g.quad('cv1',[(e,p[0],0),(e,q[0],0),(e,q[0],q[1]),(e,p[0],p[1])])
        return
    g.box(m,-.95,-2.35,.32,.95,2.35,.86);pr=[(-1.75,.86),(-1.25,1.45),(.75,1.45),(1.35,.86)]
    for (a0,z0),(a1,z1),k in zip(pr,pr[1:],('gls0',m,'gls0')):g.quad(k,[(-.86,a0,z0),(.86,a0,z0),(.86,a1,z1),(-.86,a1,z1)])
    for e in(-.86,.86):g.quad('gls0',[(e,-1.75,.86),(e,1.35,.86),(e,.75,1.45),(e,-1.25,1.45)])
    for e in(-1,1):
        for y_ in(-1.5,1.45):g.cyl('dark',(e*.98,y_,.33),(e*.74,y_,.33),.33,14)
        g.box('wh',e*.66-.16,2.34,.56,e*.66+.16,2.39,.74);g.box('dr1',e*.66-.16,-2.39,.56,e*.66+.16,-2.34,.72)
def cloth(f,m,P,sag=(0,0,-.35),n=5,edge=True):    # 四角的帆，中间鼓出去
    g=lambda a,b:tuple(((P[0][i]*(1-a)+P[1][i]*a)*(1-b)+(P[3][i]*(1-a)+P[2][i]*a)*b)+sag[i]*math.sin(math.pi*a)*math.sin(math.pi*b)*1. for i in range(3))
    for i in range(n):
        for j in range(n):face(f,m,[g(i/n,j/n),g((i+1)/n,j/n),g((i+1)/n,(j+1)/n),g(i/n,(j+1)/n)],None,True)
    if edge:
        for i in range(4):f.cyl('rp',P[i],P[(i+1)%4],.035,4)
# ——— 停车楼 24.8 × 44.8 ———
W,D=24.8,44.8;H1=3.1;AX=(-6.5,0.);ML=(-12.1,-6.5);MM=(.1,5.7);RX=(5.95,12.1)
BL=[5.8,9.4]+[round(9.4+2.7*i,2) for i in range(1,14)]      # 左排：第一格 3.6 宽，后面 13 格 2.7
BM=[round(9.4+2.7*i,2) for i in range(11)]                  # 中排 10 格
CV=[.3,5.8,9.4,17.5,25.6,33.7,41.8,44.5]                     # 柱子离门面
RA=[(8.5,0.),(11.5,.21),(30.64,2.89),(33.64,3.1)]            # 坡道：离门面, 高
HOLE=(12.5,33.64)
ST=dict(n=16,rise=H1/16,run=.28,w=1.2)
def deck(E,f,w,d,q,c,cars=True):
    hd=d/2;Y=lambda v:hd-v;f.box('bal',-w/2,-d/2,-2,w/2,d/2,-.02);f.box('fw',-w/2+.1,-d/2+.1,-.02,w/2-.1,d/2-.1,.0);near=c.near
    R=random.Random(5)
    # 楼板
    def slab(x0,v0,x1,v1):f.box('fw',x0,Y(v1),H1-.25,x1,Y(v0),H1)
    slab(-W/2,0,RX[0]-.1,D);slab(RX[0]-.1,0,W/2,HOLE[0]);slab(RX[0]-.1,HOLE[1],W/2,D)
    # 坡道
    for (a,za),(b,zb) in zip(RA,RA[1:]):
        f.quad('st0',[(RX[0],Y(a),za+.02),(RX[1],Y(a),za+.02),(RX[1],Y(b),zb+.02),(RX[0],Y(b),zb+.02)])
        if za>.1:f.quad('sof',[(RX[0],Y(a),za-.25),(RX[1],Y(a),za-.25),(RX[1],Y(b),zb-.25),(RX[0],Y(b),zb-.25)])
        for x in(RX[0],RX[1]-.12):f.quad('bal',[(x,Y(a),max(0,za-.25)),(x,Y(b),max(0,zb-.25)),(x,Y(b),zb+.15),(x,Y(a),za+.15)])
        f.quad('dr0',[(8.98,Y(a),za+.035),(9.08,Y(a),za+.035),(9.08,Y(b),zb+.035),(8.98,Y(b),zb+.035)])
    # 柱、梁
    xs=(-12.2,-6.35,.02,5.83,12.2)
    for x in xs:
        for v in CV:
            if x in(-6.35,) and v<5:continue
            if x==.02 and not 9<v<37 :continue
            if x==5.83 and not 8<v<40 and v>1:continue
            f.box('wood',x-.13,Y(v)-.13,0,x+.13,Y(v)+.13,H1-.25);f.box('st0',x-.2,Y(v)-.2,0,x+.2,Y(v)+.2,.5)
            if near:
                for e in(-1,1):f.cyl('wood',(x,Y(v)+e*.05,H1-1.0),(x,Y(v)+e*.75,H1-.45),.06,5)
    for v in CV:f.box('wood',-W/2,Y(v)-.12,H1-.6,W/2 if not HOLE[0]<v<HOLE[1] else RX[0],Y(v)+.12,H1-.25)
    # 外圈：下面石墙脚和绳网，上面木板栏
    G=3.5
    for s,l in(('l',D),('r',D),('b',W)):
        P=FC(s,W/2,D/2);B(f,P,'st0',-l/2,-.25,-.4,l/2,0,.6)
        n=round(l/2.7)
        for i in range(n+1):t=-l/2+l*i/n;f.cyl('wood',(*P(t,-.12),.6),(*P(t,-.12),1.15),.05,5)
        for z in(.85,1.12):f.cyl('rp',(*P(-l/2,-.12),z),(*P(l/2,-.12),z),.035,5)
    P=FC('f',W/2,D/2)
    B(f,P,'st0',G,-.25,-.4,W/2,0,.6);B(f,P,'st0',-6.4,-.25,-.4,-G,0,.6)
    for s,l in(('l',D),('r',D),('b',W),('f',W)):
        P=FC(s,W/2,D/2);B(f,P,'wa0',-l/2,-.12,H1-.35,l/2,.03,H1+1.1);B(f,P,'wh',-l/2-.02,-.17,H1+1.1,l/2+.02,.08,H1+1.18);B(f,P,'dr1',-l/2,.03,H1-.35,l/2,.06,H1-.15)
    for x in(-G,G):f.box('dr1',x-.18,hd-.2,0,x+.18,hd+.06,H1-.3)
    f.box('dr2',-G,hd-.02,2.42,G,hd+.05,2.6)       # 限高杆 2.4
    for x in(-2.4,2.4):f.cyl('rp',(x,hd,H1-.35),(x,hd,2.6),.02,4)
    # 楼梯间 x -12.1..-6.5，离门面 .3..5.8
    n=8
    for k,(v0,v1,dr,z0) in enumerate(((.5,1.7,-1,0),(1.85,3.05,1,H1/2))):
        for i in range(n):
            z=z0+(i+1)*ST['rise'];x=-7.75-i*.28 if dr<0 else -9.71+i*.28
            if i<n-1:f.box('wood',min(x,x+dr*.28),Y(v1),max(0,z-.22),max(x,x+dr*.28),Y(v0),z)
        sl=lambda x:z0+(( -7.75-x) if dr<0 else (x+9.71))/.28*ST['rise']+1.05
        v=v1 if k==0 else v0;f.cyl('dr1',(-7.75,Y(v),sl(-7.75)),(-9.71,Y(v),sl(-9.71)),.035,6)
    f.box('wood',-11.9,Y(3.05),H1/2-.2,-9.71,Y(.5),H1/2)
    f.box('gls0',-12.0,Y(5.6),0,-9.9,Y(3.45),H1+2.35);f.box('dr0',-9.9,Y(5.1),0,-9.86,Y(4.0),2.15);f.box('dr0',-9.9,Y(5.1),H1,-9.86,Y(4.0),H1+2.15)
    # 楼上楼梯间的小屋
    z=H1;f.box('wa1',-W/2,Y(.12),z,-6.4,Y(0),z+2.6);f.box('wa1',-W/2,Y(5.8),z,-W/2+.12,Y(0),z+2.6);f.box('wa1',-W/2,Y(5.8),z,-9.6,Y(5.68),z+2.6);f.box('wood',-6.5,Y(.15),z,-6.35,Y(0),z+2.6);f.box('wood',-6.5,Y(5.8),z,-6.35,Y(5.65),z+2.6)
    for x in(-11.2,-9.3,-7.4):f.box('wh',x-.55,hd-.02,z+.95,x+.55,hd+.04,z+2.15);f.box('gls0',x-.47,hd,z+1.03,x+.47,hd+.06,z+2.07)
    K=8;pr=[(-(5.8+.7)/2*math.cos(math.pi*i/K)-2.9,z+2.55+1.0*math.sin(math.pi*i/K)) for i in range(K+1)]
    for (a,za),(b,zb) in zip(pr,pr[1:]):
        face(f,'cv2',[(-W/2-.3,hd+a,za),(-W/2-.3,hd+b,zb),(-6.1,hd+b,zb),(-6.1,hd+a,za)],None,True)
        for x in(-W/2-.3,-6.1):f.cyl('rp',(x,hd+a,za),(x,hd+b,zb),.05,4)
        for x in(-W/2+.06,-6.4):f.quad('wa1',[(x,hd+a,z+2.55),(x,hd+b,z+2.55),(x,hd+b,zb),(x,hd+a,za)])
    # 楼上的帆：左排 5 张、中排 3 张，桅杆高 5.4
    zd=H1
    for v in CV[1:]:
        if v>5.9 or 1:
            f.cyl('wood',(-6.35,Y(v),zd),(-6.35,Y(v),zd+5.0),.11,7,.06);f.cyl('wood',(-12.2,Y(v),zd),(-12.2,Y(v),zd+2.55),.08,6)
    for v in(9.4,17.5,25.6,33.7,36.4):f.cyl('wood',(5.83,Y(v),zd),(5.83,Y(v),zd+4.4),.09,6);f.cyl('wood',(.02,Y(v),zd),(.02,Y(v),zd+2.6),.07,6)
    cl=['cv0','cv3','cv0','cv2','cv0','cv1'];SV=[(5.8,9.4),(9.4,17.5),(17.5,25.6),(25.6,33.7),(33.7,41.8),(41.8,44.5)]
    for (a,b),m in zip(SV,cl):
        if a==25.6:       # 收起来的一张，卷在横绳上
            f.cyl('cv2',(-6.35,Y(a+.4),zd+3.3),(-6.35,Y(b-.4),zd+3.3),.2,8);continue
        cloth(f,m,[(-12.2,Y(a+.15),zd+2.4),(-6.35,Y(a+.15),zd+4.7),(-6.35,Y(b-.15),zd+3.7),(-12.2,Y(b-.15),zd+2.4)])
    for (a,b),m in zip(((9.4,17.5),(17.5,25.6),(25.6,36.4)),('cv1','cv0','cv3')):cloth(f,m,[(.02,Y(a+.15),zd+2.4),(5.83,Y(a+.15),zd+4.2),(5.83,Y(b-.15),zd+3.2),(.02,Y(b-.15),zd+2.4)])
    for v in(9.4,17.5,25.6,33.7,41.8):f.cyl('rp',(-6.35,Y(v),zd+4.9),(-12.2,Y(v),zd+2.55),.025,4);
    # 晾帆台：楼上右前角，新缝好的帆挂着吹风
    for x in(6.6,11.7):f.cyl('wood',(x,Y(3.2),zd),(x,Y(3.2),zd+5.6),.12,7,.08)
    f.cyl('wood',(6.3,Y(3.2),zd+5.4),(12.0,Y(3.2),zd+5.4),.09,6);cloth(f,'noW',[(6.9,Y(3.2),zd+1.3),(11.4,Y(3.2),zd+1.3),(11.4,Y(3.2),zd+5.3),(6.9,Y(3.2),zd+5.3)],(0,.7,0),6)
    for x in range(3):f.cyl(['cv0','cv2','cv0'][x],(7.0,Y(7.2+x*.5),zd+.22),(11.0,Y(7.2+x*.5),zd+.22),.2,9)
    P=[(RX[0]-.1,HOLE[0]),(RX[0]-.1,HOLE[1])]          # 坡道口的栏
    f.box('wa0',RX[0]-.16,Y(HOLE[1]-1),zd,RX[0]-.04,Y(HOLE[0]),zd+1.1);f.box('wa0',RX[0],Y(HOLE[0]),zd,W/2,Y(HOLE[0]-.12),zd+1.1)
    # 格线、轮挡
    for z in(0,H1):
        for v in BL:f.box('dr0',ML[0],Y(v)-.05,z+.01,ML[1],Y(v)+.05,z+.03)
        for v in BM:f.box('dr0',MM[0],Y(v)-.05,z+.01,MM[1],Y(v)+.05,z+.03)
        for L,x in((BL,-11.35),(BM,5.0)):
            for a,b in zip(L,L[1:]):f.box('wood',x-.09,Y((a+b)/2)-.85,z,x+.09,Y((a+b)/2)+.85,z+.14)
    # 一楼右前角：茶水角和自行车；左后不动
    f.box('wood',10.9,Y(5.6),.42,11.5,Y(1.2),.48);[f.box('wood',10.95,Y(v)-.05,0,11.45,Y(v)+.05,.42) for v in(1.4,3.4,5.4)]
    f.box('dr0',7.0,Y(1.1),0,8.6,Y(.5),.9);f.cyl('brs',(7.4,Y(.8),.9),(7.4,Y(.8),1.2),.15,10,.1);[f.cyl('wh',(7.9+i*.2,Y(.8),.9),(7.9+i*.2,Y(.8),1.0),.05,8) for i in range(3)]
    for i in range(4):
        v=6.9;x=6.6+i*.7
        for e in(-.52,.52):f.cyl('dark',(x-.02,Y(v+e),.33),(x+.02,Y(v+e),.33),.33,14)
        for a,b in(((0,.52,.33),(0,.1,.85)),((0,.1,.85),(0,-.45,.8)),((0,-.45,.8),(0,-.52,.33)),((0,.1,.85),(0,-.1,.3)),((0,-.1,.3),(0,-.45,.8))):f.cyl(['dr1','dr2','dr0','gn'][i],(x,Y(v+a[1]),a[2]),(x,Y(v+b[1]),b[2]),.025,5)
    for v in(BL[1]+2.7,):f.box('dr0',-12.0,Y(v)-.15,0,-11.7,Y(v)+.15,1.35);f.box('gloP',-11.7,Y(v)-.08,1.0,-11.68,Y(v)+.08,1.2)
    for v in(12.5,20.5,28.5,38):f.box('gloP',-3.4,Y(v)-.6,H1-.34,-3.2,Y(v)+.6,H1-.27)
    if cars:
        for z,L,x,a,p in((0,BL,-9.3,math.pi/2,.62),(0,BM,2.9,-math.pi/2,.5),(H1,BL,-9.3,math.pi/2,.4),(H1,BM,2.9,-math.pi/2,.4)):
            for i,(v0,v1) in enumerate(zip(L,L[1:])):
                r=R.random()
                if z==0 and L is BM and i==9:car(E,f,x,Y((v0+v1)/2),z,a,1,True);continue
                if r<p:car(E,f,x,Y((v0+v1)/2),z,a if R.random()<.8 else -a,R.randrange(6))
# ——— 停车塔 8.0 × 8.4 ———
TW,TD=8.0,8.4;TZ=[round(2.35+1.75*i,2) for i in range(12)];TB=[round(-1.75*i,2) for i in range(1,6)];TE=23.4;TT=24.8
CX=(-2.62,0,2.62);PAL=(2.5,5.6);BACK=2.05      # 车板；后面楼梯间深
# 夜里亮的帆布：(面,格,段) 其他都暗着。gl1 最亮，gl3 很弱
LIT={('r',0,1):'gl1',('r',1,1):'gl2',('f',0,3):'gl3',('r',0,4):'gl3',('f',2,0):'gl2',('l',2,2):'gl2',('b',0,3):'gl3'}
def tower(E,f,w,d,q,c,cars=True,cut=False):
    hw,hd=w/2,d/2;f.box('bal',-hw-.1,-hd-.1,-2,hw+.1,hd+.1,.0)
    SX=(-hw+.12,-1.5,1.5,hw-.12);SY=(hd-.12,-hd+BACK+.1,-hd+.12)
    for x in SX:
        for y in SY:
            if abs(x)<2 and y!=SY[0] and y!=SY[2]:continue
            f.box('wood',x-.12,y-.12,0,x+.12,y+.12,TE);f.box('st0',x-.2,y-.2,-.3,x+.2,y+.2,.55)
    BZ=[2.45]+[round(2.45+3.5*i,2) for i in range(1,6)]+[TE]
    for z in BZ:
        f.box('wood',-hw,hd-.24,z-.12,hw,hd,z+.12);f.box('wood',-hw,-hd,z-.12,hw,-hd+.24,z+.12)
        for e in(-1,1):f.box('wood',e*hw-(.24 if e>0 else 0),-hd,z-.12,e*hw+(.24 if e<0 else 0),hd,z+.12)
    # 帆布墙：每两层车一段，一格一张，红帆绕着塔往上走
    k=0;ALL=[]
    for s,l,T in(('f',w,[(-hw,-1.5),(-1.5,1.5),(1.5,hw)]),('r',d,[(-hd,-.2),(-.2,hd-BACK),(hd-BACK,hd)]),('b',w,[(-hw,-1.5),(-1.5,1.5),(1.5,hw)]),('l',d,[(-hd,-hd+BACK),(-hd+BACK,.2),(.2,hd)])):
        P=FC(s,hw,hd)
        for ti,(a,b) in enumerate(T):
            for j,(z0,z1) in enumerate(zip(BZ,BZ[1:])):
                idx=k+ti;m='cv0'
                if (idx-j)%12 in(1,2):m='cv2'
                if (idx-j)%12 in(3,):m='cv1'
                if cut and s=='f':continue
                if E['NIGHT'] and (s,ti,j) in LIT:m=LIT[(s,ti,j)]
                elif E['NIGHT']:m='nn'+m[2]
                z0+=.2;z1-=.2;a_,b_=a+.2,b-.2;n0=P(0,1);n1=P(0,0);nx=(n0[0]-n1[0],n0[1]-n1[1]);sg=.22
                if (s,ti,j)==('r',2,3):       # 吹破的一张：下边松了，绑着绳子等人来缝
                    cloth(f,m,[(*P(a_,-.02),z0+1.2),(*P(b_,.35),z0+.5),(*P(b_,-.02),z1),(*P(a_,-.02),z1)],(nx[0]*.5,nx[1]*.5,0),5);continue
                cloth(f,m,[(*P(a_,-.02),z0),(*P(b_,-.02),z0),(*P(b_,-.02),z1),(*P(a_,-.02),z1)],(nx[0]*sg,nx[1]*sg,0),4)
                if c.near or 1:
                    for i in range(5):
                        t=a_+(b_-a_)*i/4
                        for zz,zb in((z0,z0-.12),(z1,z1+.12)):f.cyl('rp',(*P(t,-.02),zz),(*P(t+.05,.03),zb),.02,3)
        k+=len(T)
    if E['NIGHT']:       # 车影只在亮的那几格看得见
        for (fc,ti,j),m in LIT.items():
            if fc not in'rl' or ti==(2 if fc=='r' else 0):continue
            P=FC(fc,hw,hd);sg=1 if fc=='r' else -1;a,b=([(-hd,-.2),(-.2,hd-BACK)] if fc=='r' else [None,(-hd+BACK,.2),(.2,hd)])[ti];a+=.25;b-=.25;t0=-sg*(hd-3.2)
            for zz in TZ:
                if not BZ[j]-.1<zz<BZ[j+1]-1.4:continue
                for A in([(-2.3,.3),(2.3,.3),(2.3,.85),(-2.3,.85)],[(-1.7,.85),(1.3,.85),(.7,1.45),(-1.2,1.45)]):
                    Q=[(clamp(t0+sg*u,a,b),zz+v) for u,v in A];Q[0][0]!=Q[1][0] and f.quad('sh'+m[2],[(*P(t,.27),z) for t,z in(Q if sg>0 else Q[::-1])])
    # 一楼
    P=FC('f',hw,hd)
    for a,b in((-hw,-1.6),(1.6,hw)):B(f,P,'wa0',a,-.12,.0,b,.02,2.33)
    for x in(-2.7,2.7):f.box('wh',x-.42,hd-.02,.95,x+.42,hd+.05,2.0);f.box('gls0',x-.34,hd,1.03,x+.34,hd+.07,1.92)
    for s in('l','r','b'):P=FC(s,hw,hd);l=(w if s=='b' else d)/2;B(f,P,'wa0',-l,-.12,0,l,.02,2.33)
    P=FC('f',hw,hd);B(f,P,'inn_',-1.4,-.3,0,1.4,-.25,2.3)
    for i in range(5):B(f,P,'dr0',-1.4,-.1,1.55+i*.15,1.4,.02,1.68+i*.15)       # 卷到一半的门
    P=FC('r',hw,hd);y=hd-BACK/2;B(f,P,'dr1',y-.475,.02,0,y+.475,.07,2.15);B(f,P,'wh',y-.57,.02,0,y-.475,.08,2.25);B(f,P,'wh',y+.475,.02,0,y+.57,.08,2.25)
    # 拱顶
    K=8;pr=[(-(hw+.35)*math.cos(math.pi*i/K),TE+(TT-TE-.05)*math.sin(math.pi*i/K)) for i in range(K+1)]
    for (a,za),(b,zb) in zip(pr,pr[1:]):
        face(f,'cv0',[(a,-hd-.35,za+.05),(b,-hd-.35,zb+.05),(b,hd+.35,zb+.05),(a,hd+.35,za+.05)],None,True);f.quad('sof',[(a,-hd-.35,za),(b,-hd-.35,zb),(b,hd+.35,zb),(a,hd+.35,za)])
        for y in(-hd,hd):f.quad('wa1',[(a,y,TE),(b,y,TE),(b,y,zb),(a,y,za)])
        for y in(-hd-.35,-1.4,1.4,hd+.35):f.cyl('rp',(a,y,za+.07),(b,y,zb+.07),.05,4)
    # 风轮：八片三角帆，给提升机的电池充电
    y=hd+.75;z=20.2;f.cyl('wood',(0,hd-.2,z),(0,y+.1,z),.16,8);f.ball('dr1',(0,y+.15,z),.26,1,10);r=3.1
    T=[math.tau*i/8+.2 for i in range(8)];p=lambda t,rr,o=0:(rr*math.cos(t),y+o,z+rr*math.sin(t))
    for i,t in enumerate(T):
        f.cyl('wood',(0,y,z),p(t,r),.045,5);t2=t+math.tau/8*.72;face(f,['cv2','cv0'][i%2],[p(t,.35,.04),p(t,r,.04),p(t2,r*.86,.22)],None,True);f.cyl('rp',p(t2,r*.86,.22),p(T[(i+1)%8],r*.97),.015,3)
    for i in range(8):f.cyl('rp',p(T[i],r),p(T[(i+1)%8],r),.018,3)
    if cut:
        for x,o in((-1.33,0),(1.33,0)):
            pass
    if cars and cut:
        for i,zz in enumerate(TZ):
            for x in(CX[0],CX[2]):f.box('st0',x-1.25,hd-6.0,zz-.12,x+1.25,hd-.4,zz);car(E,f,x,hd-3.2,zz,0 if (i+int(x))%2 else math.pi,i*2+(x>0)) if (i*7+(x>0)*3)%5 else None
def spec():
    a=dict(编号=17277,名='渡口茶房停车楼',单位='米',坐标='x 往右（站在街上看），离门面 = 从门面往里，高从一楼地面算',外形=dict(宽=W,深=D,层=2,楼上地面高=H1,楼板厚=.25,梁底高=R2(H1-.6),四周栏板=[-.35+H1,H1+1.18]),
     大门=dict(中=0,宽=7.0,限高=2.4,说明='两车道，车靠左走'),车道=dict(x=AX,说明='两层都一样，前后贯通；前面 9.4 米和后面 8 米横着也能开'),
     车位=[dict(层=l+1,排=n,x=[x0,x1],离门面=[a,b],宽=R2(b-a),特别=('轮椅车位' if n=='左' and i==0 else '充电' if n=='左' and i in(1,2) and l==0 else '盖着帆布、很久没开的旧车' if n=='中' and i==9 and l==0 else None)) for l in(0,1) for n,L,(x0,x1) in(('左',BL,ML),('中',BM,MM)) for i,(a,b) in enumerate(zip(L,L[1:]))],
     坡道=dict(x=RX,两车道=True,点=[dict(离门面=v,高=z) for v,z in RA],最陡='14%',两头='3 米长的缓坡，7%',楼板开口离门面=HOLE,开口前面栏板高=1.1),
     柱=dict(粗=.26,石脚=[.4,.5],x=[-12.2,-6.35,.02,5.83,12.2],离门面=CV,不立的=['x -6.35：离门面 0.3','x 0.02：离门面 0.3、5.8、41.8、44.5','x 5.83：离门面 5.8、41.8、44.5']),
     楼梯=dict(间=dict(x=ML,离门面=[.3,5.8]),级数=16,每级高=R2(ST['rise']),踏面=.28,每跑宽=1.2,第一跑=dict(离门面=[.5,1.7],从x=-7.75,到x=-9.71,往='左'),平台=dict(x=[-11.9,-9.71],离门面=[.5,3.05],高=H1/2),第二跑=dict(离门面=[1.85,3.05],从x=-9.71,到x=-7.75,往='右'),进口='右边 x -6.5 整面敞开，从车道旁走进来；门面这一边也敞开 1.2 米宽，x -7.6 到 -6.4'),
     电梯=dict(x=[-12.0,-9.9],离门面=[3.45,5.6],轿厢=[1.6,1.7],门=dict(在='右边',离门面=[4.0,5.1],高=2.15)),楼上小屋=dict(x=[-12.4,-6.4],离门面=[0,5.8],墙高=2.6,拱顶高出=1.0,料='cv2'),
     帆=dict(说明='四角拉在桅杆上，中间垂 0.35',低边高=H1+2.4,高边高='左排前角 7.8、后角 6.8；中排前角 7.3、后角 6.3',桅杆顶高=H1+5.0,左排=[dict(离门面=[a,b],料=m,收起=(a==25.6)) for (a,b),m in zip([(5.8,9.4),(9.4,17.5),(17.5,25.6),(25.6,33.7),(33.7,41.8),(41.8,44.5)],['cv0','cv3','cv0','cv2','cv0','cv1'])],中排=[dict(离门面=[a,b],料=m) for (a,b),m in zip(((9.4,17.5),(17.5,25.6),(25.6,36.4)),('cv1','cv0','cv3'))]),
     晾帆台=dict(层=2,x=[5.85,12.4],离门面=[0,12.5],说明='船帆厂新缝好的帆先挂在这里吹一天风，再上船。架子两根桅杆 x 6.6 和 11.7，离门面 3.2，高 5.6；地上三卷帆布'),
     茶水角=dict(层=1,说明='渡口茶房放的长凳、水壶和杯子，等人的时候坐；旁边四辆自行车',长凳=dict(x=[10.9,11.5],离门面=[1.2,5.6]),柜=dict(x=[7.0,8.6],离门面=[.5,1.1],高=.9),自行车=dict(x=[6.6,7.3,8.0,8.7],离门面=6.9)),灯='车道顶上每 8 米一盏长灯',总车位=48)
    b=dict(编号=17297,名='风渡船帆厂停车塔',单位='米',外形=dict(宽=TW,深=TD,墙高=TE,最高=TT,说明='外形高 24.8 不变，墙高从 24.2 改成 23.4，顶改成拱'),
     怎么停='车开上门前的圆盘，圆盘把车转正，开进中间的车板，人下车走出来，门落下，车板升上去往左或往右推进空格。取车时圆盘再把车头转向街。',大门=dict(中=0,宽=2.76,高=2.3,做法='往上卷的门'),
     车格=dict(左右x=[CX[0],CX[2]],提升井x=CX[1],车板=PAL,离门面=[.4,6.0],每格净高=1.6,地上每层高=TZ,地下每层高=TB,说明='每层左右各一格。地上 12 层 24 格，一楼左右 2 格，地下 5 层 10 格，一共 36 格',一楼左右格高=0,坑底=-9.6),
     维修楼梯=dict(间=dict(x=[-3.8,3.8],离门面=[6.35,8.2]),每跑宽=.9,每跑升=3.5,级数=17,每级高=.206,踏面=.25,平台长=1.0,跑数=6,到=21.0,门=dict(在='右边墙',离门面=7.38,宽=.95,高=2.15),说明='只给修机器的人走；最上面的平台放提升机，钢索从拱顶下的滑轮过去'),
     帆布墙=dict(说明='木框里一格一张帆，用绳子穿着绷紧，风能透过去。红的和土黄的两张一段段往上绕',横梁高=[2.45]+[round(2.45+3.5*i,2) for i in range(1,6)]+[TE],每面分格=dict(前后=[-4,-1.5,1.5,4],左右='离门面 0、4.0（左边）/4.4（右边）、6.35、8.4'),吹破的一张=dict(在='右边墙最里面一格',横梁段=4,说明='下边松开，等人来缝')),
     风轮=dict(中心高=20.2,离门面=-.75,半径=3.1,片=8,说明='慢慢转，给提升机的电池充电'),夜里=dict(说明='只有这几格帆布透出光，亮度不一样，其他暗着。车影只在亮的格里看得见',亮的格=[dict(面={'f':'S','r':'E','l':'W','b':'N'}[k[0]],从左数第几格=k[1]+1,横梁段=k[2]+1,亮度={'gl1':'亮','gl2':'中','gl3':'弱'}[v],颜色={'gl1':'#ffc878','gl2':'#c98d54','gl3':'#7d6660'}[v]) for k,v in LIT.items()]),总车位=36)
    assert len(a['车位'])==48 and len(TZ)*2+2+len(TB)*2==36
    return a,b
