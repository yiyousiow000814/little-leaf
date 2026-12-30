from pathlib import Path
import csv
import gzip
import math

ROOT = Path(__file__).resolve().parent
with (ROOT/'compare.csv').open(encoding='utf8') as f:
    table = {(r['run'], r['device'], r['take']):r for r in csv.DictReader(f)}
assert len(table) == 128
for device in ('Intel/low', 'Nvidia/medium'):
    first = None
    for run in ('LodStart47', 'LodAfter47'):
        with gzip.open(ROOT/run/device/'frames.csv.gz', 'rt', encoding='utf8') as f:
            raw = list(csv.DictReader(f))
        cameras = [(r['take'],r['frame'],r['eye_x'],r['eye_y'],r['eye_z']) for r in raw]
        assert len(raw) == len(set(cameras)) == 6541
        if first is not None:
            assert cameras == first
        first = cameras
        for take in {'all'} | {r['take'] for r in raw}:
            row = table[run,device,take]
            seq = [r for r in raw if take == 'all' or r['take'] == take]
            values = sorted(int(r['wall_us']) for r in seq)
            worst = max(seq,key=lambda x:int(x['wall_us']))
            n = len(seq)
            assert int(row['n']) == n
            assert float(row['fps']) == round(1e6*n/sum(values),2)
            assert float(row['max_ms']) == values[-1]/1000
            assert float(row['p95_ms']) == values[math.ceil(.95*n)-1]/1000
            assert int(row['unfocused']) == sum(int(r['focused'])==0 for r in seq)
            assert int(row['over50ms']) == sum(v>50000 for v in values)
            assert (row['worst_scene'],row['worst_frame']) == (worst['take'],worst['frame'])
    print(device, 'matched', len(first))
