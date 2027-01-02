# 客厅里的东西。自己的坐标：背面 y=0，正面朝 -y，地 z=0
import things,kit2
from things import *
R=kit2.RND
MT['plaid']=('plaid',.95,0,.40,.6)
def stones(x0,x1,z0,z1,y0,y1,hole=None,hmin=.13,hmax=.20,sides=True):   # 田里捡的石头砌的墙：一层一层，长短不一，缝错开
    z=z0;prev=[];box(x0+.012,y0+.014,z0,x1-.012,y1,z1,'mortar',.004,tint='#cfc2a8') if not hole else None
    if hole:
        a,b,c,d=hole
        for q in((x0+.012,a,z0,z1),(b,x1-.012,z0,z1),(a,b,d,z1)):
            if q[1]-q[0]>.01 and q[3]-q[2]>.01:box(q[0],y0+.014,q[2],q[1],y1,q[3],'mortar',.002,tint='#cfc2a8')
    while z<z1-.02:
        h=R.uniform(hmin,hmax)
        if z1-z-h<hmin*.8:h=z1-z
        if hole and z<hole[3]-.02 and z+h>hole[3]-.06:h=hole[3]-z
        iv=[(x0,x1)]
        if hole and z<hole[3]-.01 and z+h>hole[2]+.01:iv=[(x0,hole[0]),(hole[1],x1)]
        cur=[]
        for a,b in iv:
            x=a
            while x<b-.01:
                w=R.uniform(.17,.38)*(1 if h>.15 else .85)
                for _ in range(9):
                    if all(abs(x+w-q)>.05 for q in prev):break
                    w=R.uniform(.15,.42)
                if b-x-w<.12:w=b-x
                g=.006;e=lambda s=.006:R.uniform(-s,s);P=[(x+g+e(),z+g+e(.004)),(x+w*.5+e(.02),z+g+e(.003)),(x+w-g+e(),z+g+e(.004)),(x+w-g+e(),z+h*.5),(x+w-g+e(),z+h-g+e(.004)),(x+w*.5+e(.02),z+h-g+e(.003)),(x+g+e(),z+h-g+e(.004)),(x+g+e(),z+h*.5)]
                prism(P,'y',y0+R.uniform(-.006,.006),y1-.004,'field',.016,seg=3,tint=R.choice(['#ffffff','#fbf3e6','#f5eee0','#fff8ea']),var=.03,edge=.3);x+=w;cur.append(x)
        prev=cur;z+=h
@item
def 壁炉():      # 宽 1.70；石头炉身深 .45，炉床石往前 .30；上面灰泥收进烟囱
    W=.83;D=.45;stones(-W,W,.05,1.24,-D,0,hole=(-.43,.43,.05,.74))
    # 过梁：一块大石头
    prism([(-.56,.74),(.56,.74),(.545,.93),(.30,.955),(-.02,.962),(-.32,.953),(-.55,.925)],'y',-D-.022,-.05,'field',.018,seg=3,tint='#f6ead4',edge=.6)
    # 炉床
    for a,b in((-.80,-.27),(-.27,.30),(.30,.80)):box(a+.004,-D-.30,0,b-.004,-D+.05,.05,'flag',.012,seg=3,tint=R.choice(['#f2ead8','#fff4e0','#e6e0d2']))
    # 炉膛：里面熏黑的砖
    n=6
    for i in range(n):
        for j in range(7):
            x=-.43+(i+.5*(j%2))*.86/n;a,b=max(-.43,x+.003),min(.43,x+.86/n-.003)
            if b-a>.02:box(a,-.075,.05+j*.105+.003,b,-.05,.05+(j+1)*.105-.003,'terra',.004,tint='#7a5f58',var=.10)
    for s in(-1,1):
        for j in range(7):
            for i in range(3):box(s*.43-.012,-D+.03+i*.12+.003,.05+j*.105+.003,s*.43+.012,-D+.03+(i+1)*.12-.003,.05+(j+1)*.105-.003,'terra',.004,tint='#6a5c56',var=.10)
    box(-.43,-.08,.05,.43,-.045,.80,'mortar',.001,tint='#5f5250');box(-.43,-D,.045,.43,-.05,.058,'mortar',.002,tint='#7d7068');box(-.44,-D+.03,.78,.44,-.05,.80,'mortar',.001,tint='#4d4442')
    # 托梁和老橡木壁炉台
    for s in(-1,1):prism([(-D,1.24),(-D-.05,1.16),(-D-.10,1.19),(-D-.13,1.27),(-D+.02,1.27)],'x',s*.66-.075,s*.66+.075,'field',.012,seg=3)
    V=[];n=14
    for i in range(n+1):
        x=-.86+1.72*i/n;e=lambda:R.uniform(-.004,.004);V+=[(x,-D-.165+e(),1.275+e()),(x,-D-.17+e(),1.36+e()),(x,-D-.155+e(),1.378),(x,-.0,1.378),(x,-.0,1.262),(x,-D-.15+e(),1.262)]
    obj(V,[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(n) for j in range(6)]+[tuple(range(6)),tuple(n*6+j for j in range(6))],'oak',grain=0,bev=.006,seg=2,ang=32,tint='#dcc6a8')
    # 上面的灰泥烟囱身
    K=9;V=[];H=2.98
    for i in range(K):
        t=i/(K-1);z=1.376+(H-1.376)*t;q=1-(1-t)**1.8;a=.80-.26*q;d=D-.02-.05*q;V+=[(-a,0,z),(-a,-d,z),(a,-d,z),(a,0,z)]
    obj(V,[(i*4+j,i*4+j+1,(i+1)*4+j+1,(i+1)*4+j) for i in range(K-1) for j in(0,1,2)],'plaster',bev=.022,seg=3,ang=50,var=0,edge=.4)
