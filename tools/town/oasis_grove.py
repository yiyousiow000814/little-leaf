"""Date groves, watered street trees and house pots, in survey coordinates."""
import csv
import json
from collections import Counter
from math import ceil, cos, dist, floor, sin, tau
from pathlib import Path
from random import Random

import shapely as sh

from mesh import Frame, shade


KINDS = {'palm', 'olive', 'orange_t', 'round', 'birch', 'pottedtree'}
WILD = {'阔叶树': 'round', '针叶树': 'pine', '橙黄秋叶树': 'orange_t', '伞形树（绿）': 'acacia'}
DIMS = {'round': (6.9,2.74), 'orange_t': (6.8,2.77), 'olive': (5.4,2.39),
        'birch': (8.7,2.66), 'pine': (9.6,2.51), 'date': (10.6,3.29)}
WELL_TREE = (14107.8,7684.)
FIELD_ANGLE = -.718


def desert_acacia(radius,x,y):
    # Same survey produces identical trees in a full bake and a replant.
    rng=Random(round(x*100)*1000003+round(y*100))
    return round(min(7.,max(4.,3.72+.56*radius+rng.uniform(-.58,.58))),2)


def wild_height(kind,r,x,y):
    if kind=='acacia':
        return desert_acacia(r,x,y)
    h,r0=DIMS[kind]
    return round(1.72+(h-1.72)*r/r0,2)


def _read(D, name):
    return json.loads((Path(D)/'地图'/name).read_bytes())


def _objects(D):
    return [(f['properties'], *f['geometry']['coordinates'])
            for f in _read(D, '小物件.geojson')['features']
            if f['properties']['kind'] in KINDS]


def _surveyed(p, x, y):
    # The six small broadleaf markers are all behind courtyard walls.
    kind = 'date' if p['kind']=='palm' else p['kind']
    h,r = DIMS[kind]
    rng = Random(round(x*100)*1000003+round(y*100))
    return [x,y,'pomegranate' if kind=='round' else kind,
            round(h*p['scale']*rng.uniform(.94,1.09),2),round(r*p['scale'],2)]


def orchard(D):
    """Rows [x,y,species,height,radius] also used to trim the vegetable beds.

    The same grid crosses all date parcels. A break for a track or irrigation
    ditch does not restart it, and old lakeside palms take precedence.
    """
    fields = [sh.geometry.shape(f['geometry']) for f in _read(D,'地块.geojson')['features']
              if f['properties']['kind'] in ('date1','date2','date3')]
    surveyed = [_surveyed(p,x,y) for p,x,y in _objects(D) if p['kind']=='palm']
    area = sh.union_all(fields)
    old = [row for row in surveyed if sh.intersects_xy(area,*row[:2])]
    if not fields:
        return []
    clear = area.buffer(-1.9)
    sh.prepare(clear)
    # Do not put a row through existing routes or irrigation channels.
    blockers = [sh.geometry.shape(f['geometry']) for name in
                ('路面.geojson','水面.geojson','房子.geojson','线状物.geojson')
                for f in _read(D,name)['features']
                if name!='线状物.geojson' or f['properties']['kind'] in ('canal','ditch')]
    avoid = sh.STRtree(blockers)
    roots = sh.STRtree([sh.Point(x,y) for x,y,*_ in surveyed])
    origin = Frame(14000.,7400.,0.,FIELD_ANGLE)
    ux,uy = zip(*(((x-origin.x)*origin.c+(y-origin.y)*origin.s,
                   (y-origin.y)*origin.c-(x-origin.x)*origin.s) for x,y in sh.get_coordinates(area)))
    rows = old[:]
    for i in range(floor(min(ux)/8.8)-1,ceil(max(ux)/8.8)+1):
        for j in range(floor(min(uy)/8.5)-1,ceil(max(uy)/8.5)+1):
            for palm in (True,False):
                rng = Random(7993*i+221*j+int(palm)+418397)
                if rng.random() < (.064 if palm else .41):
                    continue
                u = i*8.8+(0 if palm else 4.4)+rng.uniform(-.28,.28)
                v = j*8.5+(1. if palm else 5.25)+rng.uniform(-.28,.28)
                x,y,_ = origin.at(u,v)
                x,y = round(x,3),round(y,3)
                if not sh.intersects_xy(clear,x,y):
                    continue
                pt = sh.Point(x,y)
                if len(avoid.query(pt,predicate='dwithin',distance=1.3)):
                    continue
                if len(roots.query(pt,predicate='dwithin',distance=4.5 if palm else 2.6)):
                    continue
                if palm:
                    height = rng.uniform(8.1,12.65)
                    radius = height*.19+rng.uniform(.77,1.32)
                    kind = 'date'
                else:
                    height = rng.uniform(2.24,3.77)
                    radius = height*rng.uniform(.32,.44)
                    kind = 'pomegranate'
                rows.append([x,y,kind,round(height,2),round(radius,2)])
    return rows


