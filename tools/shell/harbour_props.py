"""Shell Island survey props. Local +Z is up, dimensions are metres."""
from math import cos, sin, pi, tau
from random import Random

from craft import loop, roundbox, skin
from mesh import shade
from shop_parts import line, arc, wood, oak, iron, brass, ivory, teal, tar, straw

KINDS = set("""swing hive skip_g skip_b bin well bollard cart barrow hammock
ladder rack tableset table hoist swimrope fire shellheap coral_a coral_b
coral_c coral_d""".split())

rope = 'edc988'
red = 'c6573a'
sides = (-1, 1)


def bollard(f, s):
    # Flared iron head, bolted foot, and a continuous two-turn hawser.
    f.rod((0,0,-.02),(0,0,.074),.278*s,iron,.256*s,12,True)
    f.rod((0,0,.06),(0,0,.49*s),.147*s,'485857',.126*s,10,True)
    f.rod((0,0,.43*s),(0,0,.54*s),.199*s,iron,.214*s,12)
    f.rod((0,0,.54*s),(0,0,.571*s),.214*s,'657570',.178*s,12)
    for x in sides:
        for y in sides:
            f.rod((x*.15*s,y*.15*s,.07),(x*.15*s,y*.15*s,.097),.026*s,brass,n=6)
    # Build joined rings so the rope doesn't split into separate cylinders at bends.
    rings = []
    for i in range(37):
        a = i*tau/18
        ring = []
        for j in range(6):
            t = j*tau/6
            r = (.173+.038*cos(t))*s
            ring.append((r*cos(a),r*sin(a),(.145+.0043*i+.038*sin(t))*s))
        rings.append(ring)
    skin(f,rings,rope,caps=True)


def hoist(f):
    f.b(0,0,1.97,.36,.36,4.08,wood,True)
    f.b(1.44,0,3.1,3.84,.26,.3,oak)
    for side in sides:
        f.rod((0,side*.14,1.5),(1.76,side*.14,3.08),.103,wood,n=4)
        f.rod((0,side*.124,3.91),(3.16,side*.124,3.18),.031,iron)
        f.rod((0,side*.83,0),(0,side*.12,1.18),.11,oak,n=4)
    for z in (.12,.43,2.82,3.79):
        f.b(0,0,z,.388,.388,.106,iron)
    # Winch, sheave, suspended tackle and open hook.
    for x,z,r in ((-.39,1.26,.208),(-.39,3.14,.162),(3.16,3.06,.206),(3.16,1.71,.167)):
        for side in sides:
            f.rod((x,0,z),(x,side*.145,z),r,iron,n=14)
            f.rod((x,side*.145,z),(x,side*.183,z),r*.37,brass,n=8)
        f.rod((x,-.073,z),(x,.073,z),r+.019,rope,n=14)
    f.b(-.29,0,1.26,.48,.19,.16,iron)
    for x in (2.99,3.33):
        f.rod((x,0,1.7),(x,0,3.14),.032,rope)
    line(f,[(-.57,0,1.26),(-.57,0,3.19),(-.42,0,3.326),(3.16,0,3.29)],.031,rope)
    line(f,[(3.16,0,1.6),(3.16,0,1.39),(3.29,0,1.29),(3.25,0,1.17),
            (3.09,0,1.15),(3.0,0,1.29)],.04,iron)


def ladder(f):
    dock = f.y < 15810
    # Dock normals point along local +Y. The inland ladder leans to the east wall.
    def rail(x,t):
        return (x,.6-.3*t,-2.79+3.53*t) if dock else (x,1.96*t,-.12+3.35*t)
    for side in sides:
        x = side*.337
        f.rod(rail(x,0),rail(x,1),.056,wood,n=6)
        if dock:
            line(f,[rail(x,1),(x,.11,.85),(x,-.17,.85),(x,-.3,.721),(x,-.3,0)],.052,oak)
            f.rod((x,0,-.34),(x,.406,-.34),.043,iron)
    for i in range(1,12):
        f.rod(rail(-.34,i/12),rail(.34,i/12),.044,straw,n=6)