@item
def 炉火():      # 铁架、三根柴、底下的红炭
    for s in(-1,1):
        tube([(s*.24,-.13,.02),(s*.24,.13,.02)],.010,'iron',seg=10,edge=1.4);tube([(s*.24,-.13,0),(s*.24,-.135,.10),(s*.24,-.14,.19)],[.011,.009,.008],'iron',n=4,seg=10,edge=1.5);lathe([(0,-.018),(.014,-.011),(.018,0),(.014,.011),(0,.018)],'iron',at=(s*.24,-.14,.205),seg=16,edge=2);tube([(s*.24,.12,0),(s*.24,.12,.03)],.010,'iron')
    for i in range(26):a,b=R.uniform(-.24,.24),R.uniform(-.10,.10);blob((a,b,.012+R.uniform(0,.01)),(.05,.045,.035),'glow' if R.random()<.5 else 'mortar',p=2.4,puff=0,n=5,tint='#6a5a56',wr=.2)
    for x0,y0,z0,x1,y1,z1,r in((-.30,-.05,.065,.31,-.03,.068,.042),(-.29,.06,.064,.28,.05,.066,.040),(-.24,-.02,.138,.26,.04,.146,.038)):
        tube([(x0,y0,z0),((x0+x1)/2,(y0+y1)/2+.008,(z0+z1)/2+.006),(x1,y1,z1)],[r,r*1.05,r*.95],'darkoak',n=4,seg=14,tint='#b09a8c');d=Vector((x1-x0,y1-y0,z1-z0)).normalized()
        for p,s in(((x0,y0,z0),-1),((x1,y1,z1),1)):lathe([(0,0),(r*.86,0),(r*.9,-.003)],'pine',at=Vector(p)+d*s*.0015,rot=(0,90*s,0),seg=18)
    flames(.46,.36,y=.0,z=.10)
def flames(w,h,y=0,z=.10,seed=.0):       # 动画火：几片立着的薄片，火苗的样子和跳动在 flame.gdshader 里；这里只给轮廓
    for k,(dx,dy,ww,hh) in enumerate(((0,.02,1.,1.),(-.24,-.05,.60,.70),(.26,-.035,.62,.78))):
        W=w*ww;Hh=h*hh;V=[];U=[];n=12
        for j in range(n+1):
            t=j/n;r=.5*W*(1-t**1.7)*(1+.10*sin(t*9+k*2+seed));c=dx*w+.10*W*sin(t*4+k+seed)*t
            for s_ in(-1,0,1):V.append((c+s_*r,y+dy-.02*(1-abs(s_)),z+Hh*t));U.append((.5+.5*s_,t))
        q=obj(V,[(j*3+a,j*3+a+1,j*3+a+4,j*3+a+3) for j in range(n) for a in(0,1)],'flame',uv=U,var=0,fix=False,ang=180,tint=('#ffffff','#a0a0a0','#505050')[k])
@item
def 座钟():       # 圆顶木钟，只有刻度
    P=[(-.085,0),(.085,0),(.085,.10)]+[(.085*cos(t),.10+.085*sin(t)) for t in np.linspace(0,pi,20)[1:-1]]+[(-.085,.10)];prism(P,'y',-.085,0,'darkoak',.006,seg=3,tint='#e0b894');box(-.105,-.10,0,.105,.0,.022,'darkoak',.005,tint='#e0b894')
    c=(0,-.085,.108);lathe([(.060,0),(.066,.002),(.068,.008),(.062,.012),(.058,.010),(.057,.004)],'brass',at=c,rot=(90,0,0),seg=40);lathe([(0,.004),(.058,.004)],'enamel',at=c,rot=(90,0,0),seg=40)
    for i in range(12):t=rad(i*30);k=.042 if i%3 else .038;tube([(k*cos(t),-.0895,.108+k*sin(t)),(.050*cos(t),-.0895,.108+.050*sin(t))],.0012 if i%3 else .002,'iron',seg=5)
    tube([(0,-.091,.108),(-.021,-.091,.128)],[.0024,.0014],'iron',seg=6);tube([(0,-.0925,.108),(.026,-.0925,.140)],[.0019,.0010],'iron',seg=6);lathe([(0,0),(.004,0),(0,.003)],'brass',at=(0,-.092,.108),rot=(90,0,0),seg=10)
    for s in(-1,1):lathe([(0,0),(.010,.002),(.013,.008),(.010,.013),(0,.014)],'brass',at=(s*.085,-.085,-.0),seg=12)
@item
def 烛台(h=.17):
    lathe([(0,.004),(.040,.004),(.046,0),(.050,.002),(.048,.008),(.030,.014),(.012,.020),(.009,.035),(.014,.045),(.008,.055),(.007,h*.72),(.013,h*.78),(.009,h*.84),(.014,h*.90),(.024,h*.93),(.025,h*.96),(.012,h*.97),(.0125,h+.008),(.0105,h+.008)],'brass',seg=32);lathe([(0,h-.01),(.0102,h-.01),(.0100,h+.085),(.0075,h+.090),(.003,h+.087),(0,h+.087)],'skin',seg=20,tint='#fbf1d8',var=0);tube([(0,0,h+.086),(.001,0,h+.096),(.003,0,h+.101)],.0011,'iron',seg=5)
@item
def 木雕狗():     # 坐着的小狗，自己刻的，留着刀痕
    t='#f0d2a4'
    blob((0,.010,.055),(.062,.070,.088),'pine',p=2.3,puff=.1,n=9,rot=(-14,0,0),tint=t,wr=.05);blob((0,-.018,.118),(.052,.056,.050),'pine',p=2.4,puff=0,n=9,tint=t,wr=.05);blob((0,-.046,.110),(.028,.032,.024),'pine',p=2.4,puff=0,n=7,tint=t)
    for s in(-1,1):blob((s*.028,-.010,.120),(.014,.026,.044),'pine',p=2.2,puff=.1,n=7,rot=(0,s*-14,0),tint='#c89a68');tube([(s*.018,-.026,.075),(s*.019,-.032,.035),(s*.019,-.036,.006)],[.012,.010,.011],'pine',n=3,seg=10,tint=t);blob((s*.030,.010,.018),(.026,.050,.032),'pine',p=2.3,puff=0,n=7,tint=t);lathe([(0,0),(.0032,.001),(0,.0025)],'iron',at=(s*.012,-.0445,.124),rot=(80,0,0),seg=8)
    lathe([(0,0),(.006,.002),(0,.005)],'iron',at=(0,-.0605,.115),rot=(90,0,0),seg=10);tube([(0,.040,.018),(.018,.066,.022),(.036,.058,.040)],[.009,.008,.004],'pine',n=4,seg=8,tint=t);box(-.045,-.055,-.0,.045,.055,.008,'oak',.003)
