"""Apply #740 c99e56ce's ten yard profiles to already indexed rail chunks.

Keep plan and gauge. The archive owner compresses bake()'s output alongside
the station replacement pages. No junction/segment in other lines is edited.
"""
import json
from pathlib import Path
import struct
import subprocess
import zlib

import numpy as np
import shapely as sh

RAIL = Path(__file__).resolve().parents[2] / "game/terrain/rails"
# profile fragment (zero based), consecutive fragment count, cached pages
YARDS = ((712, 1, [502]), (713, 1, [503]), (714, 1, [504]), (715, 3, [505,506]),
         (753, 1, [523]), (754, 1, [524]), (755, 1, [525]), (772, 3, [533,534]),
         (787, 1, [552]), (788, 1, [553,554]))


def unpack(row):
    x, y, z, n, pos, packed, original = row
    with (RAIL/f"line_{n:02d}.bin").open("rb") as fp:
        fp.seek(pos)
        data = zlib.decompress(fp.read(packed))
    assert len(data) == original
    off = 24
    fields = []
    for i, (count, width) in enumerate(zip(struct.unpack_from("<6I",data), (3,3,4,1,16,16))):
        fields.append(np.frombuffer(data, "<i4" if i == 3 else "<f4",
                                    count//4, off).reshape(-1,width).copy())
        off += count
    assert off == original
    return np.array([x,y,z]), fields


def profile(raw, first, count):
    rows = raw[first:first+count]
    assert rows[0]["起"] == 0 and all(row["起"] for row in rows[1:])
    pts = np.vstack([row["线形"] for row in rows])
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1))]
    points = pts[np.r_[True, np.diff(s)>1.e-6]]
    line = sh.LineString(points[:,:2])
    runs = np.unique(s)
    def target(xz):
        chain = sh.line_locate_point(line, sh.points(xz))
        return np.interp(chain, runs, points[:,2])
    return target


def heads(origin, fields):
    # Three formation strips, three ballast, two sets of nine for steel.
    q = fields[0].reshape(24,-1,4,3).astype(float) + origin
    left, right = q[10], q[19]
    assert np.max(abs(np.linalg.norm(left-right,axis=2)-1.44)) < .001
    mid = (left+right)/2
    return (mid[:,:2]+mid[:,3:1:-1])*.5


# Branch -> already rendered through rail at its toe. Some routes share
# the first metres: the baked branch starts after the survey origin.
JOINS = {502:505,503:505,504:505,505:496,523:525,524:525,525:520,533:165,552:553,553:540}


def splice(index, cached, page, xy, goal):
    if page not in JOINS:
        return goal
    parent = JOINS[page]
    if parent in cached:
        other = cached[parent]
    else:
        # The other rail might have a bridge, so find the steel top by
        # its material rather than by counting the formation strips.
        origin, arrays = unpack(index[parent])
        tint = ((np.array([185,188,192])/255 + .055)/1.055)**2.4
        top = np.max(abs(arrays[2][::4,:3]-tint), axis=1) < .0001
        left, right = np.split(arrays[0].reshape(-1,4,3)[top].astype(float)+origin,2)
        other = (left[:,:2]+left[:,3:1:-1]+right[:,:2]+right[:,3:1:-1])*.25
    track = other[:,:,[0,2]]
    diff = xy[:,:,None,:] - track[:,0]
    spans = track[:,1]-track[:,0]
    u = np.clip((diff*spans).sum(-1)/(spans*spans).sum(-1),0,1)
    distance = np.linalg.norm(diff - u[:,:,:,None]*spans,axis=-1)
    nearest = distance.argmin(axis=-1)
    rows = np.indices(nearest.shape)
    w = u[rows[0],rows[1],nearest]
    ref = other[nearest,0,1]*(1-w) + other[nearest,1,1]*w
    gap = distance.min(axis=-1)
    assert gap[0,0]<.25
    run = np.linalg.norm(xy-xy[0,0],axis=-1)
    # Maintain one level across the frog, then ease onto this siding's
    # profile. Leave the first 12 m after the fork for the transition.
    if page in (505, 525, 533, 553):
        limit = 21.
    else:
        limit = 31. if page==503 else 22.
    alpha = np.clip((run-10.)/(limit-10.),0,1)
    alpha = alpha*alpha*(3.-2.*alpha)
    return ref*(1.-alpha) + goal*alpha


def shoulder(verts, origin, page):
    # Trim only the buried formation shoulder adjacent to the Leaf workshop.
    # Its toes followed terrain through the wall around u=-33 m.
    if page not in (503,523):
        return
    edge = -1
    mid = (verts[10]+verts[19])*.5
    axis = verts[19]-verts[10]
    axis /= np.linalg.norm(axis,axis=2)[:,:,None]
    for band, corners in ((0,[0,1,2,3]), (1,[0,1])):
        for i in corners:
            # The surveyed railhead top is 70 mm wide. Recover its
            # centre by averaging opposing edges of each cross section.
            j = 3-i
            centre = (mid[:,i,:]+mid[:,j,:])*.5
            direction = axis[:,i,:]
            origin_xz = (8311.85,8355.78) if page==503 else (4990.47,7776.13)
            right = (-.9024,.431) if page==503 else (.9417,.3363)
            u = (centre[:,[0,2]] + origin[[0,2]]-origin_xz)@right
            reach = 33.15 if page==503 else 36.8
            inset = np.clip((reach+5.-abs(u))/3.,0,1)
            delta = (verts[band,:,i,:]-centre)*direction
            d = delta.sum(1)
            wanted = edge*(2.6-.46*inset)
            assert np.all(np.minimum(abs(d-edge*2.6),abs(d-wanted))<.005)
            if np.max(abs(d-wanted)) < 2.e-5:
                continue
            verts[band,:,i,:] += direction*(wanted-d)[:,None]


