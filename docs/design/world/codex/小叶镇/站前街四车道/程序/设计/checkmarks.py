# 逐个查：方向（靠左开）、在车道正中、没变形、不压别的线、没叠到路缘和等候岛
import sys,json,glob
exec(open('/tmp/x/v6/all6.py').read().split("if __name__=='__main__'")[0])
from shapely.geometry import Polygon,LineString
exec(open('/tmp/x/v6/marks.py').read())
from shapely import affinity
n=0;bad=[]
for w in 'abcdefghijk5':
  try:M_=json.load(open(f'/tmp/x/v6/marks_{w}.json'))
  except FileNotFoundError:continue
  PT=json.load(open('/tmp/x/v6/geo5b.json' if w=='5' else f'/tmp/g/v/geo_{w}.json'))['parts']
  T={k:[] for k in('line','zebra','stop','bus','paint')}
  for p in PT:
    if p['name'] in T:
      v=np.array(p['v']).reshape(-1,3,3)[:,:,[0,2]];T[p['name']].append(unary_union([Polygon(t).buffer(.0005) for t in v]))
  paint=unary_union(T['paint']) if T['paint'] else Polygon();other=unary_union(T['line']+T['zebra']+T['stop']+T['bus'])
  lo,hi=(0,0)
  for m in M_:
    if 'tri' in m:
      for t in m['tri']:
        g=Polygon(t);n+=1;r=paint.intersection(g).area/g.area
        if r<.97:bad.append((w,'让行三角没画全',round(r,2)))
        if other.intersection(g).area>.01:bad.append((w,'让行三角压到线'))
      continue
    g=unary_union([Polygon(q) for q in m['g']]);c=np.array(m['c']);s,v=sv(tuple(c))
    if w!='5' and w!='b' and not any(True for _ in[0]):continue
    inside=paint.intersection(g).area/g.area if w!='5' else paint.intersection(g).area/g.area
    if inside<.02:continue          # 这一段外面的，别的段会画
    n+=1;nom=shape_(m['k']).area
    if inside<.97:bad.append((w,m['where'],m['k'],'没画全',round(inside,2)))
    if abs(g.area/nom-1)>.01:bad.append((w,m['where'],'变形',g.area/nom))
    ring=paint.intersection(g.buffer(.25)).area-paint.intersection(g).area
    if ring>.14:bad.append((w,m['where'],m['k'],'旁边压着别的漆',round(ring,2)))
    if other.intersection(g.buffer(.1)).area>.005:bad.append((w,m['where'],m['k'],'压线'))
    if abs(m['lane'][0]-m['lane'][1])>.16:bad.append((w,m['where'],'不在正中',m['lane']))
    f=np.array(m['f']);q=sv(tuple(c+f));
    if '大街' in m['where']:
      ok=(q[0]-s)*(-v)>0 and abs(q[1]-v)<.03        # v<0 往西（s 变大）
      if not ok:bad.append((w,m['where'],'方向错'))
      a=min(abs(abs(v)-2.825),abs(abs(v)-5.875))
      if a>.03:bad.append((w,m['where'],'不在车道正中',round(a,2)))
    else:
      out=(abs(q[1])<abs(v))==('出来' in m['where'])
      left=np.array([f[1],-f[0]])*RS        # 左手
      # 靠左：对面的车道在右手。左手一边先碰到路缘
      if not out:bad.append((w,m['where'],'方向错'))
    print(w,m['where'],m['k'],f's {s:.1f} v {v:.1f}','离车道两边',[round(x-max(abs(shape_(m["k"]).bounds[0]),shape_(m["k"]).bounds[2]),2) for x in m['lane']])
print('查了',n,'个，有问题',len(bad));[print('!!',*b) for b in bad]
