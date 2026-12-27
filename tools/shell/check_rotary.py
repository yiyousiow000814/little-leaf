from pathlib import Path
import os,sys,json,zipfile,math,hashlib
import shapely as sh,numpy as np
from shapely.geometry import Point,LineString,shape,box
from frontage import plan,cuts
rev=Path(os.environ['CAFE_OUT'])
def raw_features(k):
 for o in json.loads((rev/('new'+k+'.json')).read_bytes()):yield o['properties'],shape(o['geometry'])
from frontage import residential_survey
features=residential_survey(raw_features)
r=list(features('道路'))
doors=sh.MultiPoint([p['door'] for p,g in features('房子')if 'door'in p])
parts,newroad,newwalk,removed=plan(features,doors)
veh,zc,probes=cuts(features,newroad)
from frontage import hub
from fleet_specs import specs
center=np.array(hub.coords[0])
from math import sin,cos,pi
safe=newroad.buffer(-.07)
sh.prepare(safe)
def unit(a):return np.stack([np.cos(a),np.sin(a)],-1)
def footprint(x,a,ext):
 return x[:,None,:]+unit(a)[:,None,:]*ext[None,:,0:1]+unit(a+np.pi/2)[:,None,:]*ext[None,:,1:]
ext=np.array([[-1.,-1.08],[-1.,1.08],[3.78,1.08],[3.78,-1.08],[1.35,-1.08],[1.35,1.08]])
R=4.42
def leg(b,side,off,turn):
 delta=np.arcsin((turn+side*off)/(turn+R))
 dot=np.sqrt((turn+R)**2-(side*turn+off)**2)
 circle=center+unit(b)*dot+unit(b+pi/2)*(side*turn+off)
 f=b+side*np.linspace(0,delta,42)
 arc=circle-turn*unit(f+side*pi/2)
 spine=center+unit(b)*np.linspace(14.,dot,19)[:,None]+off*unit(b+pi/2)
 path=np.vstack([spine,arc])
 a=np.r_[np.full(len(spine),b),f]+(pi if side==1 else 0)
 return path,a

from shapely.ops import substring
stats=[]
def sweep(tag,pos,a):
 z=footprint(pos,a,ext)
 shapes=sh.convex_hull(sh.multipoints(z))
 hulls=sh.convex_hull(sh.multipoints(np.concatenate([z[:-1],z[1:]],axis=1)))
 assert sh.covers(safe,hulls).all(),tag
 dist=float(min(sh.distance(hulls,newroad.boundary)))
 stats.append([tag,len(hulls),round(dist,3)])
for tag,b,side,off in [('north_in',-1.57,1,0),('north_out',-1.595,-1,1.2),('east_in',.14,1,0),('east_out',.14,-1,.6),('southeast_in',.735,1,-1.2),('southeast_out',.735,-1,-.9)]:
 pos,theta=leg(b,side,off,4.15)
 sweep(tag,pos,theta)
ang=np.linspace(0,2*pi,361)
sweep('loop',center+unit(ang)*R,ang+pi/2)
print(stats)
print(max(w[1] for w in specs.values()),max(w[0] for w in specs.values()))
print([ (i,round(g.distance(doors),2)) for i,(v,g) in enumerate(parts) if v['material']=='步道红砖'and g.distance(doors)>1.1])

out=Path('output/Shell-Streets-a5cb0c6c.zip')
before=[(p["material"],g)for p,g in features('路面')]
after=[(p["material"],g)for p,g in parts]
baseline="a5cb0c6c09def34aa84ade4296ac160497c56b83"
def geo(items):
 return json.dumps(dict(type='FeatureCollection',features=[dict(type='Feature',properties={'material':k},geometry=sh.geometry.mapping(g))for k,g in items]),ensure_ascii=False,separators=(',',':'))
a,b=r[8][1],r[18][1]
tie=a.project(a.intersection(b))
links=json.loads(Path("game/shell/street_links.json").read_bytes())
assert links['retired']==removed
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)as f:
 f.writestr('01-original.geojson',geo(before))
 f.writestr('02-3D-paving.geojson',geo(after))
 f.writestr('03-aprons.geojson',geo([('driveway',veh.intersection(newwalk)),('crossing',zc.intersection(newwalk)),('planter',hub.buffer(1.93,32))]))
 f.writestr('04-reference-lines.geojson',geo([('R%02d'%(j+1),g)for j,(pp,g) in enumerate(r)]))
 f.writestr('05-links.json',json.dumps(dict(source=baseline,removed_centroids=removed,hub=list(center),outer_radius_m=7.38,inner_radius_m=2.27,grade_columns=['plot','origin_east','origin_south','heading_rad','gutter_distance','pad_edge_distance','local_grade_m'],profiles=links['profiles'],access=json.loads((rev/'access.json').read_bytes()),sweeps=stats),indent=1))
 f.writestr('先看这里.md',"""# 贝壳岛街道同步建议
底图 #740 a5cb0c6c09def34aa84ade4296ac160497c56b83。仅限贝壳岛，使用原图平面坐标 east, south，单位米，非经纬度。不覆盖原图或整个世界的路网。请先核对原图，再在生成程序里同步以下变动。若已有更新则单列冲突。
01 是原铺装，02 是 3D 局部最终边界（机动车道用柏油与石砖区分，巷子并入石砖，不能据此改变路网类别）。03 标出路缘过渡范围与中心花坛。04 按原岛内顺序给道路参考线编号，非可直接导入的新导航线。05 给出 3D 放坡和单车包络复核数据。没有改全局高度或水面点。只改水平布局即可，本地标高不能覆盖 6m 高度图。
- 西端 R09 旧起点 (5694.6,15906.1) 到 R19 交点 (5714.75,15910.21) 的约 20.57m 空路，改为小环岛。中心 (5708.55,15909.15)，外半径 7.38m，内缘约 2.27m，低矮花坛半径 1.93m。用 02 路缘重建中心线，连北、东、东南，原 R20 斜穿的步道参考线不要单独铺砖。东端保留尽头回车空间。中心虚线分别在距原起点 29m 内和距终点 13m 内收住。
- 清除断头红砖（05 内四个中心分别对应 R05、R06 北侧余段、R01 与 R07 交会处、R21）。保留 R06、R07 有两个落点的部分。R08 改为教堂 2023、水龙屋 2473 各自接往公共步道。其余门前小径保持用途。R02、03、04 是短参考线，不能按整段红砖路再次铺设。
- 先连车道外边缘，再生人行道，不沿材质缝立路缘。B1…B6 对应 05 中 plot 6…11，停车坪通车道需留下约 3.08 米宽缓坡，连通至路面。原 6 个车位、房子、码头坐标不动。B4、B6 的 3D 驻车点按车身向院里退了约 0.95、0.87 米，避免车尾压步道，沿用之前的摆放处理。坡口按实际车位朝向。
- 环岛包络为 4.78 × 2.16 米的单车慢速几何检查，入口、出口和环形分别测试。非导航模拟，未验证并排、会车、大巴或车辆动力学。05 的 sweeps 依次为位置、检测区段数、最小路缘余量（米）。PDF 用 R、Z、B 索引。此包不含红岩峡谷差分。
""")
print(out,out.stat().st_size)
