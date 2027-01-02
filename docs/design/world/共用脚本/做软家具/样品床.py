# OLD=旧款的家具夹 python3 样品床.py 出的夹 [名字…]   先给用户看的几款床。只印：名字、面数、大小、床面高
import sys,os;from 软床 import *
ARG=sys.argv[1:];OUT=ARG[0];OLD=os.environ.get('OLD','.').rstrip('/')+'/'
T=lambda *a,**k:tex(cloth(*a,**k),OUT);W=lambda c:tex(wood(c),OUT)
C=lambda *a,s=.4,**k:(T(*a,**k),s,None);WD=lambda c,s=.3:(W(c),s,None);PL=lambda c:(None,1,c)
CL=dict(stiff=.6,mass=3,frames=80)
dk=lambda h,f:'#%02x%02x%02x'%tuple(int(max(0,min(255,q*255*f+.5))) for q in rgb(h))
def both(f): return [f(s) for s in(-1,1)]
def city():
    "星川：大城市的床。包布的靠头板分成一条一条软垫，细木框和外倒的脚；深蓝的被子上一点一点像星河，被头翻出来是白的"
    L=[]
    for x in(-.50,0,.50): L+=[p.at((x,.985,.58),rot('x',90)) for p in cushion(.492,.61,.085,'头','头边',crown=.022,r=.07,bulge=.004,rings=(1,.95,.82,.55,.25,0),n=4,e=2,wr=0,bottom=False,pr=.004)]
    L+=[box(-.73,.73,.985,1.02,.20,.885,'木',.012)]
    L+=both(lambda s:box(s*.70-.02*s-.018,s*.70-.02*s+.018,-.99,.97,.215,.325,'木',.014))+[box(-.70,.70,-1.0,-.962,.215,.325,'木',.014)]
    L+=[box(-.66,.66,-.94,.96,.29,.335,'木',.006)]
    for x in(-1,1): L.append(leg((x*.63,-.90,.24),(x*.69,-.965,0),.030,.016,'木',8));L.append(leg((x*.63,.86,.24),(x*.69,.90,0),.030,.016,'木',8))
    L+=[p.at((0,.012,.335)) for p in cushion(1.35,1.86,.155,'褥','褥边',crown=.012,r=.10,bulge=.010,rings=(1,.97,.85,.45,0),n=4,e=4,wr=0)]
    H=[block(1.35,1.86,.30,.505,.10,c=(0,.012)),block(1.44,2.0,.20,.325,.02)]
    R,P=drape(1.86,1.66,42,38,-.34,.56,H,seed=2,**CL);R=inside(smooth(R),.705,-.985);Q=quilt(R,P,'被',.030,lambda x,y:.010*np.abs(np.sin(pi*(x+.93)/.31)*np.sin(pi*(y+.83)/.332))**.5);L.append(Q)
    R2,P2=drape(1.84,.34,44,9,.335,.60,H+[hardof(R+nrm(R)*.036)],seed=5,**CL);R2=above(inside(smooth(R2),.735),Q);L.append(quilt(R2,P2,'被里',.016,under=.02))
    R3,P3=drape(1.78,.46,42,15,-.60,.62,H+[hardof(R+nrm(R)*.040)],seed=8,skew=3,**CL);R3=above(inside(smooth(R3,2),.735),Q);L.append(quilt(R3,P3,'毯',.014,under=.02))
    L+=both(lambda s:[p.at((s*.335,.715,.505),rot('x',14),rot('z',s*3)) for p in lump(.60,.40,.155,'枕' if s<0 else '枕二','枕边',seed=3+s,dent=.018)])
    L+=[p.at((.02,.56,.655),rot('x',-38),rot('z',0)) for p in pillow(.40,.30,.15,'小枕','被',seed=9)]
    return L,{'头':C('#d9cbb2','人字'),'头边':PL('#c3b292'),'木':WD('#b78d60',.6),'褥':C('#f1ece1'),'褥边':PL('#c9c3b6'),'被':(tex(starry('#456a87','#eef0dc'),OUT),.62,None),'被里':C('#eef0ec','细条','#9db4c4',s=.5),'毯':C('#d9a441','人字',s=.3),'枕':C('#f4f1ea'),'枕二':C('#e9dfcb'),'枕边':PL('#a9bccb'),'小枕':C('#d9a441','平')},.505
