# 小叶镇钟楼。原点：塔中心、门口地面；X 东，Y 上，Z 南（跟着塔转 0.05 弧度）
from kit import *
STONE=hexc('#cdbd9c');STONE2=hexc('#d9cbab');STONED=hexc('#b9a888');PLAS=hexc('#f3e9d2');PLAS2=hexc('#efe3c9')
WOOD=hexc('#8a6244');WOODL=hexc('#a87d56');GREEN=hexc('#5f8a72');GREEND=hexc('#4b705c');WHITE=hexc('#f2ecdd');GOLD=hexc('#d9a441');GOLDD=hexc('#b98432');BRONZE=hexc('#a9803f');BELL=hexc('#b98e46');IRON=hexc('#3c4a48');ROOFC=[hexc(h) for h in('#d9a441','#dfae50','#cf9838','#d6a047','#e3b75e')]
LEAD=hexc('#7d8a88');DARK=hexc('#3b3430');FLOORW=hexc('#b98d60');NAVY=hexc('#2f5560')
FA=[math.pi,math.pi/2,0.,-math.pi/2]  # 北 东 南 西
TF=[ry(a) for a in FA]
H1,H2,H3,H4,HE=4.2,8.4,12.8,12.8,17.0    # 二楼、三楼、四楼地板，屋檐
S1,S2,S3=5.30,5.06,4.72                  # 一二楼、钟面层、挂钟层的半宽
WT=.42
g=.13
B='塔身'
# ---------- 墙 ----------
DOOR=arch(1.96,0,2.10,n=16)
def win(w,v0,h,u=0.,rise=.22):return arch(w,v0,v0+h-rise,rise,10,u)
GW=lambda u:win(.86,1.55,1.75,u)                 # 一楼窗
DW=[win(.80,5.35,2.0,s*.56,.26) for s in(-1,1)]  # 二楼双窗
# 西面的窗跟着楼梯走
ST0,ST1=2.06,4.30;YS0=-1.9;YS1=2.9     # 楼梯的范围：往西 2.06 到 4.30；南北
OPN={0:[DOOR,GW(-3.15),GW(3.15)]+DW,1:[GW(-1.9),GW(1.9)]+DW,2:[GW(-1.9),GW(1.9)]+DW,3:[win(.62,4.55,1.35,-.75,.2),win(.62,1.55,1.35,1.6,.2),win(.62,6.9-.35,1.35,1.6,.2)]}
OPN[3]=[win(.62,2.35,1.35,1.0,.2),win(.62,6.55,1.35,1.0,.2)]
CY=10.62;CR=1.50                          # 钟面中心高、玻璃半径
CLK=Point(0,CY).buffer(CR+.02,quad_segs=24)
BA=arch(2.5,13.62,15.05,1.05,20)           # 钟声开口
BS=[arch(.86,13.72,15.05,.43,10,s*2.62) for s in(-1,1)]
WALLS=[]
def wall(k,hw,v0,v1,ops,col,mat='灰泥'):
    T=TF[k];P=sbox(-hw,v0,hw,v1).difference(unary_union(ops)) if ops else sbox(-hw,v0,hw,v1)
    WALLS.append((k,hw,P,col,mat))   # 外面这一层最后才铺（wallface.py），要先知道石头贴在哪里
    i=hw-WT;Q=sbox(-i,v0,i,v1).difference(unary_union(ops)) if ops else sbox(-i,v0,i,v1);t=grid2(Q,.33,0,v0);add((B,'灰泥里'),np.c_[t,np.full(len(t),i)],(0,0,-1),PLAS2,t,T)
    for o in ops:   # 洞的四边
        p=np.array(shapely.geometry.polygon.orient(o).exterior.coords)
        for a,b in zip(p[:-1],p[1:]):
            d=b-a;L=np.linalg.norm(d)
            if L<1e-6:continue
            n=(-d[1]/L,d[0]/L,0);m=max(1,round(L/.4))
            for j in range(m):
                x,y=a+d*j/m,a+d*(j+1)/m;e_=np.array(n[:2])*-.009;zi=i+.05;quad((B,mat),(*x,i),(*y,i),(*(y+e_),zi),(*(x+e_),zi),n,np.array(col)*.97,T,[(0,0),(.4,0),(.4,.05),(0,.05)]);quad((B,mat),(*(x+e_),zi),(*(y+e_),zi),(*(y+e_),hw),(*(x+e_),hw),n,np.array(col)*.97,T,[(0,0),(.4,0),(.4,.4),(0,.4)])
for k in range(4):
    wall(k,S1,0.,H2,OPN[k],PLAS);wall(k,S2,H2,H3,[CLK],PLAS);wall(k,S3,H3,HE,[BA]+BS,PLAS)
# ---------- 石头墙脚：大石块，一层一层，转角咬住 ----------
def cut(iv,ops,a,b,pad):
    for o in ops:
        x0,y0,x1,y1=o.bounds
        if y0<b-.02 and y1>a+.02:iv=[q for s in iv for q in((s[0],min(s[1],x0-pad)),(max(s[0],x1+pad),s[1])) if q[1]-q[0]>.06]
    return iv
