"""Household vignettes anchored to the existing solid furniture, in metres."""
import math, random
from mesh import shade

ivory='ffebcb'
oak='996240'
dark='55382c'
brass='d4984d'
sea='477876'
rust='b5563c'
blue='4d7194'

def vessel(f,x,y,z,r,h,c,glaze=ivory):
    # Foot, flared belly, rolled lip and a recessed interior.
    profile=[(.46,.0),(.5,.14),(.98,.8),(1.,1.),(.93,1.),(.79,.7),(.39,.25),(0.,.25)]
    def at(i,t):
        radius,height=profile[i]
        return x+r*radius*math.cos(t),y+r*radius*math.sin(t),z+h*height
    for i,col in enumerate([c,c,glaze,glaze,c,shade(c,.85),shade(c,.78)]):
        for j in range(24):
            u,v=math.tau*j/24,math.tau*(j+1)/24
            f.q(at(i,u),at(i,v),at(i+1,v),at(i+1,u),col)

def mug(f,x,y,c):
    f.rod((x,y,0),(x,y,.122),.056,c,.071,18)
    f.rod((x,y,.122),(x,y,.127),.073,ivory,n=18)
    f.rod((x,y,.127),(x,y,.128),.062,'5e3424',n=18)
    def arc(t):return x+.06+.049*math.sin(t),y,.068+.043*math.cos(t)
    for j in range(10):f.rod(arc(j*.315),arc((j+1)*.315),.01,c)

def cloth(f,x,y,h,w,d,c):
    f.b(x,y,h+.009,w,d,.018,c)
    for side in (-1,1):
        for u in (.034,.056):
            f.b(x+side*(w/2-u),y,h+.019,.01,d,.002,ivory)
        for j in range(19):
            a=x+w*((j+.5)/19-.5)
            f.rod((a,y+side*d/2,h+.01),(a+.003,y+side*(d/2+.025),h+.004),.0035,c,n=4)

def linen_press(f,w,tint,k):
    # Two panel doors and an open hutch. Identical solid core to the old shelf.
    f.b(0,0,1.12,w,.48,2.24,oak,True)
    f.b(0,.25,1.52,w-.10,.032,1.30,dark)
    for side in (-1,1):
        x=side*.355
        f.b(x,.283,.468,.685,.083,.746,tint)
        f.b(x,.333,.468,.559,.026,.62,shade(tint,.78))
        f.b(x,.351,.468,.516,.016,.576,shade(tint,1.09))
        f.ball(side*.095,.387,.68,.035,brass,n=10)
        f.b(side*.718,.316,1.53,.078,.31,1.41,oak)
    for z in (.065,.877,1.54,2.218):
        f.b(0,.281,z,w+.042,.39,.068,'bf8757')
        f.b(0,.469,z,.98*w,.024,.024,ivory)
    r=random.Random(k)
    side=r.choice([-1,1])
    for i,c in enumerate([blue,ivory,tint,ivory]):
        a=f.sub(.335*side+r.uniform(-.025,.025),.377,.914+.081*i,r.uniform(-.04,.04))
        a.b(0,0,.04,.496,.213,.079,c)
        a.rod((-.238,.094,.04),(.238,.094,.04),.039,c,n=10)
        a.b(.159,.135,.04,.018,.007,.054,oak)
    for i in range(3):
        vessel(f,-.36*side,.39,.913+.064*i,.125,.098,ivory,tint)
    for i in range(r.randint(4,7)):
        x=side*(.615-.101*i)
        h=r.uniform(.224,.363)
        c=r.choice([rust,sea,blue,oak,brass])
        f.b(x,.358,1.574+h/2,.09,.17,h,c)
        for t in (.039,h-.042):f.b(x,.445,1.574+t,.089,.005,.011,brass)
    # One keep-sake model boat.
    a=f.sub(-side*.33,.38,1.575)
    a.ball(0,0,.051,.18,oak,.42,.32,12)
    a.rod((0,0,.05),(0,0,.407),.009,brass)
    for s in [-1,1]:
        v=[(.012*s,0,.128),(.149*s,0,.128),(.012*s,0,.37 if s>0 else .32)]
        a.tri(*v,ivory if s>0 else tint)
        a.tri(*v[::-1],ivory if s>0 else tint)