def maple():
    "枫林城：织布街的床。低低的木台子，靠头的软垫用布带挂在横木上；手织的红毯有一道道花边，搭下来，边上留着流苏"
    L=[box(-.63,.63,-.84,.92,0,.10,'深木',.01),box(-.72,.72,-.935,1.0,.09,.185,'木',.022)]
    L+=both(lambda s:box(s*.69-.03,s*.69+.03,.945,.995,.17,.50,'木',.014))+[box(-.75,.75,.940,1.0,.475,.54,'木',.02)]
    for x in(-1,1):
        L+=[p.at((x*.345,.925,.205),rot('x',90-6)) for p in cushion(.655,.285,.085,'靠','线',crown=.030,r=.06,bulge=.008,n=3,e=3,pr=.004,bottom=False) ] and [p.at((x*.345,.935,.345),rot('x',90-7)) for p in cushion(.655,.285,.075,'靠','线',crown=.030,r=.06,bulge=.008,n=3,e=3,pr=.004)]
        for q in(-.2,.2): L.append(tube([(x*.345+q,.89,.455),(x*.345+q,.925,.545),(x*.345+q,.97,.553),(x*.345+q,1.003,.53),(x*.345+q,1.0,.45)],[.004]*5,'带',False,4).bend(lambda V,c=x*.345+q:np.c_[c+(V[:,0]-c)*5,V[:,1:]]))
    L+=[p.at((0,0,.185)) for p in cushion(1.34,1.80,.125,'褥','褥边',crown=.012,r=.08,bulge=.012,rings=(1,.97,.85,.45,0),n=4,e=4,wr=0)]
    H=[block(1.34,1.80,.15,.325,.09),block(1.44,1.935,.0,.185,.03,c=(0,.0325))]
    R,P=drape(1.80,1.46,42,34,-.30,.38,H,seed=3,skew=1.5,**CL);R=inside(smooth(R),.735,-.978);Q=quilt(R,P,'毯',.017,under=.02);L.append(Q);L+=fringe(R[0]+[0,-.008,.004],'流苏',.045,52,.0052,out=(0,-.06,0))
    R2,P2=drape(1.72,.36,42,10,.245,.42,H+[hardof(R+nrm(R)*.022)],seed=6,**CL);R2=above(inside(smooth(R2),.735),Q);L.append(quilt(R2,P2,'单',.013,under=.02))
    L+=both(lambda s:[p.at((s*.335,.665,.318),rot('x',10),rot('z',-s*4)) for p in lump(.58,.38,.140,'枕','枕边',seed=7+s,dent=.016)])
    return L,{'木':WD('#6a4535'),'深木':WD('#4a3026'),'靠':C('#d9a25a','菱','#8e3f38',s=.45),'线':PL('#8e3f38'),'带':PL('#8e3f38'),'褥':C('#f0e7d4'),'褥边':PL('#c9b48f'),'毯':C('#a24840','织带','#f0e2c4','#3f5a6b',s=.60),'流苏':PL('#f0e2c4'),'单':C('#f0e7d4','细条','#a24840',s=.6),'枕':C('#eadcbc','细条','#c98f6a',s=.5),'枕边':PL('#a24840')},.325
