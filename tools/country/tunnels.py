"""Bake the #740 outer tunnel shells; road decks and rails come from their own packs.

Run python tools/country/tunnel19.py <城外/全图> to include atlas patches. Distances are horizontal
arc lengths.  Openings are in map order x (east), y (south), z (altitude).
"""
from pathlib import Path
import csv
import itertools
import json
import math
import sys
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "game/terrain/tunnels"
DOC = ROOT / "docs/design/godot3d/homes/tunnels"
POWER = set("横贯线 南环线 小叶线 旧城线 海边线 半岛线 眠风环线".split())


def lengths(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.asarray(p)[:, :2], axis=0), axis=1))]


def sample(p, s, station):
    return np.stack([np.interp(station, s, col) for col in np.transpose(p)], axis=-1)


def section(p, a, b):
    s = lengths(p)
    stations = np.r_[a, s[(s>a+.125) & (s<b-.125)], b]
    return sample(p, s, stations)


def endpoints(row, key):
    return np.array([[d['x'], d['y'], d[key]] for d in row["洞口"]])


class Run:
    def __init__(self, key, line, points, half, kind, extra=False):
        self.key, self.line, self.half, self.kind = key, line, half, kind
        self.extra = extra
        self.points = np.array(points, float)
        self.s = lengths(self.points)
        self.length = self.s[-1]
        self.ends = [True, True]
        self.exclusions = []
        self.wings = [[True, True], [True, True]]
        self.shoulders = [[2.4, 2.4], [2.4, 2.4]]
        self.joins = []
        self.register = []
        self.power = line in POWER
        self.clear = 6.4 if kind == 'rail' else 5.5
        self.rib = 2.6 if kind == 'rail' else 1.42

    def frame(self, s):
        p = sample(self.points, self.s, s)
        tangent = sample(self.points, self.s, np.asarray(s)+2) - sample(self.points, self.s, np.asarray(s)-2)
        unit = tangent[..., :2] / np.linalg.norm(tangent[..., :2], axis=-1, keepdims=True)
        return p, unit

    def mouth(self, i, cut=False):
        xyz, axis = self.frame(self.length*i)
        if not cut and self.register:
            heading = math.radians(self.register[i]['朝外的方向'])
            return xyz,np.array([math.cos(heading), math.sin(heading)])
        return xyz, axis if i else -axis


def apron(r, profile, segment, roads):
    """Keep design stations as references; add short cut-and-cover approaches
    on the same alignment where there is less than 7 m cover at the portal."""
    for end, row in enumerate(list(r.register)):
        if row['里面8米处山坡高'] - row['路面高'] >= 7:
            continue
        ext = min(6., max(2., 7.-row['里面8米处山坡高']+row['路面高']))
        road = profile['线形']
        distance = lengths(road)
        station = segment['止'] if end else segment['起']
        if end and station+ext > distance[-1]:
            # The north end of 2543 continues along 1701, in reverse map order.
            road = roads[1701]['线形'][::-1]
            assert np.linalg.norm(np.array(road[0])[:2]-r.points[-1,:2]) < .05
            distance = lengths(road)
            station = 0.
        p = sample(road, distance, station+ext*(1 if end else -1))
        q = r.points[-1 if end else 0]
        r.points = np.vstack([r.points,p]) if end else np.vstack([p,r.points])
        heading = math.degrees(math.atan2(p[1]-q[1], p[0]-q[0]))
        if r.key=='D19' and not end:
            # The approach already turns directly outside this portal. Keep
            # the registered arch normal while extending the road below it.
            continue
        r.register[end] = dict(row,朝外的方向=heading)
    r.s = lengths(r.points)
    r.length = r.s[-1]


