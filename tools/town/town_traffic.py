"""Little Leaf Town transport. All triples are east, south, elevation in metres."""
import json
import random
from collections import Counter
from pathlib import Path
from math import atan2, ceil, cos, hypot, pi, sin

import numpy as np
import shapely as sh
from shapely.ops import substring
from mesh import Frame, shade, collision

HOUSES = {1926,1927,1928,1929,13308,13309,13310,17351,17352,17353,17354}
# Length, width, roof height, rear and front window fractions, paint.
CARS = {'car':(5.1,2.35,2.16,-.69,.56,'60859a'),
        'car_r':(5.1,2.28,2.16,-.76,.51,'b34736'),
        'car_y':(4.5,2.35,2.18,-.71,.58,'dbaa41'),
        'car_v':(3.8,1.78,1.89,-.85,.64,'926994'),
        'car_g':(4.8,2.36,2.29,-.88,.59,'59806a'),
        'car_b':(5.1,2.34,2.2,-.75,.59,'457b9b'),
        'car_w':(4.9,2.34,2.32,-.91,.64,'e6dfc9'),
        'car2':(5.1,2.38,2.21,-.65,.48,'bc7648')}
HEAVY = {'bus':(10,2.86,'567f72'),'coach_o':(11.45,2.92,'d27f41'),
         'coach_r':(11.45,2.92,'b85036'),'firetruck':(7.2,2.9,'b74230'),
         'van':(7.4,3,'d3c8b5'),'ambulance':(5.2,2.62,'f4efd9'),
         'lorry':(10.4,3.16,'5e7d88'),'gtruck':(8.2,2.49,'65906e')}
KINDS = set(CARS)|set(HEAVY)|set(('forklift digger lamp signal walksig bs_town bs_pole boom '
    'evpost psign paypost mapboard signpost lift stairs bufstop clockpole cport_v cport_w '
    'solcan sp_25 sp_35 sp_50 sp_70').split())
AREA = sh.box(7692,6060,9822,8202)
IRON,STEEL,STRAW,STONE,WOOD = '384744','79908b','f6e9cc','b8af9c','946344'
RED,BLUE,GOLD,GLASS,DARK = 'c65037','497b9d','e7ad44','51707c','303132'
SIGNS = (-1,1)


def features(D,key):
    return [(row['properties'], sh.geometry.shape(row['geometry']))
            for row in json.loads((D/'地图'/(key+'.geojson')).read_bytes())['features']]


def slab(f,x,y,h,w,d,color,solid=False):
    f.q((x-w/2,y-d/2,h),(x+w/2,y-d/2,h),(x+w/2,y+d/2,h),(x-w/2,y+d/2,h),color,solid)


def panel(f,x,y,h,w,d,color,solid=False):
    f.q((x-w/2,y,h-d/2),(x+w/2,y,h-d/2),(x+w/2,y,h+d/2),(x-w/2,y,h+d/2),color,solid)


def flank(f,x,y,h,w,d,color):
    f.q((x,y-w/2,h-d/2),(x,y+w/2,h-d/2),(x,y+w/2,h+d/2),(x,y-w/2,h+d/2),color)


