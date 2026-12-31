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
    if name=="b_feng":
        maple_bus(groups[0],axle,plates)
    return groups,plates


def surface(entries):
    vertices=[]
    triangles=[]
    base=0
    for p,n,faces,rgb,kind,bank in entries:
        ao=.71+.29*np.clip(p[:,1]*1.5,0,1)
        v=np.column_stack([p,n,np.tile(rgb,(len(p),1)),ao,np.tile([kind,bank],(len(p),1))])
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


def maple_bus(entries, axles, plates):
    """Restore the small parts lost in the reduced Maple bus shell."""
    # Local -Z is the nose. The two original rims contain only a few
    # triangles and their fitted centres differ from the contact points.
    returns = []
    for i, (p, n, q, rgb, kind, bank) in enumerate(entries):
        center = p[q].mean(axis=1)
        x, y, z = center.T
        old = np.zeros(len(q), dtype=bool)
        for axle in (2.44, -2.22):
            old |= (np.abs(x)>.85) & (np.hypot(y-.462, z-axle)<.455) & (kind in (3,4))
        if np.allclose(rgb, (.034,.033,.044), atol=.002):
            old[:] = True
        if bank==1 or (bank==4 and abs(x).max()>1.):
            old[:] = True
        if rgb.max()<.06:
            # Inner cap triangles poke through the heavily reduced shell.
            # Retain them as returns in the adjacent panel's paint.
            nose = (z < -2.77) & (y<.94)
            crown = y>2.732
            for mask,paint in [(nose & (y<.69),(.37,.07,.04)),
                               (crown | (nose & (y>=.69)),(.94,.84,.67))]:
                mask &= ~old
                if mask.any():
                    returns.append((p,n,q[mask],np.array(paint),0,0))
                    old |= mask
        entries[i] = (p,n,q[~old],rgb,kind,bank)
    entries[:] = [a for a in entries if len(a[2])] + returns

    def ring(center, profile, color, kind=4, bank=0, sign=1, count=36):
        # Revolved section in the wheel's local YZ plane with an outward lip.
        points, normals, faces = [], [], []
        angles=np.arange(count)*np.pi*2/count
        for (u,r),(v,s) in zip(profile,profile[1:]):
            start=len(points)
            for t in angles:
                co,si=np.cos(t),np.sin(t)
                for a,b in ((u,r),(v,s)):
                    points.append([a*sign,co*b,si*b])
                    normals.append([(r-s)*sign,co*(v-u),si*(v-u)])
            for j in range(count):
                a=start+2*j
                b=start+2*((j+1)%count)
                if r:faces.append((a,a+1,b))
                if s:faces.append((a+1,b+1,b))
        add(np.array(points)+center,normals,faces,color,kind,bank)

    def add(points, normals, faces, color, kind, bank):
        normals=np.array(normals,dtype=float)
        normals/=np.linalg.norm(normals,axis=1)[:,None]
        q=np.array(faces)
        a,b,c=points[q].transpose(1,0,2)
        flip=(np.cross(b-a,c-a)*normals[q].mean(1)).sum(1)>0
        q[flip]=q[flip,::-1]
        entries.append((points,normals,q,np.array(color),kind,bank))

    def panel(x,y,z,w,h,r,d,color,kind=1,bank=0):
        # Extruded rounded bezel, including a 3mm rolled face.
        side=np.sign(z)
        pts=[]
        for sx,sy in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            start=len(pts)//5*np.pi*.5
            for t in np.linspace(start,start+np.pi/2,5):
                pts.append([(w*.5-r)*sx+r*np.cos(t),(h*.5-r)*sy+r*np.sin(t)])
        xy=np.array(pts)
        outer=xy.copy()
        outer*=1.-.006/np.array([w,h])
        q=[];verts=[];ns=[]
        for a in range(20):
            b=(a+1)%20
            dx,dy=xy[b]-xy[a]
            t=len(verts)
            for pt,depth in [(xy[a],-d),(xy[b],-d),(outer[b],0),(outer[a],0)]:
                verts.append([pt[0]+x,pt[1]+y,z+side*depth])
                ns.append([dy,-dx,.002*side])
            q.extend([(t,t+1,t+2),(t,t+2,t+3)])
            for pt in [outer[a],outer[b],[0,0]]:
                verts.append([pt[0]+x,pt[1]+y,z])
                ns.append([0,0,side])
            q.append((t+4,t+5,t+6))
        add(np.array(verts),ns,q,color,kind,bank)

    rubber=(.032,.033,.041)
    brass=(.64,.42,.19)
    steel=(.50,.53,.51)
    for i,z in enumerate((2.44,-2.22)):
        axles[i]=[1.035,.458,z]
        for side in (-1,1):
            hub=np.array([1.035*side,.458,z])
            ring(hub,[(-.154,.31),(-.15,.42),(-.11,.458),(.107,.458),(.149,.421),
                      (.159,.361),(.151,.304),(.108,.284)],rubber,3,sign=side)
            ring(hub,[(.110,.311),(.155,.316),(.164,.29),(.129,.26),(.129,0)],steel,sign=side)
            ring(hub,[(.129,.187),(.155,.184),(.171,.144),(.175,0)],brass,sign=side)
            for t in np.arange(8)*np.pi/4:
                bolt=hub+[0,.223*np.cos(t),.223*np.sin(t)]
                ring(bolt,[(.129,.021),(.154,.018),(.154,0)],rubber,1,sign=side,count=8)
    for z in [-4.232,4.264]:
        panel(0,.50,z,.49,.18,.028,.093,steel,4)
        panel(0,.50,z+np.sign(z)*.006,.45,.15,.016,.007,(.47,.043,.029))
        plates.append([0,.50,round(z+np.sign(z)*.006,4)])
    for side in [-1,1]:
        panel(.825*side,.721,-4.225,.452,.172,.075,.25,(.43,.103,.052),0)
        panel(.825*side,.721,-4.235,.403,.126,.058,.014,rubber)
        panel(.785*side,.721,-4.242,.266,.085,.042,.009,(1.,.905,.73),5,1)
        panel(.97*side,.721,-4.242,.065,.085,.031,.009,(1.,.38,.046),5,3)
    panel(0,2.875,-2.838,.946,.286,.091,.314,(.94,.84,.67),0)
    panel(0,2.875,-2.85,.899,.24,.074,.017,(.016,.029,.035))
    # A destination blind with the local name. No invented route number.
    return entries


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
    ax=axles(parts,name)
    groups,plates=assemble(parts,name,plate,ax)
    stream=[]
    banks=set()
    moving=[]
    counts=[0]*3
    for group in groups:
        if not group:
            continue
        v,q=surface(group)
        joints = wheel_map(v, q, ax) if not stream else np.zeros((len(v),2),dtype="<f4")
        if not stream:
            banks.update(v[v[:,10]==5,11].astype(int).tolist())
            for i in range(len(ax)):
                for sign in [-1,1]:
                    wheel = (joints[:,0]==i+1) & (joints[:,1]==sign)
                    moving.append(int(wheel[q[:,0]].sum()))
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
    return struct.pack("<I",len(data))+zlib.compress(data,6),dict(
        wheel_faces=moving,lights=sorted(banks),axles=np.round(ax,5).tolist(),plates=plates,ink=ink,region=region,faces=counts,
        length=round(float(max(p[:,0].max() for p,*_ in parts)-min(p[:,0].min() for p,*_ in parts)),3))


if __name__=="__main__":
    TARGET.mkdir(exist_ok=True)
    book={}
    for name,sha,raw in sources():
        data,info=bake(name,raw)
        (TARGET/(name+".bin")).write_bytes(data)
        book[name]=dict(info,source=sha)
        print(name,info["faces"],len(info["axles"]),len(info["plates"]),flush=True)
    (TARGET/"catalog.json").write_bytes((json.dumps(book,indent=1)+"\n").encode("utf8"))
