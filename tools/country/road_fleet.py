"""Bake #740 road fleet. Requires scipy, numpy and meshoptimizer 0.2.30a0.
Run from repo root. Positions in metres, bow forward (-Z), right positive X.
"""
from pathlib import Path
import json
import struct
import subprocess
import zlib

import meshoptimizer as opt
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

TARGET = Path("game/terrain/fleet")
REF = "b88a68fa5e66f60bc5d0f2899a89b23bead8483c:docs/design/world/codex/共用/车打磨/外形"
PLATES = {
    key: value.split("/") for key, value in zip(
        "dou hai sen xing feng he ying ye yan wu lu cen qiao dun pass sha yuan jiu yun".split(),
        ("2f6b45/fbf6e6 2f6f8f/ffffff 5a4632/f0dfb8 2c3350/f6d66b b63a30/fff3e0 "
         "ffffff/2a2a30 f0b9c9/7a3f55 2f9a86/fff6d8 a8543f/ffe9d0 8fa9a8/ffffff "
         "a9813f/fff8e4 6f9a50/fdfbe8 8a8f94/ffffff eef3f6/3d5f7f eef3f6/3d5f7f "
         "e0b45a/5a3f22 24465f/ffd98a 6f3f38/f3e2b8 dfe8f5/6d7fb8").split(), strict=True)
}


def sources():
    files = subprocess.check_output(["git", "ls-tree", REF]).decode().splitlines()
    assert len(files) == 109
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as process:
        for row in files:
            _, _, sha, filename = row.split()
            process.stdin.write((sha+"\n").encode())
            process.stdin.flush()
            length = int(process.stdout.readline().split()[2])
            raw = process.stdout.read(length)
            assert len(raw) == length and process.stdout.read(1) == b"\n"
            yield Path(filename).stem, sha, raw
        process.stdin.close()


def primitives(raw):
    assert raw[:4] == b"glTF"
    size = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20:20+size])
    assert len(gltf["meshes"]) == 1

    def values(key):
        acc = gltf["accessors"][key]
        view = gltf["bufferViews"][acc["bufferView"]]
        dtype = {5123:"<u2", 5125:"<u4", 5126:"<f4"}[acc["componentType"]]
        start = 28 + size + view.get("byteOffset",0) + acc.get("byteOffset",0)
        count = acc["count"] * (3 if acc["type"] == "VEC3" else 1)
        assert "byteStride" not in view
        return np.frombuffer(raw, dtype, count, start).reshape(-1,3)

    for part in gltf["meshes"][0]["primitives"]:
        p = values(part["attributes"]["POSITION"])
        n = values(part["attributes"]["NORMAL"])
        faces = values(part["indices"]).astype(np.int32)
        mat = gltf["materials"][part["material"]]["pbrMetallicRoughness"]
        rgb = np.array(mat.get("baseColorFactor",[1.]*4)[:3])
        yield p,n,faces,rgb


def local(p):
    return p[:,[2,1,0]] * [1,1,-1]


def axles(parts, name):
    if name in ("a_dun","car_xuemo","car_lvdai"):
        return []
    rubber = np.concatenate([p for p,_,_,rgb in parts if abs(rgb[0]-.034)<.0001])
    contacts = np.sort(rubber[(rubber[:,1]<.074) & (rubber[:,2]>.17),0])
    centers = [np.mean([q.min(),q.max()]) for q in
               np.split(contacts,np.flatnonzero(np.diff(contacts)>.52)+1) if len(q)]
    result=[]
    for x in centers:
        pts=rubber[(abs(rubber[:,0]-x)<.47)&(rubber[:,2]>.15)]
        low=pts[pts[:,1]<.10]
        z=(low[:,2].min()+low[:,2].max())/2
        radius=(pts[:,1].max()+pts[:,1].min())/2
        result.append([float(z),float(radius),float(-x)])
    return result


