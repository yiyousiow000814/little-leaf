"""Street details for #740 麦丘村 11059, 11063, 11067, 11084 and 13607. Run from the repository root.
The local origin is the facade centre at the surveyed first floor, +y outwards.
"""
from math import cos, sin, pi
from pathlib import Path
from random import Random
import sys

sys.path[:0] = ['tools/wheat', 'tools/shell']
import mesh
from shops import produce_cart, ring, disk, OAK, WOOD, GREEN, CREAM, BRICK


def courses(frame, left, right, bottom, top, seed):
    """Small fieldstones above the foundation. No projecting pieces across the doorway."""
    rng = Random(seed)
    rows = max(1, round((top-bottom)/.235))
    for j in range(rows):
        y = bottom+(top-bottom)*j/rows
        end = bottom+(top-bottom)*(j+1)/rows
        x = left
        while x < right-.001:
            remaining = right-x
            span = remaining if remaining <= .4 else rng.uniform(max(.2, min(.27, remaining-.3)), min(.4, remaining-.2))
            height = end-y + (rng.uniform(-.042,.042) if j==rows-1 else 0)
            shade = mesh.shade('cbbd9c',rng.uniform(.94,1.06))
            frame.b(x+span/2,.012+rng.uniform(.0,.006),y+height/2,span-.011,.088,height-.011,shade)
            x += span


def frontage(f, width, lift, door, top, cafe):
    for side,(lo,hi) in enumerate(((-width,door-.61),(door+.61,width))):
        # The grocery has a sunk entry with the stairs inside. Its lower
        # retaining wall continues the same stonework down to street level.
        if cafe and not side:
            courses(f,lo,-3.735,-lift-.16,top,31)
            courses(f,-3.735,.705,-lift-.16,.44,32)
            courses(f,-1.557,-1.473,.44,top,36)
            courses(f,.705,hi,-lift-.16,top,33)
        else:
            courses(f,lo,hi,-lift-.16,top,17+side)
    # Return the cream render over the internal staircase without covering
    # the moving leaf. The top of the opening is at 2.21 m above the apron.
    lintel=2.21-lift
    f.b(door,.066,(lintel+2.28)/2,1.326,.022,2.28-lintel,'f1e6cc')
    paint='8a6a4a' if cafe else '5f8f78'
    f.b(door,.076,lintel-.04,1.276,.072,.106,paint)
    for side in (-1,1):
        f.b(door+side*.566,.076,1.064-lift,.083,.073,2.14,paint)


def returns(f, cafe):
    """Return the shop masonry around the original side walls and the rear
    opening. Keep the cafe's projecting wing instead of crossing its room."""
    half, depth, rear, lift, crown = ((4.3,9.1,-1.35,.34,.8) if cafe
                                     else (5.6,9.5,4.5,1.36,.7))
    base = -lift-.16
    left = f.sub(-half,-depth,0,pi/2)
    right = f.sub(half,0,0,-pi/2)
    back = f.sub(0,-depth,0,pi)
    courses(left,-.033,depth+.033,base,crown,41)
    courses(back,-half,-rear-.506,base,crown,42)
    courses(back,-rear+.506,half,base,crown,43)
    if not cafe:
        courses(right,-.033,depth+.033,base,crown,44)
        return
    # Returns of the bedroom annex. Keep the short back corner visible.
    courses(right,-.033,2.66,base,crown,45)
    courses(right,8.16,depth+.033,base,crown,46)
    courses(f.sub(4.3,-2.66),0,3.4,base,crown,47)
    courses(f.sub(7.7,-2.66,0,-pi/2),-.034,5.534,base,crown,48)
    courses(f.sub(7.7,-8.16,0,pi),0,3.4,base,crown,49)


