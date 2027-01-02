"""Rebake the three aboveground station interchanges for PR 740.
Run from repository root; source assets stay untouched. Desktop terrain uses
local u (right), v (platform side), h (above the station datum), in metres.
"""
import json
import math
import pathlib
import struct
import subprocess
import zlib

import numpy as np

TARGET = pathlib.Path("game/terrain/places")
TOWNS = ["旧城区", "海边小镇", "灯河港"]
NAMES = ["oldcity", "coast", "fogport"]
INK, LEAF, OAK, STONE, WARM = "3e5559", "58817a", "ad704c", "d4c8b2", "eee0c8"


def read(name):
    ref = "3a7682874b605620a896ab9edbf5096bc9ea3996:docs/design/world/codex/" + name
    return json.loads(subprocess.check_output(["git", "-c", "gc.auto=0", "show", ref]).decode("utf-8-sig"))


def packet(data):
    z = zlib.compress(data, 9)
    return struct.pack("<II", len(data), len(z)) + z


def block(f):
    size, n = struct.unpack("<II", f.read(8))
    data = zlib.decompress(f.read(n))
    assert len(data) == size
    return data


def restore_room():
    # 91 was authored together with a platform skin at -7 cm. Its six
    # collision triangles overlap the graded replacement at the track.
    with pathlib.Path("game/town/interior_data/oldcity.bin").open("rb") as f:
        n, = struct.unpack("<I", f.read(4))
        info = next(t for t in json.loads(f.read(n)) if t[0] == "91")
        f.seek(info[8], 1)
        buf = zlib.decompress(f.read(info[9]))
    n, = struct.unpack("<I", buf[:4])
    cfg = json.loads(buf[4:n + 4])
    assert cfg[0] == [180, 146, 6300, 0, 0]
    assert np.allclose(np.frombuffer(buf[-480:], "<f4").reshape(6, 20)[:, 7], -.07)
    cfg[0][2] -= 6
    cfg[1] = [x for x in cfg[1] if not (len(x) == 2 and x[0] == 2 and x[1] >= 6294)]
    head = json.dumps(cfg, separators=(",", ":")).encode()
    from old_terminal import open_vault
    return open_vault(struct.pack("<I", len(head)) + head + buf[n + 4:-480])


