# 里面：地板、楼梯、机芯、传动杆、重锤、大钟
IN='里面'
fl=[(0.,S1-WT,'砖'),(H1,S1-WT,'木'),(H2,S2-WT,'木'),(H3,S3-WT,'木')]
# 楼梯在西边（x 是负的）：先沿里面那一道往南上，转角，再沿墙往北上
RUN=.28;X0,X1=-ST1,-ST0;XM=(X0+X1)/2;Z0=-1.55
for i,(y,hw,m) in enumerate(fl):
    P=sbox(-hw,-hw,hw,hw)
    if i==2:P=P.difference(sbox(-.17,.40,.17,.56))      # 钟摆穿过地板的长缝
    if i:P=P.difference(sbox(X0-.0,Z0,X1+.04,Z0+.28*12+1.12))
    t=grid2(P,.33);add((IN,'地砖' if m=='砖' else '木'),np.c_[t[:,0],np.full(len(t),y+.0),t[:,1]],(0,1,0),hexc('#c98f72') if m=='砖' else FLOORW,t)
    if i:
        lo=fl[i-1][1];PU=sbox(-lo,-lo,lo,lo).difference(sbox(X0-.0,Z0,X1+.04,Z0+.28*12+1.12));PU=PU.difference(sbox(-.17,.40,.17,.56)) if i==2 else PU;t=grid2(PU,.3)
        add((IN,'灰泥里'),np.c_[t[:,0],np.full(len(t),y-.22),t[:,1]],(0,-1,0),hexc('#f3ead4'),t)
        holes=[sbox(X0,Z0,X1+.04,Z0+.28*12+1.12)]+([sbox(-.17,.40,.17,.56)] if i==2 else [])
        for Ho in holes:      # 洞的四边都封好，靠墙那一边也要
            c=Ho.centroid;q_=np.array(Ho.exterior.coords)
            for a,b in zip(q_[:-1],q_[1:]):
                n=np.array((c.x-(a+b)[0]/2,0,c.y-(a+b)[1]/2));quad((IN,'木'),(a[0],y-.22,a[1]),(b[0],y-.22,b[1]),(b[0],y,b[1]),(a[0],y,a[1]),n,WOOD)
def flight(y0,rise,n):
    h=rise/n;m=n//2
    # 第一段 m 级往南，转角平台，第二段 n-m 级往北
    for j in range(m):
        z=Z0+RUN*j;box((IN,'木'),(1.05,.045,RUN+.03),((X1+XM)/2+.02,y0+h*(j+1)-.022,z+RUN/2),FLOORW,bev=.008);box((IN,'木'),(1.03,h,.02),((X1+XM)/2+.02,y0+h*(j+.5)-.02,z+.02),WOODL*.9,bev=.003)
    zl=Z0+RUN*m;yl=y0+h*(m+1) if False else y0+h*m
    box((IN,'木'),(X1-X0,.06,1.10),((X0+X1)/2,yl-.03+.0,zl+.55),FLOORW,bev=.008)
    for j in range(n-m):
        z=zl-RUN*j;box((IN,'木'),(1.05,.045,RUN+.03),((X0+XM)/2-.02,yl+h*(j+1)-.022,z-RUN/2),FLOORW,bev=.008);box((IN,'木'),(1.03,h,.02),((X0+XM)/2-.02,yl+h*(j+.5)-.02,z-.02),WOODL*.9,bev=.003)
    for x,a,b,up in((X1+.02,(y0,Z0),(yl,zl),1),(XM+.04,(y0,Z0),(yl,zl),1),(XM-.04,(yl,zl),(y0+rise,zl-RUN*(n-m)),1)):
        beam((IN,'木'),(x,a[0]-.02,a[1]),(x,b[0]-.02,b[1]),.05,.26,WOOD,bev=.008)
        if x!=XM+.04:
            beam((IN,'木'),(x,a[0]+.95,a[1]),(x,b[0]+.95,b[1]),.06,.055,WOOD,bev=.012);k=m if x>XM else n-m
            for j in range(k):f=(j+.5)/k;box((IN,'木'),(.03,.86,.03),(x,a[0]+(b[0]-a[0])*f+.50,a[1]+(b[1]-a[1])*f),WOODL,bev=.006)
    for x_,y_,z_ in((X1+.02,y0,Z0-.02),(XM-.04,yl,zl+.02)):box((IN,'木'),(.085,1.10,.085),(x_,y_+.55,z_),WOOD,bev=.012)   # 扶手起头的柱子
    return zl
