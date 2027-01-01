# 11084 用的新物品（编蒜头和洋葱的一家）。单位米，背面 y=0、正面 -y、地面 z=0
from things4 import *
import things4
R=things4.R
def garlic(p,s=1.,rot=None,t=None):
    lathe([(0,0),(.012*s,.001),(.024*s,.010*s),(.027*s,.022*s),(.019*s,.036*s),(.008*s,.044*s),(.004*s,.060*s),(0,.062*s)],'skin',at=p,rot=rot or (R.uniform(-60,60),R.uniform(-60,60),0),seg=12,tint=t or R.choice(['#fbf3e6','#f4e6dc','#f0dcd8','#fdf8ee']))
@item
def 白灰壁炉():       # 圆肩膀的灰泥壁炉，宽 1.60：拱形炉口、石头炉台、木头搁板，往上收进天花板
    W,D=.80,.50;AR=[(-.36,0),(.36,0)]+[(.36*cos(t),.48+.30*sin(t)) for t in np.linspace(0,pi,17)]
    O=[(-W,.0),(W,.0)]+[(W*max(-1,min(1,1.25*cos(t))) if 0 else (W if t<pi/4 else W-(W*2)*(t-pi/4)/(pi/2) if t<3*pi/4 else -W),1.20 if pi/4<=t<=3*pi/4 else (1.20*min(1,t/(pi/4)) if t<pi/4 else 1.20*min(1,(pi-t)/(pi/4)))) for t in np.linspace(0,pi,17)]
    frame(O,AR,'y',-D,-.02,'plaster',.02,seg=4);box(-.44,-.045,0,.44,-.022,.9,'mortar',.002,tint='#4d4038')
    for j in range(8):
        for i in range(7):
            x=-.42+(i-.5*(j%2))*.14;a_,b_=max(-.41,x+.003),min(.41,x+.137)
            if b_-a_>.02:box(a_,-.062,.05+j*.098+.003,b_,-.040,.05+(j+1)*.098-.003,'terra',.004,tint='#6e6a5e',var=.10)
    L=[(-.358,0),(-.358,.48)]+[(-.358*cos(t),.48+.298*sin(t)) for t in np.linspace(0,pi,17)][1:]+[(.358,0)];obj([(x,y,z) for y in(-D+.012,-.04) for x,z in L],[(i,i+1,len(L)+i+1,len(L)+i) for i in range(len(L)-1)],'mortar',var=0,fix=False,ang=60,tint='#4d4038')
    for s in(-1,1):        # 炉膛两边和拱顶：一块块黑过的砖
        for j in range(5):
            for i in range(-1,3):
                a_,b_=max(-.445,-.445+(i+.5*(j%2))*.16+.003),min(-.062,-.445+(i+1+.5*(j%2))*.16-.003)
                if b_-a_>.02:box(min(s*.360,s*.346),a_,.05+j*.087+.003,max(s*.360,s*.346),b_,.05+(j+1)*.087-.003,'terra',.004,tint=R.choice(['#6e6a5e','#625c52','#7a7264']),var=.06)
    for q in range(11):
        t=pi*(q+.5)/11;h=pi/11*.47
        for i in range(3):
            a_=-.445+i*.128+.003;prism([(r*cos(t+k),.48+r*.833*sin(t+k)) for r,k in((.346,-h),(.362,-h),(.362,h),(.346,h))],'y',a_,a_+.122,'terra',.004,tint=R.choice(['#6e6a5e','#625c52','#7a7264']))
    for i in range(13):
        t=pi*(i+.5)/13;c,q=cos(t),sin(t);h=pi/13*.47;prism([(r*cos(t+k),.48+r*.833*sin(t+k)) for r,k in((.365,-h),(.475,-h),(.475,h),(.365,h))],'y',-D-.016,-D+.05,'field',.010,seg=3,tint=R.choice(['#f2ead8','#fff4e0','#e6dccb']))
    for s in(-1,1):
        for j in range(3):box(min(s*.365,s*.480),-D-.016,.005+j*.155,max(s*.365,s*.480),-D+.05,.155+j*.155,'field',.010,seg=3,tint=R.choice(['#f2ead8','#fff4e0','#e6dccb']))
    for a,b in((-.66,-.22),(-.22,.24),(.24,.66)):box(a+.004,-D-.30,0,b-.004,-D+.06,.055,'flag',.012,seg=3,tint=R.choice(['#f2ead8','#fff4e0']))
    box(-.36,-D+.05,0,.36,-.03,.05,'flag',.004)
    P=[(.68,.33,1.20),(.67,.33,1.28),(.57,.33,1.58),(.46,.33,1.95),(.41,.33,2.45),(.40,.33,2.985)]
    V=[];F=[]
    for a,d,z in P:V+=[(-a,0,z),(-a,-d+.09,z),(-a+.09,-d,z),(a-.09,-d,z),(a,-d+.09,z),(a,0,z)]
    for j in range(len(P)-1):F+=[(j*6+i,j*6+i+1,(j+1)*6+i+1,(j+1)*6+i) for i in range(5)]
    obj(V,F,'plaster',var=0,ang=70);box(-W-.05,-D-.07,1.17,W+.05,0,1.225,'oaktop',.010,seg=3,grain=0)