def hitbox(f,x,y,h,w,d,t):
    # Use one collision hull per vehicle, independent of wheel and trim detail.
    pts = [f.at(x+i*w/2,y+j*d/2,h+k*t/2) for k in SIGNS for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for a,b,c,e in ((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        collision.extend([(pts[a],pts[b],pts[c]),(pts[a],pts[c],pts[e])])


class Suspension(Frame):
    def __init__(self,f,z,a,b):
        super().__init__(f.x,f.y,f.h,f.a,f.key)
        self.lift = self.pitch = self.roll = 0.
        self.contacts = {}
        for i in SIGNS:
            for j in SIGNS:
                v = z(*f.at(i*a,j*b)[:2])-f.h
                self.contacts[i,j] = v
                self.lift += v*.25
                self.pitch += v*i/(4*a)
                self.roll += v*j/(4*b)

    def at(self,x,y,z=0):
        return super().at(x,y,z+self.lift+x*self.pitch+y*self.roll)


def wheels(f,a,b,r,trim=False):
    for i in SIGNS:
        for j in SIGNS:
            x,y = a*i,b*j
            h = r+f.contacts[i,j]-f.lift-x*f.pitch-y*f.roll
            prev = None
            n=16 if trim else 8
            for k in range(n+1):
                u,v=x+r*cos(2*pi*k/n),h+r*sin(2*pi*k/n)
                p = u,y-.134*j,v
                q = u,y+.11*j,v
                if prev:
                    f.q(prev[0],prev[1],q,p,DARK)
                    f.tri((x,y+.11*j,h),prev[1],q,DARK)
                prev = p,q
            if trim:
                for offset,radius,colour in ((.118,.71,'9f9583'),(.133,.59,'625f60'),(.143,.465,'e2d7be'),(.151,.233,'99836a')):
                    f.rod((x,y+j*(offset-.019),h),(x,y+j*offset,h),r*radius,colour,n=14)
            else:flank(f,x,y+j*.122,h,r*.805,r*.805,STONE)


def car(f,k,scale,z,rng,trim=False):
    length,width,height,u,v,tone = CARS[k]
    a,w,h = length*scale/2,width*scale/2,height*scale
    r,ax,b = w*.357,.643*a,w-.047
    f = Suspension(f,z,ax,b)
    hitbox(f,0,0,h*.435,2*a-.075,2*w,h*.836)
    paint = shade(tone,rng.uniform(.88,1.07))
    roof = STRAW if k in ('car_g','car2','car_v') else shade(paint,1.07)
    belt = h*.57
    before = None
    for level,x0,x1,y,c in ((r*.73,-a+.13,a-.13,w-.11,IRON),
            (r*1.32,-a+.024,a-.024,w,shade(paint,.8)),(belt-.128,-a+.04,a-.06,w,paint),
            (belt,-a+.146,a-.26,w-.081,shade(paint,1.045))):
        cut = .204
        ring = [(x0+cut,-y,level),(x1-cut,-y,level),(x1,-y+cut,level),(x1,y-cut,level),
                (x1-cut,y,level),(x0+cut,y,level),(x0,y-cut,level),(x0,-y+cut,level)]
        if before:
            for i in range(8):
                f.q(before[i-1],before[i],ring[i],ring[i-1],c)
        before = ring
    for i in range(1,7):
        f.tri(ring[0],ring[i],ring[i+1],c)
    x0,x1 = a*u,a*v
    l,m = x0+.28,x1-.46
    for side in SIGNS:
        y,t = side*(w-.12),side*(w-.218)
        f.q((x0,y,belt),(x1,y,belt),(m,t,h-.137),(l,t,h-.137),GLASS)
        for p,q in ((x0,l),((x1+x0)/2,(m+l)/2),(x1-.095,m-.095)):
            f.q((p,y+side*.012,belt),(p+.094,y+side*.012,belt),
                (q+.094,t+side*.012,h-.137),(q,t+side*.012,h-.137),paint)
        panel(f,0,side*(w+.006),belt-.217,2*a-.612,.049,STRAW)
        panel(f,.08,side*(w+.011),belt-.345,.211,.061,IRON)
        flank(f,a-.044,.46*w*side,belt-.291,.335,.215,'ffe4a3')
        flank(f,-a+.024,.49*w*side,belt-.291,.235,.212,'ae2822')
        f.b(side*(a-.069),0,.526, .138,1.53*w,.111,STONE)
    for x,t in ((x0,l),(x1,m)):
        f.q((x,-w+.12,belt),(x,w-.12,belt),(t,w-.218,h-.137),(t,-w+.218,h-.137),'587783')
    f.b((l+m)/2,0,h-.076,m-l+.136,2*w-.306,.155,roof)
    flank(f,a-.024,0,belt-.342,.68,.144,IRON)
    if trim:
        for side in SIGNS:
            panel(f,.41*side,w*side-side*.083,belt-.118,.224,.037,'f1dfbb')
            f.b(.53*a,side*(w+.036),belt+.102,.186,.161,.097,paint)
    wheels(f,ax,b,r,trim)


def heavy(f,k,z):
    length,width,c = HEAVY[k]
    a,w = length/2,width/2
    bus = k in ('bus','coach_r','coach_o')
    h = 3.49 if bus else (2.64 if k=='ambulance' else 3.11)
    f = Suspension(f,z,.64*a,w-.054)
    f.b(0,0,.957,2*a,2*w,1.186,c,True)
    f.b(0,0,(1.55+h)/2,2*a-.149,2*w-.144,h-1.55,GLASS,True)
    f.b(0,0,h,2*a-.074,2*w-.065,.216,STRAW)
    wheels(f,.64*a,w-.054,.513)
    for side in SIGNS:
        for j in range(7 if bus else 2):
            x = a-.112-j*(2*a-.224)/6 if bus else a-.112-j*1.93
            f.b(x,side*(w-.084),(1.55+h)/2,.148,.198,h-1.55,c)
        panel(f,0,side*(w+.007),1.34,2*a-.073,.18,RED if k=='ambulance' else STRAW)
        flank(f,a+.012,.702*side,.993,.37,.208,'fff1bc')
    if not bus:
        freight = '678967' if k=='gtruck' else 'd4cebb'
        f.b(-1.076,0,(1.4+h)/2,length-2.14,2*w+.043,h-1.16,freight)
        for side in SIGNS:
            for j in range(5):
                panel(f,-a+.162+j*(length-2.6)/4,side*(w+.027),(.22+h)/2+.61,.066,h-1.38,c)
        if k in ('firetruck','ambulance'):
            f.b(a-1.03,0,h+.196,.341,1.68,.211,BLUE)
            for side in SIGNS:
                panel(f,-.838,side*(w+.042),2.02,.524,.163,RED)
                panel(f,-.838,side*(w+.042),2.023,.164,.517,RED)
        if k=='firetruck':
            for j in SIGNS:
                f.b(-.336,j*.418,h+.268,6.15,.078,.092,IRON)
            for j in range(12):
                f.b(-3+.49*j,0,h+.274,.052,.86,.08,STEEL)
    else:
        f.b(-.716,0,h+.23,2.91,1.43,.306,STEEL)
    f.b(a,0,.672,.154,width,.155,STONE)
    flank(f,a+.017,0,1.16,.852,.144,IRON)


def machine(f,k):
    small = k=='forklift'
    w = .55 if small else 1.41
    for side in SIGNS:
        f.b(-.224,side*w,.32,1.71 if small else 3.844,.212 if small else .66,.63,DARK)
    f.b(-.252,0,.85,1.91 if small else 3.671,2*w,.729,GOLD,True)
    f.b(-.249,0,1.72,1.31,1.04,1.186,GLASS)
    f.b(-.249,0,2.351,1.405,1.16,.156,GOLD)
    if small:
        for side in SIGNS:
            f.b(.712,.432*side,1.49,.11,.126,2.897,IRON)
            f.b(1.134,.432*side,.167,.933,.107,.084,IRON)
    else:
        f.rod((.757,0,.97),(2.037,0,4.31),.336,GOLD)
        f.rod((2.037,0,4.31),(3.507,0,.84),.238,GOLD)
        f.b(3.632,0,.536,1.29,1.84,1.015,IRON,True)


def canopy(f,k,z,rng):
    solar = k=='solcan'
    w,d = (2.14,2.477) if solar else (2.8,1.68)
    def floor(x,y):
        return z(*f.at(x,y)[:2])-f.h
    height = (3.17 if solar else 2.57)+max(floor(w*i,d*j) for i in SIGNS for j in SIGNS)
    for s in SIGNS:
        y = (d-.148)*s
        for x in (-w+.148,w-.148):
            base = floor(x,y)
            f.b(x,y,(height+base)/2,.122,.126,height-base+.09,IRON if solar else WOOD,True)
        f.b(0,y,height,w*2,.116,.181,IRON if solar else WOOD)
    if solar:
        f.b(0,0,height+.163,w*2,d*2,.133,STEEL)
        for j in range(4):
            for i in range(5):
                slab(f,(i-2)*.844,(j-1.5)*1.216,height+.239,.814,1.189,rng.choice(('375574','355271','435f79')))
    elif k=='cport_v':
        for j in range(7):
            f.b((j-3)*.866,0,height+.128,.109,2*d,.164,WOOD)
        for j in range(17):
            x,y = rng.uniform(-2.2,2.2),rng.uniform(-1.28,1.28)
            f.rod((x,y,height+.187),(x,y,height+.538),rng.uniform(.43,.865),
                  rng.choice(('799143','527543','71954d')),.307,n=5)
    else:
        for j in SIGNS:
            for i in range(14):
                x = (i-7)*.4
                f.q((x,0,height+.819),(x+.4,0,height+.819),(x+.4,j*d,height+.111),
                    (x,j*d,height+.111),shade('a76c48',rng.uniform(.9,1.07)))
        f.b(0,0,height+.84,5.68,.129,.094,WOOD)


def shelter(f,pole,accent):
    if not pole:
        f.b(0,-.81,1.485,4.842,.091,2.714,'829e9d',True)
        for x in (-2.266,0,2.266):
            f.b(x,-.794,1.258,.138,.177,3.118,IRON)
            f.b(x,0,2.807,.117,1.868,.139,IRON)
        f.b(0,0,2.985,4.989,1.927,.213,accent)
        f.b(0,.96,2.994,4.948,.046,.096,STRAW)
        for j in range(3):
            f.b(-.388,-.61+j*.173,.518,3.102,.151,.082,WOOD)
        for x in (-1.74,.94):
            f.b(x,-.418,.231,.118,.366,.542,IRON,True)
        f = f.sub(2.154,.535,0)
    f.rod((0,0,-.386),(0,0,2.655),.073,IRON,n=6)
    f.b(0,0,2.272,.696,.132,.703,accent)
    for j in SIGNS:
        panel(f,0,j*.074,2.259,.457,.374,STRAW)
        panel(f,0,j*.08,2.284,.329,.118,IRON)
        for x in (-.143,.143):
            panel(f,x,j*.084,2.041,.079,.109,IRON)


def equipment(f,k,s):
    if k=='boom':
        f.b(0,0,.584,.462,.514,1.33,IRON,True)
        for i in range(12):
            f.rod((.105*s*i,0,1.03+.408*s*i),(.105*s*(i+1),0,1.03+.408*s*(i+1)),.109,RED if i%2 else STRAW,n=4)
    elif k in ('evpost','paypost'):
        c = '5c8a6d' if k=='evpost' else BLUE
        f.b(0,0,.814,.51,.382,1.758,c,True)
        f.b(0,0,1.719,.543,.421,.133,STRAW)
        panel(f,0,.197,1.26,.398,.365,IRON)
        panel(f,0,.204,1.308,.293,.19,'aecace')
        if k=='evpost':
            for i in range(9):
                def wire(j):
                    return -.237-.246*sin(j*pi/9),0,1.458-.128*j
                f.rod(wire(i),wire(i+1),.036,DARK,n=4)
        else:
            f.b(0,.212,.796,.367,.134,.083,GOLD)
    elif k=='psign':
        f.b(0,0,.995,.11,.11,2.394,IRON,True)
        f.b(0,0,2.173,.883,.128,.923,BLUE)
        for j in SIGNS:
            panel(f,0,.073*j,2.271,.587,.165,STRAW)
            for x in (-.219,.219):
                panel(f,x,.075*j,2.067,.114,.134,STRAW)
            panel(f,0,.074*j,2.121,.718,.143,STRAW)
    elif k=='clockpole':
        f.rod((0,0,-.22),(0,0,3.62),.205,IRON,.103,8,True)
        for side in SIGNS:
            f.rod((0,0,3.493),(0,side*.184,3.493),.828,IRON,n=16)
            f.rod((0,side*.184,3.493),(0,side*.221,3.493),.726,STRAW,n=16)
            for u,v in ((.49,.25),(-.328,.137)):
                f.rod((0,side*.237,3.493),(u,side*.237,3.493+v),.048,IRON,n=4)
    elif k=='mapboard':
        for x in (-1.103,1.103):
            f.b(x,0,1.098,.127,.16,2.51,WOOD,True)
        f.b(0,0,1.548,2.136,.096,1.411,STRAW,True)
        f.b(0,0,2.31,2.613,.447,.148,IRON)
        path = [(-.87,1.93),(-.54,1.537),(-.09,1.537),(.41,1.208),(.845,1.208)]
        for (x,a),(u,b) in zip(path,path[1:]):
            f.rod((x,.057,a),(u,.057,b),.036,BLUE)
            f.rod((x,.056,a),(x,.093,a),.072,RED)
    elif k=='bufstop':
        for j in SIGNS:
            f.rod((0,j*.741,0),(1.07,j*.741,1.028),.13,IRON,n=5)
            f.rod((1.456,j*.741,0),(1.07,j*.741,1.028),.13,IRON,n=5)
        f.b(1.05,0,1.09,.332,2.528,.375,RED,True)
        for j in range(-1,2):
            f.b(1.05,.751*j,1.09,.342,.282,.378,STRAW)
    elif k=='signpost':
        f.b(0,0,1.263,.122,.122,2.874,WOOD)
        for i,c in enumerate((IRON,BLUE,RED)):
            q = f.sub(0,0,2.547-i*.324,i*pi*.81)
            q.b(.447,0,0,1.31,.112,.251,c)
            for a in SIGNS:
                q.tri((1.096,.056*a,.19),(1.096,.056*a,-.19),(1.349,.056*a,0),c)


def light(f,rng):
    c = rng.choice(('334940','384344','465350','393d38'))
    f.rod((0,0,-.24),(0,0,.552),.176,c,.113,n=6,solid=True)
    f.rod((0,0,.51),(0,0,3.585),.086,c,.067,n=6)
    f.rod((0,0,3.315),(0,0,3.451),.126,c,.237,n=6)
    bulb = f.sub(0,0,3.44,key='lampglass')
    bulb.rod((0,0,0),(0,0,.488),.197,'ffe3a7',.287,n=6)
    f.rod((0,0,3.911),(0,0,4.134),.382,c,.063,n=6)
    for i in range(4):
        x,y = cos(i*pi/2),sin(i*pi/2)
        f.q((x*.188-.025*y,y*.188+.025*x,3.444),(x*.188+.025*y,y*.188-.025*x,3.444),
            (x*.282+.025*y,y*.282-.025*x,3.94),(x*.282-.025*y,y*.282+.025*x,3.94),c)
    return [round(v,3) for v in f.at(0,0,3.682)]


def signal(f,walk,go):
    h = 2.26 if walk else 3.55
    f.rod((0,0,-.34),(0,0,h),.086,IRON,n=6,solid=True)
    f.b(0,.116,h,.512,.364,.89 if walk else 1.326,DARK)
    for i,c in enumerate(('c93626','e5ad37','53ce8a')):
        if walk and i==1:
            continue
        on = i==(2 if go else 0)
        q = f.sub(0,.305,h+(1-i)*(.192 if walk else .391),key='signallight' if on else 'traffic')
        q.rod((0,-.022,0),(0,.029,0),.157,c if on else shade(c,.32),n=8)
        slab(f,0,.408,q.h-f.h+.17,.381,.328,IRON)


def speed(f,num):
    f.rod((0,0,-.242),(0,0,2.247),.063,IRON,n=6)
    for j in SIGNS:
        q = f.sub(0,0,2.237,pi if j<0 else 0)
        q.rod((0,0,0),(0,.049,0),.433,RED,n=16)
        q.rod((0,.049,0),(0,.065,0),.367,STRAW,n=16)
        for x,d in zip((-.121,.121),num):
            for i,(u,v) in enumerate(((0,.17),(.084,.085),(-.084,.085),(0,0),(-.084,-.085),(.084,-.085),(0,-.17))):
                if str(i) in {'0':'012456','2':'01346','3':'01356','5':'02356','7':'015'}[d]:
                    panel(q,x+u,.073,v,.047 if u else .194,.175 if u else .043,IRON)


def run(line,step):
    xy = np.asarray(line.coords)[:,:2]
    lengths = np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))]
    s = np.linspace(0,lengths[-1],ceil(lengths[-1]/step)+1)
    x,y = (np.interp(s,lengths,v) for v in xy.T)
    angle = np.arctan2(np.gradient(y),np.gradient(x))
    return s,x,y,angle


