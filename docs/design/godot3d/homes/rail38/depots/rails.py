"""Measure the paired railhead top strips in the actual game, not a plan overlay."""
import json
import struct
import zlib
from pathlib import Path
import numpy as np
from depot38 import plans, output, OUTPUT

RAIL = Path("game/terrain/rails")


def centre_segments(anchor):
    color = ((np.array([185, 188, 192])/255 + .055)/1.055)**2.4
    for i, (x, y, z, n, pos, packed, raw) in enumerate(json.loads((RAIL/"lines.json").read_bytes())):
        if np.linalg.norm(np.subtract((x,z),anchor)) > 350:
            continue
        with (RAIL/f"line_{n:02d}.bin").open("rb") as fp:
            fp.seek(pos)
            data = zlib.decompress(fp.read(packed))
        assert len(data) == raw
        a, b, c = struct.unpack_from("<III", data)
        points = np.frombuffer(data, "<f4", a//4, 24).reshape(-1,4,3) + [x,y,z]
        tint = np.frombuffer(data, "<f4", c//4, 24+a+b).reshape(-1,4,4)
        top = points[np.max(abs(tint[:,0,:3]-color),axis=1)<.0001]
        if not top.size:
            continue
        left, right = np.split(top, 2)
        assert np.max(abs(np.linalg.norm(left-right, axis=2) - 1.44)) < .003
        u = (left+right)/2
        yield i, (u[:,:2]+u[:,3:1:-1])/2


def main():
    data = json.loads((OUTPUT/"index.json").read_bytes())
    findings = []
    clashes = []
    for k,h in sorted(plans().items()):
        pos = h["位置"]
        origin = pos["门面正中"]
        floor = pos["一楼地板海拔"]
        ax = np.array([pos["往右"],pos["往屋里"]])
        ax /= np.linalg.norm(ax[0])
        if k == 1978:
            ax = ax[::-1]
        segments = list(centre_segments(origin))
        for x,y,z,_,w,height,_kind,_ in data["doors"][str(k)]:
            if w < 4:
                continue
            gate = np.array([x,z])-origin
            u,v = gate @ ax.T
            spans = []
            refs = set()
            for page, points in segments:
                uv = (points[:,:,[0,2]]-origin) @ ax.T
                for row, xyz in zip(uv, points):
                    if np.min(abs(row[:,1]-v)) > 1.75:
                        continue
                    if min(row[:,0]) > u+8 or max(row[:,0]) < (-39 if k!=1978 else -10):
                        continue
                    refs.add(page)
                    t = np.clip((u-row[0,0])/(row[1,0]-row[0,0]),0.,1.)
                    a,b = row[0] + t*(row[1]-row[0])
                    loc = xyz[0] + t*(xyz[1]-xyz[0])
                    spans.append((abs(u-a), abs(v-b), *loc))
            gap, side, tx, alt, tz = min(spans)
            # Look for *actual* planar penetration of secondary rooms by rail centrelines.
            from shapely.geometry import LineString, box
            contact = []
            for room in h["里面"][0]["房间"]:
                if "库" in room["名"]:
                    continue
                bounds = box(*room["范围"])
                points = []
                for page, pairs in segments:
                    if page not in refs:
                        continue
                    for pair in pairs:
                        uv = (pair[:,[0,2]] - origin) @ ax.T
                        if k == 1978:
                            uv = uv[:,::-1]
                        cut = LineString(uv).intersection(bounds)
                        if cut.length > .01:
                            xz = np.array(cut.coords) @ (ax[::-1] if k == 1978 else ax) + origin
                            points.extend(xz.tolist())
                if points:
                    runs = sorted(points, key=lambda q: np.subtract(q,origin) @ ax[0])
                    clashes.append([k,round(x,3),round(z,3),room["名"],
                                    *[round(val,3) for val in runs[0]+runs[-1]]])
                    contact.append(room["名"])
            caption = ("图纸库门设在终点之外" if k in {1966,1972}
                       else "库内地板高于门下轨顶" if k==1975
                       else "穿过图上红色止挡")
            findings.append([k, round(x,3),round(z,3),w,height,
                             "/".join(str(i) for i in sorted(refs)),
                             *[round(float(m),3) for m in (tx,tz,alt,gap,side,alt-floor,
                                                             floor+height-alt-4.45)],caption+'；轴线经过'+'、'.join(contact) if contact else caption])
    output("crossings.csv","编号 门X 门Y 房间 起X 起Y 止X 止Y",clashes)
    assert len(findings)==7
    output("gates.csv","编号 门X 门Y 净宽 现场洞高 轨页从0起 轨X 轨Y 轨顶 轴向缺口 侧向差 轨顶减地板 门楣余高 需地图确认",findings)


if __name__ == "__main__":
    main()