@item
def 沙发(布='sage_布',l=1.72):       # 两人座布沙发，圆扶手，木脚；座高 .43
    a=l/2;t='#a9bf9c';k=dict(tint=t,var=.03)
    for x in(-a+.10,a-.10):
        for y in(-.70,-.12):lathe([(.018,0),(.026,.12)],'oak',at=(x,y,0),seg=16)
    blob((0,-.42,.22),(l-.10,.72,.22),'linen',p=9,puff=.08,n=18,**k);blob((0,-.13,.56),(l-.16,.24,.70),'linen',p=6,puff=.15,n=20,rot=(-8,0,0),**k)
    for s in(-1,1):
        blob((s*(a-.10),-.42,.36),(.20,.76,.44),'linen',p=5,puff=.12,n=16,**k);tube([(s*(a-.10),-.795,.52),(s*(a-.10),-.06,.54)],.105,'linen',n=2,seg=20,**k)
        blob((s*(a-.20)/2,-.47,.385),(a-.21,.66,.16),'linen',p=7,puff=.35,n=18,wr=.008,**k);blob((s*(a-.20)/2,-.215,.66),(a-.22,.18,.42),'linen',p=5,puff=.5,n=16,rot=(-10,0,0),wr=.01,**k)
@item
def 扶手椅():       # 靠床的小单人沙发，麦黄布，高背，木脚
    k=dict(tint='#ffffff',var=.03)
    for x in(-.27,.27):
        for y in(-.64,-.12):lathe([(.016,0),(.024,.16)],'oak',at=(x,y,0),seg=16)
    blob((0,-.38,.25),(.62,.64,.20),'mustard',p=8,puff=.1,n=16,**k);blob((0,-.12,.64),(.60,.20,.84),'mustard',p=5,puff=.25,n=20,rot=(-9,0,0),**k);blob((0,-.43,.40),(.50,.56,.15),'mustard',p=7,puff=.4,n=18,wr=.01,**k)
    for s in(-1,1):blob((s*.31,-.38,.44),(.13,.62,.40),'mustard',p=5,puff=.15,n=14,**k)
@item
def 圆桌(d=1.16):       # 圆桌面四块板，一根粗车脚，三只爪
    H=.75;r=d/2;n=4
    for i in range(n):
        x0,x1=-r+i*d/n+.0008,-r+(i+1)*d/n-.0008;X=np.linspace(x0,x1,9);c=lambda x:(max(0,r*r-x*x))**.5;prism([(x,-c(x)) for x in X]+[(x,c(x)) for x in X[::-1]],'z',H-.036,H,'oaktop',.005,seg=3,grain=1,edge=1.3)
    lathe([(0,.16),(.060,.16),(.075,.20),(.055,.26),(.040,.34),(.052,.44),(.070,.52),(.050,.60),(.046,.66),(.10,.69),(.10,.716),(0,.716)],'oak',seg=36,sp=3)
    for s in(-1,1):box(-.42,s*.10-.03,H-.062,.42,s*.10+.03,H-.036,'oak',.004,grain=0)
    for i in range(3):a=rad(90+i*120);c,s=cos(a),sin(a);tube([(.03*c,.03*s,.25),(.20*c,.20*s,.19),(.34*c,.34*s,.06),(.42*c,.42*s,.022)],[.034,.030,.026,.024],'oak',n=5,seg=14)
