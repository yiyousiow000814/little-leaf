"""17451 only. Keep all surveyed drops, board heights and lid clearances."""
import json
import struct
import zlib
import numpy as np
from math import tau

from decor_station import shell, xyz, normals, paint, triangles, METAL, GLAZE
import decor_goods as src

COLORS = {871:"f0e7ce",866:"91adc3",808:"84b6aa",8309:"a36940",2023:"a9cacc"}
INK = {871:"508882",866:"324c79",808:"336465",8309:"694530",2023:"45767b"}


def glazed(p, slot, i):
    x, y, z = .5*(p.min(0)+p.max(0))
    w, h, d = np.ptp(p,axis=0)
    y -= .5*h
    if slot == 2023:
        h += .015  # separate wood cap in original bake
    radius = .497*max(w,d)
    stop = .59+.047*(i%4)
    neck = .65+.04*(i%3)
    body = COLORS[slot]
    rim = INK[slot]
    angle = np.arange(28)*tau/28

    def turn(profile,color,kind=GLAZE):
        shell([np.column_stack([x+np.cos(angle)*radius*r, np.full(len(angle),y+t*h),
                                z+np.sin(angle)*radius*r]) for t,r in profile],color,kind)

    # Recessed foot, shoulder, short throat and rolled lip.
    turn([(0,.73),(.015,.8),(.041,.79),(.066,.88),(.12,.97),(.21,1),
          (stop,.98),(stop+.044,.95),(.76,.84),(.806,neck+.018),
          (.835,neck-.04),(.86,neck-.04),(.869,neck+.04),(.89,neck+.04),
          (.895,neck-.01)],body)
    # Foot and neck bands follow the shoulder height of each pot.
    turn([(.165,.994),(.178,1.002),(.194,1.003)],rim)
    turn([(stop-.077,.99),(stop-.051,.99),(stop-.046,.982)],rim)
    turn([(.894,neck-.05),(.904,neck+.015)],"573728")
    turn([(.901,neck+.04),(.905,neck+.083),(.923,neck+.083),(.938,neck+.04),
          (.954,neck-.085),(.959,.26)],"99683c" if slot==2023 else rim)
    turn([(.956,.123),(.963,.125),(.978,.175),(.994,.155),(1,.096)],"dfac5e",METAL)


def build():
    bank, groups = bytearray(), {}
    for name in ("cabinet","jars","table","pots"):
        for buf in (xyz,normals,paint,triangles):
            buf.clear()
        key = "药柜墙_A@叶" if name=="cabinet" else src.mapping[name][0]+"@叶"
        parts = list(src.components(key))
        cans = [(slot,p) for slot,p in parts if len(p)==24 and
                (slot in COLORS if name=="cabinet" else slot==2023)]
        if name!="cabinet":
            # The old generic pot pass turned the contents of transparent
            # bottles into a second vase inside each jar. Omit those only.
            def keep(s,p):
                if s in (2023,2024) or len(p)<20:return True
                mid=.5*(p.min(0)+p.max(0))
                return all(np.linalg.norm((mid-q.mean(0))[[0,2]])>.012 for _,q in cans)
            old = src.components
            try:
                src.components=lambda _: [(s,p) for s,p in parts if keep(s,p)]
                src.generate(name,key)
            finally:
                src.components=old
        else:
            _,v,_,_,uv,_=next(src.geos(key))
            assert np.all(uv[:144,0]==8306)
            assert np.allclose(np.ptp(v[:144].reshape(6,24,3),axis=1),
                     [[1.5,1.30,.38],[1.5,.80,.03]]+[[1.50,.02,.22]]*2+[[.03,.8,.24]]*2)
        assert len(cans)==dict(cabinet=18,jars=13,table=4,pots=1)[name]
        for j,(slot,p) in enumerate(cans):
            start=len(xyz)
            glazed(p,slot,j)
            pts=np.asarray(xyz[start:])
            assert abs(pts[:,1].min()-p[:,1].min())<1e-5
            assert abs(pts[:,1].max()-p[:,1].max()-(.015 if slot==2023 else 0.))<1e-5
        assert np.isfinite(xyz).all() and np.isfinite(normals).all()
        raw=b"".join(x.tobytes() for x in (np.array(xyz,"<f"),np.array(normals,"<f"),
                   np.array(paint,"<f")/255,np.array(triangles,"<i")))
        packed=zlib.compress(raw,9)
        groups[name]=[len(bank),len(packed),len(raw),len(xyz)]
        bank.extend(packed)
    header = json.dumps(groups).encode()
    (src.f.parents[2]/"terrain/rooms/decor/medicine.bin").write_bytes(struct.pack("<I",len(header))+header+bank)
    print(groups)


if __name__=="__main__":
    build()