def read_runs(src):
    def read(file):
        return json.loads((src/file).read_bytes())
    guide = read("隧道.json")
    profiles = [r['线形'] for r in read("铁路高度.json")['铁路分段'] if r['图层'] == -1]
    for row, line in zip(guide['铁路隧道'], profiles, strict=True):
        np.testing.assert_allclose(endpoints(row,'轨面高'), np.array(line)[[0,-1]], atol=.03)
    runs = []
    for i, row in enumerate(guide["铁路隧道"], 1):
        if i in (2,26,27):
            continue
        p = np.asarray(profiles[i-1], float)
        half = 2.6
        key = f'R{i:02}'
        if i == 1:
            # Two passing tracks 4.5 m apart cannot have 5.2 m wide
            # independent barrels. A single vault serves both tracks.
            key = 'R01+02'
            q = np.asarray(profiles[1])
            mid = (p[0,1] + q[0,1])/2
            xs = np.unique(np.r_[p[:,0],q[:,0]])
            p = np.column_stack((xs, np.full_like(xs, mid),
                                 np.maximum(np.interp(xs,p[:,0],p[:,2]),np.interp(xs,q[:,0],q[:,2]))))
            half = 4.94
        if i == 25:
            # Do not put vertical masonry walls inside the underwater section.
            key = 'R25+26+27'
            p = np.vstack([p,profiles[25][1:],profiles[26][1:]])
        runs.append(Run(key,row['线'],p,half,'rail'))
        if i==25:
            runs[-1].register=[row['洞口'][0],guide['铁路隧道'][-1]['洞口'][1]]
        elif i!=1:
            runs[-1].register=row['洞口']
    # Two south-ring branches use the same track as the seaside line
    # through the station approach. Carry the shared bore to the switches.
    rail = {r.key:r for r in runs}
    trunk = rail['R04']
    axis, _ = trunk.frame(np.arange(0,trunk.length,.10))
    nearest = cKDTree(axis[:,:2])
    for key, end in [('R16',1), ('R17',0)]:
        branch = rail[key]
        branch.ends[end] = False
        ss = np.linspace(0,branch.length,int(branch.length*10)+1)
        if end:
            ss = ss[::-1]
        p, _ = branch.frame(ss)
        distance, index = nearest.query(p[:,:2])
        j = np.flatnonzero(distance > 5.20)[0]
        branch.exclusions.append(sorted((ss[0],ss[j])))
        # The common chamber widens towards the separating track.
        start = np.flatnonzero(distance[:j] > .38)[0]
        ts = index[start:j+1]/10
        point, tangent = trunk.frame(ts)
        lateral = np.sum((p[start:j+1,:2]-point[:,:2])*tangent[:,::-1]*[-1,1],axis=1)
        order = np.argsort(ts)
        trunk.joins.append((ts[order],lateral[order]))
    # Every road bore, including district interiors, has a registered portal pair.
    roads = guide['公路隧道']
    known = [endpoints(r,'路面高') for r in roads]
    seen = set()
    network = read('道路高度.json')['道路']
    for i,r in enumerate(network):
        for sub in r['分段']:
            if sub['位置'] != '隧道里':
                continue
            p = section(r['线形'],sub['起'],sub['止'])
            err = np.linalg.norm(known-p[[0,-1]],axis=(1,2))
            idx = int(err.argmin())
            extra = err[idx] > .3
            if not extra:
                assert idx not in seen
                seen.add(idx)
                p[[0,-1]]=known[idx]
            key = f'P{i}-{sub["起"]}' if extra else f'D{idx+1:02}'
            half = r['宽']/2 + r['人行道宽'] + .6
            runs.append(Run(key,r['名字'] or '乡道',p,half,'road',extra))
            if not extra:
                runs[-1].register=roads[idx]['洞口']
                if i in (1987,1992,2505,2543):
                    apron(runs[-1],r,sub,network)
    assert len(seen)==len(roads)
    h = read('高速.json')
    for i,row in enumerate(guide['高速隧道'],1):
        a,b = row['从'],row['到']
        s = lengths(h['中线'])
        st = np.unique(np.r_[a,b,s[(s>a+.2)&(s<b-.2)],np.arange(math.ceil(a/100)*100,b,100)])
        z = h['每100米的路面高度']
        p = np.column_stack((sample(h['中线'],s,st), np.interp(st,np.arange(len(z))*100,z)))
        assert np.linalg.norm(p[[0,-1]]-endpoints(row,'路面高'),axis=1).max()<.45
        runs.append(Run(f'H{i:02}','高速',p,12.9,'motorway'))
        runs[-1].register=row['洞口']
    # Two branch portals under 8 m apart share a central jamb.
    mouths = [(r,i,*r.mouth(i)) for r in runs for i in range(2) if r.ends[i]]
    for (a,i,p,t),(b,j,q,u) in itertools.combinations(mouths,2):
        if np.linalg.norm(p[:2]-q[:2])>=8 or t@u<.6:
            continue
        for r,k,x,y,d in [(a,i,p,q,t),(b,j,q,p,u)]:
            shift = (y[:2]-x[:2]) @ (d[::-1]*[-1,1])
            side = int(shift>0)
            r.shoulders[k][side] = max(.35,abs(shift)*.50-r.half+.04)
            r.wings[k][side] = False
    return runs


