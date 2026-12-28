"""Waterside structures for Lake End and the old ferry. Metres, map XY, Z up."""
import json
from functools import lru_cache
from math import atan2, ceil, cos, hypot, pi, sin, tau

import numpy as np
import shapely as sh
from shapely.geometry import Point
from shapely.affinity import rotate
from shapely.ops import nearest_points
from mesh import Frame, shade
from rail import features, platform_height

KINDS = {'boat','rowboat','raftboat','plank','sluice','lantern'}
BROWN = '875c40'
OAK = 'b3855b'
IRON = '454e4b'
TEAL = '356860'
ROPE = 'd8b479'
RED = 'b8553d'
CREAM = 'f3e2bc'


def _river(files):
    if '水面.geojson' not in files:
        return sh.GeometryCollection()
    return sh.union_all([sh.make_valid(g) for p,g in features(files,'水面')])


def _surfaces(files,z,plots,water_level):
    """A shared support model for planks, piles and the props placed on them."""
    river = _river(files)
    levels = {row[0]:row[1] for row in json.loads(files['房子高度.json'])['房子']}
    cabins = [(g,levels[p['id']]-.068) for p,g in features(files,'房子') if p['kind']=='cabin']
    fixed = []
    surfaces = []
    piers = []
    for p,g in plots:
        kind = p['kind']
        if kind=='pier':
            piers.append(g.buffer(0))
        elif kind=='platform':
            h = platform_height(files,g)
            surfaces.append((kind,g,lambda x,y,h=h:h))
        elif kind=='deck':
            # The joined lakeside cabins use their own sill heights. Dry
            # walkways (including the ticket court) follow graded terrain.
            pad = next((h for b,h in cabins if b.intersection(g).area>1.),None)
            if pad is not None:
                fixed.append((g,pad))
                surfaces.append((kind,g,lambda x,y,h=pad:h))
            else:
                surfaces.append((kind,g,lambda x,y:z(x,y)+.093))

    def pier_profile(g):
        pads = [(b,h-.012) for b,h in fixed if b.distance(g)<.03]
        if len(pads)==2:
            (a,h0),(b,h1) = pads
            def gangway(x,y):
                p = Point(x,y)
                u,v = a.distance(p),b.distance(p)
                return (h0*v+h1*u)/max(.001,u+v)
            return gangway
        if pads:
            b,h = pads[0]
            end = max((Point(v) for v in g.exterior.coords),key=b.distance)
            rise = (z(end.x,end.y)+.09-h)/b.distance(end)
            return lambda x,y:h+rise*b.distance(Point(x,y))
        # Each ferry landing has a level apron just above the river. Follow
        # the bank up to the landward gate with a continuous graded approach.
        samples = [(u,v,z(u,v)+.085) for u,v in g.exterior.segmentize(.83).coords]
        low = -200.
        if river.intersects(g):
            p = nearest_points(g.centroid,river)[1]
            low = water_level(p.x,p.y)+.69
        def landing(x,y):
            return max(low,max(h-.28*hypot(x-u,y-v) for u,v,h in samples))
        return landing

    # Two survey polygons on the east bank describe overlapping portions of
    # the same pier. Union them before cutting planks to avoid coplanar faces.
    pads = sh.union_all([g for g,h in fixed])
    for g in sh.get_parts(sh.union_all(piers).difference(pads)):
        if g.area>.02:
            surfaces.append(('pier',g,pier_profile(g)))
    return surfaces


def fixture_z(files,z,plots,water_level):
    surfaces = _surfaces(files,z,plots,water_level)
    def support(x,y):
        for kind,g,height in surfaces:
            if sh.intersects_xy(g,x,y):
                return height(x,y)
        return z(x,y)
    return support