def leaf():
    "小叶镇：小镇的单人床。车圆的床柱、弯弯的床头，中间刻一片叶子；被子印着小叶，床尾搭一条钩针毯"
    tl=[(0,1),(.10,1.2),(.14,.8),(.18,1.05),(.55,.95),(.60,1.25),(.65,.9),(1,.75)];L=[]
    for x in(-1,1):
        L.append(leg((x*.44,.955,.86),(x*.44,.955,0),.027,.024,'木',8,tl));L.append(leg((x*.44,-.955,.53),(x*.44,-.955,0),.027,.024,'木',8,tl))
        L+=[knob((x*.44,y,z),.034,'木',(0,0,1),8,1.0) for y,z in((.955,.855),(-.955,.525))]
        L.append(box(x*.44-.016,x*.44+.016,-.94,.94,.25,.36,'木',.01))
    def arch(z0,z1,rise,hw=.425,n=14): x=np.linspace(-hw,hw,n+1);return np.vstack([np.c_[x,z1+rise*np.cos(x/hw*pi/2)**.9],[(hw,z0),(0,z0),(-hw,z0)]])
    L.append(board(arch(.40,.70,.135),.942,.968,'板',.008,c=(0,.58)));x=np.linspace(-.43,.43,15);L.append(tube(np.c_[x,np.full(15,.955),.705+.14*np.cos(x/.43*pi/2)**.9],.019,'木',False,6))
    L.append(board(arch(.25,.40,.06),-.967,-.943,'板',.008,c=(0,.34)));L.append(tube(np.c_[x,np.full(15,-.955),.405+.065*np.cos(x/.43*pi/2)**.9],.017,'木',False,6))
    a=np.linspace(0,pi,9);lf=np.vstack([np.c_[-np.cos(a)*.105,.042*np.sin(a)**1.2],np.c_[np.cos(a[1:-1])*.105,-.042*np.sin(a[1:-1])**1.2]]);c_,s_=cos(.9),sin(.9);lf=lf@np.array([[c_,s_],[-s_,c_]])*.78
    L.append(board(lf+[0,.742],.930,.946,'叶雕',.006));L.append(tube([(-.052,.929,.676),(0,.927,.742),(.034,.928,.785)],.003,'木',False,4))
    L+=[p.at((0,.025,.34)) for p in cushion(.83,1.80,.165,'褥','褥边',crown=.012,r=.08,bulge=.008,rings=(1,.96,.8,.4,0),n=4,e=4,wr=0)]
    H=[block(.83,1.80,.30,.515,.08,c=(0,.025)),block(.915,1.88,.20,.36,.02),block(.9,.04,.1,.50,.01,c=(0,-.952))]
    R,P=drape(1.40,1.64,34,38,-.26,.57,H,seed=4,**CL);R=inside(smooth(R),.437,-.935);Q=quilt(R,P,'被',.028,lambda x,y:.008*np.abs(np.sin(pi*(x+.7)/.28)*np.sin(pi*(y+.82)/.328))**.5);L.append(Q)
    R2,P2=drape(1.36,.30,34,8,.42,.62,H+[hardof(R+nrm(R)*.034)],seed=5,**CL);R2=above(inside(smooth(R2),.462),Q);L.append(quilt(R2,P2,'被里',.014,under=.02))
    R3,P3=drape(1.34,.52,34,13,-.62,.62,H+[hardof(R+nrm(R)*.036)],seed=12,skew=-4,**CL);R3=above(inside(smooth(R3),.455,-.93),Q);L.append(quilt(R3,P3,'钩',.012,lambda x,y:.005*np.abs(np.sin(pi*x/.13)*np.sin(pi*y/.13))**.5,under=.015))
    L+=[p.at((0,.725,.515),rot('x',12)) for p in lump(.66,.40,.155,'枕','枕边',seed=3,dent=.02)]
    return L,{'木':WD('#d2a46c',.7),'板':WD('#e3c08c',.45),'叶雕':WD('#8fae74'),'褥':C('#f3eee2'),'褥边':PL('#d3c8b2'),'被':C('#6b9a77','叶','#dfe9cf',s=.42),'被里':C('#f3eee2','细条','#9cbf9a',s=.5),'钩':C('#f0dcae','花','#dd8a66',s=.26),'枕':C('#f5f1e6'),'枕边':PL('#8fb38f')},.515