def _pot(p, x, y, ground):
    """Thrown clay, recessed soil, aloe rosettes or a small date seedling."""
    rnd=Random(round(x*100)*101+round(y*100))
    f=Frame(x,y,ground,p['angle'],'Timber')
    size=p['scale']
    r=size*rnd.uniform(.206,.278)
    h=size*rnd.uniform(.31,.47)
    clay=rnd.choice(('a8623e','b47955','956341','bd8052','b96d49'))
    # Keep the foot under the paving surface. The raised lip is two-sided.
    sections=[(-.06,.59),(.13*h,.67),(.59*h,1.),(.89*h,.93),
              (.91*h,1.),(h,1.),(h,.83),(.87*h,.82)]
    for i in range(11):
        a,b=tau*i/11,tau*(i+1)/11
        for j,((z1,r1),(z2,r2)) in enumerate(zip(sections,sections[1:])):
            c=shade(clay,(.84,.97,1.,1.1,1.07,1.19,.76)[j])
            f.q((cos(a)*r*r1,sin(a)*r*r1,z1),(cos(b)*r*r1,sin(b)*r*r1,z1),
                (cos(b)*r*r2,sin(b)*r*r2,z2),(cos(a)*r*r2,sin(a)*r*r2,z2),c)
        f.tri((0,0,.87*h),(.83*r*cos(a),.83*r*sin(a),.87*h),
              (.83*r*cos(b),.83*r*sin(b),.87*h),'664934')
    palm=rnd.random()<.34
    color=rnd.choice(('798543','77884e','708150') if palm else ('769575','809664','80947a'))
    n=9 if palm else 15
    for i in range(n):
        t=i/n
        g=f.sub(0,0,h*.863,i*2.4+rnd.uniform(-.21,.21),'Shrubs')
        c=shade(color,rnd.uniform(.81,1.02)+.17*t)
        reach=(1.53-.86*t)*r
        height=(1.31+2.19*t if palm else .29+1.47*t)*r
        breadth=(.093 if palm else .25)*r
        for j,u in enumerate((0,.33,.71,1.)):
            mid=(reach*u**1.4,0,height*u+sin(u*2.87)*r*(.81 if palm else .24))
            width=breadth*sin(.21+2.88*u)
            left=(mid[0]+width*.43,-width,mid[2])
            right=(mid[0]+width*.43,width,mid[2])
            if j==3:
                g.tri(a,b,mid,c)
                g.tri(b,d,mid,shade(c,1.14))
            elif j:
                g.q(a,b,mid,left,c)
                g.q(b,d,right,mid,shade(c,1.14))
            a,b,d=left,mid,right


def build(D, topo):
    """Return the same map-X, map-Y, altitude, species, height, radius rows as leaves."""
    plants={}
    pots=0
    for p,x,y in _objects(D):
        if p['kind']=='pottedtree':
            _pot(p,x,y,float(topo.z(x,y)))
            pots+=1
        else:
            plants[x,y]=_surveyed(p,x,y)
    surveyed=len(plants)
    street=Counter()
    for t in _read(D,'街上的造型.json')['沿渠的树']:
        x,y=t['x'],t['y']
        if t['种类']=='枣椰':
            # The street file has one extra decimal place. Replace just the
            # matching, rounded duplicate and retain the surveyed scale.
            key=min(plants,key=lambda pt:dist(pt,(x,y)))
            assert dist(key,(x,y))<.08 and plants[key][2]=='date'
            row=[x,y,*plants.pop(key)[2:]]
        else:
            rng=Random(round(x*100))
            row=[x,y,'pomegranate',round(rng.uniform(3.13,3.85),2),round(rng.uniform(1.14,1.53),2)]
        plants[x,y]=row
        street[row[2]]+=1
    plants[WELL_TREE]=[*WELL_TREE,'old',9.15,5.38]
    grove=orchard(D)
    for row in grove:
        plants[tuple(row[:2])]=row
    trees=[[x,y,float(topo.z(x,y)),kind,h,r] for x,y,kind,h,r in plants.values()]
    with (Path(D)/'地图'/'野树.csv').open(encoding='utf-8-sig',newline='') as src:
        for row in csv.DictReader(src):
            x,y,r=map(float,(row['x'],row['y'],row['树冠半径']))
            kind=WILD[row['种类']]
            trees.append([x,y,float(topo.z(x,y)),kind,wild_height(kind,r,x,y),r])
    return dict(trees=trees,planted=len(plants),wild=len(trees)-len(plants),surveyed=surveyed,
                pots=pots,canal_trees=dict(street),well_tree=WELL_TREE,
                orchard=dict(Counter(row[2] for row in grove)),tree_species=dict(Counter(row[3] for row in trees)))
