"""Pack authored #740 parked vehicles into the local frame of leafcar/finish."""
from pathlib import Path
import sys,struct,json,zlib
import numpy as np
def parse(p):
 b=(Path(sys.argv[1])/p).read_bytes()
 n=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+n]);buf=b[28+n:]
 def bufv(i):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];return np.frombuffer(buf,{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3'else 1),offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
 for t in g['meshes'][0]['primitives']:
  yield (bufv(t['attributes']['POSITION']),bufv(t['attributes']['NORMAL']),bufv(t['indices']),g['materials'][t['material']])

def pack(name):
    data=[]
    for j,(p,n,q,mat) in enumerate(parse(name+'.glb')):
        # This village's fair-weather variant. Keep the workshop's dedicated
        # plough separate. Other snow towns still load their original GLBs.
        if j in {'car_dun':(21,30,33),'g_dun':(36,), 'b_pass':(28,)}[name]:
            continue
        if name=='car_dun' and j==12:
            q=q[p[q,0].mean(1)<1.855]
        c=mat['pbrMetallicRoughness']['baseColorFactor'][:3]
        red=(name=='car_dun' and j==22) or (name=='g_dun' and j==25)
        kind=0 if red or (c[2]>.8 and c[1]>.8) else 3 if max(c)<.025 else 5 if c[0]>.92 else 4 if min(c)>.23 else 2
        # glTF +X forward to local -Z, clockwise Godot index order.
        local=lambda x:x[:,[2,1,0]]*[1,1,-1]
        xyz=local(p)
        attrs=np.column_stack([xyz,local(n),np.tile([*c,1.,kind,float(red)],(len(p),1))])
        # Split glass and snow by the authored face groups, not color alone.
        panel=(j==31 if name=='car_dun' else j==26 if name=='b_pass' else j==34)
        if panel:
            mask=(p[:,1]>.92*({'b_pass':1.46,'g_dun':1.25}.get(name,1.)))
            attrs[mask,6:9]=[.082,.151,.213]
            attrs[mask,10]=4.
        # The source is two-sided. Some wheels have reversed index order.
        a,b,c=p[q].transpose(1,0,2)
        invert=(np.cross(b-a,c-a)*n[q].mean(1)).sum(1)>0
        faces=q.copy()
        faces[invert]=q[invert,::-1]
        data.append((attrs,faces))
    v=np.concatenate([a for a,b in data])
    v[:,1]-=v[:,1].min()
    for side in [-1,1]:
        for sign in [-1,1]:
            low=v[(side*v[:,0]>.25)&(sign*v[:,2]>.5),1].min()
            assert low<.015,low
    ids=np.concatenate([b+int(k) for (_,b),k in zip(data,np.cumsum([0]+[len(a) for a,_ in data]))])
    raw=struct.pack('<II',len(v),ids.size)+b''.join(v[:,i:j].astype('<f4').tobytes() for i,j in [(0,3),(3,6),(6,10),(10,12)])+ids.astype('<i4').tobytes()
    return struct.pack('<I',len(raw))+zlib.compress(raw,9)

if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]/'game/terrain/leafcar'
    for model in ('car_dun','g_dun','b_pass'):
        (root/(model+'.bin')).write_bytes(pack(model))
