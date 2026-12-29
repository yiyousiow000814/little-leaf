"""Bake the two greengrocers on the first station block. All units are local metres.
Run python tools/country/decor_produce.py. Requires NumPy and the original catalogue.
"""
import json
from math import cos, sin, tau
from pathlib import Path
import struct
import zlib

import numpy as np

from decor_station import (WOOD, GLAZE, box, pipe, shell, up, xyz, normals,
                           paint, triangles)
from decor_fruit import fruit as form_fruit

ROOT = Path(__file__).resolve().parents[2]
# Left to right, lower tier then upper tier, using the original leaf palette.
SLOTS = (1434, 4477, 5671, 5672, 868, 6451, 8465, 1899)


def carrot(p, k):
    # Lay the root across the straw. The bottom of the shoulder rests at y=0.
    d = np.array([.14*sin(k), 0., 1.])
    side = np.cross(up, d)
    shoulder = p + d*.034 + .022*up
    pipe([p-.045*d+.005*up, p-.024*d+.011*up, p+.018*d+.022*up,
          shoulder, shoulder+.007*d],
         [.002, .009, .022, .021, .013], "e48a35", 0, 10)
    for j in [-1, 0, 1]:
        leaf = shoulder + .006*d
        pipe([leaf, leaf+.013*up+j*.006*side,
              leaf+(.027+.007*cos(k+j))*up+.008*d+j*.017*side],
             [.002, .0053, .001], "689748", 0, 5)


def fruit(p,slot,r,h,k):
    # Dusty bloom over plum skin, an orange blush that turns golden near
    # the shoulder, and cool greens. Keep stalks and leaves uncoloured.
    first=len(xyz)
    form_fruit(p,slot,r,h,k)
    tone={5672:(.79,.94,1.03), 868:(1.22,1.12,.99),
          1899:(.98,1.16,1.18), 5671:(.97,.86,.87)}.get(slot,(1.,1.,1.))
    for i in range(first,first+18*11+38):
        r0,g,b,m=paint[i]
        rgb=[min(250,int(c*f)) for c,f in zip((r0,g,b),tone)]
        paint[i]=[*rgb,m]


