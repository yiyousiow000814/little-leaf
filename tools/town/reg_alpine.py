"""Outdoor cableways, rope bridges and alpine equipment. No riders."""
from math import atan2, ceil, cos, pi, sin
from collections import Counter
import json

import numpy as np
import shapely as sh
from mesh import Frame
from town_traffic import features, ribbon, run, slab, Suspension, IRON, WOOD, STEEL, STRAW, RED, GOLD, GLASS, SIGNS

KINDS = set('wagon2 sled sledge skirack stake_g stake_b stake_r gate_r gate_b skier'.split())
SNOW,ICE,BLUE = 'e9eff5','bdcfdf','4877a0'


def gear(f,k,s,z,rng):
    color = rng.choice((RED,BLUE,'af6538','43726f'))
    if k=='wagon2':
        return wagon(f,z)
    if k.startswith(('gate_','stake_')):
        color = {'r':'ca4334','b':'3a70aa','g':'4a8365'}[k[-1]]
        if k.startswith('gate_'):
            for side in SIGNS:
                f.rod((side*.912,0,-1.44),(side*.912,0,2.289),.052,color,n=5)
                f.q((side*.912,0,1.432),(0,.096,1.364),(0,.096,2.008),(side*.912,0,2.076),color)
        else:
            f.rod((0,0,-.282),(0,0,1.817),.055,color,n=5)
            f.rod((0,0,1.203),(0,0,1.395),.06,STRAW,n=5)
            f.b(0,0,1.736,.573,.088,.234,color)
        return
    if k=='skirack':
        for side in SIGNS:
            f.b(0,.458*side,1.028,3.993,.084,.124,WOOD)
            for j in SIGNS:
                f.rod((1.819*j,.867*side,-.632),(1.819*j,0,1.746),.065,WOOD,n=5)
            for i in range(rng.randint(4,7)):
                x = -1.564+i*.472
                c = rng.choice((BLUE,RED,STRAW,GOLD))
                for u in SIGNS:
                    xx = x+u*.092
                    f.rod((xx,side*.668,-.129),(xx,side*.337,1.841),.082,c,n=4)
                    f.rod((xx,side*.496,.904),(xx,side*.47,1.039),.086,IRON,n=4)
        return
    if k=='skier':
        q = Suspension(f,z,.828,.159)
        for side in SIGNS:
            t = side*.159
            q.b(0,t,.069,1.816,.123,.078,color)
            q.rod((.852,t,.069),(1.019,t,.173),.064,color,n=4)
            q.b(.072,t,.149,.346,.084,.112,IRON)
            f.rod((-.217,t*2,-.228),(-.364,t*2.3,1.189),.023,IRON,n=5)
            f.rod((-.364,t*2.3,1.189),(-.387,t*2.349,1.367),.047,color,n=5)
        return
    a,b = (1.829,.58) if k=='sled' else (1.029*s,.414*s)
    q = Suspension(f,z,a*.823,b)
    for side in SIGNS:
        y = b*side
        q.b(0,y,.093,2*a,.104,.134,STEEL)
        q.rod((a-.049,y,.096),(a+.236,y,.321),.076,WOOD,n=5)
        q.rod((a+.236,y,.321),(a+.112,y,.469),.071,WOOD,n=5)
        q.b(0,y,.427,a*2+.188,.094,.126,color)
        for j in SIGNS:
            q.b(a*.726*j,y,.216,.081,.087,.421,WOOD)
        q.rod((a+.166,y,.449),(a+.46,0,.163),.017,'ab8353',n=4)
    for i in range(7):
        q.b(0,b*(i-3)*.311,.391,a*1.907,.271*b,.082,'b88255')


def chair(q,name):
    q.rod((0,0,.071),(0,0,-1.777),.042,IRON,n=5)
    if name=='tow':
        q.rod((0,-.584,-1.758),(0,.584,-1.758),.055,RED,n=5)
        return
    if name=='chair':
        q.b(-.372,0,-2.148,.12,1.831,.722,BLUE)
        q.b(-.043,0,-2.496,.697,1.828,.143,IRON)
        for j in SIGNS:
            q.rod((0,0,-1.689),(-.373,j*.813,-1.861),.039,IRON,n=5)
            q.rod((-.351,j*.839,-2.064),(.381,j*.839,-2.064),.037,RED,n=5)
        return
    q.b(0,0,-2.392,2.38,2.123,1.287,GLASS)
    q.b(0,0,-3.293,2.448,2.17,.779,RED)
    q.b(0,0,-1.714,2.527,2.218,.214,STRAW)
    q.b(0,0,-3.736,2.252,1.984,.154,IRON)
    for j in SIGNS:
        for u in (-1.137,0,1.137):
            q.b(u,j*1.051,-2.411,.107,.084,1.275,RED)
        q.b(0,j*1.088,-3.081,2.394,.047,.14,STRAW)
        q.b(j*1.201,0,-2.395,.086,.089,1.226,RED)


