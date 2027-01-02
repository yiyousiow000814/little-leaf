# 近看的细件：棱边都磨圆一点。坐标跟 chta.py 一样；w 是一面墙（t 沿墙、o 往外），f 是塔本身（u v z）
import math,random
import chta as c
def _faces(x0,y0,z0,x1,y1,z1,b):
    b=min(b,(x1-x0)*.45,(y1-y0)*.45,(z1-z0)*.45);X,Y,Z=(x0,x1),(y0,y1),(z0,z1);I=(x0+b,x1-b),(y0+b,y1-b),(z0+b,z1-b);O=(X,Y,Z)
    def P(ax,s):                            # 角上三个点里，贴着 ax 那一面的
        return tuple(O[k][s[k]] if k==ax else I[k][s[k]] for k in range(3))
    Q=[]
    for ax in range(3):
        a,d=[k for k in range(3) if k!=ax]
        for e in(0,1):
            r=[]
            for p,q in((0,0),(1,0),(1,1),(0,1)):s=[0,0,0];s[ax]=e;s[a]=p;s[d]=q;r.append(P(ax,s))
            Q.append(r)
        for p in(0,1):
            for q in(0,1):
                s0=[0,0,0];s0[a]=p;s0[d]=q;s1=list(s0);s1[ax]=1;Q.append([P(a,s0),P(a,s1),P(d,s1),P(d,s0)])
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):Q.append([P(n,(i,j,k)) for n in range(3)])
    return Q
def bb(f,m,u0,v0,z0,u1,v1,z1,b=.01):
    for q in _faces(min(u0,u1),min(v0,v1),min(z0,z1),max(u0,u1),max(v0,v1),max(z0,z1),b):f.quad(m,q)
def wb(w,m,t0,o0,z0,t1,o1,z1,b=.01):
    p,q=w.g(t0,o0),w.g(t1,o1);bb(w.f,m,p[0],p[1],z0,q[0],q[1],z1,b)
def rod(w,m,a,b,r,n=8):w.f.cyl(m,(*w.g(a[0],a[1]),a[2]),(*w.g(b[0],b[1]),b[2]),r,n)
def dot(w,m,t,o,z,r,n=8):w.f.ball(m,(*w.g(t,o),z),r,1,n)
def slope(f,m,P,b):                         # 斜的长条：P 是 (v,z) 的截面，b 是 u 的两头
    u0,u1=b;n=len(P);f.quad(m,[(u0,v,z) for v,z in P]);f.quad(m,[(u1,v,z) for v,z in P[::-1]])
    for i in range(n):p,q=P[i],P[(i+1)%n];f.quad(m,[(u0,*p),(u1,*p),(u1,*q),(u0,*q)])
def sill(w,m,t0,t1,z,o=.2):                 # 斜的窗台，下面有滴水线
    for a,b in((t0,t1),):
        p=[(.0,z+.03),(o,z),(o,z-.05),(o-.03,z-.05),(o-.03,z-.04),(o-.05,z-.04),(o-.05,z-.05),(0,z-.05)];g=w.g;n=len(p)
        for t in(a,b):w.f.quad(m,[(*g(t,y),h) for y,h in p])
        for i in range(n):x,y=p[i],p[(i+1)%n];w.f.quad(m,[(*g(a,x[0]),x[1]),(*g(b,x[0]),x[1]),(*g(b,y[0]),y[1]),(*g(a,y[0]),y[1])])