@item
def 温莎椅(色='#ffffff'):       # 细木条圆背椅，座高 .45，正面 -y
    P=[(.215*cos(t)*(1.02 if sin(t)<0 else .95),-.02+.205*sin(t)) for t in np.linspace(0,2*pi,28,endpoint=False)];prism(P,'z',.415,.45,'oaktop',.012,seg=4,grain=1,tint=色)
    for x,y in((-.15,-.15),(.15,-.15),(-.13,.11),(.13,.11)):tube([(x*1.45,y*1.35-.01,0),(x*1.2,y*1.15-.01,.22),(x,y,.42)],[.012,.019,.014],'oak',n=5,seg=12,tint=色)
    for s in(-1,1):tube([(s*.19,-.175,.17),(s*.165,.13,.17)],.010,'oak',n=2,seg=10,tint=色)
    tube([(-.178,-.025,.17),(.178,-.025,.17)],.010,'oak',n=2,seg=10,tint=色)
    bow=lambda t:(cos(t)*(.158+.050*max(0,sin(t))**.6),.080+.125*max(0,sin(t))**.8,.436+.50*max(0,sin(t))**.62);tube([bow(t) for t in np.linspace(.0,pi,30)],.0125,'oak',seg=12,tint=色)
    for i in range(7):t=pi*(i+1.3)/8.6;p=bow(t);tube([(p[0]*.74,.115,.440),p],[.007,.0055],'oak',n=2,seg=8,tint=色)
@item
def 蒜辫架(l=1.9):       # 墙上的长木杆，挂钉；蒜辫、洋葱串另外挂
    for s in(-1,0,1):prism([(0,-.10),(0,.10),(-.05,.05),(-.17,.05),(-.17,.02),(-.05,-.02)],'x',s*(l/2-.14)-.018,s*(l/2-.14)+.018,'oak',.006,grain=1)
    tube([(-l/2,-.145,.068),(l/2,-.145,.068)],.019,'oak',n=2,seg=18)
    for s in(-1,1):blob((s*l/2,-.145,.068),(.05,.05,.05),'oak',p=2,puff=0,n=10)
@item
def 蒜头筐(r=.21):
    FN['草编筐'](r,.20)
    for i in range(46):a=i*2.39996;q=(r*.80)*(i/46)**.5;garlic((q*cos(a),q*sin(a),.155+.055*(1-(q/r)**2)+R.uniform(0,.012)),1.1)
@item
def 编到一半的蒜辫():       # 放在桌上：编好的一截、散开的三股、剪刀、一小堆蒜
    for s in range(3):tube([(t*.5-.30,.013*sin(t*30+s*2.1),.022+.010*cos(t*30+s*2.1)) for t in np.linspace(0,.62,50)],.0075,'straw',seg=6,tint='#efe2bd')
    for i in range(12):garlic((-.27+i*.024,.040*(1 if i%2 else -1),.024),1.0,rot=(90*(1 if i%2 else -1)+R.uniform(-15,15),0,R.uniform(-20,20)))
    for s in range(3):tube([(.005,0,.02),(.12,(s-1)*.05,.010),(.26,(s-1)*.11+R.uniform(-.02,.02),.006)],[.0075,.006,.002],'straw',n=5,seg=6,tint='#efe2bd')
    for i in range(11):garlic((.16+R.uniform(-.06,.07),.24+R.uniform(-.06,.06),.022),1.05)
    for s in(-1,1):tube([(.10,-.20,.006),(.10+s*.012,-.15,.006),(.10-s*.014,-.09,.006)],[.004,.004,.001],'steel',n=3,seg=6);tube([(.10+s*.022+.018*cos(t),-.232+.022*sin(t),.006) for t in np.linspace(0,2*pi,16,endpoint=False)],.0035,'iron',cyc=True,seg=6)
