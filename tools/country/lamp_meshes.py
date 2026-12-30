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


def bent_arm(f, model, reach, level, dark, bronze):
    # A hollow steel tube returns around the eave. Keep the low wall shoe
    # inside its measured 18 cm pocket. No support below the pedestrian datum.
    # The compact fixing plate fits inside a timber fascia only 12 cm deep.
    f.b(-.018,0,level,.107,.156,.132,dark)
    for side in [-1,1]:
        for z in [-.043,.043]:
            f.rod((.032,.052*side,level+z),(.052,.052*side,level+z),.012,bronze,n=10)
    radius=.108
    f.rod((.022,0,level),(.083,0,level),.067,dark,.052,n=12)
    f.rod((.078,0,level),(.104,0,level),.056,bronze,.048,n=12)
    top=-.331 if model=='bank' else -.293
    rings=[(.091,level,0)]
    for a in np.linspace(0,np.pi/2,9):
        rings.append((reach-radius+radius*np.sin(a),level+radius*(1-np.cos(a)),a))
    rings.append((reach,top,np.pi/2))
    def point(k,t):
        x,y,a=rings[k]
        return (x-.041*np.sin(a)*np.sin(t),.041*np.cos(t),y+.041*np.cos(a)*np.sin(t))
    for k in range(1,len(rings)):
        for j in range(12):
            t,u=np.pi*j/6,np.pi*(j+1)/6
            f.q(point(k-1,t),point(k-1,u),point(k,u),point(k,t),dark)
    f.rod((reach,0,top-.087),(reach,0,top-.039),.056,dark,.076,n=12)
    f.rod((reach,0,top-.049),(reach,0,top),.079,bronze,.12,n=12)


def wall_mount(model, center, arm=None):
    """Keep the original lamp head. Its support is fastened into the wall.
    Wall surface is x=0, with +x facing outside. The pane axis is x=0.5.
    """
    x, height = center
    f = mesh.Frame()
    reach=.5 if not arm else arm[0]
    shell = mesh.groups[f.key]
    if model == 'pendant':
        # Remove wooden upright and beam. Keep the two iron rings.
        head = shell[24:]
    else:
        # Retain only the hood, glazing bars, collars and tapered base.
        head = [tri for tri in shell if min(v[2] for v in tri[:3]) >= height-.37]
    shell.clear()
    for a,b,c,shade in head:
        def shift(v):
            return v[0]-x+reach, v[1], v[2]-height
        f.tri(shift(a),shift(b),shift(c),shade)
    dark = '493937' if model in ('bank','pendant') else '3b4b4a'
    bronze = 'aa8255'
    if arm:
        bent_arm(f,model,*arm,dark,bronze)
        return
    # Rounded wall shoe and two countersunk pins clear of the outer collar.
    f.b(-.023,0,.016,.116,.153,.522,dark)
    for side in (-1,1):
        z = .016+.259*side
        f.rod((-.075,0,z),(.034,0,z),.076,dark,n=14)
        f.rod((.03,0,z),(.051,0,z),.026,bronze,.019,n=8)
    if model == 'pendant':
        # The cap hangs off a short hooked timber supported from below.
        f.b(.04,0,.303,.078,.093,.357,dark)
        f.b(.297,0,.442,.521,.084,.077,'614936')
        f.rod((.042,0,.193),(.274,0,.434),.03,dark,n=8)
        f.rod((.5,0,.327),(.5,0,.43),.029,dark,n=10)
        f.rod((.5,0,.387),(.5,0,.414),.048,bronze,n=10)
    else:
        y = -.395 if model == 'bank' else -.356
        f.rod((.031,0,-.128),(.132,0,y),.039,dark,n=10)
        f.rod((.117,0,y),(.515,0,y),.039,dark,n=10)
        f.rod((.036,0,.134),(.263,0,y+.004),.021,dark,n=8)
        f.rod((.5,0,y-.024),(.5,0,y+.052),.058,dark,.082,n=10)
        f.rod((.5,0,y+.039),(.5,0,y+.084),.091,bronze,.084,n=10)
    assert min(v[2] for t in shell for v in t[:3]) >= -.44
    assert max(v[0] for t in shell for v in t[:3]) < 1.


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
    recipes+=['wall:'+r for r in ('coast','bank','pendant','lamp/星川','lamp/南灯村')]
    # A lamp's row number changes when #740 removes a post earlier in the
    # table. Take both the ID and the measured return from the same survey.
    data=json.loads((ROOT/'game/terrain/places/world_lamps.json').read_bytes())
    rows={str(r[10]):r for r in data['new']+data['old']}
    elbows={('maple','lantern'):'bank',('lantern','lamp'):'lamp/南灯村'}
    arms={}
    for key,base in data['wall'].items():
        if len(base)==4:
            continue
        assert len(base)==6
        row=rows[key]
        model=elbows[row[6],data['kinds'][row[3]]]
        scale=row[5]
        reach=base[5]/scale
        level=round(base[4]-base[1],6)/scale
        assert reach>.4 and level<-.45
        arms[f'wall:{model}:{key}']=(reach,level)
    recipes+=list(arms)
    output=io.BytesIO()
    meta={}
    for name in recipes:
        mesh.groups.clear()
        mesh.collision.clear()
        model=name.removeprefix('wall:').split(':')[0]
        x,y=recipe(model)
        if model!=name:wall_mount(model,(x,y),arms.get(name))
        frame=mesh.groups['extra']
        bulb=mesh.groups['lampglass']+mesh.groups['PorchLight']
        assert len(frame)+len(bulb)==sum(map(len,mesh.groups.values()))
        if frame:
            assert min(min(v[2] for v in t[:3]) for t in frame)<0
            section(output,frame,[0,0,0])
        else:
            assert name=='workshop'
        section(output,bulb,[x,y,0])
        anchor=(x,round(y,5)) if model==name else (arms.get(name,(.5,))[0],0)
        meta[name]=[len(frame),len(bulb),*anchor]
    block=json.dumps(meta,ensure_ascii=False,separators=(',',':')).encode()
    blob=output.getvalue()
    path=ROOT/'game/terrain/places/lamp_meshes.bin'
    temp=path.with_suffix('.tmp')
    temp.write_bytes(struct.pack('<II',len(block),len(blob))+block+zlib.compress(blob,9))
    temp.replace(path)
    print(path,path.stat().st_size,meta)


if __name__=='__main__':
    main()
