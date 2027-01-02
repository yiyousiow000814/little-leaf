"""Station row. Only the shopfront, visible displays and street furniture."""
from math import pi,tau,cos,sin
from mesh import shade
from trades_stock import (seat,chair,wood,oak,brass,cream,iron,green,gold,pink,red,blue,
                          rod,disk,face,rim,bloom,bucket,leaf)


def on_grade(f,x,y,z,a=0):
    return f.sub(x,y,z(*f.at(x,y)[:2])-f.h,a)


def dial(t,r,style=0):
    # Enamel behind a rolled bezel. Ten past ten; the counter clocks run fast.
    large=r>.5
    count=48 if large else 14
    face(t,0,0,0,r,.152 if large else .047,'886334',count)
    face(t,0,.043*r,0,r*.961,.053*r,'d8ae52',count)
    face(t.sub(0,0,key='PorchLight') if large else t,0,.067*r,0,.851*r,.033*r,'ffefcb',count)
    if large:
        rim(t,0,.053,0,.911,'d8ae52',.069,42,True)
        rim(t,0,.054,0,.829,iron,.016,42,True)
        for i in range(60):
            a=i*tau/60
            b=.623 if i%5==0 else .754
            rod(t,(b*sin(a),.082,b*cos(a)),(.803*sin(a),.082,.803*cos(a)),.027 if i%5==0 else .008,iron,5)
    elif style:
        for i in range(4):
            a=i*pi/2
            t.ball(.62*r*sin(a),.084*r,.62*r*cos(a),.056*r,iron,.533,1,4)
    for j,a in enumerate([-.919 if style!=2 else 1.07,1.362 if style==1 else 1.047]):
        length=(.483+.208*j)*r
        t.rod((0,r*.116,0),(length*sin(a),r*.116,length*cos(a)),r*.042,iron,.017*r,6)
    face(t,0,r*.181,0,r*.064,.09*r,brass,10)


def clockmaker(f):
    face(f,0,.054,4.6,1.047,.067,'4d392b',48)
    dial(f.sub(0,.168,4.6),1.)
    f.b(0,.131,2.671,2.787,.169,.416,'19392f')
    f.b(0,.161,2.884,2.861,.193,.044,'ad7d37')
    for i in [-2,-1,1,2]:
        t=f.sub(i*.549,.237,2.686)
        rim(t,0,0,0,.103,'d8ae52',.036,18,True)
        for j in range(12):
            a=j*pi/6
            rod(t,(.102*cos(a),0,.102*sin(a)),(.167*cos(a),0,.167*sin(a)),.022,'d8ae52',5)
    dial(f.sub(0,.259,2.68),.168,2)
    rim(f,0,.244,2.869,.042,brass,.011,10,True)
    # Twelve mantel clocks on three green baize steps. The display
    # narrows towards the door to leave the angled reveals unobstructed.
    for j in range(3):
        z=.619+.407*j
        t=f.sub(1.974,-.648-.372*j,z)
        t.b(0,0,-.5*(z+.157),1.498,.369,z-.157,'294535')
        t.b(0,0,-.089,1.568,.367,.159,'1f4038')
        t.b(0,0,-.019,1.583,.37,.032,'426654')
        for i in range(4):
            u=t.sub(.375*(i-1.5),.024)
            h=.286+.058*sin(3*i+1.43*j)
            c=['714032','bb8636','40565b','974234','795648'][(i+j*3)%5]
            u.b(0,0,.036,.298,.158,.052,'482f25')
            u.b(0,0,h*.5+.019,.251,.123,h,c)
            if (i+j)%2:face(u,0,.061,h-.041,.127,.123,c)
            else:u.b(0,0,h+.023,.283,.154,.044,shade(c,1.18))
            dial(u.sub(0,.081,h*.542+.038),.103,1)
    t=f.sub(-2.011,-.806,.95)
    for x in (-.656,.656):
        for y in (-.29,.29):t.b(x,y,-.557,.091,.094,.789,'58331d')
    t.b(0,0,-.034,1.481,.725,.069,'4a2e20')
    for x in [-.488,0,.488]:
        t.b(x,0,-.154,.482,.671,.154,'60412a')
        face(t,x,.356,-.153,.022,.042,brass,9)
    t.b(0,.024,.007,.657,.457,.011,cream)
    for i in range(7):
        x=.183*sin(i*1.71);y=.114*cos(i*5.661)
        disk(t,x,y,.013,.022+.007*i,.009,brass)
        disk(t,x,y,.022,.014,.004,iron,8)
    disk(t,.273,-.153,.013,.078,.013,cream,15)
    rim(t,.273,-.153,.028,.074,oak,.006,15)
    for x in (.245,.299):
        rod(t,(x-.01,-.134,.033),(x+.016,-.168,.034),.006,iron,6)
        disk(t,x-.01,-.134,.029,.011,.009,iron,8)
    dial(t.sub(.519,.143,.129),.117,2)
    disk(t,.519,.12,0,.089,.03,wood)
    rod(t,(-.285,.143,.017),(-.443,.212,.203),.014,wood)
    rim(t,-.473,.213,.237,.059,brass,.009,14,True)
    disk(t,-.516,-.161,0,.117,.028,brass)
    rod(t,(-.516,-.161,.026),(-.516,-.161,.444),.015,brass)
    rod(t,(-.516,-.161,.444),(-.274,-.038,.473),.016,brass)
    t.rod((-.274,-.038,.358),(-.274,-.038,.483),.148,'317159',.059,16)
    disk(t.sub(0,0,key='PorchLight'),-.274,-.038,.348,.114,.019,cream,16)
    for i in [-1,0,1]:
        p=f.sub(i*1.848,-1.296,2.254)
        rod(p,(0,0,.049),(0,0,.618),.011,brass)
        p.rod((0,0,0),(0,0,.137),.168,'2d5846',.061,14)
        p.sub(0,0,key='PorchLight').ball(0,0,0,.085,cream,1,.81,8)


