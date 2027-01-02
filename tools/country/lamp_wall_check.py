"""Verify #740 wall-mounted lamps against the original facade glazing and doors.
Run from the repository root after the lamp survey and meshes are installed.
"""
from pathlib import Path
import csv
import json
import struct
import zlib

import numpy as np
from scipy.spatial import cKDTree
from shapely import MultiPoint
from collections import defaultdict

ROOT = Path('game/terrain/places')
ARCHIVE = Path('docs/design/godot3d/homes/round27/mesh')
WINDOWS = {'Pane5','Windows','Glass','StarDoor','StarDoorGlass','StarPane',
           'ArcadeGlass','StationPane','RicePaper'}


def sources(walls, rows):
    groups=defaultdict(list)
    for i,(x,y,z,a,*_) in walls.items():
        slug=rows[i][6]
        for key in ['sail','viaduct'] if slug in ('sail','viaduct') else [slug]:
            groups[key].append((i,[x,z]))
    windows=defaultdict(list)
    doors=defaultdict(list)
    for slug,group in groups.items():
        tree=cKDTree([pos for _,pos in group])
        folder=Path('game/town')/slug
        data=json.loads((folder/'houses.json').read_bytes())
        for pk,anchor in data['anchors'].items():
            if not anchor[7]:continue
            for idx in tree.query_ball_point(anchor[7],6.):
                doors[group[idx][0]].append([int(pk),*anchor[7],anchor[1]])
        for j,stream in enumerate(data['streams']):
            with (folder/f'houses{j:02}.bin').open('rb') as f:
                for key,_ in stream:
                    for part in range(4):
                        n,m=struct.unpack('<II',f.read(8))
                        if part or key not in WINDOWS:
                            f.seek(m,1)
                            continue
                        v=np.frombuffer(zlib.decompress(f.read(m)),dtype='<f4').reshape(-1,3,3)
                        middle=v.mean(1)[:,[0,2]]
                        # Include long windows whose centroid is outside the bracket area.
                        span=np.linalg.norm(v[:,:,[0,2]]-middle[:,None],axis=2).max(1)
                        r,idx=tree.query(middle,distance_upper_bound=2.+span.max(initial=0.))
                        for t in np.unique(idx[r<2.+span]):
                            windows[group[t][0]].append(v[idx==t].copy())
    return windows,doors


def heads():
    bank={}
    with (ROOT/'lamp_meshes.bin').open('rb') as f:
        n,m=struct.unpack('<II',f.read(8))
        meta=json.loads(f.read(n))
        raw=zlib.decompress(f.read())
    offset=0
    for name,(post,pane,x,y) in meta.items():
        frame=np.frombuffer(raw,'<f4',post*9,offset).reshape(-1,3,3)
        offset+=post*120
        shade=np.frombuffer(raw,'<f4',pane*9,offset).reshape(-1,3,3)
        offset+=pane*120
        if name.startswith('wall:'):
            bank[name]=np.concatenate([frame,shade+[x,y,0]])
    assert offset==m
    return bank


def local(mount,v):
    x,y,z,a=mount[:4]
    c,s=np.cos(a),np.sin(a)
    return (np.asarray(v)-[x,y,z])@np.array([[c,0,-s],[0,1,0],[s,0,c]])


def model(r,base):
    key={'coast':'coast','maple':'bank','crane':'bank','canopy':'pendant',
         'antler':'pendant','leaf':'pendant','lantern':'lamp/南灯村',
         'star':'lamp/星川','viaduct':'lamp/星川','sail':'lamp/星川'}[r[6]]
    return 'wall:'+key+(':'+str(r[10]) if len(base)==6 else '')


def check():
    data=json.loads((ROOT/'world_lamps.json').read_bytes())
    walls=data['wall']
    rows={str(r[10]):r for r in data['new']+data['old']}
    with (ARCHIVE/'survey.csv').open(encoding='utf-8-sig') as f:
        survey={row['id'] for row in csv.DictReader(f)}
    assert set(walls)==survey, set(walls)^survey
    windows,doors=sources(walls,rows)
    bank=heads()
    metrics=[]
    for i,base in walls.items():
        r=rows[i]
        key=model(r,base)
        vs=bank[key]*r[5]
        clearance=vs[:,:,1].min()+base[1]-r[1]
        outline=MultiPoint(vs[:,:,[2,1]].reshape(-1,2)).convex_hull
        v=local(base,np.concatenate(windows[i]) if windows[i] else np.empty((0,3,3)))
        # Include glazing behind extended soffit arms, not just the bracket seat.
        behind=1.7 if len(base)==6 else .48
        front=v[(v[:,:,0].min(1)<.48)&(v[:,:,0].max(1)>-behind)]
        panes=[MultiPoint(t[:,[2,1]]).convex_hull for t in front]
        gap=min((outline.distance(p) for p in panes),default=None)
        door_top=None
        for uid,x,z,h in doors[i]:
            depth,dy,side=local(base,[x,h,z])
            if abs(depth)<.5 and abs(side)<1.:
                door_top=min(door_top or 1e4,base[1]-h+vs[:,:,1].min())
        metrics.append([i,r[6],key,*base[:3],round(clearance,4),len(panes),
                        round(gap,4) if gap!=None else '',round(door_top,4) if door_top!=None else ''])
        if clearance<2.4 or gap==0 or (door_top and door_top<2.4):print('review',metrics[-1])
    return metrics


if __name__=='__main__':
    results=check()
    ARCHIVE.mkdir(parents=True,exist_ok=True)
    with (ARCHIVE/'walls.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow('编号 区 模型 墙面X 灯心海拔 墙面Y 灯底净高 核对窗片三角数 窗面投影最小间距 门口基准到灯底'.split())
        out.writerows(results)
    assert len(results)==27
    assert all(r[6]>=2.40 and r[8]!=0 and (not r[9] or r[9]>=2.40) for r in results)