# ---- 人走的门
def sdoor(f,w,t,m,name,h,N=False,glass=True):
    fr='wfr'
    for e in(-1,1):wb(w,fr,t+e*.46,-.25,0,t+e*.56,.06,2.2,.012);wb(w,'wfd',t+e*.445,-.1,.05,t+e*.462,-.03,2.2,.004)     # 门框和门挡
    wb(w,fr,t-.58,-.25,2.2,t+.58,.075,2.32,.014);wb(w,fr,t-.62,-.02,2.32,t+.62,.12,2.36,.01)                              # 门头和滴水条
    d=m+'d';a=t+h*.46;p=w.g(a,.03);c.mark(name,(p[0],p[1],0));L,R_=t-.452,t+.452;y0,y1=-.025,.025
    wb(w,m,L,y0,.065,L+.115,y1,2.185,.006);wb(w,m,R_-.115,y0,.065,R_,y1,2.185,.006)
    for z0,z1 in((.065,.27),(.98,1.11),(2.07,2.185)):wb(w,m,L+.11,y0,z0,R_-.11,y1,z1,.006)
    n=5;x0,x1=L+.115,R_-.115
    for i in range(n):wb(w,m if i%2 else m+'l',x0+(x1-x0)*i/n+.003,-.012,.26,x0+(x1-x0)*(i+1)/n-.003,.012,.99,.006)         # 下半是一条条木板
    wb(w,d,x0,-.006,.26,x1,.006,.99,.001)
    if glass:
        wb(w,'glsN' if N else 'glsT',x0,-.004,1.1,x1,.004,2.08,.001);wb(w,m,t-.013,-.018,1.1,t+.013,.018,2.08,.005);wb(w,m,x0,-.018,1.58,x1,.018,1.606,.005)
        for x,y in((x0,x0+.014),(x1-.014,x1)):wb(w,d,x,-.02,1.1,y,.02,2.08,.004)
    else:
        for i in range(n):wb(w,m if i%2 else m+'l',x0+(x1-x0)*i/n+.003,-.012,1.1,x0+(x1-x0)*(i+1)/n-.003,.012,2.08,.006)
        wb(w,d,x0,-.006,1.1,x1,.006,2.08,.001)
        for z in(.17,2.13):wb(w,'stl',L+.0,.025,z-.028,L+.62 if h<0 else R_-.0,.034,z+.028,.003)
    for z in(.3,1.12,1.95):                  # 三个合页
        rod(w,'stl',(a,.038,z-.05),(a,.038,z+.05),.011,8);wb(w,'stl',a,.024,z-.045,a-h*.07,.031,z+.045,.002)
        for q in(-.028,.028):dot(w,'stl2',a-h*.045,.032,z+q,.0055,6)
        for q in(-.055,.055):dot(w,'stl2',a,.038,z+q,.0125,6)
    k=t-h*.395;wb(w,'stl2',L+.02,.024,.085,R_-.02,.0295,.235,.003)                                                          # 踢脚板
    for x in(-.4,0,.4):
        for z in(.105,.215):dot(w,'stl',t+x,.03,z,.005,6)
    wb(w,'brs',k-.024,.022,.93,k+.024,.033,1.15,.006);rod(w,'brs',(k,.03,1.08),(k,.085,1.08),.011,8);rod(w,'brs',(k,.082,1.08),(k+h*.115,.082,1.08),.0095,8);dot(w,'brs',k+h*.118,.08,1.078,.0125,8);dot(w,'brs',k,.082,1.08,.0135,8)   # 门把
    rod(w,'dark',(k,.03,.985),(k,.0345,.985),.008,8);wb(w,'dark',k-.0035,.03,.958,k+.0035,.0342,.985,.001)                     # 钥匙孔
    for z in(.94,1.14):dot(w,'stl',k,.033,z,.0045,6)
    for x in(-.33,.33):wb(w,'stl',t+x-.02,-.07,1.0,t+x+.02,-.024,1.06,.004)
    rod(w,'stl2',(t-.36,-.075,1.03),(t+.36,-.075,1.03),.017,10);wb(w,'arm',t-.1,-.095,1.012,t+.1,-.088,1.048,.002)               # 里面的推杆
    c.mark('本体')