for y0,r,n in((0.,H1,24),(H1,H2-H1,24),(H2,H3-H2,25)):flight(y0,r,n)
# 每层楼梯口的栏杆
for y in(H1,H2,H3):
    a,b=Z0+1.0,Z0+.28*12+1.14
    def rail(p,q,y):
        p,q=np.array(p),np.array(q);beam((IN,'木'),(p[0],y+1.,p[1]),(q[0],y+1.,q[1]),.07,.06,WOOD,bev=.012);L=np.linalg.norm(q-p);n=max(2,round(L/.14))
        for j in range(n+1):w=p+(q-p)*j/n;s=.075 if j in(0,n) else .032;box((IN,'木'),(s,1.02 if s>.05 else .96,s),(w[0],y+.5,w[1]),WOOD if s>.05 else WOODL,bev=.008)
    rail((X1+.09,Z0+(.05 if y==H3 else 1.25)),(X1+.09,b),y);rail((X1+.09,b),(X0-.06,b),y);rail((X0-.06,b),(X0-.06,Z0+.05),y)
# 转角平台和上半段靠墙一边的扶手
for y0,r,n in((0.,H1,24),(H1,H2-H1,24),(H2,H3-H2,25)):
    h=r/n;m=n//2;yl=y0+h*m;zl=Z0+RUN*m;k=n-m
    for p,q in(((X1+.02,zl),(X1+.02,zl+1.07)),((X1+.02,zl+1.07),(X0+.02,zl+1.07)),((X0+.02,zl+1.07),(X0+.02,zl))):rail(p,q,yl)
    x=X0+.02;beam((IN,'木'),(x,yl-.02,zl),(x,y0+r-.02,zl-RUN*k),.05,.26,WOOD,bev=.008);beam((IN,'木'),(x,yl+.95,zl),(x,y0+r+.95,zl-RUN*k),.06,.055,WOOD,bev=.012)
    for j in range(k):f=(j+.5)/k;box((IN,'木'),(.03,.86,.03),(x,yl+(y0+r-yl)*f+.50,zl-RUN*k*f),WOODL,bev=.006)
# 楼梯下面和旁边的隔墙：一楼
# 机芯：三楼中间
ME='机芯';cy=H2
for x in(-.85,.85):
    for z in(-.38,.38):box((ME,'铁'),(.09,1.25,.09),(x,cy+.72,z),hexc('#4b705c'),bev=.01)
    box((ME,'铁'),(.11,.10,.90),(x,cy+.14,0),hexc('#4b705c'),bev=.012);box((ME,'铁'),(.11,.10,.90),(x,cy+1.35,0),hexc('#4b705c'),bev=.012)
for z in(-.38,.38):
    for y in(.14,1.35):box((ME,'铁'),(1.75,.08,.07),(0,cy+y,z),hexc('#4b705c'),bev=.01)
box((ME,'木'),(2.1,.14,1.2),(0,cy+.07,0),WOOD,bev=.014)
def gear(x,y,z,r,n,w=.05,c=BRONZE,ax=0):
    a=np.linspace(0,2*np.pi,n*4+1)[:-1];R=np.where((np.arange(n*4)%4)<2,r,r*.91);P=Polygon(np.c_[R*np.cos(a),R*np.sin(a)]);P=P.difference(Point(0,0).buffer(r*.78));
    for i in range(6):q=i*np.pi/3;d=np.array((math.cos(q),math.sin(q)));p=np.array((-d[1],d[0]))*r*.06;P=P.union(Polygon([-p,d*r*.82-p,d*r*.82+p,p]))
    P=P.union(Point(0,0).buffer(r*.2));prism((ME,'铜'),P.buffer(0),-w/2,w/2,c,mv(x,y,z)@(ry(math.pi/2) if ax else I4),.006,back=True)
for x,y,z,r,n in((-.35,.62,-.22,.42,40),(.30,.58,-.22,.24,24),(.30,.95,-.22,.34,32),(-.28,1.08,-.12,.20,20),(.0,.80,.10,.30,30),(.50,.72,.18,.36,36),(-.45,.70,.20,.34,34)):gear(x,cy+y,z,r,n)
for x,y in((-.35,.62),(.30,.58),(.30,.95),(0,.80),(.50,.72),(-.45,.70)):tube((ME,'铁'),[(x,cy+y,-.40),(x,cy+y,.40)],.022,hexc('#8b9492'))
for x in(-.45,.42):lathe((ME,'木'),[(0,-.30),(.15,-.30),(.15,.30),(0,.30)],WOODL,mv(x,cy+.42,0)@rx(math.pi/2),18)
# 摆
PD='摆';PENDY=cy+1.25
tube((PD,'铁'),[(0,0,0),(0,-2.80,0)],.012,hexc('#8b9492'));lathe((PD,'铜'),[(0,-.03),(.17,-.02),(.20,0),(.17,.02),(0,.03)],BRONZE,mv(0,-2.85,0)@rx(math.pi/2),24)
# 传动：竖轴上到钟面中心，一个四向伞齿轮箱，四根横杆到四个钟面
tube((ME,'铁'),[(0,cy+1.35,0),(0,CY-.14,0)],.024,hexc('#8b9492'));box((ME,'铜'),(.30,.28,.30),(0,CY,0),BRONZE,bev=.02)
for k in range(4):tube((ME,'铁'),[(0,CY,.15),(0,CY,S2-.08)],.020,hexc('#8b9492'),TF[k]);gear_=None
for x,z in((-1.,0),(1.,0)):tube((ME,'铁'),[(x*.9,cy+1.35,0),(x*.15,CY-.12,0)],.018,hexc('#4b705c'))
# 重锤：三个，钢绳穿过三楼地板，落到二楼；木护栏
for x,y in((-.45,5.9),(.42,5.1)):
    tube((ME,'铁'),[(x,cy+.42,0),(x,y+.95,0)],.009,DARK);lathe((ME,'铁'),[(0,0),(.17,.01),(.18,.04),(.18,.74),(.15,.80),(.03,.84),(.03,.95),(0,.95)],hexc('#5c6664'),mv(x,y,0),20)