@item
def 火钳架():     # 铁架挂三样：火钩、小铲、毛刷
    lathe([(0,0),(.085,0),(.088,.005),(.080,.012),(.020,.018),(.010,.03)],'iron',seg=32,edge=1.5);tube([(0,0,.02),(0,0,.66)],.007,'iron',seg=10,edge=1.4);tube([(-.02,0,.66),(-.026,0,.69),(0,0,.715),(.026,0,.69),(.02,0,.66)],.006,'brass',n=5,seg=10)
    for i in range(3):
        a=rad(90+i*120+20);x,y=.075*cos(a),.075*sin(a);tube([(0,0,.58),(x*.6,y*.6,.585),(x,y,.58),(x*1.12,y*1.12,.60)],.004,'iron',n=4,seg=8);X=(x*1.0,y*1.0)
        tube([(X[0],X[1],.60),(X[0],X[1],.50)],[.007,.010],'oak',n=0,seg=12);tube([(X[0],X[1],.50),(X[0],X[1],.13)],.0042,'iron',seg=8,edge=1.3)
        if i==0:tube([(X[0],X[1],.13),(X[0],X[1],.075),(X[0]+.022,X[1],.06),(X[0]+.03,X[1],.085)],[.0042,.0045,.004,.002],'iron',n=4,seg=8)
        elif i==1:prism([(-.035,.05),(.035,.05),(.038,.13),(.018,.145),(-.018,.145),(-.038,.13)],'y',-.003,.003,'iron',.002,edge=1.4);CUR[-1].location=(X[0],X[1],0)
        else:
            lathe([(0,.15),(.016,.145),(.020,.125),(.018,.12)],'oak',at=(X[0],X[1],0),seg=16)
            for q in range(60):b=R.random()*7;r=.016*R.random()**.5;tube([(X[0]+r*cos(b),X[1]+r*sin(b),.125),(X[0]+r*1.5*cos(b),X[1]+r*1.5*sin(b),.05)],.0013,'dry',seg=4)
def rush(x0,x1,y0,y1,z,th=.03):     # 草绳编的座面：四个三角往中间收
    c=((x0+x1)/2,(y0+y1)/2);n=13;k=min(x1-x0,y1-y0)/2
    for i in range(n):
        q=i/n*.97;a,b,d,e=x0+(c[0]-x0)*q,x1+(c[0]-x1)*q,y0+(c[1]-y0)*q,y1+(c[1]-y1)*q;zz=z+.004-.012*sin(pi*min(1,q*1.1)*.5);tube([(a,d,zz),(b,d,zz),(b,e,zz),(a,e,zz)],.0125,'straw',cyc=True,seg=8,flatk=.7,var=.14)
@item
def 摇椅():       # 弯木摇椅，草编座；宽 .60，正面朝 -y
    w=.27;t='#e8cba2'
    for s in(-1,1):
        x=s*w;tube([(x,-.44,.085),(x,-.25,.032),(x,-.02,.018),(x,.20,.036),(x,.40,.100)],[.014,.019,.021,.019,.013],'oak',n=6,seg=12,tint=t)
        tube([(x,-.21,.030),(x,-.215,.25),(x,-.22,.44),(x,-.225,.635)],[.019,.018,.019,.015],'oak',n=4,seg=14,tint=t);tube([(x,.18,.038),(x,.20,.28),(x*.99,.235,.55),(x*.97,.31,.86),(x*.95,.35,1.06)],[.019,.019,.019,.017,.014],'oak',n=5,seg=14,tint=t);lathe([(0,-.018),(.012,-.012),(.017,0),(.013,.012),(0,.017)],'oak',at=(x*.95,.353,1.075),seg=16,tint=t)
        tube([(x,-.285,.640),(x*1.03,-.20,.652),(x*1.02,-.03,.645),(x*.99,.15,.655),(x*.98,.245,.650)],[.020,.026,.022,.018,.013],'oak',n=5,seg=14,flatk=.55,tint=t)
        for z in(.17,.29):tube([(x,-.215,z),(x,.19,z+.01)],.010,'oak',seg=10,tint=t)
    for y,z in((-.213,.19),(-.217,.32),(.195,.22)):tube([(-w,y,z),(w,y,z)],.011,'oak',seg=10,tint=t)
    for a,b in(((-w,-.22,.42),(w,-.22,.42)),((-w,.215,.40),(w,.215,.40)),((-w,-.22,.42),(-w,.215,.40)),((w,-.22,.42),(w,.215,.40))):tube([a,b],.014,'oak',seg=12,tint=t)
    rush(-w-.004,w+.004,-.232,.222,.425)
    for z,h in((.60,.075),(.74,.080),(.88,.085),(1.00,.090)):
        f=(z-.55)/.5;y=.235+.115*f;V=[];n=12
        for i in range(n+1):u=i/n;xx=(-w*.965)+(2*w*.965)*u;bow=.030*sin(pi*u);top=.012*sin(pi*u);V+=[(xx,y+bow,z-h/2),(xx,y+bow+.012,z-h/2),(xx,y+bow+.016,z+h/2+top),(xx,y+bow+.004,z+h/2+top)]
        obj(V,[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(n) for j in range(4)]+[(0,1,2,3),tuple(n*4+j for j in range(4))],'oak',grain=0,bev=.004,tint=t)
@item
def 动_格子毯():   # 搭在摇椅靠背上：前面垂到座面，后面长一点，边上有穗
    W=.50
    def g(s,t):
        L=t*1.22;x=(s-.5)*W*(1+.05*sin(t*9));f=.010*sin(s*2*pi*2+.6)+.006*sin(s*9+t*7)
        if L<.50:q=.50-L;z=1.055-q;y=.352-.23*(q/.5)**.9-.020+f*(.3+q);return(x,y,z)
        if L<.57:a=(L-.50)/.07*pi;return(x,.3655-.0345*cos(a),1.056+.026*sin(a))
        q=L-.57;return(x,.400+f*(.4+q)+.01*q,1.055-q)
    grid(g,34,54,'plaid',size=(W,1.22),solid=.005)
    for t,d in((0,-1),(1,1)):
        for i in range(34):
            s=(i+.5)/34;p=Vector(g(s,t));e=p+Vector((R.uniform(-.006,.006),R.uniform(-.006,.006)-(.012 if t==0 else 0),-.045));
            if t==0:e=p+Vector((R.uniform(-.006,.006),-.042,-.006))
            tube([p,p.lerp(e,.5)+Vector((0,0,.002)),e],[.0026,.003,.0016],'linen',n=2,seg=5,tint='#efe2c2')
