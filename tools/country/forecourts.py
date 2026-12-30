"""Door elevations and geometry from #740 4e1b9fef. Run against the unmodified legacy model sources."""
import argparse
from pathlib import Path
import json
import numpy as np
from flight_clearance import GAME, PLACES, append, dw, encode, meshes
from crane_flights import trim

# u points right facing the house. d is positive towards the street.
# id: [door x, height, z, right.x, right.z, landing half-width, depth, flight length, rise]
COURTS = {
    1554:[9556.04,49.6,7367.43,-.9942,-.1078,2.38,2.4,2.50,1.76],
    1556:[9519.59,56.7,7278.91,-.9952,-.0978,2.38,2.4,2.34,1.57],
    17710:[9055.9166,74.3,6960.3266,-.7377,.6752,.92,1.5,2.24,1.52],
}
LANDINGS = {
    47:[3503.4,82.31,7713.5,1.,0.,1.14,1,5,-.76],
    5133:[3515.7882,62.3,7520.8193,-.8104,-.5859,.74,-1,7,-1.17],
    452:[8571.9182,79.6,6888.7337,.942,-.3356,.74,-1,9,-1.53],
}
P = {}
SEGMENTS = {1554:(0,186),1556:(0,186),17710:(0,186),47:(12,231),5133:(12,171),452:(0,186)}


def packet(path,offset):
    with (GAME/path).open("rb") as fp:
        fp.seek(offset)
        return np.concatenate([np.frombuffer(dw.packet(fp),"<f4").reshape(-1,3,n)
                               for n in (3,3,4)],axis=2)


def pavement(key, offsets):
    with (PLACES/"reveals.bin").open("rb") as fp:
        ix = dw.header(fp)
        start = fp.tell()
        x,y,z,a,b,w,d,length,_ = COURTS[key]
        # The cut ends under the stone pair surrounding the 1.6 m opening.
        cuts = [((-w-.09,-d-.08,-.25),(w+.09,1.16,2.6)),
                ((-.895,-d-length,-.25),(.895,-d+.02,2.6))]
        for name,off in offsets:
            path = "town/leaf/"+name+"00.bin"
            data = packet(path,off)
            old = ix.get(path,{}).get(str(off))
            if old:
                count,seek,n,runs=old
                assert len(data)==count
                fp.seek(start+seek)
                base=[data[i:j] for i,j in runs]
                base.append(np.concatenate([np.frombuffer(fp.read(n*12*m),"<f4").reshape(-1,3,m)
                                            for m in (3,3,4)],axis=2))
                data=np.concatenate(base)
            mask,out=trim(data,[key,x,y,z,a,b],cuts)
            append(P,(path,off),data,mask,out)


def awning_and_station():
    # Keep both complete cloth sections and their brackets clear of the
    # new path. Both fragments belong to the same old shop canopy.
    path="town/canopy/houses00.bin"
    from entry_corridor import corrected, decode
    entries=decode(PLACES/"entries/canopy.bin",True)[1]
    for off,spans in [(23709426,[(12102,12296),(13460,13565)]),
                      (23697540,[(324,524),(632,641)])]:
        data=corrected(packet(path,off),entries[path,off])
        mask=np.zeros(len(data),bool)
        for a,b in spans:mask[a:b]=True
        moved=data[mask].copy()
        assert np.all((moved[:,:,1]>63.40)&(moved[:,:,1]<64.17))
        moved[:,:,1]+=1.03
        append(P,(path,off),data,mask,list(moved))
    # The freight-yard apron extends 60 cm over the station's original stair.
    # Clip the overlapping face only, up to the stair edge.
    path="town/leaf/town_traffic00.bin"
    data=packet(path,1098088)
    mask,out=trim(data,[13310,9365.,65.1,7108.9,0.,-1.],[((-1.44,-2.10,.58),(1.44,.26,.62)),((-7.95,-.04,.58),(7.95,9.90,.62))])
    assert list(np.flatnonzero(mask))==[1156,1173,1174]
    append(P,(path,1098088),data,mask,out)