def refuse(f,k):
    if k == 'bin':
        f.rod((0,0,-.05),(0,0,.89),.274,'456d68',.322,12,True)
        f.rod((0,0,.863),(0,0,.97),.376,'294f4b',.311,12)
        line(f,[(-.107,0,.95),(-.107,0,1.04),(.107,0,1.04),(.107,0,.95)],.029,brass)
        return
    color = '438363' if k == 'skip_g' else '4376a0'
    dark = shade(color,.65)
    for x in (-.817,.817):
        for y in (-.388,.388):
            f.b(x,y,.208,.083,.11,.217,iron)
            for sign in sides:
                f.rod((x,y,.107),(x+sign*.058,y,.107),.113,'393637',n=10)
                f.rod((x,y,.107),(x+sign*.063,y,.107),.05,straw,n=8)
    rings = [[(x,y,z) for x,y in loop(w,d,.094,2)]
             for w,d,z in [(1.85,.96,.227),(1.98,1.09,.337),(2.24,1.31,1.32)]]
    skin(f,rings,color,caps=True)
    roundbox(f,0,0,1.325,2.36,1.4,.106,dark,.07,solid=True)
    for side in sides:
        for x in (-.87,-.48,.48,.87):
            f.rod((x,side*.534,.316),(x,side*.66,1.29),.037,shade(color,1.1),n=5)
        roundbox(f,.583*side,0,1.416,1.15,1.386,.106,shade(color,1.08),.062)
        f.b(.583*side,.647,1.465,.44,.137,.071,dark)
        f.rod((.11*side,-.7,1.42),(1.04*side,-.7,1.42),.056,iron)
        f.b(1.11*side,0,1.041,.152,.45,.212,dark)
    # Coarse inner body under the moulded ribs and rim.
    f.b(0,0,.78,1.84,.93,1.06,color,True)


def swing(f,rng):
    paint = rng.choice([teal,red,'d59445'])
    for side in sides:
        for lean in sides:
            def leg(t):
                return (side*(1.39-.26*t),lean*(.85-.85*t),-.18+2.99*t)
            f.rod(leg(0),leg(1),.112,wood,.091,8,True)
            f.rod(leg(.05),leg(.18),.116,paint,n=8)
        f.b(1.24*side,0,1.49,.113,.95,.114,oak)
        f.rod((side*1.17,0,2.17),(side*.65,0,2.7),.072,oak)
        x = side*.466
        f.rod((x,0,2.82),(x,0,.454),.025,rope)
        for j in range(3):
            f.rod((x-.091+j*.067,0,2.69),(x-.031+j*.067,0,2.69),.155,rope,n=10)
        f.ball(x,0,.433,.057,rope)
    f.rod((-1.47,0,2.69),(1.47,0,2.69),.12,oak,n=10)
    roundbox(f,0,0,.514,1.109,.41,.084,paint,.046,solid=True)
    f.b(0,0,.559,1.039,.346,.014,straw)


def hive(f,rng):
    paint = rng.choice(['cb6941','4b8080','e5ad4e','8b9b67'])
    for side in sides:
        for sign in sides:
            f.b(side*.39,sign*.32,.152,.109,.113,.516,wood)
        for z in (.57,.865):
            f.b(.508*side,0,z,.078,.336,.064,wood)
        for y in (-.464,.464):
            f.tri((0,y,1.346),(side*.514,y,1.11),(0,y,1.11),oak)
            f.rod((0,y,1.298),(side*.634,y,1.011),.047,wood,n=4)
        f.q((0,-.577,1.346),(side*.651,-.577,1.047),(side*.651,.577,1.047),(0,.577,1.346),paint)
        f.b(side*.646,0,1.027,.051,1.162,.072,paint)
    f.b(0,0,1.342,.084,1.17,.046,wood)
    f.b(0,0,.388,1.06,1.03,.107,paint)
    for z in (.575,.896):
        f.b(0,0,z,1.,.929,.308,straw,True)
    f.b(0,0,1.055,1.073,.993,.116,oak)
    f.b(0,.474,.531,.361,.032,.071,tar)
    f.b(0,.565,.47,.523,.247,.05,oak)