def futon():
    "眠风：铺在草席上的厚被褥。席子四边包布，两层褥子，蓬蓬的盖被留一圈白边，荞麦小枕"
    L=[box(-.74,.74,-1.04,1.04,0,.035,'席',.008)]+both(lambda s:box(s*.725-.022,s*.725+.022,-1.045,1.045,-.0,.040,'席边',.006))
    L+=[p.at((0,-.01,.035)) for p in cushion(1.36,1.98,.055,'褥','褥边',crown=.006,r=.07,bulge=.016,rings=(1,.97,.85,.45,0),n=4,e=4,wr=0)]
    L+=[p.at((.006,-.005,.090)) for p in cushion(1.33,1.95,.050,'褥','褥边',crown=.016,r=.07,bulge=.018,rings=(1,.97,.85,.45,0),n=4,e=4,wr=.003)]
    H=[block(1.35,1.97,.0,.152,.07),block(1.49,2.09,-.2,.038,.01)]
    R,P=drape(1.56,1.50,38,36,-.27,.20,H,seed=3,skew=1,**CL);R=inside(smooth(R),.69,-1.0);Q=quilt(R,P,'被',.050,lambda x,y:.016*np.abs(np.sin(pi*(x+.78)/.39)*np.sin(pi*(y+.75)/.375))**.5,under=.05,edge=('被边',5,4,2));L.append(Q)
    R2,P2=drape(1.50,.26,38,8,.37,.32,H+[hardof(R+nrm(R)*.062)],seed=5,**CL);R2=above(inside(smooth(R2),.72),Q);L.append(quilt(R2,P2,'被边',.018,under=.02))
    L+=both(lambda s:[p.at((s*.335,.755,.150),rot('z',s*4)) for p in lump(.46,.28,.105,'枕','枕边',seed=8+s,dent=.014)])
    return L,{'席':C('#c9b67e','细条','#b5a068',s=.16),'席边':C('#4f6b62','菱','#7d958a',s=.09),'褥':C('#efe8d8'),'褥边':PL('#cfc4ab'),'被':C('#7d9fb5','宽条','#dfe3dc','#a9bfca',s=.52),'被边':C('#f1ece0'),'枕':C('#efe7d6','细条','#8aa5b3',s=.3),'枕边':PL('#8aa5b3')},.155