def save_json(folder, name, data):
    (folder/name).write_bytes((json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode())


def masks(runs):
    cuts, bore = [], []
    for r in runs:
        for end in range(2):
            if r.ends[end]:
                p,u = r.mouth(end,cut=True)
                cuts.append(np.round([*p,*u,r.half],6).tolist())
        p,_ = r.frame(np.linspace(0,r.length,int(math.ceil(r.length/3))+1))
        bore.append(np.round(np.column_stack((p,np.full(len(p),r.half))),3).tolist())
    save_json(OUT,'cuts.json',cuts)
    save_json(OUT,'bore.json',bore)
    print(len(runs),'shells',len(cuts),'portals')

# Palette uses sRGB bytes. The fourth channel encodes small self-lit fixtures.
def color(hexcode, light=1., glow=0):
    return (*(min(255,max(0,round(int(hexcode[i:i+2],16)*light))) for i in (0,2,4)),glow)


class Mesh:
    def __init__(self):
        self.faces=[]
        self.colors=[]

    def q(self, a,b,c,d, rgb):
        self.faces.append((a,b,c,d))
        self.colors.append(rgb)

    def tube(self, a,b,r,rgb):
        x,y,z = a
        u,v,h = b
        for i in range(4):
            j,k = [(r,0),(0,r),(-r,0),(0,-r),(r,0)][i:i+2]
            # Circumscribed diamonds around the hanging contact wire,
            # with a local frame chosen to avoid a parallel normal.
            if abs(x-u)>abs(y-v):
                self.q((x,y+j[0],z+j[1]),(x,y+k[0],z+k[1]),
                       (u,v+k[0],h+k[1]),(u,v+j[0],h+j[1]),rgb)
            else:
                self.q((x+j[0],y,z+j[1]),(x+k[0],y,z+k[1]),
                       (u+k[0],v,h+k[1]),(u+j[0],v,h+j[1]),rgb)

    def pack(self):
        # One independently compressed block per 384 m cell. Keep a single
        # file on disk, seeking only the nearby blocks while travelling.
        xyz=np.asarray(self.faces,dtype='<f4')[:,:,[0,2,1]]
        assert np.isfinite(xyz).all()
        rgb=np.array(self.colors,dtype='u1')
        tri=xyz[:,[0,1,2,0,2,3]].reshape(-1,3,3)
        # Godot uses clockwise front faces. Shader flips back normals.
        n=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0])
        mag=np.linalg.norm(n,axis=1)
        good=mag>1e-7
        n=np.rint(127*n[good]/mag[good,None]).astype('i1')
        tri=tri[good]
        rgb=np.repeat(rgb,2,axis=0)[good]
        cells=np.floor(tri.mean(axis=1)[:,[0,2]]/384).astype(int)
        keys=cells[:,0]+cells[:,1]*256
        order=keys.argsort(kind='stable')
        parts=[]
        with (OUT/'stone.bin').open('wb') as fp:
            for idx in np.split(order,np.flatnonzero(np.diff(keys[order]))+1):
                vertices=tri[idx]
                normals=np.repeat(n[idx],3,axis=0).astype('<f4')/127
                colors=np.repeat(rgb[idx],3,axis=0).astype('<f4')/255
                raw=vertices.tobytes()+normals.tobytes()+colors.tobytes()
                block=zlib.compress(raw,6)
                low,high=vertices.min(axis=(0,1)),vertices.max(axis=(0,1))
                parts.append([fp.tell(),len(block),len(vertices)*3,
                              *np.round(low.astype(float),3),*np.round(high.astype(float),3)])
                fp.write(block)
            assert fp.tell()<45_000_000
            print(len(tri),'triangles',len(parts),'blocks',fp.tell(),'bytes')
        save_json(OUT,'blocks.json',parts)


def local(p,axis):
    x,y,z=p
    a,b=axis
    def coord(side,along,up):
        return (x+a*along-b*side,y+b*along+a*side,z+up)
    return coord


def box(m, f, left, right, back, front, low, high, rgb):
    ring=[(left,back),(right,back),(right,front),(left,front)]
    m.q(*(f(x,y,high) for x,y in ring),rgb)
    m.q(*(f(x,y,low) for x,y in ring[::-1]),rgb)
    for (x,y),(a,b) in zip(ring,ring[1:]+ring[:1]):
        m.q(f(x,y,low),f(a,b,low),f(a,b,high),f(x,y,high),rgb)


