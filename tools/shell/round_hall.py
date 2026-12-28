"""Public shell interiors, in metres. The nave and waiting room face their openings."""
from math import atan2, cos, hypot, pi, sin, tau
from shapely.geometry import LineString
from mesh import shade

OAK, ASH, END, BRASS = 'a2673d', 'd49a5d', '714634', 'd8a653'
IRON, GREEN, RED, CREAM = '384952', '467872', 'bb4530', 'ffedbf'


def _seat(f, length, back=False, pad=None):
    """Each bench is one straight chord with through-tenons and a worn front edge."""
    f.b(0,0,.406,length,.45,.08,OAK,True)
    for i in range(3):
        f.b(0,.15*(i-1),.46,length,.142,.029,shade(OAK,1.10+.07*i))
    f.b(0,.22,.448,length,.026,.036,ASH)
    f.b(0,-.07,.236,length-.24,.07,.084,END)
    for s in (-1,1):
        x=s*(length*.5-.17)
        f.b(x,0,.19,.105,.344,.38,END,True)
        f.b(x,0,.043,.157,.412,.086,OAK)
        f.b(x,0,.346,.165,.426,.064,ASH)
        if back:
            f.b(x,-.217,.635,.08,.067,.65,GREEN)
    if back:
        for h in (.69,.87):
            f.b(0,-.17,h,length,.056,.147,OAK,True)
            f.b(0,-.175,h+.069,length,.062,.018,ASH)
    if pad:
        x=.21*length if pad in ('74927c','b6704f') else -.18*length
        f.ball(x,0,.518,.28,pad,.69,.205,10)
        f.rod((x,0,.57),(x,0,.583),.023,shade(pad,.7),.019,8)


def _chapel(f, poly):
    # Two open arcs, with a broad uninterrupted central floor for the candle circle.
    pads=['74927c',None,'d4a24e',None,None,'b6704f','858747',None,'c7975a']
    for row,(inset,n,span) in enumerate(((1.05,10,1.92),(2.57,8,1.96))):
        inner=poly.buffer(-inset)
        def point(i):
            a=-span+2*span*i/n
            ray=LineString([(0,0),(12*sin(a),-12*cos(a))])
            return ray.intersection(inner).coords[-1]
        for i in range(n):
            x,y=point(i)
            u,v=point(i+1)
            g=f.sub((x+u)*.5,(y+v)*.5,0,atan2(v-y,u-x))
            _seat(g,hypot(u-x,v-y)-.19-.045*row,pad=pads[(i+3*row)%len(pads)])
    flames=f.sub(0,0,key=f.key+'|flame')
    for j,h in enumerate((.39,.35,.27,.44,.38,.36,.45,.31,.29)):
        a=tau*j/9+.07*sin(9.4*j)
        r=.92+.093*sin(5*j)
        x,y=r*cos(a),r*sin(a)
        f.rod((x,y,0),(x,y,.038),.131,END,.148,12,True)
        f.rod((x,y,.038),(x,y,.065),.148,BRASS,.118,12)
        f.rod((x,y,.065),(x,y,h),.086,CREAM,.077,12)
        f.rod((x,y,h),(x,y,h+.037),.009,END)
        flames.rod((x,y,h+.019),(x,y,h+.07),.012,'ffb344',.034,8)
        flames.rod((x,y,h+.07),(x+.016*cos(a),y,h+.155),.034,'fff1a6',.004,8)
    return dict(role='chapel',benches=18,rows=2,candles=9)


def _barrel(f, r, h, water=False):
    f.rod((0,0,0),(0,0,h*.46),r*.91,OAK,r,12,True)
    f.rod((0,0,h*.46),(0,0,h),r,OAK,r*.92,12,True)
    for j in range(12):
        a=j*tau/12
        for b,c,u,v in ((0,.46,.91,1),(.46,1,1,.92)):
            f.rod((r*u*cos(a),r*u*sin(a),h*b),(r*v*cos(a),r*v*sin(a),h*c),.006,END,n=4)
    for z,s in ((.09,.95),(.71,.989),(.94,.96)):
        f.rod((0,0,z*h),(0,0,(z+.054)*h),r*s,IRON,n=12)
    if water:
        f.rod((0,0,h),(0,0,h+.009),r*.83,'629496',n=12)