def well(f,rng):
    stones = ['9a8771','b6aa92','c9baa1','ab9981','968b76']
    # Open masonry ring, mortared blocks in staggered courses.
    for i in range(13):
        def joint(j,z):
            a = j*tau/13
            return (.917*cos(a),.917*sin(a),z)
        f.q(joint(i,-.05),joint(i+1,-.05),joint(i+1,.845),joint(i,.845),tar,True)
    for row in range(4):
        outer = 1.067 if row == 3 else .996
        for i in range(13):
            g = f.sub(0,0,.235*row-.043,(i+.5*(row%2))*tau/13)
            outline = [(r*cos(t),r*sin(t)) for r,t in
                       [(outer,-.237),(outer,.237),(.702,.237),(.702,-.237)]]
            skin(g,[[(u,v,w) for u,v in outline] for w in [0,.229]],rng.choice(stones),caps=True)
    f.rod((0,0,-.03),(0,0,.058),.766,'283f43',n=16)
    for side in sides:
        f.b(side*.883,0,1.38,.17,.171,1.623,wood,True)
        f.b(side*.883,0,1.962,.225,.219,.26,iron)
    f.rod((-1.07,0,1.974),(1.196,0,1.974),.093,oak,n=10)
    f.b(1.193,0,1.807,.074,.097,.418,iron)
    f.rod((1.19,0,1.64),(1.469,0,1.64),.052,oak)
    for i in range(8):
        f.rod((-.24+i*.053,0,1.974),(-.19+i*.053,0,1.974),.133,rope,n=10)
    f.rod((.16,.12,1.975),(.16,.12,1.315),.018,rope)
    arc(f,.16,.12,1.114,.212,iron,.018,True,n=10,end=pi)
    f.rod((.16,.12,.766),(.16,.12,1.119),.165,oak,.216,12)
    for z,r in [(.81,.18),(1.123,.222)]:
        f.rod((.16,.12,z-.034),(.16,.12,z),r,iron,n=12)
    f.rod((.16,.12,1.119),(.16,.12,1.126),.186,tar,n=12)


def trolley(f,cart,s):
    # Single-wheel barrow with kickstands or four-wheel plank cart.
    for x in ([-.799,.799] if cart else [.766]):
        for y in ([-.585,.585] if cart else [0]):
            for side in sides:
                f.rod((x,y,.253),(x,y+side*.071,.253),.26,iron,n=12)
                f.rod((x,y,.253),(x,y+side*.075,.253),.184,oak,n=12)
                f.rod((x,y,.253),(x,y+side*.123,.253),.073,brass,n=8)
        if cart:
            f.rod((x,-.588,.253),(x,.588,.253),.055,iron)
            for side in sides:
                f.b(x,.404*side,.347,.106,.085,.197,wood)
    if cart:
        f.b(0,0,.47,2.319,1.081,.129,wood,True)
        for side in sides:
            for x in (-1.012,0,1.012):
                f.b(x,side*.519,.78,.09,.092,.687,wood)
            for z in (.67,.908):
                f.b(0,side*.571,z,2.34,.048,.19,straw)
                f.b(side*1.122,0,z,.051,1.09,.183,oak)
            f.rod((-1,side*.338,.39),(-2.06,side*.23,.723),.052,wood)
        f.rod((-2.06,-.31,.723),(-2.06,.31,.723),.059,teal)
    else:
        skin(f,[[(x,y,z) for x,y in loop(w,d,.09,2)]
                for w,d,z in [(1.006,.601,.516),(1.467,.86,.923),(1.392,.804,.925),
                              (.972,.55,.566)]],'738f87')
        f.b(0,0,.539,1.011,.59,.064,'56766d',True)
        for side in sides:
            f.rod((.357,.191*side,.323),(.33,.21*side,.533),.039,iron)
            # Scale the shafts to the available survey footprint around each barrow.
            f.rod((.787,.124*side,.236),(-1.221*s,.419*side,.649),.046,wood)
            f.rod((-1.092*s,.401*side,.62),(-1.337*s,.443*side,.678),.057,red)
            f.rod((-.45,.266*side,.514),(-.547,.321*side,-.033),.039,iron)


