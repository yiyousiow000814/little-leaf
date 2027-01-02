"""Read the actual 227 crossings transforms, solve six wires per span.
Run from repository root with numpy, scipy and shapely 2. Original meshes are copied
verbatim from 00668b41. No edits to terrain, map routes or legacy pages.
"""
from pathlib import Path
import csv, json, zlib, struct
import numpy as np
from scipy.ndimage import map_coordinates

ROOT=Path('game/terrain')
SEA=ROOT/'power/sea'
OUT=Path('docs/design/godot3d/homes/power/sea')
OUT.mkdir(parents=True, exist_ok=True)


def block(fp):
    n,m=struct.unpack('<II', fp.read(8))
    data=zlib.decompress(fp.read(m))
    assert n==len(data)
    return np.frombuffer(data,'<f4')


def write(name,header,rows):
    with (OUT/name).open('w',encoding='utf8',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)


def terrain(p):
    coords=(p[:,::-1]-3).T
    h=map_coordinates(land,coords/6,order=1,mode='nearest')
    ids=np.floor(coords/768).astype(int)
    keys=ids[0]*40+ids[1]
    order=np.argsort(keys)
    for idx in np.split(order,np.flatnonzero(np.diff(keys[order]))+1):
        j,i=ids[:,idx[0]]
        path=ROOT/'atlas'/f'{i}_{j}.bin'
        if path.exists():
            with path.open('rb') as fp:
                lift=block(fp).reshape(769,769)
            h[idx]+=map_coordinates(lift,coords[:,idx]-[[j*768],[i*768]],order=1,mode='nearest')
    dam=ROOT/'power/dam'
    spec=json.loads((dam/'ground.json').read_bytes())
    grid=np.fromfile(dam/'height.f32','<f4').reshape(spec['h'],spec['w'])
    q=map_coordinates(grid,p[:,::-1].T-[[spec['y0']],[spec['x0']]],order=1,cval=np.nan)
    ok=np.isfinite(q)
    h[ok]=q[ok]
    return h,map_coordinates(water,coords/6,order=1,mode='nearest')


def roads(xy):
    """Survey road sheets and bridge roadways at the same stations as the terrain."""
    import shapely as shp
    from scipy.spatial import cKDTree
    samples=cKDTree(xy)
    # These power lines physically pass *below* elevated highways, not over
    # them. Query the soffits separately from the pavement at ground level.
    upper=np.full(len(xy),np.inf)
    span_id=np.repeat(np.arange(len(wires)),list(map(len,wires)))
    out=np.full(len(xy),-np.inf)
    def select(x,z,X,Z):
        idx=np.array(samples.query_ball_point([(x+X)*.5,(z+Z)*.5],max(X-x,Z-z)*.5,p=np.inf),int)
        return idx[(xy[idx,0]>=x)&(xy[idx,0]<=X)&(xy[idx,1]>=z)&(xy[idx,1]<=Z)]
    def scan(idx,tri,bridge_key=None):
        flat=tri[:,:,[0,2]].astype(float)
        a,b,c=flat.transpose(1,0,2)
        u,v=b-a,c-a
        den=u[:,0]*v[:,1]-u[:,1]*v[:,0]
        ids=np.flatnonzero(np.abs(den)>.0001)
        if not len(ids):return
        p,t=shp.STRtree(shp.polygons(flat[ids])).query(shp.points(xy[idx]),predicate='intersects')
        t=ids[t]
        d=xy[idx[p]]-a[t]
        B=(d[:,0]*v[t,1]-d[:,1]*v[t,0])/den[t]
        C=(u[t,0]*d[:,1]-u[t,1]*d[:,0])/den[t]
        h=tri[t,:,1]
        y0=(1-B-C)*h[:,0]+B*h[:,1]+C*h[:,2]
        above=np.isin(span_id[idx[p]],{'S3360':[74,75],'高8':[74,75],'S2880':[74,75],'高31':[125],'S20640':[125]}.get(bridge_key,[]))
        np.minimum.at(upper,idx[p[above]],y0[above])
        np.maximum.at(out,idx[p[~above]],y0[~above])
    for name,x,z,X,Z,start,size,raw,n in struct.iter_unpack('<4s4f4I',(ROOT/'paving/index.bin').read_bytes()):
        idx=select(x,z,X,Z)
        if not len(idx):continue
        path=ROOT/'paving'/(name.rstrip(b'\0').decode()+'.bin')
        with path.open('rb') as fp:
            fp.seek(start)
            data=zlib.decompress(fp.read(size))
        assert len(data)==raw
        v=np.frombuffer(data,'<f4',n*3).reshape(-1,3)
        faces=np.frombuffer(data,'<i4',offset=n*20).reshape(-1,3)
        scan(idx,v[faces])
    bridge=ROOT/'roadbridges'
    for file in ['index.json','west22.json']:
        for key,shard,start,size,raw,x,_,z,X,_,Z,*_ in json.loads((bridge/file).read_bytes()):
            idx=select(x,z,X,Z)
            if not len(idx):continue
            with (bridge/f'spans{shard:02d}.bin').open('rb') as fp:
                fp.seek(start)
                data=zlib.decompress(fp.read(size))
            assert len(data)==raw
            n=struct.unpack_from('<I',data)[0]
            v=np.frombuffer(data,'<f4',12*n,offset=4).reshape(n,4,3)
            scan(idx,v[:,[0,1,2]],key)
            scan(idx,v[:,[2,3,0]],key)
    return out,upper