def cable(g,topo,name):
    """Profile a pair of haul ropes, with sag and level, gravity-hung cars."""
    span,spacing,clearance,width = {
        'tow':(26,14,3.27,.94), 'chair':(37,25,6.834,1.66),
        'cable':(67,87,12.83,2.047)}[name]
    line = g.intersection(sh.box(*topo.bounds))
    if line.is_empty:
        return
    s,x,y,a = run(line,span)
    base = np.asarray(topo.ground(x,y))
    # The canyon ski shuttle crosses the valley in one span, with no
    # intermediate towers in the gorge.
    if name=='cable' and g.length<300:
        s,x,y,a,base = (v[[0,-1]] for v in (s,x,y,a,base))
    levels = base+clearance
    sag = .021*np.diff(s)
    # Stations wrap the wheel houses, so the cables enter below the roof.
    for edge in (0,-1):
        if name=='cable' and min(sh.Point(x[edge],y[edge]).distance(sh.Point(q)) for q in (g.coords[0],g.coords[-1]))<1:
            levels[edge] = base[edge]+5.192
    for i in range(len(s)-1):
        t = np.linspace(0,1,33)
        xx = x[i]+t*(x[i+1]-x[i])
        yy = y[i]+t*(y[i+1]-y[i])
        curve = levels[i]+t*(levels[i+1]-levels[i])-4*sag[i]*t*(1-t)
        low = np.max(topo.ground(xx,yy)+min(4.664,clearance-.521)-curve)
        if low>0:
            levels[i:i+2] += low
    for i,(xx,yy,theta,z) in enumerate(zip(x,y,a,levels)):
        end = i in (0,len(s)-1)
        if end and name=='cable':
            continue
        q = Frame(xx,yy,z,theta,'traffic')
        q.rod((0,0,base[i]-z-.527),(0,0,.222),.32,STEEL,.155,n=8,solid=True)
        q.b(0,0,.228,.438,width*2+.56,.224,IRON)
        for side in SIGNS:
            q.rod((0,0,-1.323),(0,side*width,.181),.093,STEEL,n=5)
            q.rod((0,side*width-.155,.113),(0,side*width+.155,.113),.221,IRON,n=8)
    t = np.unique(np.r_[s,np.arange(0,line.length,5.127),np.arange(spacing*.512,line.length-6,spacing)])
    idx = np.clip(np.searchsorted(s,t)-1,0,len(s)-2)
    fraction = (t-s[idx])/(s[idx+1]-s[idx])
    levels = np.interp(t,s,levels)-4*sag[idx]*fraction*(1-fraction)
    samples = [Frame(*r,'traffic') for r in zip(np.interp(t,s,x),np.interp(t,s,y),levels,np.interp(t,s,a))]
    f = Frame(key='traffic')
    for j in SIGNS:
        for u,v in zip(samples,samples[1:]):
            f.rod(u.at(0,j*width),v.at(0,j*width),.036,IRON,n=4)
        for d in np.arange(spacing*.512,line.length-6,spacing):
            q = samples[np.searchsorted(t,d)]
            chair(q.sub(0,j*width,0,pi if j<0 else 0),name)


def snowline(g,k,topo):
    area = sh.box(*topo.bounds)
    f = Frame(key='traffic')
    for line in sh.get_parts(g.intersection(area)):
        if line.length<.27:
            continue
        s,x,y,a = run(line,1.414 if k=='skitrack' else 2.759)
        heights = topo.ground(x,y)
        pts = [Frame(*v,'traffic') for v in zip(x,y,heights,a)]
        for i,(u,v) in enumerate(zip(pts,pts[1:])):
            if k=='skitrack':
                for side in SIGNS:
                    def pt(q,r):
                        xx,yy,_ = q.at(0,side*r)
                        return xx,yy,topo.ground(xx,yy)+.057
                    f.q(pt(u,.118),pt(v,.118),pt(v,.229),pt(u,.229),ICE)
            else:
                u.rod((0,0,-.344),(0,0,1.439),.059,RED,n=5)
                for z in (.193,.637,1.018,1.348):
                    ribbon(f,u,v,0,0,z,z+.067,'d36f3f')
                for j in range(5):
                    t = (j+.5)/5
                    p = ((1-t)*x[i]+t*x[i+1],(1-t)*y[i]+t*y[i+1],(1-t)*heights[i]+t*heights[i+1])
                    f.b(p[0],p[1],p[2]+.806,.028,.027,1.213,'d36f3f')

