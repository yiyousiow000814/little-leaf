"""Map-anchored regional groves, landmarks and orchard rows for districts 12–32."""
import csv
import json
from collections import Counter
from math import atan2, ceil, cos, dist, floor, pi, sin, tau
from pathlib import Path
from random import Random

import shapely as sh

from coast_grove import pot
from oasis_grove import _pot as desert_pot, desert_acacia
from mesh import Frame, shade


KINDS = set("palm pine pottedtree bamboo_t orange_t round banana raintree redmaple olive acacia "
            "birch ginkgo sakura cloudtree jpine tree maple bamboo".split())
WILD = {'椰子树':'palm', '阔叶树':'round', '橙黄秋叶树':'orange_t', '白桦':'birch',
        '针叶树':'pine', '疏林的树（黄绿）':'lime', '精灵森林的大树':'ancient', '伞形树（绿）':'acacia'}
WILD.update({'红枫树':'redmaple','橙红枫树':'orange_t','银杏（黄）':'ginkgo','樱花树':'sakura','竹丛':'bamboo_t'})
STREET = {'樱花':('sakura','sakura'), '枫树，红、橙、黄都有，往水面歪一点':('redmaple','river_maple'), '面包树':('round','breadfruit'), '芒果树':('round','mango'), '椰子树':('palm','palm'),
          '阔叶树':('round','canopy'), '矮而平的树，叶子疏':('acacia','acacia')}
SIZES = {'palm':(9.4,3.14), 'mango':(7.9,4.04), 'breadfruit':(8.16,4.04),
         'round':(7.65,3.04), 'orange_t':(6.94,2.91), 'bamboo_t':(5.37,1.44),
         'pine':(8.28,3.04), 'olive':(5.54,2.72), 'acacia':(4.3,2.94), 'banana':(3.52,1.6),
         'redmaple':(5.92,2.51), 'birch':(8.75,2.49), 'sakura':(6.08,2.86),
         'ginkgo':(8.76,3.37), 'cloudtree':(5.24,2.58), 'jpine':(5.24,2.53),
         'tree':(6.98,2.97), 'lime':(9.23,3.42), 'ancient':(20.6,6.45),
         'canopy':(11.4,4.31), 'fir':(14.3,3.14)}


def _load(folder, name):
    return json.loads((folder/name).read_bytes())


def _seed(x,y):
    return Random(round(x*100)*1000003+round(y*100))


def _species(place,k,x,y,s,rng,wild=False):
    """Apply each district's planting notes without changing the root location."""
    if place in ('枫林城','白鹤城','樱花小镇','灯河港','鹿鸣原','千层湾','雪笠村','雾泉乡'):
        k={'maple':'redmaple','bamboo':'bamboo_t','jpine':'windpine'}.get(k,k)
    h,r=SIZES[k] if k!='windpine' else SIZES['jpine']
    if wild:
        h=(1.8+(h-1.8)*s/r)*rng.uniform(.83,1.17)
        r=s
    else:
        h,r=s*h*rng.uniform(.92,1.09),s*r*rng.uniform(.93,1.08)
    if k=='acacia' and place in ('盐湾','风沙驿'):
        # Garden symbols give the crown scale, not a sapling's height.
        h=desert_acacia(r,x,y)
    if place=='红岩村':
        if k=='palm':
            k='acacia'
            h,r=4.3*s,2.72*s
        h=min(h,4.75)
    elif place=='森林小镇':
        # The forest design calls for three sky-reaching evergreens to one
        # broad crown. Keep every authored street assignment and forest radius.
        if wild and k in ('round','lime') and rng.random()<.789:
            k='fir'
        if k in ('fir','pine'):
            k='fir'
            h=rng.uniform(15.,20.) if wild or s>1.02 else 14.1*s
        elif k in ('canopy','round','lime'):
            k='lime' if k=='lime' else 'canopy'
            h=rng.uniform(10.9,15.4) if wild else min(18.,11.36*s)
        if (x,y)==(3135.7,7570.4):
            k,h,r='canopy',17.7,8.16
    elif place=='云端城市':
        k='windpine' if k=='pine' else 'cloudtree' if k=='cloudtree' else 'windleaf'
        h=min(6.91,1.65*r+.89)
    elif place=='雪山村庄':
        k='snowfir' if k=='pine' else 'snowbirch'
        h=min(16.5,3.15*r+1.78)
    elif place=='苔径口':
        if k in ('tree','round','lime','ancient'):
            h=4.0*r+3.36 if k=='ancient' else (3.09*r+2.6 if wild else max(6.3,4.1*r))
            k='lime' if k=='lime' else 'ancient'
        elif k in ('jpine','pine'):
            k='fir' if k=='pine' else 'pine'
            h=r*4.8 if k=='fir' else h
    elif place=='盐湾' and k=='palm':
        k='date'
    elif place=='青榄村' and k in ('palm','round') and not wild:
        k,h,r='olive',5.76*s,2.68*s
    elif place in ('盐田村','半山驿','风沙驿') and k=='round':
        k='lime'
    elif place=='风草村' and not wild and k in ('palm','round'):
        k,h,r='windleaf',min(4.36,5.37*s),s*2.01
    elif place in ('长滩村','海门村','南灯村') and k=='palm':
        k,h,r='windpine',5.71*s,2.53*s
    return k,round(h,2),round(r,2)


