"""Check lamp base clearance using baked triangles, not centreline samples.
Run from repository root, pass the directory populated by paving.gd.
"""
import struct
import zlib
import numpy as np
import shapely as sh
from pathlib import Path
import sys, json, csv
sys.path.insert(0,'tools/country')
import street_reveals as sr
from station_paving import load

def streets(slug):
    beds=[load(k) for k in ('reveals','station_lane','station_edges','station_paving')]
    for src,pos,key,v,_,c in sr.streams(slug):
        if key not in ('Marking','Walk'):continue
        for i,(recs,bank) in enumerate(beds):
            slot=recs.get(src,{}).get(str(pos))
            if not slot:continue
            if i==1:
                off,count,size=slot
                v=v.copy()
                v[np.frombuffer(bank,'<u4',count,off)]=np.frombuffer(bank,'<f4',9*count,off+4*count).reshape(-1,3,3)
                continue
            total,start,size,runs=slot
            assert total==len(v)
            def join(a,k,at):
                tail=np.frombuffer(bank,'<f4',size*3*k,at).reshape(-1,3,k)
                return np.concatenate([a[j:end] for j,end in runs]+[tail])
            v=join(v,3,start)
            c=join(c,4,start+72*size)
        yield v,c[:,:,:3]


def outer():
    folder=Path('game/terrain/paving')
    for key,_,_,_,_,off,size,raw,n in struct.iter_unpack('<4s4f4I',(folder/'index.bin').read_bytes()):
        with (folder/(key.rstrip(b'\0').decode()+'.bin')).open('rb') as f:
            f.seek(off)
            block=zlib.decompress(f.read(size))
            assert len(block)==raw
        uv=np.frombuffer(block,'<f4',2*n,12*n)[::2]
        if not np.any(uv==12):continue
        vertices=np.frombuffer(block,'<f4',3*n).reshape(-1,3)
        triangles=np.frombuffer(block,'<i4',offset=20*n).reshape(-1,3)
        yield vertices[triangles[uv[triangles[:,0]]==12]]


def project(work,slug):
    if slug=='outland':
        yield from outer()
        return
    if slug=='shell':
        # Use the entire warning envelope also used by tools/shell/check_paving.py.
        for k,x,z,y,yaw in json.loads(Path("game/shell/island.json").read_bytes())['positions']:
            if k!='tactile':continue
            s,c=np.sin(yaw),np.cos(yaw)
            pts=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[1.04,.29]@np.array([[c,s],[-s,c]])+[x,z]
            yield np.column_stack([pts[:,0],np.full(4,y),pts[:,1]])[[0,1,2,0,2,3]].reshape(2,3,3)
        return
    for xyz,rgb in streets(slug):
        pigment=np.rint(rgb[:,0,:]*255).astype(np.int32)@np.array([65536,256,1])
        # Guide strips (town and regional), pads and ribs, village courses and studs.
        # Omit edbb52 used for yellow vehicle paint.
        keep=np.isin(pigment,[0xd6a450,0xd9a74c,0xe5ad49,0xf2c55b,0xf4cb67,0xc79248,0xdaaa66])
        if keep.any():yield xyz[keep]
    if slug=='leaf':
        assert len(list(work.glob('paving_*.bin')))==13
        for p in sorted(work.glob('*.bin')):
            tiles=np.fromfile(p,'<f4').reshape(-1,3,6)
            amber=(tiles[:,:,3]-tiles[:,:,5]>.28).any(axis=1)
            if np.any(amber):yield tiles[amber,:,:3]


def audit(work,table,dest):
    cfg=json.loads(table.read_bytes())
    valid=[r for r in cfg['new']+cfg['old'] if r[-1] not in cfg['skip'] and str(r[-1]) not in cfg['wall']]
    points=sh.points([[r[0],r[2]] for r in valid])
    issues=[]
    coverage=[]
    for slug in sorted({r[6] for r in valid}):
        parts=list(project(work,slug))
        selected=sum(r[6]==slug for r in valid)
        if not parts:
            coverage.append([slug,selected,0,0])
            continue
        faces=np.concatenate(parts)
        proj=sh.polygons(faces[:,:,[0,2]])
        index=sh.STRtree(proj)
        # Test both sides of seams, including posts owned by a neighbouring area.
        orig,idx=index.query(points,predicate='dwithin',distance=.55)
        before=len(issues)
        for i in sorted(set(orig)):
            r=valid[i];near=idx[orig==i]
            near=near[np.abs(faces[near,:,1].mean(1)-r[1])<.45]
            if not len(near):continue
            dist=sh.distance(points[i],proj[near])
            if dist.min()>=.55:continue
            x,z=sh.shortest_line(points[i],proj[near[dist.argmin()]]).coords[-1]
            issues.append([r[-1],r[6],r[0],r[2],slug,round(float(dist.min())-.25,5),round(x,4),round(z,4)])
        coverage.append([slug,selected,len(faces),len(issues)-before])
    dest.mkdir(exist_ok=True)
    for stem,fields,rows in [('issues','id,area,x,z,paving,edge_m,nearest_x,nearest_z',issues),('coverage','area,poles,triangles,alerts',coverage)]:
        with (dest/(stem+'.csv')).open('w',encoding='utf8',newline='') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(fields.split(','))
            writer.writerows(rows)
    print(len(valid),len(coverage),sum(r[2] for r in coverage),len(issues))
    if any(r[2]==0 for r in coverage):print('No matched triangles',[r[0] for r in coverage if not r[2]])


if __name__=='__main__':
    audit(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