def domestic_table(f,k,paint,accent):
    r=random.Random(107*k)
    c=r.choice([sea,blue,rust,paint])
    s=r.choice([-1,1])
    a=f.sub(s*r.uniform(.115,.19),.048,.842,r.uniform(-.14,.14))
    cloth(a,0,0,0,.87,.597,shade(c,1.1))
    a=a.sub(0,0,.019)
    b=f.sub(-s*.55,-.11,.842,r.uniform(-.22,.22))
    kind=k%5
    if kind==0: # Breakfast
        vessel(a,-.154,0,0,.197,.042,ivory,c)
        for i in range(2):
            q=a.sub(-.158,.012,.039+i*.035,i*.45-.21)
            q.b(0,0,.015,.143,.181,.03,'b56b32')
            q.b(0,0,.031,.12,.162,.005,'ffda89')
        mug(a,.181,.086,ivory)
        b.rod((0,0,0),(0,0,.155),.076,'994941',n=16)
        b.rod((0,0,.15),(0,0,.18),.082,ivory,n=16)
    elif kind==1: # Mending
        a.b(-.15,.03,.019,.33,.33,.038,'dfbd80')
        a.b(-.106,.048,.044,.182,.137,.014,c,rot=.12)
        for i in range(6):a.b(-.186+i*.029,.093,.054,.014,.006,.004,ivory)
        for j,hue in enumerate([rust,ivory,c]):
            x=.114+.109*j;y=.14-.101*j
            a.rod((x,y,0),(x,y,.147),.026,oak)
            a.rod((x,y,.026),(x,y,.12),.052,hue,n=14)
            for z in (.016,.119):a.rod((x,y,z),(x,y,z+.015),.056,brass,n=14)
        mug(b,0,0,c)
    elif kind==2: # Tea with a visitor
        a.ball(-.06,-.066,.126,.138,c,1,.86,16)
        a.rod((-.06,-.066,.223),(-.06,-.066,.253),.094,ivory,.068,16)
        a.ball(-.06,-.066,.268,.032,c)
        a.rod((.012,-.065,.105),(.156,-.066,.215),.061,c,.029,10)
        for j in range(12):
            def handle(t):return (-.156-.089*math.sin(t),-.066,.132+.087*math.cos(t))
            a.rod(handle(j*.262),handle((j+1)*.262),.014,c)
        mug(a,.229,.118,ivory)
        mug(a,-.255,.175,ivory)
        b.b(0,0,.029,.254,.334,.058,dark)
        b.b(.008,0,.029,.248,.321,.036,ivory)
    elif kind==3: # Fruit and the knife used to cut it
        vessel(a,-.12,.0,0,.192,.116,ivory,blue)
        for j in range(6):
            t=j*2.4;x=-.12+.106*math.cos(t);y=.106*math.sin(t);z=.156+(j//3)*.097
            a.ball(x,y,z,.074,r.choice(['eba038','d86938','c34734']),1,.95,12)
            a.rod((x,y,z+.061),(x+.012,y,z+.099),.006,dark)
            a.ball(x+.032,y,z+.081,.031,'628439',.56,.13,8)
        a.b(.228,0,.014,.251,.398,.026,oak)
        a.b(.19,0,.035,.045,.164,.018,'d4dddd')
        a.b(.19,.12,.042,.037,.114,.033,dark)
        mug(b,0,0,ivory)
    else: # Half-played draughts
        a.b(0,0,.018,.48,.48,.036,oak)
        for i in range(8):
            for j in range(8):
                x=(i-3.5)*.055;y=(j-3.5)*.055
                a.b(x,y,.038,.054,.054,.004,ivory if (i+j)%2 else dark)
                if (i+j)%2==0 and r.random()<.40:
                    a.rod((x,y,.04),(x,y,.062),.022,rust if j<4 else 'f2c063',n=10)
        mug(b,0,.014,ivory)
        for i in range(3):b.rod((.118,.113,.021*i),(.118,.113,.021*(i+1)),.023,rust,n=10)
