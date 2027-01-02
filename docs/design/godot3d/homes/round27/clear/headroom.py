from pathlib import Path
import sys, json, csv
import numpy as np

sys.path.insert(0,'tools/country')
sys.path.insert(0,'docs/design/godot3d/homes/round26/clear')
import height
import lamp_wall_check as lamps

def verify(folder):
    data=json.loads((lamps.ROOT/'world_lamps.json').read_bytes())
    anchors=data['wall']
    props={str(i[-1]):i for i in data['old']+data['new']}
    samples=[]
    bank=lamps.heads()
    for i,mount in anchors.items():
        x,y,z,angle,*extra=mount
        scale=props[i][5]
        prof=.5*scale if not extra else extra[1]
        bottom=y+scale*bank[lamps.model(props[i],mount)][:,:,1].min()
        # Include the walking area below the bracket, not just the survey point.
        offsets=[(off,u) for off in np.linspace(.0,prof,9) for u in (-.055,0.,.055)]
        offsets.extend((prof+a*scale,b*scale) for a in (-.22,0,.22) for b in (-.22,0,.22))
        for off,u in offsets:
            samples.append([i,x+off*np.cos(angle)-u*np.sin(angle),z+off*np.sin(angle)+u*np.cos(angle),bottom])
    pts=np.array([r[1:3]for r in samples])
    soil=height.base(folder,*pts.T)
    slabs=height.sample(folder,pts)
    res={}
    for j,(i,x,z,b) in enumerate(samples):
        v,source=max(slabs.get(j,[(soil[j],'terrain')]))
        res.setdefault(i,[]).append((b-v,b,v,source,x,z))
    with (folder/'headroom.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('编号 区 固定座X 固定座Y 灯心海拔 朝外弧度 最低点海拔 下方实测面海拔 最低净高 采样单元 采样X 采样Y'.split())
        for i,ts in sorted(res.items(),key=lambda p:int(p[0])):
            x,y,z,angle=anchors[i][:4]
            val,b,v,source,u,t=min(ts)
            w.writerow([i,props[i][6],x,z,y,angle,round(b,4),round(v,4),round(val,4),source,round(u,4),round(t,4)])
    assert len(res)==27
    worst=min(min(ts)[0]for ts in res.values())
    print('mounts',len(res),'samples',len(samples),'min',round(worst,4))
    assert worst>=2.4
if __name__=='__main__':
    verify(Path(sys.argv[1]))