def _stump(f):
    """The 3.5 m seat at Ring Square. Splintered bark, tree rings and radial checks."""
    rng=Random(3450)
    n=39
    rim=[rng.uniform(.964,1.) for i in range(n)]
    def p(i,r,z):
        a=tau*i/n
        reach=r*rim[i%n]
        return cos(a)*reach,sin(a)*reach,z
    for i in range(n):
        f.q(p(i,1.75,-.37),p(i+1,1.75,-.37),p(i+1,1.67,.75),p(i,1.67,.75),
            shade('765238',rng.uniform(.72,1.31)),True)
        f.tri(p(i,1.67,.75),p(i+1,1.67,.75),(0,0,.75),'b68458',True)
        for j in range(13):
            r=.132+j*.123
            shade_ring='79503b' if j==12 else 'a5774f'
            w=.093 if j==12 else .017
            f.q(p(i,r-w,.756),p(i,r,.756),p(i+1,r,.756),p(i+1,r-w,.756),shade_ring)
        if i in (5,17,26,29):
            f.tri(p(i,1.62,.759),p(i+1,1.62,.759),p(i+1,rng.uniform(.71,1.27),.759),'5e4232')


def _shade(f, rng, radius, tone):
    """An irregular umbrella of small leaf sprays above an open branching frame."""
    leaf=f.sub(0,0,key='Shrubs')
    cap=radius*.39
    edge=[]
    for n in range(16):
        a=n*tau/16
        r=radius*rng.uniform(.71,1.08)
        edge.append((cos(a)*r,.83*sin(a)*r,rng.uniform(-.12,.22)*cap))
    for i,p in enumerate(edge):
        q=edge[i-1]
        leaf.tri(p,q,(0,0,-cap*.41),shade(tone,rng.uniform(.59,.76)))
        leaf.tri(p,q,(0,0,cap),shade(tone,rng.uniform(.96,1.12)))
    for _ in range(43):
        direction=rng.random()*tau
        u=rng.uniform(.24,.995)
        # Root each spray on a particular sloping crown facet so there
        # are no free-floating sprigs around the outer edge of the canopy.
        sector=direction*16/tau
        a,b=edge[int(sector)],edge[(int(sector)+1)%16]
        t=sector%1.
        x,y,z=(u*(i+(j-i)*t) for i,j in zip(a,b))
        upper=rng.random()>.38
        z+=(1.-u)*cap*(.987 if upper else -.389)
        spray=leaf.sub(x,y,z,direction)
        color=shade(tone,rng.uniform(.69,1.21))
        for j in range(5):
            g=spray.sub(0,0,0,(j-2)*.71)
            l=rng.uniform(.24,.54)
            bend=rng.uniform(-.16,.28) if upper else rng.uniform(-.29,.13)
            g.tri((0,0,0),(l*.57,-l*.38,bend+.08),(l,0,bend),color)
            g.tri((0,0,0),(l,0,bend),(l*.56,l*.39,bend+.07),shade(color,1.14))


