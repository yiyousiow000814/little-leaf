"""Oasis fixtures. Map metres, +X along the object, +Z upwards.
Freight wagons sit on the goods sidings, the fishing boat on the lake.
"""
from math import atan2, cos, pi, sin, tau
from random import Random

import numpy as np
from gardens import Model, line
from mesh import Frame, shade
from things import column, oval, ring, vehicles, SIDES, IRON, ZINC, CREAM, BARK

OCHRE='c49b69'
WOOD='785036'
INDIGO='386b7d'
RUST='ab523c'
SAND='e1bb83'
KINDS=frozenset('camel bikeshed boat desks fw_b fw_o fw_t potstack rb_0 stele telescope'.split())
_ground=None
_tracks=()


def setup(place,topo):
    from oasis_transit import rail_profiles
    global _ground,_tracks
    _ground=topo.z
    _tracks=[np.asarray(xyz) for r,xyz in rail_profiles(place) if r['线']=='绿洲货场']


def contour(f,sections,c,n=10):
    """Sweep elliptical sections normal to the spine in the sagittal plane."""
    prev=None
    for i,(x,z,w,d) in enumerate(sections):
        a,b=sections[max(0,i-1)],sections[min(i+1,len(sections)-1)]
        t=atan2(b[1]-a[1],b[0]-a[0])
        row=[]
        for j in range(n):
            phi=j*tau/n
            row.append((x-d*sin(t)*sin(phi),w*cos(phi),z+d*cos(t)*sin(phi)))
        if prev:
            for j in range(n):
                f.q(prev[j-1],prev[j],row[j],row[j-1],shade(c,.965+.064*sin((j-.5)*tau/n)))
        if i==0 or i==len(sections)-1:
            for j in range(n):
                u,v=(row[j-1],row[j]) if i else (row[j],row[j-1])
                f.tri((x,0,z),u,v,c)
        prev=row


