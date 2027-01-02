"""Archive a complete candidate comparison without mixing frames across versions."""

import argparse
import gzip
import json
import re
from pathlib import Path

from PIL import Image
import report
import diagnostics as diag


def boots(root, out):
    rows = {}
    for name in ["first", "repeat"]:
        path = root / "start-new" / name
        log = (path / "run.log").read_text(encoding="utf8").splitlines()
        assert not any("ERROR:" in l for l in log)
        marks = {
            l.split()[1]: json.loads(l.split(" ", 2)[2])
            for l in log
            if l.startswith("BOOT ")
        }
        assert "plus5" in marks
        payload = (path / "rss.json").read_bytes()
        pre = next(l for l in log if l.startswith("MAI_BATCH2_INSTALL valid=true "))
        rows[name] = dict(
            ready_us=marks["settled"][0],
            peak_rss=max(i[2] for i in json.loads(payload)),
            renderer_bytes=marks["settled"][1],
            preflight_ms=int(re.search(r"preflight_ms=(\d+)", pre)[1]),
        )
        diag.save(
            out / (name + ".txt"),
            "\n".join(l.rstrip() for l in log if l and not l[0].isspace()),
        )
        (out / (name + "-rss.json.gz")).write_bytes(gzip.compress(payload, mtime=0))
    diag.save(out / "startup.json", json.dumps(rows, indent=2))


def pictures(old, root, out, ref, candidate):
    names = ("aafa6898", candidate)
    src = root / "joint"
    report.summarize(src, out)
    report.boards(old / "base", src, out, ref, candidate + " / review only")
    report.all_views(src, out, None)
    for part in ["day", "night"]:
        diag.grid(
            old / "joint",
            src,
            [k + part for k in ["11060", "11062", "11065", "13607"]],
            out / ("changes-" + part + ".jpg"),
            names,
        )
        diag.grid(
            old / "joint",
            src,
            [k + part for k in report.ROOMS],
            out / ("rooms-" + part + ".jpg"),
            names,
        )
    if (root / "neighbor/11096widenight.jpg").exists():
        keys = [k + t for t in ["day", "night"] for k in ["11096front", "11096wide"]]
        diag.grid(old / "neighbor", root / "neighbor", keys, out / "11096.jpg", names)
    if (root / "approach-new/samplenight.jpg").exists():
        for t in ["day", "night"]:
            keys = list(
                json.loads((report.HERE / "approaches.json").read_text(encoding="utf8"))
            )
            for i in range(0, len(keys), 5):
                diag.grid(
                    old / "approach-new",
                    root / "approach-new",
                    [k + t for k in keys[i : i + 5]],
                    out / ("gates-" + t + str(i // 5) + ".jpg"),
                    names,
                )


def windows(path):
    import struct

    values = [pair[0] for pair in struct.iter_unpack("<I", path.read_bytes())]
    elapsed = 0
    bins = [[] for i in range(6)]
    for v in values:
        bins[min(elapsed // 10000000, 5)].append(v)
        elapsed += v
    return [(sum(x > 16670 for x in part), len(part)) for part in bins]


def timing(root, out):
    raw = {}
    for key in ("joint", "all-open"):
        folder = root / key
        for source in sorted(folder.glob("*.us")):
            raw[key + "/" + source.stem] = windows(source)
    diag.save(out / "ten-seconds.json", json.dumps(raw, indent=1))


def measurements(root, out):
    timing(root, out)
    marks = [
        "|机位|原版 FPS|上次自动门 FPS|本次 FPS|平均毫秒|P99.9 毫秒|最慢 0.1% 均值毫秒|最长毫秒|超 16.67 毫秒|占比|",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    base = json.loads((report.HERE / "base/frames.json").read_text())
    prev = json.loads((report.HERE / "joint/joint-frames.json").read_text())
    for group, label in [("frames", "常规"), ("all-open-frames", "全开")]:
        f = out / (group + ".json")
        if not f.exists():
            continue
        for key, row in json.loads(f.read_text()).items():
            ref = base[key]["fps"] if label == "常规" else "—"
            before = prev[key]["fps"] if label == "常规" else "—"
            fields = [label + " " + key, ref, before] + [
                row[i] for i in ("fps", "mean_ms", "p999_ms", "tail_mean_ms", "max_ms")
            ]
            fields += [
                str(row["over"]) + "/" + str(row["frames"]),
                str(row["over_pct"]) + "%",
            ]
            marks.append("|" + "|".join(map(str, fields)) + "|")
    diag.save(out / "timing.md", "\n".join(marks))


def main(old, root, out, ref, candidate):
    out.mkdir(exist_ok=True, parents=True)
    boots(root, out)
    pictures(old, root, out, ref, candidate)
    for key in ["neighbor", "approach-new", "seams", "gates", "detail", "all-open"]:
        trace = root / key / "trace.log"
        if trace.exists():
            diag.events(root / key, out)
    if (root / "seams/stair2.jpg").is_file():
        diag.door_summary(root / "seams", out)
        tiles = Image.new("RGB", (960, 1620))
        for i in range(3):
            tiles.paste(
                Image.open(root / "seams" / ("stair" + str(i) + ".jpg")), (0, i * 540)
            )
        tiles.save(out / "basement.jpg", quality=95)
    if (root / "gates/trace.log").is_file() and any(
        l.startswith("FINAL ") for l in diag.read(root / "gates")
    ):
        diag.gates(root / "gates", out)
    if (root / "detail/lighting20.jpg").is_file():
        report.contact(
            root / "detail", ["lighting14", "lighting20"], out / "lawn.jpg", 2
        )
        report.contact(
            root / "detail",
            ["gate1", "gate43", "gate56", "gate63", "11059-cross", "11059-street"],
            out / "walk.jpg",
            2,
        )
        report.contact(
            root / "detail",
            ["11065-front", "11065-top", "59-stair", "59-wall", "59-over", "gate59"],
            out / "paths.jpg",
            2,
        )
    if (root / "all-open/11084day.us").is_file():
        diag.frames(root / "all-open", out, report.CASES[:3])

    measurements(root, out)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for name in ["old", "root", "out"]:
        p.add_argument(name, type=Path)
    p.add_argument("ref")
    p.add_argument("candidate")
    args = p.parse_args()
    main(args.old, args.root, args.out, args.ref, args.candidate)
