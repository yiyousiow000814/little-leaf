"""Replay actual 12-sided tyre contacts against packed village ground, in metres."""
import csv
from math import hypot
from pathlib import Path
import json
import sys

import numpy as np
from scipy.spatial import cKDTree
import shapely as sh

sys.path.append(str(Path(__file__).resolve().parents[1]/'town'))
sys.path.append(str(Path(__file__).resolve().parents[1]/'shell'))
from check_walks import GAME, block
from vehicle_support import Ground
import topo
from mesh import Frame
import transport


def tyres(file, groups):
    with file.open('rb') as f:
        for _ in range(5):
            block(f,True)
        for key,_ in groups:
            skip=key!='Props'
            pos=block(f,skip)
            block(f,True)
            colors=block(f,skip)
            if skip:continue
            match=np.all(np.round(colors.reshape(-1,4)[:,:3]*255)==list(bytes.fromhex(transport.TIRE)),axis=1)
            return pos.reshape(-1,3)[match].astype(float)
    raise ValueError(file)


def axles(kind,scale):
    if kind=='gtruck':
        return (-2.96,-1.64,2.77),1.107
    if kind in transport.FLEET:
        length,w=transport.FLEET[kind][:2]
        return (-.32*length*scale,.32*length*scale),w*scale-.07
    a,b=transport.AXLES[kind]
    return ((-a,-a+1.39,a) if kind=='lorry' else (-a,a)),b


def nearby_meshes(folder,info):
    """Coarse screen for fence leaves and projections outside surveyed footprints."""
    pieces = {}
    for stem in ('village','homes'):
        with (folder/(stem+'.bin')).open('rb') as f:
            for _ in range(5 if stem=='village' else 1):block(f,True)
            for key,_ in info[stem]:
                label=key.split('#')[0]
                skip=label not in ('Fences','Stone','Timber','Bridge','Walls','Stairs','Steps')
                pos=block(f,skip)
                block(f,True)
                block(f,True)
                if not skip:pieces.setdefault(stem[:1]+label,[]).append(pos.reshape(-1,3))
    for label,batches in pieces.items():
        points=np.concatenate(batches)
        yield label,points,cKDTree(points[:,[0,2]])


def audit(source,folder):
    file=folder/'village.json'
    survey=source/'地图'
    info=json.loads(file.read_bytes())
    dem=Ground(file)
    topo.bounds=dem.bounds
    verts=tyres(file.with_suffix('.bin'),info['village'])
    index=cKDTree(verts[:,[0,2]])
    meshes=list(nearby_meshes(folder,info))
    objects=json.loads((survey/'小物件.geojson').read_bytes())['features']
    buildings=json.loads((survey/'房子.geojson').read_bytes())['features']
    walls=sh.union_all([sh.geometry.shape(a['geometry']).buffer(0) for a in buildings
                        if a['properties']['kind']!='footbridge'])
    doors=sh.union_all([sh.Point(a['properties']['door']).buffer(.75) for a in buildings if a['properties'].get('door')])
    for feature in objects:
        p=feature['properties']
        k=p['kind']
        if not transport.vehicle(k):continue
        x,y=feature['geometry']['coordinates']
        for named,old_x,old_y,new_x,new_y in info['parking_grade'].get('adjustments',[]):
            if (k,x,y)==(named,old_x,old_y):
                x,y=new_x,new_y
                break
        frame=Frame(x,y,0,p['angle'])
        scale=p.get('scale',1.)
        xs,b=axles(k,scale)
        contacts=[]
        for u in xs:
            for side in (-1,1):
                # The lower edge spans -19 to +11.6 cm across a tyre.
                # Interpolate at the middle of its suspension mount.
                cx,cy,_=frame.at(u,side*b)
                pts=[frame.at(u,side*(b+dist))[:2] for dist in (-.19,.116)]
                ends=index.query_ball_point(pts,.002)
                if not all(ends):raise AssertionError((source,k,x,y,u,side,ends))
                height=np.interp(0,[-.19,.116],[verts[e,1].min() for e in ends])
                contacts.append((cx,cy,height))
        xyz=np.array(contacts)
        land=dem.heights(xyz[:,:2],xyz[:,2])
        err=max(abs(land-xyz[:,2]))
        pitch,roll,_=np.linalg.lstsq(np.column_stack([xyz[:,:2]-[x,y],np.ones(len(land))]),xyz[:,2],rcond=None)[0]
        if k in transport.FLEET:
            length,w=transport.FLEET[k][:2]
            a,w=length/2*scale,w*scale
        else:
            a,w={'gtruck':(4.05,1.25),'plow':(3.43,1.24),'van':(3.56,b+.048),
                 'lorry':(5.13,b+.048),'forklift':(1.23,.61)}[k]
        body=sh.Polygon([frame.at(u*a,v*w)[:2] for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        near=[]
        for label,points,tree in meshes:
            pts=points[tree.query_ball_point([x,y],a+1)]
            dx,dy=pts[:,0]-x,pts[:,2]-y
            u,v=dx*frame.c+dy*frame.s,dy*frame.c-dx*frame.s
            z=pts[:,1]-xyz[0,2]
            if ((abs(u)<a-.06)&(abs(v)<w-.04)&(z>.17)&(z<1.84)).any():
                near.append(label)
        yield [source.name,k,x,y,len(land),round(100*hypot(pitch,roll),4),round(1000*err,4),
               round(body.intersection(walls).area,4),round(body.intersection(doors).area,4),','.join(near)]


if __name__=='__main__':
    root=Path(sys.argv[1])
    path=Path(sys.argv[2])
    registry=json.loads(Path(__file__).with_name('regions.json').read_bytes())
    names='麦丘村 落羽村 桥头村 东岔口 湖尾村 渡口村 南麦村'.split()
    with path.open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(['村','车型','X','Y','轮胎数','倾斜百分比','最大间隙毫米','建筑重叠平方米','门口重叠平方米','待核对的邻近网格'])
        for i,slug,*_ in registry.values():
            name=names[i-1]
            if len(sys.argv)>3 and name not in sys.argv[3:]:continue
            folder=GAME/'wheat'
            if i>1:folder/=slug
            entries=list(audit(root/name,folder))
            writer.writerows(entries)
            print(name,len(entries),sum(r[4] for r in entries),
                  max(r[5] for r in entries),max(r[6] for r in entries),flush=True)