def hammock(f):
    # The two palm trunks are planted by the island compiler at +/-2.15 m.
    def cloth(t,i):
        u = i/6
        return (1.505*t,.574*u*(1-.493*t*t),
                .616+.658*t*t+.214*u*u+.016*cos(13*u+2*t))
    rows = [[cloth(i/10,j) for j in range(-6,7)] for i in range(-10,11)]
    skin(f,rows,lambda i,j: (teal,ivory,red,straw)[min(j-1,12-j)%4],closed=False)
    for side in sides:
        anchor = (2.15*side,0,1.658)
        line(f,[cloth(side,i) for i in range(-6,7)],.027,wood)
        line(f,[cloth(i/10,6*side) for i in range(-10,11)],.018,ivory)
        for i in range(-6,7,2):
            f.rod(cloth(side,i),anchor,.013,rope,n=4)
        for z in (1.618,1.677):
            arc(f,*anchor[:2],z,.224,rope,.031,n=12)


def shell(f,x,y,z,r,color,a,tilt=0):
    # A fan of ribs joined to the raised hinge. Two short rows suffice at street scale.
    g = f.sub(x,y,z,a)
    def rib(i,t):
        angle = (i-5)*.235
        d = r*t*(1-.221*(abs(i-5)/5)**3)
        w = d*cos(angle)
        h = r*(.264*sin(t*pi)*cos(angle)+.061*(i%2)*t)
        return (d*sin(angle),w*cos(tilt)-h*sin(tilt),w*sin(tilt)+h*cos(tilt))
    for j in range(10):
        c = shade(color,1 if j%2 else .869)
        g.tri((0,0,0),rib(j+1,.55),rib(j,.55),c)
        g.q(rib(j,.55),rib(j+1,.55),rib(j+1,1),rib(j,1),c)


shell_colors = [ivory,'e4ab93','edd7b8','f3c384','baaeb0','fff1e5']


def shellheap(f,rng,s):
    # The dark interstices sit below individual overlapping shells.
    for row,number in enumerate([26,21,16,12,8,4]):
        r = (1.055-.179*row)*s
        z = .124*row
        f.rod((0,0,z-.064),(0,0,z+.095),r+.142,rng.choice(['c7926b','caa485']),r+.069,12)
        for i in range(number):
            a = (i+.33*row)*tau/number
            d = r*rng.uniform(.91,1.06)
            shell(f,d*cos(a),d*sin(a),z+.086,rng.uniform(.224,.309)*s,
                  rng.choice(shell_colors),a-pi/2+rng.uniform(-.8,.8),rng.uniform(-.51,.18))
    for i in range(5):
        shell(f,0,0,.709,.245*s,rng.choice(shell_colors),i*tau/5,rng.uniform(-.15,.25))


def fish(f,x,y,z,a):
    g = f.sub(x,y,z,a)
    g.ball(0,0,0,.227,'93b1ad',.378,.26,7)
    g.tri((-.158,0,0),(-.303,-.083,.017),(-.296,.083,.019),red)
    g.rod((.136,.021,.032),(.136,.021,.053),.018,iron,n=6)