def snow():
    "雪山村庄：孩子的小床。圆头的粗木柱、刻着花的蓝色弯板，两边有矮护栏；绗成一格格的厚羽绒被，小羊睡在枕边"
    L=[]
    for x in(-1,1):
        for y,h in((.83,.86),(-.83,.58)): L.append(leg((x*.378,y,h),(x*.378,y,0),.040,.036,'柱',8));L.append(knob((x*.378,y,h-.012),.047,'柱',(0,0,1),8,.8))
        L.append(box(x*.378-.018,x*.378+.018,-.82,.82,.17,.32,'木',.012))
        L.append(tube([(x*.378,.80,.68),(x*.378,.55,.675),(x*.378,.41,.655),(x*.378,.33,.60),(x*.378,.31,.50),(x*.378,.31,.30)],[.017]*6,'木',False,6))
        for y in(.69,.56,.43): L.append(tube([(x*.378,y,.30),(x*.378,y,.665)],.011,'木',False,6))
    def arch(z0,z1,rise,hw=.35,n=14): x=np.linspace(-hw,hw,n+1);return np.vstack([np.c_[x,z1+rise*np.cos(x/hw*pi/2)**.8],[(hw,z0),(0,z0),(-hw,z0)]])
    L.append(board(arch(.30,.76,.13),.815,.845,'蓝板',.010,c=(0,.6)));x=np.linspace(-.36,.36,13);L.append(tube(np.c_[x,np.full(13,.83),.775+.13*np.cos(x/.36*pi/2)**.8],.020,'木',False,6))
    L.append(board(arch(.17,.48,.08),-.845,-.815,'蓝板',.010,c=(0,.35)));L.append(tube(np.c_[x,np.full(13,-.83),.495+.08*np.cos(x/.36*pi/2)**.8],.018,'木',False,6))
    def flower(cx,cz,y,r,s):
        O=[]
        for i in range(6): a=i*pi/3;O.append(knob((cx+r*.62*cos(a),y,cz+r*.62*sin(a)),r*.42,'花',(0,-s*1.,0),7,.35))
        O.append(knob((cx,y-s*.002,cz),r*.34,'花心',(0,-s*1.,0),7,.6))
        for k in(-1,1):
            a=np.linspace(0,pi,6);l=np.vstack([np.c_[-np.cos(a)*r*.62,r*.24*np.sin(a)],np.c_[np.cos(a[1:-1])*r*.62,-r*.24*np.sin(a[1:-1])]]);q=k*.6;c,s2=cos(q),sin(q);l=l@np.array([[c,s2],[-s2,c]]);O.append(board(l+[cx+k*r*1.45,cz-r*.75],min(y,y-s*.007),max(y,y-s*.007),'叶子',.002))
        return O
    L+=flower(0,.79,.816,.075,1)+flower(0,.475,-.844,.055,1)
    L+=[p.at((0,0,.30)) for p in cushion(.70,1.60,.150,'褥','褥边',crown=.010,r=.07,bulge=.006,rings=(1,.96,.8,.4,0),n=3,e=4,wr=0)]
    H=[block(.70,1.60,.25,.460,.07),block(.80,1.62,.15,.32,.02),block(.9,.04,.1,.55,.01,c=(0,-.832))]
    R,P=drape(1.18,.98333,37,31,-.300,.52,H,seed=6,**CL);R=inside(smooth(R),.368,-.808);g=lambda x,y:.030*np.abs(np.sin(pi*(x+.59)/.19667)*np.sin(pi*(y+.49167)/.19667))**.5;Q=quilt(R,P,'被',.022,g,under=.03,uv=(.59,.49167));L.append(Q)
    R2,P2=drape(1.06,.24,32,8,.185,.60,H+[hardof(R+nrm(R)*.060)],seed=3,**CL);R2=above(inside(smooth(R2),.380),Q);L.append(quilt(R2,P2,'羊毛',.018,lambda x,y:.006*np.abs(np.sin(pi*x/.06)),under=.02))
    L+=[p.at((0,.575,.462),rot('x',14)) for p in lump(.56,.36,.140,'枕','枕边',seed=3,dent=.018)]
    # 小羊：圆身子、黑脸，趴着
    def ball(c,r,m,k=10,n=6):
        r=np.broadcast_to(r,(3,));R=[];U=[]
        for i in range(n+1): t=-pi/2+pi*i/n;a=np.arange(k)*2*pi/k;R.append(np.c_[np.cos(a)*cos(t)*r[0],np.sin(a)*cos(t)*r[1],np.full(k,sin(t)*r[2])]+c);U.append(np.c_[np.arange(k+1)/k*.3,np.full(k+1,t*.1)])
        return fixout(clean(Part(*grid(R,U),m,80)),c)
    s=np.array([-.13,.20,.588]);L+=[ball(s,(.085,.065,.060),'羊'),ball(s+[.085,-.030,.035],(.036,.033,.040),'脸',8,5),ball(s+[.078,-.022,.070],(.036,.034,.024),'羊',8,4),ball(s+[.098,-.066,.035],(.010,.03,.016),'脸',6,4),ball(s+[.098,.016,.035],(.010,.03,.016),'脸',6,4)]+[ball(s+[x,-.062,-.045],(.016,.032,.015),'脸',6,4) for x in(-.045,.04)]
    return L,{'柱':WD('#875d3d'),'木':WD('#b1885d'),'蓝板':WD('#5a748d',.45),'花':PL('#e9b64d'),'花心':PL('#b8573f'),'叶子':PL('#9dbb86'),'褥':C('#f1ebdf'),'褥边':PL('#cfc4ae'),'被':C('#ba954a','格线','#8f6d30',s=.78667),'羊毛':C('#efe6d3','绒'),'枕':C('#788a61','格','#a9b78f',s=.24),'枕边':PL('#5f7048'),'羊':C('#efe6d3','绒'),'脸':PL('#5b4a40')},.46
