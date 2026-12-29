"""Probe all 28 ground floors and the 25 rope bridges in the packed forest scene."""
from pathlib import Path
import sys
import numpy as np
import shapely as sh

from audit import verify
from check_walks import Surface,GAME,block,data
from export_grades import read_grid
from four_homes import specs
import topo


def check(source):
    folder=GAME/'town'/'sylvan'
    earth=data(folder/'earth.json')
    homes=verify(folder,'houses')
    anchor=homes['anchors']
    assert homes['count']==len(anchor)==30
    assert set(map(int,anchor))=={owner for stream in homes['streams'] for _,owner in stream if owner}
    assert {key for s in homes['streams']for key,owner in s if owner==127}=={'Timber','Stone'}
    assert not earth.get('ground_only')
    topo.bounds=(*earth['origin'],*np.add(earth['origin'],earth['size']))
    topo._bed=read_grid(folder,earth)
    heights={i:z for i,z,*_ in data(source/'地图/房子高度.json')['房子']}
    bridges=[p for p in data(source/'地图/线状物.geojson')['features'] if p['properties']['kind']=='rope']
    ends=[q for line in bridges for q in (line['geometry']['coordinates'][0],line['geometry']['coordinates'][-1])]
    assert len(bridges)==homes['ropes']==25
    records=specs(source)
    assert len(records)==homes['designs']==28
    surface=Surface(folder,earth,anchor,False)
    risers=[]
    rooms=[]
    gaps=[]
    clear=[]
    samples=0
    for key,row in records.items():
        pos=row['位置']
        def world(u,v):
            return np.array(pos['门面正中'])+np.array(pos['往右'])*u+np.array(pos['往屋里'])*v
        z=heights[int(key)]
        assert z==anchor[key][1]
        for arm in row['外观'].get('桥头',[]):
            delta=np.linalg.norm(np.array(ends)-world(*arm['点']),axis=1)
            assert delta.min()<.1
            ends.pop(int(delta.argmin()))
        base=row['里面'][0]
        shape=sh.Polygon([world(*p) for p in base['里面的边']]).buffer(0)
        a,b,c,d=shape.bounds
        u,v=np.mgrid[a:c:.1,b:d:.1]
        mask=sh.contains_xy(shape,u,v)
        clear.append((float(z-topo.ground(u[mask],v[mask]).max()),key))
        samples+=int(mask.sum())
        rooms.append(shape)
        door=next(d for d in base['门'] if d['种']=='大门')
        x,y=door['中']
        gaps.append((float(z-topo.ground(*world(x,y))),key))
        for side in (-.29,0,.29):
            pts=np.array([world(x+side,y-t) for t in np.arange(.1,1.6,.1)])
            support=surface.heights(pts)[0]
            risers.append((float(np.max(np.abs(np.diff(np.r_[z,support])))),key))

    assert len(ends)==4
    for key in ('127','150'):
        assert sum(np.linalg.norm(np.array(ends)-np.array(anchor[key][:3:2]),axis=1)<10)==2
    rooms=sh.union_all(rooms)
    grass=0
    for i,stream in enumerate(data(folder/'leaves.json')['streams']):
        with (folder/f'leaves{i:02}.bin').open('rb') as fp:
            for name,_ in stream:
                v=block(fp,name!='GrassSeed')
                if v is not None:
                    u,h,w=v.reshape(-1,3).T
                    grass+=int(sh.contains_xy(rooms,u,w).sum())
                for _ in range(3):block(fp,True)
    print('floor samples',samples,'tightest clearance',min(clear),'grass vertices',grass)
    print('sill gaps',min(gaps),max(gaps),'bridges',len(bridges))
    print('highest step',max(risers))
    assert min(clear)[0]>0 and not grass and max(risers)[0]<=.24


if __name__=='__main__':check(Path(sys.argv[1]))
