"""Low relief sandstone paving and a planted runoff channel for the station courts.

Run via station_edges.py after station_grade.py. Everything here is in the
existing courtyard's survey axes. No new ground tiles or runtime passes.
"""
from math import cos, sin, pi
from random import Random
import json

import numpy as np
import shapely as sh

from station_grade import OUT, PAVING, OFFSET, local


def vertex(u, d, y, tone):
    x = u - .121*d
    return [8932.99+x, y, 7091.26-d-.126*x, *tone, 1.]


def court(patch):
    rng = Random(17653)
    with (OUT/'station_lane.bin').open('rb') as f:
        head = json.loads(f.read(int.from_bytes(f.read(4), 'little')))
        _, n, _ = head[PAVING][str(OFFSET)]
        ids = np.frombuffer(f.read(n*4), '<u4')
        mesh = np.frombuffer(f.read(n*36), '<f4').reshape(n, 3, 3).astype(float)
    assert n == 162 and set(ids).isdisjoint(patch)
    u, d = local(mesh[:,:,0], mesh[:,:,2])
    xy = np.stack([u, d], axis=-1)
    polys = sh.polygons(xy)
    tree = sh.STRtree(polys)
    planes = np.linalg.pinv(np.dstack((xy, np.ones_like(u)))) @ mesh[:,:,1,None]
    planes = planes[:,:,0]
    for i, idx in enumerate(ids):
        # The original surface remains visible in the narrow lime joints.
        base = np.tile([.61,.555,.465,1.], (3,1))
        patch[int(idx)] = [np.column_stack([mesh[i],base])]
    faces = patch[int(ids[0])]

    def slab(a, b, start, end, color, lift):
        # Trim the top and all four bevels on each survey triangle. Heights
        # follow the original surface exactly, also where it changes pitch.
        x = min(.011, (b-a)*.15)
        edge = np.array([[a,start,0.],[a,end,0.],[b,end,0.],[b,start,0.]])
        cap = edge + [[x,x,lift],[x,-x,lift],[-x,-x,lift],[-x,x,lift]]
        bevel = [np.array([edge[j-1],edge[j],cap[j],cap[j-1]]) for j in range(4)]
        for p in [cap]+bevel:
            shape = sh.Polygon(p[:,:2])
            normal = np.linalg.solve(np.column_stack((p[:3,:2],np.ones(3))),p[:3,2])
            for k in tree.query(shape):
                if polys[k].area < 1e-7:
                    continue
                piece = shape.intersection(polys[k])
                if piece.area < .000002:
                    continue
                result = []
                for su, sd in sh.orient_polygons(piece, exterior_cw=True).exterior.coords[:-1]:
                    rise = normal.dot([su,sd,1.])
                    h = planes[k].dot([su,sd,1.])+rise
                    mid = abs((a+b)/2)
                    weather = 1.-.095*max(0.,(.69-mid)/.42)-.082*max(0.,(mid-2.95)/.72)
                    value = (1. if p is cap else .928)*weather
                    result.append(vertex(su,sd,h,color*value))
                faces.append(np.array(result))

    # Offset joints; narrower setts at the wet edges of each run.
    for side in [-1,1]:
        d0, row = .018, 0
        while d0 < 19.78:
            d1 = d0+rng.choice([.415,.44,.49,.545])
            offset = .36 if row%2 else .68
            widths = [.235, offset, .73, .72, .62, .69]
            a = .27+.005*d0
            for j, width in enumerate(widths):
                b = a+width
                margin = j == 0
                tint = np.array([.725,.662,.565] if margin else [.819,.753,.651])
                shade = rng.uniform(.949,1.041)
                tint = tint*shade + np.array([.011,0.,-.014])*rng.uniform(-1.,1.)
                lo, hi = sorted([side*(a+.004),side*(b-.004)])
                slab(lo,hi,d0+.004,d1-.004,tint,rng.uniform(.005,.0085))
                a = b
            row += 1
            d0 = d1

    # Interpolate both edges separately. The slight fall in the centre
    # keeps the water off the flags. The bed finishes below the stone lip.
    edges = []
    for side in [-1,1]:
        pick = (side*u>.19)&(side*u<.46)
        points = np.unique(np.column_stack((d[pick],u[pick],mesh[:,:,1][pick])),axis=0)
        edges.append(points)

    def bed(t, depth):
        left,right = [np.interp(depth, p[:,0], p[:,1]) for p in edges]
        low,high = [np.interp(depth, p[:,0], p[:,2]) for p in edges]
        h = low+(high-low)*t-.011*(1.-(2.*t-1.)**2)
        return left+(right-left)*t, h

    def add(p):
        faces.append(np.array(p))

    depths = sorted(set([*np.arange(.05,18.28,.21),*[x for p in edges for x in p[:,0] if .05<x<18.28]]))
    last = []
    for dep in depths:
        row = []
        for t in [-.018,.17,.4,.7,.86,1.018]:
            x,h = bed(t,dep)
            color = np.array([.557,.52,.39])*rng.uniform(.90,1.07)
            row.append(vertex(x,dep,h-.002,color))
        if last:
            for i in range(len(row)-1):
                add([last[i],row[i],row[i+1],last[i+1]])
        last = row

    def pebble(x,z,h,r):
        shade = rng.choice([[.62,.57,.474],[.754,.689,.566],[.485,.48,.422],[.674,.65,.59]])
        axis = rng.uniform(.6,1.34)
        start = rng.uniform(0.,2.*pi)
        ring = []
        for j in range(6):
            a = start-j*pi/3
            size = r*rng.uniform(.85,1.13)
            ring.append(vertex(x+cos(a)*size,z+sin(a)*size*axis,h+(.17*size if j%2 else -.32*size),shade))
        top = vertex(x+.11*r,z,h+r*.67,np.array(shade)*1.11)
        for i in range(6):
            add([ring[i-1],ring[i],top])

    def tuft(x,z,h,r):
        for i in range(9):
            a = i*2.4
            reach = r*rng.uniform(.37,.97)
            lean = r*rng.uniform(.33,1.08)
            dx,dz = reach*cos(a),reach*sin(a)
            w = rng.uniform(.043,.104)*r
            color = np.array(rng.choice([[.57,.723,.35],[.63,.73,.355],[.51,.682,.31]]))
            base = vertex(x,z,h-.016,color*.78)
            tip = vertex(x+dx,z+dz,h+lean,color*1.24)
            sides = [vertex(x+.42*dx+sign*w*sin(a),z+.42*dz-sign*w*cos(a),h+.75*lean,color) for sign in (-1,1)]
            # Show a sunlit upper leaf instead of shading the blade underside.
            add([base,sides[1],tip,sides[0]])

    for _ in range(21):
        centre = rng.uniform(.5,17.9)
        for j in range(rng.randint(5,12)):
            depth = centre+rng.uniform(-.33,.33)
            x,h = bed(rng.uniform(.12,.88),depth)
            tuft(x,depth,h,rng.uniform(.052,.173))
    for _ in range(388):
        depth = rng.uniform(.08,18.28)
        x,h = bed(rng.uniform(.06,.94),depth)
        pebble(x,depth,h-.002,rng.uniform(.018,.079))

    # The court edges and the garden wall are surveyed separately. Fill the
    # intervening 15–25 cm reveal with a narrow trough. The skirting rides
    # up the rear wall, but the throats drain downhill toward the street.
    for side, low, high, start, gradient in [
            (-1, 9.51, 17.68, -3.806, -.002),
            (1, 8.56, 17.94, 3.606, .009)]:
        sel = (side*u > 3.3)
        line = np.unique(np.column_stack((d[sel],u[sel],mesh[:,:,1][sel])),axis=0)

        def section(t, gap, height, tone):
            p = start + (t-low)*gradient
            h = np.interp(t, line[:,0], line[:,2])
            return vertex(p-side*gap, t, h+height, tone)

        def ribbon(a,b,profile,base):
            for (x0,y0,_),(x1,y1,c1) in zip(profile,profile[1:]):
                val = np.array(base)*c1
                row = [section(a,x0,y0,val),section(b,x0,y0,val),
                       section(b,x1,y1,val),section(a,x1,y1,val)]
                add(row[::(side if profile[-1][0] < profile[0][0] else -side)])

        # One canted course of darker water-stained blocks against the
        # wall and a thin, lighter drip edge protecting the face beneath.
        for course in range(2):
            t = low
            while t < high:
                end = min(high,t+rng.uniform(.52,.78))
                h = .215*course
                tone = np.array([.759,.697,.606])*rng.uniform(.886,1.023)
                shape = [(.014,h-.047,1.),(.055,h-.021,.72),(.084,h+.003,.79),
                         (.084,h+.186,.90),(.071,h+.206,1.),(-.025,h+.21,1.12)]
                ribbon(t,end,shape,tone)
                for tt, flip in [(t,side),(end,-side)]:
                    cap = [section(tt,x,y,tone*.66) for x,y,_ in shape]
                    add(cap[::flip])
                t = end+.009

        t = low
        while t < high:
            end = min(high,t+.375)
            tone = np.array([.58,.558,.471])*rng.uniform(.94,1.04)
            drain = [(.03,.02,1.),(.092,.004,.91),(.104,-.014,.72),
                     (.145,-.024,.85),(.194,-.012,.83),(.213,.011,1.),
                     (.237,.011,1.04),(.247,-.029,.87)]
            ribbon(t,end,drain,tone)
            t = end
        for j in range(2,15):
            depth = low + j*.027
            ribbon(depth,depth+.014,[(.086,.011,1.),(.207,.014,1.)],[.32,.347,.33])
        for _ in range(22):
            depth = rng.uniform(low+.41,high-.07)
            x, h, _ = section(depth,rng.uniform(.096,.16),-.012,[0.,0.,0.])[:3]
            tuft(x-8932.99+.121*depth,depth,h,rng.uniform(.032,.083))
