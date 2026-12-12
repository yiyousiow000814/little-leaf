"""Build a compact visual review from exact-revision native game captures."""
from __future__ import annotations

import argparse
import base64
from collections import Counter
from hashlib import sha256
from html import escape
import json
from math import isclose, isfinite
from pathlib import Path
import struct


SPECIES = ("bunny", "fox", "bear")
FACINGS = ("south", "east", "north", "west")


def _read_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: expected a capture manifest")
    return data


def _load(directory, name, revision, fixture):
    manifest = _read_json(directory / f"{name}.json")
    if (
        manifest["source_revision"] != revision
        or manifest["fixture_sha256"] != sha256(fixture.read_bytes()).hexdigest()
        or manifest["player_save_used"] is not False
        or manifest["save_requests"] != 0
        or tuple(manifest["viewport"]) != (1360, 880)
        or manifest["wall_detail"] is not False
        or not isinstance(manifest["display"], str)
        or manifest["display"].lower() == "headless"
    ):
        raise ValueError(f"{name}: invalid revision, fixture, viewport, or capture state")
    frames = manifest["frames"]
    if not isinstance(frames, list) or not frames or any(
        later["completed_draw_frame"] <= earlier["completed_draw_frame"]
        for earlier, later in zip(frames, frames[1:])
    ):
        raise ValueError(f"{name}: missing or repeated completed draw frames")
    return manifest


def _image(directory, frame):
    filename = frame["file"]
    if not isinstance(filename, str) or Path(filename).name != filename or not filename.endswith(".png"):
        raise ValueError("Expected an original local PNG filename")
    path = directory / filename
    if path.resolve().parent != directory.resolve():
        raise ValueError("Screenshot falls outside the capture directory")
    raw = path.read_bytes()
    if not raw.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR") or struct.unpack(">II", raw[16:24]) != (1360, 880):
        raise ValueError(f"{filename}: expected a 1360 × 880 native frame")
    if sha256(raw).hexdigest() != frame["sha256"]:
        raise ValueError(f"{filename}: screenshot hash does not match the source receipt")
    return base64.b64encode(raw).decode("ascii")


def _scale(frame):
    value = frame["zoom"] * frame["ui_scale"]
    if not isfinite(value) or value <= 0:
        raise ValueError("Invalid camera scaling")
    return value


def _figure(directory, frame, caption):
    pixels = _image(directory, frame)
    caption = escape(caption)
    return (
        f'<figure><img alt="{caption}" src="data:image/png;base64,{pixels}" '
        f'width="1360" height="880"><figcaption>{caption}</figcaption></figure>'
    )


def _same_scale(frames):
    scale = _scale(frames[0])
    if any(not isclose(_scale(frame), scale, abs_tol=1e-6, rel_tol=0) for frame in frames):
        raise ValueError("Frames in a visual comparison have different camera scales")
    return scale


def _section(title, introduction, figures, *, columns):
    return (
        f'<section><h2>{escape(title)}</h2><p>{escape(introduction)}</p>'
        f'<div class="gallery columns-{columns}">{"".join(figures)}</div></section>'
    )


def _format_value(value):
    if value is None:
        return "Unmeasured"
    if isinstance(value, float):
        return format(value, ".6g")
    if isinstance(value, dict):
        return "; ".join(f"{name.replace('_', ' ')}: {_format_value(item)}" for name, item in value.items())
    if isinstance(value, (list, tuple)):
        return ", ".join(_format_value(item) for item in value)
    return str(value)


def _measurements(paths, revision):
    rows = []
    counts = Counter()
    for path in paths:
        payload = _read_json(path)
        if payload["source_revision"] != revision:
            raise ValueError(f"{path.name}: stale measurement receipt")
        for row in payload["findings"]:
            status = row["status"]
            if status not in {"PASS", "FAIL", "UNKNOWN", "OBSERVED"}:
                raise ValueError(f"{path.name}: unknown measurement status")
            counts[status] += 1
            rows.append(
                f'<tr><th scope="row">{escape(row["label"])}</th><td>{escape(_format_value(row["measured"]))}</td>'
                f'<td>{escape(_format_value(row["expected"]))}</td><td class="{status.lower()}">{status}</td>'
                f'<td>{escape(row["evidence"])}</td></tr>'
            )
    return "".join(rows), counts