def rack(variant):
    # The eight wood boxes are left in place. Each carries twelve pieces.
    # Vary the grouping, where the shopkeeper has stacked over a hollow,
    # and the tilt of the stems without shuffling the original colours.
    for lane, slot in enumerate(SLOTS):
        x0 = (lane%4-1.5)*.385-.015
        z0 = .19 if lane<4 else -.19
        y = .447 if lane<4 else .687
        box((x0, y-.029, z0), (.313,.058,.318), "b58149", .006)
        phase = variant*41 + lane*7
        if slot == 6451:
            for k in range(12):
                carrot(np.array([x0+(k//3-1.5)*.077+.003*sin(phase+k),
                                 y,z0+(k%3-1)*.099+.004*cos(k+phase)]), k+phase)
            continue
        # Nine fruit in the bed plus three in the natural hollows, or twelve
        # directly on the bed for the narrow green pears.
        layered = slot != 868 and (variant+lane*3)%5 != 1
        items = []
        if layered:
            for k in range(9):
                items.append(((k//3-1)*.099, (k%3-1)*.099, 0., .046))
            for q in range(4):
                if q == phase%4: continue
                items.append(((q//2-.5)*.099, (q%2-.5)*.099, .055, .042))
        else:
            for k in range(12):
                items.append(((k//3-1.5)*.078, (k%3-1)*.1, 0., .0355))
        for k,(x,z,base,r) in enumerate(items):
            seed = phase+k*1.637
            h = r*(1+.048*cos(seed))*(1.61 if slot == 868 else 1.)
            p = np.array([x0+x+.002*sin(seed), y+base+h,
                          z0+z+(.003 if layered else .012)*cos(seed)])
            fruit(p,slot,r*(.972+.022*sin(seed)),h,phase+k)
        # The worn top edge of a slatted crate and small dark nail heads.
        box((x0,y+.046,z0+.17),(.348,.009,.022),"ae7541",.003)
        for s in [-1,1]:
            pipe([(x0+.146*s,y+.017,z0+.179),(x0+.146*s,y+.017,z0+.181)],
                 .004,"614636",WOOD,7)


def basket(x,y,z,r,h,slot,seed):
    # A woven, open taper, with a rolled lip and colour changes in the cane.
    def spin(profile,color):
        shell([[(x+r*w*cos(a),y+t*h,z+r*w*sin(a)) for a in np.arange(24)*tau/24]
               for w,t in profile],color,WOOD)
    spin([(.69,0),(.74,.05),(.95,.82),(.97,.90),(.88,.92),(.77,.28)],"ac703c")
    for t in [.22,.43,.63,.83]:
        w=.74+(t-.05)*.27
        # Only draw the curved strip, never a cap spanning the basket.
        shell([[(x+r*(w+q)*cos(a),y+(t+b)*h,z+r*(w+q)*sin(a))
                 for a in np.arange(24)*tau/24]
                for q,b in [(-.026,-.04),(.019,-.015),(.028,.018),(.004,.04)]],
              "cd9551",WOOD,cap=False)
    shell([[(x+r*w*cos(a),y+h*t,z+r*w*sin(a)) for a in np.arange(24)*tau/24]
           for w,t in [(.934,.82),(1,.91),(.987,.99),(.921,1),(.873,.915),(.89,.84)]],
          "e0ac67",WOOD,cap=False)
    spin([(.83,.48),(.86,.65)],"724127")
    # Split-cane ribs tuck under the raised courses of the weave.
    for a in np.arange(16)*tau/16:
        pipe([(x+r*w*cos(a),y+h*t,z+r*w*sin(a)) for w,t in
              [(.738,.07),(.79,.22),(.84,.43),(.89,.63),(.94,.83),(.96,.91)]],
             .0022,"dcad71",WOOD,6)
    if seed%2:
        axis=np.array([cos(.27*sin(seed)),0.,sin(.27*sin(seed))])
        at=np.array([x,y+h*.93,z])
        pipe([at+r*(.955*axis*cos(a)+up*1.23*sin(a)) for a in np.linspace(0,tau*.5,23)],
             .0056,"c98c53",WOOD,9)
        pipe([at+r*(.955*axis*cos(a)+up*1.23*sin(a)) for a in np.linspace(1.28,1.86,7)],
             .0076,"916139",WOOD,9)
    size = r*.279
    for k in range(7):
        a=seed+k*tau/6
        d=r*.551 if k else 0
        fruit(np.array([x+d*cos(a),y+h*.65+size,z+d*sin(a)]),slot,
              size*.938,size,seed+k)
    for k in [-1,1]:
        a=seed+tau/12
        fruit(np.array([x+r*.32*cos(a)*k,y+h*.65+size*2.58,z+r*.32*sin(a)*k]),
              slot,size*.95,size,seed+k)


def jar(x,y,z,h,seed):
    # Waxed preserve jars at the original round-item anchors.
    r=.059
    color=["af4b37","d78b33","7c8d53","92556b"][seed%4]
    for profile,c,mode in [
        ([(.74,0),(.92,.045),(1,.18),(1,.72),(.88,.81),(.72,.86),(.71,.92)],
         color,GLAZE),
        ([(.75,.9),(.83,.94),(.8,.976),(.63,1)],"e8c489",WOOD)]:
        shell([[(x+r*w*cos(a),y+t*h,z+r*w*sin(a)) for a in np.arange(24)*tau/24]
               for w,t in profile],c,mode)
    for t in [.29,.67]:
        shell([[(x+r*w*cos(a),y+(t+b)*h,z+r*w*sin(a))
                 for a in np.arange(24)*tau/24]
                for w,b in [(.998,0),(1.022,.013),(.998,.026)]],
              "f4d39a",0,cap=False)


    # Gathered cloth over the neck of the jar. Draw the scalloped hem on
    # one continuous mesh and tie with a turned cord, no stacked labels.
    accent=["cd6550","749978","cda154","8f769c"][seed%4]
    def band(t,w):
        return [(x+r*w*cos(a),y+t*h,z+r*w*sin(a)) for a in np.arange(32)*tau/32]
    rows=[[(x+r*(1.03+.08*cos(10*a))*cos(a),y+h*(.766+.055*sin(10*a)),
            z+r*(1.03+.08*cos(10*a))*sin(a)) for a in np.arange(60)*tau/60]]
    for t,w in [(.90,.887),(.961,.86),(1.02,.78),(1.036,.5)]:
        rows.append([(x+r*w*cos(a),y+t*h,z+r*w*sin(a)) for a in np.arange(60)*tau/60])
    shell(rows,"f7e8c5" if seed%2 else accent,0,cap=False)
    last=len(xyz)-60
    xyz.append(np.array([x,y+h*1.038,z]))
    normals.append(up)
    paint.append(paint[last])
    for j in range(60):
        triangles.append((last+60,last+j,last+(j+1)%60))
    shell([band(.878,.887),band(.891,.943),band(.91,.935),band(.92,.868)],
          accent if seed%2 else "c6a874",0,cap=False)


def counter(alt):
    # Keep clear of the existing paper-apple scale and marked-down fruit.
    jar(-.60,.99,-.038,.173,1+alt)
    basket(-.288,.99,-.018,.104,.076,4477 if alt else 868,7+alt)
    jar(-.026,.99,0,.098,alt*3)


def table(alt):
    # room.js falls back to wooden toys when no generator exists for fruit.
    # Keep all five upper and one lower display positions of those horses,
    # using baskets there instead. Preserve each original jar anchor.
    for i,(x,y,z,slot) in enumerate([
            (-.59,.8,.176,868),(-.322,.8,.176,1899),(.241,.8,.176,1434),
            (-.55,.8,-.176,5672),(.301,.8,-.176,4477),(-.52,.31,0,5671)]):
        basket(x,y,z,.116,.088,[1434,5672,4477,868,1899,5671][i] if alt else slot,i*3+alt)
    for i,(x,y,z,h) in enumerate([
            (-.032,.8,.176,.154),(.509,.8,.176,.122),(-.257,.8,-.176,.132),
            (.609,.8,-.176,.164),(-.268,.31,0,.179),(-.026,.31,0,.182)]):
        jar(x,y,z,h,i+alt)


def build():
    models=json.loads((ROOT/'game/town/furnish/catalog.json').read_bytes())
    assert set(models['菜箱斜架_B@叶'][6]) == {4531,*SLOTS}
    manifest, data = {}, bytearray()
    for variant, name in enumerate(["produce520","produce521","produce522",
                                    "produce560","produce561","produce562",
                                    "produceTable","produceDesk","produceTableB","produceDeskB"]):
        xyz.clear()
        normals.clear()
        paint.clear()
        triangles.clear()
        if variant<6:
            rack(variant)
        elif name.startswith("produceDesk"):
            counter(int(name.endswith("B")))
        else:
            table(int(name.endswith("B")))
        assert len(xyz)==len(normals)==len(paint) and np.isfinite(xyz).all()
        assert np.isfinite(normals).all() and np.max(triangles)<len(xyz)
        raw=(np.asarray(xyz,'<f').tobytes()+np.asarray(normals,'<f').tobytes()+
             (np.asarray(paint,'<f')/255).tobytes()+np.asarray(triangles,'<i').tobytes())
        packed=zlib.compress(raw,6)
        manifest[name]=[len(data),len(packed),len(raw),len(xyz)]
        data.extend(packed)
    head=json.dumps(manifest).encode()
    target=ROOT/'game/terrain/rooms/decor/produce.bin'
    tmp=target.with_suffix('.bin.tmp')
    tmp.write_bytes(struct.pack('<I',len(head))+head+data)
    tmp.replace(target)
    print(manifest)


if __name__ == '__main__':
    build()