def kitchen_stack(frame, top, pitch, roof=3.515, cross_pitch=0):
    """Local square-cut fieldstone chimney with a single hollow clay pot."""
    # Recessed mortar, overhanging cap and alternating corner bonds.
    bottom, end = 3.15, top-.11
    frame.b(0,0,(bottom+end)/2,.772,.592,end-bottom,'aa9d83')
    n = round((end-bottom)/.225)
    dy = (end-bottom)/n
    rng = Random(11063)
    for j in range(n):
        height = bottom+(j+.5)*dy
        for side in (-1,1):
            shift = side*(.071 if j%2 else -.071)
            for face, span in [(frame.sub(0,side*(.28 if j%2 else .274)),.8 if j%2 else .674),
                               (frame.sub(side*(.364 if j%2 else .37),0,0,pi/2),.494 if j%2 else .62)]:
                for left,right in [(-span/2,shift),(shift,span/2)]:
                    face.b((left+right)/2,0,height,right-left-.01,.06,dy-.01,
                           mesh.shade('c4b591',rng.uniform(.94,1.06)))
    # Fold the flashing to the 7:10 pitch, including the uphill side.
    def rectangle(x,y,z,slope=None):
        du,dv = (0,0) if slope is None else (slope,cross_pitch)
        return [(u,v,z+u*du+v*dv) for u,v in ((-x,-y),(x,-y),(x,y),(-x,y))]
    def join(a,b,colour):
        for i in range(4):
            frame.q(a[i-1],a[i],b[i],b[i-1],colour)
    outer = rectangle(.509,.415,roof+.012,pitch)
    heel = rectangle(.421,.329,roof+.025,pitch)
    join(rectangle(.509,.415,roof-.015,pitch),outer,'655649')
    join(outer,heel,'887364')
    join(heel,rectangle(.415,.325,roof+.156,pitch),'756555')
    join(rectangle(.415,.325,roof+.156,pitch),rectangle(.38,.29,roof+.166,pitch),'907e70')
    # Chamfered drip edge and a sloping stone coping running down from
    # the pot. Leave the bore open through the centre of the top face.
    rim = rectangle(.449,.359,top-.044)
    frame.b(0,0,top-.091,.898,.718,.094,'b3a484')
    join(rim,rectangle(.43,.34,top-.026),'d2c196')
    join(rectangle(.43,.34,top-.026),rectangle(.166,.166,top),'c3b18c')
    join(rectangle(.166,.166,top),rectangle(.098,.098,top),'c3b18c')
    # Turn the rim into the flue instead of capping it with a red polygon.
    profile = [(.154,0),(.154,.043),(.136,.058),(.119,.34),
               (.133,.355),(.133,.388),(.121,.4),(.09,.4),(.085,.382),(.091,.012)]
    for i in range(20):
        def point(section, step):
            r,z = section
            a = 2*pi*step/20
            return r*cos(a), r*sin(a), top+z
        for j,(lo,hi) in enumerate(zip(profile,profile[1:])):
            tone = '623c31' if j>=7 else ('bc7753' if j>=4 else 'a15a3e')
            frame.q(point(lo,i),point(lo,i+1),point(hi,i+1),point(hi,i),tone)
    disk(frame,0,0,top+.005,.095,.012,'402e28',20)


def service(f, round_top):
    if round_top:
        disk(f,0,0,.687,.416,.07,OAK,40)
        ring(f,0,0,.714,.415,.018,GREEN,40,False)
        disk(f,0,0,.092,.064,.596,WOOD)
        for j in range(3):
            angle=j*pi*2/3
            f.rod((0,0,.28),(.323*cos(angle),.323*sin(angle),-.032),.043,WOOD,n=10)
    else:
        for j in range(6):
            f.b(0,(j-2.5)*.119,.722,1.03,.116,.072,mesh.shade(OAK,.95+.04*(j%3)),True)
        for a in (-.402,.402):
            for b in (-.261,.261):
                f.b(a,b,.32,.069,.069,.734,WOOD)
            f.b(a,0,.612,.073,.543,.103,WOOD)
        f.b(0,0,.305,.805,.063,.067,WOOD)
    for direction in (-1,1):
        stool=f.sub(direction*.765,.045*direction,0)
        disk(stool,0,0,.388,.195,.052,OAK,24)
        for j in range(3):
            angle=j*pi*2/3
            stool.rod((.104*cos(angle),.104*sin(angle),.401),(.155*cos(angle),.155*sin(angle),-.074),.026,WOOD,n=8)
        x=direction*.23
        disk(f,x,0,.758,.12,.021,CREAM)
        f.rod((x,0,.779),(x,0,.88),.055,CREAM,.117,24)
        disk(f,x,0,.88,.109,.006,BRICK)
        ring(f,x,0,.882,.116,.007,GREEN,24,False)
        f.rod((x-.04,0,.887),(x+.077,.126,.956),.009,WOOD)