@item
def 洋葱箱():       # 矮木箱，里面铺满洋葱 .56 x .40 x .26
    FN['木箱'](.56,.40,.26,0)
    for i in range(38):
        x,y=-.20+.082*(i%6)+R.uniform(-.01,.01),-.08-.078*((i//6)%4)+R.uniform(-.01,.01);z=.155+.05*(i//24)+R.uniform(0,.01)
        if abs(x)<.235:lathe([(0,0),(.018,.002),(.036,.018),(.040,.036),(.032,.054),(.012,.068),(.005,.082),(0,.084)],'skin',at=(x,y,z),rot=(R.uniform(-40,40),R.uniform(-40,40),0),seg=14,tint=R.choice(['#e0954a','#d68540','#eaa95c','#b85a62']))
@item
def 砖灶():       # 灰泥砌的柴灶：拱形柴口看得到火，铁板面，一圈陶砖边；1.12 x .64 x .88，后面一根烟管接天花板
    W,D,H=.56,.62,.84;O=[(-W,0),(W,0),(W,H),(-W,H)];n=4
    AR=[(-.20+.0,.16),(.06,.16)]+[(-.07+.13*cos(t),.34+.13*sin(t)) for t in np.linspace(0,pi,13)];OO=[(-W,0),(W,0)]+[(W if t<.9 else -W if t>2.24 else W-(t-.9)/1.34*2*W,H if .9<=t<=2.24 else H*min(1,(t if t<.9 else pi-t)/.9)) for t in np.linspace(0,pi,13)]
    frame(OO,AR,'y',-D,-.02,'plaster',.016,seg=4);prism([(x*1.0,z) for x,z in AR],'y',-D+.20,-D+.22,'terra',.001,tint='#6b4c42');box(-.20,-D+.02,.14,.06,-D+.20,.165,'mortar',.002,tint='#5a4a44')
    for i in range(14):blob((-.19+.018*i,-D+.10+.03*(i%3),.172),(.045,.04,.03),'glow' if i%2 else 'mortar',p=2.4,puff=0,n=5,tint='#6a5a56',wr=.2)
    for zz,yy in((.185,.09),(.190,.14)):tube([(-.18,-D+yy,zz),(.04,-D+yy+.01,zz+.01)],.020,'darkoak',n=2,seg=12,tint='#8a6a5a')
    from things1 import flames;flames(.20,.24,y=-D+.13,z=.185,seed=2.)
    for s in(-1,0,1):box(-.07+s*.07-.006,-D+.05,.17,-.07+s*.07+.006,-D+.065,.45,'iron',.002)
    for i in range(9):t=pi*(i+.5)/9;h=pi/9*.46;prism([(-.07+r*cos(t+k),.34+r*sin(t+k)) for r,k in((.132,-h),(.192,-h),(.192,h),(.132,h))],'y',-D-.012,-D+.04,'cotto',.006,seg=3,tint=R.choice(['#ffffff','#f4dccc','#ffe8d8']))
    frame([(.18,.18),(.46,.18),(.46,.50),(.18,.50)],[(.20,.20),(.44,.20),(.44,.48),(.20,.48)],'y',-D-.012,-D+.01,'iron',.003);box(.20,-D-.008,.20,.44,-D+.012,.48,'iron',.004);tube([(.24,-D-.008,.42),(.24,-D-.035,.42),(.36,-D-.035,.42),(.36,-D-.008,.42)],.007,'brass',n=5,seg=10)
    for i in range(9):box(-W-.02+i*.1289+.002,-D-.025,H,-W-.02+(i+1)*.1289-.002,-D+.075,H+.036,'cotto',.006,seg=3,tint=R.choice(['#ffffff','#f4dccc','#ffe8d8']))
    for s in(-1,1):box(min(s*(W+.02),s*(W-.07)),-D+.078,H,max(s*(W+.02),s*(W-.07)),0,H+.036,'cotto',.006,seg=3)
    box(-W+.07,-D+.078,H,W-.07,0,H+.030,'iron',.004)
    for x in(-.22,.20):lathe([(0,.030),(.105,.030),(.105,.034),(.098,.036),(.06,.035),(.058,.037),(0,.037)],'iron',at=(x,-.30,H),seg=36,edge=1.6)
    lathe([(.065,.02),(.065,2.09)],'iron',at=(0,-.10,H),seg=28);[lathe([(.065,z-.02),(.072,z-.016),(.072,z+.016),(.065,z+.02)],'iron',at=(0,-.10,H),seg=28) for z in(.35,1.25)];lathe([(.066,2.06),(.095,2.09),(.095,2.11)],'iron',at=(0,-.10,H),seg=30);tube([(.0,-.16,1.55),(0,-.20,1.55)],.006,'brass',n=2,seg=8);blob((0,-.21,1.55),(.022,.022,.022),'brass',p=2,puff=0,n=9)
@item
def 写字桌():       # 1.10 x .55 x .76，车脚，两个小抽屉
    W,D,H=.55,.55,.76
    for x in(-W+.05,W-.05):
        for y in(-D+.05,-.05):lathe([(.014,0),(.022,.03),(.018,.12),(.028,.50),(.032,.56),(.030,.60)],'oak',at=(x,y,0),seg=20,sp=2);box(x-.030,y-.030,.58,x+.030,y+.030,H-.028,'oak',.004,grain=2)
    box(-W+.05,-.045,.61,W-.05,-.025,H-.028,'oak',.003,grain=0);[box(min(s*(W-.03),s*(W-.05)),-D+.05,.61,max(s*(W-.03),s*(W-.05)),-.05,H-.028,'oak',.003,grain=1) for s in(-1,1)]
    for s in(-1,1):a,b=(-W+.082,-.004) if s<0 else (.004,W-.082);box(a,-D+.022,.615,b,-D+.044,H-.032,'oak',.004,grain=0);knob((a+b)/2,-D+.022,.67)
    for i in range(3):box(-W-.01,-D-.01+i*(D+.01)/3+.0006,H-.028,W+.01,-D-.01+(i+1)*(D+.01)/3-.0006,H,'oaktop',.005,seg=3,grain=0)
@item
def 动_隔帘(w=.95,h=2.30):       # 挂在横杆上的厚布帘，收在一边；挂点 z=0，沿 x
    nx,ny=90,26;V=[]
    for j in range(ny+1):
        t=j/ny;k=1-.10*sin(pi*min(1,t*1.2))
        for i in range(nx+1):s=i/nx;V.append(((s-.5)*w*k,.038*sin(s*pi*2*11)*(1-.15*t)+.008*sin(s*40+t*5),-.02-h*t))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)];obj(V,F,'ticking',var=0,fix=False,ang=80)
    for i in range(11):x=-w/2+w*(i+.5)/11;tube([(x,.020*cos(t),.004+.020*sin(t)) for t in np.linspace(0,2*pi,12,endpoint=False)],.002,'brass',cyc=True,seg=5)