# ---- 小窗
def win(w,t,z,wd,hh,N=False,curtain=False):
    L,R_=t-wd/2,t+wd/2;T=z+hh
    for a,b in((L-.07,L),(R_,R_+.07)):wb(w,'wfr',a,-.2,z-.02,b,.05,T+.06,.01)
    wb(w,'wfr',L-.07,-.2,T,R_+.07,.05,T+.07,.01);wb(w,'wfr',L-.1,-.02,T+.07,R_+.1,.085,T+.1,.008);sill(w,'st1',L-.11,R_+.11,z,.13)
    y=-.05                                   # 窗扇往里退，才有深度
    for a,b in((L,L+.04),(R_-.04,R_),(t-.02,t+.02)):wb(w,'wfr',a,y-.03,z+.02,b,y+.02,T,.006)
    for a,b in((z+.02,z+.075),(T-.04,T),(z+hh*.62,z+hh*.62+.03)):wb(w,'wfr',L+.03,y-.03,a,R_-.03,y+.018,b,.006)
    wb(w,'glsN' if N else 'glsT',L+.03,y-.008,z+.05,R_-.03,y-.002,T-.02,.001)
    rod(w,'brs',(t,y+.02,z+.3),(t,y+.045,z+.3),.008,6);rod(w,'brs',(t,y+.042,z+.3),(t,y+.042,z+.23),.0065,6)                    # 窗把手
    for zz in(z+.14,T-.14):
        for e in(-1,1):rod(w,'stl2',(t+e*(wd/2-.004),y+.024,zz-.03),(t+e*(wd/2-.004),y+.024,zz+.03),.007,6)
    if curtain:
        rod(w,'brs',(L+.02,y-.05,z+hh*.56),(R_-.02,y-.05,z+hh*.56),.006,6);n=14;P=[(L+.02+(wd-.04)*i/n,y-.05-(.018 if i%2 else 0)) for i in range(n+1)]
        for p,q in zip(P,P[1:]):w.f.quad('cur',[(*w.g(*p),z+.05),(*w.g(*q),z+.05),(*w.g(*q),z+hh*.56),(*w.g(*p),z+hh*.56)])
# ---- 按钮箱
def panel(f,w,t,N=False):
    z0,z1=.95,1.37;wb(w,'gr',t-.19,.05,z0-.02,t+.19,.075,z1+.02,.008);wb(w,'gr',t-.165,.07,z0,t+.165,.17,z1,.018)
    g=w.g;f.quad('gr',[(*g(t-.195,.06),z1+.055),(*g(t+.195,.06),z1+.055),(*g(t+.195,.235),z1+.005),(*g(t-.195,.235),z1+.005)]);f.quad('gr',[(*g(t-.195,.06),z1+.04),(*g(t-.195,.235),z1-.01),(*g(t+.195,.235),z1-.01),(*g(t+.195,.06),z1+.04)])
    for a,b in(((.235,z1+.005),(.235,z1-.01)),):f.quad('gr',[(*g(t-.195,a[0]),a[1]),(*g(t+.195,a[0]),a[1]),(*g(t+.195,b[0]),b[1]),(*g(t-.195,b[0]),b[1])])
    for e in(-1,1):f.quad('gr',[(*g(t+e*.195,.06),z1+.055),(*g(t+e*.195,.235),z1+.005),(*g(t+e*.195,.235),z1-.01),(*g(t+e*.195,.06),z1+.04)])   # 挡雨的小檐
    wb(w,'cr',t-.14,.168,z0+.03,t+.14,.176,z1-.035,.003)                                                                     # 面板
    for x in(-.128,.128):
        for z in(z0+.042,z1-.047):dot(w,'stl2',t+x,.177,z,.006,6)
    for x,m,r,s in((-.07,'sgG',.03,'开始'),(.07,'arm',.036,'停')):
        zc=z0+.17
        if m=='arm':wb(w,'yel',t+x-.052,.175,zc-.052,t+x+.052,.179,zc+.052,.002)
        rod(w,'stl2',(t+x,.175,zc),(t+x,.188,zc),r+.009,20);rod(w,m,(t+x,.186,zc),(t+x,.205,zc),r,20);dot(w,m,t+x,.203,zc,r*.55,14) if 0 else rod(w,m,(t+x,.204,zc),(t+x,.209,zc),r*.8,20)
        w.text('sgn',t+x,z0+.06,.04,s,.1775)
    for x,m in((-.07,'sgG'),(.07,'sgA')):                                                                                     # 两盏小灯：可以开、车在动
        zc=z1-.1;rod(w,'stl',(t+x,.175,zc),(t+x,.183,zc),.021,14);dot(w,m,t+x,.182,zc,.0155,12)
    for i in range(4):wb(w,'dark',t-.022,.1755,z1-.125+i*.014,t+.022,.1775,z1-.118+i*.014,.0005)                                # 讲话孔
    rod(w,'gr',(t+.13,.1,z1+.02),(t+.13,.1,z1+.03),.016,8)