@item
def 圆几():       # 圆桌面 .50，一根车出来的柱，三只脚，高 .52
    lathe([(0,.492),(.235,.492),(.247,.497),(.252,.506),(.250,.516),(.242,.522),(0,.522)],'oaktop',seg=56,tint='#f3dcb8');lathe([(.020,.09),(.034,.10),(.038,.13),(.026,.17),(.020,.22),(.027,.30),(.034,.345),(.022,.37),(.026,.385),(.021,.40),(.024,.45),(.060,.480),(.075,.494)],'oak',seg=32,sp=3)
    for i in range(3):a=rad(90+i*120);u=Vector((cos(a),sin(a),0));tube([u*.018+Vector((0,0,.145)),u*.09+Vector((0,0,.140)),u*.17+Vector((0,0,.065)),u*.215+Vector((0,0,.014))],[.021,.020,.016,.018],'oak',n=6,seg=12)
BC=['#a8503e','#3f6b78','#d2a24a','#6b8256','#7a5a86','#c9805a','#4f6f9a','#e2d3ac','#8a6a4a','#5f8f86']
def book(x0,y0,z0,w,d,h,c,lay=False,band=True):     # 立着：书脊朝 -y，厚 w（x）深 d 高 h
    t=.0024;box(x0,y0+.004,z0,x0+t,y0+d,z0+h,'linen',.0008,tint=c,var=.04);box(x0+w-t,y0+.004,z0,x0+w,y0+d,z0+h,'linen',.0008,tint=c,var=.04)
    P=[(x0,y0+.006),(x0+w*.12,y0+.0015),(x0+w*.5,y0),(x0+w*.88,y0+.0015),(x0+w,y0+.006),(x0+w-t,y0+.007),(x0+w*.5,y0+.003),(x0+t,y0+.007)];prism(P,'z',z0,z0+h,'linen',.0006,tint=c,var=.04);box(x0+t,y0+.006,z0+.003,x0+w-t,y0+d-.004,z0+h-.004,'skin',.0006,tint='#f3e8cd',var=.03)
    if band:
        for q in(.14,.80):tube([(x0+w*.04,y0+.0035,z0+h*q),(x0+w*.3,y0+.0002,z0+h*q),(x0+w*.7,y0+.0002,z0+h*q),(x0+w*.96,y0+.0035,z0+h*q)],.0011,'brass' if R.random()<.5 else 'skin',seg=5,tint='#efe0b6')
@item
def 书排(数=9,种=0):     # 一排立着的书，最后一本斜靠
    st=random.Random(数*31+种);x=0
    for i in range(数):w=st.uniform(.018,.040);h=st.uniform(.17,.245);d=st.uniform(.13,.17);book(x,-d-.0,0,w,d,h,BC[st.randrange(10)]);x+=w+.0012
    a=len(CUR);w,h,d=.026,.20,.145;book(0,-d,0,w,d,h,BC[st.randrange(10)]);M_=Matrix.Translation((x+.052,0,0))@Matrix.Rotation(rad(-14),4,'Y')
    for o in CUR[a:]:o.data.transform(M_)
@item
def 书叠(数=3,种=0):      # 平放的几本
    st=random.Random(数*77+种);z=0
    for i in range(数):
        w,h,d=st.uniform(.022,.036),st.uniform(.18,.22)-i*.012,st.uniform(.13,.15);a=len(CUR);book(0,-d/2,-h/2,w,d,h,BC[st.randrange(10)]);M_=Matrix.Translation((0,0,z))@Matrix.Rotation(rad(st.uniform(-14,14)),4,'Z')@Matrix.Rotation(rad(-90),4,'Y')@Matrix.Translation((0,0,0))
        for o in CUR[a:]:o.data.transform(M_)
        z+=w+.0006
@item
def 眼镜():
    for s in(-1,1):tube([(s*.034+.022*cos(t),.017*sin(t)*0,.019+.018*sin(t)) for t in np.linspace(0,2*pi,25)[:-1]],.0014,'brass',cyc=True,seg=6);tube([(s*.056,0,.024),(s*.059,.008,.025),(s*.058,.075,.016),(s*.055,.105,.002)],.0013,'brass',n=4,seg=6)
    tube([(-.012,0,.024),(0,-.002,.029),(.012,0,.024)],.0014,'brass',n=4,seg=6)
@item
def 收音机():     # 木壳老收音机，布面喇叭，一个圆刻度盘，没有字
    w,h,d=.19,.24,.15;P=[(-w,0),(w,0),(w,h-.05)]+[(w-.05+.05*cos(t),h-.05+.05*sin(t)) for t in np.linspace(0,pi/2,8)[1:]]+[(-w+.05+.05*cos(t),h-.05+.05*sin(t)) for t in np.linspace(pi/2,pi,8)]+[(-w,h-.05)];prism([(x,z+.010) for x,z in P],'y',-d,0,'darkoak',.007,seg=3,tint='#f2c79c')
    F=rr(-.165,.055,.030,.215,.03);prism(F,'y',-d-.003,-d+.004,'oat',.002,tint='#e9d3a4');frame(rr(-.175,.045,.040,.225,.038),F,'y',-d-.007,-d,'oak',.003)
    for i in range(5):x=-.13+i*.031;tube([(x,-d-.006,.062),(x,-d-.006,.208)],.0032,'oak',seg=8)
    c=(.115,-d,.165);lathe([(.040,0),(.045,.002),(.046,.007),(.041,.010),(.039,.006)],'brass',at=c,rot=(90,0,0),seg=36);lathe([(0,.003),(.040,.003)],'skin',at=c,rot=(90,0,0),seg=36,tint='#f6e6bd')
    for i in range(13):t=rad(-30+i*20);tube([(.115+.029*cos(t),-d-.0036,.165+.029*sin(t)),(.115+.035*cos(t),-d-.0036,.165+.035*sin(t))],.0009,'iron',seg=4)
    tube([(.115,-d-.0045,.165),(.097,-d-.0045,.189)],.0012,'glow',seg=5)
    for x in(.082,.148):lathe([(0,0),(.016,0),(.017,.004),(.015,.018),(.012,.021),(0,.021)],'darkoak',at=(x,-d,.082),rot=(90,0,0),seg=24)
    for x in(-.15,.15):box(x-.03,-d+.02,0,x+.03,-.02,.012,'darkoak',.003)
