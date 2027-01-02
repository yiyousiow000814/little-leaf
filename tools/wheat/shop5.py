"""Huwei: reed mat maker, boathouse and a beached skiff produce counter."""
from shop2 import (pi,tau,cos,sin,front,sit,rod,disk,ring,stand,fruit,tray,
                   firehouse,oak,wood,cream,iron,brass,green,blue,reed,brick)


def paddle(t,rise,lean,col):
    rod(t,(0,0,.246),(lean,0,rise),.026,oak)
    t.ball(lean,0,rise,.053,col,.694,.926)
    for i in range(6):
        def pt(j,s):
            x=(.026,.109,.127,.114,.092,.061,.026)[j]
            return s*x+lean*j*.093/rise,0,.093*j
        t.q(pt(i,-1),pt(i,1),pt(i+1,1),pt(i+1,-1),col if i!=2 else cream)
        for s in (-1,1):rod(t,pt(i,s),pt(i+1,s),.012,wood,5)


def skiff(t,w,inside=False):
    # Lapstrake sections rise more sharply toward the bow.
    def point(i,j,s):
        u=i/10-1
        v=j/4
        return w*u*(.396+.105*v),s*(.248+.213*v)*(1-abs(u)**2.81),.173+v*.619+u**4*(.229+.091*u)
    for s in (-1,1):
        for i in range(20):
            for j in range(4):
                tone=[wood,blue,'609696',cream][j]
                if inside:tone=[wood,oak,reed,brick][j]
                t.q(point(i,j,s),point(i+1,j,s),point(i+1,j+1,s),point(i,j+1,s),tone)
                rod(t,point(i,j+1,s),point(i+1,j+1,s),.009 if j<3 else .028,wood,5)
            if s==1:t.q(point(i,0,s),point(i+1,0,s),point(i+1,0,-s),point(i,0,-s),wood)
        t.b(w*.206*s,0,.051,.149,.911,.354,wood)
        t.b(w*.196*s,0,.452,.174,.698,.051,oak)
        for i in (4,9,14):
            rod(t,point(i,0,s),point(i,4,s),.021,oak)
    if inside:
        for j in (-1,0,1):t.b(j*w*.223,0,.574,.249,.686,.069,oak)


def oil_lamp(f,x,y,h):
    u=f.sub(x,y,h)
    rod(u,(0,-y-.021,.487),(0,.041,.487),.031,wood)
    rod(u,(0,0,.475),(0,0,.193),.013,iron)
    u.sub(0,0,key='PorchLight').ball(0,0,0,.127,'f8c06d',1,1.527,10)
    for s in (-1,1):
        disk(u,0,0,s*.163-.028,.147,.055,iron,12)
        rod(u,(s*.128,0,-.155),(s*.128,0,.165),.014,brass)
    u.rod((0,0,.177),(0,0,.277),.161,iron,.071,12)


def drying_net(t,w,h):
    """Cork float line, open mesh and a slack lead line with sinkers."""
    post=t.sub(0,0,key='Timber')
    for s in (-1,1):
        x=w*.5*s
        rod(post,(x,0,-.146),(x,0,h+.088),.041,wood)
        for j in range(3):disk(t,x,0,h-.041+j*.028,.047,.022,reed,8)
    count=round(w/.16)
    def knot(i,j):
        u=(i+.5*(j%2))/count
        v=j/10
        sag=sin(pi*u)
        return w*(u-.5),.071*sag*sin(u*8+v*.6),h-(h-.338)*v-sag*(.161+.134*v)
    for j in range(1,10,2):
        for i in range(count):
            u=knot(i,j)
            for k in (i,i+1):
                for row in (j-1,j+1):rod(t,u,knot(k,row),.0068,'7a7255',4)
    for j in (0,10):
        for i in range(count):
            rod(t,knot(i,j),knot(i+1,j),.016,wood,5)
            if i%2:
                t.ball(*knot(i,j),.049 if j==0 else .033,
                       cream if j==0 and i%4==1 else brick if j==0 else iron,.86,1.21,6)


