"""Bind same-scale fit review plates to a revision and label the PNG gallery."""
from __future__ import annotations

import argparse
from hashlib import sha256
from html import escape
import json
from math import isclose, isfinite
from pathlib import Path
from re import fullmatch
from struct import unpack_from


CASES = ("dining-seat", "door-threshold", "station-workface")
SPECIES = ("bunny", "fox", "bear")
VIEWPORT = (1360, 880)


def verify_fit_gallery(directory: Path, revision: str) -> dict:
    receipt = json.loads((directory / "fit.json").read_text(encoding="utf-8"))
    scale = receipt["unit_scale"]
    if (
        receipt["schema_version"] != 1 or not fullmatch(r"[0-9a-f]{40}", revision)
        or receipt["source_revision"] != revision or not fullmatch(r"[0-9a-f]{64}", receipt["fixture_sha256"])
        or not isfinite(scale) or scale <= 0 or tuple(receipt["viewport"]) != VIEWPORT
        or receipt["wall_detail"] is not False or receipt["player_save_used"] is not False
        or receipt["save_requests"] != 0 or not receipt["adapter"] or receipt["display"] == "headless"
    ):
        raise ValueError("Invalid fit calibration source, display or scale.")
    frames = receipt["frames"]
    if [(frame["case"], frame["species"]) for frame in frames] != [
        (case, species) for case in CASES for species in SPECIES
    ]:
        raise ValueError("Expected exactly the nine fit calibration panels in scenario order.")
    prev_draw = 0
    for frame in frames:
        filename = f'{frame["case"]}-{frame["species"]}.png'
        if (
            frame["file"] != filename or frame["completed_draw_frame"] <= prev_draw
            or not isclose(frame["zoom"] * frame["ui_scale"], scale, rel_tol=1e-6)
            or frame["actor_paint"]["species_index"] != SPECIES.index(frame["species"])
            or frame["actor_paint"]["seat_mix"] != (1 if frame["case"] == CASES[0] else 0)
        ):
            raise ValueError(f"Invalid completed actor, scale or draw evidence for {filename}.")
        png = (directory / filename).read_bytes()
        if (
            png[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
            or len(png) < 33 or unpack_from(">II", png, 16) != VIEWPORT
            or sha256(png).hexdigest() != frame["sha256"]
        ):
            raise ValueError(f"Missing or altered fit calibration PNG {filename}.")
        prev_draw = frame["completed_draw_frame"]
    return receipt


def render_gallery(receipt: dict) -> str:
    title = {
        "dining-seat": "Same installed dining seat",
        "door-threshold": "Starter door threshold",
        "station-workface": "Standing at the beverage workface",
    }
    sections = []
    for case in CASES:
        pieces = [f"<section><h2>{title[case]}</h2><div class='plates'>"]
        for frame in receipt["frames"]:
            if frame["case"] == case:
                label = frame["species"].capitalize()
                filename = frame["file"]
                pieces.append(
                    f"<figure><figcaption>{label}</figcaption>"
                    f"<a href='{filename}'><img src='{filename}' alt='{label}. {title[case]}.'></a></figure>"
                )
        pieces.append("</div></section>")
        sections.append("".join(pieces))
    revision = escape(receipt["source_revision"])
    scale = receipt["unit_scale"]
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Little Leaf fit calibration plates</title>
<style>
body {{font: 16px system-ui, sans-serif; max-width: 1450px; margin: 2rem auto; padding: 0 1.25rem}}
.plates {{display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem}}
figure {{margin: 0 min(1vw, .25rem) 1rem}}
img {{display: block; width: 100%; margin-top: .35rem; border: 1px solid #888}}
code {{overflow-wrap: anywhere}}
</style>
<main><h1>Little Leaf fit calibration plates</h1>
<p>All nine native frames use the same display scale ({scale:.4f} canvas pixels per authored pixel).
Select a panel to open its full-resolution image. <a href="fit.json">Frame metadata</a></p>
<p>Captured revision <code>{revision}</code>.</p>
{''.join(sections)}</main>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    receipt = verify_fit_gallery(args.capture, args.revision)
    (args.capture / "fit-review.html").write_text(render_gallery(receipt), encoding="utf-8")


if __name__ == "__main__":
    main()