def vault(l,r,h,spring):
    c=(r+l)*.5
    a=(r-l)*.5
    return [(c-a*math.cos(t*math.pi/16),spring+(h-spring)*math.sin(t*math.pi/16))
            for t in range(17)]


def stonework(m, run, end, l,r, wing_left,wing_right, seed):
    p,axis=run.mouth(end)
    f=local(p,axis)
    body,trim={
        '北岸线':('8e9488','b1b5a6'), '海边线':('cdbc9b','e4d8bd'),
        '半岛线':('cdbc9b','e4d8bd'), '眠风环线':('a9a294','ccc5b4'),
        '雪山公路':('8f9198','b3b5ba'), '高速':('b0a999','d4cfbe'),
    }.get(run.line,('cfc8ba','d9d2c4'))
    h=run.clear
    top=h+1.2
    spring=h-run.rib
    arch=vault(l,r,h,spring)
    base=color(body,.88)
    for (x,z),(xx,zz) in zip(arch,arch[1:]):
        m.q(f(x,0,z),f(xx,0,zz),f(xx,0,top),f(x,0,top),base)
    # The invert keys into the track / roadway on both sides of the cut.
    slab=-.66 if run.kind=='rail' else (-1.33 if run.key=='D19' and end==0 else -.34)
    reach=5.10
    inside,_=run.frame(4. if end==0 else run.length-4.)
    rise=np.clip((p[2]-inside[2])/4.,-.11,.11)
    nose=slab+min(0.,rise)*reach-.15
    footing=[f(l-.85,-.23,slab),f(r+.85,-.23,slab),
             f(r+1.45,reach,nose),f(l-1.45,reach,nose)]
    m.q(*footing,color('897965'))
    for a,b in zip(footing,footing[1:]+footing[:1]):
        x,y,z=a
        xx,yy,zz=b
        m.q(a,b,(xx,yy,zz-2.),(x,y,z-2.),color('685f52'))
    # Jamb stones, staggered coping, cut-stone ring and slightly projecting key.
    for side,(sign,x,wing) in enumerate(((-1,l,wing_left),(1,r,wing_right))):
        width=run.shoulders[end][side] if wing else 1.
        outer=x+sign*width
        box(m,f,x,outer,-.68,-.006,-1.7,top,base)
        for j,z in enumerate(np.arange(-.60,top-.10,.47)):
            depth=.035+.016*seed.random()
            seam=sign*min(width,.87+.42*(j%2))
            col=color(body,seed.uniform(.94,1.035))
            box(m,f,x,x+seam,-.012,depth,z,min(z+.453,top),col)
            if abs(seam)<width:
                box(m,f,x+seam+.018*sign,outer,-.01,depth,z,min(z+.453,top),
                    color(body,seed.uniform(.94,1.035)))
        for z in np.arange(-.8,spring,.53):
            box(m,f,x,x+sign*.435,.01,.213,z,min(z+.517,spring),color(trim,seed.uniform(.94,1.03)))
        box(m,f,x,x+sign*.60,.02,.29,spring-.125,spring+.045,color(trim))
        if not wing or not run.wings[end][side]:
            continue
        # Shoulder lights sit above the refuge height, with a cast-metal
        # hood and inset amber panes. Keep the shared pier uncluttered.
        metal=color('465954')
        anchor=x+sign*1.04
        if width>1.55:
            box(m,f,anchor-.112,anchor+.112,.04,.155,2.62,3.14,metal)
            box(m,f,anchor-.168,anchor+.168,.125,.44,3.05,3.15,metal)
            box(m,f,anchor-.123,anchor+.123,.175,.391,2.72,3.05,color('f4c980',1,76))
            box(m,f,anchor-.148,anchor+.148,.157,.412,2.67,2.72,metal)
            for dx in [-.12,.12]:
                box(m,f,anchor+dx-.013,anchor+dx+.013,.37,.405,2.72,3.05,metal)
        if run.line in ('眠风环线','北岸线','海边线','半岛线'):
            for j in range(7):
                u=x+sign*(.55+j*.24)
                n=2+((j+side*3)%5) if run.line=='眠风环线' else 2
                for k in range(n):
                    z=top-.05-k*.135 if run.line=='眠风环线' else .24+k*.10
                    v=u+.07*math.sin(k*4+j)
                    m.q(f(v-.13,.19,z),f(v,.275,z-.24),f(v+.115,.18,z-.06),f(v,.14,z+.07),
                        color('687b4c' if j%2==0 else '526d4e'))
        # A raised base band keeps weathering at the foot of the pier.
        box(m,f,x,outer,.022,.18,-.43,.26,color(body,.78))
        box(m,f,x,outer,.038,.22,.26,.34,color(trim,.84))
        # Splayed abutment, 45 degrees to the cut. Avoid the neighbouring
        # tracks where the route register places several bores side-by-side.
        w=1.08 if run.key in ('R01+02','R03','R25+26+27') else 4.15
        foot=outer-sign*.41
        for i in range(7):
            a,b=i/7*w,(i+1)/7*w
            lo,hi=top-.18-(i/7)*(top-.95),top-.18-((i+1)/7)*(top-.95)
            def pt(u,off,z):
                return f(foot+sign*(u+off),u,z)
            for j in (0,.41):
                m.q(pt(a,j,-1.5),pt(b,j,-1.5),pt(b,j,hi),pt(a,j,lo),color(body,.88+.05*(i%2)))
                m.q(pt(a,j,lo),pt(b,j,hi),pt(b,j,hi+.16),pt(a,j,lo+.16),color(trim))
            m.q(pt(a,0,lo+.16),pt(b,0,hi+.16),pt(b,.41,hi+.16),pt(a,.41,lo+.16),color(trim))
            if i==6:m.q(pt(b,0,-1.5),pt(b,.41,-1.5),pt(b,.41,hi+.16),pt(b,0,hi+.16),base)
    c=(l+r)*.5
    def wedge(angle,rise,d):
        return f(c-((r-l)*.5+rise)*math.cos(angle),d,spring+(run.rib+rise)*math.sin(angle))
    for j in range(17):
        a,b=math.pi*j/17+.002,math.pi*(j+1)/17-.002
        thick=.61 if j==8 else .435
        d=.31 if j==8 else .21
        tone=color(trim,seed.uniform(.94,1.04))
        corners=[(a,0),(b,0),(b,thick),(a,thick)]
        m.q(*(wedge(x,z,d) for x,z in corners),tone)
        for v,w in zip(corners,corners[1:]+corners[:1]):
            m.q(wedge(*v,0),wedge(*w,0),wedge(*w,d),wedge(*v,d),color(trim,.83))
    a=l-(run.shoulders[end][0] if wing_left else 1)
    b=r+(run.shoulders[end][1] if wing_right else 1)
    box(m,f,a-.14,b+.14,-.74,.32,top-.21,top,color(trim))
    box(m,f,a-.05,b+.05,-.65,.17,top-.32,top-.24,color(body))


