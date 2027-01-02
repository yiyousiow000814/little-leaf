# 长桥镇 17288 停车塔，36 位。u 沿门面往右，v 往街，z 从一楼地面往上，单位米
# 同一份数字用两次：town.py 画图，做模型.py 写 glb。要改只改这里
import math
FONT='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
W,D=8.0,8.4;HW,HD=W/2,D/2
EAVE,RIDGE=22.6,24.8                       # 屋檐、屋脊；屋脊跟地图的总高一样
BANDS=[3.9,7.64,11.38,15.12,18.86,22.25]    # 绿横梁中线
CAR=dict(长=5.21,宽=2.14,高=2.03)          # 长桥镇自己的车
PL=(2.36,5.6)                              # 车板 宽 长
CX=2.5;CV=.9                               # 左右车格中线、车板中线（往街）
TALL,LOW=2.3,1.9                           # 高格、矮格 每层
UP=[];z=3.0
for k in(TALL,)*5+(LOW,)*4:UP.append((round(z,2),k));z+=k
TOP=round(z,2)
DN=[];z=-.15
for k in(TALL,)*2+(LOW,)*7:z-=k;DN.append((round(z,2),k))
PIT=round(z-.7,2)
DOOR=(1.45,2.6)                            # 大门半宽、高
TAB=(0,HD+2.95,2.5)                        # 转盘中心 u v、半径
WT=(.82,.34,1.7)                           # 配重 半宽、厚、高
WZ=(4.75,17.5)                             # 配重底 最低、最高；车台走 38.25 米，配重走三分之一
STEP=dict(跑=5,级=18,升=3.74/18,踏=.27,宽=.85)    # 维修楼梯，只给修机器的人；再上一架直梯到机器间
SPLIT=-2.05                                # 提升井和维修楼梯中间的墙
mark=lambda name,o=(0,0,0):None            # 写 glb 的时候换成分件用
FINE=True                                   # 近看的细件在 xi.py；远看的模型关掉
def q2(f,m,Q):f.quad(m,Q);f.quad(m,Q[::-1])
class Wall:                                # 一面墙：t 沿墙、o 往外
    def __init__(s,f,side):
        s.f=f;s.L=HW if side in'fb' else HD
        s.g={'f':lambda t,o:(t,HD+o),'b':lambda t,o:(-t,-HD-o),'r':lambda t,o:(HW+o,-t),'l':lambda t,o:(-HW-o,t)}[side]
    def box(s,m,t0,o0,z0,t1,o1,z1):
        a,b=s.g(t0,o0),s.g(t1,o1);s.f.box(m,min(a[0],b[0]),min(a[1],b[1]),z0,max(a[0],b[0]),max(a[1],b[1]),z1)
    def bar(s,m,t0,z0,t1,z1,w,o=.0,th=.1):  # 斜的扁钢，有厚度
        l=math.hypot(t1-t0,z1-z0);nx,nz=-(z1-z0)/l*w/2,(t1-t0)/l*w/2
        P=[(t0+nx,z0+nz),(t1+nx,z1+nz),(t1-nx,z1-nz),(t0-nx,z0-nz)]
        F=[(*s.g(t,o+th),z) for t,z in P];B=[(*s.g(t,o),z) for t,z in P];q2(s.f,m,F)
        for i in range(4):q2(s.f,m,[F[i],F[(i+1)%4],B[(i+1)%4],B[i]])
    def rivet(s,t,z,o=.16,r=.035):          # 圆头铆钉，六片就够
        P=[(*s.g(t+r*math.cos(math.tau*i/6),o),z+r*math.sin(math.tau*i/6)) for i in range(6)];Q=[(*s.g(t+r*.5*math.cos(math.tau*i/6),o+r*.55),z+r*.5*math.sin(math.tau*i/6)) for i in range(6)]
        s.f.quad('grl',Q)
        for i in range(6):s.f.quad('grl',[P[i],P[(i+1)%6],Q[(i+1)%6],Q[i]])
    def plate(s,t,z,a=.3,b=.26):            # 接头的铁板，四颗铆钉
        s.box('gr',t-a,.1,z-b,t+a,.16,z+b)
        for x in(-.65,.65):
            for y in(-.6,.6):s.rivet(t+x*a,z+y*b)
    def win(s,t,z,w,h,lit=False,bars=1):
        s.box('wfr',t-w/2-.1,0,z-.1,t+w/2+.1,.07,z+h+.1);s.box('wfr',t-w/2-.16,0,z-.17,t+w/2+.16,.16,z-.1)
        s.box('glsN' if lit else 'gls0',t-w/2,.06,z,t+w/2,.085,z+h)
        for i in range(1,bars+1):x=t-w/2+w*i/(bars+1);s.box('wfr',x-.03,.07,z,x+.03,.12,z+h)
        s.box('wfr',t-w/2,.07,z+h*.64,t+w/2,.12,z+h*.64+.06)
    def louv(s,t,z,w,h):                     # 通风百叶：绿铁片，白框
        s.box('dark',t-w/2,0,z,t+w/2,.02,z+h);n=round(h/.17)
        for i in range(n):
            a=z+h*i/n;F=[(*s.g(t-w/2,.1),a+.01),(*s.g(t+w/2,.1),a+.01),(*s.g(t+w/2,.03),a+h/n-.03),(*s.g(t-w/2,.03),a+h/n-.03)];q2(s.f,'grl',F)
            s.box('gr',t-w/2,.03,a-.005,t+w/2,.1,a+.012)
        for e in(-1,1):s.box('wfr',t+e*(w/2+.05)-.06,0,z-.1,t+e*(w/2+.05)+.06,.14,z+h+.1)
        s.box('wfr',t-w/2-.1,0,z+h,t+w/2+.1,.14,z+h+.1);s.box('wfr',t-w/2-.16,0,z-.16,t+w/2+.16,.18,z-.02)
    def text(s,m,t,z,h,S,o):                 # 字：字形直接切成面
        for T in glyph(S):
            Q=[(*s.g(t+x*h,o),z+y*h) for x,y in T];q2(s.f,m,Q)