def decking(g,height,z,pier):
    """Clip boards exactly to the chart, including the long curved boardwalk."""
    f = Frame(key='Landing' if pier else 'Boardwalk')
    shape = g.simplify(.036)
    coords = list(shape.minimum_rotated_rectangle.exterior.coords)
    a,b = max(zip(coords,coords[1:]),key=lambda ab:hypot(ab[1][0]-ab[0][0],ab[1][1]-ab[0][1]))
    angle = atan2(b[1]-a[1],b[0]-a[0])
    origin = shape.centroid.coords[0]
    local = rotate(shape,-angle,origin=origin,use_radians=True)
    x0,y0,x1,y1 = local.bounds
    ca,sa = cos(angle),sin(angle)

    @lru_cache(None)
    def at(x,y):
        u = origin[0]+(x-origin[0])*ca-(y-origin[1])*sa
        v = origin[1]+(y-origin[1])*ca+(x-origin[0])*sa
        return u,v,height(u,v)

    # Seam strips are shaded, so the dry deck never shows bare ground between
    # adjacent boards and the walk collision remains continuous.
    strips = np.linspace(x0,x1,ceil((x1-x0)/.276)+1)
    splits = np.linspace(y0,y1,ceil((y1-y0)/2.13)+1)
    bounds = [sh.box(lo,bottom,hi,top) for lo,hi in zip(strips,strips[1:])
              for bottom,top in zip(splits,splits[1:])]
    boards = sh.intersection(local,bounds)
    palette = 'ab835f' if pier else 'b38c66'
    for i,board in enumerate(boards):
        if board.area<.001:
            continue
        c = shade(palette,.957+.063*sin(i*2.87)+.047*sin(i*14.664))
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(board)):
            f.tri(*(at(*v) for v in list(tri.exterior.coords)[:3]),c,True)

    # End grain, stringers and driven piles. Place short spacings on ramps
    # so the bottom of each pile is buried even at the steep ferry bank.
    shell = list(shape.exterior.coords)
    posts = []
    for a,b in zip(shell,shell[1:]):
        length = hypot(a[0]-b[0],a[1]-b[1])
        if length<.04:
            continue
        count = ceil(length/.61)
        for i in range(count):
            def rim(j):
                u = a[0]+(b[0]-a[0])*j/count
                v = a[1]+(b[1]-a[1])*j/count
                return u,v,height(u,v)
            p,q = rim(i),rim(i+1)
            f.q(p,q,(*q[:2],q[2]-.249),(*p[:2],p[2]-.249),BROWN,True)
            if any(hypot(p[0]-u,p[1]-v)<(3.51 if pier else 4.68) for u,v in posts):
                continue
            x,y,h = p
            posts.append((x,y))
            top = h+(.453 if pier else -.071)
            f.rod((x,y,min(z(x,y)-1.26,h-3.81)),(x,y,top),.119,BROWN,.104,8,True)
            if pier:
                for dz in (.112,.158):
                    f.rod((x,y,top-dz),(x,y,top-dz+.044),.121,ROPE,n=8)
                f.rod((x,y,top),(x,y,top+.022),.103,OAK,n=8)
    return len(posts)


def skiff(f,length,width,inverted,paint):
    """Clinker sides, sheer at both ends, thwarts and a pair of oars."""
    h = .297*width
    z0 = h*1.11 if inverted else 0.
    sign = -1 if inverted else 1
    def vertex(t,s,r,lift):
        beam = width*.5*(1-.959*t*t)
        return (.5*length*t,s*r*beam,z0+sign*(h*lift+.367*h*t*t))

    for side in (-1,1):
        sections = [(-.82,0.,BROWN),(-.24,.684,paint),(.416,.918,paint),(.913,1.,paint),
                    (1.,1.016,CREAM),(1.,.914,OAK),(-.071,.779,BROWN),(-.174,0.,OAK)]
        for i in range(14):
            a,b = i/7-1,(i+1)/7-1
            for (v,r,c),(w,s,tone) in zip(sections,sections[1:]):
                f.q(vertex(a,side,r,v),vertex(b,side,r,v),vertex(b,side,s,w),
                    vertex(a,side,s,w),shade(c,.95+.069*sin(v*8)))
            if inverted and side==1:
                f.rod(vertex(a,side,0.,-.8),vertex(b,side,0.,-.8),.035,IRON,n=5)
        if not inverted:
            f.rod((-.314*length,.287*side*width,h),(.251*length,.306*side*width,1.23*h),.029,ROPE,n=6)
            f.b(-.282*length,.287*side*width,1.096*h,.129*length,.126,.04,TEAL)
        else:
            f.b(.24*side*length,0,.052,.18,.916*width,.107,BROWN)
    if not inverted:
        for i in (-1,0,1):
            f.b(i*length*.237,0,h*.611,.368,width*(.891-.187*abs(i)),.082,OAK)
        if length>5:
            f.b(-.203*length,0,.794*h,.571,.427,.446,TEAL)
            f.b(-.203*length,0,.794*h+.224,.602,.457,.052,CREAM)
            for i in range(5):
                f.ball(.064*i,.256*width,h*.126,.091,CREAM if i%2 else RED,n=5)