def high_cut(m, r, end, terrain, seed):
    """Weathered rock benches behind the coping where a deep cutting
    reaches the mouth. The folded faces fill the gap above the crown."""
    p,d=r.mouth(end)
    f=local(p,d)
    width=r.half+2.15
    xs=np.linspace(-width,width,int(width*1.85)+1)
    back=np.array([f(x,-2.0,0)[:2] for x in xs])
    ground=map_coordinates(terrain,[(back[:,1]-3)/6,(back[:,0]-3)/6],order=1,mode='nearest')-p[2]
    sill=r.clear+1.10
    if max(ground)<sill+.65:return
    # Keep the lip behind the lintel. Narrow the upper benches into the slope.
    base=np.full(len(xs),sill-.38)
    top=np.maximum(ground+.30,sill+.3)
    n=math.ceil(max(top-base)/1.55)
    rows=[]
    for j in range(n+1):
        t=j/n
        row=[]
        for k,x in enumerate(xs):
            edge=abs(x)/width
            shift=seed.uniform(-.23,.23) if j else 0
            dz=seed.uniform(-.09,.09) if j else 0
            up=base[k]+(top[k]-base[k])*t
            row.append(f(x+shift,-.21-2.3*t*t-.16*math.sin(k*1.1)-.68*t*edge,up+dz))
        rows.append(row)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in range(len(xs)-1):
            tone=seed.uniform(.98,1.013)*(.92+.11*j/n)
            m.q(a[k],a[k+1],b[k+1],b[k],color('66768a',tone))
        for k in (0,-1):
            x=xs[k]
            m.q(a[k],b[k],f(x,-5.,b[k][2]-p[2]),f(x,-5.,a[k][2]-p[2]),color('65727b'))
    for k in range(len(xs)-1):
        m.q(rows[-1][k],rows[-1][k+1],f(xs[k+1],-5.,top[k+1]-1.2),
            f(xs[k],-5.,top[k]-1.2),color('87965f',seed.uniform(.95,1.06)))


