"""B44. Rebuild just the two zeb5 strips and the refuge at Maiqiu.
Run from repo root. The offset-based village edits require the original bank.
"""
from pathlib import Path
from math import cos, sin, pi
import struct
import zlib
import numpy as np

HERE = Path("game/terrain/places")
CENTER = np.array([7589.4, 8505.2])
ANGLE = 2.857  # refuge runs in the direction of traffic
ROT = np.array([[cos(ANGLE), -sin(ANGLE)], [sin(ANGLE), cos(ANGLE)]])


def vertices(offset):
    with Path("game/wheat/village.bin").open("rb") as f:
        f.seek(offset)
        size, length = struct.unpack("<II", f.read(8))
        raw = zlib.decompress(f.read(length))
        assert len(raw) == size
        return np.frombuffer(raw, "<f4").reshape(-1, 3, 3).astype(float)


# Use the actual triangulated carriageway, including its camber.
road = vertices(4657422)
road = road[np.linalg.norm(road.mean(1)[:, [0, 2]] - CENTER, axis=1) < 12]
sides = road[:, 1:] - road[:, :1]
xz = sides[:, :, [0, 2]]
ok = abs(np.linalg.det(xz)) > 1e-7
inverse = np.linalg.inv(xz[ok])
origin = road[ok, 0]
rise = sides[ok, :, 1]


def point(u, v, lift):
    x, z = CENTER + ROT @ [u, v]
    uv = np.einsum("ij,ijk->ik", [x, z] - origin[:, [0, 2]], inverse)
    valid = (uv.min(1) >= -.001) & (uv.sum(1) <= 1.001)
    h = max(origin[valid, 1] + (uv[valid] * rise[valid]).sum(1))
    return x, h + lift, z


def strip(target, u, v, length, width, paint):
    cuts = np.linspace(u - length / 2, u + length / 2, 9)
    for x, y in zip(cuts, cuts[1:]):
        a, b, c, d = [point(i, j, .012) for i, j in (
            (x, v-width/2), (y, v-width/2), (y, v+width/2), (x, v+width/2))]
        target.extend([((a, b, c), paint), ((a, c, d), paint)])


def slab(out, center, outline, low, high, paint, cap):
    rim = [point(center+x, z, low) for x, z in outline]
    top = [point(center+x, z, high) for x, z in outline]
    for i in range(len(top)):
        a, b, c, d = rim[i-1], rim[i], top[i], top[i-1]
        out.extend([((a, d, c), paint), ((a, c, b), paint)])
        if cap:
            out.append(((point(center, 0, high), d, c), paint))


def build():
    markings, islands = [], []
    half, end = 1.60, 3.30 * 1.13
    for side, center in [(-1, (7588.4, 8501.8)), (1, (7590.4, 8508.6))]:
        u, v = ROT.T @ (center - CENTER)
        count = round(5*.98/.96)
        for i in range(count):
            strip(markings, u, v+(i-(count-1)/2)*.98, 3.20, .52, "fff3d5")
        strip(markings, 0., side*(.95*1.13-.20), 3.20, .40, "c79248")
        cx = side*(half+end)/2
        radius = .29
        rim = []
        for j, (dx, dz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            for t in np.linspace(j*pi/2, (j+1)*pi/2, 4+j%2):
                rim.append((dx*((end-half)/2-radius)+radius*cos(t),
                            dz*(.95*1.13-radius)+radius*sin(t)))
        slab(islands, cx, rim, -.018, .15, "e7d4ac", True)
        post = [(.088*cos(i*pi/3), .088*sin(i*pi/3)) for i in range(6)]
        slab(islands, cx, post, .15, .60, "4c6355", False)
        slab(islands, cx, post, .60, .74, "ebb245", False)
        slab(islands, cx, post, .74, .81, "4c6355", True)
    return markings, islands


def save(name, triangles):
    xyz = np.array([v for v, c in triangles])
    normals = np.cross(xyz[:, 2]-xyz[:, 0], xyz[:, 1]-xyz[:, 0])
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    rgb = np.array([list(bytes.fromhex(c+"ff")) for v, c in triangles])/255.
    assert np.isfinite(normals).all()
    with (HERE / ("mai_" + name + ".bin")).open("wb") as f:
        for channel in (xyz, normals.repeat(3, axis=0), rgb.repeat(3, axis=0)):
            f.write(channel.astype("<f4").tobytes())


if __name__ == "__main__":
    stripes, islands = build()
    assert len(stripes) == 192 and len(islands) == 192
    save("zebra", stripes)
    save("refuge", islands)