def ribbon(f,a,b,u,v,h,k,col,solid=False):
    f.q(a.at(0,u,h),b.at(0,u,h),b.at(0,v,k),a.at(0,v,k),col,solid)


def pier(f,w,base):
    d = f.h-base
    if d<1.03:
        return
    f.b(0,0,-d/2-.47,1.12,max(1.18,1.12*w),d-.437,STONE,True)
    f.b(0,0,-.82,1.39,1.91*w,.39,'988d7d')
    f.b(0,0,-d+.145,1.69,1.29*w,.51,'887e6b')


def bridges(D,topo):
    data = json.loads((D/'地图'/'道路高度.json').read_bytes())['道路']
    deck = Frame(key='traffic')
    # The road profiles mark approximate spans. Use the mapped water
    # crossings directly, including the small southern farm bridge.
    lines = [(sh.LineString(np.array(r['线形'])[:,:2]),r) for r in data if len(r['线形'])>1]
    index = sh.STRtree([line for line,r in lines])
    spans = {}
    for p,g in features(D,'桥和隧道'):
        if p['on']=='road':
            spans[g] = lines[index.nearest(g.centroid)][1]
    # The rail overcrossing is recorded separately from bridges over water.
    for line,r in lines:
        if r['名字']=='货场路':
            for part in r['分段']:
                if part['位置']=='桥上':
                    spans[substring(line,part['起'],part['止'])] = r
    built = 0
    for g,r in spans.items():
        w = r['宽']/2+r['人行道宽']
        s,x,y,a = run(g,2.34)
        frames = [Frame(u,v,topo.road(u,v),theta,'traffic') for u,v,theta in zip(x,y,a)]
        built += 1
        path = r['种类'] in ('path','trail','track')
        c = WOOD if path else 'b3a48d'
        h = .12 if r['人行道宽'] else 0
        for i,(u,v) in enumerate(zip(frames,frames[1:])):
            ribbon(deck,u,v,-w,w,-.047,-.047,c,True)
            ribbon(deck,u,v,-w,w,-.61,-.61,'847b6e')
            for side in SIGNS:
                t = side*w
                ribbon(deck,u,v,t,t,-.634,h-.02,c)
                ribbon(deck,u,v,t,t,h+.293,h+.409,IRON)
                ribbon(deck,u,v,t,t,h+.551,h+.622,c)
                u.b(0,t,h+.425,.16,.164,1.169,c,True)
                deck.rod(u.at(0,t,h+.987),v.at(0,t,h+.987),.068,WOOD if path else IRON,n=4)
            if i%5==2 and 5<s[i]<g.length-5 and r['名字']!='货场路':
                pier(u,w,topo.ground(u.x,u.y))
    return built