@item
def 窗边坐榻():    # 长 1.52，深 .54，高 .40（上面再放垫子）；前面三格，中间抽屉放毯子
    L=.76;D=.53;h=.385;box(-L+.02,-D+.05,0,L-.02,0,.07,'darkoak',.003)
    for x in(-L,L-.022):box(x,-D+.01,.0,x+.022,0,h,'cream',.004,grain=2)
    w=(2*L-.044-.008)/3
    for i in range(3):
        a=-L+.024+i*(w+.002)
        if i==1:box(a,-D,.085,a+w,-D+.022,.225,'cream',.005,grain=0);box(a,-D,.230,a+w,-D+.022,h-.006,'cream',.005,grain=0);[knob(a+w*q,-D,z) for q in(.25,.75) for z in(.155,.305)]
        else:panel(a,a+w,.085,h-.006,-D,'cream',.05,beads=.06);knob(a+(w-.03 if i==0 else .03),-D,.24)
    box(-L,-D+.02,.07,L,0,.085,'cream',.002)
    n=3;dw=(D+.025)/n
    for i in range(n):box(-L-.012,-D-.025+i*dw+.0006,h,L+.012,-D-.025+(i+1)*dw-.0006,h+.026,'oaktop',.005,grain=0)
@item
def 坐榻垫():     # 1.46 x .48，厚 .085，边上滚条
    blob((0,-.255,.045),(1.46,.49,.10),'ticking',p=9,puff=.16,n=26,tint='#fff8ea')
    for z in(.012,.078):tube([(x,y-.255,z) for x,y in rr(-.716,-.230,.716,.230,.05,6)],.0045,'mustard',cyc=True,seg=7)
    for x in(-.48,0,.48):lathe([(0,.004),(.010,.003),(.012,-.001)],'mustard',at=(x,-.255,.0935),seg=14)
@item
def 狗窝():       # 椭圆藤编，前面开一个低口；.88 x .68
    a,b=.43,.33
    for j in range(8):
        z=.018+j*.027
        def q(t):
            fr=max(0,-sin(t));lo=.085;top=1 if z<lo else 0;k=1+.05*(j/7);return(a*k*cos(t),b*k*sin(t))
        if z<.10:tube([(*q(t),z+.004*sin(t*22+j*pi)) for t in np.linspace(0,2*pi,90)[:-1]],.0155,'straw',cyc=True,seg=8,tint='#d9a866',var=.10)
        else:e=.62+.05*(j-3);tube([(*q(t),z+.004*sin(t*22+j*pi)) for t in np.linspace(-pi/2+e,3*pi/2-e,80)],[.006]+[.0155]*12+[.006],'straw',seg=8,tint='#d9a866',var=.10)
    for s in(-1,1):t=-pi/2+s*.60;k=1.02;tube([(a*k*cos(t-s*.10),b*k*sin(t-s*.10),.088),(a*1.03*cos(t),b*1.03*sin(t),.125),(a*1.045*cos(t+s*.16),b*1.045*sin(t+s*.16),.205),(a*1.05*cos(t+s*.34),b*1.05*sin(t+s*.34),.222)],.017,'straw',n=5,seg=9,tint='#cf9c5c')
    tube([(a*1.05*cos(t),b*1.05*sin(t),.224+.004*sin(t*30)) for t in np.linspace(-pi/2+.94,3*pi/2-.94,90)],.018,'straw',seg=9,tint='#cf9c5c')
    lathe([(0,.006),(.9,.006),(.96,.012)],'straw',seg=40,scale=(.42,.32,1),tint='#c99a5a')
@item
def 狗窝垫():      # 软垫，中间睡出一个窝
    n=34;V=[];F=[]
    for j in range(13):
        q=j/12
        for i in range(n):t=2*pi*i/n;r=q;z=.050+.055*sin(pi*min(1,q)**2.2)*1.0-.0*q+.006*noise.noise(Vector((cos(t)*q*4,sin(t)*q*4,1)));z=z if j<12 else .030;V.append((.385*r*cos(t),.285*r*sin(t),z))
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(12) for i in range(n)];obj(V,F,'oat',ang=180,tint='#f3e4c6',sub=1)
    def g(s,t):x=-.06+.40*(s-.5)+.02*sin(t*5);y=.0+.40*(t-.5)+.02*sin(s*4);q=math.hypot(x/.385,y/.285);z=.050+.055*sin(pi*min(1,q)**2.2)+.006*noise.noise(Vector((x/.385*4,y/.285*4,1)));return(x,y,z+.006+.004*abs(sin(s*8+t*3)))
    grid(g,28,28,'plaid',size=(.40,.46),solid=.005)
@item
def 骨头玩具():     # 布缝的骨头
    tube([(-.055,0,.022),(.055,0,.022)],[.020,.017,.020],'check',n=4,seg=14);[blob((s*.066,y,.024),(.046,.044,.044),'check',p=2,puff=0,n=9) for s in(-1,1) for y in(-.018,.018)];tube([(-.05,-.019,.030),(.05,-.017,.030)],.0014,'linen',seg=5)
@item
def 绳结玩具():
    for k,c in((0,'#f2e7cc'),(2.1,'#6f97a8'),(4.2,'#e0b25a')):tube([(-.11+.22*t,.011*cos(t*26+k),.018+.011*sin(t*26+k)) for t in np.linspace(0,1,70)],.0085,'linen',seg=7,tint=c)
    for s in(-1,1):
        tube([(s*.075+.020*cos(t)*.5,.021*sin(t),.020+.020*cos(t)) for t in np.linspace(0,2*pi,16)[:-1]],.011,'linen',cyc=True,seg=8,tint='#f2e7cc')
        for i in range(16):a=R.random()*7;tube([(s*.108,.007*cos(a),.018+.007*sin(a)),(s*.150,.022*cos(a),.016+.014*sin(a))],[.003,.0016],'linen',seg=5,tint=R.choice(['#f2e7cc','#6f97a8','#e0b25a']))
