"""Catch returns to the specific nested roster scans in routed service."""
from pathlib import Path
import re
import unittest

from scaling_report import GUESTS, HOME, PEER_BUILD, RETIRE, guard


class Scaling(unittest.TestCase):
    def test_settled_roster(self):
        visits = {"roster mutation": 80, "identity query": 305,
                  "_animate_staff/for other_index in active_station_peers": 143}
        guard({**visits, PEER_BUILD: 160}, 80)
        with self.assertRaises(ValueError):
            guard({**visits, PEER_BUILD: 240}, 80)
        for key in (HOME, GUESTS, RETIRE, "identity fallback", "roster mutation", "identity query"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                guard({**visits, key: 0 if key == "identity query" else 1}, 80)

    def test_no_inner_roster_lookup(self):
        main = (Path(__file__).resolve().parents[3]/"game/scripts/main.gd").read_text()
        for name in ("_animate_staff", "_available_work_route_length", "_service_destination",
                     "_staff_idle_cell", "_assign_service_job", "_service_station"):
            body = main.split("func "+name+"(", 1)[1].split("\nfunc ", 1)[0]
            self.assertNotRegex(body, r"staff_states\s*\.\s*find\s*\(", name)
        # Outside the routed sweep callers can supply arbitrary anonymous claims.
        body = main.split("func _available_work_route_length(", 1)[1].split("\nfunc ", 1)[0]
        for line in body.splitlines():
            if re.search(r"claimed\s*\.\s*count\s*\(", line):
                self.assertIn("is_same(claimed,_sweep.claimed) else", line)