def build(m,r,terrain,seed):
    a,b=0.,r.length
    if r.exclusions:
        if not r.ends[0]:a=r.exclusions[0][1]
        if not r.ends[1]:b=r.exclusions[0][0]
    stairs=r.kind=='rail'
    double=r.kind=='motorway'
    spans=[(-12.90,-1.),(1.,12.90)] if double else [(-r.half,r.half)]
    for i in range(2):
        if not r.ends[i]:continue
        high_cut(m,r,i,terrain,seed)
        for j,(l,h) in enumerate(spans):
            stonework(m,r,i,l,h,j==0,j==len(spans)-1,seed)
    lamps=np.arange(a+10,b-1,20)
    nooks=np.arange(a+20,b-1,40)
    sidings=np.r_[lamps,nooks-.80,nooks+.80]
    base=np.r_[a,b,sidings,np.arange(a+2.,b,2.)]
    ss=np.unique(np.r_[base,r.s[(r.s>a)&(r.s<b)]])
    ss=ss[np.r_[True,np.diff(ss)>.005]]
    ss[-1]=b
    xyz,d=r.frame(ss)
    for i in (0,1):
        if not r.ends[i]:continue
        t=r.mouth(i)[1]*(1 if i else -1)
        blend=np.clip(1.-abs(ss-r.length*i)/5,0.,1.)[:,None]
        d+=(t-d)*blend
    d/=np.linalg.norm(d,axis=1)[:,None]
    frames=[local(p,u) for p,u in zip(xyz,d)]
    h=r.clear
    spring=h-r.rib
    edge=np.zeros((len(ss),2))
    for st,lat in r.joins:
        width=np.interp(ss,st,lat,left=0,right=0)
        edge[:,0]+=np.minimum(0,width)
        edge[:,1]+=np.maximum(0,width)
    # Actual soil profiles. The cover is independent of the visible lining:
    # no backface or exposed vault at shallow cuts above track level.
    side_r=r.half+2.15
    toe=side_r+(2.75 if stairs else 4.2)
    stages=np.array([-toe,-side_r,-r.half,-.70*r.half,0,.70*r.half,r.half,side_r,toe])
    bed=xyz[None,:,:2]+stages[:,None,None]*d[None,:,::-1]*[-1,1]
    heights=map_coordinates(terrain,[(bed[:,:,1]-3)/6,(bed[:,:,0]-3)/6],order=1,mode='nearest')
    cover=np.maximum(h+(1.04 if r.key in ('D18','D19','D20','D21') else .68),heights[4, :] - xyz[:,2]-.12)
    # Only build over shallow stretches, leaving the mountain itself intact.
    cover=np.minimum(h+1.08,cover)
    roof=[]
    for j,f in enumerate(frames):
        ztop=cover[j]
        levels=[0.,ztop-.54,ztop-.27,ztop-.03,ztop+.08,ztop-.03,ztop-.27,ztop-.54,0.]
        points=[]
        for k,w in enumerate(stages):
            if k in (0,8):
                levels[k]=min(ztop-.51,heights[k,j]-xyz[j,2]-.77)
            points.append(f(w+edge[j,int(k>4)],0,levels[k]))
        roof.append(points)
    # Keep soil out of the adjacent bore at the twin junction. The shared
    # shoulder stays above both crowns until the two approaches separate.
    for j,station in enumerate(ss):
        for end,dist in [(0,station),(1,r.length-station)]:
            if dist>32:continue
            for side,has_wing in enumerate(r.wings[end]):
                if has_wing:continue
                toe_id=8 if side==end else 0
                sign=1 if toe_id else -1
                spread=3.86+.065*dist
                roof[j][toe_id]=frames[j](sign*spread,0,h+.54)
                roof[j][7 if toe_id else 1]=frames[j](sign*(spread-.24),0,h+.58)
    for j in range(1,len(ss)):
        if min(abs(ss[j]-a),abs(b-ss[j]))>12 and np.min(heights[2:7,j-1:j+1]-xyz[None,j-1:j+1,2])>h+1.7:
            continue
        # The new district atlas now carries walkable soil across the
        # full crown. Only the first four metres require a separate cap.
        if r.key in ('D18','D19','D20','D21') and min(ss[j-1],b-ss[j])>4.1:
            continue
        for k in range(8):
            tone='77935a' if k in (1,6) else '99af6b' if k not in (0,7) else '84755a'
            if r.line=='雪山公路':tone='d9dedb'
            m.q(roof[j-1][k],roof[j-1][k+1],roof[j][k+1],roof[j][k],color(tone,seed.uniform(.99,1.012)))
    for l,u in spans:
        rings=[[f(x,0,z) for x,z in vault(l+edge[k,0],u+edge[k,1],h,spring)]
               for k,f in enumerate(frames)]
        # Expand the crown above both axes as a turnout separates. Stop
        # the outside wall at the nose instead of drawing a diagonal wall
        # across the branching track at the abrupt change in width.
        jumps=np.abs(np.diff(edge,axis=0))>3
        for k in np.flatnonzero(np.max(abs(edge),axis=1)>1.0):
            shape=vault(l+edge[k,0],u+edge[k,1],h,spring)
            for n,(x,z) in enumerate(shape):
                if 0<n<16:
                    rings[k][n]=frames[k](x,0,max(z,h-.58))
        for j,(first,last) in enumerate(zip(frames,frames[1:])):
            mid=(ss[j]+ss[j+1])*.5
            near=min(mid-a if r.ends[0] else 100,b-mid if r.ends[1] else 100)
            light=.56+.40*math.exp(-near/9)+.18*math.exp(-((mid-a)%20-10)**2/8)
            wall=color('7d776b',light)
            # Structural invert under the ballast / surfaced carriageway.
            # An access recess has its own bottom slab at walkway level.
            under=-.69 if stairs else (-.54 if r.key=='D21' else -.17)
            if r.key=='D18':
                # The 7.2 m lane has a continuous 3 m walk on each side.
                for sign in (1.,-1.):
                    x=3.52*sign
                    y=r.half*sign
                    m.q(first(x,0,.174),last(x,0,.174),last(y,0,.174),first(y,0,.174),color('b5b1a7',light))
                    m.q(first(x,0,-.20),last(x,0,-.20),last(x,0,.174),first(x,0,.174),color('928d81',light))
                    for station in (first,last):
                        if station==frames[0] or station==frames[-1]:
                            m.q(station(x,0,.174),station(y,0,.174),station(y,0,-.2),station(x,0,-.2),color('928d81',light))
            m.q(first(l+edge[j,0],0,under),first(u+edge[j,1],0,under),
                last(u+edge[j+1,1],0,under),last(l+edge[j+1,0],0,under),color('584e41',light))
            for k in range(16):
                if (k==0 and jumps[j,0]) or (k==15 and jumps[j,1]):continue
                m.q(rings[j][k],rings[j][k+1],rings[j+1][k+1],rings[j+1][k],wall)
            if r.power:
                m.tube(first(0,0,5.10),last(0,0,5.10),.022,color('625947'))
            for side,x in enumerate((l,u)):
                if jumps[j,side]:continue
                sign=side*2-1
                v=x+edge[j,side]
                w=x+edge[j+1,side]
                niche=bool(len(nooks)) and np.min(abs(nooks-mid))<.80
                if double and abs(x)<2:niche=False
                if niche:
                    # Full cut-out in the wall, with stone floor, back,
                    # jambs and lintel. No dark decals over a flat surface.
                    t=v+sign*.80
                    y=w+sign*.80
                    m.q(first(t,0,0),last(y,0,0),last(y,0,2.1),first(t,0,2.1),color('393832'))
                    m.q(first(v,0,-1.5),last(w,0,-1.5),last(w,0,0),first(v,0,0),wall)
                    for height in (0,2.10):
                        m.q(first(t,0,height),last(y,0,height),last(w,0,height),first(v,0,height),wall)
                    for f,inside,outside,station in [(first,v,t,ss[j]),(last,w,y,ss[j+1])]:
                        if np.min(abs(abs(nooks-station)-.8))<.006:
                            m.q(f(inside,0,0),f(inside,0,2.1),f(outside,0,2.1),f(outside,0,0),wall)
                low=2.1 if niche else -1.5
                m.q(first(v,0,low),last(w,0,low),last(w,0,spring),first(v,0,spring),wall)
                # Low shoulder covers the cut between the road/ballast and wall.
                inset=.68 if stairs else (.98 if r.key=='D21' else .64)
                z=-.45 if stairs else (-.28 if r.key=='D21' else -.065)
                m.q(first(v,0,z),last(w,0,z),last(w-inset*sign,0,z),first(v-inset*sign,0,z),wall)
        for i,s in enumerate(lamps):
            j=np.argmin(abs(ss-s))
            f=frames[j]
            side=(i%2)
            x=(l if side==0 else u)+edge[j,side]
            sign=1-side*2
            box(m,f,x,x+.16*sign,-.32,.32,2.75,3.12,color('51483d'))
            box(m,f,x+.13*sign,x+.21*sign,-.26,.26,2.78,3.03,color('ffdf9b',1,255))
            if r.power:box(m,f,-.028,.028,-.04,.04,5.11,6.42,color('5f594c'))
    return [r.key,r.line,round(a,3),round(b,3),len(spans),sum(r.ends),round(r.half*2,2),
            len(lamps)*len(spans),len(nooks)*2,round(b-a,2) if r.power else 0,r.extra]



