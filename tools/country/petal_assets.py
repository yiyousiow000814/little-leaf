"""Bake the three street fixtures from the approved #740 files. No shape processing."""
import hashlib
import io
import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'game/terrain/petals'
QA = ROOT/'docs/design/godot3d/homes/night/lamps'
# Keep v3 for unchanged slots. The v4 release updates Leaf and Star vertex channels.
B19 = '149b8e3c1218b301ae9795184b8171dbd70fb36c'
B19_V4 = '766736e70db7c2077911d4cbc72975b2bcd5ce18'
SOURCE = 'docs/design/world/codex/共用/路灯/款式/'
STYLES = ['小叶镇_大街_高', '小叶镇_大街_低', '星川_步行街_高', '星川_步行街_低', '灯河港_街上_高', '灯河港_街上_低']


def original(path):
    if len(sys.argv)>1:
        return (Path(sys.argv[1])/path).read_bytes()
    ref = B19_V4
    return subprocess.check_output(['git','-c','gc.auto=0','show',f'{ref}:{SOURCE}{path}'],cwd=ROOT)


def load(b,metadata=None):
    assert struct.unpack_from('<4sII',b)==(b'glTF',2,len(b))
    n,t=struct.unpack_from('<I4s',b,12)
    assert t==b'JSON'
    src=json.loads(b[20:20+n])
    m,t=struct.unpack_from('<I4s',b,20+n)
    assert t==b'BIN\0' and m+28+n==len(b)
    buf=b[28+n:]
    assert len(src['meshes'])==1
    [node]=[r for r in src['nodes'] if 'mesh' in r]
    lift=node.get('extras',{}).get('lift',[])
    assert node['mesh']==0 and not (node.keys()-{'name','mesh','extras'}) and len(lift) in (0,4)
    if metadata is not None:
        assert metadata.setdefault('lift',lift)==lift
    lights=[r['extras'] for r in src['nodes'] if r['name'].startswith('light_')]
    assert all(set(light)=={'p','c','e','r'} for light in lights)

    def read(i,n,dtype='<f4'):
        a=src['accessors'][i]
        v=src['bufferViews'][a['bufferView']]
        assert v['buffer']==0 and v.get('byteStride',4*n)==4*n
        assert a['type']==('SCALAR' if n==1 else f'VEC{n}')
        assert a['componentType']==(5126 if dtype=='<f4' else 5125)
        offset=v.get('byteOffset',0)+a.get('byteOffset',0)
        result=np.frombuffer(buf,dtype=dtype,offset=offset,count=a['count']*n).reshape(-1,n)
        assert np.isfinite(result).all()
        return result

    surfaces=[]
    for s in src['meshes'][0]['primitives']:
        assert s.get('mode',4)==4
        name=src['materials'][s['material']]['name']
        attrs=s['attributes']
        coords=[read(attrs[key],n) for key,n in [('POSITION',3),('NORMAL',3),('COLOR_0',4),('TEXCOORD_0',2)]]
        assert len({len(c) for c in coords})==1
        idx=read(s['indices'],1,'<u4').reshape(-1,3)
        assert idx.max()<len(coords[0])
        # Godot treats clockwise faces as front. Reverse triangle winding only.
        surfaces.append((name,coords,idx[:,[0,2,1]].copy()))
    return lights,surfaces


def main():
    QA.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    stream=io.BytesIO()
    manifest={}
    table=[]
    for name in STYLES:
        d=manifest[name]={}
        for lod,sub in [('near','模型/'),('far','模型/远/')]:
            path=sub+name+'.glb'
            raw=original(path)
            lights,parts=load(raw,d)
            assert d.setdefault('lights',lights)==lights
            d[lod]=[]
            for mat,coords,faces in parts:
                d[lod].append([mat,len(coords[0]),len(faces)])
                for a in coords+[faces]:
                    stream.write(a.tobytes())
            table.append({'path': path,'source_revision': B19_V4,'sha256': hashlib.sha256(raw).hexdigest(),'lights': lights,'lift': d["lift"],
                              'triangles': sum(r[2] for r in d[lod]),'primitives': d[lod]})
        assert [m[0] for m in d['near']]==[m[0] for m in d['far']]
    meta=json.dumps(manifest,separators=(',',':'),ensure_ascii=False).encode()
    body=stream.getvalue()
    payload=struct.pack('<II',len(meta),len(body))+meta+zlib.compress(body,9)
    target=OUT/'models.bin'
    temp=target.with_suffix('.tmp')
    temp.write_bytes(payload)
    temp.replace(target)
    (QA/'source.json').write_bytes((json.dumps(table,indent=2,ensure_ascii=False)+'\n').encode())
    print([(r['path'],r['triangles']) for r in table],len(payload))


if __name__=='__main__':
    main()