COUR=[(-.55,.30),(.30,.68),(.68,1.04)]
def corner_blocks(hw,a,b,la,lb,out,col,bev=.016):
    for sx in(-1,1):
        for sz in(-1,1):
            # 平面是 L 形：只包外面的角，不会从房间里面的墙角冒出来
            Q=sbox(hw-la,hw-lb,hw+out,hw+out).difference(sbox(-9,-9,hw-.38,hw-.38));Q=Q.buffer(-bev,join_style=2).buffer(bev,quad_segs=2);Q=shapely.transform(Q,lambda q:q*[sx,sz]);M=np.eye(4);M[:3,0]=(1,0,0);M[:3,1]=(0,0,1);M[:3,2]=(0,1,0);M[1,3]=(a+b)/2
            prism((B,'石'),Q,-(b-a-.008)/2,(b-a-.008)/2,vary(col,.028),M,bev,back=True)
PO=[.16,.13,.10]
for r,(a,b) in enumerate(COUR):
    L=(1.02,.72) if r%2==0 else (.72,1.02);corner_blocks(S1,a,b,*L,PO[r],STONE,.022)
    for k in range(4):
        hs=L[0] if k in(0,2) else L[1];iv=cut([(-S1+hs+.006,S1-hs-.006)],OPN[k],a,b,.36)
        for s,t in iv:
            n=max(1,round((t-s)/rng.uniform(.82,.98)));e=np.linspace(s,t,n+1);e[1:-1]+=rng.uniform(-.13,.13,n-1)
            for x,y in zip(e[:-1],e[1:]):prism((B,'石'),sbox(x+.004,a+.004,y-.004,b-.004),S1-.05,S1+PO[r]+rng.normal(0,.004),vary(STONE,.03),TF[k],.022)
# 墙脚顶上一道斜的压顶石
def band(key,hw,prof,col,ops=None,seg=1.1,a=None,T4=TF,pad=.36):
    """一圈线脚：prof 是 [(往外, 高)…] 的截面，四个角斜接"""
    p=np.array(prof,float)
    for k in range(4):
        iv=cut([(-hw,hw)],ops[k],p[:,1].min(),p[:,1].max(),pad) if ops else [(-hw,hw)]
        for s,t in iv:
            n=max(1,round((t-s)/seg));e=np.linspace(s,t,n+1)
            for x,y in zip(e[:-1],e[1:]):
                c=vary(col,.018);m0=x<=-hw+1e-6;m1=y>=hw-1e-6;gp=.003
                for (o0,h0),(o1,h1) in zip(p[:-1],p[1:]):
                    f=lambda X,o,left:X+((-o if left and m0 else gp) if left else (o if m1 else -gp))
                    d=np.array((h1-h0,-(o1-o0)));n_=(0,*( -d[1]*0+np.array((o1-o0,h1-h0))[::-1]*np.array((-1,1))*1.)) if False else None
                    nv=np.array((0.,-(o1-o0),(h1-h0)));nv/=np.linalg.norm(nv)+1e-12
                    quad(key,(f(x,o0,1),h0,hw+o0),(f(y,o0,0),h0,hw+o0),(f(y,o1,0),h1,hw+o1),(f(x,o1,1),h1,hw+o1),nv if nv@nv>0 else (0,1,0),c,T4[k])
                if not m1 and abs(y-t)>1e-6:
                    for (o0,h0),(o1,h1) in zip(p[:-1],p[1:]):
                        nv=np.array((0.,-(o1-o0),(h1-h0)));nv/=np.linalg.norm(nv)+1e-12;quad(key,(y-gp,h0,hw+o0),(y+gp,h0,hw+o0),(y+gp,h1,hw+o1),(y-gp,h1,hw+o1),nv if nv@nv>0 else (0,1,0),np.array(col)*.66,T4[k])
                for X,sg,m in((x,-1,m0),(y,1,m1)):
                    if not m and (abs(X-s)<1e-6 or abs(X-t)<1e-6):
                        q=Polygon([(o,h) for o,h in p]+[(0,p[-1][1]),(0,p[0][1])]).buffer(0);t2=tri2(q);add(key,np.c_[np.full(len(t2),X),t2[:,1],hw+t2[:,0]],(sg,0,0),c,None,T4[k])
band((B,'石'),S1,[(.0,1.04),(.15,1.04),(.165,1.055),(.165,1.12),(.15,1.14),(.0,1.20)],STONE2,OPN)
# 转角石一路上去
def quoins(hw,v0,v1,h,out=.045,col=STONE2):
    n=round((v1-v0)/h);h=(v1-v0)/n
    for j in range(n):L=(.66,.44) if j%2==0 else (.44,.66);corner_blocks(hw,v0+j*h,v0+(j+1)*h,*L,out,col,.014)