def material(rgb,p):
    if np.allclose(rgb,[1,.738,.342],atol=.002):
        return 5,1
    if np.allclose(rgb,[.871,.323,.023],atol=.002):
        return 5,2
    if np.allclose(rgb,[1,.799,.509],atol=.002) or np.allclose(rgb,[1,.905,.73],atol=.002):
        return 5,1
    if np.allclose(rgb,[.687,.037,.028],atol=.002) or np.allclose(rgb,[1,.102,.072],atol=.002):
        return 5,2
    if np.allclose(rgb,[1,.624,.05],atol=.002):
        return 5,3
    if np.allclose(rgb,[.034,.033,.044],atol=.002) or rgb.max()<.028:
        return 3,0
    if rgb.min()>.28 and rgb.max()<.9 and np.ptp(rgb)<.15:
        return 4,0
    if np.allclose(rgb,[1,.791,.456],atol=.002):
        return 4,0
    if p[:,1].min()>.28 and abs(p[:,2]).max()<.75 and rgb[0]>.20 and rgb[1]<.52*rgb[0]:
        return 8,0
    return 0,0


def assemble(parts,name,plate,axle):
    # #740 exports the white number plates and windows as one material.
    # Split by triangles, never by changing the entire material to glass.
    plates=[]
    groups=[[],[]]
    floor=min(p[:,1].min() for p,_,_,_ in parts)
    for p,n,faces,rgb in parts:
        positions=local(p)
        positions[:,1]-=floor
        if name in ("car_xing","p_xing"):
            positions[:,1]+=.13*np.clip((positions[:,1]-.88)/.33,0.,1.)
        normal=local(n)
        a,b,c=positions[faces].transpose(1,0,2)
        flipped=np.einsum("ij,ij->i",np.cross(b-a,c-a),normal[faces].mean(1))>0
        faces[flipped]=faces[flipped,::-1]
        if np.allclose(rgb,.8):
            glass=np.ones(len(faces),bool)
            for sign in [-1,1]:
                panel=positions[faces]
                mask=((np.abs(panel[:,:,0])<.228).all(1) &
                      (np.ptp(panel[:,:,2],axis=1)<.002) &
                      (sign*panel[:,:,2].mean(1)>.95) &
                      (np.ptp(panel[:,:,0],axis=1)>.39) &
                      (np.ptp(panel[:,:,1],axis=1)<.17) & (panel[:,:,1].mean(1)<1.22))
                if mask.sum()==1 and name in ("a_sen","g_xing"):
                    mask |= (np.abs(panel[:,:,2].mean(1)-panel[mask][0,:,2].mean())<.002) & (np.abs(panel[:,:,0]).max(1)<.225)
                if mask.sum() in (1,2):
                    center=panel[mask].reshape(-1,3)
                    plates.append(((center.max(0)+center.min(0))*.5).round(5).tolist())
                    glass[mask]=False
            if glass.any():
                groups[1].append((positions,normal,faces[glass],np.ones(3),0,0))
            if glass.all():
                continue
            faces=faces[~glass]
            rgb=(np.array(list(bytes.fromhex(plate)))/255.)**2.2
            kind,bank=1,0
        else:
            kind,bank=material(rgb,p)
            if p[:,0].min()>.65 and rgb.max()>.97 and rgb.min()>.42 and p[:,1].max()<1.45:
                kind,bank=5,1
            if p[:,0].max()<-.7 and rgb[0]>.6 and rgb[1]<.08 and rgb[2]<.12:
                kind,bank=5,2
            if np.allclose(rgb,[1,.651,.144],atol=.002):
                kind,bank=5,4
        groups[0].append((positions,normal,faces,rgb,kind,bank))
    for q in axle:
        q[1]-=float(floor)
    return groups,plates


def surface(entries):
    vertices=[]
    triangles=[]
    base=0
    for p,n,faces,rgb,kind,bank,*rig in entries:
        ao=.71+.29*np.clip(p[:,1]*1.5,0,1)
        v=np.column_stack([p,n,np.tile(rgb,(len(p),1)),ao,np.tile([kind,bank],(len(p),1))])
        if rig:
            v=np.column_stack([v,np.tile(rig[0],(len(p),1))])
        vertices.append(v)
        triangles.append(faces+base)
        base+=len(p)
    data=np.concatenate(vertices).astype("<f4")
    idx=np.concatenate(triangles).astype("<u4")
    # Weld identical corners after splitting the material seams.
    data,inverse=np.unique(data,axis=0,return_inverse=True)
    idx=inverse.ravel()[idx].astype("<u4")
    assert np.isfinite(data).all() and idx.max()<len(data)
    return data,idx