def rail_segment(g,spec,level,topo,crossings,rng):
    high = spec['类型'] in ('高架','跨河桥')
    double = spec['股道']=='双线'
    width = 3.63 if double else 1.77
    off = (-1.87,1.87) if double else (0.,)
    deck = Frame(key='rail')
    s,x,y,a = run(g,2.67)
    if double:
        # Keep both railheads between the surveyed passenger platforms.
        taper = np.clip((np.maximum(y-7204.,7060.-y))/34,0,1)
        x = x*taper+(1-taper)*9325.05
    z = level(s)
    frames = [Frame(u,v,h,t,'rail') for u,v,h,t in zip(x,y,z,a)]
    for i,(u,v) in enumerate(zip(frames,frames[1:])):
        at_grade = any(hypot(u.x-p,u.y-q)<6.4 for p,q in crossings)
        if not at_grade:
            ribbon(deck,u,v,-width,width,-.221,-.221,'8f8778',True)
        for side in SIGNS:
            edge = side*width
            if high:
                ribbon(deck,u,v,edge,edge,-.872,-.168,STONE)
                ribbon(deck,u,v,edge,edge,-.168,-.065,IRON)
            elif not at_grade:
                p = u.at(0,edge*1.16)
                q = v.at(0,edge*1.16)
                deck.q(u.at(0,edge,-.221),v.at(0,edge,-.221),
                    (*q[:2],min(q[2]-.411,topo.ground(*q[:2])-.04)),
                    (*p[:2],min(p[2]-.411,topo.ground(*p[:2])-.04)),'776f60')
        if high:
            ribbon(deck,u,v,-width,width,-.866,-.866,'897e69')
            if i%6==3 and min(hypot(u.x-r,u.y-t) for r,t in crossings)>11.2:
                pier(u,width,topo.ground(u.x,u.y))
        for track in off:
            for j in SIGNS:
                rail = track+.718*j
                ribbon(deck,u,v,rail-.058,rail+.058,0,0,'bac0bb')
                ribbon(deck,u,v,rail,rail,-.176,0,IRON)
    t = np.arange(.32,g.length,.713)
    for u,v,h,angle in zip(np.interp(t,s,x),np.interp(t,s,y),level(t),np.interp(t,s,np.unwrap(a))):
        f = Frame(u,v,h,angle,'rail')
        for track in off:
            slab(f,0,track,-.148,.252,2.58,rng.choice(('6c5849','795c49','856957')))


