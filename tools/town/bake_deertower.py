"""Refresh the deer precinct without regrading other streets during a map precision change."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys

import regions
from stream import jsonfile


def overlay(base, current, dest):
    """Use the baseline street and garden survey except for #336 and its courtyard."""
    (dest.parent / '共用').mkdir()
    shutil.copy(base.parent / '共用/坏掉的东西.json', dest.parent / '共用')
    shutil.copytree(base / '地图', dest / '地图')
    shutil.copytree(current / '鹿影塔', dest / '鹿影塔')
    for name, ids in [('地块', [2, 282, 283, 284, 285, 633]), ('房子', [7]),
                      ('小物件', [1551, 1552, 1556, 1557])]:
        path = dest / '地图' / f'{name}.geojson'
        src = json.loads((current / '地图' / path.name).read_bytes())['features']
        data = json.loads(path.read_bytes())
        for i in ids:
            p = src[i]['properties']
            assert p['kind'] == data['features'][i]['properties']['kind']
            if name == '房子':
                assert p['id'] == 336 and p['door'] == [26320, 9246.4]
            data['features'][i] = src[i]
        if name == '小物件':
            # The revised lantern survey deletes the overly close doubles.
            keep = [r for r in data['features'] if r['properties']['kind']!='lowlamp']
            lamps = [r for r in src if r['properties']['kind']=='lowlamp']
            assert len(lamps)==54
            data['features'] = keep+lamps
        jsonfile(path, data)
    path = dest / '地图' / '房子高度.json'
    levels = json.loads(path.read_bytes())
    row = next(r for r in json.loads((current / '地图' / path.name).read_bytes())['房子'] if r[0] == 336)
    levels['房子'] = [row if r[0] == 336 else r for r in levels['房子']]
    jsonfile(path, levels)


if __name__ == '__main__':
    with TemporaryDirectory() as temp:
        regions.D = Path(temp) / '鹿鸣原'
        overlay(Path(sys.argv[1]), Path(sys.argv[2]), regions.D)
        regions.slug = 'antler'
        regions.out = regions.shared.ROOT / 'game/town/antler'
        regions.bake(sys.argv[3:] or ['earth', 'fixtures', 'yards', 'houses', 'views'])
