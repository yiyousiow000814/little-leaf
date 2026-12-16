"""Small counterexamples for sustained, real-delta diagnostics."""
from copy import deepcopy
import unittest

from trace_live import wrap
from service_curves import TEXTURE, curve, distribution, validate


class Curves(unittest.TestCase):
    def test_service_wrapper_preserves_indentation(self):
        for indent in (" ", "    ", "\t"):
            source = "func spawn(id:int)->int:\n"+indent+"return id\n"
            result = wrap(source, "spawn", 4)
            self.assertIn("\n"+indent+"return scope_result", result)
            self.assertTrue(result.endswith("_traced_spawn(id:int)->int:\n"+indent+"return id\n"))
            for line in result.splitlines():
                if not line.startswith("func "):
                    self.assertTrue(line.startswith(indent) and not line[len(indent)].isspace())

    def test_uneven_clock(self):
        frames = [10000, 50000, 100000, 110000, 10000]
        result = distribution(frames)
        self.assertAlmostEqual(result["fps"], 5/.28)
        self.assertEqual(result["longest_below_60_s"], .26)
        self.assertEqual(result["streak_end_frame"], 4)
        self.assertEqual(result["over_50000_us"], 2)
        self.assertEqual(result["over_100000_us"], 1)
        self.assertEqual(result["p99.9_ms"], 110)
        self.assertAlmostEqual(result["low_0.1_fps"], 1/.11)
        self.assertEqual(result["worst_frame"], 4)
        self.assertAlmostEqual(list(curve(frames))[-1][-1], 5/.28)
        self.assertAlmostEqual(list(curve([200000, 700000, 300000]))[-1][-1], 2)
        self.assertEqual(distribution([16666,16667])["longest_below_60_s"], .016667)
        self.assertAlmostEqual(distribution([5000]*998+[50000,150000])["low_1_fps"], 10/.24)
        for bad in ([], [0], [-1], [True], [float("nan")]):
            with self.assertRaises(ValueError):
                distribution(bad)

    def test_active_exclusions(self):
        state = dict(open=True, paused=False, writes_suppressed=True, visible=True, cap=0, vsync=0)
        receipt = dict(scenario=TEXTURE+"WM", source="stage/native-probe", run_id="synthetic",
                       phases=[["preparation",0,0],["warmup",5,1],["active-service",6,49],
                               ["finished",306,349]],hidden=[])
        sheets = dict(traffic=10,items=15,rings=20,actors=100,legacy={},fallbacks={},
                      stations=dict(stove=300,beverage=300,sink=300))
        data = dict(before=state,after=state,supervision=receipt,sheets=sheets,errors=[],info=[[],[],[],[]],
                    installed_start=[1,0,48,0],installed_end=[1,0,348,14,230],
                    active_setup=dict(staff=22,guests=30),size="(1360, 880)",live_frames=300,
                    service_samples=[[i,(i+1)*1000000,i,0,[[g,"waiting",False] for g in range(30)],
                                      {"idle":22}] for i in range(300)],
                    ticks=[[i,i,30,22,True] for i in range(300)],
                    exclusive_names=["other"],exclusive_us=[[1000000]]*300,
                    data=[[1000000,800000,200000,0,0,500,7900]]*300)
        validate(data)
        for key,value in (("live_frames",299),("ticks",data["ticks"][:-1]),
                          ("service_samples",data["service_samples"][1:]),
                          ("service_samples",data["service_samples"]*2),
                          ("exclusive_us",[]),("captures",True),("errors",["lost sprite"]),
                          ("sheets",dict(sheets,stations={})),
                          ("sheets",dict(sheets,legacy={"item/stove/item":1})),
                          ("supervision",dict(receipt,hidden=[14])),
                          ("after",dict(state,open=False))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate(dict(data,**{key:value}))
        early = deepcopy(data)
        early["data"][-1][0] -= 1
        with self.assertRaises(ValueError):
            validate(early)


if __name__ == "__main__":
    unittest.main()