# ---- 雨棚
def canopy(f,v,z=3.28,o=1.75):
    a,b=-3.98,3.98;v=c.HD;o+=.1;k=.35/o;H=lambda y:z+.35-k*y                   # 屋面从墙边开始，不留缝
    slope(f,'rf0',[(v,H(0)),(v+o,H(o)),(v+o,H(o)-.022),(v,H(0)-.022)],(a,b));slope(f,'rf0d',[(v,H(0)-.022),(v+o,H(o)-.022),(v+o,H(o)-.03),(v,H(0)-.03)],(a+.01,b-.01))
    for i in range(20):x=a+.1+(b-a-.2)*i/19;slope(f,'rf0l',[(v,H(0)+.024),(v+o+.015,H(o)+.021),(v+o+.015,H(o)-.004),(v,H(0)-.001)],(x-.013,x+.013))   # 站立的接缝
    slope(f,'gr',[(v,H(0)+.13),(v+.02,H(0)+.13),(v+.13,H(.13)+.035),(v+.13,H(.13)+.018),(v,H(0)+.02)],(a,b))                                 # 压墙的铁皮
    bb(f,'cr',a-.02,v+o,z-.17,b+.02,v+o+.03,z+.03,.006);bb(f,'cr',a-.02,v+o-.005,z-.185,b+.02,v+o+.042,z-.155,.008);bb(f,'cr',a-.02,v+o-.005,z+.012,b+.02,v+o+.045,z+.035,.007)   # 平直的檐板，上下各一条线脚
    for e in(a,b):slope(f,'cr',[(v+.02,H(0)-.14),(v+o,H(o)-.17),(v+o,H(o)+.03),(v+.02,H(0)+.03)],(e-.02,e+.02))                                 # 两头的侧板
    for y in(.55,1.15,1.7):slope(f,'gr',[(v+y-.03,H(y)-.03),(v+y+.03,H(y+.03)-.03),(v+y+.03,H(y)-.1),(v+y-.03,H(y)-.1)],(a+.03,b-.03))           # 檩条
    for u in(-3.8,-1.72,1.72,3.8):
        s=.1 if abs(u)>3 else 0;y0=v+s;bb(f,'gr',u-.045,y0,2.44,u+.045,y0+.035,H(s)-.03,.006)                                                 # 贴墙的铁条，一直到屋面
        slope(f,'gr',[(y0,H(s)-.1),(v+o-.03,H(o-.03)-.1),(v+o-.03,H(o-.03)-.17),(y0,H(s)-.17)],(u-.028,u+.028))                            # 托着檩条的斜梁
        for zz in(2.5,2.68,3.3):f.ball('grl',(u,y0+.037,zz),.014,1,8)
        # 弯的撑：下头钉在贴墙铁条，上头钉在斜梁
        z0,y1=2.52,1.38;n=14;zt=H(y1)-.17;P=[(u,y0+.03+(v+y1-y0-.03)*(1-math.cos(math.pi/2*i/n)),z0+(zt-z0)*math.sin(math.pi/2*i/n)) for i in range(n+1)]
        for p,q in zip(P,P[1:]):f.cyl('gr',p,q,.026,8)
        for p in P[1:-1]:f.ball('gr',p,.026,1,8)
        bb(f,'gr',u-.04,y0+.03,z0-.07,u+.04,y0+.05,z0+.07,.005);bb(f,'gr',u-.04,v+y1-.09,zt-.012,u+.04,v+y1+.09,zt+.006,.004)
        cy,cz,r=y0+.3,H(.3)-.17-.25,.125;m=20                                                                                            # 三角里的铁圈，碰着梁和铁条
        cy=y0+.035+r+.012;cz=H(cy-v)-.17-r-.012;R=[(u,cy+r*math.cos(math.tau*i/m),cz+r*math.sin(math.tau*i/m)) for i in range(m)]
        for i in range(m):f.cyl('gr',R[i],R[(i+1)%m],.013,6)
