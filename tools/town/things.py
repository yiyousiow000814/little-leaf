"""Shared outdoor fixtures. The caller aligns a Frame to the survey marker.
Apply map scale once, here. The pivot is the ground or waterline, Z up.
"""
from math import cos, sin, tau, pi
from random import Random

import gardens
import village_crafts
from mesh import Frame, shade

WOOD, BARK, CLAY, GOLD = 'ab7545','704932','b76342','dfa444'
MINT, BLUE, RED, CREAM = '518172','547892','b44737','f8ebca'
IRON, ZINC, STONE, WATER = '434949','99a29b','b9ab91','71a6ae'
PAINT = (RED, MINT, BLUE, GOLD)
LEAF = ('58814a','729944','8da84e','48754e','7da55d')
SIDES = (-1,1)
GARDEN = frozenset('stone rock table birdt bin bins2 seat_b mops washtub ladder chairs2 flag bell trough woodpost board tools'.split())
CRAFT = frozenset('hive seat_c trestles seesaw umbrella slide oars'.split())
WORKSHOP = frozenset('hoist watertank icebox fuelsign vending booth'.split())
SKIP = {'skip_r':RED,'skip_y':GOLD,'skip_b':BLUE,'skip_g':MINT}
CONTAINER = {'cont_w':'d7dacd','cont_b':BLUE,'cont_g':MINT,'cont_r':'9d4f3d'}


def column(f,x,y,z,h,r,c,top=None,n=8):
    f.rod((x,y,z),(x,y,z+h),r,c,top,n)


def oval(f,x,y,z,rx,ry,rz,c,n=6):
    # Two shoulder rings and pointed poles keep the silhouette at street scale.
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        u,v=rx*cos(a),ry*sin(a)
        w,t=rx*cos(b),ry*sin(b)
        lo=(x+u*.86,y+v*.86,z-rz*.46)
        hi=(x+u,y+v,z+rz*.33)
        l=(x+w*.86,y+t*.86,z-rz*.46)
        h=(x+w,y+t,z+rz*.33)
        f.tri(lo,(x,y,z-rz),l,shade(c,.84))
        f.q(lo,l,h,hi,c)
        f.tri(hi,h,(x,y,z+rz),shade(c,1.08))


def ring(f,r,inner,c,n=12,vertical=False):
    def pt(i,d):
        a=tau*i/n
        return (d*cos(a),0,d*sin(a)) if vertical else (d*cos(a),d*sin(a),0)
    for i in range(n):
        f.q(pt(i,r),pt(i+1,r),pt(i+1,inner),pt(i,inner),c)


def vessel(f,r,h,c,fill,n=8):
    column(f,0,0,-.035,h+.035,r*.74,c,r,n)
    column(f,0,0,h*.81,.19*h,r*1.073,shade(c,1.1),n=n)
    column(f,0,0,h,.012,r*.88,fill,n=n)


def plank_box(f,w,d,h,c):
    f.b(0,0,h*.47,w-.054,d-.054,h*.98,shade(c,.87))
    for s in SIDES:
        f.b(0,d*s*.476,h*.92,w,.055,h*.16,c)
        f.b(w*s*.47,0,h*.92,.055,d,h*.16,c)
    f.b(0,0,h*.965,w*.85,d*.79,.016,BARK)


