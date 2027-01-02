"""Planting for the seaside town. Survey X,Y,ground Z throughout."""
import csv
import json
from collections import Counter
from math import cos, sin, tau
from pathlib import Path
from random import Random

from mesh import Frame, shade


# Nominal height and crown radius for scale-only survey markers.
SIZES = {'round': (7.55, 3.27), 'orange_t': (6.38, 2.71), 'birch': (8.4, 2.13),
         'redmaple': (5.43, 2.53), 'bamboo_t': (5.15, 1.59), 'pine': (7.7, 3.08),
         'palm': (9.14, 3.24)}
KINDS = set(SIZES) | {'pottedtree'}
WILD = {'阔叶树': 'round', '针叶树': 'pine', '橙黄秋叶树': 'orange_t'}

# Metres along/across the sand lot from its label. Keep the centre open from
# the zigzag boardwalk to the overturned boats. Trees frame the two benches.
DUNE = ((-22.1,-15.7,6.97,3.1), (-16.4,-14.6,8.34,3.95),
        (-12.2,-16.9,5.5,2.52), (-20.2,-2.65,6.8,3.18),
        (-14.9,9.35,8.31,3.85), (-8.0,11.05,7.48,3.25),
        (-5.3,15.42,5.42,2.81), (8.85,-15.63,7.01,3.48),
        (23.86,-13.95,8.44,4.09), (27.11,-8.67,5.93,2.78),
        (16.92,8.57,8.58,4.07), (21.89,11.39,6.44,3.12))


def pot(f, scale=1.):
    """Flowering pelargoniums, bay or miniature citrus in earthenware.

    f is a Frame on the ground, including any stone steps under the pot.
    """
    rng=Random(round(f.x*100)*1000003+round(f.y*100))
    h=scale*rng.uniform(.32,.49)
    r=scale*rng.uniform(.19,.27)
    clay=rng.choice(('b86745','c77b50','9a5744','d79666','e3d9b7','597e86'))
    body=f.sub(0,0,key='Timber')
    profile=((-0.037,.64),(.76*h,.92),(.79*h,1.),(h,1.),(h,.83))
    for j in range(9):
        a,b=tau*j/9,tau*(j+1)/9
        for i,((z1,r1),(z2,r2)) in enumerate(zip(profile,profile[1:])):
            c=shade(clay,(.94,.84,1.,1.14)[i])
            body.q((cos(a)*r*r1,sin(a)*r*r1,z1),(cos(b)*r*r1,sin(b)*r*r1,z1),
                   (cos(b)*r*r2,sin(b)*r*r2,z2),(cos(a)*r*r2,sin(a)*r*r2,z2),c)
        body.tri((0,0,h-.04),(.83*r*cos(a),.83*r*sin(a),h),
                 (.83*r*cos(b),.83*r*sin(b),h),'654933')
    flowering = rng.random()<.54
    tint = rng.choice(('db4d4b','ec8784','f4e0bb','c54b78'))
    shoot=scale*(.09 if flowering else rng.uniform(.36,.66))
    if not flowering:
        body.rod((0,0,h-.05),(0,0,h+shoot),.022*scale,'865637',.014*scale,5)
    for i in range(15):
        reach=r*rng.uniform(.94,1.48)
        t=i/15.
        g=f.sub(0,0,h+shoot*(.69+t*.31)+r*.47*t,i*2.4+rng.random()*.43,'Shrubs')
        tip=(reach,0,r*(t*.67-.24))
        base=(0,0,-r*.59*t-.04)
        c=shade('548045',.79+.45*t)
        a=(reach*.64,-r*.44,r*.23)
        b=(reach*.6,r*.44,r*.25)
        g.tri(base,a,tip,c)
        g.tri(base,tip,b,shade(c,1.18))
        if flowering and i in (2,6,9,11,14):
            center=(.63*reach,0,r*(.38+t*.54))
            g.rod(base,center,.007,'4b7945',n=3)
            head=g.sub(*center)
            for k in range(5):
                p=head.sub(0,0,a=k*tau/5)
                p.tri((0,0,0),(.37*r,-.202*r,.026),(.32*r,.237*r,.037),
                      shade(tint,rng.uniform(.84,1.16)))
        elif not flowering and i in (8,10,13):
            g.ball(reach*.88,0,tip[2]-.037,.035,'eaa12a',n=4)


def _sandlot(folder, topo, rows):
    landmarks = json.loads((folder/'地标和店铺.geojson').read_bytes())['features']
    site = next(q for q in landmarks if q['properties']['name']=='沙堤公园')
    f = Frame(*site['geometry']['coordinates'], a=.578)
    positions=[]
    for i,(u,v,h,r) in enumerate(DUNE):
        x,y,_ = f.at(u,v)
        x,y = round(x,3),round(y,3)
        rows.append([x,y,float(topo.z(x,y)),'pine',h,r])
        positions.append([x,y])
        rng = Random(137+i)
        # Small tufts of dune grass close to the trunks, not a turf carpet.
        for _ in range(rng.randrange(3,10)):
            a = rng.random()*tau
            distance = rng.uniform(.33,1.35)
            px = x+distance*cos(a)
            py = y+distance*sin(a)
            g = Frame(px,py,float(topo.z(px,py)),a,'Shrubs')
            for j in range(11):
                blade=g.sub(0,0,a=2.4*j)
                length=rng.uniform(.09,.32)
                bend=rng.uniform(.39,1.05)
                z=length*(1.34-.53*bend)
                c=rng.choice(('a1a663','789059','b8ac67','adba74'))
                blade.tri((.013,-.014,-.019),(.037,.013,-.019),(length*bend,0,z),c)
    return positions


def build(D, topo):
    folder=Path(D)/'地图'
    items=json.loads((folder/'小物件.geojson').read_bytes())['features']
    trees=[]
    pots=0
    for item in items:
        p=item['properties']
        kind=p['kind']
        if kind not in KINDS:
            continue
        x,y=item['geometry']['coordinates']
        z=float(topo.z(x,y))
        s=p['scale']
        if kind=='pottedtree':
            pot(Frame(x,y,z,p['angle']),s)
            pots+=1
            continue
        h,r=SIZES[kind]
        rng=Random(round(x*100)*1000003+round(y*100))
        trees.append([x,y,z,kind,round(h*s*rng.uniform(.85,1.12),2),
                      round(r*s*rng.uniform(.93,1.05),2)])
    surveyed=len(trees)
    pines=_sandlot(folder,topo,trees)
    planted=len(trees)
    outside=[]
    x0,y0,x1,y1=topo.bounds
    with (folder/'野树.csv').open(encoding='utf-8-sig',newline='') as source:
        for row in csv.DictReader(source):
            x,y,r=map(float,(row['x'],row['y'],row['树冠半径']))
            kind=WILD[row['种类']]
            h,r0=SIZES[kind]
            rng=Random(round(x*100)+round(y*100)*103)
            height=(1.84+(h-1.84)*r/r0)*rng.uniform(.86,1.16)
            # Beyond the final terrain cell the regular height lookup clamps
            # to the map edge. Use the surveyed height on the transition strip.
            inner=x0<=x<=x1 and y0<=y<=y1
            z=float(topo.z(x,y)) if inner else float(row['地面海拔'])
            tree=[x,y,z,kind,round(height,2),r]
            if not inner:
                outside.append(tree)
            trees.append(tree)
    return dict(trees=trees,surveyed=surveyed,planted=planted,wild=len(trees)-planted,
                tree_species=dict(Counter(t[3] for t in trees)),pots=pots,park_pines=pines,
                outside_trees=outside)
