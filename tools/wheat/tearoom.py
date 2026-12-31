"""Service bays and garden of 2012. Local X faces screen-right, Z toward road."""
from loom import *
from fair import garden, flowers

f=Frame(7762,5035.3,78.72,-2.5200528457424256)
sage='5d6f5c'
blue='6f8a92'

def service(x):
    a=f.sub(x,0,0)
    for side in (-1,1):
        a.b(side*1.55,-.18,1.33,.10,.49,1.95,sage)
        b=a.sub(side*1.524,.066,0,-.89*side)
        for i in range(4):b.b(.03*i*side,.131,1.32,.026,.29,1.846,shade(sage,.88+.074*i))
        for i in [.51,1.31,2.08]:b.b(.045*side,.13,i,.169,.29,.046,'a4936d')
    a.b(0,-.165,2.275,3.2,.5,.095,sage)
    a.b(0,-.035,.352,3.34,.92,.108,'9c6647')
    a.b(0,.421,.342,3.352,.033,.064,'674431')
    for i in range(60):
        def at(j,t):
            return (-1.47+j*.049,.055+.032*cos(j*.89),2.236-t*(.464+.027*cos(j*.48)))
        for u,v,col in [(0,.9,blue),(.9,.95,'c4c2a3'),(.95,1,blue)]:
            a.q(at(i,u),at(i,v),at(i+1,v),at(i+1,u),shade(col,.95+.074*cos(i*.89)))
    for x1 in [-.982,0,.982]:
        z=.85
        h=-.497-.006*x
        a.rod((x1,z,h+.577),(x1,z,h+.651),.206,'936440',n=22)
        a.rod((x1,z,h+.651),(x1,z,h+.666),.19,'b6875e',n=22)
        for q in range(4):
            t=tau*q/4+.78
            a.rod((x1+.217*cos(t),z+.217*sin(t),h-.038),(x1+.129*cos(t),z+.129*sin(t),h+.588),.028,wood,n=8)
        for side in [-1,1]:
            a.b(x1,z+side*.127,h+.201,.263,.038,.044,rim)
            a.b(x1+side*.127,z,h+.239,.036,.268,.044,wood)

def kettle(a):
    a.ball(0,0,.153,.18,'bc7446',1,.78,18)
    a.rod((0,0,.24),(0,0,.312),.129,'e3a867',.067,16)
    a.ball(0,0,.321,.035,rim)
    for j in range(16):
        def ring(i):return (.158*cos(i*pi/16),0,.18+.235*sin(i*pi/16))
        a.rod(ring(j),ring(j+1),.015,'5d4535')
    a.rod((-.139,0,.126),(-.32,0,.283),.067,'c77840',.026,12)

def room():
    # Behind the serving counter. The staircase along the right wall stays clear.
    for x in [-4.49,-1.77,.94]:
        f.rod((x,-1.37,2.507),(x,-1.37,2.09),.013,rim)
        f.sub(0,0,key='lamp').ball(x,-1.37,1.993,.126,'ffdb93',1,1.13,14)
        f.rod((x,-1.37,2.028),(x,-1.37,2.156),.217,'9d5832',.034,18)
    for i in range(3):
        x=-3.94+2.12*i
        a=f.sub(x,-3.66)
        a.rod((0,0,.02),(0,0,.72),.078,rim,n=10)
        a.rod((0,0,.01),(0,0,.094),.306,wood,.179,14)
        a.rod((0,0,.707),(0,0,.774),.53,honey,n=28)
        for j in range(2):
            a.rod((-.196+j*.33,.14,.776),(-.196+j*.33,.14,.88),.053,'a6b5aa',.071,12)
    # Return the tea cabinet along the left inner wall, within sight of both bays.
    for shelf in [f.sub(-4.83,-2.41,0,pi/2),f.sub(-.67,-5.32)]:
        for i in range(3):
            h=.893+i*.429
            shelf.b(0,0,h,3.42,.316,.059,'784e37')
            for j in range(11):
                x=-1.515+j*.303
                y=h+.03
                H=rng.uniform(.22,.315)
                d=rng.uniform(.102,.126)
                shelf.rod((x,0,y),(x,0,y+H),d,rng.choice(['a0573e','ad9265','587f78','c49152','986556']),n=16)
                shelf.rod((x,0,y+H),(x,0,y+H+.035),d+.005,'cca466',n=16)
        for x in (-1.71,1.71):shelf.b(x,0,1.04,.071,.32,2.065,wood)
    f.b(-4.228,-5.12,.412,1.34,.798,.821,'a69883')
    f.b(-4.228,-5.12,.852,1.44,.885,.088,'cfc1a3')
    kettle(f.sub(-4.29,-4.927,.896))

