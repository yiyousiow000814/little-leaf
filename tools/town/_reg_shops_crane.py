"""White Crane confectioners and paper craft displays."""
from math import sin,cos,pi,tau
from mesh import shade
from trades_stock import disk,rod
from _reg_shops import INK,WOOD,OAK,PAPER,LINEN

TEA=('a7bc81','e3b872','d9978d','deb076','efd6b2','d4e0ad')


def cake_room(t,side):
    # Six trays of ten in each bay; thin bean-paste fillings and rice-flour tops.
    for row in range(2):
        q=t.sub(0,-.104*row,.332*row)
        if row:
            q.b(0,0,-.031,2.084,.301,.063,OAK)
            for x in (-.987,.987):q.b(x,0,-.176,.057,.259,.322,WOOD)
        for i in range(3):
            seed=side*6+row*3+i
            u=q.sub((i-1)*.677,.133*(1-row))
            u.b(0,0,.022,.597,.25,.045,WOOD)
            for s in (-1,1):
                u.b(0,s*.124,.057,.596,.016,.043,OAK)
                u.b(s*.293,0,.057,.018,.251,.043,OAK)
            for j in range(5):
                for v in range(2):
                    h=.121+.009*sin(seed+j)
                    c=TEA[(seed+v*2)%6]
                    p=u.sub((j-2)*.11,(v-.5)*.109,.045,.037*sin(j+v))
                    p.b(0,0,.034,.098,.095,.068,c)
                    p.b(0,0,.073,.098,.095,.012,'855244')
                    p.b(0,0,(h+.079)/2,.098,.095,h-.079,shade(c,1.051))
                    disk(p,0,0,h,.019,.006,TEA[(seed+3)%6],5)
    # A narrow storage ledge carries folded cartons tied with cotton tape.
    for s in (-1,1):
        t.b(.966*s,-.239,.48,.064,.063,.96,WOOD)
    t.b(0,-.089,.885,2.034,.374,.054,WOOD)
    for i in (-1,0,1):
        q=t.sub(.504*i,-.084,.912,.045*sin(i+side))
        n=1+(i+side)%2
        for j in range(n):
            u=q.sub(0,0,j*.139)
            u.b(0,0,.057,.357,.23,.117,LINEN[(side+i+j)%5])
            u.b(0,0,.124,.372,.249,.03,'94a994' if i else 'd7a778')
            u.b(.044,0,.07,.021,.258,.143,'51657c')


def sample(t,kind,k):
    if kind=='梳子铺':
        t.b(0,0,.037,.548,.225,.078,INK)
        for i in (-1,1):
            u=t.sub(i*.129,0,.057)
            c=OAK if (k+i//2)%2 else '9a653d'
            u.b(0,0,.177,.049,.043,.351,WOOD)
            for j in range(2):
                q=u.sub(0,.037,.062+.159*j)
                for n in range(12):
                    q.b((n-5.5)*.017,0,.053,.011,.025,.096,c)
                q.b(0,0,.109,.217,.032,.049,c)
                q.ball(.024,.018,.118,.017,PAPER,.324,1,5)
        return
    # Paper parasol shown on a spindle with alternating folded gores.
    t.b(0,0,.038,.254,.149,.076,WOOD)
    rod(t,(0,0,.026),(0,0,.913),.015,WOOD)
    c=('5b8393','9aa976','d49172','92a3c4','b59ca6')[k%5]
    n=16
    def v(i,r):
        a=i*tau/n
        return .31*r*cos(a),.309*r*sin(a),.894-.154*r-.039*r*r+.013*sin(a*4)*r
    for j in range(n):
        for a,b in ((0,.773),(.773,.849),(.849,1)):
            t.q(v(j,a),v(j+1,a),v(j+1,b),v(j,b),PAPER if b==.849 else shade(c,1-.053*(j%2)))
        rod(t,(0,0,.648),v(j,.91),.005,OAK,4)
    disk(t,0,0,.887,.029,.043,WOOD,6)
