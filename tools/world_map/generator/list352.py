# 鹿鸣原: where one of the 84 old stone lanterns already stands within 4 m, the new low lamp is left out (asked by the 3D side, PR 765)
import sys;sys.path.insert(0,'/tmp/h');from four339 import *
_t=STRtree([Point(p[1],p[2]) for p in PT if p[0]=='toro']);_n=len(PT)
PT[:]=[p for p in PT if not(p[0]=='lowlamp' and len(_t.query(Point(p[1],p[2]),'dwithin',distance=4)))]
print('352 low lamps out',_n-len(PT))
