"""Station Street: bakery and repair shop details, authored in fixture space."""
from math import pi, sin, cos
from decor_station import np, shell, METAL

BRICK, COAL, CRUST = 8, 9, 10


def block(center, size, color, kind=BRICK, angle=0.):
    x, y, z = center
    w, h, d = np.array(size)*.5
    radius = min(.008, w*.25, h*.25, d*.25)
    co, si = cos(angle), sin(angle)
    def row(v, inset):
        pts = []
        for i,(sx,sz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for t in np.linspace(i*pi/2,(i+1)*pi/2,4):
                u = sx*(w-radius)+(radius-inset)*cos(t)
                depth = sz*(d-radius)+(radius-inset)*sin(t)
                pts.append((x+co*u-si*v,y+si*u+co*v,z+depth))
        return pts
    shell([row(-h,.85*radius),row(-h+radius,0),row(h-radius,0),row(h,.85*radius)], color, kind)


def bakehouse():
    # Keep the stone plinth. Form a 29 cm deep reveal instead of covering
    # the brickwork with a glowing panel. The top flue stays 1.2 x 1 m.
    mortar = '79504a'
    block((0,1.30,-.19),(1.592,.899,.82),mortar)
    for side in (-1,1):
        block((side*.576,1.30,.383),(.44,.899,.326),mortar)
    block((0,.922,.383),(.713,.144,.326),mortar)
    block((0,1.56,.383),(.713,.38,.326),mortar)
    block((0,1.175,.235),(.72,.37,.029),'311715',COAL)
    block((0,2.175,-.10),(1.19,.851,.99),mortar)
    colors = ['995946','a7664f','95513d','a25c4a','995949','965347']
    # Dress the exposed faces of the structural stone plinth with bonded
    # blocks, with staggered joints on the two visible returns.
    stones=['90847b','9a8f85','887f79','9f9284','918680']
    for j in range(4):
        y=.003+.844*(j+.5)/4
        for w,cx,zz,sign in [(1.6,0,.551,0),(1.13,-.788,-.025,-1),(1.13,.788,-.025,1)]:
            joints=np.linspace(-w/2,w/2,5 if sign==0 else 4)
            if j%2:joints=np.r_[-w/2,(joints[:-1]+joints[1:])*.5,w/2]
            for i,(a,b) in enumerate(zip(joints,joints[1:])):
                x,z=(cx+(a+b)/2,zz) if sign==0 else (cx,zz+(a+b)/2)
                size=(b-a-.004,.207,.024) if sign==0 else (.024,.207,b-a-.004)
                block((x,y,z),size,stones[(i+j*3)%5])
    def course(a,b,y,h,z,count,shift):
        u = np.linspace(a,b,count+1)
        if shift:u=np.r_[a,(u[:-1]+u[1:])*.5,b]
        for i,(start,end) in enumerate(zip(u,u[1:])):
            color=colors[(i*5+round(y*16))%len(colors)]
            block(((start+end)*.5,y,z), (end-start-.005,h-.005,.026),color)
    for i in range(7):
        y=.85+.9*(i+.5)/7
        if 1<=i<=4:
            course(-.80,-.35,y,.9/7,.548,2,i%2)
            course(.35,.80,y,.9/7,.548,2,i%2)
        else:course(-.80,.80,y,.9/7,.548,6,i%2)
    for i in range(7):
        course(-.6,.6,1.75+.85*(i+.5)/7,.85/7,.397,5,i%2)
    # The return faces are visible from the front door and the kneading table.
    for side in (-1,1):
        for w,z,d,y,h in [(.8,-.025,1.15,.85,.9),(.6,-.1,1.,1.75,.85)]:
            for j in range(7):
                n=4+j%2
                for i in range(n):
                    block((side*(w-.011),y+h*(j+.5)/7,z+d*((i+.5)/n-.5)),
                          (.022,h/7-.005,d/n-.005),colors[(i+5*j)%6])
    # Ember bed recedes into the chamber so the sill hides the bottom
    # of the flame when viewed standing at the kneading board.
    block((0,1.001,.357),(.68,.054,.23),'36231e')
    for j,(xx,depth,lift,span) in enumerate([(-.22,.302,.031,.142),(-.017,.301,.042,.245),
            (.20,.293,.026,.17),(.137,.369,.020,.131),(-.14,.369,.017,.186)]):
        block((xx,1.028+lift/2,depth),(span,lift,.064),'39201b',11)
    # Firebrick throat, sill and individual tapered arch stones.
    for sign in [-1,1]:
        block((sign*.365,1.09,.405),(.055,.20,.35),'61382d')
    block((0,1.,.428),(.928,.052,.342),'513735')
    for i in range(17):
        def ring(t,inset):
            a=pi*(i+t)/17
            return [(x*cos(a),1.17+y*sin(a),z) for x,y,z in
                    [(.432-inset,.274-inset,.584),(.336+inset,.175+inset,.584),
                     (.336+inset,.175+inset,.252),(.432-inset,.274-inset,.252)]]
        shell([ring(.012,.005),ring(.09,0),ring(.91,0),ring(.988,.005)],
              ['7d4230','854634','95503b','874233'][i%4],BRICK)


def bread(vertices, slots):
    for slot,count,dye in [(4129,24,'c07637'),(1966,62,'a95526'),(4130,62,'da9347')]:
        for points in vertices[slots==slot].reshape(-1,count,3):
            x,y,z=(points.max(0)+points.min(0))*.5
            # Rest the flat underside on the sloping board. The front row
            # and back row are at different heights on the same shelf.
            long=slot==4129
            rx=.109 if long else .081
            h=.084 if long else .098
            base=.351+round((y-.45)/.36)*.36+(.26-z)*.255
            rings=[]
            for level,r in [(0,.68),(.09,.89),(.28,1),(.5,.96),(.69,.82),(.84,.62),(.96,.36),(1,.09)]:
                ring=[]
                for a in np.arange(32)*pi/16:
                    u,v=cos(a)*r,sin(a)*r
                    # The score opens where the loaf rises.
                    split=abs(sin((u+.33*v)*4.85)) if long else abs(u+.22*v)
                    dip=max(0,1.-split*(2.8 if long else 5.))*max(0,level-.48)
                    ring.append((x*.993+rx*u,base+h*(level-.26*dip)-v*.019,z+.075*v))
                rings.append(ring)
            shell(rings,dye,CRUST)


def fittings(name, parts):
    # Preserve all the original iron rings. Machine the outer profile and
    # rest each one on a slotted shoe instead of balancing it on its edge.
    for slot,p in parts:
        if slot!=3218:continue
        x,y,z=(p.min(0)+p.max(0))*.5
        if name=='rings':floor=.11+.416*round((y-.2)/.416)
        elif name=='ironDesk':floor=.99
        else:floor=.8 if y>.6 else .31
        family=round((x+.65)/.27)%3
        r=[.077,.071,.077][family]
        bore=[.051,.052,.041][family]
        front=[.022,.038,.016][family]
        block((x,floor+.009,z),(.128,.018,.122),'976339',1)
        for sign in (-1,1):
            block((x,floor+.023,z+sign*(front+.007)),(.112,.022,.014),'79513a',1)
        profile=[(-front+.003,r), (front-.005,r), (front,r-.005)]
        if family==2:profile.extend([(front,r-.014),(front+.008,r-.018)])
        profile.extend([(front,bore+.004),(front-.004,bore),(-front+.003,bore),
                        (-front,bore+.005),(-front,r-.003),profile[0]])
        # The axial dimension follows local Z, angular coordinate runs
        # towards -Y. The duplicate last section closes the rolled lip.
        shell([[(x+b*cos(a),floor+.018+r-b*sin(a),z+depth)
                for a in np.arange(36)*pi/18] for depth,b in profile],
              ['605859','49505a','645d54'][family],METAL,cap=False)