def clearance(runs):
    """Check cabin/window space against the emitted triangle buffers.

    Samples triangle corners and centres against track, road and carriageway
    centrelines. This catches a shoulder spilling into the adjacent tunnel or
    the side of a widening sleeve cutting back through the diverging branch.
    """
    raw=(OUT/'stone.bin').read_bytes()
    tris=[]
    for offset,n,verts,*box in json.loads((OUT/'blocks.json').read_bytes()):
        data=zlib.decompress(raw[offset:offset+n])
        assert len(data)==verts*40
        tris.append(np.frombuffer(data,'<f4',count=verts*3).reshape(-1,3,3)[:,:,[0,2,1]])
    triangles=np.concatenate(tris)
    lanes=[]
    for r in runs:
        ss=np.linspace(0,r.length,math.ceil(r.length/.5)+1)
        p,d=r.frame(ss)
        sides={'motorway':[-6.6,6.6], 'rail':[0], 'road':[-r.half*.36,r.half*.36]}[r.kind]
        if r.key=='R01+02':sides=[-2.3,2.3]
        for lane in sides:
            lanes.append(np.column_stack((p[:,:2]+lane*d[:,::-1]*[-1,1],p[:,2])))
    path=np.concatenate(lanes)
    tree=cKDTree(path[:,:2])
    failed=[]
    for chunk in np.array_split(triangles,16):
        points=np.concatenate((chunk,chunk.mean(1)[:,None,:]),axis=1).reshape(-1,3)
        dist,index=tree.query(points[:,:2])
        dz=points[:,2]-path[index,2]
        failed.extend(points[(dz>.5)&(dz<4.35)&(dist<1.45)])
    print(len(path),'probes',len(failed),'inside clearance')
    if failed:raise ValueError(failed[:3])


