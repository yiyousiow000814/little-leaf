"""Low-cost exterior details shared by the two river cities."""
from math import atan2, ceil, cos, dist, pi, sin, tau
from random import Random

import shapely as sh
from mesh import Frame, shade

MAPLES = ('e8473a','e8473a','f58340','f58340','fbc648')
CITIES = ('枫林城','白鹤城')


def _crown(f,r,color,rng):
    # Leaf fans break the outer silhouette without a separate leaf mesh per twig.
    pts = []
    for i in range(9):
        a = tau*i/9
        d = r*rng.uniform(.84,1.07)
        pts.append((d*cos(a),d*sin(a),rng.uniform(-.139,.162)*r))
    apex = (.048*r,.031*r,.65*r)
    for i,p in enumerate(pts):
        q = pts[i-1]
        f.tri((0,0,-.397*r),p,q,shade(color,rng.uniform(.604,.783)))
        f.tri(apex,q,p,shade(color,rng.uniform(.918,1.093)))
        if i%2:
            continue
        a = (i-.5)*tau/9
        # Fan rooted in the face of this particular branch's crown.
        root = tuple(.428*(u+v)+.144*w for u,v,w in zip(q,p,apex))
        tip = f.sub(*root,a)
        hue = shade(color,rng.uniform(.935,1.153))
        for j in (-1,0,1):
            l = (.358 if j else .485)*r
            tip.tri((0,0,0),(.228*r,.13*r*(j-1),-.014*r),(l,.205*r*j,.081*r),hue)
            tip.tri((0,0,0),(l,.205*r*j,.081*r),(.222*r,.13*r*(j+1),.031*r),shade(hue,.934))


def river_maple(x,y,g,s,water,rng,boughs=None):
    point = sh.Point(x,y)
    # The nearest bank, rather than the centre of a long river or a concave pond.
    edge = water.geometries[water.nearest(point)]
    u,v = sh.shortest_line(point,edge).coords[-1]
    angle = atan2(v-y,u-x)
    t = Frame(x,y,g,angle,'Timber')
    color = rng.choice(MAPLES)
    h = s*rng.uniform(5.93,7.36)
    r = s*rng.uniform(2.41,2.89)
    lean = h*rng.uniform(.114,.196)
    knee = (.24*lean,-.028*h,.261*h)
    node = (.64*lean,.015*h,.503*h)
    t.rod((0,0,-.42),knee,.218*s,'634138',.157*s,7)
    t.rod(knee,node,.164*s,'704638',.104*s,6)
    for j in range(8):
        a = j*2.39996
        reach = (.628+.153*sin(j*3.236)) if j<7 else 0
        target = (lean+r*cos(a)*reach,r*sin(a)*reach,
                  (.541+.043*j+rng.uniform(-.032,.041))*h if j<7 else h-.344*r)
        start = knee if j<3 else node
        bend = tuple(u+(v-u)*.59 for u,v in zip(start,target))
        bend = bend[0],bend[1],bend[2]-.246*s
        t.rod(start,bend,.086*s,'714433',.063*s,5)
        t.rod(bend,target,.064*s,'784936',.027*s,5)
        tint = color
        if j==0 and rng.random()<.18:
            tint = '93bb52'
        elif j in (1,5) and rng.random()<.42:
            tint = 'f58340' if color!='f58340' else 'fbc648'
        radius=r*rng.uniform(.432,.628)
        if boughs is not None:
            # Exact world-space join, including the surveyed lean toward the bank.
            u,v,w=t.at(*target)
            boughs.append([round(q,4) for q in (u,w,v,radius)]+[tint])
        _crown(t.sub(*target,a,'RiverCrown' if boughs is not None else 'Shrubs'),radius,tint,rng)
    return [x,y,g,'redmaple',round(h,2),round(r,2),round(angle,4),color]


def courtyard_pot(f,s,rng):
    body = rng.choice(('91563e','bf7553','705d50','6a8983','66789a'))
    h,r = .392*s,.26*s
    f.rod((0,0,-.062),(0,0,h),r*.687,body,r,7)
    f.rod((0,0,h-.072),(0,0,h+.019),r*1.057,shade(body,1.134),n=7)
    leaf = f.sub(0,0,h,key='Shrubs')
    hue = rng.choice(('619854','799553','4a8756','81a655'))
    for j in range(7):
        a = j*2.4
        x,y = 1.24*r*cos(a),1.24*r*sin(a)
        z = rng.uniform(.87,1.69)*h
        end = (x,y,z)
        leaf.tri((0,0,0),(.51*x-.421*y,.51*y+.421*x,z*.8),end,hue)
        leaf.tri((0,0,0),end,(.51*x+.41*y,.51*y-.41*x,z*.66),shade(hue,.82))
    if rng.random()<.58:
        color = rng.choice(('fae8c3','eba049','e78a79'))
        for j in range(4):
            a = j*pi*.5
            x,y = .562*r*cos(a),.562*r*sin(a)
            leaf.tri((0,0,.657*h),(x-.413*y,y+.413*x,1.37*h),
                     (x+.415*y,y-.415*x,1.34*h),color)

def raked(poly,z,material='Stone'):
    from reg_yards import _field_rows
    f = Frame(key=material)
    count = 0
    # Narrow parallel warm ridges on a continuous light sand bed. Only the bevel
    # receives a second colour. Subdivide long contours so they follow the grade.
    dense = poly.area>5400
    spacing = .576 if dense else .674
    for track,length in _field_rows(poly,spacing):
        n = max(1,ceil(length/3.922))
        prev = None
        for i in range(n+1):
            x = length*i/n
            def at(y,h):
                u,v,_ = track.at(x,y)
                return u,v,z(u,v)+h
            row = [at(-spacing*.5,.054),at(-spacing*.427,.064),at(spacing*.5,.054)]
            if prev:
                f.q(prev[0],row[0],row[1],prev[1],'dbcdb5')
                f.q(prev[1],row[1],row[2],prev[2],'dbc8ad' if material=='SandRoad' else 'f4ebda' if dense else 'eee6d3')
            prev = row
        count += 1
    return count


