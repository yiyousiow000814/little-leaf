"""Controls for procedural producer identity extraction and omission alerts."""

import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from textwrap import dedent, indent
import unittest

from tools.geometry_qa import production_inventory as inventory


def _copy_sources(source, destination, paths):
    for path in paths:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((source / path).read_bytes())


class ProductionInventoryTests(unittest.TestCase):
    def setUp(self):
        override = os.environ.get("LITTLE_LEAF_GEOMETRY_INVENTORY_SOURCE")
        self.root = Path(override) if override else Path(__file__).resolve().parents[2]
        if not (self.root / inventory.SHELTER).is_file():
            if override:
                self.fail(f"Missing inventory source in {self.root}")
            self.skipTest("Use a full Git checkout or LITTLE_LEAF_GEOMETRY_INVENTORY_SOURCE.")

    def test_reviewed_checkout_contains_the_active_procedural_families(self):
        rows, issues = inventory.discover(self.root)
        keys = {(category, identity) for category, identity, _, _ in rows}
        live = inventory._live(self.root)
        retired = {("surface", "entrance_mat"), ("utensil", "dining_spoon")}
        if live:
            self.assertEqual(issues, ())
            self.assertTrue(retired.isdisjoint(keys))
            self.assertTrue({("tool", "mop"), ("tool", "broom"), ("tool", "cleaning_cloth"),
                             ("tool", "order_pad"), ("container", "serving_cover")} <= keys)
        else:
            self.assertTrue(retired <= keys)
        self.assertTrue({
            ("food", "plated_meal"), ("drink", "juice"),
            ("container", "stove_pan_lid"), ("building", "starter_cafe_shell"),
            ("building", "bus_stop_shelter"), ("apparel", "chef_toque"),
            ("vehicle", "road_car"), ("vehicle", "street_bus"), ("effect", "sink_water_stream"),
            ("scenery", "planting_flowers"),
            ("debris", "crumbs"), ("scenery", "planting_fern"), ("surface", "parking_driveway_crossing"),
        } <= keys)
        self.assertTrue({("food", "stove_pan_food"), ("utensil", "cooking_spatula")}.isdisjoint(keys))
        self.assertTrue(all((self.root / path).is_file() and properties["producer"] for _, _, path, properties in rows))
        self.assertTrue(all("dimensions" not in properties for _, _, _, properties in rows))
        if (self.root / ".manifest.json").is_file():
            paths = json.loads((self.root / ".manifest.json").read_text(encoding="utf-8"))["paths"]
            self.assertEqual(inventory.discover(self.root, paths)[1], ())
            if inventory.DINING_HIT in paths:
                omitted = set(paths) - {inventory.DINING_HIT}
                self.assertTrue(any("consumer is not tracked" in issue
                                    for issue in inventory.discover(self.root, omitted)[1]))
            altered_paths = paths + ["game/scripts/rendering/new_world_asset.gd"]
            self.assertTrue(any("paths changed" in issue for issue in inventory.discover(self.root, altered_paths)[1]))
            policy = inventory.GAMEPLAY + "cafe_progression.gd"
            if policy in paths:
                with TemporaryDirectory() as folder:
                    root = Path(folder)
                    sources = set(inventory.REVIEWED_BLOBS) | set(inventory.EXTENSION_BLOBS) | {policy}
                    if live:
                        sources = (set(inventory.REVIEWED_BLOBS) - {inventory.ACTOR, inventory.TABLET}
                                   | set(inventory._live_cohort(self.root)) | inventory.CREW_FILES | inventory.WATER_HD
                                   | inventory.RETRO_FILES | {policy})
                    if inventory.DINING_HIT in paths:
                        sources.add(inventory.DINING_HIT)
                    if inventory.WATER_CABINET_PROVIDER in paths:
                        if not live:
                            sources.update(inventory.WATER_CABINET_BLOBS)
                        sources.update(inventory.WATER_CABINET_PACKS)
                    if inventory.RETRO_PROVIDER in paths:
                        sources.update({inventory.RETRO_PROVIDER, inventory.RETRO_MANIFEST})
                    if inventory.CUE_PRESENTER in paths:
                        sources.update(inventory.cue_sources(self.root))
                    _copy_sources(self.root, root, sources)
                    self.assertEqual(inventory.discover(root, paths)[1], ())
                    source = root / policy
                    source.write_bytes(source.read_bytes() + b"\n# changed policy\n")
                    self.assertTrue(any("paths changed" in issue for issue in inventory.discover(root, paths)[1]))
        elif issues:
            self.assertTrue(all("inventory review" in issue for issue in issues), issues)

    def test_world_cues_require_their_reviewed_painter_and_textures(self):
        if not (self.root / inventory.CUE_PRESENTER).is_file():
            self.skipTest("Before the guest presentation change")
        with TemporaryDirectory() as folder:
            root = Path(folder)
            cohort = inventory.cue_sources(self.root)
            _copy_sources(self.root, root, cohort)
            rows, issues = inventory.discover(root)
            self.assertFalse([item for item in issues if "guest_cue" in item])
            cues = {key: info["texture"] for cat, key, path, info in rows
                    if path == inventory.CUE_PRESENTER and cat == "effect"}
            cue_keys = ("meal_delay_notice", "meal_abandoned", "passage_blocked")
            reaction = cohort is inventory.CUE_REACTION_COHORT
            padded = reaction or cohort is inventory.CUE_PADDED_COHORT
            dish_alias = (padded and not reaction) or cohort is inventory.CUE_DISH_ALIAS_COHORT
            prefiltered = reaction or cohort is inventory.CUE_PREFILTERED_COHORT or dish_alias
            smooth = cohort is inventory.CUE_SMOOTH_BLOBS or prefiltered
            sibling = smooth or cohort is inventory.CUE_DIRTY_BLOBS
            if sibling:
                cue_keys += inventory.CUE_DIRTY_KEYS
                common = inventory.CUE_BLOBS.keys() - {inventory.CUE_PRESENTER}
                if smooth:
                    common -= inventory.CUE_SMOOTH_ART.keys()
                self.assertEqual({path: cohort[path] for path in common},
                                 {path: inventory.CUE_BLOBS[path] for path in common})
            expected_motifs = {key: key for key in cue_keys}
            if dish_alias:
                expected_motifs["dirty_table_wait"] = "dirty_table"
            self.assertEqual(cues, {
                key: inventory.CUE_DIRECTORY + motif + ".svg"
                for key, motif in expected_motifs.items()
            })
            if prefiltered:
                runtime = {key: info["runtime_texture"] for cat, key, path, info in rows
                           if path == inventory.CUE_PRESENTER and cat == "effect"}
                self.assertEqual(runtime, {
                    key: inventory.CUE_DIRECTORY + "prefiltered/" + motif + ".res"
                    for key, motif in expected_motifs.items()
                })
                for removal in [{p} for p in inventory.CUE_PREFILTERED_BLOBS] + [set(inventory.CUE_PREFILTERED_BLOBS)]:
                    removed = {p: (root / p).read_bytes() for p in removal}
                    for p in removed:
                        (root / p).unlink()
                    self.assertIs(inventory.cue_sources(root), cohort)
                    absent_rows, absent_issues = inventory.discover(root)
                    for p, raw in removed.items():
                        self.assertIn(f"{p}: reviewed procedural source is missing or unreadable", absent_issues)
                        (root / p).write_bytes(raw)
                    self.assertFalse(any(path == inventory.CUE_PRESENTER for _, _, path, _ in absent_rows))
            else:
                self.assertFalse(any("runtime_texture" in info for _, _, _, info in rows))
            revisions = {key: info["reviewed_revision"] for cat, key, path, info in rows
                         if path == inventory.CUE_PRESENTER and cat == "effect"}
            self.assertEqual(revisions, {
                key: ("blob:" + inventory.CUE_REACTION_PRESENTER if reaction else
                      "blob:" + inventory.CUE_PADDED_PRESENTER if padded else
                      inventory.CUE_DISH_ALIAS_REVISION if dish_alias else
                      inventory.CUE_PREFILTERED_REVISION if prefiltered else
                      inventory.CUE_SMOOTH_REVISION if smooth else
                      inventory.CUE_DIRTY_REVISION if key in inventory.CUE_DIRTY_KEYS else inventory.CUE_REVISION)
                for key in cue_keys
            })
            if padded:
                self.assertIn('_draw_cue_background(p, 3.0 if words == "passage_blocked" else 0.0)',
                              (root / inventory.CUE_PRESENTER).read_text(encoding="utf-8"))
            for path in cohort:
                target = root / path
                original = target.read_bytes()
                target.write_bytes(original + b"\n")
                self.assertTrue(any(path in issue and "producer changed" in issue
                                    for issue in inventory.discover(root)[1]))
                self.assertFalse(any(path == inventory.CUE_PRESENTER for _, _, path, _ in inventory.discover(root)[0]))
                target.write_bytes(original)
                paths = set(cohort) - {path}
                untracked_rows, untracked_issues = inventory.discover(root, paths)
                self.assertIn(f"{path}: reviewed guest cue is not tracked", untracked_issues)
                self.assertFalse(any(source == inventory.CUE_PRESENTER for _, _, source, _ in untracked_rows))
            presenter = root / inventory.CUE_PRESENTER
            original = presenter.read_bytes()
            for binding in (b'game.model.blocked_queue_head()', b'_draw_world_bubble(anchor, "passage_blocked")'):
                presenter.write_bytes(original.replace(binding, b"pass"))
                rows, issues = inventory.discover(root)
                self.assertIn(f"{inventory.CUE_PRESENTER}: missing blocked guest binding", issues)
                self.assertFalse(any(key == "passage_blocked" for _, key, _, _ in rows))

    def test_detects_additional_generated_variants_and_signals_review(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, (inventory.NEIGHBORHOOD, inventory.GREENERY))
            producer = root / inventory.GREENERY
            content = producer.read_bytes()
            self.assertEqual(content.count(b"pockets.append(flowers)"), 1)
            endline = b"\r\n" if b"\r\n" in content else b"\n"
            producer.write_bytes(content.replace(
                b"pockets.append(flowers)", b"pockets.append(flowers)" + endline + b"\tpockets.append(clover)",
            ))
            caller = root / inventory.NEIGHBORHOOD
            caller.write_bytes(caller.read_bytes().replace(b"draw_pocket(a,POCKETS[i],i%3)", b"draw_pocket(a,POCKETS[i],i%5)"))
            records, issues = inventory.discover(root)
            self.assertIn(("scenery", "planting_clover"), {row[:2] for row in records})
            self.assertTrue(any(inventory.GREENERY in issue and "inventory review" in issue for issue in issues))

    def test_no_present_identity_claim_when_painter_removes_binding(self):
        if inventory._live(self.root):
            with TemporaryDirectory() as folder:
                root = Path(folder)
                _copy_sources(self.root, root, inventory._live_cohort(self.root).keys() | inventory.WATER_CABINET_PACKS.keys()
                              | inventory.WATER_HD | inventory.CREW_FILES | inventory.RETRO_FILES)
                def has_mop():
                    return ("tool", "mop") in {row[:2] for row in inventory.discover(root)[0]}
                self.assertTrue(has_mop())
                for path, token in ((inventory.MOTION, b'else "mop"'), (inventory.RIG, b'"broom","mop":'),
                                    (inventory.CAST, b"instance.prop(")):
                    painter = root / path
                    data = painter.read_bytes()
                    self.assertEqual(data.count(token), 1)
                    painter.write_bytes(data.replace(token, b"pass"))
                    self.assertFalse(has_mop(), path)
                    painter.write_bytes(data)
            return
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, (inventory.VIEW,))
            painter = root / inventory.VIEW
            before = painter.read_bytes()
            self.assertGreaterEqual(before.count(b"ellipse(brush"), 1)
            painter.write_bytes(before.replace(b"ellipse(brush", b"ellipse(new_brush"))
            records, issues = inventory.discover(root)
            self.assertNotIn(("tool", "mop"), {row[:2] for row in records})
            self.assertTrue(any("procedure for tool:mop" in issue for issue in issues))

    def test_disconnected_garden_loses_only_its_own_identities(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, (inventory.NEIGHBORHOOD, inventory.GREENERY))
            path = root / inventory.NEIGHBORHOOD
            original = path.read_bytes()
            token = b"for plant in GARDEN_POCKETS:greenery.draw_pocket(a,plant[0],plant[1],plant[2])"
            self.assertEqual(original.count(token), 1)
            path.write_bytes(original.replace(token, b"pass"))
            rows, issues = inventory.discover(root)
            keys = {row[:2] for row in rows}
            self.assertNotIn(("scenery", "planting_flowers"), keys)
            self.assertIn(("scenery", "planting_fern"), keys)
            self.assertTrue(any("pocket indices" in issue for issue in issues))

    def test_reviewed_slot_painter_keeps_the_full_producer_set(self):
        view = inventory._blob_id((self.root / inventory.VIEW).read_bytes())
        if (self.root / inventory.DINING_HIT).is_file():
            if inventory._live(self.root):
                cohort, revision = inventory._live_cohort(self.root), inventory.LIVE_REVISION
                self.assertEqual(view, cohort[inventory.VIEW])
            elif view == inventory.WATER_CABINET_BLOBS[inventory.VIEW]:
                cohort, revision = inventory.WATER_CABINET_BLOBS, inventory.WATER_CABINET_REVISION
            elif view == inventory.PLANE_BLOBS[inventory.VIEW]:
                cohort, revision = inventory.PLANE_BLOBS, inventory.PICK_REVISION
            elif view == inventory.CORNERTREE_BLOBS[inventory.VIEW]:
                cohort, revision = inventory.CORNERTREE_BLOBS, inventory.PICK_REVISION
            elif view == inventory.RUG_PREVIEW_BLOBS[inventory.VIEW]:
                cohort, revision = inventory.RUG_PREVIEW_BLOBS, inventory.PICK_REVISION
            else:
                self.assertEqual(view, inventory.PICK_BLOBS[inventory.VIEW])
                cohort, revision = inventory.PICK_BLOBS, inventory.PICK_REVISION
            self._assert_inline_layer_parity()
        elif view == inventory.SLOT_BLOBS[inventory.VIEW]:
            cohort, revision = inventory.SLOT_BLOBS, inventory.SLOT_REVISION
        elif os.environ.get("LITTLE_LEAF_GEOMETRY_INVENTORY_SOURCE"):
            self.skipTest("Historical inventory without stable painter slots.")
        else:
            self.fail("Unreviewed slot painter")
        rows, issues = inventory.discover(self.root)
        self.assertEqual(issues, ())
        cohort_rows = [(path, facts) for _, _, path, facts in rows if path in cohort]
        self.assertTrue(any(path == inventory.VIEW for path, _ in cohort_rows))
        expected_revisions = {revision}
        view_revision = revision
        if cohort == inventory.PLANE_BLOBS:
            view_revision = inventory.PLANE_REVISION
            source = (self.root / inventory.VIEW).read_text()
            self.assertIn('"depth":26.90,"type":"scenery_tree","entry":{"id":-1},"position":Vector2(14.95,11.95)', source)
            self.assertIn('if str(part.kind)=="rug":placement_fill.a=.24', source)
        elif cohort == inventory.CORNERTREE_BLOBS:
            view_revision = inventory.CORNERTREE_REVISION
        elif cohort == inventory.RUG_PREVIEW_BLOBS:
            view_revision = inventory.RUG_PREVIEW_REVISION
        expected_revisions.add(view_revision)
        self.assertEqual({facts["reviewed_revision"] for _, facts in cohort_rows}, expected_revisions)
        for _, _, path, facts in rows:
            if path in cohort:
                self.assertEqual(facts["reviewed_revision"],
                                 view_revision if path == inventory.VIEW else revision)
        with TemporaryDirectory() as folder:
            root = Path(folder)
            sources = set(cohort)
            if cohort in (inventory.LIVE_BLOBS, *inventory.BOOT_COHORTS):
                sources.update(inventory.WATER_HD)
            if cohort in (inventory.WATER_CABINET_BLOBS, inventory.LIVE_BLOBS, *inventory.BOOT_COHORTS):
                sources.update(inventory.WATER_CABINET_PACKS)
            _copy_sources(self.root, root, sources)
            self.assertEqual(inventory._extension_sources(root), cohort)
            for path in cohort:
                source = root / path
                original = source.read_bytes()
                source.write_bytes(original + b"# unreviewed change\\n")
                self.assertFalse(inventory._extension_sources(root), path)
                source.write_bytes(original)
            if cohort in (inventory.CORNERTREE_BLOBS, inventory.RUG_PREVIEW_BLOBS):
                view_file = root / inventory.VIEW
                current = view_file.read_bytes()
                rug_source = current
                if cohort == inventory.CORNERTREE_BLOBS:
                    before = b'"depth":26.0,"type":"scenery_tree","entry":{"id":-1},"position":Vector2(14.5,11.5)'
                    after = b'"depth":26.90,"type":"scenery_tree","entry":{"id":-1},"position":Vector2(14.95,11.95)'
                    self.assertEqual(current.count(after), 1)
                    rug_source = current.replace(after, before, 1)
                    view_file.write_bytes(rug_source)
                    self.assertEqual(inventory._extension_sources(root), inventory.RUG_PREVIEW_BLOBS)
                    view_file.write_bytes(current.replace(b'Vector2(14.95,11.95)', b'Vector2(14.96,11.95)', 1))
                    self.assertFalse(inventory._extension_sources(root), "unreviewed anchor")
                    view_file.write_bytes(current.replace(b'"depth":26.90', b'"depth":26.0', 1))
                    self.assertFalse(inventory._extension_sources(root), "stale depth with new anchor")
                placement_fill = (
                    b'var placement_fill:=Color("cad2b6") if interaction.drag_footprint_valid else Color("ddcbb6")\n'
                    b'\t\t\t\tif str(part.kind)=="rug":placement_fill.a=.24\n'
                    b'\t\t\t\tpoly(corners,placement_fill)'
                )
                stock_fill = b'poly(corners,Color("cad2b6") if interaction.drag_footprint_valid else Color("ddcbb6"))'
                self.assertEqual(rug_source.count(placement_fill), 1)
                if cohort == inventory.CORNERTREE_BLOBS:
                    view_file.write_bytes(current.replace(placement_fill, stock_fill, 1))
                    self.assertFalse(inventory._extension_sources(root), "new tree with old opaque rug")
                view_file.write_bytes(rug_source.replace(placement_fill, stock_fill, 1))
                self.assertEqual(inventory._extension_sources(root), inventory.PICK_BLOBS)
                view_file.write_bytes(current)
            if inventory.DINING_HIT in cohort:
                (root / inventory.DINING_HIT).unlink()
            else:
                (root / inventory.DINING_HIT).write_bytes(b"# unreviewed consumer\\n")
            self.assertFalse(inventory._extension_sources(root), "mixed painter and consumer")

    def test_signed_cabinet_requires_all_four_exact_facing_banks(self):
        from tools.geometry_qa import asset_sources
        if not (self.root / inventory.WATER_CABINET_PROVIDER).is_file():
            self.skipTest("Before four-facing cabinet source")
        facts = inventory.water_cabinet_resources(self.root)
        self.assertEqual({v["facing"] for v in facts.values()}, set(range(4)))
        replacements = {}
        checkout = self.root

        class BytesView:
            def __init__(self, raw):
                self.raw = raw

            def is_file(self):
                return self.raw is not None

            def read_bytes(self):
                if self.raw is None:
                    raise FileNotFoundError("bank removed in this control")
                return self.raw

            def read_text(self, encoding="utf-8"):
                return self.read_bytes().decode(encoding)

        class SourceView:
            def __truediv__(self, path):
                return BytesView(replacements[path]) if path in replacements else checkout / path

        candidate = SourceView()
        assets = list(inventory.WATER_CABINET_PACKS)
        layers = sorted(inventory.WATER_HD) if inventory._live(checkout) else []
        for asset in assets + layers:
            original = (checkout / asset).read_bytes()
            if asset in facts:
                self.assertEqual(facts[asset], asset_sources.resource(candidate, asset))
            for invalid in (None, bytes([original[0] ^ 1]) + original[1:]):
                with self.subTest(asset=asset, removed=invalid is None):
                    replacements[asset] = invalid
                    self.assertFalse(inventory._extension_sources(candidate))
                    for sibling in assets:
                        with self.assertRaises((OSError, ValueError)):
                            asset_sources.resource(candidate, sibling)
            replacements.clear()
        preset = inventory.WATER_CABINET_PRESET
        preimage = (checkout / preset).read_bytes()
        relative_asset = assets[0].removeprefix("game/").encode() + b","
        replacements[preset] = preimage.replace(relative_asset, b"", 1)
        with self.assertRaisesRegex(ValueError, "producer cohort"):
            asset_sources.resource(candidate, assets[0])
        replacements.clear()
        provider = inventory.WATER_CABINET_PROVIDER
        replacements[provider] = (checkout / provider).read_bytes() + b"# mixed provider"
        self.assertFalse(inventory._extension_sources(candidate))
        with self.assertRaisesRegex(ValueError, "producer cohort"):
            asset_sources.resource(candidate, assets[0])

    def _assert_inline_layer_parity(self):
        # The approved inline painter is an atlas input. Compare its actual
        # producer statements to the fallback instead of repinning any art.
        view = (self.root / inventory.VIEW).read_text(encoding="utf-8")
        picker = (self.root / inventory.DINING_HIT).read_text(encoding="utf-8")
        draw = inventory._procedure(view, "_draw")
        layers = inventory._procedure(picker, "append_furniture_layers")
        order = inventory._procedure(picker, "painter_order")
        visible = inventory._procedure(picker, "visible_target")
        start = "var item_depth="
        material = dedent(layers[layers.index("\t" + start):]).strip()
        expected = material.replace("view._chair_rotation(", "_chair_rotation(")
        shared = "func append_furniture_layers(" in view
        if shared:
            self.assertIn("append_furniture_layers(entities,entry,meal_offset)", draw)
            self.assertIn("view.append_furniture_layers(entities,entry,meal_offset)", layers)
            actual = inventory._procedure(view, "append_furniture_layers")
            if inventory._live(self.root):
                # Only shelves get an extra offset. Keep the dining order,
                # chair-back split and rotation identical to the picker.
                adjustment = 'if entry.kind=="bookshelf":item_depth+=.26'
                self.assertEqual(actual.count(adjustment), 1)
                actual = "\n".join(line for line in actual.split("\n")
                                   if not line.lstrip().startswith("#") and line.strip() != adjustment)
                retained = (self.root / inventory.RENDERING / "asset_cafe.gd").read_text(encoding="utf-8")
                self.assertIn("super.append_furniture_layers(rows,entry,meal_offset)",
                              inventory._procedure(retained, "append_furniture_layers"))
            self.assertIn(indent(expected, "\t") + "\n", actual)
            self.assertIn("_paint_rows(entities,", draw)
            draw = inventory._procedure(view, "_paint_rows")
            self.assertIn("painter_order(entities) if slots==null else slots", draw)
        else:
            self.assertIn(indent(expected, "\t\t") + "\n", draw)
        sort = order[order.index("\tvar depths:"):order.index("\treturn order")]
        self.assertIn(sort, inventory._procedure(view, "painter_order") if shared else draw)
        scale = next(line.split("=", 1)[1] for line in visible.splitlines() if "var scale:" in line)
        self.assertIn(f"art_transform(p,0,{scale.replace('view.', '')})", draw)


    def test_optional_boot_requires_every_reviewed_input(self):
        cohort = inventory._live_cohort(self.root)
        if cohort not in inventory.BOOT_COHORTS:
            self.skipTest("Prior source without the optional startup pipeline.")
        rows, issues = inventory.discover(self.root)
        self.assertEqual(issues, ())
        # All four scripts are real generator dependencies. A reviewed file
        # name cannot substitute for a resolved function at that path.
        from tools.geometry_qa import asset_sources
        for name, symbol in (("prepared_traffic_frames", "install_traffic"), ("startup_image_job", "_prepare_traffic"),
                             ("startup_image_owner", "_init"), ("stove_part_reader", "next")):
            path = inventory.RENDERING + name + ".gd"
            self.assertEqual(asset_sources.generator(self.root, path)["producer"], symbol)
        markers = {facts.get("loader_source_tree") for _, _, path, facts in rows
                   if path in cohort}
        current = cohort is inventory.QUALITY_LIVE_BLOBS
        self.assertEqual(markers, {inventory.QUALITY_SOURCE_TREE if current else inventory.BOOT_SOURCE_TREE})
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, cohort.keys() | inventory.WATER_HD | inventory.WATER_CABINET_PACKS.keys())
            inputs = inventory.BOOT_INPUTS | inventory.QUALITY_INPUTS if current else inventory.BOOT_INPUTS
            for path in inputs:
                file = root / path
                data = file.read_bytes()
                file.unlink()
                self.assertFalse(inventory._extension_sources(root), path)
                file.write_bytes(data)
            self.assertEqual(inventory._extension_sources(root), cohort)

    def test_menu_review_is_bound_to_each_producer(self):
        if inventory._live(self.root):
            # Real menu, not an invented historical 2D character fixture.
            with TemporaryDirectory() as folder:
                root = Path(folder)
                _copy_sources(self.root, root, inventory._live_cohort(self.root).keys() | inventory.WATER_HD
                              | inventory.WATER_CABINET_PACKS.keys())
                self.assertEqual(inventory._extension_sources(root), inventory._live_cohort(self.root))
                menu = root / inventory.MENU
                menu.write_bytes(menu.read_bytes() + b"\n# new geometry\n")
                self.assertFalse(inventory._extension_sources(root))
                menu.unlink()
                self.assertFalse(inventory._extension_sources(root))
            return
        from unittest.mock import patch
        with TemporaryDirectory() as folder:
            root = Path(folder)
            _copy_sources(self.root, root, set(inventory.EXTENSION_BLOBS) - {inventory.MENU})
            menu = root / inventory.MENU
            menu.parent.mkdir(exist_ok=True)
            menu.write_bytes(b"extends RefCounted\n")
            expected = {path: inventory._blob_id((root / path).read_bytes()) for path in inventory.EXTENSION_BLOBS}
            with patch.object(inventory, "EXTENSION_BLOBS", expected):
                self.assertTrue(inventory._extension_sources(root))
                for path in expected:
                    source = root / path
                    content = source.read_bytes()
                    source.write_bytes(content + b"# new geometry\n")
                    self.assertFalse(inventory._extension_sources(root))
                    source.write_bytes(content)
