"""Restore the open cut on Southern Highway 2570. Run from the repository root.
python tools/country/southcut.py [--write]
#740 fcb84282, 地图回答, 4060-4110. No road, bridge or survey vertices moved.
"""
import argparse
import io
import json
import struct
import subprocess
import zlib
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

import places
import tunnels

GAME = Path("game/terrain")
PAGE = GAME / "atlas/8_13.bin"
BLOCKS = GAME / "outland/southcut.bin"
BASE = "fcb84282189b6f5a164e5988619fcac5545e4450"
origin = np.array([6364.,60.,10612.])
roads = json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",
    BASE+":docs/design/world/codex/城外/全图/道路高度.json"]))["道路"]
road = roads[2570]
assert road["分段"][-1] == {"起":4060, "止":4110, "位置":"地面"}
line = np.array(road["线形"])
s = tunnels.lengths(line)
assert abs(s[-1]-4108.94)<.01
# The masonry returns into the hillside before both the bridge and the roundabout.
knots = [4059.,4061.,4064.,4067.,4073.,4080.,4089.,4093.,4096.,4099.]
crest = PchipInterpolator(knots,[.10,1.95,4.13,5.03,5.04,4.59,4.16,3.33,1.63,.08])


def at(st):
    return tunnels.sample(line,s,st)


def normal(st):
    t = at(st+3)[...,:2]-at(st-3)[...,:2]
    t /= np.linalg.norm(t,axis=-1,keepdims=True)
    return np.stack([-t[...,1],t[...,0]],axis=-1)


def smooth(x):
    t = np.clip(x,0.,1.)
    return t*t*(3.-2.*t)


def surface(write):
    fp = io.BytesIO(PAGE.read_bytes())
    lift = places.read(fp).copy().reshape(769,769)
    p = fp.tell()
    places.read(fp,False)
    pigment = fp.getvalue()[p:fp.tell()]
    raw,packed = struct.unpack("<II",fp.read(8))
    holes = np.frombuffer(zlib.decompress(fp.read(packed)),np.uint8).copy().reshape(769,769)
    assert raw == holes.size and fp.tell()==len(fp.getvalue())
    # Only the former tunnel. The next real portal lies at z=10558.95.
    small = np.s_[10572-9987:10669-9987,6311-6147:6410-6147]
    z,x = np.mgrid[10572:10669,6311:6410]
    stations = np.arange(4025.,4108.94,.01)
    xy = np.stack((x,z), axis=-1)
    distance,ix = cKDTree(at(stations)[:,:2]).query(xy)
    st = stations[ix]
    foot = at(st)
    d = ((foot[...,:2]-xy)*normal(st)).sum(axis=2)
    mask = (distance<13.3)&(st>4046.)&(st<4108.94)
    holes[small][mask] = 0
    assert not holes[small].any()
    with (GAME/"atlas/full.bin").open("rb") as f:
        dem = places.read(f).reshape(2934,4668)
    datum = map_coordinates(dem,[(z-3.)/6.,(x-3.)/6.],order=1)
    road_y = foot[...,2]
    height = crest(np.clip(st,knots[0],knots[-1]))
    # Set a low toe, extend soil into the masonry core, then meet existing turf.
    # One metre samples can influence the rendered surface up to sqrt(2) m away.
    # Put the entire sharp rise behind the stone facing, even on diagonal cells.
    cap = height + .225
    base = -.056+smooth((d-6.3)/2.1)*.036
    fill = base+(cap-base)*smooth((d-10.57)/.65)
    edge = smooth((st-4058.)/3.3)*smooth((4100.-st)/3.5)
    m = edge*smooth((d-5.9)/1.25)*smooth((17.8-d)/5.8)
    # River side. Keep the open water under the bridge and both road surfaces.
    # Ease the shoulder below the footway at 8.3 m outwards to the existing bank.
    v = -d
    t = smooth((st-4059.5)/3.2)*smooth((4101.-st)/4.5)
    w = t*smooth((v-5.9)/1.65)*smooth((16.-v)/7.2)
    bank = -.042 + .018*smooth((v-6.1)/2.)
    # Use the committed pre-cut tile as reference on the weighted fringe.
    # The centre is absolute. This keeps repeat runs from smoothing twice.
    previous = io.BytesIO(subprocess.check_output(["git","-c","gc.auto=0","show",
        "0d419827:"+PAGE.as_posix()]))
    baseline = places.read(previous).reshape(769,769)[small]
    active = (m+w)>0
    graded = baseline*(1-m-w)+(road_y-datum+fill)*m+(road_y-datum+bank)*w
    graded = graded.astype("<f4")
    lift[small][active] = graded[active]
    edited = lift[small]+datum
    print("soil",active.sum(),"crest",height.max(),"road unchanged",
          np.count_nonzero(active&(abs(d)<=5.9)))
    assert np.all(edited[active&(abs(d)<=9.4)]-road_y[active&(abs(d)<=9.4)]<.12)
    output = places.compress(lift.tobytes())+pigment+places.compress(holes.tobytes())
    if write:
        PAGE.write_bytes(output)
    else:
        assert PAGE.read_bytes()==output


