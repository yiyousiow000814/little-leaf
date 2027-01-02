"""Collect moving balcony panes in the dwelling frame, before map transforms."""
import json
from math import atan2
from pathlib import Path
import sys

import star_front as front
from star_homes import designs


def build(root):
    bank = {}
    for h in designs(root):
        if not h.get('外观', {}).get('阳台'):
            continue
        levels = {i: list(front.edges(t['轮廓'])) for t in h['轮廓']
                  for i in range(t['从层'], t['到层'] + 1)}
        items, doors, _ = front.openings(h, levels)
        rows = []
        for (j, edge), group in items.items():
            for x, _, item in group:
                centre = doors.get(id(item))
                if centre is None:
                    continue
                # Track is offset from the fixed sash. Slide towards the wider
                # fixed light, or into a wall pocket on a narrow opening.
                u, v = front.along(edge, centre, item.get('往里', .11) - .043)
                z = h['每层'][j-1]['地板'] + item.get('底', 0) + .06
                angle = atan2(edge[3]-edge[1], edge[2]-edge[0])
                sign = 1 if x >= centre else -1
                rows.append([round(n, 5) for n in (u,z,-v,angle,item['高']-.12,sign)])
        assert len(rows) == len(h['外观']['阳台']), h['编号']
        bank[h['编号']] = rows
    assert sum(map(len, bank.values())) == 7531
    out = Path(__file__).resolve().parents[2]/'game/town/star/tracks.json'
    out.write_bytes(json.dumps(bank, separators=(',', ':')).encode())
    print(len(bank), 'buildings with 7531 operable balcony panels')


if __name__ == '__main__':
    build(Path(sys.argv[1]))
