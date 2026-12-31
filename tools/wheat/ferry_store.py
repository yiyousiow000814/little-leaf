"""Dukou shop 11209 and landing hall 2001. Coordinates relative to front door."""
from loom import *
shop=Frame(10094.94,8619.2,51.51,-1.624625)
hall=Frame(10090.54,8643.53,50.89,-1.408586)
oak='7b5d45'
def beam():return shade(oak,rng.uniform(.922,1.057))

def counter(f):
    # Both skins are cut at the same sill, head and jambs.
    for outside in [True,False]:
        z,top,lo,end,key=(0,3.15,.12,6.65,'daub') if outside else (-.394,2.63,.01,6.26,'extra')
        a=f.sub(0,0,key=key)
        def panel(x,b,y,t):
            a.q((x,z,y),(b,z,y),(b,z,t),(x,z,t),'dcc79c' if outside else 'd6c9b5')
        panel(-6.65 if outside else -6.26,end,2.24,top)
        panel(-6.65 if outside else -6.26,1.59,2.14,2.24)
        panel(.51,1.59,lo,2.14)
        panel(1.59,end,lo,.84)
        panel(3.59,4.16,.84,2.24)
        panel(6.16,end,.84,2.24)
    for x in [-6.58,-4.01,-1.63,-.63,.66,1.5,3.86,6.45]:
        f.b(x,.023,1.608,.128,.071,2.983,beam())
    for x in [2.59,5.16]:
        for d in [-1,1]:f.b(x+d*.968,-.171,1.54,.064,.49,1.4,beam())
        f.b(x,-.168,2.218,2.133,.479,.096,beam())
        f.b(x,-.139,.812,2.148,.67,.093,beam())
        for j in range(6):
            u=x+(j-2.5)*.257
            r=rng.uniform(.075,.103)
            h=.98+rng.random()*.18
            f.rod((u,-.101,.86),(u,-.101,h),r,['d8aa63','6f6546','613e36','938245','89544d','826052','6e5349'][(j+round(x))%7],n=14)
            f.rod((u,-.101,h),(u,-.101,h+.034),r+.005,honey,n=14)
        for i in range(4):
            h=.651+.39*i
            f.b(x,-2.34,h,1.956,.323,.061,beam())
            for j in range(9):
                u=x+(j-4)*.21
                cap=h+.189+rng.random()*.15
                f.rod((u,-2.36,h),(u,-2.36,cap),.087,['836043','694b3d','73594a','577271','96824d','675345','987459'][(j+3*i)%7],n=10)
                f.rod((u,-2.36,cap),(u,-2.36,cap+.035),.092,'cda66c',n=10)
        for sign in [-1,1]:f.b(x+sign*.978,-2.34,1.08,.065,.347,2.16,wood)
    for x in [1.998,3.745,5.76]:
        f.rod((x,-1.1,2.626),(x,-1.1,2.015),.012,rim)
        f.rod((x,-1.1,2.126),(x,-1.1,2.018),.045,oak,.137,16)
        f.sub(0,0,key='glow').ball(x,-1.1,1.949,.105,'ffecbc',1,1.23,12)
    for x in [1.4,3.86,6.52]:
        f.rod((x,.052,1.44),(x,1.342,2.169),.025,oak)
    for i in range(15):
        col=['eee4cf','7f9a92'][i%2]
        def cloth(t,u):
            return (1.35+.35*(i+t),1.35*u,2.49-.304*u-.064*sin(pi*u))
        def hem(t):
            x,z,y=cloth(t,1)
            return x,z+.009,y-.039-.136*sin(pi*t)
        for j in range(8):
            u,v=j/8,(j+1)/8
            f.q(cloth(0,u),cloth(1,u),cloth(1,v),cloth(0,v),col)
            f.q(cloth(u,1),cloth(v,1),hem(v),hem(u),col)

