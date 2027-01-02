# site.py HID：总平面要拍多大一块、标什么（平台、车位、大门、高度），写进 site<HID>.json
import json,sys,numpy as np
from shapely.geometry import Polygon,Point
H=int(sys.argv[1]);d=json.load(open('/mnt/project-files/story/整平的地/数据/麦丘村/整平.json'));h=[q for q in json.load(open('/tmp/mq/麦丘村.json')) if q['编号']==H][0];q=h['位置'];o,r,i=map(np.array,(q['门面正中'],q['往右'],q['往屋里']))
L=lambda p:[float((np.array(p)-o)@r),float((np.array(p)-o)@i)]
pl=[p for p in d['平台'] if p['家']==H];cw=[p for p in d['车位'] if p['家']==H];P=[Polygon([L(a) for a in p['外圈']]).buffer(0) for p in pl+cw];U=P[0]
for p in P[1:]:U=U.union(p)
hs=Polygon([(-h['宽']/2,-3.2),(h['宽']/2,-3.2),(h['宽']/2,h['深']),(-h['宽']/2,h['深'])]);x0,y0,x1,y1=U.union(hs).bounds;x0-=1.2;x1+=1.2;y0-=2.2;y1+=1.2
G=[dict(种=('车门' if g['种类'].startswith('cgate') else '小门'),柱=[L(a) for a in g['柱子']],地=g['地高'],柱高=g['柱高']) for g in d['大门'] if x0+.3<L(np.mean(g['柱子'],0))[0]<x1-.3 and y0+.3<L(np.mean(g['柱子'],0))[1]<y1-.3]
T=[dict(名=p.get('名','车位'),中=list(P[k].representative_point().coords[0]),高=p['高']+float(np.dot(np.array(p['中心'])*0,[0,0]))) for k,p in enumerate(pl+cw)]
json.dump(dict(at=[(x0+x1)/2,-(y0+y1)/2],w=x1-x0,h=y1-y0,ppm=min(110,3600/max(x1-x0,y1-y0)),门=G,地=T,圈=[list(p.exterior.coords) for p in P if p.geom_type=='Polygon'],角=[x0,y0,x1,y1]),open(f'/tmp/w/site{H}.json','w'),ensure_ascii=False);print(H,round(x1-x0,1),round(y1-y0,1),len(G),T)