def skybridge(g,start,end,sag):
    # The two endpoints touch tower walls just below the top storey eaves.
    s,x,y,a = run(g,.429)
    t = s/s[-1]
    z = (1-t)*start+t*end-4*sag*t*(1-t)
    pts = [Frame(*v,'traffic') for v in zip(x,y,z,a)]
    deck = Frame(key='traffic')
    for i,(q,r) in enumerate(zip(pts,pts[1:])):
        ribbon(deck,q,r,-1.167,1.167,-.092,-.092,WOOD,True)
        ribbon(deck,q,r,-1.167,1.167,0,0,('bd9163','bd936b','b07d51','b48960')[i%4])
        for j in SIGNS:
            if i%4==0:
                q.b(0,j*1.095,.513,.084,.097,1.346,WOOD)
            ribbon(deck,q,r,1.164*j,1.164*j,-.19,.02,'805837')
    for i in range(0,len(pts)-1,4):
        q,r = pts[i],pts[min(i+4,len(pts)-1)]
        for j in SIGNS:
            for h in (1.121,.487):
                deck.rod(q.at(0,j*1.096,h),r.at(0,j*1.096,h),.052,'947044',n=5)
            deck.rod(q.at(0,j*1.096,.478),r.at(0,j*1.096,1.114),.019,WOOD,n=4)


def narrow(g,z):
    s,x,y,a = run(g,.739)
    pts = [Frame(u,v,z(u,v),angle,'traffic') for u,v,angle in zip(x,y,a)]
    deck = Frame(key='traffic')
    for q,r in zip(pts,pts[1:]):
        q.b(0,0,.062,.228,2.004,.157,WOOD)
        for j in SIGNS:
            edge = .68*j
            ribbon(deck,q,r,edge-.052,edge+.052,.229,.229,STEEL)
            ribbon(deck,q,r,edge,edge,.082,.229,IRON)


def wagon(f,z):
    q = Suspension(f,z,1.597,.68)
    q.b(0,0,.817,4.871,1.737,.32,IRON,True)
    q.b(0,0,1.262,4.438,1.573,.73,'705646',True)
    for j in SIGNS:
        q.q((-2.217,.77*j,.912),(2.217,.77*j,.912),(2.58,.983*j,2.11),(-2.58,.983*j,2.11),'a05b38')
        q.q((2.217*j,-.77,.912),(2.217*j,.77,.912),(2.58*j,.983,2.11),(2.58*j,-.983,2.11),'83482e')
        q.b(0,j*.96,2.121,5.251,.135,.134,IRON)
        q.b(j*2.568,0,2.121,.135,1.895,.134,IRON)
        for x in (-2.094,-1,0,1,2.094):
            q.rod((x,.771*j,.879),(x,.997*j,2.121),.07,STEEL,n=4)
        for x in (-1.597,1.597):
            q.rod((x,.56*j,.546),(x,.836*j,.546),.312,IRON,n=10)
            q.rod((x,.83*j,.546),(x,.866*j,.546),.127,STEEL,n=8)


def lines(D,topo,z):
    counts = Counter()
    if D.name not in ('云端城市','雪山村庄','旧城区','雾泉乡'):
        return {}
    heights = {r[0]:r[1] for r in json.loads((D/'地图/房子高度.json').read_bytes())['房子']}
    for p,g in features(D,'线状物'):
        k = p['kind']
        if k=='skyb':
            j = counts[k]
            skybridge(g,heights[19+2*j]+16.19,heights[20+2*j]+16.19,(.53,1.79,1.89,2.17,1.09,1.88)[j])
        elif k in ('lift','cable'):
            cable(g,topo,p.get('name','cable'))
        elif k in ('skitrack','safenet'):
            snowline(g,k,topo)
        elif k=='narrow':
            narrow(g,z)
        else:
            continue
        counts[k] += 1
    return dict(counts)
