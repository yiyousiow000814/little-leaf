"""Compare the five rescue skins against the two in-game track streams."""

import csv
import json
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np
import shapely as sh

sys.path.insert(0, str(Path("tools/country").resolve()))
from rail36_envelope import poses, segments


def main():
    dest = Path(__file__).parent
    records = json.loads(
        subprocess.check_output(
            [
                "git",
                "-c",
                "gc.auto=0",
                "show",
                "c99e56ce:docs/design/world/codex/城外/全图/铁路高度.json",
            ]
        )
    )["铁路分段"]
    report = []
    track = {26: [], 31: []}
    for route, name, pairs in segments():
        if route in track:
            track[route].append(pairs)
    home = Path("game/terrain/trainbridges")
    bank = (home / "rescue.bin").read_bytes()
    with (dest / "clear.csv").open("w", newline="", encoding="utf8") as fp:
        table = csv.writer(fp, lineterminator="\n")
        table.writerow(
            [
                "id",
                "route",
                "samples",
                "min_gap_m",
                "nominal_m",
                "max_board_level_diff_m",
                "mouth_x",
                "mouth_z",
            ]
        )
        for sid, edge, n, s, block, stair, *_ in json.loads(
            (home / "rescue.json").read_bytes()
        ):
            route = 26 if sid < 54 else 31
            seg = np.vstack(track[route])
            pts = seg[
                np.linalg.norm(seg[:, 0, ::2] - np.mean(edge, axis=0)[:2], axis=1) < 108
            ]
            assert np.linalg.norm(pts[1:, 0] - pts[:-1, 1], axis=1).max() < 0.003
            path = np.vstack((pts[:, 0], pts[-1, 1]))
            raw = zlib.decompress(bank[block[0] : block[0] + block[1]])
            mesh = np.frombuffer(raw, "<f4").reshape(-1, 3, 6)
            # Rail-facing edges of actual runtime triangles, no sampling between joints.
            skin = mesh[mesh[:, 0, 5] == 1]
            lines = []
            for t in skin:
                q = t[np.abs(t[:, 4]) < 1e-4]
                if len(q) == 2:
                    lines.append(q[:, [0, 2]])
            seam = sh.MultiLineString(lines)
            assert abs(seam.length - s[-1]) < 0.01
            a = poses(path, 0.1)
            q = a[:, 2:5]
            body = np.array(
                [
                    q + width * a[:, 5:8] + h * a[:, 8:11] + end * a[:, 11:14]
                    for h in [0.0, 4.60]
                    for end in [-9.8, 9.8]
                    for width in [-1.8, 1.8]
                ]
            )
            swept = sh.convex_hull(sh.multipoints(body.transpose(1, 0, 2)[:, :, ::2]))
            gap = sh.distance(swept, seam).min()
            center = sh.LineString(path[:, ::2])
            pts = np.array(edge)
            u = sh.line_locate_point(center, sh.points(pts[:, :2]))
            chain = np.r_[
                0, np.linalg.norm(np.diff(path[:, ::2], axis=0), axis=1).cumsum()
            ]
            err = np.max(np.abs(pts[:, 2] - np.interp(u, chain, path[:, 1]) - 1.10))
            mouth = np.array(
                [np.interp(stair[0], s, v) for v in np.column_stack((pts[:, :2], n)).T]
            )
            a, b = mouth[:2] + 3.12 * mouth[2:]
            table.writerow(
                [
                    sid,
                    route,
                    len(q),
                    round(gap, 5),
                    round(center.distance(seam), 5),
                    round(err, 5),
                    round(a, 3),
                    round(b, 3),
                ]
            )
            assert gap > 0.055, (sid, gap)
            original = np.array(
                [
                    r[:3]
                    for f in records
                    if f["线"] == ("横贯线" if route == 26 else "眠风环线")
                    for r in f["线形"]
                    if np.linalg.norm(pts[6, :2] - r[:2]) < 150
                ]
            )
            t = sh.line_locate_point(
                sh.LineString(original[:, :2]), sh.points(pts[:, :2])
            )
            alt = np.interp(
                t,
                np.r_[
                    0, np.linalg.norm(np.diff(original[:, :2], axis=0), axis=1).cumsum()
                ],
                original[:, 2],
            )
            for p, y, h in zip(pts, alt, np.interp(u, chain, path[:, 1]), strict=True):
                report.append(
                    [sid, *p, round(y, 5), round(h, 5), round(p[2] - 1.1 - y, 5)]
                )
    with (dest / "alignment.csv").open("w", newline="", encoding="utf8") as fp:
        table = csv.writer(fp, lineterminator="\n")
        table.writerow(
            [
                "id",
                "x",
                "z",
                "deck",
                "survey_rail",
                "game_rail",
                "deck_minus_1.1_minus_survey",
            ]
        )
        table.writerows(report)


if __name__ == "__main__":
    main()