def write(name):
    with (Path('game/terrain/places')/(name+'.bin')).open('wb') as stream:
        mesh.write_geometry(stream,{})
    mesh.groups.clear()
    mesh.collision.clear()


def garlic_home():
    """11067. The hip over the kitchen slopes along +u, unlike shop roofs."""
    home = mesh.Frame(7458.61,8463.35,71.30,.6875939858831012)
    back = home.sub(0,-11,0,pi)
    for facade,centre,half,seed in [(home,-.04,.64,70),(back,4.35,.54,72)]:
        courses(facade,-5.45,centre-half,-.28,.95,seed)
        courses(facade,centre+half,5.45,-.28,.95,seed+1)
    for wall,seed in [(home.sub(-5.45,-11,0,pi/2),74),(home.sub(5.45,0,0,-pi/2),75)]:
        courses(wall,-.035,11.035,-.28,.95,seed)
    # Close the light slot above the moving leaves on the exterior rebate.
    home.b(-.04,-.340,2.080,1.073,.047,.115,'6a4a37',solid=True)
    back.b(4.35,-.341,2.035,.894,.047,.115,'6a4a37')
    slope = 3.81/5.87
    kitchen_stack(home.sub(-5.,-1.25),7.36,slope,3.2+.87*slope)
    write('allium11067')



def swallow_windows(home):
    """The wash trough looks out into the yard. A worn stay props the front fanlight."""
    wing = home.sub(-3.55,.02)
    # Two skins of the original 40 cm thick wall meet the four reveals.
    for u,w,z,h in [(-.79,.72,1.6,3.2),(.79,.72,1.6,3.2),(0,.86,.5,1.),(0,.86,2.66,1.08)]:
        wing.b(u,-.2,z,w,.4,h,'f1e6cc')
    for side in [-1,1]:
        wing.b(.447*side,-.059,1.56,.078,.222,1.21,'f8f2e4')
        wing.b(.435*side,-.38,1.56,.06,.082,1.21,'f8f2e4')
    for y in [-.37,.0]:
        wing.b(0,y,2.14,1.,.105,.084,'f8f2e4')
    wing.b(0,-.146,.985,1.052,.562,.088,'f8f2e4')
    wing.b(0,-.07,1.57,.049,.056,1.1,'f8f2e4')
    wing.b(0,-.074,1.81,.85,.063,.045,'f8f2e4')
    win = home.sub(1.2,0)
    win.b(0,-.08,1.34,.044,.06,.78,'f8f2e4')
    win.b(0,-.074,1.705,.912,.086,.054,'f8f2e4')
    for side in [-1,1]:
        sash=win.sub(side*.707,.043)
        for x in [-.17,.17]:
            sash.b(x,0,1.52,.047,.051,1.15,'608770')
        for z in [.984,1.53,2.06]:
            sash.b(0,0,z,.3,.052,.066,'668e76')
        for j in range(12):
            sash.b(0,-.008,1.036+j*.086,.30,.037,.074,mesh.shade('6b9680',1-.038*(j%2)))
        for z in [1.12,1.92]:
            sash.b(-side*.233,.025,z,.104,.021,.028,'635447')
    # Upper sash swings out. Wooden rails and the tilted glass share the hinge line.
    for x in [-.427,0.,.427]:
        win.rod((x,-.067,2.08),(x,.197,1.843),.026,'efe9d9',n=8)
    for y,z in [(-.067,2.08),(.197,1.843)]:
        win.b(0,y,z,.887,.043,.044,'f8f2e4')
    win.rod((-.32,-.13,1.721),(-.32,.205,1.826),.021,'99613c',.015,6)
    win.b(-.32,.18,1.818,.053,.059,.029,'c69867')
    win.b(-.32,-.11,1.728,.065,.081,.025,'aa8151')
    for x,y,z,w,h,dy in [(-3.55,-.09,1.02,.85,1.1,0),(1.2,-.105,.95,.9,.76,0),
                          (1.2,.197,1.843,.864,.237,-.264)]:
        home.sub(0,0,key='glass').q((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+dy,z+h),(x-w/2,y+dy,z+h),'adc7ce')