class Hall:
    def __init__(self, i, edges):
        self.slug = NAMES[i]
        town = read(TOWNS[i] + "/房子设计/大房子/大房子.json")
        self.scheme = next(b for b in town if b["编号"] == [91, 57, 201][i])
        p = self.scheme["位置"]
        x, z = p["门面正中"]
        self.origin = np.array([x, p["一楼地板海拔"], z])
        u, v = p["往右"], p["往屋里"]
        self.basis = np.array([[u[0], 0, u[1]], [v[0], 0, v[1]], [0., 1., 0.]])
        self.edges = {}
        self.faces = []
        self.paint = []
        for row in edges:
            key = row["月台"]
            if key not in [(9, 10, 11), (7, 8), (18, 19)][i]:
                continue
            uvh = (np.array(row["边"])[:, [0, 2, 1]] - self.origin) @ self.basis.T
            assert np.all(np.diff(uvh[:, 0]) > 0)
            self.edges.setdefault(key, []).append(uvh)

    def floor(self, key, u, v):
        # Crossfall interpolates both surveyed edges on an island platform.
        values = sorted((np.interp(u, e[:, 0], e[:, 1]), np.interp(u, e[:, 0], e[:, 2]))
                        for e in self.edges[key])
        return float(np.interp(v, *zip(*values)))

    def tri(self, a, b, c, col):
        self.faces.append((a, b, c))
        self.paint.append(col)

    def quad(self, a, b, c, d, col):
        self.tri(a, b, c, col)
        self.tri(c, d, a, col)

    def solid(self, lower, upper, col):
        self.quad(*lower, col)
        self.quad(*upper[::-1], col)
        for i in range(4):
            self.quad(lower[i - 1], upper[i - 1], upper[i], lower[i], col)

    def slab(self, x, y, r, s, low, high, col):
        assert x < r and y < s and low < high
        self.solid([(x,y,low),(r,y,low),(r,s,low),(x,s,low)],
                   [(x,y,high),(r,y,high),(r,s,high),(x,s,high)], col)

    def beam(self, a, b, width, height, col):
        a, b = np.array(a), np.array(b)
        d = b - a
        e = np.array([-d[1], d[0], 0]) * (.5 * width / np.linalg.norm(d[:2]))
        up = np.array([0, 0, .5 * height])
        q = np.array([a - e, b - e, b + e, a + e])
        self.solid(q - up, q + up, col)

    def rail(self, a, b, height=1.1, col=LEAF):
        a, b = np.asarray(a), np.asarray(b)
        length = np.linalg.norm((b-a)[:2])
        for pos in np.linspace(.02 / length, 1 - .02 / length, math.ceil(length / 1.85)+1):
            x, y, h = a + pos * (b-a)
            self.slab(x-.033, y-.033, x+.033, y+.033, h-.035, h+height-.02, col)
            self.slab(x-.059, y-.059, x+.059, y+.059, h-.025, h+.105, INK)
        for t in (.31, .69, 1):
            offset = (0, 0, height*t)
            self.beam(a+offset, b+offset, .082 if t == 1 else .035, .062 if t == 1 else .035,
                      OAK if t == 1 else col)

    def steps(self, a, b, width, n, rails=True):
        a, b = np.asarray(a), np.asarray(b)
        d = (b-a) / n
        assert 0 < d[2] < .2 and np.linalg.norm(d[:2]) >= .27
        for i in range(n):
            left = a + i*d + [0,0,d[2]-.105]
            right = b - (n-i-1)*d - [0,0,.105]
            self.beam(left,right,width,.21,STONE if i%4 else "cec1ab")
            self.beam(left+[0,0,.104], left+d*[.13,.13,0]+[0,0,.104], width-.02, .015, WARM)
        if rails:
            for side in (-.5, .5):
                lateral = side*(width-.09)*np.array([-d[1],d[0],0])/np.linalg.norm(d[:2])
                self.rail(a+lateral,b+lateral)
                self.beam(a+lateral-[0,0,.095],b+lateral-[0,0,.095],.126,.26,INK)

    def bridge(self, numbers, level, glass=None):
        flights = [o["范围"] for o in self.scheme["外面的东西"] if o["东西"] == "露天直跑楼梯"]
        first, last = flights[0], flights[-1]
        x, y, r, s = next(o["范围"] for o in self.scheme["外面的东西"] if o["东西"]=="方块"
                          and abs(o["范围"][0]-first[2])<.01 and o["范围"][1] < first[1]
                          and o["范围"][3] > last[3])
        a = self.floor(numbers[0], first[0], (first[1]+first[3])*.5)
        if level is None:
            level = a+4.5
        self.slab(x,y,r,s,level-.24,level,"bc966f")
        self.rail((x,y,level),(r,y,level))
        self.rail((x,s,level),(r,s,level))
        self.rail((r,y,level),(r,s,level))
        for u in (x+.14, r-.14):
            self.slab(u-.085,y,u+.085,s,level-.49,level-.23,INK)
        for plane in self.scheme["外面的东西"]:
            if plane["东西"] != "斜面" or min(p[0] for p in plane["点"]) < 35:
                continue
            top = np.array(plane["点"])
            if np.cross(top[1]-top[0], top[2]-top[0])[2]<0:
                top = top[::-1]
            if glass is None:
                self.solid(top-[0,0,.112],top,plane["料"][-6:])
            else:
                # Old Town visual reference. Retain both surveyed slopes,
                # admit light between glazing bars like the stair canopies.
                glass.quad(*top,"c8f2f1")
                for start,end in ((0,3),(1,2)):
                    self.beam(top[start],top[end],.108,.123,LEAF)
                for t in (.33,.67):
                    self.beam(top[0]*(1-t)+top[3]*t,top[1]*(1-t)+top[2]*t,.046,.067,LEAF)
                if top[0,0]<top[3,0]:
                    self.beam(top[3],top[2],.13,.14,LEAF)
            self.beam(top[0],top[1],.102,.115,INK)
            for v in np.arange(y+.35,s-.05,2.15):
                xx = top[0,0] if top[0,2]<top[2,2] else top[2,0]
                self.beam((xx,v,top[:,2].min()),((x+r)/2,v,top[:,2].max()),.058,.047,WARM)
        for u in [r-.058, x+.058]:
            for v in np.linspace(y+.06,s-.06,math.ceil((s-y)/4)+1):
                if u < x+.1 and any(a-.2<v<b+.2 for _,a,_,b in flights):
                    continue
                self.slab(u-.054,v-.054,u+.054,v+.054,level,level+2.4,INK)
        for number, (start,lo,end,hi) in zip(numbers,flights,strict=True):
            v = (lo+hi)/2
            h = self.floor(number,start,v)
            n = math.ceil((level-h)/.181)
            self.steps((start,v,h),(end,v,level),hi-lo,n)
            print(self.slug,number,"bridge",start,v,"height",round(h+self.origin[1],3),
                  "steps",n,"rise",round(level-h,3))
            self.rail((x,y,level),(x,lo,level))
            y = hi
            for u in (x+.2,r-.2):
                p = self.floor(number,u,v)
                self.slab(u-.127,v-.13,u+.127,v+.13,p-.09,level-.43,LEAF)
                self.slab(u-.225,v-.225,u+.225,v+.225,p-.095,p+.42,INK)
                for sign in (-1,1):
                    self.beam((u,v,level-1.48),(u,v+sign*1.45,level-.42),.13,.16,LEAF)
        self.rail((x,y,level),(x,s,level))

    def bake(self):
        p = np.asarray(self.faces) @ self.basis + self.origin
        n = np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])
        length = np.linalg.norm(n,axis=1)
        assert length.min() > .000001
        n = n / length[:,None]
        c = np.frombuffer(bytes.fromhex("ff".join(self.paint)+"ff"),np.uint8).reshape(-1,4)/255.
        channels = [p.reshape(-1,3), n.repeat(3,axis=0), c.repeat(3,axis=0)]
        if self.slug == "coast":
            # Keep the clock and the attached cafe wing in their source materials.
            with pathlib.Path("game/town/coast/town_traffic00.bin").open("rb") as f:
                for offset in (351321,565802):
                    f.seek(offset)
                    src = [np.frombuffer(block(f),"<f4").reshape(-1,3,w) for w in (3,3,4)]
                    uvh = (src[0]-self.origin) @ self.basis.T
                    keep = (uvh[:,:,0].mean(1)>16.5) & (uvh[:,:,1].max(1)<10.2)
                    keep &= (uvh[:,:,0].min(1)>17.27) | (uvh[:,:,0].max(1)>18.)
                    for j,ch in enumerate(src):
                        channels[j] = np.vstack((channels[j], ch[keep].reshape(-1,ch.shape[2])))
        if self.slug == "coast":
            # Halls and the bridge belong to adjacent streaming cells. Keeping
            # both in the plaza cell makes the bridge lose collision mid-span.
            xyz = channels[0].reshape(-1,3,3)
            uvh = (xyz.mean(1)-self.origin) @ self.basis.T
            split = (uvh[:,0]>27) & (uvh[:,1]>10.3)
            bridge = [ch[split.repeat(3)] for ch in channels]
            channels = [ch[~split.repeat(3)] for ch in channels]
            self.bridge_payload = b"".join(packet(ch.astype("<f4").tobytes()) for ch in bridge)
        if self.slug == "fogport":
            xyz = channels[0].reshape(-1,3,3)
            uvh = (xyz.mean(1)-self.origin) @ self.basis.T
            split = uvh[:,1]<0
            porch = [ch[split.repeat(3)] for ch in channels]
            channels = [ch[~split.repeat(3)] for ch in channels]
            self.porch_payload = b"".join(packet(ch.astype("<f4").tobytes()) for ch in porch)
        return b"".join(packet(ch.astype("<f4").tobytes()) for ch in channels)

    def seating(self, goods, lanes):
        for o in goods:
            if not o.get("型号","").startswith("候车长椅"):
                continue
            x, y, r, s = o["范围"]
            v = (y+s)/2
            if self.slug=="fogport" and abs(x)<2 and v<15:
                # This bench pierced the split stair landing. Place it on the
                # next solid bay, outside the platform route and canopy posts.
                x, r = 6.35, 8.75
            key = min(lanes,key=lambda k: abs(lanes[k]-v))
            h = self.floor(key,(x+r)/2,v)
            sign = 1 if o["背靠"]=="后" else -1
            for u in (x+.28,r-.28):
                for q in (v-.21,v+.21):
                    self.slab(u-.044,q-.035,u+.044,q+.035,h-.075,h+.42,INK)
                self.slab(u-.05,v-.29,u+.05,v+.29,h+.37,h+.416,LEAF)
                self.slab(u-.041,v+sign*.24-.04,u+.041,v+sign*.24+.04,h+.39,h+.9,INK)
            for k in range(4):
                t = v-.266+k*.137
                self.slab(x,t,r,t+.122,h+.415,h+.47, "ad6e46" if k==1 else "be8255")
            t = v+sign*.235
            for k in range(2):
                self.slab(x,t-.035,r,t+.035,h+.578+k*.18,h+.733+k*.18,OAK)