def tracks(D,topo,rng):
    profiles = json.loads((D/'地图'/'铁路高度.json').read_bytes())
    crossings = [(r['x'],r['y']) for r in profiles['铁路和道路交叉']]
    axes = [g for p,g in features(D,'铁路')]
    seen = set()
    count = 0
    for r in profiles['铁路分段']:
        xyz = np.asarray(r['线形'])
        if r['线'] in ('横贯线','北岸线') and xyz[0,0]>9200:
            # These services share the northern pair of tracks in the survey.
            continue
        start,end = sh.Point(xyz[0,:2]), sh.Point(xyz[-1,:2])
        axis = min(axes,key=lambda g:g.distance(start)+g.distance(end))
        d = sh.line_locate_point(axis,sh.points(xyz[:,:2]))
        if axis.distance(start)+axis.distance(end)<3 and np.all(np.diff(d)>0):
            source = substring(axis,d[0],d[-1])
            d -= d[0]
        else:
            source = sh.LineString(xyz[:,:2])
            d = np.r_[0,np.cumsum(np.hypot(*np.diff(xyz[:,:2],axis=0).T))]
        # Clip by chainage instead of geometric polygon intersection to avoid
        # splitting repeated points at switches into tiny disconnected tracks.
        clip = source.intersection(AREA)
        if clip.is_empty:
            continue
        if AREA.covers(source):
            lo,hi = 0,source.length
        else:
            ds = sh.line_locate_point(source,sh.points(sh.get_coordinates(clip)))
            lo,hi = ds.min(),ds.max()
        if hi-lo<.41:
            continue
        g = substring(source,lo,hi).simplify(.065)
        key = (g.coords[0],g.coords[-1])
        if key in seen:
            continue
        seen.add(key)
        rail_segment(g,r,lambda s:np.interp(lo+s*(hi-lo)/g.length,d,xyz[:,2]),topo,crossings,rng)
        count += 1
    return count