def window_boxes(f):
    for x in [-5.32,-2.66]:
        f.b(x,.172,.714,1.257,.268,.194,beam())
        f.b(x,.175,.794,1.29,.288,.031,honey)
        for i in range(23):
            u=x+rng.uniform(-.575,.575)
            z=rng.uniform(.104,.273)
            y=.845+rng.uniform(0,.148)
            f.ball(u,z,y-.059,.086,rng.choice(['536843','678149','819451']),1,1.1,7)
            if i%2:f.ball(u,z,y+.03,.043,rng.choice(['fff4c8','f3d5ce','c48583']),1,.82,8)
    for j in range(40):
        def ring(k):return -3.99+.272*cos(tau*k/40),.158,1.555+.272*sin(tau*k/40)
        f.rod(ring(j),ring(j+1),.072,'ba5b49' if j%10<7 else 'f2e4c5',n=10)
        for b in range(5):
            def coil(k):return -1.174+.178*cos(tau*k/40),.077+.016*b,1.491+.23*sin(tau*k/40)
            f.rod(coil(j),coil(j+1),.013,honey,n=6)

def landing(f):
    # Gable timbers stop against the rafters, clear of the attic light.
    for x in [-3.26,-1.68,-.612,.612,1.68,3.26]:
        h=4.382-abs(x)
        f.b(5.427,x-4.5,5.733+.5*h,.067,.108,h,beam())
    for sign in [-1,1]:
        f.rod((5.432,-4.5+sign*4.39,5.738),(5.432,-4.5+sign*.029,10.095),.065,beam(),n=4)
    f.b(5.43,-4.5,7.233,.071,5.811,.101,beam())
    f.b(5.43,-4.5,5.776,.069,8.871,.078,beam())
    for x in [-5.31,-2.892,-2.286,0,2.313,3.21,4.862,5.31]:
        f.b(x,.023,2.875,.143,.076,5.514,beam())
    for x in [-5.3,-2.892,0,2.313,5.3]:
        f.rod((x,.053,2.066),(x,1.596,2.628),.091,oak,n=4)
        f.rod((x,.067,3.076),(x,1.718,2.605),.094,beam(),n=4)
    f.b(0,1.668,2.57,11.42,.148,.136,oak)
    f.q((-5.693,0,3.13),(5.693,0,3.13),(5.693,1.75,2.63),(-5.693,1.75,2.63),oak)
    r=f.sub(0,0,key='tiles')
    r.q((-5.7,0,3.22),(-5.7,1.75,2.72),(5.7,1.75,2.72),(5.7,0,3.22),'ab6750')
    for x in [-5.69,5.69]:f.rod((x,0,3.156),(x,1.75,2.66),.096,oak,n=4)
    f.b(0,1.74,2.658,11.46,.092,.112,beam())
    for x in [-4.047,-1.35,1.35]:
        for j in range(4):f.b(x,.298+j*.117,.405,2.045,.103,.047,beam())
        for j in range(3):f.b(x,.245,.597+.136*j,2.06,.048,.115,beam())
        for d in [-.801,.801]:
            f.b(x+d,.271,.398,.073,.092,1.033,oak)
            f.b(x+d,.593,.136,.073,.082,.493,oak)
            f.b(x+d,.461,.34,.08,.532,.089,oak)
    x=3.999
    f.rod((x,1.636,2.584),(x,1.636,2.394),.02,oak)
    for lo,hi,w,radius in [(2.40,2.356,.038,.083),(2.356,2.206,.083,.102),(2.206,2.138,.102,.149),(2.138,2.112,.149,.151)]:
        f.rod((x,1.636,lo),(x,1.636,hi),w,'ae7843',radius,20)
    f.ball(x,1.636,2.105,.038,'6a5544',1,1.43)

if __name__=='__main__':
    counter(shop)
    window_boxes(shop)
    landing(hall)
    collision.append(((0,0,0),)*3)
    assert list(groups)==['daub','extra','glow','tiles']
    with Path("game/terrain/places/ferry_store.bin").open("wb") as fp:write_geometry(fp,{})
