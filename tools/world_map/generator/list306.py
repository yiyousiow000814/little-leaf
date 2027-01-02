# 白鹤城 (26120,12005): the white wall ran slantwise through two yards; the yards meet at a right angle now
from shapely.geometry import LineString,Point,Polygon,box
_q=Point(26120,12005)
_a=next(a for a in AR if a.get('t')=='白鹤站前 21 号的院子');_g=next(a for a in AR if a.get('t')=='锻冶坊 2 号的院子');_c=next(a for a in AR if a.get('t')=='白鹤站前 17 号的院子')
_o=[b['g'].buffer(.02) for b in BL if b['g'].distance(_q)<30]
def _set(a,g):
    for u in _o: g=g.difference(u)
    a['g']=max(getattr(g,'geoms',[g]),key=lambda v:v.area);print(a['t'],round(a['g'].area))
_set(_g,_g['g'].union(box(26113.4,11999,26128.0,12007.5)));_set(_a,_a['g'].difference(box(26100,11990,26140,12007.5)).union(box(26116.5,12007.5,26128.2,12014.0)));_set(_c,_c['g'].difference(box(26116.5,12000,26140,12020)).union(box(26112,12007.5,26116.5,12012)))
_n=len(LN);LN[:]=[l for l in LN if not(l['k']=='whitewall' and l['l'].distance(Point(26117.3,12008.5))<2.6 and l['l'].length<40) and not(l['k']=='hedge' and l['l'].distance(Point(26124,11998.7))<.2 and l['l'].length<14)]
print('gone',_n-len(LN))
LN.append(dict(k='whitewall',l=LineString([(26115.1,12007.6),(26128.0,12007.6)])));LN.append(dict(k='whitewall',l=LineString([(26116.6,12007.6),(26116.6,12015.0)])))
LN.append(dict(k='hedge',l=LineString([(26113.4,11999.2),(26114.2,11998.8),(26127.8,11998.8),(26127.8,12007.0)])))