def stair(f,length,width,rise):
    n = max(1,ceil(rise/.181))
    for i in range(n):
        y,h = -length/2+length*i/n,rise*i/n
        slab(f,0,y+length/(2*n),h+rise/n,width,length/n,STONE if i%2 else 'd0bfa5')
        panel(f,0,y,h+rise/(2*n),width,rise/n,'8e8473')
    # Smooth walking surface follows visible tread nosings.
    u,v = width/2,length/2
    collision.extend([(f.at(-u,-v), f.at(u,-v), f.at(u,v,rise)),
                      (f.at(-u,-v), f.at(u,v,rise), f.at(-u,v,rise))])
    for j in SIGNS:
        x = j*(u-.086)
        for t in np.linspace(0,1,ceil(length/1.75)+1):
            f.b(x,(t-.5)*length,rise*t+.347,.095,.096,1.344,IRON)
        f.rod((x,-v,.984),(x,v,rise+.984),.067,IRON)
        f.q((x,-v,-.46),(x,v,rise-.46),(x,v,rise),(x,-v,0),STEEL)


def gallery(f,length,width,glass):
    f.b(0,0,-.258,length,width,.516,STONE,True)
    for j in SIGNS:
        y = j*(width/2-.115)
        panel(f,0,y,1.665,length,2.825,'8aa9ab')
        f.b(0,y,.497,length,.212,.994,'d4c4aa',True)
        f.b(0,y,3.081,length,.221,.296,IRON)
        n = ceil(length/2.31)
        for i in range(n+1):
            f.b(length*(i/n-.5),y,1.706,.153,.202,3.38,'55766f')
    if glass:
        for j in SIGNS:
            f.b(0,j*4.75,3.223,length,4.5,.239,'c5b9a1')
            f.q((-20,0,4.181),(20,0,4.181),(20,j*2.5,3.33),(-20,j*2.5,3.33),'a5cccf')
            for x in range(-20,21,2):
                f.rod((x,0,4.181),(x,j*2.5,3.33),.061,IRON,n=4)
            f.b(21*j,0,3.223,2,5,.239,STONE)
        f.b(0,0,4.184,40,.125,.143,IRON)
    else:
        for j in SIGNS:
            f.q((-10,0,4.28),(10,0,4.28),(10,j*2.1,3.126),(-10,j*2.1,3.126),'778998')
        f.b(0,0,4.286,length,.16,.162,IRON)


