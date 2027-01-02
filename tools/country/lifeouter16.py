"""Verify selected everyday additions against the actual furniture, not story sentences."""
from pathlib import Path
import csv
import json
from subprocess import check_output
import zlib

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/design/godot3d/homes/lifeouter16'
SCOPE = 'cd169154f:docs/design/world/codex/城外/房子/散屋/大房子.json'
CASES = [
    (13840, '守夜灯架_C@城', '灯下壶杯', 'Lamps'),
    *((i, '矮桌和坐垫_', '原席编纹', f'Weave{v}') for i, v in zip([9855, 9893, 9925], 'ABC')),
    *((i, '一口灶_', '原灶锅具', f'Kettle{v}') for i, v in zip([9881, 9907, 9921], 'ABC')),
]


def main():
    homes = {r['编号']: r for r in json.loads(check_output(['git', 'show', SCOPE], cwd=ROOT))}
    plans = ROOT/'game/town/furnish/outland.json'
    indices = json.loads(plans.read_bytes())
    runtime = (ROOT/'game/terrain/outland/lifeouter16.gd').read_text(encoding='utf-8')
    batch = set()
    with plans.with_suffix('.bin').open('rb') as source, (DOC/'ledger.csv').open('w', encoding='utf-8-sig', newline='') as report:
        emit = csv.writer(report, lineterminator='\n').writerow
        emit(['地区', '编号', '门面东', '门面南', '实装家具', '保留内容', '机位'])
        for key, match, kept, shot in CASES:
            assert key not in batch and f'"{key}"' in runtime
            batch.add(key)
            home = homes[key]
            offset, length, _ = indices[str(key)]
            source.seek(offset)
            layout = json.loads(zlib.decompress(source.read(length)))[0]
            packed, = [item[0] for item in layout if item[0].startswith(match)]
            planned, = [item['型号'] for room in home['里面'] for item in room['家具'] if item['型号'].startswith(match)]
            assert packed == planned and packed in runtime, key
            for prefix in ('Mark', 'BeforeMark'):
                assert (DOC/(prefix+shot+'.jpg')).is_file()
            emit(['城外', key, *home['位置']['门面正中'], packed, kept, shot])
    print('households', len(batch), 'paired views', len(CASES))


if __name__ == '__main__':
    main()