def wisteria(f):
    # Rooted on the recessed upper facade, leaving a gap over each pane.
    t=f.sub(0,-2.16)
    pts=[(3.27,0,3.479),(3.172,.014,4.44),(2.843,.08,5.101),
         (2.958,.123,5.694),(1.71,.183,5.905),(.361,.09,5.744),
         (-.522,.038,5.922),(-1.873,.137,5.814),(-3.232,.011,5.564)]
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        t.rod(a,b,.052-.004*j,'71533d',.048-.004*j,7)
        for i in range(9):
            k=j*9+i
            u=i/9
            q=t.sub(*(a[d]*(1-u)+b[d]*u for d in range(3)))
            for r in range(7):
                angle=r*2.4+sin(k*.76)
                end=(.196*cos(angle),.124+.131*sin(k+r),.204*sin(angle))
                leaf(q,(0,0,0),end,.274,['598246','78a152','739349'][k%3])
            if j>=2 and i in [1,5,7]:
                h=.33+.162*sin(7*k)
                rod(q,(0,.021,0),(.02,.193,-h),.006,'647c42',4)
                for r in range(11):
                    w=r/11
                    radius=.049*(1-.674*w)
                    q.ball(radius*sin(2.4*r),.044+.154*w+radius*cos(2.4*r),-h*w,
                           radius,['ab79ad','bea0d0','9769aa'][r%3],1,1.261,5)


def florist(f,z):
    for s in (-1,1):
        t=on_grade(f,2.375*s,.421,z)
        t.b(0,0,.108,2.039,.481,.217,wood)
        for j in range(3):t.b(0,.239,j*.077+.037,2.047,.029,.071,shade(oak,1-.05*j))
        for row in range(2):
            for j in range(3):
                seed=row*3+j+(3 if s>0 else 0)
                x=2.375*s+(j-1)*.643
                # Bounded to 1.25 m from the surveyed wall, highest stems at rear.
                p=t.sub(x-2.375*s,0,.219) if row==0 else on_grade(f,x,.967,z)
                bucket(p,['ffdaca','e6b638','bc7eac','e15f4c','fff2df','7398ce'][seed%6],seed)
        for j in range(3):
            t=f.sub(s*2.379,-.567-j*.563)
            h=.36+.316*j
            t.b(0,0,h*.5,1.726,.561,h,wood)
            for a in range(3):
                p=t.sub((a-1)*.495,0,h)
                p.rod((0,0,0),(0,0,.249),.121,'ae6646',.168,11)
                disk(p,0,0,.218,.184,.051,'c97954')
                for k in range(9):
                    b=k*2.4
                    leaf(p,(0,0,.211),(.209*cos(b),.196*sin(b),.393+.154*cos(4*b)),.303,'628440')
                if a!=j:bloom(p,0,.014,.446,.096,[pink,gold,'a886c3'][a])
        t=f.sub(s*2.316,-1.576)
        rod(t,(0,0,2.535),(0,0,3.372),.013,brass)
        t.sub(0,0,key='PorchLight').ball(0,0,2.488,.148,'ffe6c0',1,1.161,10)
    f.sub(0,0,key='PorchLight').ball(0,-1.519,2.566,.151,'fff0ce',1,1.119,12)
    rod(f,(0,-1.519,2.691),(0,-1.519,3.369),.013,brass)
    # Three ordinary iron florets crown the arch, sized for a doorway.
    for i,c in enumerate(['fff4d9',pink,'aa80b5']):
        x=.261*(i-1);h=2.791 if i!=1 else 2.921
        rod(f,(x*.88,.068,2.647),(x,.094,h),.019,'527967')
        bloom(f,x,.108,h,.115 if i!=1 else .161,c)
    t=f.sub(-3.238,.563,2.542,pi/2)
    rod(t,(-.58,0,.292),(.298,0,.292),.019,iron)
    face(t,0,.028,0,.253,.056,'45665d',24)
    for s in [-1,1]:
        u=t.sub(0,0,0,pi if s<0 else 0)
        face(u,0,.038,0,.226,.019,cream,22)
        bloom(u,0,.053,0,.176,pink,6)
        rod(t,(s*.109,0,.222),(s*.109,0,.298),.013,iron)
    wisteria(f)


