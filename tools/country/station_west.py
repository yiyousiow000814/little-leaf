"""West station section (9942b0b0), shared paving and collision cut.

Run via station_paving.py. Use the designer's two polygons for removal,
not their bounding rectangles: the lane joins, walls and slopes stay intact.
"""
from collections import Counter

import numpy as np
import shapely as sh
from scipy.ndimage import map_coordinates

from station_edges import cut


def world_beds(survey, folder):
    for p in survey["人行道"]:
        if p["从"] is not None:
            continue
        grid = np.fromfile(folder / ("joint_" + p["名"] + ".dat"), "<f4").reshape(-1, 3)
        o = np.array(p["原点"])
        m = np.column_stack((p["往右"], -np.array(p["往屋里"])))
        m /= np.linalg.norm(m, axis=0)
        grid = grid.astype(float)
        grid[:, [0, 2]] = grid[:, [0, 2]] @ m.T + o[[0, 2]]
        grid[:, 1] += o[1]
        yield p["名"], grid.reshape(-1, 3, 3)


class West:
    def __init__(self, survey):
        self.zone = sh.union_all([sh.Polygon(r) for r in survey["第二段人行道的范围"]])
        assert self.zone.is_valid and len(self.zone.geoms) == 2
        self.tactile = np.array(survey["拿掉的盲道块"])
        self.counts = Counter()
        # Four surveyed lips sit just inside the sidewalk polygon. The
        # previous sidewalk rises through the stone sill by up to 20 cm.
        # Cut the door width plus 5 cm beneath each jamb only, not the
        # sloping lane or the whole frontage. Coordinates come from the
        # hinge side and the supplied opening width, independent of yaw.
        self.sills = []
        for shop in survey["房子"]:
            if shop["编号"] not in (17376, 17374, 17375, 17655):
                continue
            door = shop["门"]
            right = np.array(shop["往右"])
            right /= np.linalg.norm(right)
            front = right[::-1] * [-1, 1]
            half = door["宽"] / 2
            middle = door["门轴"][0] + door["推开往哪边转"] * half
            origin = np.array(shop["门面正中"]) + middle * right
            edges = ((right, half+.05), (-right, half+.05), (front, .40), (-front, .12))
            planes = [(axis[0], axis[1], limit-origin@axis) for axis, limit in edges]
            self.sills.append((origin, planes))
        assert len(self.sills) == 4
        # Convex clips work even for vertical kerb faces whose top view
        # would otherwise collapse to a line. Interpolate height and paint
        # directly on the original face. Keep its winding on both sides.
        parts = sh.get_parts(sh.constrained_delaunay_triangles(self.zone))
        self.tree = sh.STRtree(parts)
        points = sh.get_coordinates(sh.orient_polygons(parts)).reshape(-1, 4, 2)
        axes = np.diff(points, axis=1)[:, :, ::-1] * [-1, 1]
        self.planes = np.dstack((axes, -np.sum(axes * points[:, :-1], axis=2)))

    def replace(self, key, pos, v, c, near, patch):
        if key == "Asphalt" and pos == 3758046:
            # At the lane beside 17657 the 2.08 m straight asphalt edge
            # misses its articulated kerb by 5 mm. Slip a short return
            # under the kerb, continuing the pitch and the vertex colours.
            pair = [[8935.33, 7117.46], [8934.92, 7119.54]]
            hit = np.linalg.norm(v[near][:,:,None,[0,2]] - pair, axis=3) < .003
            face, = np.flatnonzero(hit.any(axis=1).all(axis=1))
            i = int(near[face])
            board = np.column_stack((v[i], c[i])).astype(float)
            a,b = board[hit[face].argmax(axis=0)]
            strip = np.array([b,a,a,b])
            strip[2:,0] += .012
            patch[i] = patch.get(i, [board]) + [strip]
        if key in ("Asphalt", "Drain"):
            return  # continuous road bed, including both bus-stop gaps
        xz = v[near][:, :, [0, 2]].astype(float)
        if key == "Marking" and pos == 19484888:
            # Only the two amber warning boxes and their studs share this
            # batch with white zebra paint. Select the complete assemblies.
            close = np.linalg.norm(xz.mean(1)[:, None, :] - self.tactile, axis=2)
            amber = (c[near, 0, 2] < .40) & (c[near, 0, 0] > .85)
            select = (close < 1.8) & amber[:, None]
            assert np.all(select.sum(axis=0) == 60)
            for k in near[select.any(axis=1)]:
                patch[int(k)] = []
            self.counts["warning"] += int(select.sum())
            return
        lo, hi = xz.min(axis=1), xz.max(axis=1)
        bounds = sh.box(lo[:, 0], lo[:, 1], hi[:, 0], hi[:, 1])
        select = sh.intersects(bounds, self.zone)
        full = select & sh.covers(self.zone, bounds)
        for i in near[full]:
            patch[int(i)] = []
        self.counts[key] += int(full.sum())
        for j in np.flatnonzero(select & ~full):
            i = int(near[j])
            faces = patch.get(i, [np.column_stack((v[i], c[i])).astype(float)])
            dirty = False
            for part in self.tree.query(bounds[j]):
                faces, clipped = subtract(faces, self.planes[part])
                dirty |= clipped
                if not faces:
                    break
            if dirty:
                patch[i] = faces
                self.counts[key] += 1
        if key == "Sidewalk":
            for origin, planes in self.sills:
                close = (lo < origin + 1).all(axis=1) & (hi > origin - 1).all(axis=1)
                for j in np.flatnonzero(close):
                    i = int(near[j])
                    faces = patch.get(i, [np.column_stack((v[i], c[i])).astype(float)])
                    remaining, removed = subtract(faces, planes)
                    if removed:
                        patch[i] = remaining
                        self.counts["sill"] += 1