def stone_mesh():
    # Coordinates are station, world altitude and distance behind the road edge.
    points,colors = [],[]
    def quad(a,b,c,d,color):
        points.extend([[a,b,c],[a,c,d]])
        colors.extend([color,color])
    def top(a):
        return at(a)[2]+float(crest(a))
    def base(a):
        return at(a)[2]-.62
    def depth(st,y):
        return 9.27+.108*(y-at(st)[2])
    def face(st,y,dr=0.):
        return [st,y,depth(st,y)+dr]
    grout = [.56,.525,.475]
    limestone = np.array([.736,.690,.605])
    # Core includes buried heel and chamfered cap blocks with staggered joints.
    edges=np.linspace(knots[0],knots[-1],69)
    for a,b in zip(edges,edges[1:]):
        ta,tb=top(a),top(b)
        ba,bb=base(a),base(b)
        fa,fb=face(a,ta-.115),face(b,tb-.115)
        ga,gb=face(a,ba),face(b,bb)
        quad(ga,gb,fb,fa,grout)
        quad(fa,fb,[b,tb-.32,12.92],[a,ta-.32,12.92],limestone*.89)
        if a==edges[0]:
            quad(ga,fa,[a,ta-.16,12.92],[a,ba,12.92],grout)
        if b==edges[-1]:
            quad(gb,[b,bb,12.92],[b,tb-.16,12.92],fb,grout)
        def lip(st):
            y=top(st)
            return [face(st,y-.133,.025),face(st,y-.133,-.089),
                    face(st,y-.113,-.113),face(st,y-.024,-.113),
                    face(st,y,-.085),face(st,y,.63),face(st,y-.027,.66),
                    face(st,y-.19,.66)]
        left,right=lip(a+.004),lip(b-.004)
        cap=limestone*1.082
        for i in range(7):
            quad(left[i],left[i+1],right[i+1],right[i],cap)
        for edge in [left,right]:
            for i in range(1,7):
                points.append([edge[0],edge[i],edge[i+1]])
                colors.append(grout)
    # The regional footway stops at 4061.65, 8.18 m short of the bridge.
    # Continue the measured crossfall and bend within the surveyed 3 m strip.
    stone=[.612,.538,.452]
    cap_tone=[.662,.578,.473]
    rail=[.314,.248,.197]
    def pt(a,d,z):
        u=(a-4053.475)/8.175
        return [a,62.932+u*(62.14-62.932)+z,-d]
    def border(a):
        return 8.959-(8.959-8.30)*smooth((a-4053.47)/8.18)
    def beam(a,b,f,g,lo,hi,c):
        section=[]
        for st in (a,b):
            inside,outside=f(st),g(st)
            section.append([pt(st,inside,lo),pt(st,outside,lo),
                            pt(st,outside,hi),pt(st,inside,hi)])
        l,r=section
        for i in range(4):
            quad(l[i-1],l[i],r[i],r[i-1],c)
        quad(*l,c)
        quad(*r,c)
    # Walking surface, spandrel, anchor seat and the river-side handrail.
    spans=np.linspace(4053.465,4061.67,6)
    for a,b in zip(spans,spans[1:]):
        beam(a,b,lambda st:6.01,border,-.64,-.11,stone)
        beam(a,b,lambda st:6.005,border,-.12,-.003,cap_tone)
        beam(a,b,lambda st:border(st)-.14,lambda st:border(st)+.06,-.14,.028,stone)
        for low,high in ((.295,.391),(.565,.638),(.963,1.05)):
            beam(a,b,lambda st:border(st)-.058,lambda st:border(st)+.058,low,high,rail)
    for a in spans:
        beam(a-.066,a+.066,lambda st:border(st)-.072,lambda st:border(st)+.072,.016,1.052,rail)
    beam(4060.75,4061.63,lambda st:6.12,lambda st:border(st)-.095,-1.27,-.61,grout)
    coarse=len(points)
    # Dressed rubble. Hand-laid level courses meet a pitched coping. Clip
    # every end stone to the changing top and bury the lower edge in grass.
    rng=np.random.default_rng(2570)
    y=57.52
    while y<67.:
        up=y+rng.uniform(.23,.325)
        x=knots[0]
        while x<knots[-1]:
            b=min(knots[-1],x+rng.uniform(.28,.50))
            a=x
            x=b
            if b-a<.10 or y>max(top(a),top(b))-.14 or up<min(base(a),base(b)):continue
            gap=rng.uniform(.004,.009)
            a+=gap
            b-=gap
            lo=y+gap
            hi=up-gap
            c=rng.uniform(.021,.046)
            shape=np.array([[a+c,lo],[b-c,lo],[b,lo+c],[b,hi-c],[b-c,hi],[a+c,hi],[a,hi-c],[a,lo+c]])
            # Clip the outline against the coping of this segment.
            val=np.minimum(shape[:,1],np.interp(shape[:,0],[a,b],[top(a)-.13,top(b)-.13]))
            if min(val)<lo-.01 or min(val[3:7])<lo+.07:continue
            cap=np.interp(shape[:,0],[a,b],[top(a)-.13,top(b)-.13])
            shape[3:7,1]=np.minimum(shape[3:7,1],cap[3:7]-np.array([c,0.,0.,c]))
            if min(shape[3:7,1])<lo+c+.008:continue
            center=shape.mean(axis=0)
            relief=rng.uniform(.013,.023)
            tone=limestone*rng.uniform(.915,1.056)
            rim=shape+(center-shape)*np.array([.031/(b-a),.035/(hi-lo)])
            shell=[face(u,v,.004) for u,v in shape]
            bevel=[face(u,v,-relief) for u,v in rim]
            for i in range(8):
                quad(shell[i-1],shell[i],bevel[i],bevel[i-1],tone)
            for i in range(1,7):
                points.append([bevel[0],bevel[i],bevel[i+1]])
                colors.append(tone)
        y=up
    station,y,d=np.asarray(points).reshape(-1,3).T
    xy=at(station)[:,:2]-normal(station)*d[:,None]
    v=np.column_stack([xy[:,0],y,xy[:,1]]).reshape(-1,3,3)-origin
    print("faces",len(v), "far",coarse)
    return v, np.asarray(colors), coarse


def model(write):
    vertices,colors,coarse=stone_mesh()
    normal=np.cross(vertices[:,1]-vertices[:,0],vertices[:,2]-vertices[:,0])
    length=np.linalg.norm(normal,axis=1)
    assert min(length)>1.e-7
    normal/=length[:,None]
    tint=np.column_stack((colors,np.ones(len(colors))))
    data=vertices.astype("<f4").tobytes()+np.repeat(normal,3,axis=0).astype("<f4").tobytes()
    data+=np.repeat(tint,3,axis=0).astype("<f4").tobytes()
    blob=struct.pack("<II",vertices.size//3,coarse*3)+places.compress(data)
    if write:BLOCKS.write_bytes(blob)
    else:assert BLOCKS.read_bytes()==blob


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    model(args.write)
    surface(args.write)
