"""Exercise real resource and generator failures in disposable copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.geometry_qa import asset_sources as sources
from tools.geometry_qa.coverage_policy import coverage_contract
from tools.geometry_qa.registry import FURNITURE_ATLAS, discover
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

    def test_retro_mask_is_bound_to_its_orientation(self):
        for name in [sources.RETRO_PROVIDER, sources.RETRO_MANIFEST, *sources.RETRO_FILES]:
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / name).read_bytes())
        for name in sources.RETRO_FILES:
            if not name.endswith(".import"):
                self.assertEqual(sources.resource(self.root, name)["density"], 16)
        mask = "game/assets/furniture/retro/Back0HD.res"
        (self.root / mask).write_bytes((self.root / mask.replace("0HD", "1HD")).read_bytes())
        with self.assertRaisesRegex(ValueError, "Retro"):
            sources.resource(self.root, mask)

    def test_bitmap_exemptions_require_the_reviewed_producer(self):
        path = self.root / FURNITURE_ATLAS
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / FURNITURE_ATLAS).read_bytes())

        def exemptions():
            assets, _ = discover(self.root, [FURNITURE_ATLAS])
            parts = [a for a in assets if a.category == "atlas-part"]
            self.assertEqual(len(parts), 18)
            return set(coverage_contract(assets).exemptions)

        keys = exemptions()
        self.assertEqual(len(keys), 90)
        self.assertEqual({rule for _, rule in keys}, {f"GEO{i}" for i in range(21, 26)})
        self.assertTrue(all(key.startswith("atlas-part:") for key, _ in keys))
        with path.open("a") as stream:
            stream.write("\nvar added_skeleton = Skeleton2D.new()\n")
        self.assertEqual(exemptions(), set())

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

    def test_stove_frames_require_the_exact_installed_resource(self):
        main = "game/scripts/main.gd"
        for name in (main, sources.STOVE_ART, sources.STOVE, "game/assets/furniture/PROVENANCE.json"):
            target = self.root / name
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes((ROOT / name).read_bytes())
        self.paths.extend([main, sources.STOVE_ART, sources.STOVE, "game/assets/furniture/unknown.frames"])
        rows = self.rows()
        self.assertTrue(rows[sources.STOVE_ART].registered)
        self.assertTrue(rows[sources.STOVE].registered)
        self.assertEqual(rows[sources.STOVE].properties["parent"], "furniture:stove")
        self.assertFalse(rows["game/assets/furniture/unknown.frames"].registered)
        script = self.root / main
        script.write_bytes(script.read_bytes().replace(b"asset_stove.gd", b"removed.gd"))
        self.assertFalse(self.rows()[sources.STOVE].registered)
        script.write_bytes((ROOT / main).read_bytes())
        with (self.root / sources.STOVE).open("ab") as stream:
            stream.write(b"changed")
        self.assertFalse(self.rows()[sources.STOVE].registered)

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
