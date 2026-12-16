"""Admission for the pinned live Windows fixtures only. Reject ambiguous coverage."""
import json
import re
from pathlib import Path

from verify_frames import check_cast, check_planes, check_persistent, require, RIBBONS, WALL_PACK

# Independent Main observations at 979c5ef, with neither live switch enabled.
SLOTS = json.loads(Path(__file__).with_name("original_slots.json").read_bytes())
MODES = ("", "packets_compiled_persistent_cast_planes_", "bundled_packets_compiled_persistent_cast_planes_")
GAME = "a7e3fc28eda6317d7285814739160bfb59705993"


def coverage(row, expected):
    samples = row.get("layer_samples", {})
    known = unknown = missing = extra = 0
    for offset, slots in expected.items():
        observed = {}
        for order, actor, staff, hits, contacts in samples.get(offset, []):
            key = (order, actor, staff)
            require(type(order) is int and type(actor) is int and type(staff) is bool and
                    key not in observed and len(hits) <= 6 and len(contacts) == 1 and
                    type(contacts[0]) is int, "invalid slot")
            observed[key] = hits
        for identity in slots:
            values = observed.pop(tuple(identity), [])
            missing += 6 - len(values)
            for hit in values:
                require(type(hit) is int and hit in (0, 1, 2), "invalid hit code")
                if hit == 2:
                    unknown += 1
                else:
                    known += 1
        extra += len(observed)
    extra += len(set(samples) - set(expected))
    return dict(known=known, unknown=unknown, missing=missing, unexpected_slots=extra)


def bind(row, scenario, contract, label):
    guard = row["supervision"]
    key = scenario.removeprefix("watch_")
    prefix, scene = key.rsplit("_", 1) if "_" in key else ("", key)
    switches = scenario.split("_")[:-1]
    prefix = prefix.removeprefix("zoom_") if prefix != "zoom" else ""
    require((prefix + "_" if prefix else "") in MODES, "unexpected backend")
    spec = SLOTS[("zoom_" if "zoom" in switches else "") + scene]
    require(re.fullmatch(GAME + r"/[0-9a-f]{64}", contract["source"]) and
            guard["source"] == contract["source"] and guard["scenario"] == scenario and
            guard["run_id"] == contract["runs"][label] and
            re.fullmatch("[0-9a-f]{32}", guard["run_id"]), "unbound run")
    require(row["switches"] == switches and row["renderer"] == "gl_compatibility" and
            row["driver"] == "opengl3" and row["display"] == "Windows" and
            row["engine"]["hash"] == "7d41c59c457bd5a245092b4e7eb2d833e3b3f8c3" and
            row["adapter"] == spec["adapter"] and row["camera_digest"] == spec["camera"] and
            row["actors"] == spec["actors"] and row["live_frames"] == 150, "fixture mismatch")
    require(guard["assets"] == ({"cafe_planes.bin": WALL_PACK, "steam.bin": RIBBONS}
                                if prefix else {}), "incorrect assets")
    require(row["backend"] == ([True, True, "compiled" in switches] if prefix else [False]*3),
            "incorrect execution path")
    counts = None
    if "watch" in switches:
        counts = coverage(row, spec["slots"])
        require(not any(counts[k] for k in ("unknown", "missing", "unexpected_slots")), str(counts))
    if prefix:
        require(row["planes"] == [84, 0, 1, True, 150], "unexpected planes or fallback")
        check_planes(row)
        check_cast(row)
        check_persistent(row)
        require(row["cast"][1] == 0 and row["cast"][4] == {} and row["decoded_bytes"] == 0,
                "fallback or sprite substitution")
    require(("compiled" in switches) == ("compiled" in row), "compiled witness mismatch")
    if "compiled" in switches:
        require(row["compiled"][0] is True and 0 <= row["compiled"][6] < row["compiled"][4],
                "no compiled work")
        if scene == "WM" and "zoom" not in switches:
            require(min(row["compiled"][1:4]) > 0, "inactive packets")
    require(("packets" in switches) == ("packets" in row), "packet witness mismatch")
    if "packets" in switches:
        enabled, ellipses, litter, marks, pages, warm, panels, strips = row["packets"]
        require(enabled is True and min(ellipses, panels) > 0 and pages == warm == 0, "unexpected packet configuration")
        if scene == "WM":
            require(min(litter, marks, strips) > 0, "missing live batches")
    require(("bundled" in switches) == ("bundled" in row), "bundle witness mismatch")
    if "bundled" in switches:
        witness = row["bundled"]
        require(isinstance(witness, list) and len(witness) == 11 and
                all(type(n) is int and n >= 0 for n in witness[1:]), "invalid bundle counters")
        active, shoes, hits, builds, _, dry_builds, _, shadows, shells, sources, uses = witness
        require(active is True and min(hits, builds, shadows) > 0, "inactive presentation cache")
        if scene == "WM":
            require(min(shoes, dry_builds, shells, sources, uses) > 0, "missing shared geometry")
    return counts
