"""Verify the eight white/red buffers in the Crane junction block."""

import csv

import numpy as np
from depot_earth import DOC, T, chunk, read

tracks = read("城外/全图/铁路高度.json")["铁路分段"]
features = read("白鹤城/地图/小物件.geojson")["features"]
stops = [s for s in features if s["properties"]["kind"] == "bufstop"]

with (T / "places/junctions.bin").open("rb") as f:
    f.seek(908187)
    q = np.frombuffer(chunk(f), "<f4").reshape(1096, 3, 3)
    normals = chunk(f)
    colors = np.frombuffer(chunk(f), "<f4").reshape(1096, 3, 4)

with (DOC / "buffers.csv").open("w", encoding="utf-8-sig", newline="") as fp:
    writer = csv.writer(fp)
    writer.writerow(
        [
            "line_id",
            "triangle_start",
            "map_x",
            "map_z",
            "rail_end_x",
            "rail_end_z",
            "rail_end_h",
            "bar_x",
            "bar_z",
            "raw_base_h",
            "raw_top",
            "anchor_error_m",
        ]
    )
    for j in range(232, 1096, 108):
        assert np.all(np.rint(colors[j + 60 : j + 72, :, :3] * 255) == [198, 80, 55])
        x, y, z = q[j + 60 : j + 72].astype(float).mean((0, 1))

        def anchor(stop):
            a = stop["properties"]["angle"]
            return np.array(stop["geometry"]["coordinates"]) + 1.05 * np.array(
                [np.cos(a), np.sin(a)]
            )

        stop = min(stops, key=lambda s: np.linalg.norm(anchor(s) - [x, z]))
        err = np.linalg.norm(anchor(stop) - [x, z])
        assert err < 0.006
        i = min(
            range(780, 789),
            key=lambda k: np.linalg.norm(np.array(tracks[k]["线形"][-1][:2]) - [x, z]),
        )
        end = tracks[i]["线形"][-1]
        writer.writerow(
            [
                i,
                j,
                *stop["geometry"]["coordinates"],
                *end,
                round(x, 4),
                round(z, 4),
                round(y - 1.09, 4),
                round(q[j : j + 108, :, 1].max().item(), 4),
                round(err, 5),
            ]
        )