def desert():
    "沙漠绿洲：绳床。圆木框缠着粗绳，露出编的绳网；薄褥子上铺一条织毯，两头流苏，长圆的靠枕"
    L=[];tl=[(0,1),(.08,1.25),(.14,.85),(.20,1.15),(.48,1.1),(.56,1.3),(.64,.85),(1,.7)]
    for x in(-1,1):
        for y in(-1,1): L.append(leg((x*.70,y*.95,.475),(x*.70,y*.95,0),.042,.036,'木',8,tl));L.append(knob((x*.70,y*.95,.470),.044,'木',(0,0,1),8,.8))
        L.append(tube([(x*.70,-.95,.345),(x*.70,.95,.345)],.030,'木',False,8))
    for y in(-1,1): L.append(tube([(-.70,y*.95,.345),(.70,y*.95,.345)],.030,'木',False,8))
    for i,x in enumerate(np.linspace(-.62,.62,13)): L.append(tube([(x,-.95,.384),(x,-.90,.380),(x,.90,.372),(x,.95,.384)],.0085,'绳',False,4))
    for i,y in enumerate(np.linspace(-.87,.87,17)): L.append(tube([(-.70,y,.384),(-.66,y,.378),(.66,y,.376),(.70,y,.384)],.0085,'绳',False,4))
    for s in(-1,1):
        for y in np.linspace(-.87,.87,17): a=np.linspace(-.6,pi+.6,7);L.append(tube(np.c_[s*.70+np.cos(a)*.036,np.full(7,y)+np.linspace(-.012,.012,7),.345+np.sin(a)*.038],.0085,'绳',False,4))
    L+=[p.at((0,0,.388)) for p in cushion(1.30,1.80,.075,'褥','褥边',crown=.014,r=.07,bulge=.014,rings=(1,.97,.85,.45,0),n=4,e=4,wr=.002)]
    H=[block(1.30,1.80,.30,.475,.06),block(1.46,1.96,.20,.385,.03)]
    R,P=drape(1.80,1.30,42,32,.22,.52,H,seed=3,skew=-2,**CL);R=inside(smooth(R),.738,None,.99);Q=quilt(R,P,'毯',.012,under=.02);L.append(Q);L+=fringe(R[:,0]+[-.004,0,0],'流苏',.05,42,.0052)+fringe(R[:,-1]+[.004,0,0],'流苏',.05,42,.0052)
    def bol(c,l,r,m,cap):
        x=np.r_[-l/2,-l/2,-l/2+.02,-l/2+.05,0,l/2-.05,l/2-.02,l/2,l/2];q=np.r_[0,.55,.9,1,1.03,1,.9,.55,0]*r;a=np.arange(12)*2*pi/12;V=[np.c_[np.full(12,i),j*np.cos(a),j*np.sin(a)*np.where(np.sin(a)<0,.82,1)]+c for i,j in zip(x,q)];return [fixout(clean(Part(*grid(V,[np.c_[np.arange(13)/12*2*pi*r,np.full(13,i)] for i in x]),m,70)),c)]+[knob(np.array(c)+[s*l/2,0,0],.022,cap,(s,0,0)) for s in(-1,1)]+[fringe(np.array([c,c])+[[s*(l/2+.014),-.006,0],[s*(l/2+.014),.006,0]],cap,.06,4) for s in(-1,1)]
    L+=bol((0,-.765,.545),1.02,.072,'长枕','流苏')
    L+=[p.at((-.34,-.585,.600),rot('x',-180+150),rot('z',185)) for p in []]
    L+=both(lambda s:[p.at((s*.30,-.555,.478),rot('z',s*6)) for p in lump(.44,.34,.130,'枕' if s>0 else '枕白','流苏',seed=5+s,dent=.012)])
    L=[q for p in L for q in (p if isinstance(p,list) else [p])];[p.bend(lambda V:V*[-1,-1,1]) for p in L]   # 枕头朝墙那边（旧款朝外）
    return L,{'木':WD('#8a5a38'),'绳':C('#cdb17c','细条','#b0935e',s=.05),'褥':C('#efe5d0','细条','#c9a877',s=.6),'褥边':PL('#c9a877'),'毯':C('#b8452b','织带','#e3a63a','#2e7d78',s=.60),'流苏':PL('#e3a63a'),'长枕':C('#b8452b','菱','#e9c98a',s=.34),'枕':C('#2e7d78','菱','#e9d3a0',s=.3),'枕白':C('#efe5d0','横','#2e7d78',s=.4)},.475
