from copy import deepcopy
import unittest

from tools.geometry_qa.dining import dining_contract, square_pair, support_margin


class SquareDining(unittest.TestCase):
    def setUp(self):
        self.row = dict(
            kind="table_set_cottage", turn=0, dining_front=[0, 1], dock_target_tiles=[0, -.37],
            service_plane_origin=[0, -27], plate=[-4.76, -24.62], cup=[3.06, -36.69],
            vase=[12.24, -31.76], seat_top_polygon=[[0, -26.75], [17.5, -18], [0, -9.25], [-17.5, -18]],
            observed_table=dict(style="cottage", variant="cottage_single",
                                planes=[[[0, -46.5], [39, -27], [0, -7.5], [-39, -27]]],
                                rounded=[[], [], [[0, -39.05], [30.6, -23.75], [0, -8.45], [-30.6, -23.75]]],
                                supports=[[p, [], 3.8] for p in
                                          [[0, -11.88], [21.76, -1], [-21.76, -1], [0, 9.88]]]))
        top = self.row["observed_table"]
        top["pick"] = deepcopy(top["planes"][0])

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

    def test_basic_is_not_a_round_exemption_or_a_cottage_seat(self):
        from tools.geometry_qa.dining import _oak_contour
        row = deepcopy(self.row)
        del row["vase"]
        row.update(kind="table_set", seat_center_shift=[-1.014, .507],
                   seat_top_polygon=[[-3.159, -26.1315], [16.263, -16.4205], [1.131, -8.8545], [-18.291, -18.5655]])
        top = row["observed_table"]
        top.update(style="basic", variant="oak_single", planes=[_oak_contour()], pick=_oak_contour(),
                   oak_feet=[[i*.365, j*.365] for i in (-1, 1) for j in (-1, 1)])
        square_pair(row)
        for field, message in [("pick", "GEO05"), ("oak_feet", "GEO17")]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                changed = deepcopy(row)
                changed["observed_table"][field][0][0] += 1
                square_pair(changed)
        with self.assertRaisesRegex(ValueError, "GEO06 seat"):
            square_pair(dict(row, seat_top_polygon=self.row["seat_top_polygon"]))
        with self.assertRaisesRegex(ValueError, "variant mismatch"):
            dining_contract({"dining_planes":[dict(row, observed_table=dict(top, style="legacy_bench"))]},
                            ["dining:table_set"])
        for point in top["planes"][0] + top["pick"]:
            point[0] *= .82
        with self.assertRaisesRegex(ValueError, "GEO06"):
            square_pair(row)
