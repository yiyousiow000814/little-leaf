"""Verify the complete service review before encoding. Visual inspection is separate."""
import csv
from pathlib import Path
import sys


def verify(original, stage, details):
    trace = (original / "service.csv").read_bytes()
    rows = list(csv.reader(trace.decode().splitlines()))
    if len(rows) != 4117 or any(len(r) != 20 or int(r[0]) != i for i, r in enumerate(rows)):
        raise ValueError("Expected 4117 successive service samples for four employees")
    for col, actions in {
        1: "arriving ordering cooking drinking eating checkout_walk paying leaving outside",
        5: "preparing_food cooking leaving_stove",
        9: ("taking_order collecting_plate carrying_plate serving preparing_drink collecting_drink "
            "carrying_drink serving collecting carrying_dishes dropping_dishes wiping"),
        13: "sweeping washing standby",
        17: "taking_payment standby",
    }.items():
        trail = iter(row[col] for row in rows)
        for action in actions.split():
            if action not in trail:
                raise ValueError(f"Missing or out-of-order event {action} in column {col}")
    for folder in (original, stage, details):
        if (folder / "service.csv").read_bytes() != trace:
            raise ValueError(f"Different simulation in {folder}")
        windows = [(2010, 2190), (2220, 2340), (3230, 3290), (3405, 4080)]
        if folder != details:
            windows = [(0, len(rows))]
        expected = {f"{i:05d}.jpg" for start, stop in windows for i in range(start, stop)}
        files = {p.name for p in folder.glob("*.jpg") if p.stat().st_size}
        if files != expected:
            raise ValueError(f"{folder}: unexpected frame set {sorted(files ^ expected)[:10]}")
        print(folder, len(files), "frames, matching trace")


if __name__ == "__main__":
    verify(*(Path(folder) for folder in sys.argv[1:]))