def terminal(h):
    import copy
    glass = copy.copy(h)
    glass.faces, glass.paint = [], []
    h.bridge([9,10,11], None, glass)
    plan = h.scheme["里面"][-1]["站台抬高"]
    # The old hall wings overlap the 1.7 m passage at both ends. Close
    # their door reveals without covering any indoor flooring.
    for x,r,v in [(-48.05,-36.45,11.3),(-36.45,-23.45,12.5),(-23.45,-6.4,11),
                  (-6.4,6.6,11.5),(6.6,23.6,11),(23.6,36.6,12.5)]:
        h.slab(x,v,r,13,-.48,0,STONE)
    h.steps((.1,13,0),(.1,14.8,.9),12.2,6,False)
    # Support the stone risers at each end, no open triangular cavity.
    for i in range(1,6):
        h.slab(-6,13+i*.3,6.2,13+(i+1)*.3,-.22,i*.15-.062,STONE)
    h.beam((6.5,13.8,-.123),(17.3,13.8,.777),1.6,.246,"c4b7a1")
    h.beam((17.3,13.8,.777),(19,13.8,h.floor(9,19,13.8)-.123),1.6,.246,"c4b7a1")
    h.slab(6.2,13,6.5,14.6,-.25,0,STONE)
    h.rail((6.5,14.6,0),(17.3,14.6,.9))
    h.rail((7.9,13,1.4/12),(17.3,13,.9))
    h.rail((-48.05,13,h.floor(9,-48.05,13)),(-6,13,h.floor(9,-6,13)))
    h.rail((17.3,13,.9),(27,13,h.floor(9,27,13)))
    assert plan["坡道"]["范围"]==[6.5,13.,17.3,14.6]
    # Arched train shed on the original footprint. The spring line and
    # crown stay at the design heights. Glazing never enters collision.
    def vault(profile, start, end, count, along=False, grade=0.):
        def point(u, y, z):
            return (y,u,z) if along else (u,y,z+grade*(u-start))
        grid = np.linspace(start, end, count+1)
        for k, ((y,z), (v,w)) in enumerate(zip(profile,profile[1:])):
            for i,u in enumerate(grid):
                h.beam(point(u,y,z), point(u,v,w), .135 if not along else .08,
                       .19 if not along else .08, LEAF)
                if i:
                    x = grid[i-1]
                    glass.quad(point(x,y,z),point(x,v,w),point(u,v,w),point(u,y,z),"c8f2f1")
            if k:
                h.beam(point(start,y,z),point(end,y,z),.06,.068,LEAF)
            if not along and len(profile)>16:
                for u in grid[::2]:
                    h.beam((u,y,z-.62),(u,v,w-.62),.09,.113,INK)
                    h.beam((u,y,z-.59),(u,v,w),.046,.06,LEAF)
    for v in (11.75,47.75):
        for u in np.linspace(-48.05,24.15,13):
            if v<12 and -36.45<u<36.6:
                continue
            z = h.floor(11,u,47.75) if v>12 else 0
            h.slab(u-.133,v-.133,u+.133,v+.133,z-.08,9.2,LEAF)
            h.slab(u-.206,v-.206,u+.206,v+.206,z-.08,z+.62,INK)
            for sign in (-1,1):
                if -48.1<=u+sign*1.95<=24.2:
                    h.beam((u,v,7.42),(u+sign*1.95,v,9.1),.12,.17,LEAF)
        h.beam((-48.35,v,9.15),(24.45,v,9.15),.25,.32,INK)
    # Circular arc with 38 m span and 9 m rise.
    rad=(19**2+9**2)/18
    a=math.asin(19/rad)
    profile=[(29.05+rad*math.sin(t),18.2+rad*(math.cos(t)-1)) for t in np.linspace(-a,a,33)]
    vault(profile,-48.35,24.45,24)
    profile_ends=profile
    for v in (10.05,48.05):
        h.beam((-48.35,v,9.15),(24.45,v,9.15),.21,.25,LEAF)
    for u in (-48.35,24.45):
        h.beam((u,10.05,9.16),(u,48.05,9.16),.18,.19,LEAF)
        for v,z in profile[2:-1:2]:
            h.slab(u-.043,v-.043,u+.043,v+.043,9.2,z-.11,LEAF)
    flights=[o["范围"] for o in h.scheme["外面的东西"] if o["东西"]=="露天直跑楼梯"]
    level=h.floor(9,flights[0][0],sum(flights[0][1::2])/2)+4.5
    for number,(x,y,r,s) in zip([9,10,11],flights,strict=True):
        base=h.floor(number,x,(y+s)/2)
        slope=(level-base)/(r-x)
        profile=[((y+s)/2-1.04*math.cos(t),base+2.26+.48*math.sin(t)) for t in np.linspace(0,math.pi,11)]
        vault(profile,x,r,6,grade=slope)
        for v in (y,s):
            for u in np.linspace(x,r,4):
                z=base+(u-x)*slope
                h.slab(u-.041,v-.041,u+.041,v+.041,z-.05,z+2.3,LEAF)
            h.beam((x,v,base+2.29),(r,v,level+2.29),.1,.1,LEAF)
    # Thin limestone courses at the upper floor and cornice of each wing.
    for x,r,v in [(-36.45,-23.45,-3.5),(-23.45,-6.4,0),(6.6,23.6,0),(23.6,36.6,-3.5)]:
        for z in (3.14,6.07,9.12):
            h.slab(x,v-.19,r,v+.015,z-.064,z+.064,"ead5b3")
    # Fill both fanlights between the existing radial end posts. Open
    # air remains below the 9.2 m spring line, clear of all train paths.
    for x in (-48.35,24.45):
        for (a,z),(b,w) in zip(profile_ends,profile_ends[1:]):
            if z>9.201:glass.tri((x,a,9.2),(x,a,z),(x,b,9.2),"c8f2f1")
            if w>9.201:glass.tri((x,b,9.2),(x,a,z),(x,b,w),"c8f2f1")
    h.glazing=glass.bake()
    start=len(h.faces)
    h.seating(h.scheme["里面"][-1]["家具"], {9:16,10:26.7,11:43.7})
    assert (len(h.faces)-start)*3 == 24*504