def plate():
    metal='44383a'
    f.rod((1.88,.04,3.),(1.88,1.09,3.),.026,metal,n=12)
    f.rod((1.88,.04,2.67),(1.88,.648,3.),.019,metal)
    f.rod((1.88,.853,3.),(1.88,.853,2.858),.024,metal)
    a=f.sub(1.88,.853,2.542,.42)
    a.rod((-.036,0,0),(.036,0,0),.335,metal,n=40)
    for side in [-1,1]:
        def p(z,h,o=.044):return (o*side,z,h)
        a.rod(p(0,0,.035),p(0,0,.042),.297,'efdb9b',n=40)
        a.q(p(-.166,.11),p(.117,.11),p(.077,-.13),p(-.12,-.13),'874532')
        a.rod(p(-.136,-.148),p(.119,-.148),.012,rim)
        for j in range(11):
            def handle(t):return p(.097+.084*sin(pi*t/11),.023+.069*cos(pi*t/11))
            a.rod(handle(j),handle(j+1),.016,'874532')

def yard():
    for i in range(2):
        x=(-1 if i else 1)*5.22
        f.rod((x,.172,-.373),(x,.172,5.78),.054,'948473',n=12)
        for h in [.203,2.5,5.44]:
            f.rod((x,.172,h),(x,.172,h+.059),.063,'6a6357',n=12)
    f.rod((-5.456,.157,5.74),(5.456,.157,5.74),.075,'716456',n=12)
    for i in range(15):
        x=-5.4+.72*i
        def point(t,u):
            z=(2.363+.143*t)*u
            return t,z,-.479-.006*t+.148*u
        for j in range(4):
            f.q(point(x,j/4),point(x+.711,j/4),point(x+.711,(j+.98)/4),point(x,(j+.98)/4),shade('dbccad',rng.uniform(.91,1.03)))
    for i in range(6):
        # Wall-side end of the paving, support the apron over the sloping garden.
        x=-5.40 if i<3 else 5.39
        a=(i%3)/3
        z=2.363+.143*x
        f.q((x,z*a,-.479-.006*x+.148*a),(x,z*(a+1/3),-.479-.006*x+.148*(a+1/3)),(x,z*(a+1/3),-.9),(x,z*a,-.9),'967252')
    for x in (2.88,5.054):
        q=f.sub(x,.576,-.454)
        start=len(groups['extra'])
        flowers(q)
        for i in range(start,len(groups['extra'])):
            a,b,c,d=groups['extra'][i]
            def shrink(p):
                return tuple(l+.653*(m-l) for l,m in zip(q.at(0,0,0),p))
            groups['extra'][i]=(*map(shrink,[a,b,c]),d)
    for x,z in [(7753.1,5030.1),(7754.,5033.4)]:
        garden(Frame(x,z,78.441,.231))
    def gravel(i,j):
        x=7751.11+i*.231
        z=5028.29+j*.237
        h=78.441-.11*max(0,1-min(i,j,21-i,30-j)/2)
        return (x,z,h)
    soil=Frame()
    for i in range(21):
        for j in range(30):
            tile=[gravel(i,j),gravel(i+1,j),gravel(i+1,j+1),gravel(i,j+1)]
            soil.q(*tile,shade('bda780',rng.uniform(.947,1.039)))
            for k,(x,z,h) in enumerate(tile):
                l,m,y=tile[k-1]
                if h<78.36 and y<78.36:
                    soil.q((x,z,h),(l,m,y),(l,m,y-.18),(x,z,h-.18),'a48561')
    a=Frame(7749.3,5032.2,78.27)
    a.rod((0,0,-.4),(.14,0,2.58),.162,'715037',.077,10)
    for j in range(9):
        x,z=cos(j*2.4)*1.04,sin(j*2.4)*.955
        h=2.38+.108*j
        a.rod((.067,0,1.42+j*.09),(x,z,h),.062,'826145',.028)
        for k in range(4):
            a.ball(x*.8+.425*sin(k*4.6),z*.8+.425*cos(k*4.6),h+.116*k,.72,shade(['435833','547536','6b853c','7f9642'][k],rng.uniform(.93,1.07)),1,.82,12)

if __name__=='__main__':
    service(-3.35)
    service(.55)
    room()
    plate()
    yard()
    # Split the front wall into solid piers and lintels, with two full-depth voids.
    for a,b,lo,hi in [(-5.4,5.4,2.30,5.80),(-5.4,-4.95,.35,2.3),(-1.75,-1.05,.35,2.3),(2.15,3.66,.35,2.3),(4.66,5.4,.35,2.3),(3.66,4.66,1.637,2.3)]:
        f.sub(0,0,key='wall').q((a,0,lo),(b,0,lo),(b,0,hi),(a,0,hi),'c3b48e')
        if a<5.01 and b>-5.01:
            aa,bb=max(a,-5.01),min(b,5.01)
            f.q((aa,-.395,lo),(aa,-.395,min(hi,2.626)),(bb,-.395,min(hi,2.626)),(bb,-.395,lo),'d5c5a1')
    f.q((-5.01,-.395,0),(3.66,-.395,0),(3.66,-.395,.35),(-5.01,-.395,.35),'ac7855')
    f.q((4.66,-.395,0),(5.01,-.395,0),(5.01,-.395,.35),(4.66,-.395,.35),'ac7855')
    collision.append(((0,0,0),)*3)
    with Path("game/terrain/places/qiaotou_tea.bin").open("wb") as fp:write_geometry(fp,{})