def _pendant(f, top, floor, lamps, i):
    h=floor-f.h+2.91+.17*cos(2.69*i)
    f.rod((0,0,h), (0,0,top),.011,'584632',n=5)
    f.rod((0,0,h+.073),(0,0,h+.146),.061,'5f4534',.041)
    f.rod((0,0,h-.143),(0,0,h+.075),.239,'aa7841',.139,12)
    for j in range(4):
        z=h-.154+j*.066
        r=.244-j*.029
        f.rod((0,0,z),(0,0,z+.016),r,'66462f',r-.005,12)
    f.sub(0,0,key='lampglass').ball(0,0,h-.142,.204,'ffe4a1',rz=.36,n=10)
    lamps.append(list(f.at(0,0,h-.265)))


def _rain_tree(f,topo,lamps):
    """One four-metre bole, low limbs over the tables and a high central crown."""
    rng=Random(678815220)
    wood='775139'
    f.rod((0,0,-.42),(.08,.02,1.04),1.41,wood,1.,16,True)
    f.rod((.08,.02,1.04),(-.16,.07,4.),1.01,wood,.82,16,True)
    for i in range(14):
        g=f.sub(0,0,a=tau*i/14)
        end=rng.uniform(1.73,2.84)
        g.rod((.62,0,1.18), (end,0,-.15),.33,shade(wood,rng.uniform(.83,1.03)),.082)
        g.rod((.93,0,.79),(.67,.03,3.81),.118,'684633',.079)
    # Shelf-like limbs fork above the sitting areas. Each light hangs from
    # an actual branch joint, with the low rim well above head height.
    joints=[(2.16,6.64),(4.58,7.61),(7.31,8.59),(9.27,8.82),(-4.33,5.04)]
    for i,(x,y) in enumerate(joints):
        z=6.32+.12*i+.5*sin(i)
        joint=(x,y,z)
        half=(x*.48,y*.51,z-.93)
        start=(-.16,.07,3.73)
        if i in (1,3):
            start=(joints[i-1][0]*.48,joints[i-1][1]*.51,6.32+.12*(i-1)+.5*sin(i-1)-.93)
        else:
            f.rod(start,half,.33,wood,.24,9)
            start=half
        f.rod(start,joint,.225,'80573a',.104,8)
        _pendant(f.sub(x,y),z,topo.z(f.x+x,f.y+y),lamps,i)
        for sign in (-1,1):
            point=(x+sign*.94-(1.16 if i==3 else 0.),y-(.93 if i==3 else -.15),z+1.06)
            f.rod(joint,point,.104,wood,.046)
            _shade(f.sub(*point,a=sign*.6),rng,1.78,'5e913f')
    for i in range(12):
        a=tau*i/12+rng.uniform(-.095,.095)
        g=f.sub(0,0,a=a)
        h=7.65+rng.uniform(-.34,1.27)
        fork=(rng.uniform(3.44,4.97),0,h-1.45)
        branch=(rng.uniform(6.07,7.12),rng.uniform(-.49,.67),h)
        g.rod((0,0,3.39),fork,.514,shade(wood,rng.uniform(.83,1.06)),.279,10)
        g.rod(fork,branch,.286,wood,.155,9)
        for s in (-1,1):
            end=(rng.uniform(8.61,9.52),s*rng.uniform(.91,1.92),h+rng.uniform(.44,1.22))
            g.rod(branch,end,.157,wood,.046)
            _shade(g.sub(*end,a=rng.uniform(-.7,.66)),rng,rng.uniform(2.35,3.02),
                   rng.choice(('4d863e','699846','508443')))
        inner=(4.42,1.72,h+1.97)
        g.rod(fork,inner,.182,'745039',.063)
        _shade(g.sub(*inner),rng,2.94,'72a449')
    f.rod((0,0,3.6),(.25,.27,9.85),.57,wood,.214,12)
    for i in range(6):
        pt=(2.15*cos(i*tau/6),1.8*sin(i*tau/6),11.18+.56*sin(i*2.1))
        f.rod((.25,.27,9.73),pt,.18,wood,.063)
        _shade(f.sub(*pt,a=i),rng,3.,'82aa4e')