def ferry(f):
    # Bound bamboo bundles under a worn wooden centre deck and a shallow
    # rain shelter. The cable on the chart is emitted by the line renderer.
    for j in range(23):
        y = (j-11)*.293
        length = 12.71+.257*sin(j*1.387)
        f.rod((-length/2,y,.056),(length/2,y,.056),.165,
              shade('ba9659',.958+.107*cos(j)),n=7)
        f.rod((-length/2+.068,y,.056),(-length/2-.018,y,.056),.162,'d9b777',n=7)
    for x in (-5.53,-4.62,4.62,5.53):
        f.rod((x,-3.392,.228),(x,3.392,.228),.092,BROWN,n=8)
        for j in range(12):
            y = (j-5.5)*.573
            f.rod((x-.116,y,.174),(x+.111,y,.171),.065,ROPE,n=5)
    for i in range(26):
        f.b((i-12.5)*.343,0,.271,.338,5.822,.145,shade(OAK,.963+.068*cos(i*7)),True)
    for sign in (-1,1):
        y = sign*2.804
        for x in (-4.173,-2.365,0,2.365,4.173):
            f.b(x,y,.826,.118,.118,1.116,TEAL)
        for z in (.773,1.343):
            f.rod((-4.184,y,z),(4.184,y,z),.042,ROPE,n=6)
        f.b(0,sign*1.832,.744,4.771,.448,.12,OAK)
        for x in (-2.137,2.137):
            f.b(x,sign*1.832,1.531,.129,.132,2.471,BROWN,True)
        for j in range(11):
            x=(j-5.5)*.544
            f.q((x,0,3.196),(x+.548,0,3.196),(x+.548,sign*2.394,2.578),
                (x,sign*2.394,2.578),shade(TEAL,.99+.043*sin(j*6.7)))
            f.b(x+.273,sign*2.394,2.504,.549,.079,.162,TEAL)
    f.rod((-3.05,0,3.181),(3.05,0,3.181),.086,BROWN,n=7)
    f.rod((-5.672,1.631,-.192),(-4.441,2.551,3.427),.059,OAK,n=7)


def gate(f,s):
    for side in (-1,1):
        y = 1.46*side*s
        f.b(0,y,.576,.314,.231,2.076,BROWN,True)
        f.b(0,y,1.58,.394,.26,.097,IRON)
    for i in range(5):
        f.b(0,0,-.243+.221*i,.161,2.887*s,.215,TEAL)
    f.b(0,0,1.439,.224,3.41*s,.179,OAK)
    f.rod((0,0,.37),(0,0,1.741),.046,IRON)
    for i in range(12):
        def tooth(j):
            return (.261*cos(j*pi/6),.261*sin(j*pi/6),1.738)
        f.rod(tooth(i),tooth(i+1),.026,RED,n=5)
        if i%3==0:
            f.rod((0,0,1.738),tooth(i),.021,IRON,n=5)


def lantern(f):
    f.b(0,0,1.176,.126,.127,2.419,BROWN,True)
    f.b(.28,0,2.312,.79,.129,.116,OAK)
    f.rod((.529,0,1.917),(.529,0,2.305),.019,IRON)
    f.sub(0,0,key='PorchLight').rod((.529,0,1.433),(.529,0,1.919),.162,'ffc66b',.197,10)
    f.rod((.529,0,1.916),(.529,0,2.063),.26,TEAL,.088,10)
    f.rod((.529,0,1.371),(.529,0,1.443),.188,TEAL,n=10)
    for i in range(4):
        x,y=.529+.176*cos(i*pi/2),.176*sin(i*pi/2)
        f.rod((x,y,1.421),(x,y,1.937),.016,IRON,n=4)


def build(files,z,objects,plots,water_level):
    meta = dict(surfaces=[],fixtures=[],lights=[])
    surfaces = _surfaces(files,z,plots,water_level)
    for kind,g,height in surfaces:
        if kind=='platform':
            continue
        count = decking(g,height,z,kind=='pier')
        meta['surfaces'].append([kind,g.bounds,g.area,count])
    river = _river(files)
    support = fixture_z(files,z,plots,water_level)
    for p,g in objects:
        k = p['kind']
        if k not in KINDS:
            continue
        x,y = g.coords[0]
        afloat = k in ('raftboat','boat','rowboat') and river.covers(g)
        h = water_level(x,y) if afloat else support(x,y)
        f = Frame(x,y,h,p['angle'],'Ferry' if k=='raftboat' else 'Waterside')
        s = p.get('scale',1.)
        if k=='raftboat':
            ferry(f)
        elif k in ('boat','rowboat'):
            if k=='rowboat':
                skiff(f,4.6,1.7,True,'537962')
            else:
                skiff(f,10.8*s,3.3*s,not afloat,TEAL if x%2<1 else RED)
        elif k=='sluice':
            gate(f,s)
        elif k=='plank':
            for i in range(5):
                f.b((i-2)*.232*s,0,.076,.222*s,4.6*s,.148,shade(OAK,.97+.088*cos(i)),True)
        elif k=='lantern':
            lantern(f)
            u,v,w = f.at(.529,0,1.695)
            meta['lights'].append([u,w,v])
        meta['fixtures'].append([k,x,y,h,p['angle'],afloat])
    return meta