def harbour(h):
    h.bridge([18,19],6.12)
    h.steps((0,-4.94,-.9),(0,-2.9,-.013),3.21,5)
    h.slab(-1.604,-2.9,1.604,-1.5,-.54,-.013,STONE)
    for x in (-2.8,2.8):
        h.slab(x-.135,-4.04,x+.135,-3.76,-.95,-.16,STONE)
    h.slab(-2,11.5,2,13.05,-.43,-.01,STONE)
    h.rail((-1.95,13.05,h.floor(18,-2,13.05)),(1.95,13.05,h.floor(18,2,13.05)))
    for sign in (-1,1):
        h.steps((sign*2,12.3,-.01),(sign*4.1,12.3,h.floor(18,sign*4.1,12.3)),1.5,7)
    h.seating(h.scheme["外面的东西"],{18:13.7,19:23.25})


def arches(h, y, floor, ceiling, doors, front):
    wall = "f1e5cc"
    left = -16.7
    for u,w,z in sorted(doors):
        a, b = u-w/2, u+w/2
        h.slab(left,y,a,y+.35,floor,ceiling,wall)
        h.slab(a,y,b,y+.35,floor+z,ceiling,wall)
        t = y-.085 if front else y+.435
        for x in (a-.1,b+.1):
            h.slab(x-.11,t-.093,x+.11,t+.093,floor,floor+z-.31,STONE)
            h.slab(x-.158,t-.152,x+.158,t+.152,floor+z-.45,floor+z-.28,WARM)
        ring = [(u+math.cos(k)*(w/2+.1),t,floor+z-.34+.48*math.sin(k))
                for k in np.linspace(0,np.pi,17)]
        for j,(p,q) in enumerate(zip(ring,ring[1:])):
            h.beam(p,q,.212,.225,STONE if j%3 else WARM)
        left=b
    h.slab(left,y,16.7,y+.35,floor,ceiling,wall)


