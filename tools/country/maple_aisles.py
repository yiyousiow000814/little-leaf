"""Resolve five old courtyard props and two incomplete spiral stair landings in maple."""
import json
import numpy as np
from entry_corridor import GAME, PLACES, corrected, decode, dw, encode
from flight_clearance import meshes

YARDS={4011:(24463.92,6571.34),6134:(24523.51,6505.20),6269:(24609.59,6781.37),10100:(24908.40,6550.21),10213:(24679.34,6714.12)}
def yard_targets():
    path=GAME/'town/maple/yards00.bin'
    layers=[decode(PLACES/(name+'.bin'),True)[1] for name in ('yard_fix','passage','corridors')]
    with path.open('rb') as f:
        for mat,owner in json.loads(path.with_name('yards.json').read_bytes())["streams"][0]:
            addr=path.relative_to(GAME).as_posix(),f.tell()
            if mat!='Timber':
                for i in range(4):f.seek(int.from_bytes(f.read(8)[4:],"little"),1)
                continue
            data=np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,m) for m in (3,3,4)],axis=2)
            assert not dw.packet(f)
            for bank in layers:
                if addr in bank:data=corrected(data,bank[addr])
            for k,p in YARDS.items():
                dist=np.linalg.norm(data[:,:,[0,2]]-p,axis=-1)
                sel=dist.max(1)<1.21
                if sel.any():
                    yield k,p,addr,data,sel,dist

def plank(plan, centre, depth):
    # The uppermost sector ends at 248 degrees. The square well extends
    # another 8-80 cm beyond the last tread. Mitre this short deck against
    # the existing board, terminating underneath the front rail post.
    a=np.radians(248.)
    start=np.array([np.cos(a),np.sin(a)])
    uv=np.array([start*.13,start*.938,[-.396,-.95],[.11,-.95],[.11,-.29]])
    uv+=[centre,depth]
    axes=np.array([[plan[4],plan[5]],[plan[5],-plan[4]]])
    xz=uv@axes+plan[1:4:2]
    top=np.column_stack((xz[:,0],np.full(len(uv),plan[2]+2.85),xz[:,1]))
    low=top-[0.,.07,0.]
    triangles=[]
    def face(a,b,c):
        normal=np.cross(c-a,b-a)
        n=normal/np.linalg.norm(normal)
        triangles.append(np.array([[*q,*n,152/255,103/255,65/255,1.] for q in (a,b,c)]))
    for i in range(1,len(uv)-1):
        face(top[3],top[i-1],top[i-2])
        face(low[3],low[i-2],low[i-1])
        assert triangles[-2][0,4]>.99
    # The shared edges already have risers. Do not duplicate them.
    for i in (1,3,4):
        j=(i+1)%len(uv)
        face(low[i],top[i],top[j])
        face(low[i],top[j],low[j])
    return np.asarray(triangles,dtype='<f4')


def build():
    updates={}
    seen=set()
    for k,p,addr,data,sel,dist in yard_targets():
        assert dist[~sel].min()>5. and k not in seen
        assert sel.sum()=={4011:90,10213:87}.get(k,105)
        spans=np.flatnonzero(np.diff(np.r_[0,sel,0])).tolist()
        assert len(spans)==2 and addr not in updates
        updates[addr]=spans,[]
        seen.add(k)
    assert seen==set(YARDS)
    arcs={10210:(6.90,5.15),10215:(-7.40,5.05)}
    with (GAME/'town/interior_data/maple.bin').open('rb') as fp:
        plans={int(p[0]):p for p in dw.header(fp)}
    for k,mat,addr,data in meshes('maple',arcs,{'Timber'}):
        assert addr not in updates
        updates[addr]=[],[(-1,plank(plans[k],*arcs[k]))]
    assert len(updates)==7
    for addr,(cut,add) in updates.items():
        print(addr,cut,sum(len(t) for _,t in add))
    (PLACES/'maple_aisles.bin').write_bytes(encode([],updates))


if __name__=="__main__":
    build()