def sill_1975(xy, goal, gate):
    """Meet the Oasis shed's steel inserts, 9 mm above the 99.30 m slab."""
    center = np.array([gate[0], gate[2]])
    start = xy[:, 0]
    span = xy[:, 1] - start
    weight = ((center-start)*span).sum(1)/(span*span).sum(1)
    gap = np.linalg.norm(center-start-span*np.clip(weight, 0, 1)[:, None], axis=1)
    i = int(gap.argmin())
    assert gap[i] < .03 and 2 <= i < len(start)-2
    # A level chord over the sill. Blend into the surveyed approach
    # without touching the turnout or the adjoining page.
    y = goal.copy()
    level = gate[1] + .009
    y[i, :] = y[i-1, 1] = y[i+1, 0] = level
    y[i-1, 0] = y[i-2, 1] = max(goal[i-1, 0], level - .045)
    return y


def edit(index, cached, page, target):
    row = index[page]
    origin, a = unpack(row)
    mid = heads(origin, a)
    xy = mid[:,:,[0,2]]
    goal = splice(index, cached, page, xy, target(xy))
    return regrade(page, origin, a, goal)


def regrade(page, origin, a, goal):
    mid = heads(origin, a)
    xy = mid[:,:,[0,2]]
    if page == 533:
        gate = json.loads((RAIL.parent/'depots/index.json').read_bytes())['doors']['1975'][0]
        goal = sill_1975(xy, goal, gate)
    shift = goal - mid[:,:,1]
    assert abs(shift).max() < 3.5
    verts = a[0].reshape(24,-1,4,3)
    shoulder(verts, origin, page)
    if abs(shift).max() < 1.e-5:
        return a
    delta = shift[:,[0,1,1,0]]
    verts[:,:,:,1] += delta
    # Leave the base of each skirt in the soil if the bed rises.
    for band, corners in ((0,[0,1]),(2,[2,3])):
        for i in corners:
            verts[band,:,i,1] -= np.maximum(delta[:,i],0)
    q = a[0].reshape(-1,4,3)
    normal = np.cross(q[:,2]-q[:,0], q[:,1]-q[:,0])
    a[1][:] = np.repeat(normal/np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-12),4,axis=0)
    # Pitch sleepers and fittings on the same chords as the actual mesh,
    # using the along-track coordinate only. Do not lean the track sideways.
    ties = a[4]
    run = xy[:,1]-xy[:,0]
    length = np.linalg.norm(run,axis=1)
    tangent = run/length[:,None]
    def project(xz):
        diff = xz[:,None,:] - xy[None,:,0,:]
        dist = np.clip((diff*tangent).sum(2),0,length)
        d = (diff-dist[:,:,None]*tangent)**2
        seg = d.sum(2).argmin(1)
        station = dist[np.arange(len(xz)),seg]/length[seg]
        return seg, station
    center = ties[:,[3,11]].astype(float)+origin[[0,2]]
    seg, u = project(center)
    ties[:,7] += shift[seg,0] + (shift[seg,1]-shift[seg,0])*u
    pitch = (shift[:,1]-shift[:,0])/length
    # A cross-tie spans the normal; retain its original cross fall (zero).
    # Vertical switch stands and buffers stay upright.
    mask = (abs(ties[:,5]-.21)<.002) & (abs(ties[:,0]**2+ties[:,8]**2-.0625)<.002)
    ties[mask,4] += pitch[seg[mask]]*(ties[mask][:,[0,8]]*tangent[seg[mask]]).sum(1)
    slope = ties[mask,4]/.25
    ties[mask,1] = -slope*ties[mask,0]*.21/.25
    ties[mask,9] = -slope*ties[mask,8]*.21/.25
    assert np.max(abs(heads(origin,a)[:,:,1]-goal)) < 1.e-5
    return a


def source():
    path = "c99e56ce:docs/design/world/codex/城外/全图/铁路高度.json"
    return json.loads(subprocess.check_output(["git","-c","gc.auto=0","show",path]))["铁路分段"]


def bake(index):
    raw = source()
    result = {}
    cached = {}
    for first, count, pages in sorted(YARDS, key=lambda r: JOINS[r[2][0]] in JOINS):
        target = profile(raw, first, count)
        for page in pages:
            arrays = edit(index, cached, page,target)
            cached[page] = heads(np.array(index[page][:3]),arrays)
            result[page] = struct.pack("<6I",*[a.nbytes for a in arrays]) + b"".join(a.tobytes() for a in arrays)
    assert len(result)==13
    return result


if __name__ == "__main__":
    pages = bake(json.loads((RAIL/"lines.json").read_bytes()))
    print("CPU only", sorted(pages))
