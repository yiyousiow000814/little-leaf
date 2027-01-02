# drives a car can not reach, and drives that lie on a car park or a petrol station's yard
import json
from collections import Counter
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely.strtree import STRtree
PD=[a for a in AR if a['k'] in('dvg','dvs','dvf','dvc','dvb','dvl','dvp','dve','dvd')]
h_=[g for g in S['w']+S['f']+[x for v in S['m'].values() for x in v]]+[r['l'].buffer(r['w']/2) for r in RD if not r.get('gone') and r['c'] not in('steps','path')]+[a['g'] for a in AR if a['k'] in('court','court_d','yard','gravelc','sandlot','snowlot','plaza','plaza_d','deck','walk')];Th=STRtree(h_)
NO=[a for a in PD if not len(Th.query(a['g'],predicate='dwithin',distance=1.1))]
_at=lambda a,x,y,d: a['g'].distance(Point(x,y))<d
GO=NO+[a for a in PD if not any(a is n for n in NO) and (_at(a,10870,6800,2) or _at(a,14018,7908,2.5) or _at(a,25221,6666,2.5) or _at(a,21506,12973,2.5) or _at(a,3523,7791,2.5))]
gz=unary_union([a['g'] for a in GO]).buffer(.6);gz=[g for g in getattr(gz,'geoms',[gz])];gone=[(round(g.centroid.x,1),round(g.centroid.y,1)) for g in gz if g.area>12]
json.dump(gone,open('/tmp/bt/gone167.json','w'));print('drives out',len(gone),gone)
ids={id(a) for a in GO};PK=[a for a in AR if a['k']=='pkwalk']
for a in GO:
    n=[p for p in PK if p['g'].intersection(a['g']).area>5]
    if n: n[0]['g']=max(getattr((u:=unary_union([n[0]['g'],a['g'].buffer(.1)])),'geoms',[u]),key=lambda q:q.area)
AR[:]=[a for a in AR if id(a) not in ids]
b=[p for p in PT if (p[0][:3]=='car' or p[0] in('cport','vine')) and any(g.contains(Point(p[1:3])) for g in gz)];print('cars out',len(b),[p[0] for p in b]);PT[:]=[p for p in PT if not any(p is q for q in b)]