def glyph(S):
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon
    from shapely import constrained_delaunay_triangles as cdt
    F=TTFont(FONT,fontNumber=0);G=F.getGlyphSet();cm=F.getBestCmap();em=F['head'].unitsPerEm;P=[];X=0;g=Polygon()
    for ch in S:
        pn=DecomposingRecordingPen(G);G[cm[ord(ch)]].draw(pn);c=[]
        for op,a in pn.value:
            if op=='moveTo':c=[a[0]]
            elif op=='lineTo':c.append(a[0])
            elif op=='qCurveTo':
                a=list(a);p0=c[-1];on=[]
                for k in range(len(a)-1):e=a[k+1] if k==len(a)-2 else((a[k][0]+a[k+1][0])/2,(a[k][1]+a[k+1][1])/2);on.append((a[k],e))
                for q,e in on:c+=[tuple((1-t)**2*p0[i]+2*t*(1-t)*q[i]+t*t*e[i] for i in(0,1)) for t in(.33,.66,1)];p0=e
            elif op in('closePath','endPath'):P.append([((x+X)/em,y/em) for x,y in c])
        X+=G[cm[ord(ch)]].width
    for p in P:
        if len(p)>3:g=g.symmetric_difference(Polygon(p).buffer(0))
    g=g.buffer(.022).simplify(.004);a,b,c,d=g.bounds;out=[]
    for k in getattr(g,'geoms',[g]):
        for t in cdt(k).geoms:out.append([((x-(a+c)/2)/(d-b),(y-b)/(d-b)) for x,y in list(t.exterior.coords)[:3]])
    return out
