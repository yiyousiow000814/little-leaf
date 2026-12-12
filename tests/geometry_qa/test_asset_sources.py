"""Exercise real resource and generator failures in disposable copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa import asset_sources as sources
from tools.geometry_qa.coverage_policy import coverage_contract
from tools.geometry_qa.registry import discover
from tools.geometry_qa.report import build_report


ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless((ROOT / sources.MODEL).is_file(), "requires the production asset checkout")
class AssetSourceTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.paths = [sources.SHELTER, sources.COIN, sources.MODEL, sources.IMAGE]
        self.paths += [sources.STOP + name for name in ("C-front.png", "C-back.png", "C-whole.png", "common-back.tres")]
        for name in self.paths:
            dest = self.root / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes((ROOT / name).read_bytes())

    def rows(self):
        assets, _ = discover(self.root, self.paths)
        return {a.source: a for a in assets}

    def test_registration_has_no_implicit_pass(self):
        rows = self.rows()
        self.assertEqual(set(rows), set(self.paths))
        self.assertTrue(all(a.registered for a in rows.values()))
        self.assertEqual(rows[sources.IMAGE].properties["parent"], rows[sources.MODEL].id)
        self.assertEqual(rows[sources.MODEL].properties["surfaces"],
                         ["Coin_Front", "Coin_Back", "Coin_Bevel_And_Edge"])
        report = build_report("fixture", rows.values(), [], contract=coverage_contract(rows.values()))
        self.assertEqual(report["counts"], {"PASS": 0, "FAIL": 0, "NOT APPLICABLE": 30, "UNKNOWN": 290})

    def test_moved_producer_and_swapped_sampler(self):
        script = self.root / sources.SHELTER
        script.write_bytes(script.read_bytes().replace(b"func draw(", b"func renamed("))
        material = self.root / sources.STOP / "common-back.tres"
        material.write_bytes(material.read_bytes().replace(b'ExtResource("3")', b'ExtResource("2")'))
        rows = self.rows()
        self.assertFalse(rows[sources.SHELTER].registered)
        self.assertFalse(rows[sources.STOP + "common-back.tres"].registered)
        self.assertTrue(rows[sources.COIN].registered)

    def test_detached_texture_and_truncated_layer(self):
        (self.root / sources.IMAGE).write_bytes((self.root / sources.STOP / "C-front.png").read_bytes())
        back = self.root / sources.STOP / "C-back.png"
        back.write_bytes(back.read_bytes()[:-1])
        rows = self.rows()
        for name in (sources.IMAGE, sources.MODEL, sources.STOP + "C-back.png"):
            self.assertFalse(rows[name].registered)
            self.assertFalse(coverage_contract([rows[name]]).exemptions)

    def test_unreviewed_script_stays_unknown(self):
        path = "game/scripts/rendering/new_painter.gd"
        self.paths.append(path)
        (self.root / path).write_bytes((self.root / sources.SHELTER).read_bytes())
        self.assertFalse(self.rows()[path].registered)
