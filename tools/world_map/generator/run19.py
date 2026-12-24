# runs sitefix19.py after the double ways are gone, with the helpers it needs. exec'd at the end of doubles.py
import collections as _c16,random,json,shapely,shapely.affinity
from shapely.ops import nearest_points,substring,unary_union
exec(open('/tmp/h/sitefix.py').read().split('# ------------------------------------------------ 小叶镇')[0])
exec(open('/tmp/h/sitefix17.py').read().split('\n@fix')[0])
exec(open('/tmp/h/sitefix19.py').read())
exec(open('/tmp/h/sitefix20.py').read())
exec(open('/tmp/h/sitefix21.py').read())
exec(open('/tmp/h/sitefix22.py').read())
exec(open('/tmp/h/sitefix23.py').read())
exec(open('/tmp/h/sitefix24.py').read())