def canopy(f,v,z=3.28,o=1.75):               # 站台那种雨棚：红铁皮、平直的檐板；撑脚避开车门
    a,b=-3.95,3.95;q2(f,'rf0',[(a,v,z+.35),(b,v,z+.35),(b,v+o,z),(a,v+o,z)]);q2(f,'rf0d',[(a,v,z+.29),(b,v,z+.29),(b,v+o,z-.06),(a,v+o,z-.06)])
    f.box('cr',a,v+o-.03,z-.17,b,v+o+.03,z+.05)   # 平直的檐板，22 厘米高
    for e in(a,b):q2(f,'rf0d',[(e,v,z+.35),(e,v+o,z),(e,v+o,z-.06),(e,v,z+.29)])
    for i in range(1,18):x=a+(b-a)*i/18;f.cyl('rf0d',(x,v,z+.37),(x,v+o,z+.02),.022,5)
    for u in(-3.82,-1.9,1.68,3.82):
        f.cyl('gr',(u,v,z+.24),(u,v+o-.05,z-.1),.055,6);C=[(u,v+o*.72*math.sin(t),z-1.0+.98*(1-math.cos(t))) for t in(0,.3,.6,.9,1.2,1.5)]
        for p,q in zip(C,C[1:]):f.cyl('gr',p,q,.045,6)
def holed(w,m,t0,t1,o0,o1,z0,z1,H):          # 有洞的墙：H 里每个洞是 左 右 底 顶
    X=sorted({t0,t1,*[min(max(x,t0),t1) for h in H for x in h[:2]]})
    for a,b in zip(X,X[1:]):
        c=(a+b)/2;z=z0
        for h in sorted((h for h in H if h[0]<c<h[1] and h[3]>z0 and h[2]<z1),key=lambda h:h[2]):
            if h[2]>z:w.box(m,a,o0,z,b,o1,h[2])
            z=max(z,h[3])
        if z<z1:w.box(m,a,o0,z,b,o1,z1)
def sdoor(f,w,t,m,name,hinge,N=False,glass=True):  # 人走的小门：往外开，里面一推就开，外面要锁开了才能拉
    w.box('wfr',t-.56,-.25,0,t-.46,.1,2.3);w.box('wfr',t+.46,-.25,0,t+.56,.1,2.3);w.box('wfr',t-.56,-.25,2.2,t+.56,.1,2.3)
    a=t+hinge*.46;p=w.g(a,.06);mark(name,(p[0],p[1],0))
    if glass:
        for q in((t-.45,.06,t-.28,2.19),(t+.28,.06,t+.45,2.19),(t-.28,.06,t+.28,1.25),(t-.28,1.95,t+.28,2.19)):w.box(m,q[0],.02,q[1],q[2],.08,q[3])
        w.box('glsN' if N else 'gls0',t-.28,.04,1.25,t+.28,.06,1.95)
    else:w.box(m,t-.45,.02,.06,t+.45,.08,2.19)
    f.ball('brs',(*w.g(t-hinge*.36,.13),1.1),.045,1,8);w.box('brs',t-.36,-.05,1.0,t+.36,-.01,1.06)   # 里面是横的推杆
    for x in(-.3,.3):w.box('brs',t+x-.02,-.01,1.0,t+x+.02,.02,1.06)
    mark('本体')
DL,DR,DS=-2.2,2.95,3.15                    # 左小门、右小门（正面）、修理门（右墙）的正中
def wheel(f,u,v,z,r,m='arm'):               # 滑轮，面朝街
    n=20;f.cyl(m,(u,v-.07,z),(u,v+.07,z),r,n);f.cyl('dark',(u,v-.09,z),(u,v+.09,z),r*.8,n);f.cyl(m,(u,v-.05,z),(u,v+.1,z),r*.2,10)
    for i in range(6):a=math.tau*i/6;f.cyl(m,(u,v+.1,z),(u+r*.84*math.cos(a),v+.1,z+r*.84*math.sin(a)),.045,5)