def rack(f,rng,s):
    w = 1.746*s
    for x in (-w,w):
        for y in sides:
            f.rod((x,.648*y,-.198),(x,.6*y,1.227-.521*y),.063,wood,solid=True)
        f.rod((x,-.7,1.834),(x,.7,.621),.067,oak)
    for i in range(12):
        y = i*.107-.59
        f.rod((-w,y,1.227-.867*y),(w,y,1.227-.867*y),.038,straw,n=5)
    for i in range(4):
        for j in range(3):
            x,y = (i-1.5)*.613,(j-1)*.38
            if i == 3 or f.x > 5900:
                shell(f,x,y-.096,1.397-.867*y,.266,rng.choice(shell_colors),0,-.678)
            else:
                fish(f,x,y,1.342-.867*y,rng.uniform(-.092,.092))


def table(f,rng,chairs):
    tray = 5873 < f.x < 5878 and 15819 < f.y < 15824
    paint = rng.choice([teal,wood,'ba6947','778c69'])
    w,d = (1.96,1.18) if tray else (1.69,.991)
    for side in sides:
        for end in sides:
            f.b(side*(w/2-.131),end*(d/2-.128),.298,.097,.103,.849,wood if tray else paint)
        f.b(0,side*(d/2-.125),.642,w-.103,.086,.131,oak)
    f.b(0,0,.705,w,d,.061,wood,True)
    for i in range(5):
        f.b(0,(i-2)*d/5,.754,w,d/5-.006,.043,shade(straw,rng.uniform(.88,1.05)))
    if tray:
        for side in sides:
            f.b(side*w/2,0,.79,.06,d+.048,.191,oak)
            f.b(0,side*d/2,.79,w,.056,.191,oak)
        for i in range(7):
            for j in range(4):
                shell(f,(i-3)*.23,(j-1.5)*.216,.779,.167,rng.choice(shell_colors),rng.uniform(0,tau))
        return
    if chairs:
        for i in range(4):
            a = pi*i/2
            dist = (1.116 if i%2 else .826)+rng.uniform(-.054,.094)
            g = f.sub(-dist*sin(a),dist*cos(a),0,a+rng.uniform(-.18,.18))
            for side in sides:
                g.b(side*.187,-.166,.181,.054,.057,.511,wood)
                g.b(side*.187,.166,.435,.053,.056,1.006,wood)
            g.b(0,0,.449,.466,.439,.067,paint,True)
            for h in (.727,.879):
                g.b(0,.166,h,.437,.063,.103,paint)
    # Recently cleared meal, fresh citrus, or a half-finished fish preparation.
    if f.x > 5940:
        f.b(-.24,0,.801,.81,.364,.053,oak,rot=.16)
        fish(f,-.204,0,.886,.136)
    else:
        f.rod((-.19,0,.776),(-.19,0,.833),.161,ivory,.209,12)
        for i in range(rng.randrange(1,5)):
            f.ball(-.19+.099*cos(2*i),.088*sin(2*i),.884,.068,
                   rng.choice(['e5a533','ca543c','97ab52']),n=5)
    for side in sides:
        x,y = side*rng.uniform(.457,.68),side*rng.uniform(.163,.31)
        f.rod((x,y,.776),(x,y,.943),.066,paint,.081,10)
        f.rod((x,y,.94),(x,y,.945),.067,tar,n=10)
        arc(f,x+.071,y,.866,.048,paint,.013,True,n=8,start=-pi/2,end=pi/2)


def fire(f,rng):
    f.rod((0,0,-.121),(0,0,.068),.849,'615048',.786,12)
    for i in range(12):
        a = i*tau/12
        f.ball(.819*cos(a),.819*sin(a),.09,rng.uniform(.216,.274),
               rng.choice(['aa9780','796b60','9a8874']),1,rng.uniform(.68,.97),6)
    for i in range(6):
        g = f.sub(0,0,0,i*pi/3)
        g.rod((.589,.058,.124),(-.212,.079,.472),.091,wood,.083,7)
        g.rod((.578,.058,.13),(.596,.058,.12),.083,straw,n=7)