def bundles(t):
    for j in range(4):
        q=t.sub((j-1.5)*.623,.096*sin(j),0,j)
        h=1.392+.254*sin(j*3.51)
        for i in range(31):
            a=i*2.4
            r=.207*(i/31)**.5
            x,y=r*cos(a),r*sin(a)
            rod(q,(x,y,-.12),(x*.81,y*.81,.761),.031,reed if i%2 else 'b59a57',5)
            rod(q,(x*.81,y*.81,.761),(x*1.264,y*1.264,h+.157*cos(3*i)),.024,'e4c46a' if i%3 else 'b7aa6b',5)
        for z,r in ((.279,.218),(.751,.181)):ring(q,0,0,z,r,wood,.024,False,14)


def mat(t):
    stand(t,2.217,.905,.674)
    for j in range(35):
        x=(j-17)*.057
        c=green if j in (2,4,29,32) else 'e4bf72' if j%2 else 'c99d59'
        rod(t,(x,-.416,.701),(x,.442,.701),.028,c)
        rod(t,(x,.443,.702),(x,.497,.378+.061*cos(j*.35)),.028,c)
    for v in range(6):rod(t,(-.981,.137*v-.336,.721),(.981,.137*v-.336,.721),.008,wood)
    for j in range(2):
        y=-.303+j*.274
        rod(t,(-.921,y,.848),(.349,y,.848),.133,reed,16)
        for x in (-.77,.206):rod(t,(x,y,.848),(x+.043,y,.848),.144,wood,16)


def decorate(p,g,levels,z):
    k=p['id']
    if k not in (1952,2017,2161,2451,2494,11979,16660):return
    f=front(p,g,levels)
    if k==1952:
        # The raised central hip projects 1.5 metres beyond the long wall.
        t=f.sub(0,1.542,2.702)
        rod(t,(0,-.081,0),(0,.082,0),.392,wood,24)
        rod(t,(0,.083,0),(0,.093,0),.319,cream,24)
        ring(t,0,.098,0,.341,brass,.021,True,24)
        for a,r in ((.719,.167),(1.927,.244)):rod(t,(0,.126,0),(r*cos(a),.126,r*sin(a)),.016,iron)
    elif k==2017:
        for s in (-1,1):
            paddle(sit(f,s*2.915,.427,z),2.206,s*.471,blue)
            oil_lamp(f,s*2.523,.405,2.147)
        skiff(sit(f,4.011,1.156,z,.031),2.539,True)
        drying_net(sit(f,-4.764,.812,z,-.052),2.165,1.487)
    elif k==2494:
        bundles(sit(f,3.406,1.098,z,-.137))
        mat(sit(f,-3.708,.802,z))
        oil_lamp(f,-1.333,.426,2.197)
    elif k==2161:mat(sit(f,1.937,.814,z))
    elif k==2451:firehouse(f,-1)
    elif k==11979:
        t=sit(f,-3.771,1.137,z,.038)
        skiff(t,4.112)
        t.b(0,0,.576,2.59,.729,.069,wood)
        for i in range(3):fruit(t.sub((i-1)*.786,0,.611),i)
        for j in range(3):
            ring(t,.972,.481,.447+j*.011,.15+j*.026,reed,.018,True)
        paddle(sit(f,2.857,.614,z),1.936,.294,brick)
    else:
        t=sit(f,1.722,.43,z)
        t.b(0,0,.074,.926,.317,.309,wood)
        for j in range(5):
            u=t.sub(.154*(j-2),0)
            dx=.158*(j-2)
            rod(u,(0,0,.194),(dx,0,2.369),.012,oak)
            ring(u,0,.033,.388,.054,iron,.013,True,10)
            rod(u,(dx,0,2.346),(dx+.047,0,1.145),.004,cream,4)
            u.ball(dx+.047,0,1.145,.034,brick,1,2.141)