@item
def 帘杆(l=2.6):tube([(-l/2,0,0),(l/2,0,0)],.013,'oak',n=2,seg=14);[lathe([(0,0),(.030,0),(.028,.010),(0,.012)],'oak',at=(s*l/2,0,0),rot=(0,-90*s,0),seg=20) for s in(-1,1)]
@item
def 布娃娃():       # 坐着的布娃娃，麦草色的长辫子两条，绿裙子；高 .30
    blob((0,-.02,.085),(.13,.10,.17),'gingham',p=2.6,puff=.2,n=16);blob((0,-.02,.225),(.115,.10,.115),'linen',p=2.2,puff=.1,n=16,tint='#f6d9bc');blob((0,.002,.240),(.128,.105,.110),'oat',p=2.3,puff=.1,n=14,tint='#d9a860')
    for s in(-1,1):
        blob((s*.022,-.069,.228),(.011,.006,.014),'darkoak',p=2,puff=0,n=7);blob((s*.034,-.066,.208),(.016,.005,.010),'skin',p=2,puff=0,n=7,tint='#f0a890')
        tube([(s*.055,-.02,.13),(s*.085,-.05,.085),(s*.075,-.09,.055)],[.018,.016,.014],'linen',n=4,seg=10,tint='#f6d9bc');tube([(s*.035,-.05,.035),(s*.045,-.12,.026),(s*.048,-.185,.024)],[.024,.021,.018],'linen',n=4,seg=10,tint='#f6d9bc');blob((s*.050,-.198,.030),(.036,.05,.045),'mustard',p=2.4,puff=0,n=9)
        for q in range(3):tube([(s*.066+.007*cos(t*36+q*2.1),-.03+.007*sin(t*36+q*2.1),.235-t) for t in np.linspace(0,.15,26)],.0065,'straw',seg=6,tint='#e0b468')
        blob((s*.066,-.03,.082),(.020,.020,.012),'skin',p=2,puff=0,n=7,tint='#d8674e');tube([(s*.066,-.03,.08),(s*.068,-.032,.055)],[.008,.003],'straw',n=2,seg=6,tint='#e0b468')
    tube([(.018*cos(t),-.070,.203+.010*sin(t)) for t in np.linspace(pi*1.15,pi*1.85,7)],.0016,'skin',seg=5,tint='#b8503c')
