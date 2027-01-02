"""Trim a neighbour's eaves to the party wall and open duplicate stair covers."""

import json
import numpy as np
import shapely as sh

from entry_corridor import GAME, PLACES, corrected, decode, dw, encode
from through_walk import Source

# Owner -> neighbour whose flight was actually obstructed.
EAVES = {18813:18814, 18814:18813, 18850:18851, 18884:18885,
         18899:18900, 18900:18899, 18901:18902}


def meshes(region, ids, materials):
    folder = GAME / "town" / region
    overlays = [decode(PLACES / (path+".bin"), True)[1]
                for path in ("entries/"+region, "passage", "corridors", "harbour_shafts")]
    for n, owners in enumerate(json.loads((folder/"houses.json").read_bytes())["streams"]):
        path = folder/f"houses{n:02d}.bin"
        with path.open("rb") as f:
            for mat, owner in owners:
                addr = path.relative_to(GAME).as_posix(), f.tell()
                if owner not in ids or mat not in materials:
                    for _ in range(4):
                        f.seek(int.from_bytes(f.read(8)[4:],"little"),1)
                    continue
                data = np.concatenate([np.frombuffer(dw.packet(f),"<f4").reshape(-1,3,m)
                                       for m in (3,3,4)],axis=2)
                assert not dw.packet(f)
                for layer in overlays:
                    if addr in layer:data=corrected(data,layer[addr])
                yield owner,mat,addr,data


def append(patches, addr, data, mask, output):
    if not mask.any():
        return
    assert addr not in patches
    parts = [(-1,np.asarray(output,dtype="<f4"))] if output else []
    spans = np.flatnonzero(np.diff(np.r_[0,mask,0])).tolist()
    patches[addr] = spans, parts
    print(addr, len(data), int(mask.sum()), len(output))


def eaves(patches):
    with (GAME/"town/interior_data/canopy.bin").open("rb") as f:
        plans = {int(r[0]):r for r in dw.header(f)}
    for owner,mat,addr,data in meshes("canopy", EAVES, {"Timber","Roofs"}):
        home = plans[owner]
        adjacent = plans[EAVES[owner]]
        direction = np.array(home[4:6])
        separation = direction @ (np.array(adjacent[1:4:2])-home[1:4:2])
        assert abs(abs(separation)-(home[7]+adjacent[7])/2) < .13
        direction *= np.sign(separation)
        # Stop inside the shared wall itself. Do not cut the shop front or
        # the lower interlocking timbers. Preserve the pitch right to the cut.
        reach = min(home[7]/2, abs(separation)-adjacent[7]/2)+.045
        dist = (data[:,:,[0,2]]-home[1:4:2])@direction-reach
        mask = (dist.max(1)>.0001) & (data[:,:,1].min(1)>home[2]+1.95)
        output = []
        # Cap closed roof/beam sections on the cut plane in their own
        # face material. Reuse shared edge intersections to avoid cracks.
        caps = {}
        axis = np.array([direction[0],0.,direction[1]])
        along = np.array([-axis[2],0.,axis[0]])
        for j in np.flatnonzero(mask):
            tri = data[j].astype(float)
            ring = []
            ends = []
            for i in range(3):
                a,b = dist[j,i-1],dist[j,i]
                if (a<0)!=(b<0):
                    point=tri[i-1]+a/(a-b)*(tri[i]-tri[i-1])
                    ring.append(point)
                    ends.append((round(float(point[:3]@along),6),round(float(point[1]),6)))
                if b<0:ring.append(tri[i])
            if len(ends)==2 and ends[0]!=ends[1]:
                caps.setdefault(tuple(tri[0,6:]),[]).append(sh.LineString(ends))
            for k in range(2,len(ring)):
                face = np.asarray([ring[0],ring[k-1],ring[k]],dtype='<f4')
                ab,ac = face[1:,:3]-face[0,:3]
                if np.linalg.norm(np.cross(ab,ac))>1e-7:output.append(face)
        offset = (np.array(home[1:4:2])@direction + reach)/(axis@axis)
        for paint,segments in caps.items():
            for poly in sh.polygonize(segments).geoms:
                for piece in sh.constrained_delaunay_triangles(poly).geoms:
                    uv = np.array(piece.exterior.coords[:3])
                    face = np.empty((3,10))
                    face[:,:3] = axis*offset + uv[:,0:1]*along/(axis@axis)
                    face[:,1] = uv[:,1]
                    face[:,3:6] = axis/np.linalg.norm(axis)
                    face[:,6:] = paint
                    ab,ac = face[1:,:3]-face[0,:3]
                    winding = np.cross(ab,ac)@axis
                    if abs(winding) > 1e-7:output.append(face if winding<0 else face[::-1])
        append(patches,addr,data,mask,output)


