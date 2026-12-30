"""Test the authored lamp bodies and bulbs against the two streamed streets."""
from pathlib import Path
from functools import lru_cache
import sys, csv, json, hashlib, struct, subprocess
import numpy as np


@lru_cache(None)
def lamp(style):
    path = 'docs/design/world/codex/共用/路灯/款式/模型/' + style + '.glb'
    f = subprocess.check_output(['git','-c','gc.auto=0','show','b081c648:'+path])
    n = struct.unpack_from('<I',f,12)[0]
    gltf = json.loads(f[20:20+n])
    assert {k:v for k,v in gltf['nodes'][0].items() if k != 'extras'} == {'name':'lamp','mesh':0}
    def read(i):
        acc = gltf['accessors'][i]
        view = gltf['bufferViews'][acc['bufferView']]
        assert 'byteStride' not in view
        offset = 28+n+view.get('byteOffset',0)+acc.get('byteOffset',0)
        size = {'SCALAR':1,'VEC3':3}[acc['type']]
        fmt = {5126:'<f4',5125:'<u4',5123:'<u2'}[acc['componentType']]
        return np.frombuffer(f,dtype=fmt,count=acc['count']*size,offset=offset)
    parts = {}
    for p in gltf['meshes'][0]['primitives']:
        name = gltf['materials'][p['material']]['name']
        vertices = read(p['attributes']['POSITION']).reshape(-1,3)
        parts[name] = np.asarray(vertices[read(p['indices']).reshape(-1,3)],float)
    print(style, {k:len(v) for k,v in parts.items()}, hashlib.sha256(f).hexdigest())
    return parts


def probe(A,B):
    # Edges of A against faces of B. Exclude parallel or coplanar edges.
    a = A.reshape(-1,3)[:,None,:]
    p = np.roll(A,-1,axis=1).reshape(-1,3)[:,None,:] - a
    u,v,w = [r[None,:,:] for r in B.transpose(1,0,2)]
    dot = lambda x,y: np.sum(x*y,axis=-1)
    x,y = v-u,w-u
    lhs = np.cross(p,y)
    z = dot(lhs,x)
    z = np.where(np.abs(z)>1.e-12,z,np.nan)
    m = a-u
    n = np.cross(m,x)
    t = dot(n,y)/z
    h = dot(lhs,m)/z
    k = dot(n,p)/z
    cond = (h>=0)&(k>=0)&(h+k<=1)&(t>=0)&(t<=1)
    return (a+t[:,:,None]*p)[cond]


def select(A,B):
    return A[(A.min(1)<=B.max((0,1))).all(1)&(A.max(1)>=B.min((0,1))).all(1)]


def run(folder, far):
    prefix = "far_" if far else ""
    raw = np.memmap(folder/'sections.bin',dtype='<f4',mode='r').reshape(-1,3)
    with (folder/'sections.csv').open(encoding='utf8') as f:
        sections = list(csv.reader(f))
    with (folder/'targets.csv').open(encoding='utf-8-sig') as f:
        targets = list(csv.DictReader(f))
    for t in list(targets):
        if t['id']=='10362':
            targets.append(dict(t,id='original_10362',x=8646.2,y=57.4956,z=7113.7))
    summary,contacts = [],[]
    for row in targets:
        uid = row['id']
        base = np.array([row[k] for k in ('x','y','z')],float)
        face = float(row['face'])
        c,s = np.cos(face),np.sin(face)
        R = np.array([[s,0,c],[0,1,0],[-c,0,s]])
        parts = lamp(('远/' if far else '') + row['style'])
        hits = {k:0 for k in ['灯身','灯泡','地面','树叶']}
        nearby = cells = 0
        for key,offset,size,ids in sections:
            if uid not in ids.split():continue
            cells += 1
            off = int(offset)//12
            B = raw[off:off+int(size)].reshape(-1,3,3)
            B = B[(B.min(1)<base+[1.8,8.4,1.8]).all(1)&(B.max(1)>base-[1.8,.21,1.8]).all(1)]
            B = (B-base) @ R
            nearby += len(B)
            for part,A in parts.items():
                if not len(B):continue
                local = select(B,A)
                for i in range(0,len(local),12):
                    small = local[i:i+12]
                    clipped = select(A,small)
                    if len(clipped)==0:continue
                    contact = np.vstack([probe(clipped,small),probe(small,clipped)])
                    if not len(contact):continue
                    kind = '灯泡' if part.startswith('光_') else '灯身'
                    if key.endswith('_leaf'):kind='树叶'
                    if key.startswith('paving_') and contact[:,1].max()<.12:kind='地面'
                    hits[kind] += len(contact)
                    contacts.append([uid,key,part,kind,len(contact),round(contact[:,1].min(),4),round(contact[:,1].max(),4)])
        summary.append([uid,row['style'],cells,nearby,*hits.values()])
    with (folder/(prefix+'summary.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('编号 灯型 关联面组 邻面数 灯身 灯泡 地面 树叶'.split())
        w.writerows(summary)
    with (folder/(prefix+'contacts.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('编号 周围模型 灯面材质 类别 边面命中数 最低 最高'.split())
        w.writerows(contacts)
    print(len(summary)-1,'active',sum(1 for r in summary[:-1] if r[4] or r[5]),'issues',summary[-1])


if __name__=='__main__':
    run(Path(sys.argv[1]), False)
    run(Path(sys.argv[1]), True)
