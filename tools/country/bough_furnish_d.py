"""Everyday objects on three existing tables. All other D homes retain the supplied furniture."""
from math import cos, sin, tau
from mesh import shade
from bough_furnish_b import curved_handle


def turned(f, profile, clay):
    """Concentric profiles include the lip and the dark inner wall."""
    for (r,z,_),(s,h,tint) in zip(profile, profile[1:]):
        color = shade(clay, tint)
        for i in range(32):
            a,b = i*tau/32,(i+1)*tau/32
            v = (r*cos(a), r*sin(a), z)
            w = (r*cos(b), r*sin(b), z)
            x = (s*cos(b), s*sin(b), h)
            y = (s*cos(a), s*sin(a), h)
            if r:
                f.tri(v,w,x,color)
            if s:
                f.tri(v,x,y,color)


def build(p):
    # The low stump tables already have tableware baked into the supplied
    # model. Only use the side tables, beyond the existing central bowl.
    if p.id == 1128:
        g = p.at(0, 'item:靠墙小桌', .281, .032, .75)
        turned(g, [(.062,0,1), (.068,.007,.79), (.068,.02,.88),
                   (.081,.042,.94), (.093,.096,1), (.092,.1,1.15),
                   (.078,.101,1.18), (.075,.094,.86), (.06,.051,.73),
                   (.036,.034,.66), (0,.03,.59)], '847f76')
    elif p.id == 1141:
        g = p.at(1, 'item:靠墙小桌', -.276, .052, .75, a=-.113)
        g.b(0,0,.003,.165,.213,.006,'5b7663')
        g.b(0,0,.021,.159,.206,.03,'e5d1a7')
        g.b(0,0,.039,.165,.213,.006,'5b7663')
        g.rod((-.079,-.106, .021),(-.079,.106,.021),.021,'436050',n=18)
    elif p.id == 1151:
        g = p.at(1, 'item:靠墙小桌', .281,-.059,.75,a=.35)
        turned(g, [(.049,0,1),(.052,.006,.78),(.051,.011,.81),
                   (.078,.032,.93),(.088,.059,.98),(.088,.079,1),
                   (.076,.104,1.03),(.049,.119,1.04),(.05,.127,.91),
                   (.053,.13,.79),(.051,.135,1.05),(.031,.143,1.11),
                   (0,.145,1.13)], 'a05a3e')
        g.ball(0,0,.15,.014,'704435',1,.77,n=12)
        handle=[(-.061,0,.039),(-.104,0,.047),(-.124,0,.074),
                (-.123,0,.096),(-.107,0,.114),(-.051,0,.112)]
        curved_handle(g, handle, .009,'864732')
        g.rod((.066,0,.059),(.119,0,.094),.03,'a45940',.016,n=14)
        g.rod((.119,0,.094),(.143,0,.131),.016,'aa6348',.013,n=14)
        g.rod((.143,0,.131),(.1433,0,.1315),.009,'452e23',n=14)