for p,q in(((-1.,-.55),(1.,-.55)),((1.,-.55),(1.,.75)),((1.,.75),(-1.,.75)),((-1.,.75),(-1.,-.55))):
    p,q=np.array(p),np.array(q);beam((IN,'木'),(p[0],H1+.95,p[1]),(q[0],H1+.95,q[1]),.07,.06,WOOD,bev=.01);n=round(np.linalg.norm(q-p)/.16)
    for j in range(n):w=p+(q-p)*j/n;box((IN,'木'),(.07 if j==0 else .03,.95,.07 if j==0 else .03),(w[0],H1+.475,w[1]),WOODL,bev=.008)
# 大钟：直径 1.7
BL='大钟';by=14.98;sc=1.9/2
pr=[(.0,.0)]
bell=[(1.0,.0),(.985,.06),(.90,.16),(.80,.34),(.70,.62),(.62,.92),(.57,1.16),(.52,1.28),(.40,1.38),(.20,1.43),(.0,1.44)]
lathe((BL,'铜'),[(r*sc,h*sc) for r,h in bell],BELL,I4,48);lathe((BL,'铜'),[(r*sc*.90,h*sc*.95-.0) for r,h in bell[::-1]],BELL*.7,I4,32)
add((BL,'铜'),[x for a,b in zip(np.linspace(0,2*np.pi,49)[:-1],np.linspace(0,2*np.pi,49)[1:]) for x in((sc*math.cos(a),0,sc*math.sin(a)),(sc*math.cos(b),0,sc*math.sin(b)),(.9*sc*math.cos(b),0,.9*sc*math.sin(b)),(sc*math.cos(a),0,sc*math.sin(a)),(.9*sc*math.cos(b),0,.9*sc*math.sin(b)),(.9*sc*math.cos(a),0,.9*sc*math.sin(a)))],(0,-1,0),BELL)
for y,r in((.14,.915),(.19,.89),(1.02,.605),(1.08,.595)):tube((BL,'铜'),[(r*sc*math.cos(a)*1.005,y*sc,r*sc*math.sin(a)*1.005) for a in np.linspace(0,2*np.pi,41)[:-1]],.014,BELL,n=6,closed=True)
tube((BL,'铁'),[(0,1.0,0),(0,-.02,0)],.03,IRON);lathe((BL,'铁'),[(0,-.14),(.09,-.11),(.12,0),(.07,.10),(0,.12)],IRON,I4,14)
BELLY=by
# 钟架
box((IN,'木'),(.30,.34,3.9),(0,by+1.44*sc+.24,0),WOOD,bev=.02)
for z in(-1.45,1.45):
    box((IN,'木'),(.26,.26,2.8),(0,0,0),WOOD,mv(0,by+1.44*sc+.0+.24,z)@ry(math.pi/2)@mv(0,0,0),.02) if False else None
    for x in(-1.35,1.35):beam((IN,'木'),(x,H3,z),(x*.80,by+1.44*sc+.16,z),.22,.22,WOOD,bev=.02)
    beam((IN,'木'),(-1.25,by+1.44*sc+.14,z),(1.25,by+1.44*sc+.14,z),.22,.24,WOOD,bev=.016);box((IN,'木'),(3.1,.2,.28),(0,H3+.10,z),WOOD,bev=.016)
for z in(-.22,.22):box((BL,'铁'),(.34,.05,.07),(0,1.44*sc+.03,z),IRON,bev=.008);tube((BL,'铁'),[(0,1.38*sc,z),(0,1.44*sc+.4,z)],.022,IRON)
# 屋架
for s in(-1,1):
    for t in(-1,1):beam((IN,'木'),(s*4.3,HE+.05,t*4.3),(s*.12,AP-.45,t*.12),.20,.22,WOOD,bev=.016)
for y in(HE+.0,):
    for k in range(4):beam((IN,'木'),(-4.4,y,4.3),(4.4,y,4.3),.22,.24,WOOD,TF[k],bev=.016)
t=grid2(sbox(-4.3,-4.3,4.3,4.3),.6);add((IN,'木'),np.c_[t[:,0],np.full(len(t),HE-.02),t[:,1]],(0,-1,0),hexc('#c6a176'),t)
