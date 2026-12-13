"""Recheck archived evidence only. No network, display, game, or save profile."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Run without -O")
for line in (root / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split("  ", 1)
    if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
        raise SystemExit("Unexpected file content " + name)
zoom = json.loads((root / "zoom-hashes.json").read_text())
for device in ("web", "win"):
    for mode in ("WM", "WLM"):
        a, b = [zoom[f"{device}-watch_zoom_{flag}{mode}-a"] for flag in ("", "planes_")]
        assert a["camera_digest"] == b["camera_digest"]
        assert a["supervision"]["source"] == b["supervision"]["source"]
        assert a["full"] == b["full"] and len(set(a["full"])) == len(a["full"]) == 150
for args in [["score.py"], ["times.py"], ["verify575.py"], ["live575.py", "live575"], ["controls.py"]]:
    result = subprocess.check_output([sys.executable, "-B", *args], cwd=root, encoding="utf-8")
    if args[0] == "live575.py":
        assert result.count("P95 ") == 24 and result.count("structural pass") == 4
    if args[0] == "controls.py":
        assert result.splitlines() == (root / "controls.txt").read_text().splitlines()
    print(result.strip())
print("Archived checks passed. No new acceptance or timing.")
