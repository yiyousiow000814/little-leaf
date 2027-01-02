"""Pack the named village lamp GLBs into a separate petals bank."""
import numpy as np
import json,struct,zlib,sys
from pathlib import Path
def bank(source,output):
    data=bytearray()
    manifest={}
    for suffix in ['高','低']:
        style='小村子_路口和村口_'+suffix
        info=manifest[style]={}
        for lod,folder in [('near',''),('far','远')]:
            b=(source/folder/(style+'.glb')).read_bytes()
            length=struct.unpack_from('<I',b,12)[0]
            j=json.loads(b[20:20+length])
            buf=b[28+length:]
            if lod=='near':
                info.update(lift=j['nodes'][0]['extras']['lift'],lights=[n['extras'] for n in j['nodes'][1:]])
            def decode(key):
                a=j['accessors'][key]
                view=j['bufferViews'][a['bufferView']]
                width={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
                return np.frombuffer(buf,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],
                    count=a['count']*width,offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,width)
            info[lod]=[]
            for part in j['meshes'][0]['primitives']:
                attrs=part['attributes']
                idx=decode(part['indices']).reshape(-1,3)
                info[lod].append([j['materials'][part['material']]['name'],len(decode(attrs['POSITION'])),len(idx)])
                for field in ['POSITION','NORMAL','COLOR_0','TEXCOORD_0']:
                    data.extend(decode(attrs[field]).tobytes())
                data.extend(idx[:,::-1].astype('<i4').tobytes())
    header=json.dumps(manifest,ensure_ascii=False).encode()
    output.write_bytes(struct.pack('<II',len(header),len(data))+header+zlib.compress(data,9))
if __name__=='__main__':
    bank(Path(sys.argv[1]),Path(__file__).resolve().parents[2]/'game/terrain/petals/village.bin')
