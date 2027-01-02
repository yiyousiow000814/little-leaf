"""Western station frontage. Ranges refer to untouched fixtures00 Props.

First-segment and extension cuts share two source batches. Combine their
original triangle ranges before any deletion so the old indices never drift.
"""
import numpy as np

# start, end-exclusive, type and ground anchor in 小叶镇/地图/小物件.geojson
# 17646's tyre and bicycle form a single group across the shop boundary.
# At 17404 the frontage had a second complete pair; keep the same rule.
WEST = {
    10535530: [
        (6526,6762,'bike',8909.5,7095.6),
        (6762,6802,'tyre',8905.4,7096.1),
        (6802,6988,'cafeset',8892.7,7097.9),
        (6988,7174,'cafeset',8888.8,7098.6),
        (7174,7438,'board',8887.4,7098.6),
        (7438,7744,'trestles',8873.0,7101.2),
        (7744,8050,'trestles',8867.5,7102.2),
        (8050,8236,'cafeset',8853.1,7104.5),
        (8236,8492,'board',8848.9,7104.9),
        (8492,8654,'tableset',8841.0,7106.4),
        (8654,8816,'tableset',8836.9,7107.0),
        (9626,9812,'cafeset',8875.6,7127.5),
        (9812,9998,'cafeset',8879.5,7126.8),
        (9998,10304,'trestles',8893.5,7124.4),
        (10304,10540,'bike',8857.4,7130.4),
        (10540,10580,'tyre',8861.5,7129.8),
        (11438,11633,'aws_4',8909.6,7091.2),
        (11633,11811,'basket',8908.0,7092.8),
        (11811,12054,'awl_1',8892.2,7129.1),
        (12054,13064,'st_sweet',8891.9,7127.7),
    ],
    12109950: [
        (1485,1656,'aws_4',8879.7,7098.7),
        (1656,1827,'aws_2',8874.7,7099.5),
        (1827,2046,'awl_7',8844.8,7104.3),
        (2265,2436,'aws_6',8883.5,7127.6),
        (2436,2655,'awl_2',8877.8,7128.5),
        (2655,2874,'awl_0',8849.3,7133.1),
    ],
}
RAIL = (18035869, 'd3e7dd3f663aea541193c4fd37b874439d52632f8c3a3f9d8f56f08d95d11747', 189)
IDS = {17376,17374,17375,17373,17372,17370,17371,17646,17645,
       17647,17400,17401,17404,17402,17403}


def extend(offset, triangles, removed):
    for start,stop,kind,x,z in WEST.get(offset,()):
        assert 0 <= start < stop <= len(triangles)
        assert not removed[start:stop].any(), (offset,start)
        old = triangles[start:stop][:, :, [0,2]]
        # Canopies project up to 2 m forward of their wall anchors.
        limit = 3.45 if kind.startswith('aw') else 1.55
        assert np.max(np.linalg.norm(old - [x,z], axis=-1)) < limit, (offset,start)
        removed[start:stop] = True
    return np.flatnonzero(np.diff(np.r_[False,removed,False])).tolist()
