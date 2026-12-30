"""Read back the 13 installed pages and verify gauge, grade, toe and seam."""
import json
import subprocess

import numpy as np

import depot_rail as bake
from depot38 import output, plans
from rail36_pack import raw


def toe(point, page, index):
    origin, fields = bake.unpack(index[page])
    tint = ((np.array([185,188,192])/255 + .055)/1.055)**2.4
    mask = np.max(abs(fields[2][::4,:3]-tint),axis=1) < .0001
    left,right = np.split(fields[0].reshape(-1,4,3)[mask].astype(float)+origin,2)
    axis = (left[:,:2]+left[:,3:1:-1]+right[:,:2]+right[:,3:1:-1])*.25
    span = axis[:,1]-axis[:,0]
    along = np.clip(((point-axis[:,0])[:,[0,2]]*span[:,[0,2]]).sum(1) /
                    (span[:,[0,2]]**2).sum(1),0,1)
    delta = axis[:,0]+along[:,None]*span-point
    dist = np.linalg.norm(delta[:,[0,2]],axis=1)
    return dist.min(), abs(delta[dist.argmin(),1])


def main():
    index = json.loads((bake.RAIL/"lines.json").read_bytes())
    base = json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",
                                              "72004d762:game/terrain/rails/lines.json"]))
    packed = bake.bake(base)
    for page,data in packed.items():
        assert data == raw(index[page]), page
    info = []
    spec = bake.source()
    design = plans()
    for k,(start,count,pages) in zip([1966]*4+[1972]*3+[1975]+[1978]*2,bake.YARDS,strict=True):
        h = design[k]
        anchor = h["位置"]
        direction = np.array([anchor["往右"], anchor["往屋里"]])
        direction /= np.linalg.norm(direction[0])
        low = anchor["一楼地板海拔"]
        a,b,c,d = h["体量"][0]["范围"]
        requested = bake.profile(spec,start,count)
        verts, shoulders = [], []
        for page in pages:
            origin, fields = bake.unpack(index[page])
            actual = bake.heads(origin,fields)
            old = bake.heads(*bake.unpack(base[page]))
            assert abs(actual[:,:,[0,2]]-old[:,:,[0,2]]).max() < 1.e-5
            verts.append(actual)
            if page in (503,523):
                shoulder = fields[0].reshape(24,-1,3)[0] + origin
                local = (shoulder[:,[0,2]]-anchor["门面正中"]) @ direction.T
                shoulders.extend(-local[(local[:,0]>a)&(local[:,0]<c),1])
        path = np.concatenate(verts)
        points = path.reshape(-1,3)
        xy = points[:,[0,2]]
        dist = abs(points[:,1]-requested(xy))
        prev = bake.JOINS[pages[0]]
        offset, rise = toe(points[0],prev,index)
        assert rise < .001
        uv = (xy-anchor["门面正中"]) @ direction.T
        inside = (uv[:,0]>a)&(uv[:,0]<c)&(uv[:,1]>b)&(uv[:,1]<d)
        worst = np.max(np.abs(points[inside,1]-low)) if inside.any() else None
        if worst is not None:
            assert worst < .001
        delta = path[:,1]-path[:,0]
        slope = np.max(abs(delta[:,1])/np.linalg.norm(delta[:,[0,2]],axis=1))
        info.append([k, start, "/".join(map(str,pages)),prev,*points[0,[0,2]].round(3),
                     round(offset,4),round(rise,6),round(dist.max(),4),round(100*slope,3),
                     inside.sum(), round(worst,6) if worst is not None else "",
                     round(min(shoulders),4) if shoulders else ""])
    output("profiles.csv","库号 分段首索引 网格页 道岔相邻页 道岔X 道岔Y 原有水平偏差 道岔高差 接坡最大调整 最大坡度百分比 库内轨顶端点含重复 库内端点最大高差 土肩离墙",info)
    print(len(info),"routes",len(packed),"pages, all gauge/plan/seam checks passed")


if __name__=="__main__":
    main()