@item
def 动_晾衣绳(l=2.0):       # 两头挂点 z=0，中间垂一点；毛巾、围裙、袜子，木夹子
    P=lambda x:-.10*(1-(2*x/l)**2);tube([(x,0,P(x)) for x in np.linspace(-l/2,l/2,24)],.0025,'straw',seg=6)
    for x,w,h,m,t in((-.72,.34,.52,'gingham',None),(-.30,.30,.44,'linen','#a9bf9c'),(.52,.38,.60,'check',None),(.84,.16,.34,'ticking',None)):
        if abs(x)+w/2>l/2:continue
        nx,ny=14,10;V=[]
        for j in range(ny+1):
            for i in range(nx+1):s=i/nx-.5;q=x+s*w;V.append((q*1.0,.010*sin(s*14+j*.3)*(j/ny)+(.003 if j else 0),P(q)+.004-h*j/ny-.010*cos(s*6)*(j/ny)))
        obj(V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],m,var=0,fix=False,ang=80,tint=t)
        for s in(-.42,.42):c=x+s*w;box(c-.005,-.008,P(c)-.035,c+.005,.008,P(c)+.022,'pine',.002)
    for x in(.08,.20):
        z=P(x);tube([(x,0,z+.004),(x,0,z-.13),(x+.005,-.012,z-.19),(x+.02,-.065,z-.205)],[.030,.030,.032,.022],'linen',n=5,seg=12,flatk=.45,tint='#d9a184');box(x-.005,-.012,z-.03,x+.005,.012,z+.022,'pine',.002)
@item
def 洗衣板():       # 木框铁皮搓衣板 .34 x .60，斜靠着用
    for s in(-1,1):box(s*.155-.014,-.030,0,s*.155+.014,0,.60,'pine',.004,grain=2)
    box(-.145,-.028,.50,.145,-.002,.585,'pine',.004,grain=0);box(-.145,-.028,.08,.145,-.002,.12,'pine',.004,grain=0)
    V=[];n=60
    for j in range(n+1):z=.12+.38*j/n;V+=[(-.143,-.018-.005*sin(j*pi/2.5),z),(.143,-.018-.005*sin(j*pi/2.5),z)]
    obj(V,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(n)],'steel',var=0,fix=False,ang=80)
@item
def 椭圆地毯(l=1.9,w=1.25,色=0,素='',边='#8fa58a'):       # 编毯，冷色一套
    C_=[['#e9dcbc','#8fa58a','#e9dcbc','#d9a184','#5f7f6a'],['#e9dcbc','#d9a184','#f2c9a0','#e9dcbc','#a8503e']][色%2];n=int(w/2/.0465);a0=(l-w)/2
    if 素:C_=[[素]*99]*2
    for i in range(n):
        r=.030+i*.0465;N_=int(40+r*120);per=4*a0+2*pi*r;L=[]
        for k in range(N_):
            q=per*k/N_
            if q<2*a0:p=(-a0+q,-r)
            elif q<2*a0+pi*r:t=-pi/2+(q-2*a0)/r;p=(a0+r*cos(t),r*sin(t))
            elif q<4*a0+pi*r:p=(a0-(q-2*a0-pi*r),r)
            else:t=pi/2+(q-4*a0-pi*r)/r;p=(-a0+r*cos(t),r*sin(t))
            L.append((p[0],p[1],.010+.0016*sin(k*1.9+i)))
        tube(L,.0235,'linen',cyc=True,seg=7,flatk=.42,up=(0,0,1),tint=(边 if i in(n-3,n-2) else 素) if 素 else C_[(i//2)%5],var=.03 if 素 else .06)
@item
def 烟管_接(h=1.97):       # 小铁炉上面接到天花板
    lathe([(.055,0),(.055,h)],'iron',seg=24);[lathe([(.055,z-.018),(.061,z-.014),(.061,z+.014),(.055,z+.018)],'iron',seg=24) for z in(.02,h*.5)];lathe([(.055,h-.03),(.085,h-.012),(.085,h)],'iron',seg=28)