def wells(db):
    for area, owner, filename in [
        ('fogport', 199, '灯河港/房子设计/大房子/大房子.json'),
        ('sylvan', 122, '精灵森林/房子设计/房子/树屋.json')]:
        h = next(h for h in db.read(filename) if h["编号"]==owner)
        p = h["位置"]
        origin = p["门面正中"]
        axes = np.array([p["往右"],p["往屋里"]])
        bounds = {}
        for level in h["里面"][1:]:
            if area=="sylvan":
                spec=level["楼梯口"]
                theta=np.linspace(spec["起"],spec["止"],spec["级数"]+1)*np.pi/180
                unit=np.stack([np.cos(theta),np.sin(theta)],axis=1)
                rect=spec["心"]+np.concatenate((unit*spec["外"],unit[::-1]*spec["内"]))
                cut=sh.Polygon(rect @ axes+origin)
                height=level["底"]
            else:
                cut=sh.union_all([sh.Polygon(np.asarray(sh.box(*s["范围"]).exterior.coords) @ axes+origin)
                                  for s in level["楼梯"] if s["从下面上来"]])
                height=level["地板高"]
            if area=="fogport" and abs(height-3.2)<.01:
                # The 3.35 m weathering cap covers the 3.20 m level of the
                # whole office. Keep it only inside the outer masonry.
                face = np.asarray(sh.box(-7.76,.14,7.76,25.86).exterior.coords)
                cut = sh.Polygon(face @ axes+origin)
            bounds[p["一楼地板海拔"]+height]=cut
        yield area,owner,bounds


def open_well(data, bounds):
    mask = np.zeros(len(data),bool)
    output=[]
    for base, cut in bounds.items():
        # Roofs and ornamental items are not floor plates.
        flat=(np.ptp(data[:,:,1],axis=1)<.0005)&(abs(data[:,0,1]-base)<.18)&(abs(data[:,0,4])>.99)
        for j in np.flatnonzero(flat):
            tri=data[j]
            poly=sh.Polygon(tri[:,[0,2]])
            if poly.intersection(cut).area < 1e-7:continue
            mask[j]=True
            keep=poly.difference(cut)
            area=0.
            for t in sh.constrained_delaunay_triangles(keep).geoms:
                face=sh.orient_polygons(t,exterior_cw=not poly.exterior.is_ccw)
                vertices=tri.copy()
                vertices[:,[0,2]]=np.asarray(face.exterior.coords)[:3]
                size=sh.Polygon(vertices[:,[0,2]]).area
                if size>1e-7:
                    output.append(vertices)
                    area+=size
            assert abs(area-keep.area)<.06
    return mask,output


def tower(patches):
    # #740 stores the tower as the third volume of the old customs
    # office. The outside map split that sole survey into 199 + 200. Trim
    # the hidden portion of the hipped roof and the solid moulding caps.
    basis = np.array([[.9553,-.2955],[-.2955,-.9553]])
    center = [23704.94,13274.82]
    shaft = sh.Polygon(np.array(sh.box(2.1,11.9,4.2,14.).exterior.coords)@basis+center)
    inner = sh.Polygon(np.array(sh.box(.04,9.89,6.23,16.05).exterior.coords)@basis+center)
    for owner,mat,addr,data in meshes("fogport",{199,200},{"Roofs","BeaconBrick","Timber","Walls"}):
        if addr[1] not in (631887,656761,670159,675986):continue
        mask = np.zeros(len(data),bool)
        output = []
        for j,tri in enumerate(data):
            if owner==200 and np.ptp(tri[:,1])>.0001:continue
            poly=sh.Polygon(tri[:,[0,2]])
            if poly.area<1e-6:continue
            clip = inner if owner==199 or tri[0,1]<37 else shaft
            if poly.intersection(clip).area<1e-6:continue
            mask[j]=True
            keep=poly.difference(clip)
            area=0.
            for piece in sh.constrained_delaunay_triangles(keep).geoms:
                face=sh.orient_polygons(piece,exterior_cw=not poly.exterior.is_ccw)
                vertices=tri.copy()
                vertices[:,[0,2]]=np.asarray(face.exterior.coords)[:3]
                if owner==199:
                    plane=np.linalg.solve(np.column_stack((tri[:,[0,2]],np.ones(3))),tri[:,1])
                    vertices[:,1]=vertices[:,[0,2]]@plane[:2]+plane[2]
                size=sh.Polygon(vertices[:,[0,2]]).area
                if size>1e-7:
                    output.append(vertices)
                    area+=size
            assert abs(area-keep.area)<.06
        append(patches,addr,data,mask,output)


def bake():
    patches={}
    eaves(patches)
    tower(patches)
    db=Source()
    try:
        for area,owner,bounds in wells(db):
            for _,mat,addr,data in meshes(area,{owner},{"Stone","BeaconBrick","Timber"}):
                append(patches,addr,data,*open_well(data,bounds))
    finally:
        db.close()
    target=PLACES/"flight_clearance.bin"
    tmp=target.with_suffix(".part")
    tmp.write_bytes(encode([],patches))
    tmp.replace(target)


if __name__=="__main__":
    bake()