def station(D,topo,objects):
    platforms,levels = zip(*topo.platforms)
    stage = Frame(key='station')
    for poly,h in zip(platforms,levels):
        x,y,u,v = poly.bounds
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
            a,b,c,_ = sh.orient_polygons(tri).exterior.coords
            stage.tri((*a,h),(*b,h),(*c,h),STONE,True)
        edge = list(poly.exterior.coords)
        for a,b in zip(edge,edge[1:]):
            if a!=b:
                stage.q((*a,h-3.42),(*b,h-3.42),(*b,h),(*a,h),'998677',True)
        for side in (x+.39,u-.39) if x<9350 else (x+.39,):
            slab(stage,side,(v+y)/2,h+.018,.28,v-y,'ddb053')
            for j in np.arange(y+.54,v,1.31):
                slab(stage,side,j,h+.029,.275,.064,'ab8239')
        for j in np.arange(y+1,v,2):
            if x<9350:
                slab(stage,(x+u)/2,j,h+.007,u-x-.95,.025,'85786a')
    top = 70.93
    annex = 70.52
    props = {p['id']:p['parts'][0] for p,g in features(D,'房子') if p['id'] in HOUSES}
    for k,p in props.items():
        x,y,w,d = (p[key] for key in ('x','y','w','d'))
        h = levels[0 if x<9325 else 1 if x<9350 else 2]
        f = Frame(x,y,h,p['angle'],'station')
        if k in (17351,17352,17353,17354):
            f.b(0,0,3.638,w,d,.228,'849fa5')
            for j in SIGNS:
                f.b(j*(w-.14)/2,0,3.624,.153,d,.329,STRAW)
            for yy in np.linspace(-d/2+1.81,d/2-1.81,ceil(d/5.55)):
                f.b(0,yy,1.772,.204,.208,3.611,'36594d',True)
                for j in SIGNS:
                    f.rod((0,yy,2.726),(1.874*j,yy,3.564),.096,'36594d',n=4)
                f.b(0,yy,3.445,w-.33,.19,.17,WOOD)
        elif k==1926:
            gallery(Frame(x,y,annex,0,'station'),w,d,False)
        elif k in (1927,1928):
            stair(Frame(x,y,h,pi,'station'),d,w,annex-h)
        elif k==13308:
            gallery(Frame(x,y,top,0,'station'),d,w,True)
            for u in (-16,-4,4,16):
                for v in (-6.68,6.68):
                    xx,yy = x+u,y+v
                    base = topo.ground(xx,yy)
                    stage.b(xx,yy,(base+top)/2,.427,.429,top-base,IRON,True)
        elif k==13310:
            f.b(0,0,2.51,w,d,5.059,'e7d6ba',True)
            for j in SIGNS:
                f.b(0,j*4.982,.527,w,.194,1.054,'ad8a73')
                for i in (-6,-4,4,6):
                    f.b(i,j*5,2.63,1.21,.142,2.77,WOOD)
                    panel(f,i,j*5.089,2.63,1.074,2.564,GLASS)
                    panel(f,i,j*5.098,2.63,.076,2.554,STRAW)
                f.q((-8,j*5,5.034),(8,j*5,5.034),(4,0,6.38),(-4,0,6.38),'b65441')
                f.tri((j*8,-5,5.034),(j*8,5,5.034),(j*4,0,6.38),'a94b37')
                f.b(0,j*5,5.043,w,.15,.249,STRAW)
            f.b(0,5,1.731,4.341,.168,3.464,WOOD)
            for j in SIGNS:
                panel(f,j*1.065,5.098,2.02,1.87,2.37,GLASS)
            f.b(0,5.63,3.54,5.43,1.36,.238,'527772')
            f.b(0,0,6.404,8.21,.212,.18,'934433')
        elif k==1929:
            # The east entrance interrupts the long freight awning.
            for ya,yb in ((y-d/2,7100.75),(7117.04,y+d/2)):
                middle = (ya+yb)/2
                for side in SIGNS:
                    stage.q((x,ya,h+6.31),(x,yb,h+6.31),(x+side*w/2,yb,h+3.51),(x+side*w/2,ya,h+3.51),'7b9097')
                    stage.b(x+side*w/2,middle,h+3.49,.167,yb-ya,.28,IRON)
                for yy in np.linspace(ya+.45,yb-.45,ceil((yb-ya)/5.1)+1):
                    for j in SIGNS:
                        stage.b(x+j*3.85,yy,h+1.87,.214,.198,3.84,WOOD,True)
                        stage.rod((x+j*4.5,yy,h+3.482),(x,yy,h+6.28),.107,IRON,n=4)
                    stage.b(x,yy,h+3.47,8.938,.234,.181,WOOD)
    for p,g in objects:
        if p['kind'] not in ('lift','stairs'):
            continue
        x,y = g.coords[0]
        h = levels[0 if x<9325 else 1]
        f = Frame(x,y,h,0,'station')
        if p['kind']=='lift':
            roof = top-h+2.809
            f.b(0,0,roof/2,2.55,2.55,roof,GLASS,True)
            for i in SIGNS:
                for j in SIGNS:
                    f.b(1.215*i,1.215*j,roof/2,.168,.17,roof,IRON)
            f.b(0,0,roof,2.6,2.6,.222,STRAW)
            f.b(0,1.27,1.135,1.589,.082,2.27,STEEL)
            f.b(0,1.321,1.135,.033,.027,2.27,DARK)
        else:
            stair(Frame(x,y,h,pi if y>7109 else 0,'station'),5.86,2.8,top-h)
    return list(zip(platforms,levels))


