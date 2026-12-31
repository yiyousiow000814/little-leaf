"""Street details for #740 麦丘村 11059 and 11063. Run from the repository root.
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


def kitchen_stack(frame, top, pitch, roof=3.515):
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
    def rectangle(x,y,z,slope=0):
        return [(u,v,z+u*slope) for u,v in ((-x,-y),(x,-y),(x,y),(-x,y))]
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


if __name__=='__main__':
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