def nest(f):
    # Mud half cup bonded to the gable. Irregular rolled lip, dark hollow and straw.
    rng=Random(13607)
    def curve(i,r,z):
        t=i*pi/14
        return (r*cos(t),.85*r*sin(t)-.007,z)
    for i in range(14):
        for r,z,R,Z,paint in [(.046,-.16,.152,-.096,'805539'),(.152,-.096,.181,0,'976941'),
                               (.181,0,.147,.008,'ad835b'),(.147,.008,.128,-.056,'583922'),
                               (.128,-.056,.001,-.078,'39251b')]:
            f.q(curve(i,r,z),curve(i+1,r,z),curve(i+1,R,Z),curve(i,R,Z),paint)
        for j in range(3):
            x,y,z=curve(i,.177-j*.013,rng.uniform(-.012,.01)-j*.043)
            f.ball(x,y,z,.026,mesh.shade('97714e',rng.uniform(.8,1.15)),rz=.65,n=5)
        if i%2:
            f.rod(curve(i,.156,.007),curve(i+.93,.21,rng.uniform(-.05,.018)),.004,'d0ad6d',.002)
    f.ball(0,.012,-.113,.089,'805539',ry=.53,rz=.73,n=12)



def climber(f):
    """Two old stems, tied to the return instead of growing through the doorway."""
    rng = Random(735)
    for h in [.36,1.16,1.98]:
        f.rod((-2.12,-.016,h),(-2.12,.117,h),.012,'735d46')
    def shoot(path):
        for (ax,az),(bx,bz) in zip(path,path[1:]):
            f.rod((ax,.112,az),(bx,.112,bz),.014,'736141',.011)
            for side in [-1,1]:
                t=rng.uniform(.18,.88)
                x=ax+t*(bx-ax)
                z=az+t*(bz-az)
                u=x+side*(bz-az)*.47
                h=z-side*(bx-ax)*.39
                depth=rng.uniform(.14,.245)
                f.rod((x,.11,z),(u,depth,h),.006,'67763e',.004,5)
                # Rounded shoulders taper to a bent tip, with a raised midrib.
                leaf=f.sub(u,depth,h,rng.uniform(-.7,.7))
                span=rng.uniform(.059,.101)
                end=rng.uniform(-.14,-.07)
                tip=(side*.037,.071,end)
                centre=(0,.048,-.036)
                points=[(0,0,0),(-span*.7,.002,.021),(-span,.015,-.018),
                        (-span*.76,.028,-.058),tip,(span*.71,.031,-.057),
                        (span,.016,-.018),(span*.63,.005,.022)]
                tone=mesh.shade('71984b',rng.uniform(.76,1.18))
                for j in range(8):
                    leaf.tri(centre,points[j],points[j-1],mesh.shade(tone,.91 if j<4 else 1))
    shoot([(-2.13,-.046),(-2.09,.22),(-2.15,.41),(-2.09,.62),(-2.13,.87),
           (-2.08,1.05),(-2.12,1.26),(-2.06,1.51),(-2.11,1.72),(-2.08,1.88),
           (-2.12,2.02),(-2.03,2.19),(-1.86,2.29),(-1.66,2.31),(-1.48,2.29),
           (-1.29,2.36),(-1.13,2.32)])
    shoot([(-2.13,.87),(-1.99,.98),(-1.93,1.13),(-1.94,1.29),(-1.88,1.37)])
    shoot([(-2.12,2.02),(-2.22,2.15),(-2.24,2.32)])
    shoot([(-2.06,1.51),(-2.24,1.57),(-2.29,1.73)])


def swallow_home():
    home=mesh.Frame(7643.64,8330.76,69.4,-.24822847585604638)
    back=home.sub(0,-12.5,0,pi)
    walls=[(home,-2.4,-1.795),(home,-.525,2.4),(back,-2.4,-1.83),(back,-.77,2.4),
           (home.sub(2.4,0,0,-pi/2),-.029,12.536),(home.sub(-2.4,-12.5,0,pi/2),-.03,6.62),
           (home.sub(-4.7,-5.88,0,pi/2),-.03,5.94),(home.sub(-4.7,.02),0,2.3),
           (home.sub(-2.4,-5.88,0,pi),0,2.3)]
    for i,(face,l,r) in enumerate(walls):
        courses(face,l,r,-.2,.7,13607+i)
    back.b(-1.30,-.341,2.043,.894,.047,.112,'694833',solid=True)
    kitchen_stack(home.sub(-.95,-12.05),5.23,.7,4.88-.95*.7)
    swallow_windows(home)
    nest(home.sub(1.2,.0,3.737))
    climber(home)
    # Folded newsprint below the beam, between the sink and the bench.
    page=home.sub(1.13,-1.75,.016,-.08)
    page.b(0,0,0,.47,.331,.005,'dbceaf')
    page.b(0,.12,.005,.42,.036,.002,'816b51')
    page.b(-.145,.043,.005,.104,.087,.002,'998863')
    for i in range(3):
        for j in range(7 if i else 4):
            page.b(-.14+.14*i,-.13+.032*j,.005,.112,.01,.002,'a2947b')
    write('swallow13607')


