"""Seat the existing Oat-25 bear for the Leaf hatchback clearance study only.
Run here with Python 3, Pillow and NumPy. Does not touch the animated crew GLB.
"""
from pathlib import Path
import io
import json
import struct

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
car = json.loads((HERE.parent/"source/车.json").read_text(encoding="utf-8"))
points = car["点"]
seat = np.array(points["驾驶座"])
axis = np.array(car["方向盘轴"])
hub = np.array(car["件"]["方向盘"]["轴心"])
src = (HERE.parents[2]/"assets/furniture/kitchen/crew/bear.glb.bin").read_bytes()
size = struct.unpack_from("<I", src, 12)[0]
model = json.loads(src[20:20+size])
raw = src[28+size:]
views = model["bufferViews"]
image = views[model["images"][0]["bufferView"]]
palette = np.asarray(Image.open(io.BytesIO(raw[image["byteOffset"]:])).convert("RGB"))/255.
bones = np.array([model["nodes"][j]["name"] for j in model["skins"][0]["joints"]])


def data(i):
    a = model["accessors"][i]
    kind = {5126:"<f4", 5125:"<u4", 5121:"u1", 5123:"<u2"}[a["componentType"]]
    count = {"VEC3":3, "VEC4":4, "VEC2":2, "SCALAR":1}[a["type"]]
    offset = views[a["bufferView"]].get("byteOffset",0) + a.get("byteOffset",0)
    return np.frombuffer(raw, kind, a["count"]*count, offset).reshape(-1,count)


def fit(xyz, bone):
    x,y,z = xyz
    side = 1 if x < 0 else -1  # Oat faces +Z. Car faces -Z.
    if bone == "Head":
        return np.array(points["眼_175"]) + [-.0095*x, .0092*(y-64.30), .1029-z*(.007 if z>0 else .0054)]
    if bone.startswith("Paw"):
        point = np.array(points["右手" if side>0 else "左手"])
        pad = point + [-(x+17*side)*.014, (z-1.1)*.014, (y-24.74)*.013+.023]
        # Compress the pad against the rim's near tangent, leaving the spokes clear.
        return pad + axis * max(0., .0123 - (pad-hub)@axis)
    if bone.startswith("Foot"):
        point = np.array(points["右脚" if side>0 else "左脚"])
        # The unmodified right pedal lies behind the wheel arch. Match the raised pedal.
        tip = -.7296 if side>0 else -.828
        return [point[0]-(x+side*6.36)*.018, .3178+.015*y+.0096*z, tip+.121-.016*z+.0085*y]
    if bone.startswith(("Calf","Thigh")):
        # Place each original trouser ring along the bent leg at its own pitch.
        leg = [
            (5.,.356,-.592 if side>0 else -.689,.080,12.,0.),
            (6.1,.393,-.579 if side>0 else -.665,.080,18.,0.),
            (9.4,.536,-.501 if side>0 else -.553,.088,33.,-.4),
            (11.,.636,-.446,.095,47.,-.7),
            (13.9,.652,-.355,.095,85.,-.9),
            (18.3,.611,-.166,.092,99.,-.3),
            (22.4,.593,.026,.087,95.,0.)]
        key,*channels = np.transpose(leg)
        height,depth,width,pitch,offset = (np.interp(y,key,col) for col in channels)
        alpha = np.deg2rad(pitch)
        radius = (z-offset)*.019
        return [seat[0]+side*width-(x+side*6.36)*.019, height+radius*np.sin(alpha), depth-radius*np.cos(alpha)]
    if bone.startswith(("Upper","Fore")):
        arm = [
            (25., .902,-.493,.160,107.,17.,1.),
            (26., .884,-.452,.168,111.,17.,1.),
            (30., .791,-.259,.192,109.,16.7,.5),
            (31., .776,-.213,.197,96.,16.5,.1),
            (32., .794,-.167,.199,61.,16.,0.),
            (35., .876,-.048,.196,50.,14.,0.),
            (38., .939,.051,.182,24.,14.,0.),
            (42.,1.006,.103,.161,6.,14.,0.)]
        key,*channels = np.transpose(arm)
        height,depth,width,pitch,center,offset = (np.interp(y,key,col) for col in channels)
        alpha = np.deg2rad(pitch)
        radius=(z-offset)*.014
        return [seat[0]+side*width-(x+side*center)*.013, height+radius*np.sin(alpha), depth-radius*np.cos(alpha)]
    assert bone == "Body"
    u=(y-19.74)/25.
    height=.515+.555*u
    return [seat[0]-.0146*x,height,min(.106+.215*(height-.51),.01+.113*u-.012*z)]


def mesh(i):
    p = model["meshes"][i]["primitives"][0]
    a = p["attributes"]
    src_xyz = data(a["POSITION"])
    joints = data(a["JOINTS_0"])
    primary = data(a["WEIGHTS_0"]).argmax(axis=1)
    owners = bones[joints[np.arange(len(primary)),primary]]
    xyz = np.array([fit(pt,owner) for pt,owner in zip(src_xyz,owners)])
    idx = data(p["indices"]).reshape(-1,3)
    if "COLOR_0" in a:
        colors = data(a["COLOR_0"])
    else:
        u,v = (data(a["TEXCOORD_0"])*[palette.shape[1],palette.shape[0]]).astype(int).T
        colors = np.column_stack((palette[v,u]**2.2,np.ones(len(xyz))))
    return xyz,idx,colors


def write(group, stream):
    verts,triangles,rgba = [],[],[]
    n=0
    for i in group:
        pts,idx,colors=mesh(i)
        verts.append(pts)
        triangles.append(idx.astype(int)+n)
        rgba.append(colors)
        n+=len(pts)
    xyz,idx,colors = map(np.concatenate,(verts,triangles,rgba))
    a,b,c = xyz[idx].transpose(1,0,2)
    normal = np.zeros_like(xyz)
    cross = np.cross(b-a,c-a)
    for column in idx.T:
        np.add.at(normal,column,cross)
    length=np.linalg.norm(normal,axis=1)
    normal[length<1e-9]=[0,1,0]
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    stream.write(struct.pack("<II",len(xyz),idx.size))
    for buf in (xyz,normal,colors):
        stream.write(buf.astype("<f4").tobytes())
    stream.write(idx[:,[0,2,1]].astype("<u4").tobytes())


if __name__ == "__main__":
    with (HERE/"seated.bin").open("wb") as stream:
        # Fore.R, trousers, uniform. Tail tucked out of view against the backrest.
        write([0,2,4],stream)
        write([1,5],stream)