def camel(f,rng,drink=None):
    """A dromedary. The drinking pose targets the stone trough waterline."""
    coat=rng.choice(('c28b51','ab7548','d7ae73','b9885b','dbb47c'))
    dark=shade(coat,.67)
    mantle=rng.choice((INDIGO,RUST,'8a4442','786846','c48739'))
    hump=rng.uniform(.39,.50)
    contour(f,[(-1.06,1.45,.11,.13),(-.94,1.47,.316,.354),(-.73,1.48,.379,.42),
               (-.42,1.48,.391,.46),(-.128,1.49,.411,.477),(.29,1.474,.373,.419),
               (.546,1.448,.295,.384),(.678,1.487,.16,.197)],coat,12)
    contour(f,[(-.65,1.81,.174,.072),(-.409,1.82,.298,.239),
               (-.157,1.865,.274,hump),(.011,1.868,.217,hump*.86),
               (.176,1.821,.218,.212),(.336,1.769,.164,.099)],coat,10)
    # The hock points back, the fore knee is straighter. Both toes share a pad.
    stance=rng.uniform(.027,.154)
    for s in SIDES:
        for side in SIDES:
            hip=.589*s-.102
            toe=hip+s*side*stance+.039
            y=side*.217
            ankle=f.grade(toe,y)
            joint=hip+(-.158 if s<0 else .021)
            q=f.sub(0,y,0)
            contour(q,[(hip,1.539,.168,.213),(hip,1.147,.129,.139),
                       (joint,.754,.083,.094),(joint,.641,.063,.068),
                       (toe-.044,.208+ankle,.048,.052),(toe-.024,.084+ankle,.062,.072)],coat,7)
            oval(q,toe+.018,0,ankle+.037,.134,.075,.088,dark)
            for t in SIDES:oval(q,toe+.087,t*.031,ankle+.03,.072,.039,.049,shade(dark,.84),4)
    tail=rng.uniform(-.138,.138)
    line(f,[(-.971,0,1.61),(-1.149,tail*.44,1.284),(-1.08,tail,.785)],.038,dark,6)
    f.rod((-1.08,tail,.847),(-1.132,tail,.611),.071,dark,.021,6)
    if drink is None:
        lift=rng.uniform(-.196,.117)
        neck=[(.42,1.523,.262,.294),(.69,1.443,.213,.238),(.917,1.561,.17,.194),
              (1.046,1.822+lift*.4,.135,.153),(1.097,2.153+lift,.121,.127),
              (1.165,2.337+lift,.105,.124)]
        pitch=-.391
    else:
        neck=[(.42,1.523,.262,.294),(.74,1.426,.211,.219),(1.021,1.229,.175,.179),
              (1.186,drink+.537,.133,.155),(1.395,drink+.379,.102,.108)]
        pitch=-1.093
    contour(f,neck,coat)
    x,z=neck[-1][:2]
    q=f.sub(x,0,z,rng.uniform(-.14,.14) if drink is None else 0)
    contour(q,[(-.134,0,.078,.124),(.007,.021,.137,.176),
               (.163*cos(pitch),.163*sin(pitch),.12,.125),
               (.326*cos(pitch),.326*sin(pitch),.086,.082)],coat)
    mx,mz=.353*cos(pitch),.353*sin(pitch)
    oval(q,mx,0,mz,.102,.103,.083,shade(coat,.78),8)
    for s in SIDES:
        q.rod((-.064,s*.073,.113),(-.133,s*.12,.267),.048,coat,.016,6)
        oval(q,.028,s*.131,.05,.024,.014,.021,'2b2019')
        oval(q,mx+.065,s*.066,mz+.016,.021,.014,.012,'423022',4)
        line(q,[(-.082,.119*s,.073),(.069,.147*s,-.034),
                (mx*.69,s*.099,mz*.71)],.011,mantle,5)
    # Most are unsaddled. The caravan has compact panniers and striped pads.
    if drink is None and rng.random()<.53:
        for s in SIDES:
            f.b(-.157,s*.374,1.568,.956,.073,.581,mantle)
            for i in range(2):f.b(-.157,s*.413,1.328+.068*i,.96,.013,.031,SAND)
            oval(f,-.134,s*.391,1.587,.308,.106,.185,WOOD,7)
            for a in SIDES:f.b(-.131+a*.18,s*.475,1.587,.038,.047,.255,SAND)


def add_drinker(topo):
    """Add one animal beside the shorter, north-west drinking trough."""
    x,y=14094.30,7681.17
    tx,ty=14093.,7682.10
    h=topo.z(x,y)
    f=Model(Frame(x,y,h,atan2(ty-y,tx-x),'Props'),1.,topo.z)
    camel(f,Random(7201),topo.z(tx,ty)+.432-h)
    return [[x,y]]


def nearest_rail(x,y,fallback):
    best,point=float('inf'),(x,y,fallback)
    for axis in _tracks:
        d=np.diff(axis[:,:2],axis=0)
        v=np.array([x,y])-axis[:-1,:2]
        t=np.clip((d*v).sum(axis=1)/np.maximum(1.e-10,(d*d).sum(axis=1)),0,1)
        dist=np.sum((v-d*t[:,None])**2,axis=1)
        i=dist.argmin()
        if dist[i]<best:
            best=dist[i]
            point=axis[i]*(1-t[i])+axis[i+1]*t[i]
    return point


class Wagon(Frame):
    """Shear the rigid body to the grade between the bogie centres."""
    def __init__(self,f):
        self.levels=[nearest_rail(*f.at(sign*4.888,0))[2] for sign in SIDES]
        super().__init__(f.x,f.y,sum(self.levels)*.5,f.a,f.key)

    def at(self,x,y,z=0):
        return super().at(x,y,z+x*(self.levels[1]-self.levels[0])/9.776)