def coast(h):
    h.bridge([7,8],8.25)
    # Preserve broad terracotta hipped roof and the paired limestone trim.
    slab=h.slab
    slab(-17,0,-16.7,9.5,-4.31,6.2,WARM)
    slab(16.7,0,17,9.5,-4.31,6.2,WARM)
    slab(-17,0,17,9.5,-4.68,-4.3,STONE)
    slab(-7,-5.9,7,0,-4.78,-4.3,"d1bfa7")
    for u in (-7.,7.):
        slab(u-.105,-5.9,u+.105,.1,-4.63,-3.74,STONE)
    arches(h,0,-4.3,-.19,[(-4.2,1.6,2.7),(0,2.4,3),(4.2,1.6,2.7)],True)
    arches(h,9.15,3.2,6.2,[(i,2,2.5) for i in (-9,-3,3)],False)
    slab(-16.7,0,16.7,.35,0,6.2,"f1e5cc")
    slab(-16.7,9.15,16.7,9.5,-4.3,3.19,WARM)
    slab(-17,9.5,17,9.7,2.91,3.2,STONE)
    for z in [0,3.2]:
        for rect in [(-17,0,17,4.6),(-17,4.6,7.15,9.5),(10,4.6,17,9.5),(7.15,9.05,10,9.5)]:
            slab(*rect,z-.19,z,STONE)
        for y in (-.13,9.48):
            slab(-17.1,y,17.1,y+.13,z-.23,z,WARM)
        for u in (7.15,10):
            h.rail((u,4.6,z),(u,9.05,z))
        h.rail((7.15,9.05,z),(10,9.05,z))
    for z,top,count,depth in [(-4.3,0,12,.291),(0,3.2,9,.31)]:
        mid = (z+top)/2
        end = 4.6+count*depth
        h.steps((7.89,4.6,z),(7.89,end,mid),1.25,count)
        slab(7.25,end,9.9,9.05,mid-.194,mid,STONE)
        h.steps((9.26,end,mid),(9.26,4.6,top),1.25,count)
    for z in (-4.3,0,3.2):
        for u in np.arange(-15,16,3):
            if z<0 and abs(u)<6:
                continue
            slab(u-.64,-.05,u+.64,.01,z+.74,z+2.34,"416470")
            for x in (u-.64,u,u+.64):
                slab(x-.041,-.115,x+.041,-.045,z+.68,z+2.4,WARM)
            for t in (z+.71,z+1.75,z+2.36):
                slab(u-.72,-.109,u+.72,-.052,t-.04,t+.04,WARM)
            for s in (-1,1):
                x=u+s*.91
                slab(x-.2,-.078,x+.2,.012,z+.7,z+2.38,"457569")
                for a in (z+.93,z+2.1):
                    slab(x-.18,-.109,x+.18,-.077,a,a+.074,"689888")
            slab(u-.87,-.18,u+.87,.018,z+.585,z+.69,STONE)
        for u in (-13,-7,13):
            slab(u-.097,5.1,u+.097,9.15,z,max(0,z+3)-.2,WARM)
            # leave cross passages on either side of the stairwell
    slab(-17.35,-.31,17.35,9.81,6.1,6.21,"8b5436")
    for s in (-1,1):
        y=4.75+s*5.06
        q=np.array([(-17.35,y,6.21),(17.35,y,6.21),(12.29,4.75,9.51),(-12.29,4.75,9.51)])
        if s>0:q=q[::-1]
        h.solid(q-[0,0,.079],q,"c98662")
        a,b,c=(s*17.35,-.31,6.21),(s*17.35,9.81,6.21),(s*12.29,4.75,9.51)
        h.tri(a,c,b,"ba7452") if s>0 else h.tri(a,b,c,"ba7452")
        for p in (a,b):
            h.beam(p,c,.167,.154,"aa603e")
    h.beam((-12.38,4.75,9.51),(12.38,4.75,9.51),.29,.224,"9e5a3d")
    slab(-30,21.4,25,28,6.3,6.52,"9db7b4")
    for o in h.scheme["外面的东西"]:
        if o["东西"]=="杆" and o["终点"][2]==6.3 and 21<o["起点"][1]<28:
            x,y,_=o["起点"]
            slab(x-.078,y-.078,x+.078,y+.078,h.floor(8,x,y)-.04,6.3,LEAF)
    h.seating(h.scheme["外面的东西"],{7:13.1,8:24.7})

