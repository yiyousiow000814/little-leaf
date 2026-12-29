import re,glob
from shapely.geometry import box as _bx
from shapely.ops import unary_union as _uu
CX='/home/user/little-leaf/docs/design/world/codex/';FR={}
for _d in glob.glob(CX+'*/地图/先看这里.md'):
    _b=[int(v) for v in re.search(r'范围：x (\d+) 到 (\d+)，y (\d+) 到 (\d+)',open(_d).read()).groups()];FR[_d.split('/')[-3]]=_bx(_b[0],_b[2],_b[1],_b[3])
FU=_uu(list(FR.values()))