def wheel_map(v, faces, ax):
    """Bind whole connected components only. No triangles straddle a moving seam."""
    joints = np.zeros((len(v), 2), dtype="<f4")
    if not ax:
        return joints
    p = v[:, :3]
    _, idx = np.unique(np.round(p, 4), axis=0, return_inverse=True)
    idx = idx.ravel()
    triangles = idx[faces]
    graph = coo_matrix((np.ones(triangles.size, dtype=np.uint8),
                        (triangles.ravel(), triangles[:, [1, 2, 0]].ravel())),
                       shape=(idx.max()+1,)*2)
    count, labels = connected_components(graph, directed=False)
    groups = labels[idx]
    for number, (x, r, z) in enumerate(ax, 1):
        radial = np.hypot(p[:, 1]-r, p[:, 2]-z)
        for side in (-1, 1):
            eligible = (np.abs(p[:, 0]-side*x) < max(.15, .48*r)) & (radial < r*1.045+.012)
            eligible[np.isin(groups, np.unique(groups[~eligible]))] = False
            # A suspension return or mudguard can also fit the envelope.
            # Keep only groups spanning the hub or reaching the contact patch,
            # and the inset hub hardware.
            low = np.full(count, np.inf)
            np.minimum.at(low, groups, radial)
            eligible &= (low[groups] < r*.82) | (v[:, 10] == 3)
            eligible[np.isin(groups, np.unique(groups[~eligible]))] = False
            joints[eligible] = [number, side]
    assert (np.ptp(joints[faces, 0], axis=1)==0).all()
    return joints


def ring_lod(v,faces,rate,error):
    # Never prune a whole grip or leave an open edge at a distance switch.
    flat=faces.ravel()
    dst=np.empty_like(flat)
    n=opt.simplify(dst,flat,np.ascontiguousarray(v[:,:3]),
                   target_index_count=int(len(flat)*rate),target_error=error)
    result=dst[:n].reshape(-1,3)
    if not n:return faces
    edges=np.stack((result,np.roll(result,1,axis=1)),axis=2).reshape(-1,2)
    _,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    if np.any(counts!=2):return faces
    # Each connected handle has genus one and hence F = 2V.
    if len(result)!=2*len(np.unique(result)):return faces
    return result


def simplify(v,idx,rate,error):
    # Preserve paint boundaries: vertices of different material must
    # never collapse into one another, even at the furthest range.
    parts=[]
    for m in np.unique(v[:,10]):
        q=idx[v[idx[:,0],10]==m].ravel()
        if not len(q):
            continue
        dst=np.empty_like(q)
        count=opt.simplify(dst,q,np.ascontiguousarray(v[:,:3]),
                           target_index_count=max(3,int(len(q)*rate)),target_error=error,options=opt.SIMPLIFY_PRUNE)
        parts.append(dst[:count] if count else q)
    return np.concatenate(parts).reshape(-1,3)


