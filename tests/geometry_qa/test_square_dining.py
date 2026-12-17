from copy import deepcopy
import unittest

from tools.geometry_qa.dining import dining_contract, square_pair, square_tabletop, support_margin


class SquareDining(unittest.TestCase):
    def setUp(self):
        self.row = dict(
            kind="table_set_cottage", turn=0, dining_front=[0, 1], dock_target_tiles=[0, -.37],
            service_plane_origin=[0, -27], plate=[-4.76, -24.62], cup=[3.06, -36.69],
            vase=[12.24, -31.76], seat_top_polygon=[[0, -26.75], [17.5, -18], [0, -9.25], [-17.5, -18]],
            observed_table=dict(style="cottage", variant="cottage_single", rims=[],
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

    def test_old_elevated_ellipse_and_wrong_style_are_not_square(self):
        square_tabletop(self.row)
        top = self.row["observed_table"]
        top["rims"] = [[0, -27, 25, 12]]
        with self.assertRaisesRegex(ValueError, "Elevated round"):
            square_tabletop(self.row)
        top["rims"] = [[0, -2.38, 15, 6.5]]
        square_tabletop(self.row)  # An oval ground disk is not an oval top.
        top["style"] = "retro"
        with self.assertRaisesRegex(ValueError, "Unexpected table identity"):
            square_tabletop(self.row)

    def test_shrunk_geometry_cannot_hide_behind_exact_pick_identity(self):
        for turn in range(4):
            with self.subTest(turn=turn):
                row = deepcopy(self.row)
                row.update(kind="table_set_retro", turn=turn)
                table = row["observed_table"]
                table.update(variant="retro_single", style="retro")
                corners = table["planes"][0][turn:] + table["planes"][0][:turn]
                table.update(planes=[corners], pick=deepcopy(corners))
                square_tabletop(row)
                for point in table["planes"][0] + table["pick"]:
                    point[0] *= .78
                    point[1] = (point[1] + 27) * .78 - 27
                with self.assertRaisesRegex(ValueError, "Drawn square"):
                    square_tabletop(row)

    def test_missing_turn_and_overhanging_dish(self):
        with self.assertRaisesRegex(ValueError, "Missing dining"):
            dining_contract({"dining_planes":[self.row]}, ["dining:table_set_cottage"])
        self.assertLess(support_margin([28, -27], [14.7, 7.1]), 0)
