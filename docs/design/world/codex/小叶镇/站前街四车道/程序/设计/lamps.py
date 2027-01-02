import sys
exec(open('/tmp/x/v6/all6.py').read().split("if __name__=='__main__'")[0])
import csv,json,glob
from shapely.geometry import LineString
MV={}
for f in glob.glob('/tmp/x/v6/move_*.json'):
  for i,k,s,v,a,b,r in json.load(open(f)):MV[i]=(k,a,b)
L=[(i,s,v) for i,k,s,v,_ in OBJ if k=='lamp']
out=[]
for r in csv.DictReader(open('/tmp/p740/docs/design/world/codex/共用/路灯/站前街的路灯_等整条街重画.csv',encoding='utf-8-sig')):
  s,v=sv((float(r['x']),float(r['y'])));b=min(L,key=lambda q:math.hypot(q[1]-s,q[2]-v));d=math.hypot(b[1]-s,b[2]-v)
  m=MV.get(b[0]);S1,V1=(m[1],m[2]) if m else (b[1],b[2])
  if S1 is None:out.append((r['765编号'],round(s,1),round(v,1),'没地方'));continue
  p=Point(S1,V1);ke=ROAD.union(JR).distance(p);l=PAVE.intersection(LineString([(S1,math.copysign(7.9,V1)),(S1,math.copysign(26,V1))]));q=[g for g in Cc(l) if g.distance(p)<.3]
  w=max(abs(V1)-.2-min(abs(q[0].bounds[1]),abs(q[0].bounds[3])),max(abs(q[0].bounds[1]),abs(q[0].bounds[3]))-abs(V1)-.2) if q else -1
  out.append((r['765编号'],round(s,1),round(v,1),round(d,2),'搬到' if m else '不动',round(S1,1),round(V1,1),'离路缘',round(ke,2),'能走',round(w,2),r['现在的问题']))
bad=[o for o in out if len(o)<5 or o[8]<.3 or o[10]<1.5 or o[3]>.6]
print(len(out),'搬',sum(len(o)>4 and o[4]=='搬到' for o in out),'有问题',len(bad));[print(*o) for o in bad]
json.dump(out,open('lamps.json','w'),ensure_ascii=False)
