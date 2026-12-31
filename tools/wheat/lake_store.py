"""Huwei 11979: right opening and lake-side fixtures in local metres."""
from loom import *
from fair import flowers, display
f=Frame(5885.76165,5862.9681,94.1,-1.3350101863)
umber='6f5b48'

def front():
    # Inner return above the shop window, matching the retained lintel beside it.
    for a,b,lo,hi in [(-5.55,5.55,2.24,2.75),(-5.55,.5,.35,2.24),(.5,1.5,1.98,2.24),(1.5,3.06,.35,2.24),(3.06,5.26,.35,.82),(5.26,5.55,.35,2.24)]:
        f.sub(0,0,key='lap').q((a,0,lo),(b,0,lo),(b,0,hi),(a,0,hi),'bdae92')
        if b>1.5 and a<5.15:
            aa,bb=max(1.5,a),min(5.15,b)
            f.q((aa,-.398,lo),(aa,-.398,min(hi,2.628)),(bb,-.398,min(hi,2.628)),(bb,-.398,lo),'d6c1aa')
    f.q((1.5,-.398,0),(5.15,-.398,0),(5.15,-.398,.35),(1.5,-.398,.35),'8c846e')
    f.q((-5.15,-.398,1.97),(-5.15,-.398,2.63),(1.5,-.398,2.63),(1.5,-.398,1.97),'d6c1aa')
    a=f.sub(4.16,0,0)
    for q in (-1,1):
        a.b(1.067*q,-.168,1.53,.081,.492,1.42,umber)
        a.rod((1.059*q,.067,1.42),(1.059*q,1.53,2.055),.023,'4e4642')
        a.b(.918*q,-2.65,1.18,.068,.335,2.34,wood)
        a.rod((.592*q,-1.11,2.496),(.592*q,-1.11,2.041),.015,wood)
        a.sub(0,0,key='light').ball(.592*q,-1.11,1.926,.132,'ffe3a1',1,1.19,13)
    a.b(0,-.173,2.226,2.31,.485,.085,umber)
    a.b(0,.003,.812,2.35,.711,.085,wood)
    for i in range(4):
        h=.65+.379*i
        a.b(0,-2.64,h,1.816,.336,.061,'91684d')
        for j in range(8):
            x=(j-3.5)*.218
            H=h+.226+rng.uniform(0,.128)
            a.rod((x,-2.643,h+.032),(x,-2.643,H),.089,dyes[(j+2*i)%7],n=12)
            a.rod((x,-2.643,H),(x,-2.643,H+.031),.094,'d4ab73',n=12)
    for i in range(9):
        c=['eee4cf','c08468'][i%2]
        def cloth(u,z):
            return (-1.24+2.48*(i+u)/9,z,2.42-.229*z-.079*sin(z*pi/1.6))
        for j in range(8):
            z=j*.2
            a.q(cloth(0,z),cloth(1,z),cloth(1,z+.2),cloth(0,z+.2),c)
            def hem(u):
                x,y,h=cloth(u,1.6)
                return x,y+.015,h-.03-.086*sin(pi*u)
            a.q(cloth(j/8,1.6),cloth((j+1)/8,1.6),hem((j+1)/8),hem(j/8),c)
    for j in range(3):
        x=(j-1)*.615
        for n in range(6):
            y=.858+n*.026
            a.rod((x,.107,y),(x,.107,y+.026),.155+n*.012,[wood,honey][n%2],.167+n*.012,18)
        for k in range(10):
            t=tau*k/7
            u=x+.139*cos(t)*(1 if k<7 else .48)
            z=.107+.134*sin(t)*(1 if k<7 else .48)
            h=1.+(0 if k<7 else .077)
            a.ball(u,z,h,.067,shade(['db9252','a9b852','c65838'][j],rng.uniform(.91,1.04)),1,1.09,10)
    # 40 cm strip between wall and the start of public paving.
    for i in range(4):
        x=(i-1.5)*.556
        a.b(x,.234,.269,.54,.291,.532,'a47555')
        for k in range(4):a.b(x,.38,.104+.104*k,.54,.033,.089,shade(wood,1+.08*k))
        for q in (-1,1):
            a.b(x+q*.243,.23,.605,.045,.29,.181,'754d38')
        for k in range(2):
            for j in range(3):
                a.ball(x+(j-1)*.154,.153+k*.143,.661-.068*k,.083,['649846','d79545','b33d27','cbbb64'][i],.9,1.138,11)
        a.b(x,.1,.675,.55,.046,.173,'a07a57')
        a.b(x,.379,.513,.55,.036,.088,'9c6343')

def bench():
    a=f.sub(-3.533,.226,-.139)
    for i in range(4):a.b(0,(i-1.5)*.083,.453,2.22,.08,.049,'ad8260')
    for i in range(3):a.b(0,-.143,.623+i*.112,2.21,.042,.096,shade(wood,1.05+i*.067))
    for sign in (-1,1):
        a.b(.88*sign,.101,.197,.08,.079,.487,rim)
        a.b(.88*sign,-.107,.416,.08,.073,.945,rim)
    for j in range(2):
        x=-.41+.213*j
        f.rod((x,.213,-.107),(x+.074,.132,1.85),.022,honey,n=10)
        f.ball(x+.062,.146,1.52,.101,['7c9b92','ab7654'][j],.277,3.7,14)
        f.rod((x-.237,.133,.866),(x-.237,.133,1.465),.011,wood)
        f.ball(x-.237,.139,.878,.089,['ba6447','a6bbbf'][j],1,1.4,n=10)
    for k in range(6):
        def knot(t):
            return -2.42+.307*cos(tau*t/32),.082+.014*k,1.51+.358*sin(tau*t/32)
        for j in range(32):f.rod(knot(j),knot(j+1),.0115,shade('ba986d',.89+.122*(k%2)),n=5)
    for x in [.093,1.938]:
        q=f.sub(x,.213,-.124)
        start=len(groups['extra'])
        flowers(q)
        for i in range(start,len(groups['extra'])):
            a,b,c,d=groups['extra'][i]
            def small(p):return tuple(l+.385*(m-l) for l,m in zip(q.at(0,0,0),p))
            groups['extra'][i]=(*map(small,[a,b,c]),d)

def cradle():
    a=Frame(5900.7,5871.5,94.256,-.683)
    for x in [-1.445,1.445]:
        for s in [-1,1]:
            a.rod((x+.277*s,1.006*s,-.363),(x-.113*s,-.092*s,.704),.084,wood,n=5)
        a.b(x,0,.625,.227,1.655,.127,rim)
    for center in [(-1.53,-1.49),(2.31,2.16),(-.73,-1.82),(.56,-1.866)]:
        for k in range(14):
            x=center[0]+rng.uniform(-.641,.641)
            z=center[1]+rng.uniform(-.44,.44)
            h=.146+rng.random()*.209
            a.rod((x,z,-.203),(x+.037,z,h),.007,'688541',n=4)
            for j in range(5):
                t=tau*j/5
                a.ball(x+.037+.027*cos(t),z+.027*sin(t),h,.022,'f8f2d9',1,.46,6)
            a.ball(x+.037,z,h+.009,.014,'deb747')
if __name__=='__main__':
    front()
    bench()
    cradle()
    collision.append(((0,0,0),)*3)
    with Path('game/terrain/places/lake_store.bin').open('wb') as fp:write_geometry(fp,{})
