"""Check room IDs and original lines against #740; keep blocked rows separate."""
from pathlib import Path
import csv
import json
from subprocess import check_output
import zlib

ROOT = Path(__file__).resolve().parents[2]
DOC = ROOT / 'docs/design/godot3d/homes'
SCOPE = 'e3ac664e:docs/design/world/codex/城外/房子/散屋/大房子.json'
CASES = [
    (9881, '脚印', '单人矮床_C@枫', 'StepsA'),
    (9907, '脚印', '单人矮床_C@枫', 'StepsB'),
    (9921, '脚印', '单人矮床_A@枫', 'StepsC'),
    (13254, '长凳', '长饭桌和长凳_A@叶', 'SeatA'),
    (13288, '长凳', '长饭桌和长凳_B@叶', 'SeatB'),
    (13514, '鱼放在', '长饭桌和长凳_C@叶', 'Tray'),
    (13317, '马蹄铁', '锻炉_B@城', 'Iron'),
    (13163, '手杖', '木长凳_C', 'Staves'),
    (13293, '石头', '单人床_A', 'Stone'),
    (13105, '杯子', '望远镜_B', 'Cups'),
    (16592, '手套', '瓷砖炉_C@叶', 'Gloves'),
    *((i, '冰箱', '冰箱', '') for i in [13290, 13235, 13256]),
]


def main():
    homes = {r['编号']: r for r in json.loads(check_output(['git', 'show', SCOPE], cwd=ROOT))}
    with (DOC/'lifenext/ledger.csv').open(encoding='utf-8-sig') as stream:
        ledger = [r for r in csv.DictReader(stream) if r['地区'] == '城外']
    assert len(ledger) == 315
    out = DOC/'lifeouter15'
    plans = ROOT/'game/town/furnish/outland.json'
    indices = json.loads(plans.read_bytes())
    batch = set()
    with plans.with_suffix('.bin').open('rb') as source, (out/'ledger.csv').open('w', encoding='utf-8-sig', newline='') as report:
        emit = csv.writer(report, lineterminator='\n').writerow
        emit(['地区', '编号', '句序', '原句', '门面东', '门面南', '实装家具', '结果', '机位'])
        for key, note, match, shot in CASES:
            row, = [r for r in ledger if r['编号']==str(key) and note in r['原句']]
            index = int(row['句序'])
            assert row['实物复核']=='待查' and (key,index) not in batch
            batch.add((key,index))
            home = homes[key]
            assert home['痕迹'][index-1]==row['原句']
            offset, length, _ = indices[str(key)]
            source.seek(offset)
            layout = json.loads(zlib.decompress(source.read(length)))[0]
            packed = [item for item in layout if match in item[0]]
            planned = [item for room in home['里面'] for item in room['家具'] if match in item['型号']]
            assert bool(shot) == bool(packed) == bool(planned), key
            if shot:
                assert (out/('Mark'+shot+'.jpg')).exists()
            emit(['城外',key,index,row['原句'],*home['位置']['门面正中'],match if packed else '', '新增可见部分' if shot else '未找到冰箱型号',shot])
    print('checked',len(batch),'new visible',sum(bool(r[3]) for r in CASES))


if __name__=='__main__':
    main()