def _old_olive(f,topo):
    # Local +X faces the footpath. Both the inner and outer trunk follow the
    # opening. No collision cylinder or invisible cap crosses the entrance.
    rng=Random(15003959)
    count=32
    def ring(i,layer,inner):
        a=i*tau/count
        twist=.087*sin(a*3.+layer*.68)
        wobble=.043*cos(3.*a)+.076*sin(7.*a+.72*layer)
        r=(.97,.99,1.,.96,.75,.38)[layer] if inner else (1.74,1.49,1.36,1.31,1.30,1.18)[layer]
        z=(-.41,.52,1.17,1.99,2.36,2.91)[layer]
        # An irregular arch rises in the split between the two root flares.
        j=min(i%count,count-(i%count))
        if j<=4:
            twist+=a*.08*sin(layer*2.) if a<pi else (a-tau)*.08*sin(layer*2.)
            if layer==3:
                z=2.136-.7*(j/4.)**2+.045*sin((i%count)*1.19)
        return (r+wobble)*cos(a+twist),(r+wobble)*sin(a+twist),z
    for i in range(count):
        d=min(i,count-1-i)
        low=3 if d<4 else 0
        wood=rng.choice(('76583d','856746','907256','69533d','947250'))
        for j in range(low,5):
            out_a,out_b=ring(i,j,False),ring(i+1,j,False)
            in_a,in_b=ring(i,j,True),ring(i+1,j,True)
            f.q(out_a,out_b,ring(i+1,j+1,False),ring(i,j+1,False),wood,True)
            f.q(in_b,in_a,ring(i,j+1,True),ring(i+1,j+1,True),'503e2c',True)
            if low and j==low:
                f.q(out_a,in_a,in_b,out_b,'674934',True)
            if d>=5 and i%2==0:
                f.rod(out_a,ring(i,j+1,False),.074,shade(wood,.73),.062,n=6)
        f.tri(ring(i,5,False),ring(i+1,5,False),(0,0,3.08),wood)
        f.tri(ring(i+1,5,True),ring(i,5,True),(0,0,2.95),'534433')
    for sign in (-1,1):
        for j in range(3):
            i=(4*sign)%count
            f.q(ring(i,j,False),ring(i,j,True),ring(i,j+1,True),ring(i,j+1,False),'896847',True)
    for i in range(11):
        a=i*tau/11
        g=f.sub(0,0,a=a)
        if 1.1<a<5.15:
            end=rng.uniform(2.04,2.86)
            z=topo.z(*g.at(end,0)[:2])-f.h
            g.rod((1.22,0,.97),(end,0,z-.08),.245,'795a40',.073)
        elbow=(rng.uniform(1.89,2.84),.31*cos(a),rng.uniform(3.59,4.41))
        g.rod((.64,0,2.49),elbow,.39,'876442',.207,9)
        for s in (-1,1):
            reach=rng.uniform(3.67,5.47)
            tip=(reach,s*.92,elbow[2]+rng.uniform(.85,1.66))
            g.rod(elbow,tip,.184,'73563f',.064)
            _shade(g.sub(*tip,a=s*.37),rng,1.97,rng.choice(('768c57','8c9d68','879c6b')))
        inner=(1.93,-.12,rng.uniform(5.89,6.72))
        g.rod(elbow,inner,.19,'85664e',.087)
        _shade(g.sub(*inner,a=.62),rng,2.08,'96a96c')