quoins(S1,1.2,4.10,.42);quoins(S1,4.42,H2-.12,.42);quoins(S2,H2+.25,H3-.42,.42);quoins(S3,H3+.35,HE-.5,.42)
# 腰线
band((B,'石'),S1,[(0,4.08),(.07,4.10),(.12,4.20),(.13,4.22),(.13,4.34),(.11,4.36),(0,4.42)],STONE2)
band((B,'石'),S2,[(S1-S2,H2-.12),(S1-S2+.05,H2-.12),(S1-S2+.13,H2-.02),(S1-S2+.14,H2+.0),(S1-S2+.14,H2+.09),(S1-S2+.12,H2+.11),(.0,H2+.27)],STONE2)
# 挂钟层下面的石头挑檐和托石
band((B,'石'),S3,[(S2-S3,H3-.42),(S2-S3+.06,H3-.42),(S2-S3+.08,H3-.34),(S2-S3+.10,H3-.10),(S2-S3+.36,H3-.06),(S2-S3+.38,H3-.04),(S2-S3+.38,H3+.10),(S2-S3+.36,H3+.12),(0,H3+.36)],STONE2)
for k in range(4):
    for u in np.linspace(-4.55,4.55,12):
        if abs(u)<.6:continue      # 中间让给钟面顶上的那块大石头
        q=Polygon([(0,0),(0,-.30),(.07,-.28),(.16,-.18),(.27,-.06),(.27,0)]);T=TF[k]@mv(u-.10,H3-.06,S2)@ry(-math.pi/2)
        prism((B,'石'),Polygon([(x,y) for x,y in q.exterior.coords[:-1]]),-.20,0.,vary(STONE2,.02),TF[k]@mv(u+.10,H3-.055,S2+.02)@ry(-math.pi/2)@mv(0,0,0),.012,back=True)
# ---------- 门 ----------
T=TF[0]
arch_stones((B,'石'),1.96,-.02,2.10,None,.30,S1-.30,S1+.19,STONE2,T,n=11,bev=.02,jambh=.52)
# 门槛和门口平板：跟广场一样平
box((B,'石'),(2.7,.16,1.15),(0,-.08+.004,S1+.35),STONE2,T,.01)
box((B,'石'),(1.96,.16,.6),(0,-.08+.004,S1-.28),STONE,T,.008)
ZD=S1-.24
def door_leaf(s):
    """一扇门：直板、三道横档、上面一块小玻璃；原点在铰链"""
    N=('门_左' if s<0 else '门_右');w=.865;h=2.30;K=(N,'漆');xs=np.linspace(0,w,6)
    for a,b in zip(xs[:-1],xs[1:]):
        x0,x1=(a,b) if s<0 else (-b,-a)
        box(K,(x1-x0-.004,h,.045),((x0+x1)/2,h/2,0),vary(GREEN,.022,.006),I4,.007)
    for y,hh in((.17,.24),(1.06,.15),(2.20,.16)):
        for z in(-1,1):box(K,(w-.02,hh,.026),(-s*w/2,y,z*.033),vary(GREEND,.02,.004),I4,.006)
    for x in(.055,w-.055):
        for z in(-1,1):box(K,(.10,h,.027),(-s*x,h/2,z*.033),vary(GREEND,.02,.004),I4,.006)
    if s<0:box(K,(.050,h-.02,.016),(w+.008,h/2,.054),GREEND,I4,.005)   # 盖缝条，装在后开的那扇外面
    for y in(.34,1.9):                     # 长铰链
        beam((N,'铁'),(-s*.01,y,.052),(-s*.60,y,.052),.012,.055,IRON,bev=.004);lathe((N,'铁'),[(.0,0),(.034,.0),(.034,.018),(.0,.022)],IRON,mv(-s*.60,y,.05)@rx(math.pi/2),10)
    x=-s*(w-.10)
    for z in(-1,1):
        lathe((N,'铜'),[(0,0),(.045,0),(.045,.008),(.016,.014),(.016,.05),(.0,.05)],BRONZE,mv(x,1.02,z*.047)@rx(z*math.pi/2),14);tube((N,'铜'),[(x,1.02,z*.095),(x+s*.06,1.018,z*.10),(x+s*.13,1.005,z*.098)],[.014,.013,.011],BRONZE);box((N,'铜'),(.036,.09,.006),(x,.90,z*.049),BRONZE,I4,.003);box((N,'铁'),(.008,.026,.007),(x,.895,z*.0505),DARK,I4,.001)
for s in(-1,1):door_leaf(s)
DOORPOS={'门_左':(-.875,0.012,ZD),'门_右':(.875,0.012,ZD)}
for s in(-1,1):box((B,'漆'),(.10,2.34,.13),(s*.93,1.17,ZD),WHITE,T,.01)
box((B,'漆'),(1.96,.12,.15),(0,2.385,ZD),WHITE,T,.012)
FAN=arch(1.96,2.44,2.445,.64,18)
fr=DOOR.intersection(sbox(-2,2.44,2,4))
prism((B,'漆'),fr.difference(fr.buffer(-.07)),ZD-.05,ZD+.05,WHITE,T,.008,back=True)
for a in(45,90,135):
    q=math.radians(a);beam((B,'漆'),(.16*math.cos(q),2.46+.16*math.sin(q),ZD),(.92*math.cos(q),2.44+.57*math.sin(q),ZD),.035,.035,WHITE,T,up=(0,0,1),bev=.006)
prism((B,'漆'),Point(0,2.44).buffer(.20,quad_segs=8).intersection(sbox(-1,2.44,1,3)),ZD-.02,ZD+.04,WHITE,T,.006,back=True)
def glass(poly,w,T,k='玻璃',back=True):
    x0,y0,x1,y1=poly.bounds;t=tri2(poly);uv=(t-[(x0+x1)/2,y0])/[(x1-x0),(y1-y0)]+[.5,0];add((B,k),np.c_[t,np.full(len(t),w)],(0,0,1),(1,1,1),uv,T,(x1-x0,y1-y0))