def render(root, captures, revision, measurement_paths=()):
    neutral_directory = captures / "neutral"
    neutral = _load(neutral_directory, "neutral", revision, root / "tests/geometry_qa/capture_neutral_calibration.gd")
    lineups = {}
    for row in neutral["frames"]:
        if tuple(actor["species"] for actor in row["actors"]) == SPECIES:
            key = row["zoom_review_level"], row["facing"]
            if key in lineups:
                raise ValueError(f"Repeated neutral comparison: {key}")
            lineups[key] = row
    sections = []
    for level in ("play", "review"):
        group = [lineups[level, facing] for facing in FACINGS]
        scale = _same_scale(group)
        figures = [_figure(neutral_directory, row, f"{row['facing'].title()} · Bunny, Fox, Bear") for row in group]
        sections.append(_section(f"Neutral anatomy at {level} zoom", f"One camera scale for all four facings at {scale:.4f} screen px per art unit.", figures, columns=3))

    fit_directory = captures / "fit"
    fit_receipt = fit_directory / "fit.json"
    if fit_receipt.is_file():
        from .fit_calibration import verify_fit_gallery

        fit = verify_fit_gallery(fit_directory, revision)
        if fit["fixture_sha256"] != sha256((root / "tests/geometry_qa/capture_fit_calibration.gd").read_bytes()).hexdigest():
            raise ValueError("Fit capture does not match the committed fixture")
        fit_index = {}
        for row in fit["frames"]:
            key = row["case"], row["species"]
            if key in fit_index:
                raise ValueError(f"Repeated fit comparison: {key}")
            fit_index[key] = row
        if set(species for _, species in fit_index) != set(SPECIES):
            raise ValueError("Fit comparison must cover every live species")
        if len(fit_index) != 9:
            raise ValueError("Expected all three fit scenes for each live species")
        for scenario in dict.fromkeys(case for case, _ in fit_index):
            group = [fit_index[scenario, species] for species in SPECIES]
            scale = _same_scale(group)
            if not isclose(scale, _scale(lineups["review", "south"]), rel_tol=0, abs_tol=1e-6):
                raise ValueError("Neutral and fit review frames have different camera scales")
            figures = [_figure(fit_directory, row, row["species"].title()) for row in group]
            sections.append(_section(scenario.replace("-", " ").title(), f"Frozen production poses at {scale:.4f} screen px per art unit.", figures, columns=3))

    measurements, counts = _measurements(measurement_paths, revision)
    summary = escape(" · ".join(f"{count} {status.lower()}" for status, count in sorted(counts.items())))
    table = (
        '<table><thead><tr><th>Check</th><th>Measured</th><th>Constraint</th>'
        f'<th>Result</th><th>Evidence</th></tr></thead><tbody>{measurements}</tbody></table>'
        if measurements else '<p>Independent measurement receipts are pending.</p>'
    )

    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Little Leaf geometry calibration</title>
<style>
body{{margin:0;background:#f7f6ee;color:#253224;font:16px/1.55 system-ui,sans-serif}} main{{max-width:1400px;margin:auto;padding:clamp(16px,4vw,52px)}} h1,h2{{line-height:1.13}}
h1{{font-size:clamp(28px,4vw,52px)}} h2{{margin-top:2.1em}} p{{max-width:82ch}}
code{{overflow-wrap:anywhere}} .gallery{{display:grid;gap:12px}} .columns-2{{grid-template-columns:repeat(2,minmax(0,1fr))}} .columns-3{{grid-template-columns:repeat(3,minmax(0,1fr))}}
figure{{margin:0;background:white;border:1px solid #d7ddcf;border-radius:8px;overflow:hidden}} img{{display:block;width:100%;height:auto}} figcaption{{padding:7px 12px}}
table{{border-collapse:collapse;width:100%;background:white}} th,td{{text-align:left;padding:9px 12px;border:1px solid #d7ddcf;vertical-align:top}} .table{{overflow-x:auto}}
.pass{{color:#246320}} .fail{{color:#963821}} .unknown{{color:#675336}}
@media(max-width:700px){{.gallery{{grid-template-columns:1fr}}}}
</style>
<main>
<h1>Little Leaf geometry calibration</h1>
<p>Native game baseline at <code>{escape(revision)}</code>. Godot {escape(neutral["engine"])} · {escape(neutral["adapter"])}. Compare full panels in the same group at equal display widths.</p>
<h2>Measured constraints</h2><p>{summary}</p><details open><summary>Measurements and evidence</summary><div class="table">{table}</div></details>
{"".join(sections)}
<h2>Visual decisions for one review</h2>
<ol>
<li>Species proportions and expression across facings, including ears and hats.</li>
<li>Character scale relative to the seat, work surface and doorway once functional fit passes.</li>
<li>Intended visible layering where a part should be hidden for readability.</li>
</ol>
</main></html>"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--measurements", type=Path, nargs="*", default=[])
    args = parser.parse_args()
    gallery = render(Path.cwd(), args.captures, args.revision, args.measurements)
    (args.captures / "review.html").write_text(gallery, encoding="utf-8")


if __name__ == "__main__":
    main()
