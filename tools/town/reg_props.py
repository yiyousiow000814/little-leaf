"""Small working equipment not shared with the inland street kit."""
from math import sin, cos, tau, pi
from random import Random
from mesh import Frame,shade
import things

rotors={}
WOOD,IRON,LINEN,BRASS='926342','40545b','f7e7bd','ca914b'

def mill(f,k,s,rng):
    # Real shaft through the bearing. The canvas narrows towards the hub.
    n={'windmill':4,'windmill_c':6,'windmill_b':5}[k]
    r=2.42*s
    h=4.56*s
    q=f.sub(0,0,key='Timber')
    for side in [-1,1]:
        for sign in [-1,1]:
            q.rod((side*.86*s,sign*.81*s,-.85),(side*.23,sign*.23,h),.118,WOOD,.079)
            for j in range(3):
                w=.85-.22*j
                q.rod((w*s*sign,side*w*s,h*j/3),(-(w-.22)*s*sign,side*(w-.22)*s,h*(j+1)/3),.059,shade(WOOD,.84))
    q.b(0,0,h-.41,1.26,1.41,.16,WOOD)
    q.rod((0,-.67,h),(0,.88,h),.285,IRON,.211,12)
    q.rod((0,.56,h),(0,.63,h),.29,BRASS,n=14)
    name='Sails_'+str(len(rotors))
    wheel=q.sub(0,.86,h,key=name)
    rotors[name]=[wheel.x,wheel.h,wheel.y,-f.s,f.c,rng.uniform(.42,.68)/s]
    color=rng.choice([LINEN,'e2c994','f7e5c3','d1e0cf'])
    phase=rng.random()
    for i in range(n):
        a=tau*i/n+phase
        def point(d,l=0,y=0):
            return ((d*cos(a)-l*sin(a))*r,y,(d*sin(a)+l*cos(a))*r)
        wheel.rod(point(0),point(1),.053,WOOD,.029)
        for j in range(4):
            d=.22+.183*j
            e=d+.181
            w=.047+d*.106
            wheel.q(point(d),point(d,w,.092),point(e,w+.018,.092),point(e),color if j!=2 else shade(color,.928))
            wheel.rod(point(d),point(d,w+.012,.1),.017,WOOD,n=4)
    wheel.rod((0,-.05,0),(0,.155,0),.23,BRASS,.115,12)

def fixture(p,f):
    k=p['kind']
    rng=Random(round(f.x*100)+round(f.y*100)*173)
    s=p.get('scale',1.)
    if k.startswith('windmill'):
        mill(f,k,s,rng)
    elif k=='hammock':
        for side in [-1,1]:
            f.rod((side*1.88,0,-.45),(side*2.04,0,1.71),.085,WOOD,.059)
            for n in range(-2,3):
                f.rod((side*2,0,1.55),(side*1.49,n*.196,1.12),.012,'ba964b')
        for i in range(-7,7):
            for j in range(-4,4):
                def at(a,b):return (a*1.49/7,b*.098,.5+.62*(a/7)**2+.12*(b/4)**2*(1-(a/7)**2))
                f.q(at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1),[LINEN,'339787','c66645',LINEN][j%4])
    elif k=='husk':
        for i in range(50):
            a=i*2.4
            d=1.55*(i/50)**.5
            x,y=cos(a)*d,sin(a)*d
            f.ball(x,y,.082+.49*(1-d/1.56),.22,rng.choice(['b77239','c49551','905333']),.77,.8)
    elif k=='solarrow':
        for x in range(-7,8,2):
            f.rod((x,0,-1.5),(x,0,1.2),.081,IRON)
            for j in range(2):
                y=j*1.83-1.83
                def a(t,b,d=0):return (x+t,y+b,1.2-(y+b)*.28+d)
                f.q(a(-.98,0),a(.98,0),a(.98,1.8),a(-.98,1.8),'385b7e')
                for t in [-.98,0,.98]:
                    f.rod(a(t,0),a(t,1.8),.026,'9ba8b4',n=4)
                for b in [0,.6,1.2,1.8]:
                    f.rod(a(-.98,b),a(.98,b),.015,'99b0c3',n=4)
    elif k=='desks':
        for x in [-2,-1,0,1,2]:
            for y in [-1.28,0,1.28]:
                f.b(x,y,.62,.81,.48,.063,'c7925e')
                f.b(x,y+.47,.35,.42,.35,.06,WOOD)
                for i in [-.32,.32]:
                    f.b(x+i,y,.3,.066,.35,.6,WOOD)
                    f.b(x+i*.45,y+.47,.17,.06,.25,.34,WOOD)
    elif k=='plank':
        for i in range(5):f.b((i-2)*.228,0,.062,.218,4.54,.13,shade(WOOD,.9+i*.044))
    elif k=='pondpump':
        f.b(0,0,.13,3.05,2.85,.33,'a3a494')
        f.rod((-1,0,.74),(.92,0,.74),.49,'50857e',n=14)
        for x in [-.93,-.63,-.33,.46,.81]:f.rod((x,0,.74),(x+.066,0,.74),.52,IRON,n=14)
        for i in [-1,1]:
            f.rod((i*.8,0,.74),(i*1.81,0,.74),.18,IRON)
            f.rod((i*1.81,0,.74),(i*1.81,0,-.46),.18,IRON)
    elif k=='sluice':
        for i in [-1,1]:f.b(0,i*1.42,.37,.28,.23,1.93,WOOD)
        for i in range(6):f.b(0,0,.16*i,.12,2.85,.154,shade(WOOD,.84+i*.042))
        f.rod((0,0,.72),(0,0,1.45),.068,IRON)
        things.ring(f.sub(0,0,1.46),.24,.204,'b44834')
    elif k=='redrock':
        for i in range(4):
            q=f.sub(rng.uniform(-1.4,1.4)*s,rng.uniform(-1.2,1.2)*s)
            h=s*rng.uniform(.7,1.89)
            for j in range(4):
                u=(1-j*.092)*s
                q.rod((0,0,h*j*.28-.22),(.042,0,h*(j+1)*.28-.19),u,['8b473c','b76346','be714d','ce865a'][j],u*.894,n=7)
    elif k in ('woodpile','logs2','log','logs_s'):
        for j in range(4):
            for i in range(5-j):
                y=(i+j*.5-2)*.255
                a=rng.uniform(.72,.96)
                z=.12+j*.223
                f.rod((-a,y,z),(a,y,z),.127,shade(WOOD,rng.uniform(.57,.94)))
                for side in (-1,1):f.rod((side*a,y,z),(side*(a+.01),y,z),.102,'d8ab6f')
        if k=='logs_s':f.ball(0,0,.92,.98,'e2eff4',.41,.13)
    elif k=='kilnd':
        f.rod((0,0,-.18),(0,0,.93),1.65,'ae5639',1.37,n=16)
        f.rod((0,0,.93),(0,0,1.57),1.37,'c57348',.46,n=16)
        f.rod((0,0,1.57),(0,0,2.38),.45,'985342',.31,n=12)
        f.rod((0,0,2.38),(0,0,2.39),.23,'402938',n=12)
        f.b(0,1.51,.32,.86,.32,.62,'401f21')
        f.rod((0,1.21,.58),(0,1.63,.58),.43,'401f21',n=14)
    elif k=='menhir':
        f.rod((0,0,-.27),(.2,0,1.99),.926,'928a7a',.39)
        f.rod((.2,0,1.99),(.16,0,2.17),.39,'bab2a0',.14)
    else:return False
    return True