archive=ROOT/'crossings'
index=json.loads((archive/'index.json').read_bytes())
pages=(archive/'pages.bin').read_bytes()
masts={}
foot={}
mid={}
wind=[]
for row in index['pages'].values():
    for key, values in json.loads(pages[row[0]:row[0]+row[1]]).items():
        if key=='mast':masts.update({(x,z):[x,y,z,a] for x,y,z,a,_ in values})
        elif key.startswith('footing_'):foot[int(key[8:])]=tuple(values[0][::2][:2])
        elif key.startswith('wire_'):mid[int(key[5:])]=values[0][::2][:2]
        elif key=='turbine':wind.extend([x,z] for x,y,z,*_ in values)
assert sorted(wind)==sorted(json.loads((SEA/'wind.json').read_bytes()))
locations={}
links=[]
for line in index['power']['高压线']:
    prev=None
    for q in line['线']:
        i=locations.setdefault(tuple(q),len(locations))
        if prev is not None:
            assert np.allclose(np.mean([foot[prev],foot[i]],axis=0),mid[len(links)],rtol=0.,atol=.002)
            links.append((prev,i,line['名']))
        prev=i
assert len(masts)==len(foot)==227 and len(links)==len(mid)==225
with (ROOT/'atlas/full.bin').open('rb') as fp:
    land,water=[block(fp).reshape(2934,4668) for _ in range(2)]
t=np.array([masts[foot[i]] for i in range(len(masts))])
a=t[:,3]
axis=np.stack([np.cos(a),np.sin(a)],1)
xyz=t[:,[0,2]]
j=np.array([[-1,-1],[-1,1],[1,-1],[1,1]])
corners=xyz[:,None]+2.75*(axis[:,None]*j[:,0:1]+(axis[:,None,::-1]*[-1,1])*j[:,1:2])
phi=np.arange(12)*np.pi/6
pads=corners[:,:,None]+.62*np.vstack([np.cos(phi),np.sin(phi)]).T
soil,_=terrain(pads.reshape(-1,2))
soil=soil.reshape(len(t),4,-1)
base=np.maximum(t[:,1],soil.max((1,2)))
sockets=np.array(json.loads((SEA/'sockets.json').read_bytes()))
wires=[]
rows=[]
for i,(a,b,name) in enumerate(links):
    delta=np.linalg.norm(xyz[b]-xyz[a])
    sag=delta*.03
    start=xyz[a]+axis[a]*sockets[:,:1]
    end=xyz[b]+axis[b]*sockets[:,:1]*(1 if axis[a]@axis[b]>=0 else -1)
    k=np.linspace(0,1,int(np.ceil(delta*2))+1)
    xy=start[:,None]+(end-start)[:,None]*k[:,None]
    wires.append(xy.reshape(-1,2))
    # Exact polylines drawn as 24 spans, including the surveyed midpoint.
    u=np.linspace(0,1,25)
    curve=sag*np.interp(k,u,4*u*(1-u))
    rows.append((a,b,delta,sag,k,sockets[:,1:2]-curve))
floor,lakes=terrain(np.vstack(wires))
road,upper=roads(np.vstack(wires))
cuts=np.cumsum(list(map(len,wires)))[:-1]
decks=np.split(road,cuts)
soffits=np.split(upper,cuts)
surface=np.maximum.reduce([road,floor,lakes,np.zeros_like(floor)])
groups=np.split(surface,np.cumsum(list(map(len,wires)))[:-1])
# Provide 9m clearance everywhere, even on approaches without markings.
# Steel height, x/z, yaw and sag stay fixed. Raise only necessary footings.
for i,(a,b,span,sag,k,z) in enumerate(rows):
    gap=z+base[a]*(1-k)+base[b]*k-groups[i].reshape(6,-1)
    if gap.min()<9.15:
        adjust=9.18-gap.min()
        base[[a,b]]+=adjust
        assert adjust<17.
proof=[]
under=[]
for i,(a,b,span,sag,k,z) in enumerate(rows):
    gap=z+base[a]*(1-k)+base[b]*k-groups[i].reshape(6,-1)
    level=z+base[a]*(1-k)+base[b]*k
    clearance=soffits[i].reshape(6,-1)-level
    if np.isfinite(clearance).any():
        assert clearance.min()>4.5
        pt=wires[i][clearance.argmin()]
        under.append([i,*np.round(pt,3),round(clearance.min(),3)])
    for slot,m in enumerate(gap):
        xy=wires[i].reshape(6,-1,2)[slot,m.argmin()]
        proof.append([i,links[i][2],a,b,slot,*np.round(xy,3),round(span,3),round(sag,4),round(m.min(),3)])
        dy=(level-decks[i].reshape(6,-1))[slot]
        proof[-1].append(round(dy.min(),3) if np.isfinite(dy).any() else '')
        assert m.min()>9.
write('under.csv','span x z overhead_gap',under)
write('spans.csv','span line tower_a tower_b socket min_x min_z length sag clearance road_gap',proof)
print('least',min(proof,key=lambda row:row[-2]))
print('max foundation',np.max(base[:,None]-soil.min(2)), 'n',np.sum(base>t[:,1]+.03))
footings=soil.min(2)-.18
write('towers.csv','index x z angle original_y revised_y pad1_y pad2_y pad3_y pad4_y',
      [[i,*np.round([*p,t[i,3],t[i,1],base[i],*footings[i]],5)] for i,p in enumerate(xyz)])
grid=dict(towers=np.round(np.column_stack([t[:,0],base,t[:,2:],footings]),5).tolist(),
          spans=[[a,b] for a,b,_ in links])
(SEA/'grid.json').write_bytes((json.dumps(grid,separators=(',',':'))+'\n').encode())