def trellises(poly,k,z,rng):
    from reg_yards import _field_rows
    # The large farm strips sit beyond the housing belt. A folded silhouette
    # retains the row rhythm, with individual blades saved for household beds.
    rice = k.startswith('paddy')
    flooded = k=='paddyw'
    height = {'paddy':.63,'paddyw':.197,'paddyg':.423,'wheat':.841}.get(k,.39)
    palette = {'paddy':('d7b552','ccaf4a','d6b54b'),'paddyw':('8bb660','94b350'),
               'paddyg':('7dad4e','86ad4d'),'wheat':('d9b259','e2b762')}.get(k,('87a353','67874b','7d9448','618648'))
    step = 1.47 if rice else 1.772
    n = 0
    interior = poly.buffer(-.51)
    if interior.is_empty:
        return 0
    for line,length in _field_rows(interior,step):
        c = shade(rng.choice(palette),rng.uniform(.95,1.068))
        prev = None
        pieces = max(1,ceil(length/6.123))
        half = .278 if flooded else .587
        for i in range(pieces+1):
            x = i*length/pieces
            def pt(y,h):
                u,v,_ = line.at(x,y)
                return (x,y,z(u,v)+h)
            h = height*rng.uniform(.884,1.092)
            row = [pt(-half,-.094),pt(-.112,h),pt(half,-.078)]
            if prev:
                line.q(prev[0],row[0],row[1],prev[1],shade(c,.877))
                line.q(prev[1],row[1],row[2],prev[2],c)
                line.tri(prev[1],row[1],pt(-half*.31,h+.112),shade(c,1.134))
                n += 1
            prev = row
    return n


def rear_shop(f,k,s,z,rng):
    # Small bolt ends, a dye tub or the slatted box of a shop work yard.
    x = -.275*s if k=='sr_courtr' else .275*s
    oak = rng.choice(('9d6b48','815b42','a68162'))
    if rng.random()<.39:
        f.rod((x,0,-.047),(x,0,.593*s),.29*s,oak,.354*s,8)
        f.rod((x,0,.555*s),(x,0,.614*s),.366*s,'56423a',n=8)
        f.rod((x,0,.609*s),(x,0,.618*s),.311*s,'474e6f',n=8)
        f.rod((x,0,.582*s),(x-.282,.212,1.196*s),.026*s,'725038',n=5)
    else:
        f.b(x,0,.217*s,.799*s,.646*s,.498*s,oak)
        for y in (-.264,.264):
            f.b(x,y*s,.433*s,.834*s,.044*s,.077*s,shade(oak,1.273))
        for i in range(3):
            c = rng.choice(('3f6fa8','e2603f','f0a23c','5d8f63','e3dacf'))
            f.b(x+.028*i,0,(.504+i*.082)*s,.648*s,.421*s,.079*s,c,rot=.083*i)
    if rng.random()<.48:
        base = z(*f.at(-1.576*x,0)[:2])-f.h
        f.rod((-1.576*x,0,base-.046),(-1.576*x,0,base+.292*s),.198*s,'aa7c4f',.241*s,6)


def hedge_plant(f,s,rng):
    # Joined rounded crowns with a shared dark underside.
    c = rng.choice(('64854e','749447','548266','84a153'))
    for j in range(3):
        g = f.sub((j-1)*.972*s,.267*s*sin(j*3.861),.339*s)
        ring = [(.857*s*cos(i*tau/6),.936*s*sin(i*tau/6),rng.uniform(.021,.147)*s) for i in range(6)]
        for i in range(6):
            g.tri((0,0,-.619*s),ring[i],ring[i-1],shade(c,.781))
            g.tri((.117*s,0,(.81 if j==1 else .68)*s),ring[i-1],ring[i],shade(c,1.11 if j==1 else 1.))


def moat_grasses(plots,topo,avoid):
    from coast_yards import _grass
    rng = Random(340083)
    rings = sh.union_all([g for p,g in plots if p['kind']=='moat'])
    bank = rings.buffer(5.8).difference(rings.buffer(1.85)).difference(topo.wet)
    sh.prepare(bank)
    count = 0
    # Follow both faces of the two rings. Leave gaps along the bank between
    # patches, with all blades in one cluster blown in the same direction.
    for edge in sh.get_parts(rings.boundary):
        for i in range(ceil(edge.length/1.24)):
            d = i*1.24
            if sin(.127*d)+cos(.191*d)<-.48:
                continue
            u,v = edge.interpolate(d).coords[0]
            x,y = u+rng.uniform(-5.,5.),v+rng.uniform(-5.,5.)
            if not sh.contains_xy(bank,x,y):
                continue
            color = rng.choice(('869f47','93ad54','669047','729452','b6b758'))
            a = .36+.23*sin(.125*x+.09*y)
            for j in range(rng.randint(2,4)):
                X,Y = x+.31*j*cos(2.4*j),y+.31*j*sin(2.4*j)
                if not sh.contains_xy(bank,X,Y) or len(avoid.query(sh.Point(X,Y),predicate='dwithin',distance=.46)):
                    continue
                g = Frame(X,Y,topo.z(X,Y),a,'Vegetation')
                _grass(g,rng.uniform(.177,.391),rng.uniform(.143,.26),shade(color,rng.uniform(.92,1.08)),rng)
                count += 1
    return count