glass(fr.buffer(-.05),ZD,T)
# 门上的小雨棚：两根弯木撑、金黄瓦，跟大屋顶同一种
def tiles(key,a,b,c,d,rowh=.27,tw=.24,T=I4,cols=ROOFC,lift=.022,clip=None):
    """一面斜屋顶铺鱼鳞瓦：a 左下 b 右下 c 右上 d 左上"""
    a,b,c,d=[np.array(q,float) for q in(a,b,c,d)];n=np.cross(b-a,d-a);n/=np.linalg.norm(n);H=np.linalg.norm((c+d)/2-(a+b)/2);R=max(1,round(H/rowh));up=((c+d)/2-(a+b)/2)/H;rt=np.cross(up,n)
    SH=[(-.5,.0),(-.42,-.16),(-.24,-.27),(0,-.31),(.24,-.27),(.42,-.16),(.5,0),(.5,1.02),(-.5,1.02)]
    for r in range(R):
        f=r/R;L=a+(d-a)*f;Q=b+(c-b)*f;W=np.linalg.norm(Q-L);m=max(1,round(W/tw));w=W/m;hh=H/R;off=.5 if r%2 else 0
        for i in range(m+(1 if off else 0)):
            x0,x1=max(0,(i-off)),min(m,(i+1-off))
            if x1-x0<.05:continue
            o=L+rt*w*(x0+x1)/2;ww=w*(x1-x0);l0=lift+.018+rng.normal(0,.002);l1=.006;col=vary(cols[int(rng.choice(len(cols),p=[.5,.2,.14,.1,.06]))],.018,.006)
            pts=[(px*ww*.975,py*hh) for px,py in SH];P=[o+rt*x+up*(y+.31*hh*.0)+n*(l0+(l1-l0)*np.clip((y/hh+.31)/1.33,0,1)) for x,y in pts];lo=[p-n*.016 for p in P[:7]]
            tr=[];
            for j in range(1,8):tr+=[P[0],P[j],P[j+1]]
            nn=n*1.+up*.0;add(key,tr,nn,col,[(x+i*.7+r*.3,y+r*.37) for q in range(1,8) for x,y in(pts[0],pts[q],pts[q+1])],T)
            for j in range(6):
                e=P[j+1]-P[j];sn=np.cross(e,n);sn/=np.linalg.norm(sn)+1e-9;quad(key,lo[j],lo[j+1],P[j+1],P[j],sn if sn@up<0 else -sn,np.array(col)*.88,T)
def ridge(key,a,b,r,T=I4,seg=.19,col=GOLD):
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(1,round(L/seg));d=(b-a)/n
    for i in range(n):tube(key,[a+d*(i-.06),a+d*(i+1)],[r*1.07,r*.95],vary(col,.03),T,10)
HD=1.25;HW=1.62;HZ=S1
for s in(-1,1):
    a,b,c,d=(0,4.02,HZ+HD),(s*HW,3.36,HZ+HD),(s*HW,3.36,HZ-.02),(0,4.02,HZ-.02)
    lo,hi=(b,c),(a,d)
    if s>0:tiles((B,'瓦'),b,c,d,a,.25,.23,T)
    else:tiles((B,'瓦'),c,b,a,d,.25,.23,T)
    nx=np.array((s*.66,1.62));nx/=np.linalg.norm(nx)
    prism((B,'木'),Polygon([(0,4.0),(s*(HW+.05),3.3196),(s*(HW+.05),3.2596),(0,3.93)]),HZ,HZ+HD-.02,WOODL,T,.0,back=True)
    beam((B,'木'),(0,3.93,HZ+HD-.03),(s*(HW+.07),3.25,HZ+HD-.03),.07,.15,WOOD,T,bev=.012)
    beam((B,'木'),(s*1.42,3.25,HZ-.02),(s*1.42,3.25,HZ+HD-.05),.11,.13,WOOD,T,bev=.014)
    cv=[(s*1.42,2.30,HZ+.10),(s*1.42,2.62,HZ+.20),(s*1.42,2.93,HZ+.45),(s*1.42,3.16,HZ+.84)]
    for p,q in zip(cv[:-1],cv[1:]):beam((B,'木'),p,np.array(q)+(np.array(q)-p)*.06,.10,.11,WOOD,T,bev=.012)
    beam((B,'木'),(s*1.42,2.18,HZ+.065),(s*1.42,3.22,HZ+.065),.13,.11,WOOD,T,bev=.014);box((B,'石'),(.22,.20,.24),(s*1.42,2.10,HZ+.06),STONE2,T,.02)
