"""Use the on-map lamp generators to make one small instancing library.
Run from the project root: python tools/country/lamp_meshes.py.
Coordinates in the generator are E,N,height. Export Godot X,Y,Z.
"""
from pathlib import Path
import io
import json
import random
import struct
import sys
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools'/sub) for sub in ('town','wheat','shell')]
import mesh
import reg_transit
import reg_banks
import town_traffic
import coast_transit
import oasis_transit
import things
import docks


class Midpoint(random.Random):
    """One representative of each existing regional fabrication pattern."""
    def uniform(self, a, b):
        return (a + b) / 2


def village(f):
    # The header of wheat/bake.py runs its complete map export upon import.
    # Use its lamp recipe here without rebuilding seven villages.
    f.rod((0,0,-.19),(0,0,3.24),.086,'425956',.057,8,True)
    f.rod((0,0,-.08),(0,0,.36),.174,'475356',.121)
    f.sub(0,0,key='lampglass').rod((0,0,3.22),(0,0,3.659),.164,'ffd682',.224)
    f.rod((0,0,3.657),(0,0,3.89),.327,'40514a',.061)
    for i in range(4):
        q=f.sub(0,0,0,np.pi*i/2)
        q.rod((.16,0,3.2),(.226,0,3.68),.022,'374844')


def island(f,z,r):
    # shell/island.py also runs its export upon import.
    f.rod((0,0,-.13),(0,0,z-.13),.099,'38685c',.065,7,True)
    f.sub(0,0,key='lampglass').rod((0,0,z-r),(0,0,z+r),r,'ffdf87',r*.87,8)
    f.rod((0,0,z+r),(0,0,z+1.74*r),r*1.32,'59342c',.045,8)
    f.rod((0,0,z-1.3*r),(0,0,z-r),r*.87,'8b5137',r*1.05,8)
    for a in np.arange(4)*np.pi/2:
        x,y = np.cos(a)*r,np.sin(a)*r
        f.rod((x,y,z-r),(x,y,z+r),.015,'59342c',n=4)


def recipe(name):
    f=mesh.Frame()
    rng=Midpoint(12)
    stats=dict(lamps=[])
    if name=='workshop':
        # outland.py already contains the pole and the opaque globe.
        f.sub(0,0,key='lampglass').ball(0,0,3,.24,'ffebb5',n=12)
        return 0,3.
    if name=='village':
        village(f)
        return 0,3.4395
    if name=='island':
        island(f,3.01,.235)
        return 0,3.01
    if name=='eave':
        island(f,2.104,.177)
        return 0,2.104
    if name=='leaf':
        return 0,town_traffic.light(f,rng)[2]
    if name=='oasis':
        return 0,oasis_transit.lamp(f,rng,False)[2]
    if name=='coast':
        coast_transit.lantern(f,rng,stats)
    elif name=='bank':
        if not reg_banks.fixture('枫林城',dict(kind='lantern'),f):raise ValueError(name)
        return 0,1.995
    elif name=='dock':
        docks.lantern(f)
        return .529,1.676
    elif name=='pendant':
        if not things.domestic(f,'lantern',rng):raise ValueError(name)
        # The orange paper is the only oval between the iron caps.
        skin=mesh.groups[f.key]
        mesh.groups['lampglass']=skin[24:24+4*9]
        del skin[24:24+4*9]
        return .177,1.807
    else:
        k,region=name.split('/')
        reg_transit.lantern(f,k,region,None,rng,stats)
        if k=='glowlamp':
            return 0,stats['lamps'][0][2]-.025
    return 0,stats['lamps'][0][2]


def section(stream,faces,center):
    a=np.array(faces,dtype='<f4')
    xyz=a[:,:3,[0,2,1]]-center
    norm=np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0])
    size=np.linalg.norm(norm,axis=1)
    assert np.all(size>1e-7)
    rgba=np.column_stack((a[:,3,:]/255.,np.ones(len(a))))
    for data in (xyz,np.repeat(norm/size[:,None],3,axis=0),np.repeat(rgba,3,axis=0)):
        stream.write(np.asarray(data,dtype='<f4').tobytes())


def main():
    recipes=['workshop','village','island','eave','leaf','oasis','coast','bank','dock','pendant',
             'gaslamp/旧城区','gaslamp/雪山村庄','glowlamp/云端城市']
    recipes+=['lamp/'+r for r in '星川 热带岛屿 红岩村 雪山村庄 茶坡 南灯村 椰影岛 樱花小镇 枫林城 白鹤城 旧城区 森林小镇'.split()]
    output=io.BytesIO()
    meta={}
    for name in recipes:
        mesh.groups.clear()
        mesh.collision.clear()
        x,y=recipe(name)
        frame=mesh.groups['extra']
        bulb=mesh.groups['lampglass']+mesh.groups['PorchLight']
        assert len(frame)+len(bulb)==sum(map(len,mesh.groups.values()))
        if frame:
            assert min(min(v[2] for v in t[:3]) for t in frame)<0
            section(output,frame,[0,0,0])
        else:
            assert name=='workshop'
        section(output,bulb,[x,y,0])
        meta[name]=[len(frame),len(bulb),x,round(y,5)]
    block=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
    blob=output.getvalue()
    path=ROOT/'game/terrain/places/lamp_meshes.bin'
    temp=path.with_suffix('.tmp')
    temp.write_bytes(struct.pack('<II',len(block),len(blob))+block+zlib.compress(blob,9))
    temp.replace(path)
    print(path,path.stat().st_size,meta)


if __name__=='__main__':
    main()
