"""Riverlight freight apron. Survey coordinates in metres, +X along the quay."""
from math import cos, sin, pi, tau
from random import Random
from mesh import Frame, shade
from gardens import Model
from architecture import quad

STEEL, DARK, RUBBER = '637785', '394657', '313342'
OAK, PINE = 'a77149', 'd9ab74'
SIDES=(-1,1)
BOX={'r':'bc6050','b':'537e9c','y':'e1ac52','w':'dedbd0','g':'559483'}
KINDS={'reach','beamstack','cablereel','paintpots','lumber'} | {
    'cont_'+c+t for c in BOX for t in ('','2')}


def _container(q,colour,upper,rng):
    """A 40-foot corrugated freight box with lock rods at its +X end."""
    f=q.sub(0,0,2.593 if upper else 0)
    c=shade(BOX[colour],rng.uniform(.94,1.05))
    shadow=shade(c,.74)
    trim=shade(c,.88)
    edge=shade(c,1.09)
    f.b(0,0,1.29,12.025,2.296,2.548,c,True)
    for s in SIDES:
        side=f.sub(0,s*1.151,0,0 if s==1 else pi)
        for z in (.087,2.51):side.b(0,0,z,12.12,.107,.147,trim)
        for j in range(30):
            x=(j-14.5)*.392
            # Folded metal casts a narrow shadow; alternate shoulders catch the sun.
            for (l,a),(r,b),tone in (((-.123,0),(-.071,.042),shadow),
                                      ((-.071,.042),(.071,.042),c),
                                      ((.071,.042),(.123,0),edge)):
                side.q((x+l,a,.152),(x+l,a,2.45),(x+r,b,2.45),(x+r,b,.152),tone)
        for t in SIDES:
            side.b(t*5.972,0,1.288,.168,.139,2.55,trim)
            for z in (.073,2.519):
                side.b(t*5.99,0,z,.173,.151,.146,edge)
                quad(side,t*5.99,.08,z,.079,.047,DARK)
        if not upper:
            side.b(0,-.095,.009,11.993,.143,.114,shadow)
    for j in range(24):
        x=(j-11.5)*.478
        f.q((x-.075,-1.097,2.573),(x+.075,-1.097,2.573),
            (x+.075,1.097,2.573),(x-.075,1.097,2.573),shade(c,.912))
    door=f.sub(6.019,0,0,-pi/2)
    quad(door,0,0,1.29,2.238,2.483,shadow)
    for s in SIDES:
        quad(door,s*.553,.008,1.297,1.074,2.349,c)
        for j in range(4):quad(door,s*.55,.016,.494+j*.524,.904,.303,trim)
        for x in (.206,.853):
            door.b(x*s,.033,1.295,.029,.031,2.496,'c3c6bb')
            door.b((x+.083)*s,.052,.918,.23,.041,.046,STEEL)
        for z in (.211,1.267,2.365):door.b(s*1.074,.026,z,.206,.047,.063,DARK)


def _wheel(f,x,y):
    s=1 if y>0 else -1
    def disk(a,b,r,c,r2=None,n=16):
        f.rod((x,y+s*a,.763),(x,y+s*b,.763),r,c,r2,n)
    disk(-.313,.238,.764,RUBBER)
    disk(.236,.302,.765,'444451',.679)
    disk(.302,.325,.458,'b7babb',.434)
    disk(.325,.383,.306,'bd7738',.268,12)
    disk(.383,.417,.152,STEEL,n=9)
    for i in range(16):
        a=tau*i/16
        def pt(t,r,b):return x+cos(t)*r,y+s*b,.763+r*sin(t)
        f.q(pt(a,.773,-.273),pt(a+.086,.773,-.273),
            pt(a+.168,.773,.22),pt(a+.075,.773,.22),'41414b')
        if i%2==0:
            f.rod(pt(a,.363,.323),pt(a,.363,.365),.032,DARK,n=5)