@item
def 书架():       # 1.00 x .30 x 2.00，五层
    W,D,H=.50,.30,2.0
    for x in(-W,W-.024):box(x,-D,0,x+.024,0,H-.03,'sage',.004,grain=2)
    for i in range(12):w=(2*W-.048)/12;box(-W+.024+i*w+.0006,-.014,.07,-W+.024+(i+1)*w-.0006,0,H-.03,'sage',.003,grain=2)
    for z in(.07,.46,.80,1.14,1.46,1.76):box(-W+.024,-D+.006,z,W-.024,-.012,z+.022,'oaktop',.004,grain=0)
    box(-W+.024,-D+.012,0,W-.024,-D+.03,.07,'sage',.003,grain=0);box(-W-.012,-D-.014,H-.035,W+.012,0,H-.015,'sage',.005,grain=0);box(-W-.024,-D-.026,H-.015,W+.024,0,H,'sage',.007,seg=3,grain=0)
    prism([(-W+.024,1.965),(-W+.024,1.915),(-.30,1.915),(-.22,1.935),(0,1.942),(.22,1.935),(.30,1.915),(W-.024,1.915),(W-.024,1.965)],'y',-D+.001,-D+.018,'sage',.004,grain=0)
@item
def 矮柜():       # 1.10 x .40 x .76，两扇门、两个抽屉
    W,D,H=.55,.40,.76;box(-W+.03,-D+.05,0,W-.03,-.02,.08,'darkoak',.003)
    for x in(-W,W-.022):box(x,-D+.016,.06,x+.022,0,H-.03,'blue',.004,grain=2)
    box(-W+.02,-D+.02,.08,W-.02,0,.10,'blue',.003);box(-W+.022,-.012,.1,W-.022,0,H-.03,'blue',.002,grain=0);box(-W+.022,-D+.018,.10,W-.022,-D+.024,H-.03,'darkoak',.001,tint='#8a7a72')
    for s in(-1,1):a,b=(-W+.006,-.0015) if s<0 else (.0015,W-.006);box(a,-D,.585,b,-D+.020,H-.036,'blue',.005,grain=0);knob((a+b)/2,-D,.655);panel(a,b,.085,.580,-D,'blue',.055,beads=.058);knob(s*.030,-D,.36);[hinge(s*(W-.008),-D,z) for z in(.17,.50)]
    for i in range(3):w=(D+.022)/3;box(-W-.014,-D-.022+i*w+.0006,H-.03,W+.014,-D-.022+(i+1)*w-.0006,H,'oaktop',.005,grain=0)
@item
def 蕨():        # 大盆蕨：陶盆
    r,h=.105,.17;potbody('terra',r,h);L=[]
    for i in range(30):
        a=i*2.4;l=R.uniform(.24,.38)*(1-.25*(i/30));up=R.uniform(.20,.34)*(1.25-.7*i/30*0-.5*(i/30));b=Vector((.03*cos(a),.03*sin(a),h*.9));P=[b,b+Vector((l*.35*cos(a),l*.35*sin(a),up*.85)),b+Vector((l*.75*cos(a),l*.75*sin(a),up*.9)),b+Vector((l*1.05*cos(a),l*1.05*sin(a),up*.55))];Q=sm(P,7);tube(Q,[.0024,.002,.0012],'leaf',seg=5,tint='#b5cf8c')
        for j in range(2,len(Q)):
            d=(Q[j]-Q[j-1]).normalized();sd=d.cross(Vector((0,0,1))).normalized();t=j/len(Q);w_=.062*sin(pi*min(1,t*.9+.12))**.7
            for s in(-1,1):L.append((Q[j],sd*s+d*.45+Vector((0,0,-.05)),w_,.013,.35,R.choice(['#ffffff','#e0f0c8','#c9e0a6','#f0ffd8'])));L.append((Q[j].lerp(Q[j-1],.5),sd*s+d*.45,w_*.96,.012,.35,R.choice(['#ffffff','#d6eab8','#bcd69a'])))
    leafs(L,'leaf',2)
@item
def 落地灯():      # 木柱，麻布灯罩，高 1.52
    lathe([(0,.004),(.130,.004),(.138,0),(.145,.004),(.143,.016),(.125,.026),(.040,.034),(.022,.05)],'oak',seg=40);lathe([(.018,.04),(.024,.08),(.014,.12),(.013,.55),(.020,.585),(.013,.62),(.012,1.13),(.019,1.15),(.011,1.17)],'oak',seg=24);tube([(0,0,1.16),(0,0,1.26)],.007,'brass')
    lathe([(0,1.235),(.016,1.235),(.016,1.262),(.028,1.275),(.034,1.30),(.026,1.33),(0,1.34)],'bulb',seg=20)
    lathe([(.205,1.20),(.150,1.50)],'纱_linen',seg=48,tint='#fff2d2');[lathe([(r-.002,z-.005),(r+.0025,z-.004),(r+.0025,z+.004),(r-.002,z+.005)],'mustard',seg=48) for r,z in((.205,1.204),(.150,1.497))]
    for i in range(3):a=rad(i*120);tube([(0,0,1.25),(.10*cos(a),.10*sin(a),1.235),(.196*cos(a),.196*sin(a),1.212)],.0022,'brass',n=3,seg=6)
    tube([(.03,-.02,1.235),(.032,-.021,1.10)],.0012,'brass',seg=5);lathe([(0,-.010),(.005,-.006),(.006,0),(0,.008)],'brass',at=(.032,-.021,1.09),seg=10)
@item
def 编织大地毯(素=0):   # 椭圆碎布编毯 2.10 x 1.40
    C_=['#e9dcbc','#5f8f98','#e9dcbc','#d2a24a','#c9785a','#e9dcbc','#3f6b78','#e9dcbc','#d2a24a'];a0=.36;n=15
    if 素:C_=['#e6d9bc']*15;C_[11]=C_[12]='#9fb08e'
    for i in range(n):
        r=.030+i*.0465;L=[]
        for k in range(140):
            t=2*pi*k/140;cx=a0*max(-1,min(1,cos(t)*3));L.append((cx+r*cos(t),r*sin(t),.0105))
        for h in range(3):tube([(x+.0105*cos(j*.62+h*2.09)*(-0),y,z) for j,(x,y,z) in enumerate(L)] if 0 else [(x*(1+(.0125*(h-1))/(abs(x)+r)),y*(1+(.0125*(h-1))/(r)),z+.0025*sin(j*.9+h*2.1)) for j,(x,y,z) in enumerate(L)],.0092,'linen',cyc=True,seg=6,flatk=.75,tint=C_[i%len(C_)],var=.03 if 素 else .08)