beam((B,'木'),(-1.5,3.25,HZ+HD-.14),(1.5,3.25,HZ+HD-.14),.11,.13,WOOD,T,bev=.014)
beam((B,'木'),(0,3.28,HZ+HD-.08),(0,3.90,HZ+HD-.08),.10,.09,WOOD,T,up=(1,0,0),bev=.012)
ridge((B,'瓦'),(0,4.045,HZ+HD+.02),(0,4.045,HZ),.065,T)
for s in(-1,1):beam((B,'木'),(s*(HW+.06),3.285,HZ-.01),(s*(HW+.06),3.285,HZ+HD-.04),.035,.10,WOOD,T,bev=.008)   # 檐口板，从下面看不到瓦的背面
# 两边斜边压一排脊瓦，瓦头不外露
for s in(-1,1):ridge((B,'瓦'),(s*.03,4.045,HZ+HD-.02),(s*(HW+.01),3.385,HZ+HD-.02),.055,T)
# 墙跟雨棚接的地方一条铅皮
for s in(-1,1):beam((B,'金属'),(0,4.10,HZ+.015),(s*(HW-.03),3.455,HZ+.015),.03,.10,LEAD,T,bev=.004)
# ---------- 窗 ----------
def window(k,o,hw,sill=True,shutter=False,lit=1.,bars=(1,2),fw=.055):
    T=TF[k];x0,y0,x1,y1=o.bounds;w=x1-x0;h=y1-y0;z=hw-.20;cx=(x0+x1)/2
    prism((B,'漆'),o.buffer(.0).difference(o.buffer(-fw,join_style=2)),z-.04,z+.045,WHITE,T,.007)
    nx,ny=bars
    for i in range(1,nx+1):box((B,'漆'),(.045 if nx==1 else .03,h-.04,.05),(x0+w*i/(nx+1),(y0+y1)/2-.01,z+.01),WHITE,T,.005)
    for j in range(1,ny+1):box((B,'漆'),(w-.04,.030,.036),(cx,y0+h*j/(ny+1)*.97,z+.012),WHITE,T,.005)
    glass(o.buffer(-.02),z,T,'玻璃' if lit else '玻璃暗')
    if sill:box((B,'石'),(w+.30,.10,.34),(cx,y0-.05,hw-.02),vary(STONE2,.02),T,.014)
def stone_surround(k,o,hw,rise,wd=.17,n=7):
    x0,y0,x1,y1=o.bounds;arch_stones((B,'石'),x1-x0,y0,y1-rise,rise,wd,hw-.17,hw+.05,STONE2,TF[k],n=n,bev=.012,jambh=.38,u=(x0+x1)/2)
for k in range(4):
    for o in OPN[k]:
        if o is DOOR or any(o is d for d in DW):continue
        r=.20 if k==3 else .22;stone_surround(k,o,S1,r);window(k,o,S1,bars=(1,2) if k!=3 else (1,1))
def dwin(k):
    """二楼的双窗：中间一根石柱托着两个石拱，拱脚接在同一块石头上；绿窗板挂在窗口边，打开贴着石框，关上刚好盖住一个拱窗"""
    T=TF[k];sp=7.35-.26;K=(B,'石');el=lambda cx,rx_,ry_:Polygon([(cx+rx_*math.cos(a),sp+ry_*math.sin(a)) for a in np.linspace(0,2*np.pi,97)[:-1]])
    for o in DW:window(k,o,S1,sill=False,bars=(1,3))
    for s in(-1,1):
        cx=s*.56;n=7;q=np.linspace(0,np.pi,n+1)
        for i in range(n):
            if i==(0 if s<0 else n-1):continue
            a=np.linspace(q[i],q[i+1],5);R=.05 if i==n//2 else 0.
            I_=[(cx+.393*math.cos(x),sp+.253*math.sin(x)) for x in a];O=[(cx+.56*math.cos(x),sp+.43*math.sin(x)) for x in a];O=[(b[0]+(b[0]-c[0])*R/.177,b[1]+(b[1]-c[1])*R/.177) for c,b in zip(I_,O)]
            prism(K,Polygon(I_+O[::-1]).buffer(-.003,join_style=2),S1-.17,S1+(.07 if R else .05),vary(STONE2,.02),T,.010,grid=.12)
        for j in range(4):
            a,b=sorted((s*.953,s*1.12));h=(sp-5.35)/4;prism(K,sbox(a,5.35+j*h+.003,b,5.35+(j+1)*h-.003),S1-.17,S1+.05,vary(STONE2,.02),T,.012,grid=.12)
    # 两个拱共用的接石：一整块，底下坐在柱头上，左右两条缝就是拱石的缝
    q=np.linspace(0,np.pi/7,7);half=[(-.56+.393*math.cos(x),sp+.253*math.sin(x)) for x in q]+[(-.56+.56*math.cos(x),sp+.43*math.sin(x)) for x in q[::-1]][:1];l_,t_=half[-2],half[-1]
    jo=[half[0]]+half[1:-1]+[t_];jo=jo+[(-x,y) for x,y in jo[::-1]];prism(K,Polygon(jo).buffer(-.003,join_style=2),S1-.17,S1+.05,STONE2,T,.010,grid=.1)
    # 石柱：柱础、柱身、柱头
    prism(K,sbox(-.145,5.46,.145,sp-.10),S1-.24,S1+.02,STONE2,T,.03,grid=.1)
    box(K,(.326,.11,.33),(0,5.405,S1-.10),vary(STONE2,.02),T,.016)
    box(K,(.326,.10,.33),(0,sp-.05,S1-.10),vary(STONE2,.02),T,.018)
    box(K,(2.50,.13,.40),(0,5.285,S1+.02),STONE2,T,.016)
    N=(B,'漆');I=(B,'铁')
    for s in(-1,1):
        cx=s*(.968+.40);L_=arch(.80,5.366,sp,.252,16,cx);IN_=L_.buffer(-.085,join_style=2);P1=IN_.intersection(sbox(-9,0,9,6.22));P2=IN_.intersection(sbox(-9,6.31,9,99));z=S1+.088
        prism(N,L_.difference(P1).difference(P2),z-.022,z+.022,GREEN,T,.006,grid=.16)
        prism(N,IN_.buffer(.01),z-.020,z-.010,GREEND*.78,T,.0)
        for P in(P1,P2):
            _,y0,_,y1=P.bounds;y=y0+.035
            while y<y1-.02:
                l=P.intersection(shapely.LineString([(cx-1,y+.012),(cx+1,y+.012)])).length
                if l>.12:box(N,(l+.01,.012,.058),(0,0,0),vary(GREEN*.94,.01,.003),T@mv(cx,y,z+.004)@rx(.75),.003)
                y+=.058
        for y in(5.68,6.265,6.86):
            if y!=6.265:box(I,(.076,.085,.008),(s*(.968+.042),y,z+.026),IRON,T,.003);tube(I,[(s*.962,y-.05,z+.012),(s*.962,y+.05,z+.012)],.013,IRON,T)
        tube(I,[(s*1.70,5.345,S1),(s*1.70,5.345,z+.035),(s*1.70,5.40,z+.035)],.009,IRON,T)   # 风钩，把打开的窗板扣住