def _reach(f):
    """Unloaded reach stacker, hydraulic boom and retracted twin spreader beams."""
    amber='e7aa42'
    cream='f2d898'
    orange='ca7136'
    f.b(-1.308,0,1.059,7.238,3.526,.89,DARK,True)
    f.b(-1.297,0,1.639,7.172,3.61,.478,amber,True)
    f.b(-3.829,0,2.117,2.106,3.547,.673,orange)
    f.b(-4.276,0,2.52,1.038,3.392,.176,amber)
    f.b(-4.81,0,1.183,.258,3.815,.379,STEEL)
    # Front axle has paired load-bearing tyres.
    for s in SIDES:
        for x,y in ((-3.281,1.659),(1.342,1.686),(1.342,1.073)):
            _wheel(f,x,y*s)
        f.b(1.316,s*1.716,1.655,1.996,.724,.137,orange)
        f.b(-3.273,s*1.852,1.664,1.972,.53,.126,amber)
        f.b(-4.846,s*1.406,1.824,.138,.358,.188,'bf5141')
        f.b(2.269,s*1.469,1.739,.13,.286,.169,'fff1c3')
        for i in range(6):
            f.b(-4.425+i*.177,s*1.783,2.09,.111,.044,.311,STEEL)
        for i in range(4):
            f.b(-.878,s*1.914,.511+.309*i,1.254,.338,.078,STEEL)
        for x in (-1.438,-.313):
            f.b(x,s*1.954,1.463,.071,.067,2.064,amber)
        # Clear pivot pins and a telescoping ram each side of the central beam.
        f.rod((-3.707,s*.49,1.941),(-3.338,s*.49,2.836),.287,amber,n=6)
        f.rod((-3.342,s*.316,2.811),(-3.342,s*.724,2.811),.214,STEEL,n=10)
        f.rod((1.545,s*.665,1.767),(.633,s*.665,3.335),.128,orange,n=8)
        f.rod((.633,s*.665,3.335),(.079,s*.665,4.287),.078,'cbcfcc',n=8)
        f.rod((.079,s*.291,4.287),(.079,s*.761,4.287),.122,DARK,n=8)
    # Offset glazed cab to the left of the boom. No illuminated windows.
    q=f.sub(-.781,-1.109,1.878)
    q.b(0,0,.174,1.941,1.254,.367,orange,True)
    q.b(0,0,1.024,1.761,1.133,1.371,'628393')
    q.b(0,0,1.792,1.968,1.332,.166,amber)
    for s in SIDES:
        for t in SIDES:q.b(s*.88,t*.57,1.03,.081,.083,1.45,DARK)
        q.b(.064,s*.58,.974,.041,.053,1.37,DARK)
        q.b(0,s*.574,.603,1.786,.067,.061,STEEL)
        q.b(.942,s*.49,1.573,.113,.246,.106,cream)
    q.rod((-.608,.267,1.86),(-.608,.267,2.088),.087,orange,n=8)
    # Square telescopic boom section with an articulated nose.
    for a,b,r,c in (((-3.326,0,2.818),(.71,0,4.552),.519,amber),
                     ((.601,0,4.5),(3.737,0,5.864),.366,STEEL)):
        f.rod(a,b,r,c,n=4)
    f.rod((3.735,0,5.86),(3.735,0,5.09),.246,DARK,n=8)
    f.rod((3.735,-.453,5.839),(3.735,.453,5.839),.214,amber,n=9)
    f.b(3.735,0,4.879,.643,4.643,.461,orange)
    f.b(3.735,0,4.758,.558,6.07,.261,STEEL)
    for s in SIDES:
        f.b(3.735,s*3.036,4.594,2.402,.313,.304,amber)
        for t in SIDES:
            x=3.735+t*1.051
            f.rod((x,s*3.036,4.518),(x,s*3.036,4.297),.071,DARK,n=6)
            f.b(x,s*3.036,4.302,.218,.103,.063,STEEL)


# The coast runs diagonally under the freight lot. Only the walking surface
# gets a datum here. The seabed, water and independent quay stay as surveyed.
APRON=Frame(24279.7,12832.3,7.75,-.19,'Props')


def prepare(topo):
    import numpy as np
    x,y,_,_=topo.bounds
    xy=np.array([APRON.at(u,v)[:2] for u in (-84,91) for v in (-14,25)])
    l,b=np.maximum(0,np.floor(xy.min(axis=0)-[x,y]).astype(int))
    r,t=np.ceil(xy.max(axis=0)-[x,y]).astype(int)
    if r<=l or t<=b:return
    xx=np.arange(l,r)+x-APRON.x
    yy=np.arange(b,t)[:,None]+y-APRON.y
    u,v=xx*APRON.c+yy*APRON.s,yy*APRON.c-xx*APRON.s
    floor=topo._surface[b:t,l:r]
    # The two elevations notch around the warehouse at local (-28,10).
    back=np.where(u< -28,9.65,19.24)
    inset=np.minimum(np.minimum(u+81,89-u),back-v)
    weight=np.where(v< -10.93,0,np.clip(inset/2.25,0,1))
    floor+=(APRON.h-floor)*weight
    # A mapped planting island straddles the north lip. Its two olive roots
    # are on the quay surface, which adds its own 55 mm paving layer.
    roots=(u>=-70.91)&(u<=-62.08)&(v>=-12.91)&(v<=-9.55)
    floor[roots]=APRON.h-.055


def _reel(f,rng):
    # Reel stowed on its flange. Plank joints follow the circular perimeter.
    q=f.sub(0,0,0,rng.uniform(-.31,.31),key='Timber')
    q.rod((0,0,.091),(0,0,1.281),.751,DARK,n=20,solid=True)
    for j in range(11):
        z=.11+j*.106
        f.rod((0,0,z),(0,0,z+.083),.769,'454e58',.771,n=18)
    for z in (0,1.251):q.rod((0,0,z),(0,0,z+.115),.988,PINE,n=20)
    for i in range(-4,5):
        x=.209*i
        b=(.973**2-x*x)**.5
        q.q((x-.007,-b,1.37),(x+.007,-b,1.37),(x+.007,b,1.37),(x-.007,b,1.37),OAK)
    for i in range(6):
        t=i*tau/6
        x,y=.512*cos(t),.512*sin(t)
        q.rod((x,y,1.364),(x,y,1.403),.032,STEEL,n=6)
    q.rod((0,0,1.36),(0,0,1.392),.163,STEEL,n=12)
    q.rod((0,0,1.392),(0,0,1.399),.091,DARK,n=10)