def tower(f,night=False,wz=12.2,door=.0,busy=False,arm=None,lamp=None,free=12,near=True):
    N=night
    # 地下的混凝土坑只露一点
    for a_ in((-HW-.12,-HD-.12,-HW+.2,HD+.02),(-HW,-HD-.12,HW,-HD+.2),(HW-.2,-HD-.12,HW+.12,-DS-.5),(HW-.2,-DS+.5,HW+.12,HD+.02),(-HW,HD-.2,DL-.5,HD+.02),(DL+.5,HD-.2,-DOOR[0],HD+.02),(DOOR[0],HD-.2,DR-.5,HD+.02),(DR+.5,HD-.2,HW,HD+.02)):f.box('sto',a_[0],a_[1],-3.0,a_[2],a_[3],.16)
    for a_ in((HW-.2,-DS-.5,HW+.12,-DS+.5),(DL-.5,HD-.2,DL+.5,HD+.02),(DR-.5,HD-.2,DR+.5,HD+.02)):f.box('st',a_[0],a_[1],-3.0,a_[2],a_[3],.05)   # 门槛跟里外一样平
    ws={s:Wall(f,s) for s in'frbl'}
    # 墙：空心箱子四片，正面留门洞
    for s in'rbl':
        w=ws[s];H=[(DS-.5,DS+.5,0,2.25)] if s=='r' else [];holed(w,'sto',-w.L,w.L,-.25,0 if FINE else .06,0,1.0,H);holed(w,'slp',-w.L,w.L,-.25,-.01 if FINE else 0,1.0,3.9,H);FINE and (xi.stones(w,H,seed=ord(s)),xi.boards(w,H,seed=ord(s)+1));w.box('wa0',-w.L,-.25,3.9,w.L,0,EAVE)
    w=ws['f'];dw,dh=DOOR
    H=[(-dw,dw,0,dh),(DL-.5,DL+.5,0,2.25),(DR-.5,DR+.5,0,2.25),(1.73,2.23,1.5,2.3),(-3.44,-3.02,1.4,2.3)]
    holed(w,'sto',-HW,HW,-.25,0 if FINE else .06,0,1.0,H);holed(w,'wa0',-HW,HW,-.25,0,1.0,3.9,H);FINE and xi.stones(w,H,seed=5);w.box('wa0',-HW,-.25,3.9,HW,0,EAVE)
    # 四根铆钉角柱
    for s in'frbl':
        w=ws[s];L=w.L
        for e in(-1,1):
            a,b=sorted((e*(L+.1),e*(L-.34)));w.box('gr',a,0,0,b,.1,22.3)
            if FINE:xi.wb(w,'gr',a-.012,.0,.0,b+.012,.115,.34,.012);[xi.dot(w,'stl2',e*(L-x),.116,z,.022,10) for x in(-.03,.27) for z in(.08,.25)]
            if near:
                for i in range(int(22.0/.62)):
                    for x in(.05,.27):w.rivet(e*(L-x),.35+i*.62,.1,.03)
        for z in BANDS:w.box('gr',-L-.1,0,z-.15,L+.1,.13,z+.15)
    # 两侧和后面：每一段一个人字架，窗在人字下面
    lit={('r',1),('l',0),('r',3)}
    for s,t0,t1 in(('r',-HD+.34,1.9),('l',-1.9,HD-.34)):
        w=ws[s];c=(t0+t1)/2;tp=2.1 if s=='r' else -2.1
        w.box('gr',tp-.17,0,3.9,tp+.17,.1,22.3)
        for i,(z0,z1) in enumerate(zip(BANDS,BANDS[1:])):
            w.bar('gr',t0,z0+.15,c,z1-.15,.2,.0,.1);w.bar('gr',t1,z0+.15,c,z1-.15,.2,.0,.1)
            w.plate(c,z1-.16,.42,.2);w.plate(t0+.12,z0+.26,.24,.22);w.plate(t1-.12,z0+.26,.24,.22)
            w.louv(c,z0+.72,1.45,1.3)
            x=tp+(.95 if s=='r' else -.95);w.win(x,z0+1.15,.62,1.05,N and i==2,0)     # 维修楼梯的小窗
    w=ws['b']
    for i,(z0,z1) in enumerate(zip(BANDS,BANDS[1:])):
        for e in(-1,1):w.bar('gr',e*(HW-.34),z0+.15,0,z1-.15,.2,.0,.1);w.plate(e*(HW-.46),z0+.26,.24,.22)
        w.plate(0,z1-.16,.42,.2)
    # 正面左右两条窗
    w=ws['f']
    for i,(z0,z1) in enumerate(zip(BANDS,BANDS[1:])):
        for e in(-1,1):
            if (e,i)!=(-1,0):w.louv(e*2.42,z0+.8,1.2,2.1)
    t=-2.42;w.box('gr',t-.78,0,4.5,t+.78,.12,7.1);w.box('cr',t-.7,.12,5.68,t+.7,.135,7.02);w.text('sgn',t,5.98,.62,'停车',.15)   # 牌子
    w.box('dark',t-.7,.12,4.58,t+.7,.135,5.6)                                       # 空位数：车站那种翻牌
    for k,c in enumerate('%02d'%free):x=t-.33+.66*k;w.box('flp',x-.3,.135,4.66,x+.3,.17,5.52);w.text('sgL' if N else 'cr',x,4.8,.58,c,.185);w.box('dark',x-.3,.17,5.08,x+.3,.19,5.095)
    # 配重的架子
    for e in(-1,1):
        f.box('gr',e*1.1-.11,HD,4.3,e*1.1+.11,HD+.56,22.5)
        for i in range(int((EAVE-4.6)/.62)):f.ball('grl',(e*1.1,HD+.57,4.6+i*.62),.03,1,6) if near else 0
    for z in BANDS[1:]:f.box('gr',-1.2,HD+.46,z-.09,1.2,HD+.56,z+.09)
    f.box('gr',-1.35,HD,4.22,1.35,HD+.62,4.55)
    for e in(-1,1):f.cyl('dark',(e*.55,HD+.26,4.55),(e*.55,HD+.26,4.74),.12,8)       # 缓冲
    mark('配重',(0,HD+.27,wz));a,t,h=WT;f.box('arm',-a,HD+.1,wz,a,HD+.1+t,wz+h);f.box('cr',-a,HD+.1+t,wz+h*.42,a,HD+.1+t+.02,wz+h*.6)
    for i in range(1,4):f.box('dark',-a,HD+.1+t,wz+h*i/4-.02 if i!=2 else wz+.03,a,HD+.1+t+.015,wz+h*i/4+.01 if i!=2 else wz+.06)
    wheel(f,0,HD+.27,wz+h+.62,.5);f.box('dark',-.1,HD+.14,wz+h,.1,HD+.2,wz+h+.7)
    GZ=23.35;w0=wz+h
    mark('配重钢索',(0,HD+.27,wz))
    for u0,z0,u1,z1 in((-.5,w0+.62,-.58,GZ),(.5,w0+.62,.5,22.78),(.76,w0,.76,22.78)):f.cyl('dark',(u0,HD+.27,z0),(u1,HD+.3,z1),.026,5)   # 三股：配重走一米，车台走三米
    mark('屋顶滑轮',(0,HD+.35,GZ));wheel(f,0,HD+.35,GZ,.62);mark('小滑轮',(.63,HD+.3,22.78));wheel(f,.63,HD+.3,22.78,.16,'gr');mark('本体')
    # 山墙和红铁皮屋顶
    for e in(-1,1):
        q2(f,'wa0' if e<0 else 'glsN' if N else 'gls0',[(-HW,e*HD,EAVE),(HW,e*HD,EAVE),(0,e*HD,RIDGE-.12)])
        o=.4;k=(RIDGE-EAVE)/HW;P=[(e*(HW+o),-HD-.3),(e*(HW+o),HD+.85),(0,HD+.85),(0,-HD-.3)];zz=lambda u:RIDGE-abs(u)*k
        q2(f,'rf0',[(u,v,zz(u)+.0) for u,v in P]);q2(f,'rf0d',[(u,v,zz(u)-.11) for u,v in P])
        for v in(-HD-.3,HD+.85):q2(f,'cr',[(0,v,zz(0)-.2),(e*(HW+o),v,zz(HW+o)-.2),(e*(HW+o),v,zz(HW+o)+.03),(0,v,zz(0)+.03)])
        q2(f,'rf0d',[(e*(HW+o),-HD-.3,zz(HW+o)-.11),(e*(HW+o),HD+.85,zz(HW+o)-.11),(e*(HW+o),HD+.85,zz(HW+o)),(e*(HW+o),-HD-.3,zz(HW+o))])
        if near:
            for i in range(1,16):v=-HD-.3+(D+1.15)*i/16;f.cyl('rf0d',(0,v,RIDGE+.03),(e*(HW+o),v,zz(HW+o)+.03),.03,5)
    f.cyl('rf0d',(0,-HD-.32,RIDGE+.03),(0,HD+.87,RIDGE+.03),.1,8)
    w=ws['f'];y=.62
    zb=22.44;rk=lambda u:RIDGE-.3-abs(u)*.55
    for a in((-3.9,rk(3.9),0,rk(0)),(3.9,rk(3.9),0,rk(0)),(-3.9,zb,3.9,zb)):w.bar('gr',*a,.2,y,.12)
    for e in(-1,1):
        for x in(1.25,2.45):w.bar('gr',e*x,zb,e*x,rk(x),.1,y,.1)
        w.bar('gr',e*2.45,zb,e*1.25,rk(1.25),.1,y,.1);f.box('gr',e*3.7-.08,HD,zb-.06,e*3.7+.08,HD+.75,zb+.06)
    # 一楼：卷门、人走的门、窗
    w=ws['f'];hz=dh*door;FINE and xi.big(f,w,dw,dh,hz)
    if not FINE:w.box('wfr',-dw-.16,0,0,-dw,.1,dh+.16);w.box('wfr',dw,0,0,dw+.16,.1,dh+.16);w.box('wfr',-dw-.16,0,dh,dw+.16,.1,dh+.16)
    mark('卷门');
    if door<.95:
        n=13
        for i in range(n):
            z0=dh*i/n
            if z0+dh/n>hz:w.box('dr0',-dw,-.12,max(z0,hz)+.012,dw,-.05,z0+dh/n)
        w.box('cr',-dw,-.05,hz,dw,-.02,hz+.1)
        w.box('dr0',-dw,-.112,hz,dw,-.1,dh)                              # 板条后面垫一块薄板，缝不透光
    mark('本体');inside(f,N)
    sd=xi.sdoor if FINE else sdoor;sd(f,w,DL,'dr2','小门_左',-1,N);sd(f,w,DR,'dr2','小门_右',1,N);sd(f,ws['r'],DS,'dr1','修理门',-1,N,False)
    if FINE:
        xi.win(w,-3.23,1.4,.42,.9,N,True);xi.win(w,1.98,1.5,.5,.8,N);xi.bench(f);xi.panel(f,w,1.98,N);xi.ground(f)
    else:
        w.win(-3.31,1.4,.62,.9,N,0);w.win(1.98,1.5,.52,.8,N,0);f.box('slp',-3.85,HD+.14,.43,-2.87,HD+.56,.49)
    f.box('dark',-DOOR[0],HD+.16,-.05,DOOR[0],HD+.3,.052)                            # 门口的截水沟
    (xi.canopy if FINE else canopy)(f,HD+.1)
    if not FINE:f.box('gr',-3.95,HD,3.54,3.95,HD+.13,3.76)                                   # 雨棚跟墙接的压条：没有它，墙边会漏一条光
    # 转盘
    if FINE:xi.table(f)
    else:
        mark('转盘',(TAB[0],TAB[1],0));x,y,r=TAB;f.cyl('brs',(x,y,-.06),(x,y,.035),r+.07,48);f.cyl('tabl',(x,y,-.06),(x,y,.05),r,48)
    mark('本体')
    if lamp:lamp(f)
    mark('信号臂')
    if arm:arm(f,busy)