def joiner(f,z):
    # Pegged brackets carry the small tiled hood and the vermilion chair.
    for s in [-1,1]:
        x=2.012*s
        rod(f,(x,0,2.562),(x,.969,2.976),.071,oak)
        f.b(x,.501,2.957,.137,1.047,.134,wood)
        f.b(x,1.052,2.953,.078,.092,.093,oak)
    f.b(0,.548,2.998,4.619,1.062,.097,wood)
    for j in range(4):
        for i in range(19):
            x=(i-9)*.242
            y=.058+j*.262
            h=3.106-.024*j
            f.q((x-.123,y,h),(x+.123,y,h),(x+.123,y+.271,h-.017),(x-.123,y+.271,h-.017),
                shade('ae5038',.961+.091*sin(i*2.37+j*5.1)))
            rod(f,(x-.121,y,h),(x-.121,y+.269,h-.021),.023,'c26145',5)
    chair(f.sub(0,.581,3.075),'c8502f',1.05)
    # Low turned stools for children, and a worn oak bench for passers-by.
    t=on_grade(f,-2.8,.724,z)
    seat(t,1.193,.463,'977049')
    for x in [-.534,.534]:rod(t,(x,-.166,.352),(x,-.241,1.004),.033,wood)
    t.b(0,-.233,.991,1.171,.068,.091,wood)
    for j in range(11):
        x=(j-5)*.089
        rod(t,(x,-.169,.442),(x,-.239,.98),.014,oak)
    for j in range(3):
        q=on_grade(f,2.79+.386*j,.701+.046*sin(4*j),z)
        h=[.422,.337,.497][j]
        disk(q,0,0,h-.054,.171,.053,[oak,red,green][j],18)
        for n in range(3):
            a=tau*n/3
            rod(q,(.159*cos(a),.159*sin(a),-.062),(.112*cos(a),.112*sin(a),h-.041),.021,wood)
    for i,(x,y,c) in enumerate([(-2.61,-1.441,wood),(-1.339,-2.071,'79573e'),(2.319,-1.947,oak)]):
        chair(f.sub(x,y,0,.134*sin(i+3)),c,1.02,[0,2,3][i])
        t=f.sub((i-1)*1.847,-1.813,2.458)
        rod(t,(0,0,.1),(0,0,.417),.011,wood)
        t.sub(0,0,key='PorchLight').ball(0,0,0,.194,cream,1,1.129,11)
        for s in [-1,1]:disk(t,0,0,s*.186-.021,.11,.041,oak)
    t=f.sub(3.269,.557,2.382,pi/2)
    rod(t,(-.55,0,.308),(.281,0,.308),.022,wood)
    t.b(0,0,0,.478,.081,.427,wood)
    for x in (-.112,.112):
        t.b(x,0,.252,.029,.029,.138,oak)
        t.b(x,0,-.097,.033,.092,.114,cream)
    t.b(0,0,-.032,.273,.094,.042,cream)
    t.b(-.111,0,.039,.035,.094,.152,cream)
    for h in [.064,.124]:t.b(-.052,0,h,.144,.094,.029,cream)