def _beams(f):
    # The two marks are 7 m apart, closer than the nominal 8.9 m beams.
    # Nest a short row beside the long row, alternating at the interface.
    swap=f.x>24484
    for s in SIDES:
        length=8.86 if swap==(s>0) else 4.94
        q=f.sub(0,s*.321)
        for t in SIDES:
            q.b(t*length*.35,0,.028,.224,.616,.221,OAK,True)
            q.b(t*length*.35,0,-.223,.173,.517,.419,'865b40')
        for j in range(3):
            for i in SIDES:
                a=q.sub(0,i*.15,.147+j*.338)
                c=('607885','738d97','5f717a')[j]
                a.b(0,0,.17,length,.035,.313,shade(c,.79))
                for z in (.017,.32):a.b(0,0,z,length,.277,.036,c)
        for x in (-length*.295,length*.295):
            q.b(x,0,1.176,.062,.618,.027,'cc9a55')
            for t in SIDES:q.b(x,t*.298,.669,.061,.022,1.033,'cc9a55')


def _lumber(f,rng):
    q=f.sub(0,0,key='Timber')
    for s in SIDES:q.b(s*2.15,0,.067,.205,1.49,.182,OAK,True)
    for j in range(7):
        for i in range(5):
            x=rng.uniform(-.046,.046)
            c=shade(PINE,rng.uniform(.894,1.054))
            q.b(x,(i-2)*.291,.218+j*.123,5.78,.282,.118,c)
    for s in SIDES:
        x=s*2.124
        q.b(x,0,1.027,.061,1.469,.027,DARK)
        for t in SIDES:q.b(x,t*.733,.594,.061,.023,.877,DARK)


def _paint(f):
    for j,(x,y,r,c) in enumerate(((-.46,.122,.22,'b65847'),(0,-.14,.217,'67928a'),(.464,.135,.224,'d8a24f'))):
        q=f.sub(x,y)
        q.rod((0,0,0),(0,0,.446),r*.853,'eddfbc',r,12,True)
        for z in (.028,.414):q.rod((0,0,z),(0,0,z+.046),r+.008,STEEL,n=12)
        q.rod((0,0,.194),(0,0,.325),r*.978,c,r*.993,12)
        q.rod((0,0,.459),(0,0,.465),r*.891,c,n=12)
        def pt(i):
            a=pi*i/8
            return (r+.007)*cos(a),(.052 if j!=1 else -.123)*sin(a),.357+r*sin(a)
        for i in range(8):q.rod(pt(i),pt(i+1),.009,STEEL,n=4)


def fixture(p,f):
    k=p['kind']
    if k not in KINDS:return False
    rng=Random(round(f.x*10)*137+round(f.y*10))
    q=Model(f,p.get('scale',1),None)
    if k.startswith('cont_'):
        _container(q,k[5],False,rng)
        if k.endswith('2'):_container(q,k[5],True,rng)
    elif k=='reach':_reach(q)
    elif k=='cablereel':_reel(q,rng)
    elif k=='beamstack':_beams(q)
    elif k=='lumber':_lumber(q,rng)
    elif k=='paintpots':_paint(q)
    return True


def build(topo):
    """Add the structural deck under the source asphalt and a landing on its sea edge."""
    f=APRON
    lip=-10.93
    f.b(-66.495,-11.29,-.419,8.83,3.24,.806,'a6a299',True)
    for a,b,v in ((-79.,-28.,8.),(-28.,86.75,17.75)):
        mid=(a+b)/2
        f.b(mid,(lip+v)/2,-.361,b-a,v-lip,.712,'827f80',True)
        # The upper asphalt skin is already supplied by reg_land. Guard exposed
        # offshore spans where interpolation turns down to the lower quay.
        f.b(mid,lip+.521,-.042,b-a,1.042,.111,'99948b',True)
        for u in (a+.14,b-.14):f.b(u,(lip+v)/2,-.692,.28,v-lip,.238,STEEL)
    # Rib and post structure along the deep channel between mainland and pier.
    for i in range(21):
        x=-77+i*7.92
        f.b(x,lip+.643,-.676,7.93,.886,.698,'aea499')
        low=min(-.87,float(topo.ground(*f.at(x,lip+.64)[:2]))-f.h-.445)
        f.b(x,lip+.64,(low-.586)/2,.753,.74,-low-.586,'948d85',True)
        f.b(x,lip+.64,-.949,1.446,.971,.491,'ac9e8c')
        for s in SIDES:
            f.rod((x,lip+.609,-1.775),(x+s*1.456,lip+.609,-.646),.134,STEEL,n=5)
        # Short inlaid warnings on the coping, with no writing.
        for j in range(3):
            a=x+j*.299
            f.q((a,lip+.051,.021),(a+.147,lip+.051,.021),
                (a+.281,lip+.317,.021),(a+.134,lip+.317,.021),'e6c67f')
    return {'cargo_deck':[f.x,f.y,f.h,f.a]}