# ---- 墙脚的石头、旧枕木
def stones(w,H,z0=.0,z1=.93,seed=1):
    R=random.Random(seed);rows=3;h=(z1-z0)/rows;M=w.L-.33;H=[(q[0]-(.17 if q[1]-q[0]>2 else .06),q[1]+(.17 if q[1]-q[0]>2 else .06),*q[2:]) if q[2]<.5 else q for q in H];c.holed(w,'stm',-M,M,0,.035,z0,z1,H)   # 角柱和门框后面不排石头
    for r in range(rows):
        x=-w.L+.02-(r%2)*.28;zz=z0+r*h
        while x<w.L:
            l=R.uniform(.5,.82);a,b=max(x,-M),min(x+l,M);x+=l
            S=[(a,b)]
            for q in H:S=[s for a_,b_ in S for s in((a_,min(b_,q[0])),(max(a_,q[1]),b_)) if s[1]-s[0]>.06] if q[2]<zz+h-.02 else S
            for a_,b_ in S:
                m='st%d'%R.choice([0,0,1,1,2]);d=R.uniform(-.006,.006);wb(w,m,a_+.008,.0,zz+.008,b_-.008,.075+d,zz+h-.008,.018)
    X=sorted({-M,M,*[min(max(v,-M),M) for q in H for v in q[:2]]})
    for a,b in zip(X,X[1:]):
        m=(a+b)/2
        if any(q[0]<m<q[1] and q[2]<z1+.05 for q in H) or b-a<.05:continue
        n=max(1,round((b-a)/1.1))
        for i in range(n):wb(w,'st1' if i%2 else 'st0',a+(b-a)*i/n+.004,0,z1,a+(b-a)*(i+1)/n-.004,.1,z1+.07,.015)
def boards(w,H,z0=1.0,z1=3.9,seed=3):
    R=random.Random(seed);n=11;h=(z1-z0)/n;c.holed(w,'dark',-w.L,w.L,-.02,.005,z0,z1,H)
    for r in range(n):
        x=-w.L-R.uniform(0,1.4);zz=z0+r*h
        while x<w.L:
            l=2.4;a,b=max(x,-w.L),min(x+l,w.L);x+=l;S=[(a,b)]
            for q in H:S=[s for a_,b_ in S for s in((a_,min(b_,q[0])),(max(a_,q[1]),b_)) if s[1]-s[0]>.05] if q[3]>zz+.02 and q[2]<zz+h else S
            for a_,b_ in S:
                wb(w,'sl%d'%R.choice([0,0,1,2]),a_+.004,0,zz+.005,b_-.004,.045+R.uniform(-.004,.004),zz+h-.005,.012)
                for t in(a_+.09,b_-.09):
                    if b_-a_>.4:dot(w,'stl',t,.046,zz+h/2,.013,6)