def main(src):
    if not (src/'隧道.json').is_file():src=src/'城外/全图'
    OUT.mkdir(exist_ok=True,parents=True)
    DOC.mkdir(exist_ok=True,parents=True)
    runs=read_runs(src)
    masks(runs)
    terrain=np.asarray(Image.open(src/'高度图_16位.png'),float)/50.-200
    mesh=Mesh()
    seed=np.random.default_rng(740)
    report=[build(mesh,r,terrain,seed) for r in runs]
    mesh.pack()
    clearance(runs)
    with (DOC/'routes.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow('编号 线路 自米 至米 孔数 两端洞口数 总宽米 小灯数 凹洞数 接触线米 仅分段列出'.split())
        writer.writerows(report)
    with (DOC/'portals.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow('编号 线路 端 东 南 路轨面高 朝外度 净宽米 洞内8米原地面米 仅分段列出'.split())
        for r in runs:
            for i in (0,1):
                if not r.ends[i]:continue
                p,u=r.mouth(i)
                q,_=r.frame(8 if i==0 else r.length-8)
                z=map_coordinates(terrain,np.array([[(q[1]-3)/6],[(q[0]-3)/6]]),order=1)[0]
                writer.writerow([r.key,r.line,i,*np.round(p,3),round(math.degrees(math.atan2(u[1],u[0]))%360,2),
                                 round(r.half*2,2),round(z,2),r.extra])


if __name__=='__main__':
    main(Path(sys.argv[1]))
