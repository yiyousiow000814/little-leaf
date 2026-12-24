from copy import deepcopy
import unittest

from tools.geometry_qa.dining import dining_contract, square_pair, support_margin


class SquareDining(unittest.TestCase):
    def setUp(self):
        self.row = dict(
            kind="table_set_cottage", turn=0, dining_front=[0, 1], dock_target_tiles=[0, -.15],
            service_plane_origin=[0, -27], plate=[-4.76, -24.62], cup=[3.06, -36.69],
            vase=[12.24, -31.76], seat_top_polygon=[[0, -26.75], [17.5, -18], [0, -9.25], [-17.5, -18]],
            observed_table=dict(style="cottage", variant="cottage_single",
                                planes=[[[0, -46.5], [39, -27], [0, -7.5], [-39, -27]]],
                                rounded=[[], [], [[0, -39.05], [30.6, -23.75], [0, -8.45], [-30.6, -23.75]]],
                                supports=[[p, [], 3.8] for p in
                                          [[0, -11.88], [21.76, -1], [-21.76, -1], [0, 9.88]]]))
        top = self.row["observed_table"]
        top["pick"] = deepcopy(top["planes"][0])

    def test_oak_cushion_is_under_hips_not_at_the_old_stance_origin(self):
        self.row.update(kind="table_set", seat_basis="chair",
                        seat_top_polygon=[[-25.95, -30.025], [22.05, 17.975], [768, 768]])
        self.row["observed_table"].update(style="basic", variant="oak_single",
                                          rounded=[[[-40, -50], [40, 22], [1280, 1152]]])
        square_pair(self.row)
        self.row["seat_top_polygon"] = [[-29.07, -28.465], [18.93, 19.535], [768, 768]]
        with self.assertRaisesRegex(ValueError, "GEO06 seat"):
            square_pair(self.row)

    def test_shrinking_paint_and_pick_together_still_fails(self):
        square_pair(self.row)
        top = self.row["observed_table"]
        for corner in top["planes"][0] + top["pick"]:
            corner[0] *= .82
            corner[1] = (corner[1]+27)*.82-27
        with self.assertRaisesRegex(ValueError, "GEO06"):
            square_pair(self.row)

    def test_support_shift_and_stale_contour_are_independent(self):
        top = self.row["observed_table"]
        top["supports"][0][0][0] += 1
        with self.assertRaisesRegex(ValueError, "GEO17"):
            square_pair(self.row)
        top["pick"][2][1] -= 1
        with self.assertRaisesRegex(ValueError, "GEO05"):
            square_pair(self.row)

    def test_missing_turn_and_overhanging_dish(self):
        with self.assertRaisesRegex(ValueError, "Missing dining"):
            dining_contract({"dining_planes":[self.row]}, ["dining:table_set_cottage"])
        self.assertLess(support_margin([28, -27], [14.7, 7.1]), 0)

    def test_shape_checks_require_product_identity(self):
        for kind, variant, style in (
            ("table_set_cottage", "cottage_single", "basic"),
            ("table_set_retro", "retro_single", "basic"),
            ("table_set", "legacy_bench", "basic"),
        ):
            top = dict(variant=variant, style=style, rims=[[0, -27, 25, 12]])
            row = dict(kind=kind, turn=1, observed_table=top)
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "Dining identity"):
                dining_contract({"dining_planes": [row]}, ["dining:" + kind])