for k in(0,1,2):dwin(k)
# ---------- 钟面 ----------
def dial(k):
    T=TF[k]@mv(0,CY,S2)
    # 石头圈，十二块，四个正方向的大一点
    n=24
    for i in range(n):
        a0,a1=2*np.pi*(i-.5)/n,2*np.pi*(i+.5)/n;q=np.linspace(a0,a1,5);ky=i%6==0;Ro=CR+(.50 if ky else .40);Ri=CR+.10
        P=Polygon([(Ri*math.cos(x),Ri*math.sin(x)) for x in q]+[(Ro*math.cos(x),Ro*math.sin(x)) for x in q[::-1]]).buffer(-.004,join_style=2)
        prism((B,'石'),P,-.12,.13 if ky else .09,vary(STONE2,.022),T,.016)
    R=lambda a,b,q=36:Point(0,0).buffer(b,quad_segs=q//4+6).difference(Point(0,0).buffer(a,quad_segs=q//4+6))
    lathe((B,'铜'),[(CR-.03,-.10),(CR-.03,.0),(CR-.0,.045),(CR+.05,.075),(CR+.10,.085),(CR+.125,.06),(CR+.125,-.10)][::-1],BRONZE,T@rx(math.pi/2),64)
    # 面：乳白玻璃，十二格加中间一格；东面有一格是后来换的
    z=-.06
    for i in range(12):
        q=np.linspace(2*np.pi*(i-.5)/12,2*np.pi*(i+.5)/12,7);P=Polygon([(.56*math.cos(x),.56*math.sin(x)) for x in q]+[(CR*math.cos(x),CR*math.sin(x)) for x in q[::-1]]);t=grid2(P,.25);c=(1,1,1) if not(k==1 and i==10) else (1.,.985,.90);add((B,'钟面'),np.c_[t,np.full(len(t),z)],(0,0,1),np.minimum(hexc('#f8f1de')*np.array(c)*(.97 if c[2]<1 else 1),1),t,T)
    t=grid2(Point(0,0).buffer(.56,quad_segs=16),.2);add((B,'钟面'),np.c_[t,np.full(len(t),z)],(0,0,1),hexc('#f8f1de'),t,T)
    t=grid2(Point(0,0).buffer(CR,quad_segs=16),.3);add((B,'钟面'),np.c_[t,np.full(len(t),z-.03)],(0,0,-1),hexc('#f3ead2'),t,T)   # 从机房里看到的背面
    def flat(P,z1,c,key='漆'):prism((B,key),P,z-.01,z1,c,T,.004)
    flat(R(1.44,1.49),z+.018,NAVY);flat(R(1.255,1.275),z+.014,NAVY);flat(R(.545,.575),z+.016,BRONZE,'铜')
    for i in range(60):
        a=2*np.pi*i/60;d=np.array((math.sin(a),math.cos(a)));p=np.array((d[1],-d[0]))
        bar=lambda r0,r1,w,o=0:Polygon([d*r0-p*w/2+p*o,d*r0+p*w/2+p*o,d*r1+p*w/2+p*o,d*r1-p*w/2+p*o])
        if i%5:flat(bar(1.275,1.44,.016),z+.014,NAVY)
        elif i%15:flat(Polygon([d*.84-p*.030,d*.84+p*.030,d*1.20+p*.055,d*1.20-p*.055]),z+.026,NAVY);flat(bar(1.275,1.44,.045),z+.018,NAVY)
        else:
            for o in(-.065,.065):flat(bar(.78,1.20,.062,o),z+.026,NAVY)
            flat(bar(1.265,1.45,.075),z+.02,BRONZE,'铜')
for k in range(4):dial(k)
# 指针：自己一件，原点在轴心，指着 12 点，往外是 +Z
def hand(N,L,w,tail):
    P=Polygon([(-w*.34,0),(-w*.5,L*.55),(-w*1.25,L*.68),(0,L),(w*1.25,L*.68),(w*.5,L*.55),(w*.34,0)]);P=unary_union([P,Point(0,0).buffer(w*1.15),Polygon([(-w*.34,0),(w*.34,0),(w*.55,-tail),(-w*.55,-tail)]),Point(0,-tail).buffer(w*.95)]);prism((N,'铁'),P,-.012,.012,hexc('#27404a'),I4,.006,back=True)
hand('时针',.86,.10,.24);hand('分针',1.30,.075,.34)
lathe(('分针','铜'),[(.0,-.10),(.045,-.10),(.045,.012),(.075,.014),(.075,.03),(.05,.05),(0,.058)],BRONZE,rx(math.pi/2),20)
# ---------- 钟声开口 ----------
for k in range(4):
    T=TF[k];arch_stones((B,'石'),2.5,13.62,15.05,1.05,.27,S3-WT-.02,S3+.08,STONE2,T,n=11,bev=.018,jambh=.46,back=True)
    box((B,'石'),(3.2,.14,.72),(0,13.55,S3-.16),STONE2,T,.016)
    for s,o in zip((-1,1),BS):
        arch_stones((B,'石'),.86,13.72,15.05,.43,.15,S3-.14,S3+.05,STONE2,T,n=7,bev=.012,jambh=.34,u=s*2.62);box((B,'石'),(1.2,.10,.32),(s*2.62,13.67,S3-.02),STONE2,T,.014)
        prism((B,'漆'),o.difference(o.buffer(-.05)),S3-.24,S3-.13,GREEND,T,.006,back=True)
        for y in np.arange(13.80,15.42,.118):
            hw=.40 if y<15.02 else max(.05,math.sqrt(max(0,.43**2-(y+.03-15.05)**2))-.03);box((B,'漆'),(2*hw,.016,.17),(0,0,0),vary(GREEN,.02,.004),T@mv(s*2.62,y,S3-.20)@rx(.60),.004)
        prism((B,'暗'),o,S3-.40,S3-.36,DARK*.6,T)
    # 木栏杆，高 1 米，在洞里
    z=S3-.36
    for y,h,w in((13.72,.07,.09),(14.60,.075,.11)):box((B,'木'),(2.48,h,w),(0,y,z),WOOD,T,.012)
    for u in np.linspace(-1.1,1.1,11):box((B,'木'),(.045,.84,.045),(u,14.16,z),WOODL,T,.008)
# ---------- 屋顶 ----------
EO=.62;RE=S3+EO;Y0=HE-.10
# 檐下：托木、檐板
band((B,'石'),S3,[(0,HE-.52),(.05,HE-.52),(.09,HE-.44),(.10,HE-.30),(0,HE-.30)],STONE2)
for k in range(4):
    T=TF[k]
    for u in np.linspace(-4.55,4.55,10):
        prism((B,'木'),Polygon([(-.05,0),(EO-.08,0),(EO-.08,-.07),(EO-.22,-.15),(.16,-.19),(.03,-.36),(-.05,-.36)]),-.07,.07,vary(WOOD,.03),T@mv(u,HE-.03,S3)@ry(-math.pi/2),.012,back=True)
    h=RE;t=grid2(Polygon([(-h,h),(h,h),(S3-.1,S3-.1),(-S3+.1,S3-.1)]),.5);add((B,'木'),np.c_[t[:,0],np.full(len(t),HE-.015),t[:,1]],(0,-1,0),WOODL,t,T)
    beam((B,'木'),(-RE,HE+.02,RE-.03),(RE,HE+.02,RE-.03),.06,.17,WOOD,T,bev=.012)
    beam((B,'金属'),(-RE-.07,HE+.10,RE+.05),(RE+.07,HE+.10,RE+.05),.13,.07,hexc('#8e7a4c'),T,bev=.03)   # 檐沟
AP=24.55
PR=[(RE+.06,HE+.10),(S3+.16,HE+.52),(4.12,HE+1.18),(.13,AP)]   # 屋面：檐口翘一点，上面陡
for k in range(4):
    for (r0,h0),(r1,h1) in zip(PR[:-1],PR[1:]):tiles((B,'瓦'),(-r0,h0,r0),(r0,h0,r0),(r1,h1,r1),(-r1,h1,r1),.285,.25,TF[k])
    # 瓦下面垫一层，不漏光
    for (r0,h0),(r1,h1) in zip(PR[:-1],PR[1:]):
        nv=np.array((0,r0-r1,h1-h0));quad((B,'瓦'),(-r0,h0-.02,r0),(r0,h0-.02,r0),(r1,h1-.02,r1),(-r1,h1-.02,r1),nv,GOLDD*.72,TF[k])
    for (r0,h0),(r1,h1) in zip(PR[:-1],PR[1:]):ridge((B,'瓦'),(r0,h0+.03,r0),(r1,h1+.03,r1),.085 if r1>.5 else .075,TF[k])
# 四个小气窗
sl=(AP-PR[2][1])/(PR[2][0]-.13)
def rz_at(y):return PR[2][0]-(y-PR[2][1])/sl
for k in range(4):
    T=TF[k];y0=19.45;zf=rz_at(y0)+.10;w=.46;yt=y0+.80;rt=yt+.50;zb=rz_at(rt)-.05;o=arch(.56,y0+.12,y0+.55,.28,10)
    prism((B,'漆'),Polygon([(-w,y0-.05),(w,y0-.05),(w,yt),(0,rt-.02),(-w,yt)]).difference(o),zf-.08,zf,WHITE,T,.008)
    for s in(-1,1):
        zz=rz_at(yt)-.05;P=[(s*w,y0-.05,zf),(s*w,yt,zf),(s*w,yt,zz)];add((B,'漆'),[P[0],P[1],P[2],P[0],P[2],(s*w,y0-.05,rz_at(y0-.05)-.1)],(s,0,0),WHITE,None,T)
        a,b,c,d=(s*(w+.15),yt-.13,zf+.14),(s*(w+.15),yt-.13,zb),(0,rt+.03,zb),(0,rt+.03,zf+.14)
        tiles((B,'瓦'),*((a,b,c,d) if s>0 else (b,a,d,c)),.22,.2,T);prism((B,'木'),Polygon([(0,rt+.02),(s*(w+.15),yt-.14),(s*(w+.15),yt-.175),(0,rt-.02)]),zb,zf+.12,WOODL,T,.0,back=True);beam((B,'木'),(0,rt-.03,zf+.11),(s*(w+.15),yt-.19,zf+.11),.05,.09,WOOD,T,bev=.008)
    ridge((B,'瓦'),(0,rt+.05,zf+.16),(0,rt+.05,zb),.05,T)
    for y in np.arange(y0+.17,y0+.80,.085):
        hw=.26 if y<y0+.55 else max(.05,math.sqrt(max(0,.28**2-(y-y0-.55)**2))-.02);box((B,'漆'),(2*hw,.012,.11),(0,0,0),GREEN,T@mv(0,y,zf-.07)@rx(.6),.003)
    prism((B,'暗'),o,zf-.20,zf-.16,DARK*.6,T);box((B,'石'),(.80,.06,.14),(0,y0+.09,zf+.03),WHITE,T,.01)
# 顶上的铜件和燕子风向标
lathe((B,'铜'),[(.27,AP-.22),(.25,AP-.02),(.17,AP+.10),(.09,AP+.20),(.075,AP+.34),(.12,AP+.38),(.20,AP+.50),(.215,AP+.60),(.19,AP+.71),(.10,AP+.81),(.045,AP+.86),(.035,AP+1.0),(.028,AP+1.75),(.0,AP+1.76)],BRONZE,I4,24)
V='风向标'
SW=Polygon([(-.62,.10),(-.30,.055),(-.60,-.05),(-.20,-.03),(.02,-.07),(.20,-.05),(.33,.02),(.40,.045),(.33,.075),(.24,.10),(.10,.085),(-.02,.16),(-.22,.34),(-.34,.40),(-.22,.20),(-.14,.07)])
prism((V,'铜'),SW.buffer(0),-.014,.014,BRONZE,mv(0,.14,0),.005,back=True);tube((V,'铜'),[(-.62,0,0),(.62,0,0)],.013,BRONZE);prism((V,'铜'),Polygon([(.58,-.07),(.80,0),(.58,.07)]),-.01,.01,BRONZE,I4,.004,back=True);lathe((V,'铜'),[(0,-.06),(.035,-.05),(.045,0),(.035,.05),(0,.06)],BRONZE,I4,12);tube((V,'铜'),[(0,0,0),(0,.16,0)],.012,BRONZE)
VANEY=AP+1.52
for a in range(4):tube((B,'铜'),[(0,AP+1.18,0),(.34*math.cos(a*np.pi/2),AP+1.18,.34*math.sin(a*np.pi/2))],.011,BRONZE);lathe((B,'铜'),[(0,-.03),(.03,0),(0,.03)],BRONZE,mv(.35*math.cos(a*np.pi/2),AP+1.18,.35*math.sin(a*np.pi/2)),8)
# 燕子窝：北面和东面挑檐下
for k,us in((0,(-2.9,2.07)),(1,(-.42,3.74))):
    for u in us:
        for j in range(5):
            r=.135-.0*j;y=H3-.42-.03*j
        t=np.linspace(0,np.pi,9)
        for j in range(6):
            a0,a1=j/6,(j+1)/6;f=lambda a:(.15*math.cos(a*1.45),-.16*math.sin(a*1.45));(r0,y0),(r1,y1)=f(a0),f(a1);c=vary(hexc('#a88d6c'),.05)
            A=np.c_[u+r0*np.cos(t),np.full(9,H3-.36+y0),S2+r0*np.sin(t)];Q=np.c_[u+r1*np.cos(t),np.full(9,H3-.36+y1),S2+r1*np.sin(t)];M=np.array((u,H3-.36,S2));tr=np.stack([A[:-1],A[1:],Q[1:],A[:-1],Q[1:],Q[:-1]],1).reshape(-1,3);add((B,'灰泥'),tr,tr-M,c,None,TF[k])
exec(open('/tmp/k/inside.py').read()) if len(sys.argv)<2 or sys.argv[1]!='noin' else None
