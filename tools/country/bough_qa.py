"""Write free-camera views and guide probes for the Godot terrain scene."""
import json
import os
from pathlib import Path

import numpy as np
from bough_mesh import source
from bough_paths import local_paths, Route, junctions, sample

folder=Path(os.environ['CAFE_OUT'])
shots=[]
probes={}
rows=[]
entries=[]
for group in ['住家','店','公共屋子']:
    for h in source('屋子/房子/'+group+'.json'):
        pos=h['位置']
        def point(u,v,z):
            xy=pos['门面正中']+np.array(pos['往右'])*u+np.array(pos['往屋里'])*v
            return np.round([xy[0],pos['一楼地板海拔']+z,xy[1]],4).tolist()
        door=next(d for d in h['里面'][0]['门'] if d['种']=='大门')
        u,v=door['中']
        key=str(h['编号'])
        angle=np.radians(door['朝'])
        inward=np.array(pos['往右'])*np.cos(angle)+np.array(pos['往屋里'])*np.sin(angle)
        yaw=np.arctan2(*inward)
        lamps=[]
        for lamp in h['外观']['门灯']:
            if lamp['亮']:
                lamps.append([*point(u+lamp['偏'],v-.65,lamp['高']),0])
        for level in h['里面']:
            for room in level['房间']:
                for item in room['墙上']+room['家具']:
                    if item['东西']=='果子壁灯':
                        a=np.radians(item['朝'])
                        xy=item['中']+np.array([np.cos(a),np.sin(a)])*.34
                        lamps.append([*point(*xy,level['底']+item['底']+.23),1])
                    elif item['东西']=='果子灯枝':
                        lamps.append([*point(*item['心'],level['底']+1.53),2])
        entries.append([key,point(u,v,0),round(float(yaw),6),h['外观']['墙色'][1],lamps])
        probes['home'+key]=[point(u,v+t,0) for t in [-.62,-.3,-.05,.18,.46]]
        rows.append([key,h['凹处编号'],h['用途'],h['凹处'],h['层数'],len(h['痕迹']),*point(u,v,0)])
        if key in ['1001','1201','1208','1213','1035','1049','1102','1110','1019'] or h['凹处']=='枝背上':
            shots.extend([['porch'+key,*point(u+1.5,-8,3.25),*point(0,0,1.65)],
                          ['inside'+key,*point(u,.27,1.48),*point(0,4,1.1)],
                          ['night'+key,*point(u-.55,-3,1.75),*point(u,0,1.45)]])
data=source('位置.json')
runs=local_paths(data)
for i,p in enumerate(runs,1):
    a=np.array(p['中线'])[:,[1,3,2]]
    probes['route'+str(i)]=a.tolist()
    if len(a)>10:
        shots.append(['trail'+str(i),*(a[1]+[0,1.6,0]),*(a[min(15,len(a)-1)]+[0,1.42,0])])
(folder/'probes.json').write_text(json.dumps(probes))
(folder/'shots.json').write_text(json.dumps(shots))
report=Path('docs/design/godot3d/homes/canopy15')
report.mkdir(exist_ok=True)
(report/'homes.csv').write_bytes(('id,niche,type,siting,levels,details,east,elevation,map_y\n'+'\n'.join(','.join(map(str,row)) for row in sorted(rows))+'\n').encode())
target=Path('game/terrain/elder/entries.json')
if not target.exists() or json.loads(target.read_bytes())!=entries:
    target.write_bytes(json.dumps(entries,separators=(',',':')).encode())
print(len(rows),sum(r[5] for r in rows),len(probes))


# A second pass follows actual flight and landing levels, including the
# intervals between design stations. Preserve both versions for comparison.
routes=[Route(run,np.array(data['中心'][:2]),[]) for run in runs]
junctions(routes)
dense={}
for i,route in enumerate(routes,1):
    stations=np.linspace(0,route.length,int(np.ceil(route.length/.2))+1)
    xy=sample(stations,route.x,route.xy)
    dense['route'+str(i)]=np.column_stack((xy[:,0],route.level(stations),xy[:,1])).tolist()
(folder/'dense').mkdir(exist_ok=True)
(folder/'dense/probes.json').write_text(json.dumps(dense))