def _orchards(folder, rows, topo, crops):
    fields=[(q['properties']['kind'],sh.geometry.shape(q['geometry']).buffer(0))
            for q in _load(folder,'地块.geojson')['features']
            if q['properties']['kind'] in ('fr_coco','fr_cocoy','fr_apple','nursery')]
    if not fields:
        return
    avoid=sh.STRtree([sh.geometry.shape(q['geometry']) for layer in ('路面','房子','水面')
                      if (folder/(layer+'.geojson')).exists()
                      for q in _load(folder,layer+'.geojson')['features']])
    roots=sh.STRtree([sh.Point(t[:2]) for t in rows])
    for i,(kind,field) in enumerate(fields):
        coco=kind in ('fr_coco','fr_cocoy')
        young=kind in ('fr_cocoy','nursery')
        species='palm' if coco else 'olive' if folder.parent.name=='青榄村' else 'sapling' if young else 'apple'
        gap=8.15 if coco else 2.73 if young else 6.87
        usable=field.buffer(-.42*gap)
        if usable.is_empty:
            continue
        sh.prepare(usable)
        cx,cy=field.centroid.coords[0]
        rect=list(field.minimum_rotated_rectangle.exterior.coords)
        a,b=max(zip(rect,rect[1:]),key=lambda edge:dist(*edge))
        basis=Frame(cx,cy,a=atan2(b[1]-a[1],b[0]-a[0]))
        extent=ceil(max(dist((cx,cy),pt) for pt in rect)/gap)
        rng=Random(74003+i)
        for u in range(-extent,extent+1):
            for v in range(-extent,extent+1):
                x,y,_=basis.at(gap*(u+rng.uniform(-.044,.044)),gap*(v+rng.uniform(-.042,.042)))
                x,y=round(x,3),round(y,3)
                if not sh.intersects_xy(usable,x,y):
                    continue
                p=sh.Point(x,y)
                if len(avoid.query(p,predicate='dwithin',distance=.31*gap)) or len(roots.query(p,predicate='dwithin',distance=.55*gap)):
                    continue
                h,r=(10.51,3.19) if coco else (1.82,.76) if young else (4.7,2.37)
                factor=rng.uniform(.82,1.18)*(.48 if kind=='fr_cocoy' else 1.)
                rows.append([x,y,float(topo.z(x,y)),species,round(h*factor,2),round(r*factor,2)])
                crops[kind]+=1