# ---- 门前的地、圆盘
def ground(f):
    from shapely.geometry import Polygon,Point,box
    from shapely.ops import unary_union
    from shapely import constrained_delaunay_triangles as cdt
    R=random.Random(7);h=c.HD;T=(c.TAB[0],c.TAB[1]);A=box(-4.3,h+.02,4.3,h+.95).union(box(-3.1,h+.02,3.1,h+5.55)).difference(Point(*T).buffer(c.TAB[2]+.16,64));top=.045
    def slab(m,g,z,bev=.012,j=.009):
        g=g.buffer(-j)
        for p in getattr(g,'geoms',[g]):
            if p.is_empty or p.area<.004:continue
            q=p.buffer(-bev)
            if q.is_empty:continue
            for s in getattr(q,'geoms',[q]):
                for t in cdt(s).geoms:f.quad(m,[(x,y,z) for x,y in list(t.exterior.coords)[:3]])
            # 圆一点的边：外圈低一点
            o=list(p.exterior.coords)[:-1]
            for a,b in zip(o,o[1:]+o[:1]):
                l=math.dist(a,b)
                if l<1e-6:continue
                nx,ny=-(b[1]-a[1])/l*bev,(b[0]-a[0])/l*bev;s=1 if p.exterior.is_ccw else -1;f.quad(m,[(*a,z-bev),(*b,z-bev),(b[0]+nx*s,b[1]+ny*s,z),(a[0]+nx*s,a[1]+ny*s,z)]);f.quad(m,[(*a,z-.05),(*b,z-.05),(*b,z-bev),(*a,z-bev)])
    for t in cdt(A).geoms:f.quad('pvm',[(x,y,top-.016) for x,y in list(t.exterior.coords)[:3]])
    edge=A.boundary;inner=A.buffer(-.17,join_style=2)
    # 边石
    def strip(x0,y0,x1,y1,l=.9):
        L=max(x1-x0,y1-y0);n=max(1,round(L/l))
        for i in range(n):
            a,b=i/n,(i+1)/n;g=box(x0+(x1-x0)*a,y0,x0+(x1-x0)*b,y1) if x1-x0>y1-y0 else box(x0,y0+(y1-y0)*a,x1,y0+(y1-y0)*b)
            slab('pv%d'%R.choice([0,2]),g.intersection(A),top,.016);K.append(g)
    K=[];strip(-4.3,h+.02,-4.13,h+.95);strip(4.13,h+.02,4.3,h+.95);strip(-4.13,h+.78,-2.93,h+.95);strip(2.93,h+.78,4.13,h+.95);strip(-3.1,h+.95,-2.93,h+5.38);strip(2.93,h+.95,3.1,h+5.38)
    x=-3.1
    strip(-3.1,h+5.38,3.1,h+5.55)
    rest=A.difference(unary_union(K).buffer(.0005));r=0;y=h+.02
    while y<h+5.4:
        x=-4.2-(r%2)*.37
        while x<4.3:
            l=R.choice([.62,.74,.86]);slab('pv%d'%R.choice([0,0,1,1,2]),box(x,y,x+l,y+.447).intersection(rest),top);x+=l
        y+=.447;r+=1
    X=[-4.3,4.3];e=.3                         # 四周的土坡和往停车位的斜面，车轮不会颠
    for a,b in((( -3.1,h+5.55),(3.1,h+5.55)),):f.quad('pv0',[(a[0],a[1],top-.012),(b[0],b[1],top-.012),(b[0],b[1]+.45,-.01),(a[0],a[1]+.45,-.01)])
    # 前面的地低一点时，斜面接着往下走（12%），车开得上来；地是平的就埋在地下看不到
    f.quad('pv0',[(-3.1,h+6,-.01),(3.1,h+6,-.01),(3.1,h+7.8,-.23),(-3.1,h+7.8,-.23)])
    for s in(-1,1):f.quad('pv2',[(s*3.1,h+5.55,top-.012),(s*3.1,h+6,-.01),(s*3.1,h+6,-.3),(s*3.1,h+5.55,-.3)]);f.quad('pv2',[(s*3.1,h+6,-.01),(s*3.1,h+7.8,-.23),(s*3.1,h+7.8,-.3),(s*3.1,h+6,-.3)])
    L=[(-4.3,h),(-4.3,h+.95),(-3.1,h+.95),(-3.1,h+5.55)];
    for s in(-1,1):
        for p,q in zip(L,L[1:]):f.quad('pv2',[(s*abs(p[0]),p[1],top-.012),(s*abs(q[0]),q[1],top-.012),(s*abs(q[0]),q[1],-.3),(s*abs(p[0]),p[1],-.3)])