def _fire(f):
    # Use the former shed's exact survey azimuth, independent of the new door.
    # The old water pump, catch bucket and rain butt retain their surveyed anchors.
    g=f.sub(0,0,0,3.014+pi-f.a)
    _barrel(g.sub(5.3087,2.8056,-.108),.397,1.048,True)
    pump=g.sub(.95,-1.43)
    pump.rod((0,0,0),(0,0,.11),.222,IRON,.185,10,True)
    pump.rod((0,0,.11),(0,0,1.25),.154,GREEN,.118,10,True)
    for h in (.17,.92,1.2):
        pump.rod((0,0,h),(0,0,h+.05),.164,BRASS,n=10)
    pump.rod((0,0,1.1),(0,.44,1.1),.068,BRASS)
    pump.rod((0,.44,1.1),(0,.44,.969),.066,BRASS)
    pump.rod((0,0,1.25),(.56,0,1.04),.035,IRON)
    pump.rod((.56,0,1.04),(.8,0,1.04),.042,END)
    pump.rod((0,.44,0),(0,.44,.43),.145,'789493',.21,12,True)
    pump.rod((0,.44,.43),(0,.44,.44),.192,'426973',n=12)
    pump.rod((-.2,.44,.41),(0,.5,.637),.012,IRON)
    pump.rod((.2,.44,.41),(0,.5,.637),.012,IRON)
    moved=[]
    def record(tag,u,old,new):
        def xy(v):
            return [round(d,3) for d in g.at(u,v)[:2]]
        moved.append(dict(item=tag,before=xy(old),after=xy(new)))
    # The ladder leans toward the room as the dome recedes above its base.
    record('ladder',-1.29,-1.87,-1.52)
    for u in (-1.55,-1.03):
        g.rod((u,-1.52,0),(u,-1.12,2.08),.052,OAK,n=6,solid=True)
    for i in range(7):
        h=.19+i*.27
        g.b(-1.29,-1.52+h*.4/2.08,h,.55,.076,.054,ASH)
    # The outside casks tuck forward a little where the new shell narrows.
    for i,(u,v,b) in enumerate(((-1.9,-1.13,-1.21),(-.1,-1.38,-1.39),(1.7,-1.12,-1.28))):
        record('hose',u,-1.91,v)
        if b!=-1.39:
            record('barrel',u,-1.39,b)
        _barrel(g.sub(u,b),.222,.666)
        t=g.sub(u,v)
        t.b(0,0,.9,.08,.072,.47,IRON)
        t.rod((0,-.045,1.091),(0,.043,1.091),.353,IRON,n=16)
        t.rod((0,.044,1.091),(0,.16,1.091),.094,BRASS,n=10)
        def spiral(j):
            angle=j*pi/8
            r=.125+j*.00495
            return r*cos(angle),.086,1.091+r*sin(angle)
        for j in range(48):
            t.rod(spiral(j),spiral(j+1),.043,shade(RED,1-.05*i),n=6)
        t.rod(spiral(48),(.365,.086,.87),.047,BRASS,.026,8)
    return dict(role='fire',barrels=4,hoses=3,pump=1,bucket=1,ladder=1,adjustments=moved)


def _case(g,colour):
    g.b(0,0,.194,.58,.27,.388,colour,True)
    for x in (-.19,.19):
        g.b(x,0,.387,.046,.281,.022,END)
        g.b(x,.136,.194,.046,.014,.388,END)
        g.b(x,.15,.264,.064,.017,.056,BRASS)
    for x in (-.085,.085):
        g.b(x,0,.429,.026,.039,.082,BRASS)
    g.b(0,0,.47,.198,.045,.032,END)