def freight(frame,k):
    f=Wagon(frame)
    f.b(0,0,1.081,13.832,2.628,.293,IRON)
    for s in SIDES:
        f.b(s*7.015,0,.972,.361,.32,.213,IRON)
        f.b(s*4.888,0,.667,2.617,1.872,.281,'333534')
        for t in SIDES:
            x=s*4.888+t*.837
            # Axles follow the local railhead independently of body pitch.
            axle=Frame(*nearest_rail(*f.at(x,0)),f.a,f.key)
            axle.rod((0,-.923,.431),(0,.923,.431),.089,IRON,n=6)
            for j in SIDES:
                axle.rod((0,.621*j,.431),(0,.827*j,.431),.431,'363836',n=12)
                axle.rod((0,.827*j,.431),(0,.856*j,.431),.233,'79766b',n=8)
    if k=='fw_t':
        for s in SIDES:
            f.rod((0,0,2.62),(s*6.503,0,2.62),1.368,'b3b1a1',n=16)
            for x in (2.07,5.603):
                f.rod((x*s,0,2.62),((x+.136)*s,0,2.62),1.397,'6c736d',n=16)
        column(f,0,0,3.93,.272,.476,IRON)
        for i in range(8):f.b(0,1.38,1.331+i*.347,.734,.066,.074,ZINC)
        for s in SIDES:f.b(.361*s,1.38,2.556,.078,.064,2.604,ZINC)
    else:
        closed=k=='fw_b'
        c='6a858c' if closed else '914d36'
        h=2.889 if closed else 1.64
        for s in SIDES:
            f.b(0,s*1.302,1.217+h/2,13.61,.131,h,c)
            f.b(s*6.739,0,1.217+h/2,.155,2.633,h,c)
            for i in range(11):
                x=(i-5)*1.289
                f.b(x,s*1.353,1.217+h/2,.117,.093,h,shade(c,.79))
            if closed:
                f.b(0,s*1.38,2.527,3.375,.053,2.566,shade(c,.85))
                f.b(.081,s*1.419,2.532,.084,.089,2.553,ZINC)
                if s==1:f.b(0,0,4.178,13.746,2.796,.179,'858e89')
            else:
                f.b(0,s*1.33,2.88,13.677,.147,.112,shade(c,.78))


def fishboat(f):
    from docks import skiff
    skiff(f,10.8,3.3,False,INDIGO)
    # Sun-bleached canopy and a few net floats on the working deck.
    for s in SIDES:
        for t in SIDES:column(f,s*1.216,t*.966,.53,2.323,.052,WOOD,n=6)
        f.q((-1.417,1.18*s,2.779),(1.417,1.18*s,2.779),
            (1.417,0,3.01),(-1.417,0,3.01),CREAM)
        f.b(0,.964*s,2.797,2.686,.091,.086,WOOD)
    f.b(0,0,.601,2.589,2.032,.103,BARK)
    for j in range(4):
        ring(f.sub(2.603,-.274,.643+j*.024),.344-j*.017,.217,BARK if j%2 else SAND)
    for i in range(5):oval(f,2.62,.119+i*.156,.697,.088,.083,.083,RUST if i%2 else SAND)


def bikeshed(f,rng):
    for s in SIDES:
        for t in SIDES:
            x,y=2.948*s,1.109*t
            z=f.grade(x,y)
            f.b(x,y,(z+2.47)/2,.139,.139,2.61-z,WOOD)
        f.b(0,1.109*s,2.433,6.255,.133,.138,BARK)
        f.b(2.948*s,0,2.443,.151,2.641,.121,BARK)
    for i in range(20):
        x=i*.32-3.2
        def pt(t,h):
            return t,1.347*h,2.753-.214*h*h+.014*sin(i)
        c=shade(SAND,rng.uniform(.84,1.09))
        for v in (-1.,-.5,0.,.5):
            f.q(pt(x,v),pt(x+.331,v),pt(x+.331,v+.5),pt(x,v+.5),c)
    for i in range(6):
        x=(i-2.5)*.938
        q=f.sub(x,0,f.grade(x,0),pi/2+rng.uniform(-.062,.062))
        q.b(.61,0,.073,.342,.557,.146,BARK)
        if i not in (1,4):vehicles(q,'bike',rng)