def vegetation(f,k,rng):
    if k=='pottedtree':
        h=rng.uniform(.85,1.37)
        vessel(f,.38,.45,rng.choice((CLAY,'ae7654','93786b',MINT)),BARK,7)
        column(f,0,0,.44,h-.37,.066,BARK,.038,5)
        for i in range(rng.choice((2,3,4))):
            a=i*2.4+rng.random()*.65
            r=.25 if i else 0
            oval(f,r*cos(a),r*sin(a),h+.22-.12*i,.41,.366,.45,rng.choice(LEAF))
    elif k in ('planter','flowerbox'):
        w,d=(1.35,.93) if k=='planter' else (2.17,1.48)
        plank_box(f,w,d,.46,rng.choice((WOOD,CLAY,MINT)))
        for i in range(14):
            x,y=w*rng.uniform(-.42,.42),d*rng.uniform(-.38,.38)
            q=f.sub(x,y,.436,rng.random()*tau)
            gardens.blade(q,0,.16,.35,.126,rng.choice(LEAF))
            if i%2:
                for j in range(4):
                    q.sub(.12,0,.283,j*pi/2).tri((0,0,0),(.116,.064,.06),(.09,-.067,.062),
                                                  (GOLD,CREAM,'cc6979',RED)[i//4])
    elif k in ('reeds','tuft','fern'):
        r,h={'reeds':(1.41,1.2),'tuft':(.58,.42),'fern':(1.26,1.)}[k]
        for i in range(15):
            a=i*2.4
            q=f.sub(r*.74*cos(a)*rng.random(),r*.74*sin(a)*rng.random(),-.069)
            z=h*rng.uniform(.57,1.23)
            for j in range(3):
                gardens.blade(q,a+2.1*j,r*.28,z,.11*r,rng.choice(LEAF))
            if k=='reeds' and i%5==0:
                q.rod((0,0,0),(.08,0,z),.019,'738147',n=3)
                column(q,.08,0,z,.25,.037,BARK,n=4)
    elif k=='lily':
        for i in range(9):
            a=i*2.4+rng.random()*.5
            r=.26*i
            q=f.sub(r*cos(a),r*sin(a),.027+.005*i,a)
            for j in range(7):
                q.tri((0,0,0),(.49*cos(j*pi/4),.52*sin(j*pi/4),.027),
                      (.49*cos((j+1)*pi/4),.52*sin((j+1)*pi/4),.027),LEAF[i%5])
            if i in (1,6):
                for j in range(8):
                    q.sub(0,0,0,j*pi/4).tri((0,0,0),(.19,.08,.126),(.16,-.08,.11),'f7c4cb')
                column(q,0,0,.014,.091,.047,GOLD,n=5)
    elif k=='treepit':
        f.b(0,0,.003,1.24,1.24,.021,'73523d')
        for s in SIDES:
            f.b(.648*s,0,.023,.079,1.37,.088,STONE)
            f.b(0,.648*s,.023,1.22,.079,.088,STONE)
            for i in range(5):
                f.b(.415*s,(i-2)*.23,.025,.365,.094,.02,IRON)
    else:
        return False
    return True


def seat(f,c):
    for x in SIDES:
        f.b(x*.195,0,.226,.066,.413,.461,BARK)
    f.b(0,0,.455,.494,.473,.079,c)
    f.b(0,-.205,.691,.461,.061,.432,c)


def furniture(f,k,rng):
    if k in ('bench','seat_d'):
        c=rng.choice((WOOD,'91603b','b18355','9f6847'))
        for s in SIDES:
            f.b(s*.75,0,.198,.13,.421,.488,IRON if k=='bench' else BARK,True)
            if k=='bench':
                f.rod((s*.75,-.214,.24),(s*.75,-.315,.921),.043,IRON,n=4)
        for i in range(3):
            f.b(0,.171*(i-1),.465,1.97,.156,.072,shade(c,.95+.05*i))
        if k=='bench':
            for i in range(rng.choice((1,2))):
                f.b(0,-.269-.02*i,.733+.14*i,1.97,.068,.128,c)
    elif k in ('tableset','cafeset','chess'):
        column(f,0,0,-.055,.807,.104,IRON,.072,6)
        column(f,0,0,.724,.082,.64 if k=='tableset' else .5,
               WOOD if k=='tableset' else CREAM,n=12)
        for s in SIDES:
            if k=='tableset':
                f.b(0,.924*s,.467,1.89,.362,.091,WOOD)
                for i in SIDES:
                    f.b(i*.72,.924*s,.213,.099,.321,.48,BARK)
            else:
                seat(f.sub(0,s*(.71 if k=='cafeset' else .96),0,pi if s==1 else 0),MINT)
        if k=='chess':
            for i in range(8):
                for j in range(i%2,8,2):
                    x,y=(i-3.5)*.081,(j-3.5)*.081
                    f.q((x,y,.81),(x+.08,y,.81),(x+.08,y+.08,.81),(x,y+.08,.81),BARK)
        else:
            for s in SIDES:
                column(f,s*.19,.234*s,.806,.126,.059,rng.choice(PAINT),n=6)
    elif k=='lean':
        for s in SIDES:
            f.b(s*1.2,.55,1.06,.097,.097,2.21,BARK)
            f.b(s*1.2,-.55,1.25,.097,.097,2.59,BARK)
        for i in range(8):
            x=i*.32-1.3
            f.q((x,-.65,2.59),(x+.32,-.65,2.59),(x+.32,.65,2.13),(x,.65,2.13),MINT if i%2 else CREAM)
    elif k=='rack':
        for s in SIDES:
            for t in SIDES:
                f.rod((2.48*s,1.1*t,-.12),(2.48*s,0,1.98),.061,BARK,n=5)
        f.b(0,0,1.96,5.17,.085,.081,WOOD)
        for i,c in enumerate((CREAM,BLUE,'d59271',MINT,CREAM)):
            x=-1.92+i*.95
            for s in SIDES:
                f.q((x-.4,0,2.024),(x+.4,0,2.024),(x+.41,.23*s,1.08+.12*i),
                    (x-.389,.24*s,1.04+.12*i),c)
    else:
        return False
    return True


def barrel(f,c):
    column(f,0,0,-.049,.52,.324,c,.391,9)
    column(f,0,0,.471,.47,.391,c,.321,9)
    for h in (.166,.741):
        column(f,0,0,h,.067,.374,IRON,n=9)


def supplies(f,k,rng):
    if k in ('barrel','barrelrow'):
        if k=='barrel':
            barrel(f,rng.choice((WOOD,BARK,'985839')))
        else:
            for i in range(5):
                column(f,(i-2)*.868,.118*sin(i*3.3),-.036,1.01,.391,BLUE if i%2 else MINT,n=8)
                column(f,(i-2)*.868,.118*sin(i*3.3),.9,.073,.406,IRON,n=8)
    elif k in ('crate','crates','crst','fishbox'):
        if k=='crates':
            for x,y,z,a in [(-.497,0,0,0),(.493,.082,0,.07),(-.382,.019,.699,-.14)]:
                plank_box(f.sub(x,y,z,a),.94,.894,.71,WOOD)
        elif k=='crate':
            plank_box(f,1.058,1.058,.892,rng.choice((WOOD,'93704d','c78d51')))
            for s in SIDES:
                f.rod((-.47,s*.508,.022),(.47,s*.508,.772),.045,WOOD,n=4)
        else:
            fish=k=='fishbox'
            plank_box(f,3.58 if fish else 1.58,.779,.53,BLUE if fish else WOOD)
            for i in range(7):
                oval(f,(i-3)*(.454 if fish else .191),.103*cos(i*4),.546,.239 if fish else .117,
                     .107,.074 if fish else .139,ZINC if fish else rng.choice(LEAF),5)
    elif k in ('boxes','bricks','cartons','lumber','palletrow','rebar'):
        if k in ('lumber','cartons'):
            for i in range(9):
                f.b(0,0,.049+.098*i,5.88 if k=='lumber' else 1.45,1.41 if k=='lumber' else .913,
                    .093,shade(WOOD if k=='lumber' else 'c39a62',rng.uniform(.861,1.12)),rot=rng.uniform(-.04,.04))
            for s in SIDES:
                f.b((2.29 if k=='lumber' else .364)*s,0,.44,.05,1.427 if k=='lumber' else .95,.904,IRON)
        elif k=='rebar':
            for i in range(12):
                f.rod((-2.84,(i%6-2.5)*.216,.092+.182*(i//6)),(2.84,(i%6-2.5)*.216,.092+.182*(i//6)),
                      .094,'725750',n=5)
        elif k=='palletrow':
            for i in range(3):
                x=(i-1)*1.58
                for s in SIDES:f.b(x+s*.559,0,.089,.132,1.29,.213,BARK)
                for j in range(5):f.b(x,(j-2)*.26,.217,1.535,.239,.079,WOOD)
        elif k=='bricks':
            for i in range(15):
                f.b((i%3-1)*.428,0,.098+.19*(i//3),.408,1.03,.176,shade(CLAY,rng.uniform(.85,1.1)))
        else:
            for i in range(2):
                x=.375 if i else -.375
                f.b(x,0,.362,.715,.739,.753,'c9995c')
                f.b(x,0,.366,.109,.749,.765,CREAM)
    elif k in ('stump3','stump','logs'):
        if k=='logs':
            for i in range(11):
                y=(i%6-2.5+.5*(i//6))*.928
                f.rod((-4.1,y,.41+.79*(i//6)),(4.05+rng.random()*.14,y,.41+.79*(i//6)),
                      .459,rng.choice((BARK,WOOD)),n=7)
        else:
            r=1.71 if k=='stump' else .418
            column(f,0,0,-.204,.858,r,BARK,r*.8,11)
            for i in range(3):
                column(f,0,0,.654+i*.008,.008,r*(.74-.199*i),WOOD if i%2 else 'e2b17c',n=9)
            if k=='stump3':
                f.b(.111,0,.758,.142,.291,.26,IRON)
                f.rod((.109,0,.781),(.792,0,1.491),.049,WOOD,n=6)
    elif k=='basket':
        vessel(f,.361,.357,'c28c4d',BARK)
        for s in SIDES:
            f.rod((s*.341,0,.313),(s*.184,0,.619),.026,WOOD,n=5)
        f.b(0,0,.61,.394,.046,.046,WOOD)
        for i in range(4):oval(f,.152*cos(i*1.57),.152*sin(i*1.57),.398,.116,.116,.123,rng.choice(LEAF),4)
    elif k in ('jars','pot','paintpots','gasb'):
        n={'jars':3,'pot':1,'paintpots':3,'gasb':2}[k]
        for i in range(n):
            q=f.sub((i-(n-1)*.5)*{'jars':.636,'pot':0,'paintpots':.48,'gasb':.62}[k],.082*sin(i*4))
            if k=='paintpots':
                column(q,0,0,0,.426,.215,ZINC,n=7)
                column(q,0,0,.427,.012,.19,PAINT[i],n=7)
            elif k=='gasb':
                column(q,0,0,-.021,.801,.25,'6c8680')
                column(q,0,0,.78,.16,.25,'6c8680',.115)
                column(q,0,0,.94,.11,.09,IRON)
            else:
                r=.393 if k=='pot' else .283
                c=rng.choice((CLAY,MINT,'ba8451'))
                column(q,0,0,0,r*1.43,r*.65,c,r)
                column(q,0,0,r*1.43,r*.746,r,c,r*.551)
                column(q,0,0,r*2.176,.04,r*.631,BARK)
    elif k in ('sacks','compost','hay','tray'):
        if k=='hay':
            f.rod((0,-.86,.853),(0,.86,.853),.866,GOLD,n=14)
            for s in SIDES:f.rod((0,.52*s,.853),(0,.52*s+.058,.853),.887,BARK,n=14)
        elif k=='sacks':
            for i in range(4):
                q=f.sub((i-1.5)*.666,.17*sin(i*4))
                oval(q,0,0,.42,.378,.379,.566,'d4b580',7)
                column(q,0,0,.876,.143,.076,WOOD,.147,5)
        elif k=='tray':
            vessel(f,1.86,.259,'c49355','d7a259',14)
            for i in range(9):
                gardens.blade(f.sub(0,0,.285),i*2.4,1.63,.13,.27,rng.choice(LEAF))
        else:
            plank_box(f,5.14,3.14,1.07,WOOD)
            for i in range(4):oval(f,(i-1.5)*1.11,.076,1.04,.976,1.16,.627,'644730')
    else:
        return False
    return True


def wheel(f,r,spokes=True):
    ring(f,r,r*.865,IRON,14,True)
    if spokes:
        for j in range(4):
            a=j*pi/4
            x,z=r*cos(a),r*sin(a)
            f.rod((-x,0,-z),(x,0,z),.008,ZINC,n=3)


def vehicles(f,k,rng):
    if k in ('bike','bik2','guardbike','trike'):
        if k=='bik2':
            for s in SIDES:vehicles(f.sub(0,.41*s,0,s*.085),'bike',rng)
            return True
        if k=='trike':
            for s in SIDES:
                wheel(f.sub(-.305,s*.294,.146),.146)
                f.rod((-.305,s*.294,.146),(0,0,.335),.031,RED,n=4)
            wheel(f.sub(.28,0,.222),.222)
            gardens.line(f,[(.28,0,.221),(.242,0,.657),(.185,0,.752)],.035,RED)
            f.b(.19,0,.745,.061,.551,.052,ZINC)
            f.b(0,0,.381,.497,.246,.087,GOLD)
        else:
            c=BLUE if k=='guardbike' else rng.choice(PAINT)
            for s in SIDES:wheel(f.sub(.553*s,0,.349),.349)
            a,b,d,e=(-.553,0,.35),(-.21,0,.851),(-.067,0,.301),(.391,0,.806)
            gardens.line(f,[a,b,d,a],.023,c,4)
            gardens.line(f,[d,e,b],.027,c,4)
            gardens.line(f,[(.553,0,.349),e,(.328,0,1.069)],.025,ZINC,4)
            f.b(.328,0,1.073,.051,.554,.048,IRON)
            f.b(-.21,0,.872,.267,.184,.066,BARK)
            if k=='guardbike':plank_box(f.sub(-.535,0,.73),.37,.361,.262,BLUE)
    elif k in ('bikerack','bik3'):
        n=6 if k=='bikerack' else 3
        f.b(0,0,.077,.828*n,.14,.14,IRON)
        for i in range(n):
            x=(i-(n-1)*.5)*.81
            gardens.line(f,[(x,-.657,0),(x,-.657,.659),(x,.657,.659),(x,.657,0)],.042,ZINC,4)
    elif k in ('dolly','trolley'):
        for i in range(3 if k=='trolley' else 1):
            q=f.sub((i-1)*1.321 if k=='trolley' else 0,0)
            q.b(0,0,.221,1.237,.663,.076,IRON)
            for s in SIDES:
                q.rod((-.51,.305*s,.2),(-.582,.305*s,1.),.035,ZINC,n=4)
                q.rod((s*.467,-.34,.115),(s*.467,.34,.115),.107,IRON,n=6)
                if k=='trolley':
                    q.q((-.51,.322*s,.37),(.391,.322*s,.37),(.568,.322*s,.88),(-.51,.322*s,.88),ZINC)
            q.b(-.582,0,1.,.083,.693,.07,RED)
            if k=='trolley':
                q.b(0,0,.883,1.072,.642,.041,ZINC)
                q.b(0,0,.905,.984,.584,.011,IRON)
    elif k=='barrow':
        wheel(f.sub(-1.03,0,.339),.339)
        for s in SIDES:
            f.rod((-1.05,s*.069,.336),(1.39,s*.447,.816),.049,WOOD,n=5)
            f.rod((.393,s*.282,.55),(.5,s*.31,-.058),.04,IRON,n=4)
            f.q((-1.04,s*.45,.922),(.561,s*.45,.922),(.41,s*.31,.5),(-.721,s*.31,.5),MINT)
        for x,u in ((-1.04,-.721),(.561,.41)):
            f.q((x,-.45,.922),(x,.45,.922),(u,.31,.5),(u,-.31,.5),MINT)
        f.b(-.151,0,.49,1.15,.649,.072,IRON)
        oval(f,-.223,0,.752,.639,.363,.272,'74513c')
    elif k=='cart':
        for s in SIDES:
            wheel(f.sub(-.621,s*1.08,.745),.745)
            f.b(-.721,s*.91,1.1,3.236,.089,.589,WOOD)
            f.rod((-.719,s*.639,.818),(2.45,s*.447,.422),.074,BARK,n=5)
        f.b(-.721,0,.794,3.314,1.913,.123,WOOD)
        f.b(-2.331,0,1.1,.112,1.896,.59,BARK)
        f.b(-.621,0,.745,.104,2.23,.112,IRON)
        f.b(.594,0,.398,.113,.14,.821,BARK)
    elif k=='mixer':
        f.b(0,0,.94,8.14,2.29,.437,IRON)
        f.b(2.97,0,1.93,2.328,2.426,1.682,GOLD)
        f.b(3.046,0,2.491,2.249,2.455,.792,'436a78')
        f.b(3.048,0,2.942,2.29,2.48,.14,GOLD)
        for x in (-2.883,-1.751,2.929):
            f.rod((x,-1.25,.536),(x,1.25,.536),.537,IRON,n=9)
        f.rod((1.701,0,1.656),(-1.22,0,2.36),.412,CREAM,1.156,10)
        f.rod((-1.22,0,2.36),(-3.62,0,2.921),1.156,RED,.438,10)
        f.rod((-3.6,0,2.936),(-4.103,0,1.32),.233,ZINC,n=7)
    else:
        return False
    return True


def wildlife(f,k,rng):
    if k in ('hen','goose','duck','egret'):
        if k=='hen':
            oval(f,0,0,.238,.247,.148,.154,rng.choice((GOLD,CREAM,CLAY)))
            oval(f,.18,0,.386,.101,.087,.119,CREAM)
            oval(f,.189,0,.509,.077,.041,.052,RED)
            f.rod((.249,0,.397),(.343,0,.377),.041,GOLD,.003,5)
            f.rod((-.146,0,.284),(-.319,0,.461),.077,BARK,.019,6)
            for s in SIDES:column(f,0,.067*s,0,.177,.018,GOLD,n=4)
        else:
            duck=k=='duck'
            if duck:f.scale*=.742
            h=.498 if k=='egret' else .113
            if k=='egret':
                for s in SIDES:column(f,0,.046*s,0,h,.015,IRON,n=4)
            oval(f,0,0,h,.351,.181,.196,'a77d52' if duck else CREAM,7)
            z=h+(.23 if duck else .527)
            c='35624a' if duck else CREAM
            gardens.line(f,[(.17,0,h),(.21,0,(z+h)/2),(.286,0,z)],.067,c,6)
            oval(f,.311,0,z,.108,.097,.111,c)
            f.rod((.381,0,z),(.628 if k=='egret' else .544,0,z-.031),.044,GOLD,.011,5)
            for s in SIDES:oval(f,.354,.085*s,z+.023,.013,.013,.014,IRON,4)
    elif k in ('sheep','horse','dog'):
        if k=='dog':gardens.animals(f,k,rng)
        else:
            wool=k=='sheep'
            if wool:f.scale*=.6
            c=CREAM if wool else BARK
            oval(f,-.095,0,1.07,.839,.364,.451,c,8)
            for s in SIDES:
                for t in SIDES:column(f,.596*s-.09,t*.219,-.04,1.02,.071,IRON,.115,5)
            f.rod((.416,0,1.02),(.782,0,1.729),.283,c,.176,7)
            oval(f,.948,0,1.65,.365,.183,.206,IRON if wool else c)
            for s in SIDES:f.rod((.81,s*.094,1.772),(.761,s*.169,1.976),.066,BARK,.016,4)
            f.rod((-.835,0,1.248),(-1.07,0,.498),.092,BARK,.053,6)
    else:
        return False
    return True


def recreation(f,k,rng):
    if k=='swing':
        for s in SIDES:
            for t in SIDES:
                f.rod((s*2.68,t*1.141,-.137),(s*2.68,0,2.937),.083,MINT,n=6)
                x=s*1.13+.42*t
                column(f,x,0,.51,2.39,.021,IRON,n=4)
            f.b(s*1.13,0,.516,.966,.422,.098,RED)
        f.b(0,0,2.913,5.79,.175,.173,WOOD)
    elif k=='sandpit':
        f.b(0,0,.012,5.14,4.13,.213,'e7c78b')
        for s in SIDES:
            f.b(2.59*s,0,.111,.164,4.347,.336,WOOD)
            f.b(0,2.09*s,.111,5.088,.176,.336,WOOD)
        oval(f,.783,.89,.148,.849,.747,.473,'d8b67d')
        vessel(f.sub(-1.04,.33,.144),.198,.354,RED,GOLD,7)
    elif k=='hopscotch':
        for i in range(7):
            for y in ((-.45,.45) if i in (2,4,6) else (0,)):
                q=f.sub((i-3)*.762,y,.021)
                for s in SIDES:
                    q.q((s*.345,-.417,0),(s*.378,-.417,0),(s*.378,.417,0),(s*.345,.417,0),CREAM)
                    q.q((-.378,s*.407,0),(.378,s*.407,0),(.378,s*.44,0),(-.378,s*.44,0),CREAM)
    elif k=='hoop':
        column(f,0,-.815,-.173,3.486,.103,MINT)
        f.b(0,-.483,3.28,.142,.791,.139,IRON)
        f.b(0,-.043,3.426,1.78,.121,1.044,CREAM)
        ring(f.sub(0,.278,3.05),.254,.212,RED)
        for i in range(8):
            a=i*pi/4
            f.rod((.23*cos(a),.278+.23*sin(a),3.05),(.16*cos(a),.278+.16*sin(a),2.73),.011,CREAM,n=3)
    elif k=='climb':
        for s in SIDES:
            for t in SIDES:column(f,2.94*s,1.866*t,-.14,2.67,.078,BLUE,n=6)
            for i in range(4):f.b(0,s*1.866,.62+i*.614,5.934,.092,.092,RED)
        for i in range(11):f.b((i-5)*.576,0,2.466,.094,3.754,.094,GOLD)
    elif k=='spinner':
        column(f,0,0,-.1,.415,.278,IRON)
        column(f,0,0,.269,.143,2.121,BLUE,n=16)
        column(f,0,0,.393,.824,.119,RED)
        for i in range(5):
            q=f.sub(0,0,0,tau*i/5)
            q.b(.931,0,1.169,1.86,.088,.088,GOLD)
            column(q,1.82,0,.413,.764,.052,RED,n=5)
    elif k in ('tent_g','tent_o','tent_b','tent'):
        if k=='tent':
            for s in SIDES:
                f.q((-2.89,s*2.04,0),(2.89,s*2.04,0),(2.89,0,2.771),(-2.89,0,2.771),MINT)
                f.tri((s*2.89,-2.041,0),(s*2.89,2.041,0),(s*2.89,0,2.771),CREAM)
                f.tri((s*2.897,-.878,0),(s*2.897,.878,0),(s*2.897,0,2.179),IRON)
        else:
            c={'tent_g':MINT,'tent_o':CLAY,'tent_b':BLUE}[k]
            oval(f,0,0,.748,2.59,1.738,1.693,c,12)
            f.tri((-1.113,1.546,0),(1.113,1.546,0),(0,1.57,2.014),IRON)
            for s in SIDES:f.tri((1.113*s,1.546,0),(1.72*s,.82,0),(0,1.57,2.014),CREAM)
            f.tri((-1.72,.82,0),(1.72,.82,0),(0,1.57,2.014),c)
    elif k in ('mats','fire'):
        if k=='mats':
            for i in range(3):
                q=f.sub((i-1)*1.714,0,0,.032*cos(i))
                q.b(0,0,.017,1.65,3.696,.041,'d1b573')
                for s in SIDES:q.b(0,s*1.672,.043,1.647,.109,.014,MINT)
        else:
            for i in range(6):
                q=f.sub(0,0,0,i*pi/3)
                q.rod((.78,0,.084),(.117,0,.619),.102,BARK,n=5)
                q.rod((.331,0,.253),(.163,0,.796+.318*sin(i)),.176,GOLD if i%2 else CLAY,.008,5)
    else:
        return False
    return True


def domestic(f,k,rng):
    if k=='hosec':
        f.b(0,0,.32,.184,.142,.771,ZINC)
        for i in range(4):
            ring(f.sub(0,.08+i*.045,.388),.347,.229,MINT,14,True)
        gardens.line(f,[(.27,.216,.36),(.38,.353,.078),(.121,.383,.023)],.036,MINT)
        f.b(0,.228,.391,.144,.169,.127,IRON)
    elif k=='acfl':
        f.b(0,0,.459,1.754,.476,.988,'dbd8c7')
        for s in SIDES:
            q=f.sub(s*.419,.244,.465)
            q.rod((0,-.016,0),(0,.019,0),.372,IRON,n=13)
            for j in range(3):
                a=j*tau/3
                q.tri((0,.027,0),(.313*cos(a),.027,.313*sin(a)),(.32*cos(a+.92),.027,.32*sin(a+.92)),ZINC)
            ring(q.sub(0,.036),.266,.247,ZINC,10,True)
    elif k in ('tyre','tyres','lifering'):
        n=5 if k=='tyres' else 1
        if k=='lifering':
            f.b(0,-.09,.631,.093,.088,1.32,WOOD)
            ring(f.sub(0,0,.862),.398,.227,'ec6034',16,True)
            for s in SIDES:
                f.b(s*.306,0,.862,.19,.071,.079,CREAM)
                f.b(0,0,.862+s*.306,.079,.071,.19,CREAM)
        else:
            for i in range(n):
                q=f.sub((i-(n-1)*.5)*.947,0)
                ring(q.sub(0,0,.263),.446,.265,IRON,10)
                for j in range(10):
                    a,b=j*tau/10,(j+1)*tau/10
                    q.q((.446*cos(a),.446*sin(a),0),(.446*cos(b),.446*sin(b),0),
                        (.446*cos(b),.446*sin(b),.263),(.446*cos(a),.446*sin(a),.263),'383b3a')
    elif k=='well':
        column(f,0,0,-.105,.915,1.093,STONE,n=12)
        column(f,0,0,.81,.014,.857,'425454',n=12)
        for s in SIDES:
            f.b(1.181*s,0,1.392,.178,.19,2.98,BARK)
            f.q((-1.5,1.279*s,2.3),(1.5,1.279*s,2.3),(1.5,0,2.945),(-1.5,0,2.945),CLAY)
        f.b(0,0,1.746,2.846,.122,.122,WOOD)
        column(f,0,0,.873,.869,.024,WOOD,n=4)
        vessel(f.sub(0,0,.858),.23,.32,ZINC,WATER,6)
    elif k=='taps':
        for s in SIDES:f.b(s*1.9,0,.366,.247,.92,.816,STONE)
        f.b(0,0,.782,4.968,1.136,.194,CREAM)
        for i in range(4):
            q=f.sub((i-1.5)*1.168,0,.88)
            q.b(0,0,0,.838,.598,.031,'84acae')
            gardens.line(q,[(0,-.394,0),(0,-.394,.339),(0,0,.339),(0,0,.251)],.032,ZINC,4)
    elif k=='coop':
        f.b(0,-.37,.961,3.928,1.731,1.75,WOOD)
        for s in SIDES:
            f.q((-2.182,s-.37,1.783),(2.182,s-.37,1.783),(2.182,-.37,2.553),(-2.182,-.37,2.553),RED)
            f.tri((2.0*s,-1.37,1.783),(2.0*s,.63,1.783),(2.0*s,-.37,2.553),BARK)
            f.b(s*1.17,.505,1.098,.891,.049,.817,IRON)
            for j in (-1,0,1):f.b(1.17*s+.232*j,.549,1.098,.063,.057,.864,WOOD)
        f.b(0,.536,.827,.676,.074,.966,BARK)
        for i in range(6):f.b(0,.62+i*.136,.357-.062*i,.706,.144,.056,WOOD)
    elif k=='letterbox':
        f.b(0,0,.548,.101,.111,1.158,BARK)
        f.b(0,0,1.213,.736,.547,.429,RED)
        f.b(0,.275,1.265,.478,.027,.054,IRON)
        f.b(0,0,1.441,.796,.588,.06,BARK)
    elif k=='lantern':
        f.b(-.317,0,1.117,.084,.088,2.349,WOOD)
        f.b(-.037,0,2.196,.736,.098,.095,BARK)
        oval(f,.177,0,1.807,.263,.253,.39,'ffb455',9)
        for s in SIDES:column(f,.177,0,1.768+s*.328,.071,.19,IRON)
    else:
        return False
    return True


def industry(f,k,rng):
    if k in CONTAINER:
        c=CONTAINER[k]
        f.b(0,0,1.26,12.09,2.326,2.595,c,True)
        for s in SIDES:
            f.b(s*6.049,0,1.292,.079,2.327,2.33,shade(c,.89))
            f.b(s*6.098,0,1.267,.039,.087,2.39,ZINC)
            for j in range(18):
                x=(j-8.5)*.67
                f.q((x,s*1.164,.104),(x+.188,s*1.164,.104),(x+.188,s*1.164,2.476),(x,s*1.164,2.476),shade(c,.84))
    elif k in ('column','bollard','cone','stake_r','gate_b','gatepost'):
        if k=='column':
            f.b(0,0,1.74,.493,.493,3.572,STONE)
            for s in SIDES:
                for t in SIDES:column(f,.165*s,.165*t,3.49,.491,.027,IRON,n=4)
        elif k=='bollard':
            column(f,0,0,-.127,1.02,.268,IRON)
            column(f,0,0,.724,.126,.286,CREAM)
        elif k=='cone':
            f.b(0,0,.025,.398,.398,.096,IRON)
            column(f,0,0,.067,.742,.177,'ef6437',.028)
            column(f,0,0,.446,.139,.106,CREAM,.079)
        elif k=='gatepost':
            for s in SIDES:
                f.b(s*2.716,0,1.711,.794,1.361,3.56,STONE,True)
                f.b(s*2.716,0,3.509,.891,1.51,.22,CREAM)
            f.b(0,0,3.831,6.295,.661,.427,RED)
        else:
            for s in SIDES if k=='gate_b' else (0,):
                column(f,.942*s,0,-.083,1.863,.053,RED,n=5)
            f.b(0,0,1.346,1.88 if k=='gate_b' else .614,.027,.529,BLUE if k=='gate_b' else RED)
    elif k=='cablereel':
        column(f,0,0,.077,1.207,.757,IRON,n=13)
        for z in (0,1.28):column(f,0,0,z,.123,.99,WOOD,n=13)
        column(f,0,0,1.403,.041,.198,BARK)
    elif k=='clararm':
        # Here scale denotes the radius of the treatment basin in metres.
        r=f.scale
        f=gardens.Model(f,1,None)
        column(f,0,0,-.27,1.28,.69,ZINC)
        f.b(r*.5,0,.84,r,.64,.207,IRON)
        for i in range(5):f.b(i*r*.24,0,.34,.076,.077,1.144,ZINC)
    elif k=='transformer':
        f.b(0,0,1.101,3.841,2.895,2.349,'78928a')
        for j in range(7):f.b((j-3)*.453,0,1.13,.171,3.057,1.986,IRON)
        for i in range(3):
            x=i*1.12-1.12
            column(f,x,0,2.23,.912,.12,ZINC,n=5)
            column(f,x,0,2.761,.141,.209,BARK,n=6)
    elif k=='busbar':
        for s in SIDES:
            for t in SIDES:f.b(2.456*s,1.326*t,2.1,.161,.163,4.421,IRON)
            f.b(0,1.326*s,4.318,5.362,.284,.236,ZINC)
        for j in range(4):
            x=(j-1.5)*1.375
            for s in SIDES:column(f,x,1.326*s,4.433,.47,.118,BARK,n=5)
            f.b(x,0,4.925,.054,2.821,.079,IRON)
    elif k=='compact':
        f.b(0,0,.933,2.882,1.992,1.928,MINT)
        f.b(0,.973,1.201,2.398,.197,.949,IRON)
        for i in range(5):f.b((i-2)*.485,1.114,1.206,.13,.148,.993,ZINC)
        f.b(0,0,1.991,2.982,2.06,.176,GOLD)
    elif k=='chimney':
        column(f,0,0,-.74,19.417,2.132,'954b37',1.245,14)
        for i in range(3):column(f,0,0,17.7-2.34*i,.973,1.32+i*.106,CREAM,n=14)
    elif k=='fueltank':
        f.rod((-2.951,0,1.374),(2.951,0,1.374),1.162,CREAM,n=14)
        for s in SIDES:
            f.b(1.881*s,0,.191,.324,2.264,.563,IRON)
            f.rod((1.835*s,0,1.374),(1.835*s+.114,0,1.374),1.199,ZINC,n=14)
        column(f,0,0,2.434,.236,.342,IRON)
    elif k=='pumpwell':
        column(f,0,0,-.133,.647,1.463,STONE,n=14)
        column(f,0,0,.493,.777,.58,MINT,n=12)
        gardens.line(f,[(0,0,1.181),(0,0,1.881),(1.14,0,1.883),(1.14,0,.49)],.147,ZINC,8)
        ring(f.sub(0,0,1.986),.411,.337,RED)
    elif k in ('mast','radar'):
        if k=='mast':
            column(f,0,0,-.374,12.082,.253,ZINC,.119)
            for i in range(3):
                q=f.sub(0,0,0,i*tau/3)
                q.rod((0,0,8.3),(5.284,0,-.231),.031,IRON,n=4)
                q.b(.212,0,10.845,.241,.261,1.493,CREAM)
        else:
            column(f,0,0,0,2.363,.216,IRON)
            f.rod((0,0,2.286),(.416,0,2.933),.226,CREAM,1.553,16)
            f.rod((.416,0,2.933),(1.063,0,3.916),.051,IRON,n=5)
            oval(f,1.063,0,3.916,.126,.119,.131,RED)
    elif k=='stain':
        oval(f,0,0,.012,.505,.264,.007,'867a6b',9)
    else:
        return False
    return True


def waterfront(f,k,rng):
    if k in ('rowboat','swanboat'):
        swan=k=='swanboat'
        c=CREAM if swan else rng.choice((MINT,BLUE,RED))
        for s in SIDES:
            def pt(j,z):
                t=j/5.-1
                return (1.8 if swan else 2.27)*t,s*(1-t*t)*(.81+z*.22),z+.169*t*t
            for i in range(10):
                f.q(pt(i,-.173),pt(i+1,-.173),pt(i+1,.384),pt(i,.384),c)
                f.q(pt(i,.384),pt(i+1,.384),pt(i+1,.424),pt(i,.424),WOOD)
                a,b=pt(i,.011),pt(i+1,.011)
                f.q(a,b,(b[0],0,b[2]),(a[0],0,a[2]),BARK)
            f.b(.643*s,0,.32,.339,1.465,.082,CREAM)
        if swan:
            gardens.line(f,[(1.21,0,.191),(.999,0,.904),(1.27,0,1.492)],.175,CREAM,7)
            oval(f,1.426,0,1.463,.266,.247,.245,CREAM)
            f.rod((1.622,0,1.46),(1.893,0,1.31),.089,GOLD,.039)
    elif k=='lifejk':
        for s in SIDES:f.b(.746*s,0,.793,.086,.086,1.726,IRON)
        f.b(0,0,1.574,1.663,.089,.09,IRON)
        for x in (-.44,0,.44):
            for s in SIDES:f.b(x+s*.102,0,1.243,.168,.225,.656,'ed723c')
            f.b(x,0,1.143,.391,.246,.067,IRON)
    elif k=='fountain':
        vessel(f,3.82,.527,STONE,WATER,22)
        column(f,0,0,.534,1.288,.553,CREAM,.312,n=9)
        vessel(f.sub(0,0,1.726),1.483,.379,STONE,WATER,14)
        for i in range(7):
            q=f.sub(0,0,0,tau*i/7)
            gardens.line(q,[(1.391,0,2.089),(1.783,0,1.947),(2.214,0,.531)],.048,'b2d8d7',4)
    elif k=='clockf':
        column(f,0,0,-.098,.248,1.469,MINT,n=16)
        for i in range(12):
            a=i*pi/6
            column(f,1.212*cos(a),1.212*sin(a),.142,.107,.154,GOLD if i%3 else RED,n=5)
        f.b(.421,.132,.277,.997,.091,.066,CREAM,rot=.31)
        f.b(-.222,.231,.277,.724,.115,.06,CREAM,rot=-.81)
    elif k=='rb_2':
        column(f,0,0,-.291,.476,9.56,STONE,n=30)
        column(f,0,0,.183,.122,9.21,'7c9750',n=30)
        ring(f.sub(0,0,.317),6.8,6.1,'e8cd98',30)
        for i in range(10):
            a=tau*i/10
            oval(f,8*cos(a),8*sin(a),.449,.795,.797,.652,LEAF[i%5])
    elif k=='statue':
        column(f,0,0,-.138,1.418,.682,STONE,.461,n=7)
        for i in range(3):
            q=f.sub(0,0,1.229,i*tau/3)
            q.rod((0,0,0),(.271,0,1.938-i*.404),.055,'416e62',n=6)
            gardens.blade(q,0,1.17,2.882-i*.541,.645,'5b8878')
    else:
        return False
    return True

def fixture(p, f: Frame):
    """Return False, with no mesh output, when the caller owns the kind."""
    k=p['kind']
    rng=Random(round(f.x*100)*100003+round(f.y*100))
    m=gardens.Model(f,p.get('scale',1.),None)
    if k in GARDEN:
        return gardens.prop(f,p,rng)
    if k in CRAFT:
        return village_crafts.prop(m,p,rng,2)
    if k in WORKSHOP or k in SKIP:
        import transport
        if k in SKIP:
            transport.skip(m,k)
        else:
            transport.workshop(m,k,1.)
        return True
    return any(draw(m,k,rng) for draw in (vegetation,furniture,supplies,vehicles,wildlife,recreation,domestic,industry,waterfront))