def build(D,topo):
    D = Path(D)
    rng = random.Random(740)
    objects = [(p,g) for p,g in features(D,'小物件') if p['kind'] in KINDS]
    spans = bridges(D,topo)
    profiles = tracks(D,topo,rng)
    platforms = station(D,topo,objects)
    roads = [g for p,g in features(D,'道路') if p['kind'] not in ('path','trail','track')]
    index = sh.STRtree(roads)
    junctions = json.loads((D/'地图'/'停车和过马路.json').read_bytes())['红绿灯']
    counts = Counter()
    lamps = []
    for p,g in objects:
        k = p['kind']
        counts[k] += 1
        if k in ('stairs','lift'):
            continue
        x,y = g.coords[0]
        angle = p.get('angle',0.)
        scale = p.get('scale',1.)
        h = next((v for poly,v in platforms if poly.covers(g)),topo.z(x,y))
        if k.startswith('sp_') or k in ('signal','walksig'):
            road = roads[index.nearest(g)]
            t = road.project(g)
            a,b = road.interpolate(max(0,t-1.6)).coords[0]
            u,v = road.interpolate(t+1.6).coords[0]
            theta = atan2(v-b,u-a)
            angle = theta-pi/2
            if k in ('signal','walksig'):
                row = min(junctions,key=lambda r:hypot(x-r['x'],y-r['y']))
                if cos(theta)*(x-row['x'])+sin(theta)*(y-row['y'])<0:
                    angle += pi
                if k=='walksig':
                    angle += pi/2
        f = Frame(x,y,h,angle,'traffic')
        if k in CARS:
            car(f,k,scale,topo.z,rng)
        elif k in HEAVY:
            heavy(f,k,topo.z)
        elif k in ('digger','forklift'):
            machine(f,k)
        elif k=='lamp':
            lamps.append(light(f,rng))
        elif k in ('signal','walksig'):
            signal(f,k=='walksig',abs(cos(angle))>.707)
        elif k.startswith('sp_'):
            speed(f,k[-2:])
        elif k in ('cport_w','cport_v','solcan'):
            canopy(f,k,topo.z,rng)
        elif k in ('bs_pole','bs_town'):
            shelter(f,k=='bs_pole',rng.choice(('48746e','5a7986','995b44','4c7460')))
        elif k=='bufstop':
            equipment(Frame(x,y,64.4,angle,'rail'),k,scale)
        else:
            equipment(f,k,scale)
    return dict(counts=dict(counts),lamps=lamps,bridges=spans,profiles=profiles,
                platforms=len(platforms),station_parts=sorted(HOUSES))
