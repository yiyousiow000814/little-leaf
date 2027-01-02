"""Additional marked props in the final village survey."""
from math import cos, sin, tau
from random import Random

from mesh import Frame


def cow(f,s,rng,ground):
    # Draw the surveyed cattle without introducing actor or pathfinding state.
    dark,white='543c35','f8e9ce'
    def oval(x,y,h,a,b,c,col):
        f.ball(x*s,y*s,h*s,a*s,col,ry=b/a,rz=c/a,n=10)
    for side in (-1,1):
        for end in (-1,1):
            x=end*.64*s
            y=side*.208*s
            z=ground(*f.at(x,y)[:2])-f.h
            f.rod((x,y,z-.02),(x,y,z+.15*s),.096*s,'433833',.08*s)
            f.rod((x,y,z+.13*s),(x+.034*s,y,.89*s),.073*s,white,.148*s)
        oval(rng.uniform(-.4,.38),.226*side,1.055,.39,.155,.278,dark)
    oval(0,0,1.01,1.04,.374,.523,white)
    oval(-.613,0,1.28,.414,.332,.23,dark)
    f.rod((-.951*s,0,1.17*s),(-1.15*s,.11*s,.495*s),.032*s,white,.024*s)
    oval(-1.15,.11,.47,.044,.039,.12,dark)
    h=rng.uniform(.63,1.3)
    f.rod((.59*s,0,1.153*s),(1.09*s,0,h*s),.328*s,white,.218*s)
    oval(1.11,0,h,.316,.257,.34,dark)
    oval(1.34,0,h-.161,.18,.206,.138,'d1917b')
    for side in (-1,1):
        oval(1.083,side*.252,h+.172,.102,.165,.063,dark)
        oval(1.319,side*.18,h+.022,.041,.046,.051,'362629')
        oval(1.483,side*.08,h-.153,.024,.032,.024,'805249')
    oval(1.406,0,h+.036,.031,.059,.134,white)


def harvest(f,k,s,rng):
    # Tied log floats and narrow kelp ropes sit on the sea datum.
    f.h=0.
    bamboo=k=='raftboat'
    if k=='kelp':
        for v in (-1.92,0.,1.92):
            f.rod((-10.16,v,.012),(10.16,v,.012),.044,'795e40',n=5)
            for x in (-10.,-5.,0.,5.,10.):
                f.ball(x,v,.036,.174,rng.choice(('f2a454','eee4c2','e49849')),n=8)
            for i in range(20):
                x=i-9.66
                y=v+rng.uniform(-.29,.29)
                c=rng.choice(('365949','496857','57754b'))
                f.q((x,v,.048),(x+.13,v,.051),(x+.38,y+.82,-.083),(x+.15,y+.73,-.089),c)
        return
    depth=(7 if bamboo else 9)*s
    for y in (-.43*depth,0.,.43*depth):
        f.rod((-6.5*s,y,.02),(6.5*s,y,.02),.266*s,'826341',n=9)
    count=round(depth/.309)
    for i in range(count):
        y=(i+.5-count*.5)*depth/count
        col=rng.choice(('bc974d','ab9849','c5a659') if bamboo else ('ad7956','b68e60','996345'))
        if k=='raft_w':
            f.b(0,y,.33,12.96*s,depth/count-.014,.145,col)
        else:
            f.rod((-6.47*s,y,.319),(6.47*s,y,.319),.149,col,n=8)
    for x in (-5.6*s,-2.6*s,2.6*s,5.6*s):
        f.rod((x,-depth*.5,.438),(x,depth*.5,.438),.047,'6e5135',n=5)


def add(p,f,t):
    k=p['kind']
    s=p.get('scale',1.)
    rng=Random(round(100*f.x)+round(100000*f.y))
    if k=='plow':
        import transport
        transport.ground=t.z
        transport.freight(f,'plow',s)
    elif k in ('lowlamp','wagon'):
        import _reg_antler
        _reg_antler.fixture(p,f,t)
    elif k=='ricerack':
        import _reg_kasa
        _reg_kasa.fixture(p,f,t)
    elif k=='trispring':
        import reg_banks
        reg_banks.spring(f,s)
    elif k=='seaweed':
        for x in (-2.18,2.18):
            for y in (-.8,.8):
                f.rod((x,y,-.31),(x,y,1.11),.069,'956c43')
            f.rod((x,-.91,1.047),(x,.91,1.047),.073,'b6875e')
        for i in range(11):
            y=(i-5)*.16
            f.rod((-2.3,y,1.122),(2.3,y,1.122),.061,'c3986a')
        for i in range(7):
            for j in range(3):
                f.b((i-3)*.606,(j-1)*.494,1.189,.537,.438,.027,rng.choice(('2f5a4c','3c6b56','274a44')),rot=rng.uniform(-.057,.057))
    elif k=='bamboopile':
        for i in range(5):
            for j in range(9-i):
                y=(j-4+i*.5)*.216
                h=.113+i*.194
                c=rng.choice(('839246','aba95b','bfaa56'))
                x=rng.uniform(2.76,3.1)
                f.rod((-x,y,h),(x,y,h),.108,c,n=8)
                for u in (-2.35,-.8,.8,2.35):
                    f.rod((u,y,h),(u+.052,y,h),.116,'978544',n=8)
                f.rod((x,y,h),(x+.004,y,h),.071,'786234',n=8)
    elif k in ('kelp','raft','raft_w','raftboat'):
        harvest(f,k,s,rng)
    elif k=='shellheap':
        for _ in range(75):
            angle=rng.uniform(0,tau)
            radius=rng.random()**.5
            x,y=1.26*s*radius*cos(angle),.79*s*radius*sin(angle)
            h=(1-radius)*s*.42
            f.ball(x,y,h,.162*s,rng.choice(('fff1cf','eeb882','e6dad2','c2b4a9')),ry=.78,rz=.63)
    elif k=='cow':
        cow(f,s,rng,t.z)
    else:
        return False
    return True