@item
def 门垫():
    prism(rr(-.36,-.44,.36,0,.03),'z',0,.0045,'straw',.0015,tint='#b98d54')      # 总高 8 毫米，门开过去碰不到
    L=[];g=random.Random(2)          # 一簇一簇的短毛，排得密；四边一圈蓝灰
    for i in range(64):
        for j in range(40):
            x=-.350+(i+.5)*.700/64+g.uniform(-.002,.002);y=-.432+(j+.5)*.424/40+g.uniform(-.002,.002);e=.030<min(.36-abs(x),.22-abs(y+.22))<.055;c='#8fa9b4' if e else g.choice(['#f4d8a4','#e6c68e','#fff0c4']);a=g.uniform(0,7);L.append(((x,y,.004),(cos(a)*3.6,sin(a)*3.6,1),.013,.009,.05,c))
    leafs(L,'dry',1)
@item
def 动_外套():     # 挂在木钉上的厚外套：挂点 z=0 在后领
    c='#6f8f84';dk='#56756c';n=56;m=34;V=[]
    def body(t,a):       # t 从领口到下摆
        L=.80*t;sh=min(1,L/.13);w=.072+.118*sin(sh*pi/2)+.030*t;d=.050+.020*sh+.022*t;z=-.022-.030*(1-math.sqrt(max(0,1-sh*sh*.97)))*1.6-L*.97
        f=1+.05*t*sin(a*6+1.)+.03*t*sin(a*11+2);ca,sa=cos(a),sin(a);p=2/2.5;return Vector((w*(abs(ca)**p)*(1 if ca>0 else -1)*f,-.072+d*(abs(sa)**p)*(1 if sa>0 else -1)*f,z))
    for j in range(m+1):
        for i in range(n):V.append(body(j/m,2*pi*i/n))
    obj(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m) for i in range(n)],'linen',ang=180,tint=c,solid=.006,fix=False)
    for s in(-1,1):
        tube([(s*.135,-.072,-.075),(s*.170,-.072,-.095),(s*.205,-.076,-.17),(s*.226,-.085,-.33),(s*.226,-.100,-.50),(s*.222,-.106,-.60)],[.018,.046,.054,.053,.050,.052],'linen',n=7,seg=22,flatk=.95,tint=c);tube([(s*.2225,-.1045,-.575),(s*.222,-.1062,-.604)],.0560,'linen',seg=22,tint=dk)
    # 翻领：一条宽带绕过脖子，前面两片
    def col(s,t):a=pi*(1+s);r=1+.22*t;return(.078*r*cos(a)*1.0,-.070+(.058*r)*-sin(a)*1.0*(1 if sin(a)>0 else 1),.012-.040*t-.050*max(0,-sin(a))*0)
    grid(lambda s,t:(lambda a:((.070+.026*t)*cos(a),-.072-(.052+.022*t)*sin(a),.010-.052*t-.012*max(0,sin(a))**1.5))( -.62*pi+ (s)*2.24*pi if 0 else -pi/2+.0+ s*2*pi),48,6,'linen',solid=.006,tint=dk)
    for s in(-1,1):       # 两片翻领，贴着身子
        for lo,hi,o in((0,1,.010),):grid(lambda u,v:tuple(body(.035+.20*v,-pi/2+s*((.01+.02*v)+u*(.95*(1-v)**.55*(1-.45*max(0,.35-v)/.35)+.02)))+Vector((0,-.010-.004*sin(pi*u),0))),12,14,'linen',solid=.007,tint=dk)
    P=[body(t,-pi/2)+Vector((.004,-.004,0)) for t in np.linspace(.22,1,14)];tube(P,.0032,'linen',seg=6,tint='#48655c')
    for t in(.34,.50,.66,.82):p=body(t,-pi/2);lathe([(0,0),(.011,0),(.012,.003),(.009,.005),(0,.004)],'darkoak',at=(p.x-.020,p.y-.003,p.z),rot=(88,0,0),seg=16)
    for s in(-1,1):grid(lambda u,v:tuple(body(.56+.16*v,-pi/2+s*(.48+.52*u))+Vector((0,-.006,0))),10,8,'linen',solid=.005,tint='#648479')
    tube([(-.012,-.018,-.01),(0,-.006,.016),(.012,-.018,-.01)],.003,'linen',n=4,seg=6,tint='#48655c')
@item
def 换鞋凳():      # .80 x .30 x .43，下面一层放鞋
    for x in(-.40,.372):
        for y in(-.30,-.030):box(x,y,0,x+.028,y+.030,.405,'oak',.004,grain=2)
        box(x+.004,-.275,.335,x+.024,-.025,.40,'oak',.004,grain=1)
    for y in(-.295,-.025):box(-.376,y,.345,.376,y+.018,.40,'oak',.004,grain=0)
    for i in range(3):box(-.425,-.318+i*.110+.0006,.405,.425,-.318+(i+1)*.110-.0006,.431,'oaktop',.006,grain=0)
    for i in range(5):box(-.385,-.285+i*.054,.135,.385,-.285+i*.054+.040,.150,'oak',.003,grain=0)
    for y in(-.29,-.028):box(-.376,y,.112,.376,y+.016,.136,'oak',.003,grain=0)
@item
def 拖鞋(色='#c9785a'):   # 一双，鞋头朝 -y
    for s in(-1,1):
        cx=s*.058;O=[];nn=28
        for i in range(nn):t=2*pi*i/nn;y=-.13*sin(t)-.13;w=.040+.008*sin(t)-.006*cos(2*t)*0;O.append((cx+w*cos(t)+s*-.004*sin(t),y))
        prism(O,'z',0,.014,'darkoak',.004,tint='#d8c0a0');prism([(cx+(x-cx)*.95,y*.985-.002) for x,y in O],'z',.014,.022,'oat',.003)
        V=[];m=12;k=10
        for j in range(k+1):
            q=j/k;y=-.262+.135*q;q2=max(0,1-(1-min(1,q/.42))**2)**.5;w=.046*max(.03,q2);hh_=max(.002,(.026+.036*q**.8)*q2)
            for i in range(m+1):t=pi*i/m;V.append((cx+w*cos(t)*1.02,y-.0*sin(t),.014+hh_*sin(t)**.8))
        obj(V,[(j*(m+1)+i,j*(m+1)+i+1,(j+1)*(m+1)+i+1,(j+1)*(m+1)+i) for j in range(k) for i in range(m)],'linen',ang=180,tint=色,solid=.006)
        tube([(cx+.047*cos(t),-.127,.014+.062*sin(t)**.8) for t in np.linspace(0.02,pi-.02,16)],.005,'oat',seg=8,tint='#fff0d4')