def table(f,near=True):
    x,y,r=c.TAB;f.cyl('stl',(x,y,-.06),(x,y,.03),r+.16,72);f.cyl('dark',(x,y,-.05),(x,y,.034),r+.025,72);n=72
    for i in range(n):                       # 外圈：一格黄一格深
        a,b=math.tau*i/n,math.tau*(i+1)/n;P=lambda q,w,z:(x+w*math.cos(q),y+w*math.sin(q),z);f.quad('dr2' if i%2 else 'stl',[P(a,r+.03,.045),P(b,r+.03,.045),P(b,r+.15,.045),P(a,r+.15,.045)])
        f.quad('stl',[P(a,r+.15,.045),P(b,r+.15,.045),P(b,r+.16,.03),P(a,r+.16,.03)])
    c.mark('转盘',(x,y,0));f.cyl('tabl',(x,y,-.06),(x,y,.045),r,72)
    Z=.0455
    for e in(-1,1):
        bb(f,'stl2',x+e*.79-.25,y-2.34,.045,x+e*.79+.25,y+2.34,.058,.005)           # 轮子走的两条钢板
        for s in(-1,1):bb(f,'grl',x+e*.79+s*.25-.018,y-2.34,.045,x+e*.79+s*.25+.018,y+2.34,.082,.008)
        for k in range(26):bb(f,'stl',x+e*.79-.2,y-2.25+k*.18,.057,x+e*.79+.2,y-2.225+k*.18,.063,.002)                                        # 防滑条
        for k in range(7):
            for s in(-1,1):f.ball('stl',(x+e*.79+s*.215,y-2.2+k*.733,.058),.014,.6,8)
    for k in range(12):                       # 一块块拼的铁面
        a=math.tau*(k+.5)/12;q=(math.cos(a),math.sin(a));s=(-q[1]*.006,q[0]*.006);w0=.34 if abs(q[0])*2.4<.5 or 1 else 0
        f.quad('dark',[(x+q[0]*w0+s[0],y+q[1]*w0+s[1],Z),(x+q[0]*(r-.02)+s[0],y+q[1]*(r-.02)+s[1],Z),(x+q[0]*(r-.02)-s[0],y+q[1]*(r-.02)-s[1],Z),(x+q[0]*w0-s[0],y+q[1]*w0-s[1],Z)])
    for k in range(36):a=math.tau*k/36;f.ball('stl2',(x+(r-.07)*math.cos(a),y+(r-.07)*math.sin(a),.045),.016,.6,8)
    f.cyl('stl',(x,y,.04),(x,y,.062),.3,32);f.cyl('stl2',(x,y,.06),(x,y,.07),.2,28)
    for k in range(8):a=math.tau*k/8;f.ball('stl2',(x+.25*math.cos(a),y+.25*math.sin(a),.062),.018,.7,8)
# ---- 长凳
def bench(f):
    h=c.HD;u0,u1=-3.95,-2.9;y=h+.13
    for v in(.0,.11,.22,.33):bb(f,'sl%d'%(int(v*100)%3),u0,y+v+.02,.43,u1,y+v+.115,.465,.01)
    for z,v in((.62,.0),(.76,-.02)):bb(f,'sl1',u0,y+v-.01,z,u1,y+v+.02,z+.1,.01)
    for u in(u0+.14,u1-.14):
        P=[(y+.03,.9),(y+.035,.43),(y+.03,.25),(y-.0,.05)];Q=[(y+.44,.425),(y+.42,.25),(y+.46,.05)]
        for S in(P,Q):
            for p,q in zip(S,S[1:]):f.cyl('gr',(u,*p),(u,*q),.019,8)
            for p in S:f.ball('gr',(u,*p),.019,1,8)
            bb(f,'gr',u-.035,S[-1][0]-.035,.045,u+.035,S[-1][0]+.035,.06,.005)
        bb(f,'gr',u-.018,y+.02,.4,u+.018,y+.46,.43,.006);f.cyl('gr',(u,y+.03,.22),(u,y+.425,.22),.012,6)
        for p,q in zip([(y+.035,.66),(y+.25,.69),(y+.42,.67),(y+.455,.6),(y+.44,.43)],[(y+.25,.69),(y+.42,.67),(y+.455,.6),(y+.44,.43)]):f.cyl('gr',(u,*p),(u,*q),.015,8);f.ball('gr',(u,*q),.015,1,8)
        for v in(.067,.177,.287,.397):f.ball('stl2',(u,y+v,.466),.009,.6,6)
