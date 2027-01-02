"""Measure #740 onsen review coordinates against the baked road triangles."""
from collections import Counter
import csv
import json
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
import shapely as sh

from export_grades import ROOT, read_grid


def surface(folder, streets):
    parts=[]
    materials=[]
    for i,stream in enumerate(streets['streams']):
        with (folder/f'streets{i:02}.bin').open('rb') as fp:
            for key,_ in stream:
                for k in range(4):
                    _,size=struct.unpack('<II',fp.read(8))
                    buf=fp.read(size)
                    if k or key not in ('Paving','TideStone','Sidewalk','Path','Asphalt'):
                        continue
                    xyz=np.frombuffer(zlib.decompress(buf),'<f4').reshape(-1,3,3)
                    parts.append(xyz[:,:,[0,2,1]])
                    materials.extend([key]*len(xyz))
    tri=np.concatenate(parts).astype(float)
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    top=abs(normal[:,2])>.0001
    tri=tri[top]
    materials=np.array(materials)[top]
    normal=normal[top]
    gradient=-normal[:,:2]/normal[:,2,None]
    tree=sh.STRtree(sh.polygons(tri[:,:,:2]))

    def read(xy,tags=None):
        index=tree.query(sh.Point(xy),predicate='intersects')
        if not len(index):return None
        z=tri[index,0,2]+((xy-tri[index,0,:2])*gradient[index]).sum(axis=1)
        if tags is not None:tags.add(materials[index[z.argmax()]])
        return z.max()
    return read


def check(source,out):
    folder=ROOT/'game/town/onsen'
    streets=json.loads((folder/'streets.json').read_bytes())
    earth=json.loads((folder/'earth.json').read_bytes())
    road=surface(folder,streets)
    heights=read_grid(folder,earth)
    guards=sh.union_all([sh.LineString(g) for g in streets['guard_runs']])
    axes=[sh.geometry.shape(a['geometry']) for a in
          json.loads((source/'地图/道路.geojson').read_bytes())['features']]
    floors={k:z for k,z,*_ in json.loads((source/'地图/房子高度.json').read_bytes())['房子']}
    doors=[(p['id'],np.array(p['door']),sh.geometry.shape(a['geometry']).centroid) for a in
           json.loads((source/'地图/房子.geojson').read_bytes())['features']
           if (p:=a['properties']).get('door')]
    with (source.parent/'共用/好走的地面_每一处.csv').open(encoding='utf-8-sig') as f:
        points=[p for p in csv.DictReader(f) if p['地方']=='雾泉乡']
    result=[]
    for p in points:
        question=p['问题']
        xy=np.array([float(p[k]) for k in ('x','y')])
        point=sh.Point(xy)
        axis=min(axes,key=point.distance)
        t=axis.project(point)
        tangent=np.subtract(axis.interpolate(min(axis.length,t+1.)).coords[0],
                            axis.interpolate(max(0.,t-1.)).coords[0])
        tangent/=np.linalg.norm(tangent)
        normal=tangent[::-1]*[-1,1]

        tags=set()
        def diff(direction):
            a=road(xy+.29*direction,tags)
            b=road(xy-.29*direction,tags)
            return None if a is None or b is None else abs(a-b)

        along=diff(tangent)
        cross=diff(normal)
        def slope(x):
            return '' if x is None else round(x/.58,4)
        gap=point.distance(guards)
        delta=pad=''
        if '门' in question:
            key,door,centre=min(doors,key=lambda d:np.linalg.norm(d[1]-xy))
            i,j=door-np.array(earth['origin'])
            x,y=int(i),int(j)
            z=np.array([1-j+y,j-y])@heights[y:y+2,x:x+2]@[1-i+x,i-x]
            delta=round(floors[key]-z,3)
            direction=door-centre.coords[0]
            direction/=np.linalg.norm(direction)
            delta_road=[floors[key]-z for d in np.linspace(0,1.2,13)
                        if (z:=road(door+direction*d)) is not None]
            if delta_road:pad=round(max(delta_road,key=abs),3)
            state='门口高差待复核' if not .02<=delta<=.15 else '门口中心高差合适'
            if delta_road:state='门前与铺面叠合，建筑阶段核实'
        elif '掉下去' in question:
            state='2米内有护栏' if gap<=2 else '需看现场边界'
            if '水边' in question:assert gap<=2
        elif question=='广场斜':
            state='非街道检测范围'
        elif along is None or cross is None:
            state='跨铺面边缘或非路面'
        elif 'Sidewalk' in tags and len(tags)>1:
            state='跨路缘石，需看步道方向'
        elif question=='断差':
            state='断差需复核' if max(along,cross)>.24 else '采样无大断差'
        elif '横斜' in question:
            state='横坡需复核' if cross/.58>.025 else '采样横坡合适'
        else:
            state='需复核坡道或踏步' if along/.58>.2 else '采样纵坡不超过20%'
        result.append([p[k] for k in ('先后','街名','x','y','问题','量到的数字')]+[
            slope(along),slope(cross),round(gap,2),delta,pad,"+".join(sorted(tags)),state])
    assert len(result)==226 and len(streets['climbs'])==6
    assert all(.15<=h<=.17 for *_,h in streets['climbs'])
    out.mkdir(exist_ok=True,parents=True)
    with (out/'review.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['先后','街名','x','y','问题','740原值','新纵坡比','新横坡比','距护栏m','门槛高于地面m','门外1.2米内门槛相对铺面最大高差m','测到的材质','复核'])
        w.writerows(result)
    print(Counter(a[-1] for a in result))
    print('climbs',sum(a[-2] for a in streets['climbs']),streets['flights'],
          'guards',len(streets['guard_runs']),'wall',streets['wall_metres'])


if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]))