def build(D,topo):
    from reg_port import surface

    D=Path(D)
    folder=D/'地图'
    ground=surface(D,topo) if hasattr(topo,'wet') else topo.z
    path=folder/'街上的造型.json'
    if D.name=='樱花小镇':
        path=folder/'加种的樱花.json'
    street=json.loads(path.read_bytes()) if path.exists() else {}
    # Coordinates in the object layer are rounded to decimetres. Preserve
    # the exact surveyed streets and match each object once, species first.
    markers={}
    for t in street.get('加种的树',[]):
        kind,species=STREET.get(t['树种'],('pine','fir'))
        p=(t['x'],t['y'])
        markers[p]=(kind,species,t['大小'])
    street_sakura=[]
    river=[]
    tips=[] if D.name=='枫林城' else None
    if D.name=='枫林城':
        shore=sh.STRtree([poly.boundary for poly in sh.get_parts(topo.wet) if poly.geom_type=='Polygon'])
    rows=[]
    street_counts=Counter()
    lamps=[]
    pots=0
    landmarks=[]
    for q in _load(folder,'小物件.geojson')['features']:
        p=q['properties']
        k=p['kind']
        if k not in KINDS:
            continue
        x,y=q['geometry']['coordinates']
        s=p['scale']
        if k=='pottedtree':
            z=float(ground(x,y))
            if D.name in ('枫林城','白鹤城','樱花小镇','灯河港'):
                from _reg_garden_cities import courtyard_pot
                courtyard_pot(Frame(x,y,z,p['angle'],'Timber'),s,_seed(x,y))
            elif D.name in ('红岩村','盐湾','风沙驿'):
                desert_pot(p,x,y,z)
            elif D.name=='雪山村庄':
                g=Frame(x,y,z,p['angle'],'Timber')
                g.rod((0,0,-.067),(0,0,.38*s),.14*s,'896146',.218*s,9)
                g.ball(0,0,.393*s,.223*s,'e7f2f6',rz=.29,n=9)
                for i in range(3):
                    g.rod((0,0,(.42+i*.192)*s),(0,0,(.872+i*.185)*s),
                          (.28-i*.056)*s,'4d716c',.013,8)
                    g.rod((0,0,(.464+i*.192)*s),(0,0,(.893+i*.185)*s),
                          (.272-i*.056)*s,'d8e6f0',.01,8)
            else:
                pot(Frame(x,y,z,p['angle']),s)
            pots+=1
            continue
        near=next((pt for pt,t in markers.items() if t[0]==k and dist(pt,(x,y))<.075),None)
        if near:
            x,y=near
            _,k,s=markers.pop(near)
            street_counts[k]+=1
        z=float(ground(x,y))
        if k=='river_maple':
            from _reg_garden_cities import river_maple
            river.append(river_maple(x,y,z,s,shore,_seed(x,y),tips))
            landmarks.append([x,y,z,'redmaple'])
            continue
        if k=='raintree':
            _rain_tree(Frame(x,y,z,key='Timber'),topo,lamps)
            landmarks.append([x,y,z,k])
            continue
        if D.name=='青榄村' and (x,y)==(15003.2,9592.3):
            _old_olive(Frame(x,y,z,.88,'Timber'),topo)
            landmarks.append([x,y,z,'old_olive'])
            continue
        row=[x,y,z,*_species(D.name,k,x,y,s,_seed(x,y))]
        if D.name=='樱花小镇' and k=='sakura':
            if near:
                street_sakura.append(row)
            elif (x,y)==(21468.,12341.):
                # Broad elder at the east of the temple forecourt.
                row[4:]=[8.49,4.51]
            elif (x,y) in ((21428.,12338.),(21470.,12296.),(21430.,12290.)):
                row[4:]=[7.86,3.88]
        rows.append(row)
    if markers:
        raise ValueError(('Unmatched street trees',markers))
    surveyed=len(rows)
    if D.name=='旧城区':
        x,y=10168.1,10413.8
        rows.append([x,y,float(topo.z(x,y)),'pear',7.8,4.17])
    if D.name=='森林小镇':
        x,y=3450.,7670.
        _stump(Frame(x,y,float(topo.z(x,y)),key='Timber'))
    outside=[]
    overlap=[]
    rooted={tuple(t[:2]) for t in rows+landmarks}
    x0,y0,x1,y1=topo.bounds
    with (folder/'野树.csv').open(encoding='utf-8-sig',newline='') as src:
        for t in csv.DictReader(src):
            x,y,r=map(float,(t['x'],t['y'],t['树冠半径']))
            k=WILD[t['种类']]
            if (x,y) in rooted:
                overlap.append([x,y,k])
                continue
            rooted.add((x,y))
            inside=x0<=x<=x1 and y0<=y<=y1
            z=float(topo.z(x,y)) if inside else float(t['地面海拔'])
            row=[x,y,z,*_species(D.name,k,x,y,r,_seed(x,y),True)]
            if not inside:
                outside.append(row)
            rows.append(row)
    wild=len(rows)-surveyed-int(D.name=='旧城区')
    orchards=Counter()
    _orchards(folder,rows,topo,orchards)
    return dict(trees=rows,street_sakura=street_sakura,river_maples=river,lamps=lamps,landmarks=landmarks,planted=len(rows)-wild+len(landmarks),
                **({'river_tips':tips} if tips else {}),
                wild_markers=wild+len(overlap),merged_wild=overlap,
                surveyed=surveyed,wild=wild,pots=pots,street_trees=dict(street_counts),
                orchards=dict(orchards),outside_trees=outside,
                tree_species=dict(Counter(t[3] for t in rows)))
