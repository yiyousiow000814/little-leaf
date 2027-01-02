"""Build #740's surveyed Wind Ferry garage pair in door-relative coordinates."""
import json
import math
import random
import struct
import numpy as np

from mesh import Frame
from town_traffic import car,CARS


def hoist(f,data):
    plate=data['车格']
    depth=sum(plate['离门面'])/2
    tiers=[plate['一楼左右格高'],*plate['地上每层高'],*plate['地下每层高']]
    assert len(tiers)*2==data['总车位']
    for u in [*plate['左右x'],0]:
        for z in tiers if u else [0]:
            f.b(u,-depth,z-.076,*plate['车板'],.136,'758080')
            for edge in (-1,1):
                f.b(u+edge*1.18,-depth,z+.012,.084,5.56,.055,'cca859')
                f.b(u+edge*.77,-depth-2.35,z+.047,.44,.123,.11,'484951')
        for v in (-.29,-6.13):
            for e in (-1,1):
                f.b(u+e*1.283,v,6.87,.07,.12,32.47,'716965')
    st=data['维修楼梯']
    width=st['每跑宽']
    span=st['级数']*st['踏面']
    for i in range(st['跑数']):
        side=(-1)**i
        u=side*span/2
        v=-sum(st['间']['离门面'])/2-side*.46
        z=i*st['每跑升']
        f.b(side*2.96,-7.275,z-.067,1.69,1.84,.134,'9b8c7f')
        for j in range(st['级数']):
            x=u-side*(j+.5)*st['踏面']
            t=z+st['每跑升']*(j+1)/st['级数']
            f.b(x,v,t-.09,st['踏面'],width,.18,'c7baa1')
            if j%4==0:f.b(x,v+side*.435,t+.47,.042,.046,.96,'8b7367')
        f.rod((u,v+side*.435,z+1.04),(-u,v+side*.435,z+1.04+st['每跑升']),.046,'9b7661')
    f.b(2.96,-7.275,st['到']-.067,1.69,1.84,.134,'9b8c7f')
    f.b(-1.6,-7.275,st['到']-.067,4.72,1.84,.134,'9b8c7f')
    f.rod((-2.25,-7.3,21.39),(-1,-7.3,21.39),.35,'45676c')
    for x in (-1.18,1.18):
        f.rod((x,-depth,0),(x,-depth,23),.032,'62575c')


def fleet(f,data):
    rng=random.Random(data['编号'])
    stalls=[q for q in data['车位'] if '帆布' not in (q.get('特别') or '')]
    for q in rng.sample(stalls,round(len(stalls)*.6)):
        x,v=sum(q['x'])/2,sum(q['离门面'])/2
        z=(q['层']-1)*data['外形']['楼上地面高']
        loc=f.sub(x,-v,z+.008,rng.choice([0,math.pi]),'Traffic')
        car(loc,rng.choice(list(CARS)),1.,lambda x,y:loc.h,rng,True)


def garages(d,stream,anchors,materials,slot):
    if not d.exists():return
    palette=json.loads((d/'颜色.json').read_bytes())
    for p in sorted(d.glob('17*_*.json')):
        info=json.loads(p.read_bytes())
        key=info['编号']
        face=info['位置']
        x,y=face['门面正中']
        u,v=face['往右']
        w,dz=face['往屋里']
        altitude=face['一楼地板海拔']
        a=math.atan2(v,u)
        base=np.array([x,altitude,y])
        axes=np.array([[u,0,v],[0,1,0],[-w,0,-dz]])
        anchors[str(key)]=[x,altitude,y,0,0,a,'pdeck',None]
        b=(d/(str(key)+'.glb')).read_bytes()
        n=struct.unpack_from('<I',b,12)[0]
        model=json.loads(b[20:20+n])
        for part in model['meshes'][0]['primitives']:
            accessor=model['accessors'][part['attributes']['POSITION']]
            assert accessor['componentType']==5126 and 'indices' not in part
            offset=n+28+model['bufferViews'][accessor['bufferView']].get('byteOffset',0)+accessor.get('byteOffset',0)
            pts=np.frombuffer(b,dtype='<f4',count=accessor['count']*3,offset=offset).reshape(-1,3,3)
            name=model['materials'][part['material']]['name']
            rgb=list(bytes.fromhex(palette[name][1:]))
            material=slot(name,materials) if name in materials else 'Joinery'
            stream.send(material,pts@axes+base,np.broadcast_to(rgb,(len(pts),3)),owner=key)
        f=Frame(x,y,altitude,a,'Joinery')
        if key==17277:fleet(f,info)
        else:hoist(f,info)
        stream.drain(key)
