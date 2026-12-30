"""Select continuous stairs from the original street and door.

Input: directory with a routes.json containing Star River cases from round 19.
Output: a fresh directory for through_walk.gd. No treads are moved or added.
"""

import argparse
import json
from pathlib import Path


def select(route):
    assert route["slug"] == "star"
    flights = route["flights"]
    count = route["storeys"] - 1
    if count < 2 or len(flights) <= count:
        return route
    # A stair bank can terminate partway up a tower. Follow an entire
    # column from level one only when every actual tread flight is present.
    columns = {}
    for flight in flights:
        x, _y, z = flight[1][0]
        columns.setdefault((x, z), []).append(flight)
    full = []
    for items in columns.values():
        if len(items) != count:
            continue
        top = 0.0
        ordered = sorted(items, key=lambda f: f[1][0][1])
        for _, steps in ordered:
            delta = steps[0][1] - top
            if not 0 < delta < 0.295:
                break
            top = steps[-1][1]
        else:
            full.append(ordered)
    if len(full) != 1:
        return route
    return dict(route, flights=full[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    selected = []
    for item in json.loads((args.source / "routes.json").read_bytes()):
        if item["slug"] != "star":
            continue
        after = select(item)
        if after is not item:
            selected.append(after)
    args.target.mkdir(parents=True, exist_ok=False)
    (args.target / "routes.json").write_text(json.dumps(selected), encoding="utf8")


if __name__ == "__main__":
    main()