def pads(n):
    "木架照原来：摇椅换鼓的坐垫和薄靠垫，布带系在椅背上；矮桌旁边的坐垫中间缝一颗结、四角留穗"
    import 换垫
    m=换垫.Model(OLD+n+'.glb',OUT)
    if '摇椅' in n:
        e=m.soft[0];c=e['col'];L=m.rest;M=m.mats;M.update(垫=C(c,'织带','#f0e2c4',dk(c,.55),s=.42),边=PL(dk(c,.72)),靠=C('#e6d3ab','菱',c,s=.30));lo,hi=e['lo'],e['hi'];x,y=(lo[:2]+hi[:2])/2
        L+=[p.at((x,y-.01,lo[2])) for p in cushion(.43,.43,.055,'垫','边',crown=.030,r=.07,bulge=.014,n=4,e=3,wallk=2)]
        # 椅背往后倒：靠着木条
        def q(z): return .175+(z-.44)*.15/.54
        L+=[p.at((x,q(.70)-.012,.70),rot('x',90-15.5)) for p in cushion(.36,.42,.030,'靠','边',crown=.024,r=.07,bulge=.008,n=4,e=3,wallk=2)]
        for s in(-1,1):
            for z in(.52,.885): a=np.linspace(0,2*pi,9)[:-1];X=x+s*.165;L.append(tube(np.c_[X+.0175*np.cos(a),q(z)+.005+.018*np.sin(a),np.full(8,z)],.0045,'边',True,4));L+=[tube([(X,q(z)-.013,z),(X+k*.022,q(z)-.024,z-.030),(X+k*.030,q(z)-.018,z-.075)],[.0045,.0045,.003],'边',False,4) for k in(-1,1)]
        return L,M,.50
    L=m.rest;M=m.mats
    rug=[e for e in m.soft if e['hi'][0]-e['lo'][0]>1][0];c=rug['col'];w=rug['hi'][0]-rug['lo'][0]-.02;d=w-.08;M.update(席=C(c,'织带','#f3e6c8',dk(c,.55),s=.84),席边=PL('#f3e6c8'));L+=cushion(w,d,.010,'席',None,crown=.003,r=.02,bulge=.002,rings=(1,.9,0),n=2,e=2,wr=0,wallk=1)
    for s in(-1,1): L+=fringe(np.array([[-w/2+.03,s*d/2,.008],[w/2-.03,s*d/2,.008]]),'席边',.036,48,.0042,out=(0,s,.90))
    for i,e in enumerate([e for e in m.soft if e is not rug]):
        c=e['col'];k=str(i);M.update({'垫'+k:C(c,['织带','菱','织带','菱'][i%4],'#f0e2c4',dk(c,.6),s=.42 if i%2==0 else .21),'边'+k:PL('#f0e2c4')});x,y=(e['lo'][:2]+e['hi'][:2])/2;w=e['hi'][0]-e['lo'][0];z=.012
        q=rrect(w,w,.055,4,3);P=cushion(w,w,.060,'垫'+k,'边'+k,crown=.040,r=.055,bulge=.018,n=4,e=3,wallk=2)
        def tuft(V): V=V.copy();V[:,2]-=.026*np.exp(-(np.hypot(V[:,0],V[:,1])/.045)**2)*(V[:,2]>.05);return V
        L+=[p.bend(tuft).at((x,y,z),rot('z',[3,-4,2,-3][i%4])) for p in P];L.append(knob((x,y,z+.070),.014,'边'+k,(0,0,1),8,.5))
        for a in(1,-1):
            for b in(1,-1): v=np.array([a*(w/2-.014),b*(w/2-.014)]);r=rot('z',[3,-4,2,-3][i%4])[:2,:2];v=r@v;d=v/np.linalg.norm(v);L+=[tube([(x+v[0],y+v[1],z+.055),(x+v[0]+d[0]*.022+j*d[1]*.010,y+v[1]+d[1]*.022-j*d[0]*.010,z+.030),(x+v[0]+d[0]*.030+j*d[1]*.016,y+v[1]+d[1]*.030-j*d[0]*.016,z+.006)],[.004,.0055,.003],'边'+k,False,4) for j in(-1,0,1)]
    return L,M,.09
ALL={'双人床_A@城':city,'矮床_A@枫':maple,'单人床_A@叶':leaf,'地铺_A@眠':futon,'小床@雪':snow,'绳床_A@沙':desert,'摇椅_A@枫':lambda:pads('摇椅_A@枫'),'矮桌和坐垫_A@枫':lambda:pads('矮桌和坐垫_A@枫')}
if __name__=='__main__':
    for n in ARG[1:] or ALL:
        bpy.ops.wm.read_factory_settings(use_empty=True);P,M,z=ALL[n]();t,lo,hi=save(f'{OUT}/{n}.glb',n,P,M);print(n,t,'面','左右 %.2f %.2f 前后 %.2f %.2f 高 %.2f 底 %.3f'%(lo[0],hi[0],lo[1],hi[1],hi[2],lo[2]),'床面',z)