@item
def 动_长窗帘(h=1.50,w=.34,色='#ead09a'):    # 收起来的长帘：挂点 z=0，布环套在木杆上
    f=5
    def g(s,t):k=1-.10*sin(pi*min(1,t*1.15));a=.034*(.8+.35*t);return((s-.5)*w*k,a*(sin(2*pi*f*s+.5*sin(3*s))+.25*sin(2*pi*f*s*2+1+2*t)),-.045-t*h)
    grid(g,f*16+1,30,'纱_linen',size=(w*2.6,h),tint=色);grid(lambda s,t:tuple(np.array(g(s,.965+.03*t))+np.array([0,-.0015,0])),f*16+1,2,'纱_linen',size=(.02,.02),tint='#c9974a')
    for i in range(6):x=((i+.5)/6-.5)*w;lathe([(.017,-.004),(.021,-.004),(.0215,0),(.021,.004),(.017,.004),(.0165,0),(.017,-.004)],'oak',at=(x,0,0),rot=(0,90,0),seg=24);tube([(x,0,-.020),(x,g((i+.5)/6,0)[1]*.5,-.046)],.003,'linen',seg=5,tint=色)
@item
def 木窗帘杆(l=1.5):
    tube([(-l/2,0,0),(l/2,0,0)],.0135,'oak',seg=16);[lathe([(0,-.03),(.014,-.028),(.018,-.018),(.014,-.010),(.022,0),(.028,.014),(.022,.030),(0,.038)],'oak',at=(s*(l/2+.02),0,0),rot=(0,90*s,0),seg=20) for s in(-1,1)]
    for s in(-1,1):x=s*(l/2-.10);prism([(0,-.045),(-.012,-.045),(-.030,-.030),(-.082,-.026),(-.084,-.010),(-.076,-.002),(-.064,-.012),(-.05,-.012),(-.02,0),(-.012,.04),(0,.04)],'x',x-.009,x+.009,'oak',.003);CUR[-1].data.transform(Matrix.Translation((0,.073,0)))

@item
def 动_布罩吊灯():     # 挂点 z=0，往下 1.05：麻绳、木球、布灯罩
    lathe([(0,0),(.045,0),(.045,-.010),(.030,-.022),(.008,-.028)],'oak',seg=28);tube([(0,0,-.02),(0,0,-.74)],.0045,'straw',seg=8,tint='#e6c894');lathe([(0,-.735),(.014,-.738),(.026,-.752),(.030,-.768),(.026,-.784),(.014,-.796),(.012,-.812),(.020,-.822),(.020,-.852),(0,-.853)],'oak',seg=28)
    lathe([(.245,-1.05),(.244,-1.00),(.215,-.90),(.150,-.815),(.060,-.785)],'纱_linen',seg=56,sp=4,tint='#fff2d2');[lathe([(r-.002,z-.005),(r+.003,z-.004),(r+.003,z+.004),(r-.002,z+.005)],'mustard',seg=56) for r,z in((.245,-1.046),)]
    for i in range(8):a=i*pi/4;tube([(r*cos(a),r*sin(a),z) for r,z in((.060,-.787),(.150,-.817),(.215,-.902),(.2435,-1.0),(.2445,-1.045))],.0022,'brass',n=4,seg=6)
    lathe([(0,-.845),(.016,-.848),(.028,-.875),(.036,-.905),(.030,-.935),(0,-.948)],'bulb',seg=24)

@item
def 毛线篮():      # 藤篮里三团毛线、两根针
    FN['藤篮'](.34,.30,.16,0)
    for x,y,z,r,c in((-.07,.03,.12,.075,'#c9785a'),(.07,.05,.115,.070,'#e9dcbc'),(.015,-.065,.12,.066,'#5f8f98')):
        blob((x,y,z),(r*1.86,)*3,'linen',p=2,puff=0,n=10,tint=c)
        for i in range(7):
            e=Euler((R.uniform(0,7),R.uniform(0,7),0)).to_matrix()
            for o in(-.35,-.1,.15,.4):q=math.sqrt(1-o*o);tube([Vector((x,y,z))+e@Vector((r*q*cos(t),r*q*sin(t),r*o)) for t in np.linspace(0,2*pi,22)[:-1]],.0042,'linen',cyc=True,seg=5,tint=c,var=.12)
    for a,b in(((-.10,-.05,.10),(.08,.10,.34)),((.02,-.08,.10),(-.04,.12,.33))):tube([a,b],[.0024,.003],'pine',seg=8);blob(b,(.016,)*3,'mustard',p=2,puff=0,n=6)
@item
def 圆墩():       # 粗毛线织的圆墩，当脚凳，直径 .46，高 .34
    n=18
    for j in range(13):
        t=(j+.5)/13;a=-pi/2+pi*t;r=.235*max(.18,cos(a))**.42;z=.17+.165*sin(a)
        tube([(r*(1+.018*(1 if (i+j)%2 else -1))*cos(2*pi*i/56),r*(1+.018*(1 if (i+j)%2 else -1))*sin(2*pi*i/56),z) for i in range(56)],.0205,'linen',cyc=True,seg=8,tint='#dfc08a',var=.05)
    for r_,z_ in((.118,.327),(.082,.331),(.048,.333),(.018,.333)):tube([(r_*cos(2*pi*i/40),r_*sin(2*pi*i/40),z_+.002*sin(i*2.2)) for i in range(40)],.0205,'linen',cyc=True,seg=8,tint='#dfc08a',var=.05)
    lathe([(0,.338),(.02,.338)],'linen',tint='#dfc08a',seg=20);lathe([(0,.004),(.06,.004)],'linen',tint='#dfc08a',seg=20)