def coral(f,k,s,rng):
    # Retain the chart's four silhouettes: stag, boulder, plate and sea fan.
    # Survey angle and scale are already in radians / relative size respectively.
    def pt(x,y,z):
        return (x*s,y*s,z*s)
    if k == 'coral_a':
        color = rng.choice(['fd896c','f99987','d86760'])
        for i in range(5):
            a = i*tau/5
            joint = pt(.418*cos(a),.418*sin(a),rng.uniform(.284,.78))
            f.rod(pt(0,0,-.201),joint,.157*s,color,.112*s,4)
            for side in sides:
                b = a+side*.39
                tip = pt(.756*cos(b),.756*sin(b),joint[2]/s+rng.uniform(.28,.569))
                f.rod(joint,tip,.099*s,shade(color,1.16),.058*s,4)
    elif k == 'coral_b':
        for x,y,r in [(0,0,.864),(.616,.483,.499),(-.641,.149,.385)]:
            f.ball(*pt(x,y,.137),s*r,rng.choice(['dfac58','edad67','ffd675']),.91,
                   rng.uniform(.79,1.19),6)
    elif k == 'coral_c':
        for i in range(3):
            a = 2.4*i
            x,y = .329*cos(a),.329*sin(a)
            h = .387+.227*i
            color = rng.choice(['c38cc8','a38dd1','afabe2'])
            f.rod(pt(x,y,-.162),pt(x,y,h),s*.114,color,s*.189,5)
            f.rod(pt(x,y,h-.15),pt(x,y,h),s*.267,color,s*.633,9)
            f.rod(pt(x,y,h),pt(x,y,h+.044),s*.641,shade(color,1.2),s*.529,9)
    else:
        for i in range(8):
            x = (i-3.5)*.182
            z = rng.uniform(.68,1.291)
            t = rng.uniform(-.207,.207)
            base = pt(x*.59,t,-.217)
            knee = pt(x-.186,t*.66,z*.48)
            tip = pt(x+.187,t*2,z)
            f.rod(base,knee,.146*s,'3d9579',.111*s,3)
            f.rod(knee,tip,.118*s,'7bc8a6',.043*s,3)


def build(f,k,s):
    # Private seed: inserting a prop cannot reshuffle the village's other assets.
    rng = Random(f'{k}:{f.x:.2f}:{f.y:.2f}')
    if k.startswith('coral_'):
        coral(f,k,s,rng)
    elif k == 'bollard':
        bollard(f,s)
    elif k == 'hoist':
        hoist(f)
    elif k == 'ladder':
        ladder(f)
    elif k == 'swimrope':
        # Sea level, independent of the bottom and the height of the deck.
        g = f.sub(0,0,-f.h)
        knots = [(4.19*cos(i*tau/24),3.75*sin(i*tau/24),.087) for i in range(24)]
        line(g,knots+[knots[0]],.034,rope)
        for i,pt in enumerate(knots):
            g.ball(*pt,.219,red if i%2 else ivory,n=7)
    elif k in ('skip_g','skip_b','bin'):
        refuse(f,k)
    elif k == 'swing':
        swing(f,rng)
    elif k == 'hive':
        hive(f,rng)
    elif k == 'well':
        well(f,rng)
    elif k in ('cart','barrow'):
        trolley(f,k == 'cart',s)
    elif k == 'hammock':
        hammock(f)
    elif k == 'shellheap':
        shellheap(f,rng,s)
    elif k == 'rack':
        rack(f,rng,s)
    elif k in ('table','tableset'):
        table(f,rng,k == 'tableset')
    elif k == 'fire':
        fire(f,rng)
    else:
        raise ValueError(k)