def _waiting(f):
    # Along the sides, clear of the mouth and the spiral's narrow return.
    for x,y,a,l in ((-2.35,-.24,-1.34,2.43),(-.88,-2.13,-.35,2.18),
                    (1.63,-1.88,.57,2.29),(2.38,.53,1.54,1.99)):
        _seat(f.sub(x,y,0,a),l,True)
    _case(f.sub(.97,-1.61,0,.24),'577679')
    _case(f.sub(1.56,-1.18,0,.67),'b4683d')
    # Drinking water with enamel beakers, and a folded shawl left on a seat.
    g=f.sub(2.1,2.02,0,2.17)
    g.b(0,0,.369,.702,.458,.738,GREEN,True)
    g.b(0,0,.774,.763,.494,.072,ASH)
    g.rod((-.129,0,.81),(-.129,0,1.23),.156,CREAM,.181,12)
    g.rod((-.129,0,1.23),(-.129,0,1.294),.195,GREEN,.108,12)
    g.rod((-.129,.13,.945),(-.129,.234,.945),.022,BRASS)
    for x,y in ((.153,.087),(.222,-.077)):
        g.rod((x,y,.81),(x,y,.969),.054,CREAM,.073,10)
        g.rod((x,y,.969),(x,y,.974),.063,GREEN,n=10)
    t=f.sub(-2.35,-.37,0,-1.34).sub(-.69,.036,.475,.087)
    for i in range(3):
        t.b(0,0,.02+.038*i,.515,.266,.038,'c18a3d',rot=.02*i)
    for x in (-.19,-.16,.16,.19):
        t.b(x,0,.118,.015,.25,.006,CREAM)
    return dict(role='waiting',benches=4,cases=2,water=1)


def _workbench(g,w):
    g.b(0,0,.658,w,.37,.077,OAK,True)
    for x in (-w*.415,w*.415):
        g.b(x,0,.317,.074,.319,.634,END,True)
    g.b(0,0,.176,w,.305,.047,ASH)


def _shed(f,k):
    if k==12100:
        _barrel(f.sub(-.86,-.34),.324,.788)
        _workbench(f.sub(.314,-.554),1.12)
        for i in range(3):
            x=.051+i*.262
            f.rod((x,-.625,.697),(x,-.625,.803),.092,('b68037',GREEN,RED)[i],n=9)
            f.rod((x,-.625,.803),(x,-.625,.836),.095,IRON,n=9)
        return dict(role='storage',barrel=1,workbench=1,tins=3)
    if k==12103:
        _seat(f.sub(0,-.568),1.52,True)
        _case(f.sub(-.946,.024,0,1.45),GREEN)
        return dict(role='storage',benches=1,cases=1)
    if k==17153:
        for i,c in enumerate(('b65c35','d28956','928162')):
            u=-.31+.344*i
            g=f.sub(u,-.392)
            g.rod((0,0,0),(0,0,.26),.089,c,.142,10,True)
            g.rod((0,0,.26),(0,0,.304),.153,c,n=10)
            g.rod((0,0,.304),(0,0,.309),.127,END,n=10)
        for x in (-.803,-.597):
            f.rod((x,-.132,.15),(x*.79,-.198,1.302),.023,ASH)
            f.b(x,-.132,.135,.16,.04,.235,'66767b')
            f.ball(x,-.132,.036,.079,IRON,.212,.447)
        return dict(role='gardening',pots=3,shovels=2)
    if k==17154:
        g=f.sub(.695,-.146,0,pi/2)
        _workbench(g,1.01)
        for i in range(3):
            h=g.sub(-.385+i*.283,.037,.727,-.38+i*.21)
            h.rod((0,0,0),(.221,0,0),.022,ASH)
            h.b(0,0,0,.055,.152-.017*i,.061,IRON)
        return dict(role='tools',workbench=1,hammers=3)
    return {}


def build(f,row,poly,door,height):
    """Return JSON-safe inventory and any necessary changes to old fixture anchors."""
    k=row.get('旧编号',row.get('房子'))
    if k==2020 and '钟楼' not in row.get('名字',''):
        return _chapel(f,poly)
    if k==2470:
        return _fire(f)
    if k==13482:
        return _waiting(f)
    return _shed(f,k)
