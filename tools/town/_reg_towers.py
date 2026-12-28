"""White Crane Hill. Coordinates and total heights include the swept roofs."""
from math import ceil, sin, cos, pi, tau
from random import Random

from mesh import Frame, shade
from architecture import layer, along, edges, quad


WHITE = 'fbfaf6'
PLASTER = 'f3f0e8'
STONE = 'cfccc6'
WOOD = '39405a'
RED = 'd8432f'
INK = '303347'
TILE = ('5a678a', '4f5c80', '68759a')
SHRINES = {14843, 14884, 14914, 14933, 14956}
IDS = set(range(205, 221)) | SHRINES | {2416, 13385, 16562}
WINGS = {205: -.37, 209: 1.48, 210: .27, 211: -1.03, 212: -.19}


def _foot(f, w, d, z):
    return min(-.29, min(z(*f.at(x*w/2, y*d/2)[:2])
                         for x in (-1, 0, 1) for y in (-1, 0, 1)) - f.h - .24)


def _hip(f, w, d, low, high, col, over=.95):
    """Four courses of swept blue tile pitches over a flat plaster soffit."""
    if d > w:
        f, w, d = f.sub(0, 0, a=pi/2), d, w
    x, y = w/2 + over, d/2 + over
    t = min(.16, (high-low)*.11)
    ridge = max(x-y*.82, x*.28)
    rise = high-low-1.45*t
    f.b(0, 0, low-.07, x*2, y*2, .14, WHITE)
    f.b(0, 0, low+t/2, x*2+.08, y*2+.08, t, INK)
    def band(s):
        z = low+t + rise*(.34*s + .66*s*s)
        return [(a*(x+(ridge-x)*s), b*y*(1-s), z)
                for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a = band(0)
    for j in range(1, 8):
        b = band(j/7)
        for i in range(4):
            c = shade(col, .94 + .028*((j+2*i)%4))
            if j==7 and i%2:
                f.tri(a[i], a[(i+1)%4], b[i], c)
            else:
                f.q(a[i], a[(i+1)%4], b[(i+1)%4], b[i], c)
            f.rod(a[i], b[i], t*.46, shade(col,.81), n=5)
        a = b
    f.b(0, 0, high-.54*t, 2*ridge+.27, 1.95*t, 1.08*t, WOOD)


def _lamp(f, x, y, z, r):
    f.rod((x,y,z), (x,y,z+.25*r), r*1.16, INK, n=8)
    layer(f,'PorchLight').rod((x,y,z+.25*r), (x,y,z+2.35*r), r, 'fffaf0', n=8)
    f.rod((x,y,z+2.35*r), (x,y,z+2.86*r), r*1.23, WOOD, r*.51, n=8)


def _window(f, x, h, w, t, offset=0):
    f.b(x, offset+.043, h, w+.18, .103, t+.17, WOOD)
    quad(layer(f, 'Windows'), x, offset+.101, h, w, t, 'e6e5db')
    f.b(x, offset+.12, h, .068, .054, t, WOOD)
    f.b(x, offset+.12, h+t*.23, w, .054, .065, WOOD)
    f.b(x, offset+.12, h-t*.5-.065, w+.32, .19, .105, STONE)


def _door(f, w, start, height=2.5, paint=WOOD):
    f.b(0, .034, start+height/2, w+.29, .16, height+.16, INK)
    for side in (-1,1):
        f.b(side*w*.25, .113, start+height/2, w*.5-.036, .072, height, paint)
        f.b(side*.12, .18, start+height*.48, .047, .06, .37, STONE)
    f.b(0,.17,start+height+.06,w+.52,.3,.14,WOOD)


def _wings(f, radius, height, main):
    """Continuous boat-shaped shell. The outer two ends curl, not the corners."""
    span = radius * (1.89 if main else 1.74)
    depth = radius*.64
    t = .32 if main else .21
    def surface(u,v):
        arch = abs(u)**2.3
        return (span*u, depth*v*(1-.28*arch),
                height*(.52 + .48*arch - .105*abs(v)**.84) - t)
    n = 16 if main else 12
    for i in range(-n,n):
        u, end = i/n, (i+1)/n
        for j in range(-4,4):
            a,b = j/4,(j+1)/4
            corners = [surface(u,a),surface(end,a),surface(end,b),surface(u,b)]
            f.q(*corners, shade('536083',.94+.035*((i+j)%4)))
            inside = [(x,y,h-t) for x,y,h in corners]
            f.q(*reversed(inside), PLASTER)
            for k, edge in enumerate((j==-4, i==n-1, j==3, i==-n)):
                if edge:
                    l = (k+1)%4
                    f.q(inside[k], inside[l], corners[l], corners[k], WHITE)
                    f.rod(corners[k], corners[l], t*.33, WOOD, n=5)
        f.rod(surface(u,0), surface(end,0), t*.55, WOOD, n=6)
        if i%2==0:
            for side in (-1,1):
                f.rod(surface(u,0),surface(u,side),t*.16,'7380a4',n=4)
    for u in (-1,1):
        f.b(u*span,0,height-.5*t,.67*t,.98*t,t,WOOD)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y,h = surface(sx*.31,sy*.68)
            f.rod((x,y,0),(x,y,h-.02),t*.63,WOOD,n=8)
            f.rod((x,y,h*.62),surface(sx*.61,sy*.65),t*.32,WOOD,n=5)
            f.rod((x,y,h*.71),surface(sx*.09,sy*.68),t*.31,WOOD,n=5)
            _lamp(f,x*.77,y*.77,.06,.42 if main else .28)
            f.b(x*.77,y*.77,.046,t*2.95,t*2.95,.12,WOOD)


def _deck(f, radius, damaged):
    n = 32 if radius>5 else 24
    bed = radius-.19
    def point(i, z):
        return bed*cos(i*tau/n), bed*sin(i*tau/n), z
    f.rod((0,0,-.39),(0,0,-.15),radius*.976,STONE,radius,n=n)
    f.rod((0,0,-.15),(0,0,0),radius,'e6d9c8',n=n)
    for j in range(n):
        f.rod(point(j,0),point(j,.21 if damaged and j==17 else 1.12),.079,RED,n=6)
        if damaged and j in (16,17):
            if j==16:
                f.rod(point(j,1.05),point(j+.19,1.03),.077,RED,n=6)
                f.rod(point(j+2,1.05),point(j+1.74,1.06),.077,RED,n=6)
                path = [point(j+i/5,.96-.27*sin(pi*i/10)) for i in range(11)]
                for a,b in zip(path,path[1:]):
                    f.rod(a,b,.048,'a47a50',n=6)
                for k in (j,j+2):
                    f.rod(point(k,.87),point(k,1.01),.116,'ba9466',n=7)
            continue
        for h,t in ((.46,.047),(1.07,.078)):
            f.rod(point(j,h),point(j+1,h),t,RED,n=6)


def _stairs(front, floor, reach, width, z):
    landing = z(*front.at(0,reach+.84)[:2]) - front.h
    count = max(1,ceil((floor-landing)/.185))
    spacing = min(.32,1.38/count)
    for i in range(count):
        h = floor + (landing-floor)*i/count
        x = reach+(i+.5)*spacing
        low = min(h-.11,z(*front.at(0,x)[:2])-front.h-.18,landing-.21)
        front.b(0,x,(h+low)*.5,width,spacing,h-low,STONE,True)


def _tower(k, f, w, d, height, bottom, info, z):
    main = k==205
    r = 7.35 if main else 3.85
    deck = height-(12.3 if main else 6.97)
    start = 8.7 if main else 3.7
    # A broad single hall supports the narrow white shaft.
    f.b(0,0,(bottom+.68)/2,w,d,.68-bottom,STONE,True)
    f.b(0,0,(start+.68)/2,w-.24,d-.24,start-.68,PLASTER,True)
    for j in range(4):
        x,y = (w,d) if j%2==0 else (d,w)
        side = f.sub(0,0,a=pi*j/2).sub(0,y/2-.12)
        for s in (-1,1):
            side.b(s*(x/2-.32),.02,(start+.68)/2,.31,.24,start-.68,WOOD)
            _window(side,x*.315*s,start*.53,x*.108,1.28 if not main else 1.86)
            if main:
                _window(side,x*.157*s,start*.53,x*.105,1.86)
    _door(info['f'].sub(0,-.12),2.39 if main else 1.45,.68,3.5 if main else 2.39)
    _stairs(info['f'],.68,0,2.98 if main else 1.93,z)
    _hip(f,w,d,start,start+(7.6 if main else 2.7),TILE[1],1.4 if main else .44)
    bottom_radius, neck = (5.29,3.29) if main else (2.05,1.58)
    collar = deck-r*.6
    def radius(h):
        return bottom_radius + (neck-bottom_radius)*(h-start)/(collar-start)
    f.rod((0,0,start),(0,0,collar),bottom_radius,WHITE,neck,n=24,solid=True)
    for h in (start+(collar-start)*.43, collar-.73):
        f.rod((0,0,h-.26),(0,0,h),radius(h)+.09,STONE,radius(h)+.27,n=24)
        f.rod((0,0,h),(0,0,h+.16),radius(h)+.27,PLASTER,n=24)
    for j in range(4):
        side=f.sub(0,0,a=pi*.5*j)
        for level in ((.29,.57,.81) if main else (.66,)):
            h = start + level*(collar-start)
            _window(side,0,h,.76 if main else .42,1.52 if main else .89,radius(h))
    f.rod((0,0,collar),(0,0,deck-.38),neck,PLASTER,r*.965,n=32)
    top = f.sub(0,0,deck,WINGS[k])
    _deck(top,r,k==209)
    _wings(top,r,height-deck,main)


def _gate(f, w, d, h, height, z, k):
    """Pair of abutments with an open carriageway. Eastern footpath at 217."""
    if d>w:
        f,w,d = f.sub(0,0,a=pi/2),d,w
    small = k==0
    passage = 10.1 if small else 6.69 if k==217 else 6.2
    opening = 4.52 if small else 5.82
    thickness = w/2-passage-(.4 if k==216 else .11)
    for side in (-1,1):
        x = side*(passage+thickness/2)
        for j in (-1,1):
            narrow = k==217 and side==1
            y = j*(.25 if narrow else d/2-.59)
            depth = .45 if narrow else 1.17
            support = f.sub(x,y)
            low = _foot(support,thickness,depth,z)
            support.b(0,0,(low+.68)/2,thickness,depth,.68-low,STONE,True)
            support.b(0,0,(.68+opening)/2,thickness*.75,depth*.86,opening-.68,WOOD,True)
            if narrow:
                support.rod((0,0,opening-2.2),(0,j*2.9,opening),.21,WOOD,n=6)
            support.b(0,0,opening-.39,thickness+.16,1.16,.28,INK)
            support.b(0,0,opening-.15,thickness+.82,1.25,.25,WOOD)
            _lamp(support,0,.78*j,opening-1.43,.22)
            support.b(0,j*.61,opening-1.51,.61,.77,.15,WOOD)
        if k!=217:
            f.b(x,0,opening/2,thickness*.68,d-1.37,opening,'594d4c',True)
            for row in (1.,2.26,3.48):
                f.b(x,0,row,thickness*.72,d-1.23,.147,INK)
    f.b(0,0,opening+.26,w,d,.52,WOOD)
    f.b(0,0,(h+opening+.52)/2,w-.24,d-.21,h-opening-.52,PLASTER)
    for j in (0,1):
        side = f.sub(0,0,a=j*pi).sub(0,d/2-.105)
        for x in (-.36, 0, .36):
            _window(side,w*x,(h+opening+.5)/2,w*.11,min(1.34,h-opening-1.01))
        for x in (-.46,-.2,.2,.46):
            side.b(x*w,0,(h+opening)/2,.21,.28,h-opening,WOOD)
    _hip(f,w,d,h,height,TILE[k%3],.88)


def _bird(f, c):
    # Folded body, two pleated wings, pointed tail and bent neck.
    tail, neck = (-.116,0,.087),(.101,0,.089)
    belly, back = (0,0,-.045),(-.013,0,.034)
    for side in (-1,1):
        a,b = (-.051,side*.018,0),(.042,side*.015,0)
        crest,tip = (-.011,side*.068,.035),(-.031,side*.164,.092)
        f.tri(belly,a,b,c)
        f.tri(a,b,back,c)
        f.tri(tail,a,back,c)
        f.tri(b,neck,back,c)
        f.tri(a,crest,tip,c)
        f.tri(crest,b,tip,shade(c,.91))
        f.tri(a,b,crest,c)
    f.tri(neck,(.117,0,.106),(.146,0,.078),c)


def _cranes(front):
    rng = Random(218)
    hues = ['fffcf0','fffaf5','fffaf5','fffcf0','aec7c9','edbd73','6888aa','d89484','759486']
    for j in range(40):
        x = (j-19.5)*.327
        if abs(x)<1.42:
            continue
        loose = j==26
        count = rng.randrange(10,18)
        top = 6.04
        offset = .81 if loose else .17
        bottom = top - offset - .204*count
        line = front.sub(x,1.16)
        line.rod((0,0,top),(0,0,bottom),.012 if not loose else .007,'a08c79',n=4)
        if loose:
            line.rod((0,0,top-.08),(-.073,0,top-.27),.012,'b79b7f',n=4)
            line.rod((0,0,top-.09),(.045,.025,top-.18),.011,'b79b7f',n=4)
        for i in range(count):
            c = rng.choice(hues) if i<5 else rng.choice(hues[:4])
            _bird(line.sub(0,0,top-offset-i*.204,pi/2+rng.uniform(-.83,.83)),c)


def _prayers(z):
    f=Frame(26220.6,11810.,z(26220.6,11810.),1.571,'Timber')
    for side in (-1,1):
        f.b(side*.98,0,.92,.109,.12,1.98,WOOD)
        f.b(side*.98,0,.083,.286,.27,.166,STONE)
    for j in range(3):
        h=.85+.41*j
        f.b(0,0,h,2.12,.052,.044,'896548')
        for i in range(12):
            q=f.sub(-.88+i*.16,0,h,.48*sin(i+j))
            q.b(0,0,-.062,.067,.054,.181,WHITE)
            q.b(0,0,-.153,.117,.031,.062,PLASTER,rot=.68)
    f.b(0,0,1.88,2.34,.42,.09,TILE[0])


def _hall(k, f, w, d, h, height, bottom, g, info, z):
    temple = k in (218,219,220)
    split = 1 if temple or k==13385 else round(h/3)
    floor = .57 if temple else .27
    f.b(0,0,(bottom+floor)/2,w,d,floor-bottom,STONE,True)
    f.b(0,0,(h+floor)/2,w-.1,d-.1,h-floor,PLASTER,True)
    for edge in edges(g):
        span = edge.length
        wall = along(edge,f.h)
        entrance = edge.equals(info['edge'])
        bays = max(1,round(span/(3.34 if temple else 3.98)))
        unit = span/bays
        wall.b(span/2,.13,h-.19,span,.44,.32,WOOD)
        if temple:
            wall.b(span/2,.61,floor-.105,span+2.44,1.22,.21,'dfd7c9')
            wall.b(span/2,.55,(floor+bottom)/2-.12,span+2.2,1.1,floor-bottom-.24,STONE)
        for i in range(bays+1):
            x=i*unit
            if entrance and abs(x+info['left'])<1.46:
                continue
            wall.b(x,.03,(h+floor)/2,.21,.26,h-floor,WOOD)
            if temple:
                wall.b(x,.96,(h+floor)/2,.23,.23,h-floor,WOOD)
                wall.b(x,.96,h-.33,.42,.48,.24,INK)
                wall.b(x,.96,floor+.16,.33,.33,.32,STONE)
        for i in range(bays):
            x=(i+.5)*unit
            for j in range(split):
                if j==0 and entrance and abs(x+info['left'])<1.46+unit*.29:
                    continue
                _window(wall,x,floor+(h-floor)*(j+.51)/split,
                        min(unit*.58,1.96),2.13 if temple else 1.12)
    _door(info['f'],2.34 if temple else 1.85,floor,3.35 if temple else 2.33)
    _stairs(info['f'],floor,1.22 if temple else 0,2.86,z)
    _hip(f,w,d,h,height,TILE[k%3],1.53 if temple else .69)
    if k==218:
        _cranes(f.sub(-w/2,0,a=pi/2))


def _shrine(f, w, d, h, height, low, k):
    bell = k==16562
    f.b(0,0,(low+.24)/2,w,d,.24-low,STONE,True)
    for sx in (-1,1):
        for sy in (-1,1):
            post=f.sub(sx*(w/2-.24),sy*(d/2-.24))
            t=.31 if bell else .147
            post.b(0,0,h/2,t,t,h,WOOD,True)
            post.b(0,0,h-.25,t*1.74,t*1.66,.28,WOOD)
            post.b(0,0,.38,t*1.53,t*1.53,.28,STONE)
    _hip(f,w,d,h,height,TILE[k%3],.78 if bell else .324)
    if bell:
        metal='516563'
        f.b(0,0,h-.13,w,.36,.26,WOOD)
        f.rod((0,0,2.42),(0,0,h),.12,INK)
        f.rod((0,0,.8),(0,0,2.37),.847,metal,.67,n=18)
        f.rod((0,0,2.37),(0,0,2.68),.68,metal,.26,n=18)
        for a,r in ((.8,.936),(1.21,.845),(2.14,.736)):
            f.rod((0,0,a),(0,0,a+.087),r,'74827b',n=18)
        f.rod((.92,0,1.23),(2.82,0,1.23),.145,'715039')
        for x in (1.19,2.53):
            f.rod((x,0,1.23),(x,0,h),.038,'a98864')
    else:
        stone = shade('a6a8ac',.91+(k%4)*.035)
        f.b(0,0,.49,1.36,1.16,.5,stone)
        f.ball(0,-.18,1.12,.298,stone,1.29,1.51)
        head=f.sub(0,.079,1.59,.13*(k%5-2))
        head.ball(0,0,0,.308,stone,1.012,.89,n=8)
        head.rod((0,.16,-.04),(0,.41,-.113),.18,stone,.059)
        head.ball(0,.41,-.113,.051,WOOD)
        for side in (-1,1):
            head.rod((side*.165,-.02,.13),(side*.241,-.037,.46),.145,stone,.022)
            head.ball(side*.151,.248,.022,.036,WOOD,1,.69)
            f.rod((side*.14,.08,.76),(side*.14,.019,1.28),.073,stone,.089)
        f.rod((-.17,-.38,.86),(-.396,-.14,.996),.086,stone,.14)
        f.rod((-.396,-.14,.996),(-.311,.113,1.23),.14,stone,.033)
        f.rod((0,.62,.58),(0,.62,.77),.114,stone,.256,n=10)
        f.rod((0,.62,.77),(0,.62,.784),.217,'82b7c2',n=10)


def special(p, g, levels, z, info):
    k = p['id']
    if k not in IDS:
        return False
    part = p['parts'][0]
    base, _, wall, total, _ = levels[k]
    w,d = part['w'],part['d']
    f = Frame(part['x'], part['y'], base, part['angle'], 'Walls')
    if k in (215,216,217):
        _gate(f,w,d,wall,total,z,k)
    else:
        bottom = _foot(f,w,d,z)
        if k in WINGS:
            _tower(k,f,w,d,total,bottom,info,z)
        elif k==16562 or k in SHRINES:
            _shrine(f,w,d,wall,total,bottom,k)
        else:
            _hall(k,f,w,d,wall,total,bottom,g,info,z)
    if k==205:
        entry = Frame(25600.6,11851.,z(25600.6,11851.),-.117,'Walls')
        _gate(entry,22.84,2.87,6.68,8.17,z,0)
    if k==218:
        _prayers(z)
    return True