def bake(name,raw):
    region=name.split("_")[1]
    region={"xc":"xing","xuemo":"dun","lvdai":"dun"}.get(region,region)
    plate,ink=PLATES[region]
    if name.startswith("a_"):
        plate,ink="ffffff","b63a30"
    parts=list(primitives(raw))
    if name.startswith("b_"):
        from maple_shuttle import Coach, HALF_BAY
        from regional_shuttle import District
        source=np.concatenate([local(piece[0]) for piece in parts])
        size=np.ptp(source,axis=0)+[0,0,2*HALF_BAY]
        coach=Coach() if name=="b_feng" else District(region,size)
        ax=coach.axles
        groups,plates=coach.build()
        # Match the scaled body so steering pivots coincide with the hub centres.
        ax=[[x*getattr(coach,"sx",1.),y,z] for x,y,z in ax]
    else:
        ax=axles(parts,name)
        groups,plates=assemble(parts,name,plate,ax)
    extra={}
    stream=[]
    banks=set()
    moving=[]
    counts=[0]*3
    for group in groups:
        if not group:
            continue
        v,q=surface(group)
        if v.shape[1]==14:
            joints=v[:,12:]
            v=v[:,:12]
            assert (np.ptp(joints[q],axis=1)==0).all()
        else:
            joints = wheel_map(v, q, ax) if not stream else np.zeros((len(v),2),dtype="<f4")
        if not stream:
            banks.update(v[v[:,10]==5,11].astype(int).tolist())
            for i in range(len(ax)):
                for sign in [-1,1]:
                    wheel = (joints[:,0]==i+1) & (joints[:,1]==sign)
                    moving.append(int(wheel[q[:,0]].sum()))
        if name.startswith("b_"):
            def reduce_parts(faces,ratio,error):
                ids,keys=np.unique(joints[faces[:,0]],axis=0,return_inverse=True)
                reduced=[]
                for k,rig in enumerate(ids):
                    fn=ring_lod if rig[1]==8 and rig[0]==0 else simplify
                    reduced.append(fn(v,faces[keys.ravel()==k],ratio,error))
                return np.vstack(reduced)
            mid=reduce_parts(q,.39,.005)
            far=reduce_parts(mid,.20,.022)
        else:
            mid=simplify(v,q,.39,.005)
            far=simplify(v,mid,.20,.022)
        # Shared vertices, one index buffer per distance.
        indices=[]
        for level,faces in enumerate((q,mid,far)):
            counts[level]+=len(faces)
            indices.append(faces.astype("<u4").tobytes())
        stream.extend([v[:,:3].tobytes(),v[:,3:6].tobytes(),v[:,6:10].tobytes(),
                       v[:,10:].tobytes(),joints.tobytes(),*indices])
    data=b"".join(struct.pack("<I",len(buf))+buf for buf in stream)
    length=max(p[:,0].max() for p,*_ in parts)-min(p[:,0].min() for p,*_ in parts)
    if name.startswith("b_"):
        points=np.concatenate([e[0] for e in groups[0]])
        length=np.ptp(points[:,2])
        assert np.allclose(np.ptp(points,axis=0),size,atol=.0001),(name,np.ptp(points,axis=0),size)
        assert abs(points[:,1].min())<.001
        markers=[[0.,2.795,-4.17,180],[0.,2.795,4.236,0],[-1.204,2.78,-3.12,-90],[1.204,2.78,-3.12,90]]
        if name=="b_feng":
            for at in markers:at[2]+=np.sign(at[2])*HALF_BAY
        else:
            e=coach.end
            markers=[[0.,2.795,-e-.35,180],[0.,2.795,e+.353,0],
                     [-1.204*coach.sx,2.78,-3.12*e/3.87,-90],[1.204*coach.sx,2.78,-3.12*e/3.87,90]]
            for at in markers:
                at[1]=2.546+(at[1]-2.546)*coach.deck/.67026049
        extra=dict(survey_length=round(float(np.ptp(source[:,2])),3),seats=coach.seats,gates=coach.gates,grips=np.round(coach.grips,4).tolist(),
                   pole_x=round(-.801*getattr(coach,'sx',1.),5),automatic=coach.automatic,
                   signs=np.round(markers,5).tolist(),steering=[.711*getattr(coach,"sx",1.),1.484,-3.445+getattr(coach,"cab_shift",0.)],
                   dimensions=np.ptp(points,axis=0).round(6).tolist())
    return struct.pack("<I",len(data))+zlib.compress(data,6),dict(
        wheel_faces=moving,lights=sorted(banks),axles=np.round(ax,5).tolist(),plates=plates,ink=ink,region=region,faces=counts,
        length=round(float(length),3),**extra)


if __name__=="__main__":
    TARGET.mkdir(exist_ok=True)
    book={}
    for name,sha,raw in sources():
        data,info=bake(name,raw)
        (TARGET/(name+".bin")).write_bytes(data)
        book[name]=dict(info,source=sha)
        print(name,info["faces"],len(info["axles"]),len(info["plates"]),flush=True)
    (TARGET/"catalog.json").write_bytes((json.dumps(book,indent=1)+"\n").encode("utf8"))