def inside(f,N=False):                      # 一楼里面：中间是车板，两边各 2.4 米给人走，后面是维修楼梯
    I='gloD' if N else 'inn';e1=HW-.26;f0=HD-.26;S=SPLIT
    f.box('st',-e1,S,.0,-1.3,f0,.05);f.box('st',1.3,S,0,e1,f0,.05);f.box('st',-e1,-f0,0,e1,S,.05)
    for v0,v1 in((-3.96,S),(3.72,3.96)):pass
    f.box('st',-1.3,3.72,0,1.3,HD,.05)
    f.box('wa1',-e1,S-.1,.05,e1,S,EAVE);f.box('sto',-e1,S,.05,e1,S+.05,1.0)
    if N:q2(f,'gloD',[(-e1,S+.055,1.0),(e1,S+.055,1.0),(e1,S+.055,2.8),(-e1,S+.055,2.8)])
    for e in(-1,1):
        q2(f,I if e<0 else 'wa1',[(e*(e1-.01),S,.05),(e*(e1-.01),f0,.05),(e*(e1-.01),f0,2.8),(e*(e1-.01),S,2.8)])
        f.box('wa1',min(e*1.3,e*e1),S,2.8,max(e*1.3,e*e1),f0,2.95)                   # 两边的楼板，中间是空的
        for v in(-1.98,3.78):f.box('gr',e*1.37-.06,v-.06,.05,e*1.37+.06,v+.06,EAVE)   # 提升井的柱子
        (xi.gate if FINE else gate)(f,e)
        f.box('gr',min(e*1.43,e*1.47),3.84,.05,max(e*1.43,e*1.47),HD-.25,2.6)                 # 柱子跟前墙中间封住，人绕不到坑前面
    for e in(-1,1):f.box('sto',min(e*1.3,e*1.34),S+.05,-3.0,max(e*1.3,e*1.34),3.76,-.002)   # 坑的两边和前面，不透光
    f.box('sto',-1.3,3.72,-3.0,1.3,3.76,-.002)
    f.box('sto',-e1,S+.01,-3.0,e1,S+.05,.0);f.box('dark',-1.3,S+.05,-3.0,1.3,3.72,-2.9)
    mark('车板',(0,CV,0));(xi.plate if FINE else plate)(f,0,.03);mark('本体')
    for e in(-1,1):f.box('gr',min(e*e1,e*(e1-.12)),3.0,1.05,max(e*e1,e*(e1-.12)),3.25,1.35);f.box('arm',min(e*(e1-.12),e*(e1-.16)),3.06,1.14,max(e*(e1-.12),e*(e1-.16)),3.19,1.27)   # 里面两边各一个红的停
    if FINE:
        for e in(-1,1):                     # 坑边的黄黑条、里面的灯、柱脚、墙脚线
            for k in range(19):xi.bb(f,'dr2' if k%2 else 'dark',e*1.49-.055,-1.95+k*.3,.045,e*1.49+.055,-1.655+k*.3,.053,.002)
            for v in(-.6,2.3):
                f.cyl('gr',(e*2.5,v,2.8),(e*2.5,v,2.76),.13,20);f.ball('bulb',(e*2.5,v,2.74),.085,.8,16)
                for q in range(6):a=math.tau*q/6;f.cyl('gr',(e*2.5+.11*math.cos(a),v+.11*math.sin(a),2.77),(e*2.5+.05*math.cos(a),v+.05*math.sin(a),2.64),.006,5)
                f.cyl('gr',(e*2.5,v,2.645),(e*2.5,v,2.632),.058,14)
            for v in(-1.98,3.78):xi.bb(f,'stl',e*1.37-.1,v-.06,.05,e*1.37+.1,v+.06,.08,.006)
        for z in(1.55,2.35):xi.bb(f,'gr',-e1,S+.0,z,e1,S+.05,z+.1,.01)
        for u in(-2.6,-1.37,0,1.37,2.6):xi.bb(f,'gr',u-.05,S,1.0,u+.05,S+.06,3.6,.01)
    st=STEP;x0=2.3
    for k in range(st['跑']):
        d=-1 if k%2==0 else 1;v1=S-.13 if k%2==0 else S-.13-st['宽']-.06;v0=v1-st['宽'];a=x0 if d<0 else x0-17*st['踏'];z=.05+k*3.74
        for i in range(st['级']-1):x=a+d*i*st['踏'];f.box('gr',min(x,x+d*.29),v0,z+(i+1)*st['升']-.05,max(x,x+d*.29),v1,z+(i+1)*st['升'])
        b=a+d*17*st['踏'];L,H_=sorted((b,d*e1));f.box('gr',L,-f0,z+3.74-.08,H_,S-.11,z+3.74)            # 平台
        for v in((v0,v1) if False else ((v0 if d<0 else v1),)):
            f.cyl('grl',(a,v,z+1.0),(b,v,z+3.74+.95),.025,6)
            for i in range(0,18,3):x=a+d*i*st['踏'];f.cyl('grl',(x,v,z+(i+.5)*st['升']),(x,v,z+1.0+i*st['升']*.985),.018,5)
    # 第 5 跑上去以后：沿后墙走到正中，再上直梯到机器间。靠空的那边都有栏杆
    z=.05+5*3.74;xl=x0-17*st['踏'];vb=S-.13-st['宽']-.03;f.box('gr',xl,-f0,z-.08,.55,vb,z)
    def rail(p,q):
        f.cyl('grl',(*p,z+1.05),(*q,z+1.05),.025,6);f.cyl('grl',(*p,z+.55),(*q,z+.55),.018,5);n=max(1,round(math.dist(p,q)/.9))
        for i in range(n+1):a=[p[c]+(q[c]-p[c])*i/n for c in(0,1)];f.cyl('grl',(*a,z),(*a,z+1.05),.02,5)
    rail((xl,vb),(.55,vb));rail((.55,vb),(.55,-f0))
    for u in(-.2,.2):f.cyl('gr',(u,-f0+.12,z),(u,-f0+.12,23.3),.025,6)
    for i in range(12):f.cyl('gr',(-.2,-f0+.12,z+.3+i*.3),(.2,-f0+.12,z+.3+i*.3),.018,5)
    zf=22.3
    for a in((-e1,-f0,-.5,f0),(.5,-f0,e1,f0),(-.5,-f0+.95,.5,CV-.5),(-.5,CV+.5,.5,f0)):f.box('st',a[0],a[1],zf-.1,a[2],a[3],zf)   # 机器间的地板：一个上人的口，一个过钢索的口
    z=zf;rail((-.5,-f0),(-.5,-f0+.95));rail((-.5,-f0+.95),(.5,-f0+.95))
    for p,q in(((-.5,CV-.5),(.5,CV-.5)),((.5,CV-.5),(.5,CV+.5)),((.5,CV+.5),(-.5,CV+.5)),((-.5,CV+.5),(-.5,CV-.5))):rail(p,q)
def gate(f,e):                              # 坑两边的铁栅门：拉直 5.6 米，关着；车板停稳才往前收成一叠
    mark('铁栅门_左' if e<0 else '铁栅门_右',(e*1.33,3.72,.05));a,b=sorted((e*1.31,e*1.35));v0,v1=-1.92,3.72;n=24;h=(v1-v0)/n
    for z in(.1,1.0,1.9):f.box('grl',a,v0,z,b,v1,z+.05)
    for i in range(n+1):v=v0+h*i;f.box('grl',a,v-.014,.1,b,v+.014,1.95)
    mark('本体')
def plate(f,u,z):
    a,l=PL;f.box('dark',u-a/2,CV-l/2,z-.12,u+a/2,CV+l/2,z+.02)
    for e in(-1,1):f.box('grl',u+e*.79-.2,CV-l/2+.1,z+.02,u+e*.79+.2,CV+l/2-.1,z+.035);f.box('brs',u+e*(a/2-.03)-.03,CV-l/2,z+.02,u+e*(a/2-.03)+.03,CV+l/2,z+.07)
import xi