# ---- 车板、铁栅门
def plate(f,u,z):
    a,l=c.PL;V0,V1=c.CV-l/2,c.CV+l/2;bb(f,'dark',u-a/2+.05,V0+.05,z-.1,u+a/2-.05,V1-.05,z,.004)
    for e in(-1,1):
        bb(f,'stl',u+e*(a/2-.06)-.05,V0,z-.14,u+e*(a/2-.06)+.05,V1,z+.03,.008);bb(f,'dr2',u+e*(a/2-.025)-.02,V0+.02,z+.03,u+e*(a/2-.025)+.02,V1-.02,z+.07,.008)
        x=u+e*.79;bb(f,'stl2',x-.25,V0+.06,z,x+.25,V1-.06,z+.012,.004)
        for s in(-1,1):bb(f,'grl',x+s*.25-.018,V0+.06,z,x+s*.25+.018,V1-.06,z+.04,.008)
        for k in range(30):bb(f,'stl',x-.2,V0+.2+k*.179,z+.011,x+.2,V0+.222+k*.179,z+.018,.002)
        bb(f,'dr2',x-.24,V0+.1,z+.01,x+.24,V0+.24,z+.1,.03)                                                                   # 前轮的挡块
    for v in(V0,V1-.1):bb(f,'stl',u-a/2+.02,v,z-.14,u+a/2-.02,v+.1,z+.016,.008)
    for k in range(9):v=V0+.3+k*.61;bb(f,'stl',u-.5,v,z-.005,u+.5,v+.05,z+.006,.003)
def gate(f,e):                               # 铁栅门：一格格交叉的扁铁，真的能收
    c.mark('铁栅门_左' if e<0 else '铁栅门_右',(e*1.33,3.72,.05));x=e*1.33;v0,v1=-1.92,3.72;n=14;h=(v1-v0)/n
    bb(f,'gr',x-.022,v0,.055,x+.022,v1,.095,.006);bb(f,'gr',x-.022,v0,1.86,x+.022,v1,1.9,.006)
    for i in range(n+1):bb(f,'gr',x-.012,v0+h*i-.016,.09,x+.012,v0+h*i+.016,1.865,.005)
    for i in range(n):
        a,b=v0+h*i,v0+h*(i+1)
        for j in range(3):
            z0,z1=.1+j*.585,.1+(j+1)*.585
            for s,p,q in((.016,(a,z0),(b,z1)),(-.016,(b,z0),(a,z1))):
                L=math.dist(p,q);ny,nz=-(q[1]-p[1])/L*.011,(q[0]-p[0])/L*.011;P=[(p[0]+ny,p[1]+nz),(q[0]+ny,q[1]+nz),(q[0]-ny,q[1]-nz),(p[0]-ny,p[1]-nz)]
                for d in(s-.003,s+.003):f.quad('grl',[(x+d,*k) for k in P])
                for k in range(4):f.quad('grl',[(x+s-.003,*P[k]),(x+s+.003,*P[k]),(x+s+.003,*P[(k+1)%4]),(x+s-.003,*P[(k+1)%4])])
            f.cyl('stl2',(x-.024,(a+b)/2,(z0+z1)/2),(x+.024,(a+b)/2,(z0+z1)/2),.011,6)
    bb(f,'brs',x-.03,v0+.02,.95,x+.03,v0+.05,1.15,.01);c.mark('本体')
def big(f,w,dw,dh,hz):                       # 大门的框、导轨、卷门盒
    for e in(-1,1):
        wb(w,'wfr',e*dw,-.02,0,e*(dw+.16),.1,dh+.02,.014);wb(w,'gr',e*(dw-.055),-.16,0,e*dw,-.005,dh,.006);wb(w,'dr2',e*(dw+.005),.095,.05,e*(dw+.13),.112,.95,.01)   # 一米以下的护角
        for z in(.15,.5,.85):dot(w,'stl',e*(dw+.067),.113,z,.011,8)
    wb(w,'wfr',-dw-.2,-.02,dh,dw+.2,.12,dh+.17,.016);wb(w,'wfr',-dw-.23,-.02,dh+.17,dw+.23,.15,dh+.2,.008)
