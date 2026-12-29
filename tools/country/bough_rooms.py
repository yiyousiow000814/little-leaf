"""Elf tree V14 interiors, from surveyed local UV coordinates. Run from repo root."""
from collections import Counter
from pathlib import Path
import csv
import math

import numpy as np
import shapely as sh

from bough_mesh import Pages, source


REPORT = Path('docs/design/godot3d/homes/rooms15')
Z = np.array([0., 0., 1.])
BARK = np.array([123., 83., 55.])
VINE = np.array([100., 124., 62.])


def rgb(v):
    return np.array(tuple(bytes.fromhex(v[1:])), float)


def xy3(xy, height):
    return np.column_stack((xy, np.broadcast_to(height, len(xy))))


def rot(angle):
    return np.stack((np.cos(angle), np.sin(angle)), axis=-1)


def triangles(poly):
    if poly.is_empty:
        return np.empty((0, 3, 2))
    pts = sh.get_coordinates(sh.constrained_delaunay_triangles(poly)).reshape(-1, 4, 2)[:, :3]
    a, b, c = pts.transpose(1, 0, 2)
    # Triangulator winding varies by GEOS. Keep upper faces pointing to the sky.
    neg = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1]) < (b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
    pts[neg] = pts[neg, ::-1]
    return pts


class Interior:
    def __init__(self, pages, home, counts):
        self.pages = pages
        self.home = home
        self.counts = counts
        self.palette = {k: rgb(v) for k, v in home['里面的颜色'].items()}
        self.rng = np.random.default_rng(home['编号'])
        pos = home['位置']
        self.basis = np.array([pos['往右']+[0.], pos['往屋里']+[0.], Z])
        self.centre = np.array(pos['门面正中'] + [pos['一楼地板海拔']])
        assert np.linalg.det(self.basis) > .999
        self.category = 'floor'

    def add(self, pts, faces, color, solid=True):
        self.counts[self.category] += len(faces)
        self.pages.add(np.asarray(pts) @ self.basis + self.centre, faces, color, solid)

    def plane(self, poly, z, paint, up=True, solid=True):
        t = triangles(poly)
        if len(t):
            f = np.arange(len(t)*3).reshape(-1, 3)
            self.add(xy3(t.reshape(-1, 2), z), f if up else f[:, ::-1], paint, solid)

    def strip(self, base, top, colors, solid=True):
        idx = np.arange(len(base)-1)[:, None]
        faces = idx + np.array([[0, 1, 1, 0, 1, 0]]) + len(base)*np.array([0, 0, 1, 0, 1, 1])
        self.add(np.vstack((base, top)), faces.reshape(-1, 3), colors, solid)

    def sides(self, shape, low, high, paint, solid=True):
        for loop in sh.get_parts(sh.boundary(sh.orient_polygons(shape))):
            xy = sh.get_coordinates(loop)
            if len(xy) > 1:
                self.strip(xy3(xy, low), xy3(xy, high), paint, solid)

    def rod(self, a, b, r, color, n=6, solid=False, end=1.):
        delta = b-a
        direction = delta/np.linalg.norm(delta)
        side = np.cross(direction, Z if abs(direction[2]) < .9 else [1., 0., 0.])
        side /= np.linalg.norm(side)
        circle = rot(np.linspace(0., 2*math.pi, n+1)) @ np.stack((side, np.cross(direction, side)))
        self.strip(a+r*circle, b+r*end*circle, color, solid)

    def trunk(self, outline, low, high):
        # The near-horizontal front edge belongs to the facade, including both
        # of the one-centimetre rounding residuals in the survey.
        self.category = 'trunk'
        ring = np.array(sh.orient_polygons(outline, exterior_cw=True).exterior.coords)[:-1]
        start = np.argmax(np.where(np.maximum(ring[:, 1], np.roll(ring[:, 1], -1)) <= .011,
                                   np.abs(ring[:, 0]-np.roll(ring[:, 0], -1)), 0.))
        edge = np.roll(ring, -start-1, axis=0)
        assert max(edge[0, 1], edge[-1, 1]) <= .011
        edge[0, 1] = edge[-1, 1] = -.01
        # Three rings bowed away from the room around the surveyed footprint.
        outward = edge-edge.mean(axis=0)
        outward /= np.maximum(np.linalg.norm(outward, axis=1)[:, None], .01)
        outward[[0, -1]] = 0.
        paint = self.palette['活树干墙'] * self.rng.uniform(.79, 1.04, (len(edge), 1))
        base = xy3(edge, low)
        for fraction, gain in [(.4, .95), (.78, 1.04), (1., .82)]:
            drift = self.rng.uniform(.004, .024, (len(edge), 1)) if fraction<1 else 0.
            top = xy3(edge+outward*drift, low+(high-low)*fraction)
            self.strip(base, top, np.vstack((paint*.90, paint*gain)))
            base = top

    def floor(self, outline, z):
        self.category = 'boards'
        left, front, right, back = outline.bounds
        tint = self.palette['地板']
        # Separately cut boards meet at their actual edges, without overlays.
        v = front
        panels = []
        while v < back:
            next_v = v+self.rng.uniform(.21,.32)
            x = left-self.rng.uniform(0.,1.9)
            while x < right:
                next_x = x+self.rng.uniform(2.1,3.8)
                panels.append((x,v,next_x,next_v))
                x = next_x
            v = next_v
        areas = sh.intersection(sh.box(*np.asarray(panels).T), outline)
        assert abs(sh.area(areas).sum()-outline.area)<.0001
        for poly in areas:
            if poly.area>.000001:
                self.plane(poly,z,tint*self.rng.uniform(.89,1.04))

    def stones(self, floor, level):
        self.category = 'stone'
        for room in level['房间']:
            if room['名'] not in ('厕所','洗澡间'):
                continue
            g = sh.Polygon(room['边']).intersection(floor)
            if g.is_empty:
                continue
            z = level['底']
            self.plane(g,z+.002,[104,113,100],solid=False)
            left, front, right, back = g.bounds
            cells = []
            for j,y in enumerate(np.arange(front+.135,back,.27)):
                for x in np.arange(left+.12+(j%2)*.16,right,.32):
                    p = np.array([x,y])+self.rng.uniform(-.012,.012,2)
                    ring = rot(np.arange(8)*math.pi/4+self.rng.uniform(-.15,.15))*.143+[0.,0.]
                    ring = ring*np.array([1.,.955])+p
                    if not sh.contains_xy(g,ring[:,0],ring[:,1]).all():
                        continue
                    cells.append(ring)
            if cells:
                pts = np.asarray(cells).reshape(-1,2)
                tri = np.array([[0,i,i+1] for i in range(1,7)])
                faces = (tri[None]+8*np.arange(len(cells))[:,None,None]).reshape(-1,3)
                colors = self.rng.uniform(.85,1.09,(len(cells),1))*[153,167,147]
                self.add(xy3(pts,z+.004),faces,np.repeat(colors,8,axis=0),False)

    def partitions(self, level, outline, ceil):
        self.category = 'partition'
        z = level['底']
        walls = level['隔墙']
        if not walls:
            return
        paint = self.palette['隔墙']
        lines = [sh.LineString(w['线']) for w in walls]
        # One union handles the T-junctions. A second wall sometimes terminates
        # on a door axis (e.g. 1095), so cut the openings after the union.
        full = sh.union_all([g.buffer(w['厚']/2,cap_style='flat',join_style='mitre')
                             for w,g in zip(walls,lines)]).intersection(outline.buffer(.015,quad_segs=2))
        gaps=[]
        for d in level['门']:
            if d['种']=='大门':
                continue
            mid=np.array(d['中'])
            assert min(g.distance(sh.Point(mid)) for g in lines)<.011
            inward=rot(math.radians(d['朝']))
            tangent=inward[::-1]*[-1.,1.]
            ha=d['宽']*.5
            gap=sh.Polygon([mid+tangent*u+inward*v for u,v in
                            [(-ha,-.16),(ha,-.16),(ha,.16),(-ha,.16)]])
            gaps.append(gap)
            assert d['高']==2.15
            for side in (-1.,1.):
                post=mid+tangent*(ha+.049)*side
                self.rod(np.r_[post,z+.002],np.r_[post,z+2.205],.046,BARK,8)
            for side in (-1.,1.):
                pt=mid+inward*side*.058
                self.rod(np.r_[pt-.52*tangent,z+2.193],np.r_[pt+.52*tangent,z+2.193],.037,BARK,7)
        lower = full.difference(sh.union_all(gaps))
        assert len(gaps)==len(lines)
        self.sides(lower,z,z+2.15,paint)
        self.sides(full,z+2.15,ceil,paint*.92)
        self.plane(full.difference(lower),z+2.15,BARK,False)
        # Bind wattle near the foot and top. Leave jamb openings clear.
        for g in lines:
            for t in np.arange(.15,g.length,.91):
                pt=np.asarray(g.interpolate(t).coords[0])
                if not lower.contains(sh.Point(pt)) or any(b.distance(sh.Point(pt))<.09 for b in gaps):
                    continue
                self.rod(np.r_[pt,z+.005],np.r_[pt,ceil-.006],.075,BARK*1.13,5,end=.93)
        for gap in gaps:
            assert gap.intersection(lower).area<.00001

    def spiral(self, stair, rise):
        self.category='spiral'
        centre=np.array(stair['心'])
        radii=stair['内'],stair['外']
        steps=stair['级数']
        assert abs(stair['每级高']*steps-rise)<.001
        assert rise/steps<.24
        # Match the exact upper storey elevation after rounding the rise.
        angles=np.radians(np.linspace(stair['起'],stair['止'],steps+1))
        ray=rot(angles)
        self.rod(np.r_[centre,-.04],np.r_[centre,rise+2.54],radii[0],BARK,24,True)
        inside=centre+(radii[0]-.014)*ray
        outside=centre+radii[1]*ray
        hole=sh.Polygon(np.vstack([inside,outside[::-1]]))
        lintel=self.palette['地板']
        for j in range(steps):
            z=rise*(j+1)/steps
            tread=sh.Polygon([inside[j],outside[j],outside[j+1],inside[j+1]])
            self.plane(tread,z,lintel*self.rng.uniform(.74,.93))
            if j==steps-1:
                # No coplanar radial cap where the last tread joins the floor.
                loop=np.array([inside[j+1],inside[j],outside[j],outside[j+1]])
                if not tread.exterior.is_ccw:
                    loop=loop[::-1]
                self.strip(xy3(loop,z-.086),xy3(loop,z),BARK*.96)
            else:
                self.sides(tread,z-.086,z,BARK*.96)
            self.plane(tread,z-.086,BARK*.81,False)
        self.category='guard'
        # Keep the leading radial edge closed, the landing edge clear.
        pa=centre+(radii[1]+.018)*ray
        start=centre+ray[0]*radii[0]
        for height in [.54,.977]:
            for j in range(steps):
                self.rod(np.r_[pa[j],rise+height],np.r_[pa[j+1],rise+height],
                         .023,VINE,6,True)
            self.rod(np.r_[start,rise+height],np.r_[pa[0],rise+height],.023,VINE,6,True)
        for p in [*pa[::2],(start+pa[0])*.5]:
            self.rod(np.r_[p,rise-.016],np.r_[p,rise+.986],.041,BARK,6,True,end=.87)
        # Slim continuous outer handrail follows the actual treads. Do not
        # span the entry on the ground floor or cap the upper exit.
        hand=xy3(centre+(radii[1]-.037)*ray,np.linspace(rise/steps,rise,steps+1)+.87)
        for j in range(steps):
            self.rod(hand[j],hand[j+1],.035,BARK,6,True)
            if j%2==0:
                self.rod(hand[j],np.r_[hand[j,:2],rise*(j+1)/steps-.012],.025,VINE,5,True)
        return hole

    def beams(self, shape, ceiling):
        self.category='rafters'
        x0,y0,x1,y1=shape.bounds
        for x in np.arange(x0+.57,x1-.3,self.rng.uniform(1.05,1.40)):
            line=sh.LineString([(x,y0-.1),(x+self.rng.uniform(-.07,.07),y1+.1)])
            for part in sh.get_parts(shape.intersection(line)):
                if part.length<.31:
                    continue
                p,q=np.array(part.coords)[[0,-1]]
                self.rod(np.r_[p,ceiling-.036],np.r_[q,ceiling-.041],.075,BARK*.93,6,end=.84)

    def build(self):
        h=self.home
        upper=h['树'] is not None
        aperture=sh.Polygon()
        if upper:
            lower,second=h['里面']
            s=lower['上楼']
            assert s==second['楼梯口'] and s['心']==h['树']['心'] and s['内']==h['树']['半径']
            aperture=self.spiral(s,lower['层高'])
            t=np.radians(np.linspace(s['起'],s['止'],181))
            path=sh.LineString(np.array(s['心'])+rot(t)*((s['内']+s['外'])/2))
            for l in (lower,second):
                assert sh.Polygon(l['里面的边']).boundary.distance(path)>.60
                for w in l['隔墙']:
                    assert sh.LineString(w['线']).distance(path)-w['厚']/2>.60
        for j,level in enumerate(h['里面']):
            z=level['底']
            last=j==len(h['里面'])-1
            ceiling=z+level['层高']-.08
            interior=sh.Polygon(level['里面的边'])
            assert interior.is_valid
            timber=h['木洞']
            if timber:
                self.trunk(interior,z,ceiling)
                floor=interior
            else:
                body=h['外观']['屋身'][j]
                floor=sh.Polygon(body['边'])
                if last:
                    ceiling=z+body['墙高']-.03
            if upper:
                assert interior.covers(aperture)
            if j:
                floor=floor.difference(aperture)
            self.floor(floor,z)
            self.stones(interior.difference(aperture),level)
            self.partitions(level,interior,ceiling)
            self.category='slab'
            if not j:
                self.sides(floor,z-.116,z,BARK*.85)
                self.plane(floor,z-.116,BARK*.77,False)
            else:
                self.sides(floor,z-.08,z,BARK)
                # The storeys may step sideways. Fill the eaves beyond the
                # lower footprint without covering the same ceiling twice.
                below=sh.Polygon(h['里面'][0]['里面的边'])
                self.plane(floor.difference(below),z-.08,BARK*.82,False)
            # Freestanding roofs cap the upper interior with a pitched shell.
            if timber or not last:
                lid=interior.difference(aperture) if not last else interior
                self.plane(lid,ceiling,[165.,133.,96.],False)
                self.beams(lid,ceiling)


def bake():
    pages=Pages('rooms')
    counts=Counter()
    rows=[]
    probes=[]
    for kind in ('店','公共屋子','住家'):
        for h in source('屋子/房子/'+kind+'.json'):
            pos=h['位置']
            levels=h['里面']
            assert len(levels)==h['层数']
            obj=Interior(pages,h,counts)
            obj.build()
            if h['树']:
                s=levels[0]['上楼']
                t=np.radians(np.linspace(s['起'],s['止'],37)[1::2])
                p=xy3(np.array(s['心'])+rot(t)*((s['内']+s['外'])/2),np.arange(1,19)*3.2/18)
                probes.append([h['编号'],((p@obj.basis+obj.centre)[:,[0,2,1]]).round(5).tolist()])
            rows.append([h['编号'],h['凹处编号'],kind,*pos['门面正中'],pos['一楼地板海拔'],
                         int(h['木洞']),len(levels),sum(len(l['房间']) for l in levels),
                         sum(len(l['隔墙']) for l in levels),
                         sum(d['种']=='圆木门' for l in levels for d in l['门']),
                         sum(l.get('上楼',{}).get('级数',0) for l in levels),
                         sum(r['名'] in ('厕所','洗澡间') for l in levels for r in l['房间'])])
    assert len({r[0] for r in rows})==176
    print('Generated',counts,'total',sum(counts.values()))
    print('Samples',np.sum(np.array([r[6:] for r in rows]),axis=0))
    pages.save()
    REPORT.mkdir(exist_ok=True,parents=True)
    import json
    (REPORT/'steps.json').write_text(json.dumps(probes,separators=(',',':'))+'\n',encoding='utf8')
    with (REPORT/'rooms.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id,cavity,kind,east,north,altitude,timber,levels,rooms,partitions,openings,steps,stone_rooms'.split(','))
        w.writerows(sorted(rows))


if __name__=='__main__':
    bake()