def school(f,rng):
    for j in range(2):
        for i in range(3):
            x,y=(i-1)*1.993,(j-.5)*1.79
            q=f.sub(x,y,f.grade(x,y),rng.uniform(-.049,.049))
            c=shade('a57448',rng.uniform(.86,1.13))
            for s in SIDES:
                q.b(.732*s,0,.337,.112,.624,.798,BARK)
                q.b(.687*s,.737,.165,.086,.296,.476,WOOD)
            q.b(0,0,.743,1.815,.732,.094,c)
            q.b(0,.737,.422,1.632,.351,.086,c)
            q.b(0,-.317,.798,1.805,.065,.056,BARK)
            if rng.random()<.75:
                q.b(-.47,.049,.812,.273,.364,.041,INDIGO,rot=.19)
                q.b(.254,0,.797,.273,.346,.011,CREAM,rot=-.025)


def pots(f,rng):
    # Lobster-pot hoops on rectangular runners, with a narrow entrance cone.
    for x,z in [(-.797,0),(.788,0),(0,.981)]:
        q=f.sub(x,0,z,rng.uniform(-.047,.047))
        for s in SIDES:q.b(s*.586,0,.045,.092,1.366,.102,WOOD)
        for y in (-.644,0,.644):
            line(q,[(.668*cos(j*pi/8),y,.065+.919*sin(j*pi/8)) for j in range(9)],.027,BARK,4)
        for i in range(9):
            a=i*pi/8
            q.b(.667*cos(a),0,.066+.913*sin(a),.034,1.36,.031,WOOD)
            for s in SIDES:
                q.rod((.663*cos(a),s*.642,.067+.91*sin(a)),
                      (.163*cos(a),s*.392,.399+.16*sin(a)),.013,IRON,n=3)
        for s in SIDES:ring(q.sub(0,.392*s,.401),.181,.151,SAND,10,True)


def fixture(p,f):
    k=p['kind']
    if k not in KINDS:return False
    rng=Random(round(f.x*100)*100003+round(f.y*100))
    m=Model(f,p.get('scale',1.),_ground)
    if k=='camel':camel(m,rng)
    elif k.startswith('fw_'):freight(f,k)
    elif k=='boat':fishboat(m)
    elif k=='bikeshed':bikeshed(m,rng)
    elif k=='desks':school(m,rng)
    elif k=='potstack':pots(m,rng)
    elif k=='telescope':
        for i in range(3):
            a=i*tau/3
            m.rod((.381*cos(a),.29*sin(a),-.048),(0,0,1.271),.032,WOOD,n=6)
        m.rod((-.465,0,1.124),(.177,0,1.387),.077,IRON,.109,10)
        m.rod((.118,0,1.366),(.427,0,1.493),.132,'a87537',.152,12)
        m.rod((.419,0,1.49),(.443,0,1.5),.122,'427081',n=12)
    elif k=='stele':
        for i in range(3):
            m.b(0,0,.068+i*.246,5.817-i*.76,3.16-i*.49,.281,shade(OCHRE,.91+.073*i))
        m.b(0,0,1.842,2.824,1.213,2.381,'b78456')
        m.b(0,0,3.084,3.097,1.414,.239,'d6ae79')
        for s in SIDES:
            m.b(0,.619*s,1.884,2.338,.089,1.797,'c79f70')
            m.b(1.295*s,0,1.829,.168,1.412,2.243,'dbb789')
    elif k=='rb_0':
        # The dry roundabout needs no irrigation. Keep to the surveyed median.
        column(m,0,0,-.468,.717,7.087,'cbb48a',n=36)
        column(m,0,0,.249,.042,6.687,'d5aa74',n=36)
        for j in range(23):
            a=j*2.4
            r=rng.uniform(.592,5.67)
            size=rng.uniform(.211,.817)
            oval(m,r*cos(a),r*sin(a),.279,size,size*.766,size*.647,
                 rng.choice(('bc8657','bca182','c89e67','bc955f')),6)
    return True