def stock():
    # Original and revised centres in 小叶镇/地图/小物件.geojson.
    path = "town/leaf/fixtures00.bin"
    groups = {
        10903889:[(5064,5192,9101.3,7060.2,9101.8,7061.4)],
        11044953:[(5152,5248,9127.1,7085.8,9128.0,7085.9),
                  (5248,5420,9125.9,7085.7,9124.7,7085.6),
                  (5420,5606,9239.9,7122.8,9242.9,7123.0)],
    }
    for off,items in groups.items():
        data=packet(path,off)
        mask=np.zeros(len(data),bool)
        out=[]
        for lo,hi,x,z,nx,nz in items:
            sub=data[lo:hi].copy()
            assert np.linalg.norm(sub[:,:,[0,2]].mean((0,1))-[x,z])<.3
            sub[:,:,[0,2]] += [nx-x,nz-z]
            mask[lo:hi]=True
            out.extend(sub)
        append(P,(path,off),data,mask,out)


def freight():
    # 1929 faces east. Local u = 7117 - map Z, so the station occupies
    # -1.3 < u < 17.5. Keep each complete warehouse wing and the old indices.
    import struct, zlib
    with (GAME/"town/interior_data/leaf.bin").open("rb") as fp:
        row=next(r for r in dw.header(fp) if r[0]=="1929")
        fp.seek(row[8],1)
        raw=zlib.decompress(fp.read(row[9]))
    pos=4+struct.unpack_from("<I",raw)[0]
    layout=json.loads(raw[4:pos])
    rows=np.frombuffer(raw[pos:],"<f4").copy().reshape(-1,20)
    assert layout[0]==[21,69,0,23,23]
    rows[:7,0]=29.46
    rows[:7,3]=-16.23
    rows[7:14,0]=13.26
    rows[7:14,3]=24.33
    parts=[rows[:21]]
    for k,n in enumerate(layout[0][1:],1):
        start=sum(layout[0][:k])
        group=rows[start:start+n]
        parts.append(group[(group[:,3]>17.5)|(group[:,3]<-1.3)])
    layout[0]=list(map(len,parts))
    layout[2]=[r for r in layout[2] if r[0]>17.5 or r[0]<-1.3]
    meta=json.dumps(layout,separators=(",",":")).encode()
    return struct.pack("<I",len(meta))+meta+np.concatenate(parts).tobytes()


def build():
    for region in ("leaf","canopy"):
        for key,kind,addr,data in meshes(region,list(SEGMENTS)+[1929],{"Stone","Walls","Timber","Pane5","Roofs"}):
            if key==1929:
                # Here v = -Z, a 9 m shed crossing the station between two gables.
                mask,out=trim(data,[key,9361.5,65.7,7108.9,1,0],[((-10,-9.4,-5),(10,9.4,12))])
                append(P,addr,data,mask,out)
            elif kind=="Stone":
                a,b=SEGMENTS[key]
                mask=np.zeros(len(data),bool)
                mask[a:b]=True
                append(P,addr,data,mask,[])
    for key,earth,streets in [
        (1554,[3901636,6956328],[1777536,4870577,11482898,14596087,17640372,25066941,27886263]),
        (1556,[6929655],[1761575,4832411,11462969,14554461,17618528,25052474,27846995,30802366]),
        (17710,[6161853],[9268860,13354429,16904750,24534147,26937011,29541299,32825157]),
    ]:
        pavement(key,[("earth",o) for o in earth]+[("streets",o) for o in streets])
    awning_and_station()
    stock()
    return encode([],P)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    dest=parser.parse_args().dest
    dest.mkdir(exist_ok=True,parents=True)
    (dest/"freight22.bin").write_bytes(freight())
    (dest/"forecourts.bin").write_bytes(build())
    (dest/"forecourts.json").write_text(json.dumps([COURTS,LANDINGS],indent=1)+"\n",encoding="utf8")
