"""Nanmai village hall, old granaries and the malt yard."""
from shop2 import (pi,cos,sin,front,sit,rod,disk,ring,stand,tray,firehouse,
                   oak,wood,cream,iron,brass,green,blue,reed,brick)


def supper(f):
    stand(f,4.13,1.02,.772)
    f.b(0,0,.785,4.15,.312,.021,brick)
    for s in (-1,1):
        f.b(0,.11*s,.799,4.15,.018,.009,cream)
        f.b(2.073*s,0,.671,.023,.309,.255,brick)
        stand(f.sub(0,.856*s),3.92,.353,.451,wood)
        for j in range(5):
            t=f.sub(.78*(j-2),.312*s,.772,.23*cos(j))
            disk(t,0,0,0,.148,.023,cream)
            disk(t,.233,.098*s,.001,.063,.118,green if j%2 else blue,9)
            disk(t,.233,.098*s,.12,.052,.003,wood,9)
    for x in (-1.243,0,1.243):
        disk(f,x,0,.796,.159,.022,oak)
        f.ball(x,0,.872,.164,reed,.7,.422,9)
        for a in (-.076,0,.076):
            rod(f,(x+a-.02,-.052,.918),(x+a+.02,.052,.918),.009,cream)


def hall(f):
    # Span the three bays on the actual tie beams, keeping the entrance clear.
    step=(16.21-.44)/3
    for i in range(3):
        t=f.sub(-1.18+i*step,0)
        supper(t.sub(step*.5,-2.61))
        for y in (-.823,-4.331):
            def pt(j):
                u=j/14
                return step*u,y,2.782-1.34*u*(1-u)
            for j in range(14):
                rod(t,pt(j),pt(j+1),.013,iron,5)
                if j%2:
                    u=t.sub(*pt(j))
                    disk(u,0,0,-.092,.043,.101,brass,7)
                    u.sub(0,0,key='PorchLight').ball(0,0,-.146,.073,'ffd88b',1,1.206,8)


def grain(t):
    t.ball(0,0,.282,.274,'d8bc88',.844,1.267,9)
    t.rod((0,0,.49),(0,0,.659),.177,'d3af75',.074,9)
    t.rod((0,0,.64),(0,0,.723),.06,'dcc38d',.126,9)
    ring(t,0,0,.632,.079,wood,.016)
    for x in (-.049,.049):
        rod(t,(x*.68,.172,.069),(x,.229,.331),.015,brick)
        rod(t,(x,.229,.331),(x,.18,.475),.015,brick)


def malt(t,germinating):
    stand(t,3.396,1.411,.763,wood)
    for i in range(3):
        for j in range(2):
            u=t.sub((i-1)*1.1,(j-.5)*.684,.763,.021*cos(i+j))
            tray(u,1.031,.628,.146)
            u.b(0,0,.088,.981,.576,.086,'dba54e')
            for a in range(11):
                for b in range(6):
                    x=(a-5)*.084+.019*cos(b*5+a)
                    y=(b-2.5)*.081+.018*sin(a*3+b)
                    u.ball(x,y,.133,.035,cream if (a+b)%4==0 else reed,.559,.624,5)
                    if germinating and (a+b)%3==0:
                        rod(u,(x,y,.145),(x+.026,y+.037,.215),.009,'cdd66b',4)
                    elif not germinating and (2*a+b)%5==1:
                        rod(u,(x-.034,y+.02,.157),(x+.039,y-.011,.165),.005,'bb8536',4)
    # A short wooden rake laid across the empty space between trays.
    if not germinating:
        q=t.sub(.541,-.12,.925,-.155)
        rod(q,(0,.548,0),(0,-.414,0),.016,wood)
        q.b(0,-.375,0,.322,.048,.058,oak)
        for j in range(6):rod(q,((j-2.5)*.054,-.38,0),((j-2.5)*.054,-.417,-.058),.01,wood)


def loose_straw(f,z,side):
    # Chaff and a few flattened stalks where the sacks were dragged outside.
    for j in range(29):
        a=j*2.39996
        x=side*(4.43+.811*cos(a)*sin(3*j))
        y=1.153+.328*sin(a)+.071*cos(4*j)
        t=sit(f,x,y,z,a*.077)
        length=.15+.108*sin(a*8)
        t.tri((-length,0,.026),(0,.016,.032),(length,0,.026),reed if j%3 else 'cb913d')
        if j%5==0:
            rod(t,(-length,0,.027),(length,0,.028),.007,reed,4)
            rod(t,(length,0,.028),(length+.075,.018,.046),.016,'dbb45e',4)


def decorate(p,g,levels,z):
    k=p['id']
    if k not in (2004,2439,2476,11367,2103,2106,2109,2112):return
    f=front(p,g,levels)
    if k==2004:hall(f)
    elif k==2439:firehouse(f)
    elif k==2476:
        # South wall across from the drying yard. Chimney follows its own map point.
        t=f.sub(0,-p['parts'][0]['d'],0,pi)
        for s in (-1,1):malt(sit(t,4.49*s,1.257,z,.052*s),s>0)
    elif k==11367:
        t=sit(f,-3.556,.686,z)
        stand(t,2.243,.735,.63,green)
        for i in (-1,0,1):
            u=t.sub(i*.711,0,.631)
            tray(u,.665,.562,.167)
            for a in range(3):
                for b in range(3):
                    u.ball((a-1)*.189,(b-1)*.165,.172,.089,(reed,cream,brick)[i],.819,1.1,8)
        grain(sit(f,-1.908,.636,z))
    else:
        side=1 if k%2 else -1
        loose_straw(f,z,side)
        for i in range(2+k%4):
            grain(sit(f,(4.733+.537*i)*side,.581+.101*cos(i),z,.34*sin(i)))
        t=sit(f,3.775*side,.391,z)
        rod(t,(0,0,.027),(.423,-.232,1.844),.033,oak)
        t.b(0,0,.115,.711,.072,.071,wood)
        for j in range(10):
            x=(j-4.5)*.072
            rod(t,(x,0,.117),(x,.132,.014),.013,iron)