def onion_home():
    """11084 has its own parallel ridge and a raised front landing."""
    home=mesh.Frame(7302.87,8640.87,64.57,-2.697981725826767)
    back=home.sub(0,-8.7,0,pi)
    for side,mid,width,seed in [(home,-.04,.745,81),(back,5.1,.54,83)]:
        courses(side,-6.2,mid-width,-1.18,.70,seed)
        courses(side,mid+width,6.2,-1.18,.70,seed+1)
    for side,seed in [(home.sub(-6.2,-8.7,0,pi/2),85),(home.sub(6.2,0,0,-pi/2),86)]:
        courses(side,-.03,8.73,-1.18,.70,seed)
    home.b(-.04,-.34,2.08,1.073,.047,.115,'694833',solid=True)
    back.b(5.1,-.341,2.043,.894,.047,.112,'694833')
    kitchen_stack(home.sub(-4.35,-8.25),6.59,0,6.24-3.9*.7,.7)
    # The family dries braided onions on the old rail beneath the eave.
    drying=home.sub(-2.,.14,2.34)
    drying.b(0,0,0,1.35,.065,.074,'895735')
    for i in range(7):
        x=i*.2-.6
        drying.rod((x,-.15,.0),(x,.09,.0),.012,'595453' if i<6 else 'aca490')
        if i in (1,4,6):continue
        drying.rod((x,.07,.018),(x,.07,-.62),.012,'ab8c4c')
        for j in range(7):
            side=1 if j%2 else -1
            h=-.12-.082*j
            drying.rod((x,.07,h+.079),(x+.03*side,.112,h),.009,'cfb573')
            drying.ball(x+.03*side,.112,h,.05,('dba95b','b36843','ead2a2','bd8566')[i%4],rz=1.1,n=8)
    write('onion11084')


if __name__=='__main__':
    onion_home()
    swallow_home()
    garlic_home()
    grocery=mesh.Frame(7405.74,8596.4,71.7,2.57306108)
    frontage(grocery,5.6,1.36,1.06,.7,False)
    returns(grocery,False)
    kitchen_stack(grocery.sub(5.15,-6.84),7.47,-.7)
    # Preserve the recessed sash and divide its two lights into four.
    for u in (-3.325,-1.875):
        grocery.b(u,-.094,1.575,.052,.034,1.25,'f8f2e4')
    # The upper half of the grocery door is parked against the blank
    # right-hand wall, clear of the opening and the moving lower leaf.
    for i in range(6):
        grocery.b(1.67+(i+.5)*.168,.132,.258,.165,.052,.924,
                  mesh.shade('5f8f78',1-.018*(i%3)))
    for h in (-.086,.602):
        grocery.b(2.174,.166,h,1.008,.035,.091,'557e69')
        grocery.rod((1.636,.143,h-.074),(1.636,.143,h+.074),.023,'70533a',n=12)
        grocery.b(1.753,.188,h,.232,.018,.037,'70533a')
    # Original wheels extend .095 m below the axle frame, laid to 2% crossfall.
    wagon=grocery.sub(-3.96,1.22,-1.36+.153+.095)
    start=len(mesh.groups[wagon.key])
    produce_cart(wagon)
    rows=mesh.groups[wagon.key]
    for i in range(start,len(rows)):
        rows[i]=(*[(x,y,z-.019*((x-wagon.x)*wagon.c+(y-wagon.y)*wagon.s))
                   for x,y,z in rows[i][:3]],rows[i][3])
    write('produce11059')
    cafe=mesh.Frame(7359.19,8639.49,67.6,2.29498871)
    frontage(cafe,4.3,.34,1.71,.8,True)
    returns(cafe,True)
    kitchen_stack(cafe.sub(-3.85,-6.18),6.56,.7)
    service(cafe.sub(-2.96,.88,-.037),False)
    service(cafe.sub(-.64,.89,-.117),True)
    write('tables11063')