def plaza(h):
    # Carve out only the footprint and the plaza doors. The source
    # terrain flattener used 17.2 m (the mezzanine) even inside the foyer.
    with pathlib.Path("game/terrain/atlas/full.bin").open("rb") as f:
        base = np.frombuffer(block(f),"<f4").reshape(2934,4668)
    records = {}
    for x in range(6118,6145):
        for z in range(10830,10874):
            u,v,_ = (np.array([x,0,z])-h.origin) @ h.basis.T
            if not ((abs(u)<17.88 and -.86<v<10.35) or (abs(u)<7.96 and -6.25<v<1)):
                continue
            dx,dz = (x-3)/6,(z-3)/6
            i,j = int(dx),int(dz)
            dx-=i
            dz-=j
            y = np.array([1-dz,dz]) @ base[j:j+2,i:i+2] @ np.array([1-dx,dx])
            tx,tz = (x-3)//768,(z-3)//768
            tile = f"{tx}_{tz}.bin"
            offset = (z-3-768*tz)*769+x-3-768*tx
            records.setdefault(tile, []).append(struct.pack("<If",offset,12.74-y))
    return b"".join(struct.pack("<16sI",k.encode(),len(v))+b"".join(v) for k,v in records.items())


def main():
    edges = read("共用/火车加宽/月台边.json")["月台边"]
    for i, design in enumerate((terminal, coast, harbour)):
        h = Hall(i, edges)
        design(h)
        if i == 0:
            (TARGET/"halls_glass.bin").write_bytes(h.glazing)
        payload = h.bake()
        (TARGET/("halls_"+h.slug+".bin")).write_bytes(payload)
        print(h.slug,len(h.faces),"triangles plus existing attachments",len(payload),"bytes")
        if i == 2:
            (TARGET/"halls_porch.bin").write_bytes(h.porch_payload)
        if i == 1:
            (TARGET/"halls_bridge.bin").write_bytes(h.bridge_payload)
            (TARGET/"halls_grade.bin").write_bytes(plaza(h))
    (TARGET/"halls_91.bin").write_bytes(restore_room())


if __name__=="__main__":
    main()
