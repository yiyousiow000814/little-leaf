"""Independent rational witnesses for the approved projection API scope."""

from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa.coordinates import CAPTURE_KIND
from tools.geometry_qa.coverage_policy import coverage_contract
from tools.geometry_qa.registry import Asset
from tools.geometry_qa.report import build_report
from tools.geometry_qa.runtime_evidence import coordinate_results


REVISION = "89aff65f72b49413fa6cd9023ebc94710dbf9b78"
ASSET = Asset("system:projection", "system", "game/scripts/rendering/illustrated_cafe.gd")
APPROVAL = "docs/art-audio/ART_BIBLE.md#world-units-and-normal-scale-calibration"
GROUND_DIAMOND = ((0, 0), (39, Q(39, 2)), (-39, Q(39, 2)), (0, 39))
ART_POINTS = GROUND_DIAMOND + ((0, -23), (Q(-2145, 8), Q(125, 16)))
# This explicit table derives from viewport layout and the 12×9 floor plus its
# three-cell reveal ring. Keep exact ratios during the independent calculation.
CAMERAS = (
    ("landscape", (1360, 880), False, (Q(120980, 187), Q(48352, 187)), Q(144, 187)),
    ("portrait", (540, 900), False, (Q(-232, 43), Q(8123, 43)), Q(63, 43)),
    ("wall_detail", (1024, 768), True, (Q(4256, 5), Q(21858, 187)), Q(1147, 850)),
)


def inverse_ground(pixel, origin, scale):
    # Solve the two basis columns by Cramer's rule using exact arithmetic.
    dx, dy = (Q(value) - offset for value, offset in zip(pixel, origin))
    xx, xy = (scale * value for value in GROUND_DIAMOND[1])
    zx, zy = (scale * value for value in GROUND_DIAMOND[2])
    determinant = xx * zy - xy * zx
    return float((dx * zy - dy * zx) / determinant), float((xx * dy - xy * dx) / determinant)


class ProjectionPolicyTests(unittest.TestCase):
    def setUp(self):
        self.capture = {"capture_kind": CAPTURE_KIND, "source_revision": REVISION,
                        "godot": "synthetic-rational-control", "cameras": []}
        for case, size, detail, origin, scale in CAMERAS:
            zoom = {"landscape": Q(4, 5), "portrait": Q(5, 4), "wall_detail": Q(11, 10)}[case]
            self.capture["cameras"].append({
                "map_size": (15, 12), "zoom": float(zoom),
                "ui_scale": float(scale / zoom / (Q(31, 20) if detail else 1)),
                "tile": tuple(float(scale * v) for v in GROUND_DIAMOND[1]),
                "case": case, "viewport": size, "wall_detail": detail,
                "ground_inverse": [inverse_ground(point, origin, scale)
                                   for point in ((38, 64), (-16, 725), (732.5, 341.25))],
                "projection": [tuple(float(offset + scale * value) for offset, value in zip(origin, point))
                               for point in ART_POINTS],
            })

    def reconcile(self, revision=REVISION):
        with TemporaryDirectory() as folder:
            source = Path(folder) / "coordinates.json"
            raw = json.dumps(self.capture).encode()
            source.write_bytes(raw)
            results = list(coordinate_results(source, revision))
        contract = coverage_contract([ASSET])
        projection = build_report(revision, [ASSET], results, contract=contract)
        return sha256(raw).hexdigest(), results, projection

    def test_exact_camera_controls_only_qualify_the_approved_rows(self):
        digest, rows, projection = self.reconcile()
        required = {(row.case, row.rule) for row in rows if row.scope == "mandatory"}
        self.assertEqual(required, {
            (f"camera/{camera}/{case}", rule)
            for camera, *_ in CAMERAS
            for case, rule in (("viewport", "GEO01"), ("wall_detail", "GEO01"),
                               ("ground_inverse", "GEO01"), ("map_size", "GEO02"),
                               ("zoom", "GEO02"), ("ui_scale", "GEO02"), ("tile", "GEO02"),
                               ("projection", "GEO03"))
        })
        self.assertTrue(all(row.qualification_ref == APPROVAL and row.revision == REVISION
                            and digest in row.evidence for row in rows if row.scope == "mandatory"))
        self.assertEqual(projection["qualified_rule_ids"], ["GEO01", "GEO02", "GEO03"])
        self.assertEqual(projection["counts"]["UNKNOWN"], 37)
        catalog = [ASSET, Asset("furniture:fixture", "furniture", "test catalog")]
        full = build_report(REVISION, catalog, rows, contract=coverage_contract(catalog))
        self.assertEqual(full["qualified_rule_ids"], [])
        self.assertEqual(full["rule_coverage"]["GEO03"], {
            "PASS": 1, "FAIL": 0, "UNKNOWN": 1, "NOT APPLICABLE": 0,
        })

    def test_missing_scale_or_changed_detail_tile_cannot_qualify_units(self):
        detail = self.capture["cameras"][-1]
        scale = detail.pop("ui_scale")
        self.assertEqual(self.reconcile()[2]["rule_coverage"]["GEO02"]["UNKNOWN"], 1)
        detail["ui_scale"] = scale
        detail["tile"] = [v * 154 / 155 for v in detail["tile"]]
        self.assertEqual(self.reconcile()[2]["rule_coverage"]["GEO02"]["FAIL"], 1)

    def test_wrong_camera_mode_and_stale_provenance_do_not_qualify(self):
        self.capture["cameras"].pop()
        _, _, incomplete = self.reconcile()
        self.assertEqual(incomplete["qualified_rule_ids"], [])
        _, rows, stale = self.reconcile("a" * 40)
        self.assertTrue(all(row.status == "UNKNOWN" and "mismatched capture provenance" in row.evidence
                            for row in rows))
        self.assertEqual(stale["qualified_rule_ids"], [])

    def test_center_inverse_is_stable_but_cannot_qualify_broader_zoom_policy(self):
        origin, scale = CAMERAS[0][-2:]
        anchor = inverse_ground((680, 492), origin, scale)
        self.capture["transition"] = {"resize_anchors": [anchor] * 4}
        _, rows, projection = self.reconcile()
        resize = next(row for row in rows if row.case == "transition/resize_anchors")
        self.assertEqual((resize.status, resize.scope), ("PASS", "runtime-probe"))
        self.assertEqual(projection["rule_coverage"]["GEO36"]["UNKNOWN"], 1)
        self.capture["transition"]["resize_anchors"][2] = (anchor[0] + .01, anchor[1])
        _, _, altered = self.reconcile()
        self.assertEqual(altered["rule_coverage"]["GEO36"]["FAIL"], 1)