def subtract(faces, planes):
    """Retain only the part outside the given convex bed or doorstep."""
    remaining, dirty = [], False
    for face in faces:
        poly = face
        outside = []
        for a, b, d in planes:
            poly, leftover = cut(poly, lambda q: a*q[:, 0] + b*q[:, 2] + d)
            if poly is None:
                break
            if leftover is not None:
                outside.append(leftover)
        if poly is None:
            remaining.append(face)
        else:
            remaining.extend(outside)
            dirty = True
    return remaining, dirty


def soil(survey, folder, x, z, before, level, shape):
    # Stamp all four grid vertices beneath each sampled point. Keep the
    # distance test local to each individual triangle, including gutters
    # and narrow end returns at the house line.
    reports = {}
    for name, bed in world_beds(survey, folder):
        pts = []
        for a, b, c in bed:
            i = np.linspace(0., 1., 1 + int(np.ceil(np.linalg.norm(a-b)/.08)))
            j = np.linspace(0., 1., 1 + int(np.ceil(max(np.linalg.norm(c-a),np.linalg.norm(c-b))/.08)))
            edge = a + i[:, None]*(b-a)
            pts.append((edge[:,None] + (c-edge[:,None])*j[:,None]).reshape(-1,3))
        pts = np.concatenate(pts)
        ax = pts[:,0]-x.min()
        az = pts[:,2]-z.min()
        for i in (-.055, 1.055):
            for j in (-.055, 1.055):
                idx = np.floor(ax+i).astype(int)*shape[1] + np.floor(az+j).astype(int)
                np.minimum.at(level, idx, pts[:,1]-.055)
        top = np.minimum(before, level).reshape(shape)
        gap = pts[:,1] - map_coordinates(top, [ax, az], order=1)
        assert gap.min() > .04, (name, gap.min())
        reports[name] = (len(bed), len(pts), round(float(gap.min()), 4))
    print("West bed, samples, min clearance", reports)
