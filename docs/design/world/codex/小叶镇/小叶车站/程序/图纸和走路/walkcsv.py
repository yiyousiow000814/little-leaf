# 人行道高度.csv：每 2 米一行。世界坐标
import numpy as np,math
src=open('/tmp/t/leafwalk.py').read().split('def pavs')[0];STONE=np.ones(3);col=lambda c:STONE;exec(src)
o=['世界 Z,路边线 X,路面高,街边人行道高,雨棚下面那一条高,高差,有没有栏杆']
for Z in range(7073,7158,2):
    x=Z-7115
    k=float(zk(x));s=(ys(x) if abs(x)<=37.25 else None) if abs(x)>=9.6 else None;d=None if s is None else s-pv(x)
    o.append(f"{Z},{9333-k:.2f},{float(rd(x))+65.1:.2f},{(pv(x))+65.1:.2f},{'' if s is None else f'{s+65.1:.2f}'},{'' if d is None else f'{d:+.2f}'},{'有' if 9.9<abs(x)<41.9 else '没有，连成一片'}")
open('人行道高度_leaf.csv','w').write('\n'.join(o)+'\n')
