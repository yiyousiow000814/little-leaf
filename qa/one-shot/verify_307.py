import json, sys
from pathlib import Path
root = Path(sys.argv[1])
for mode in ("guest", "walking"):
    base, fix = [json.loads((root / f"{arm}-{mode}" / "capture.json").read_text()) for arm in ("stock", "fix")]
    for report in (base, fix):
        assert report["display"].lower() == "x11", report
        assert report["synthetic"] and not report["failures"], report
        assert len(report["samples"]) == 4
        assert len({x["pixel_sha256"] for x in report["samples"]}) > 1
        assert all(x["image_size"] == [1360, 880] for x in report["samples"])
    assert base["trace"]["disposing_trash"] == 18 and fix["trace"].get("disposing_trash", 0) == 0
    assert base["samples"][1]["payload"] == "trash" and fix["samples"][1]["payload"] != "trash"
    assert base["samples"][1]["pixel_sha256"] != fix["samples"][1]["pixel_sha256"]
