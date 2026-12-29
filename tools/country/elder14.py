"""Bake the #740 V14 public woodland shell, independent of the district LOD.
Requires numpy, scipy, shapely, manifold3d 4 and trimesh 5. Run from repo root.
"""
import ast
from bough_clear import prepare
from pathlib import Path
import subprocess
import json
import struct
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import manifold3d as md
import trimesh
import shapely as sh

SRC = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19:docs/design/world/codex/精灵森林/'
OUT = Path('game/terrain/elder')
REPORT = Path('docs/design/godot3d/homes/elder14')
OUT.mkdir(exist_ok=True)
REPORT.mkdir(exist_ok=True, parents=True)
def source(path):
    return subprocess.check_output(['git','show',SRC+path]).decode('utf8')

data = json.loads(source('古树/位置.json'))
origin = np.array(data['中心'])
falls = data['瀑布']
rng = np.random.default_rng(140)
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)

def sweep(points, ring, vertical=False):
    p=np.asarray(points)
    tangent=unit(np.gradient(p,axis=0))
    x=np.zeros_like(p)
    if vertical:
        x=unit(np.cross([0,0,1],tangent))
    else:
        x[0]=unit(np.cross(tangent[0],np.eye(3)[np.argmin(abs(tangent[0]))]))
        for i in range(1,len(x)):
            x[i]=x[i-1]-tangent[i]*np.dot(x[i-1],tangent[i])
            x[i]=unit(x[i])
    y=np.cross(tangent,x)
    if vertical:
        y[:]=[0,0,1]
    pts=p[:,None,:]+x[:,None,:]*ring[...,:1]+y[:,None,:]*ring[...,1:]
    n=pts.shape[1]
    a=np.arange(pts.shape[0]*n).reshape(-1,n)[:-1]
    b=np.roll(a,-1,axis=1)
    tri=np.stack([a,b,b+n,a,b+n,a+n],axis=-1).reshape(-1,3)
    k=np.arange(1,n-1)
    end=np.stack([np.zeros_like(k),k,k+1],axis=1)
    tri=np.vstack([tri,end[:,::-1],end+n*len(a)])
    m=md.Manifold(md.Mesh((pts.reshape(-1,3)-origin).astype('f4'),tri.astype('uint32')))
    assert m.status()==md.Error.NoError
    return m

def arch(line):
    # Carry both mouths beyond the last sample. Keep a full 5.4 x 4.6
    # clear opening inside the curved vault, also on inclined trails.
    p=np.array(line['中线'])
    t=unit(np.gradient(p,axis=0))
    p=np.vstack([p[0]-t[0]*6,p,p[-1]+t[-1]*6])
    u=np.linspace(0,np.pi,17)
    profile=np.vstack([[3.44,-3],np.stack([3.44*np.cos(u),3.27+2.65*np.sin(u)],axis=1),[-3.44,-3]])
    return sweep(p,profile,True)

def bounds_overlap(a,b):
    x,y=np.array(a.bounding_box()).reshape(2,3)
    l,h=np.array(b.bounding_box()).reshape(2,3)
    return np.all((h>x)&(l<y))

tunnels=[arch(p) for p in data['根下的路']]
mouth=np.array(falls['洞口中心'])
down=unit(np.mean(falls['水落点'],axis=0)[:2]-mouth[:2])
forward=np.r_[down,0.]
side=np.cross([0,0,1],forward)
phi=np.arange(40)*np.pi/20
edge=np.stack([14.5*np.cos(phi)*(1+.13*np.sin(2*phi+.6)+.07*np.sin(5*phi)),
               9.5*np.sin(phi)*(1+.16*np.cos(3*phi+1))+3.5*np.cos(phi)+1.5],axis=1)
cave=sweep(mouth+np.array([-36,-25,-15,0,36])[:,None]*forward,
           np.array([.06,.56,.93,1,1.12])[:,None,None]*edge,True)
holes=tunnels+[cave]
trim=prepare(data,origin,sweep)
bark=[]
solids=[]
def timber(row):
    q=np.array(row['点'])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]
    if np.any(np.diff(d)<.001):
        keep=np.r_[True,np.diff(d)>.001]
        q,d=q[keep],d[keep]
    t=np.linspace(0,d[-1],len(q)*3)
    r=PchipInterpolator(d,q)(t)
    n=36 if q[:,3].max()>16 else 18
    u=np.arange(n)*np.pi*2/n
    phase=rng.uniform(0,6.28)
    wobble=1+.047*np.sin(6*u+phase+t[:,None]*.009)+.029*np.cos(11*u-phase+t[:,None]*.018)
    ring=np.stack([np.cos(u),np.sin(u)],axis=1)*(r[:,3:4]*wobble)[...,None]
    obj=sweep(r[:,:3],ring)
    assert obj.volume()>0
    for h in holes:
        if bounds_overlap(obj,h):
            obj=obj-h
    assert obj.status()==md.Error.NoError
    obj=trim(obj)
    solids.append(obj)
    result=obj.to_mesh()
    v=result.vert_properties[:,:3].astype(float)+origin
    f=result.tri_verts.astype(int)
    col=np.array([148.,116.,78.])+rng.uniform(-8,8)
    bark.append((v,f,np.clip(col+6*np.sin((v[:,0]+v[:,2])[:,None]*.13),0,255)))

for wood in data['木头']:
    timber(wood)
print('timber',len(bark),sum(len(f) for v,f,c in bark),flush=True)

# Use the authored canopy strata as data, never run the design tool.
lights=[]
report=['route,samples,clear,lamps,first_x,first_z']
for index,row in enumerate(data['根下的路']):
    p=np.array(row['中线'])
    axis=unit(np.cross([0,0,1],np.gradient(p,axis=0)))
    count=len(lights)
    free=0
    nearby=[m for m in solids if bounds_overlap(m,tunnels[index])]
    since=12
    for i,point in enumerate(p):
        clear=True
        for h in [.18,1.7,3.5,4.6]:
            eye=point-origin+[0,0,h]
            offset=axis[i]*2.7
            if any(m.ray_cast(eye-offset,eye+offset) for m in nearby):clear=False
        free+=int(clear)
        since+=1
        if since<11 or i==0 or i==len(p)-1: continue
        c=point-origin+[0,0,2.65]
        for direction in [(-1)**len(lights),-(-1)**len(lights)]:
            n=axis[i]*direction
            hits=[h for m in nearby for h in m.ray_cast(c,c+n*3.8)]
            if not hits: continue
            hit=np.array(min(hits,key=lambda h:h.distance).position)
            if np.linalg.norm(hit-c)<3.05:continue
            lights.append([*(hit+origin),*n])
            since=0
            break
    print('road',index+1,free,len(p),len(lights)-count)
    report.append(f'{index+1},{len(p)},{free},{len(lights)-count},{p[0,0]},{p[0,1]}')
    assert free==len(p)
(REPORT/'portals.csv').write_bytes(('\n'.join(report)+'\n').encode())
pools=json.loads(source('地图/萤光池.json'))['层']
for hit in falls['水落点']:
    hit[2]=max(row['水面海拔'] for row in pools
               if any(sh.Polygon(b).covers(sh.Point(hit[:2])) for b in row['边']))
(OUT/'survey.json').write_bytes(json.dumps({'mouth':mouth.tolist(),'hits':falls['水落点'],
    'level':falls['池面海拔'],'lamps':np.round(lights,4).tolist()},separators=(',',':')).encode())
code=ast.parse(source('古树/gushu14.py'))
pads=ast.literal_eval(next(line.value for line in code.body if isinstance(line,ast.Assign)
                          and getattr(line.targets[0],'id',None)=='PAD'))
boundary=sh.Polygon(json.loads(source('地图/古树.json'))['树冠的边'])
axis=np.array([[.765,-.644],[.644,.765]])
path_tree=cKDTree(np.vstack([np.array(r['中线'])[::4,1:] for r in data['走法']]))
leaves=[]
def cushion(center,radii,tint,sub):
    sphere=trimesh.creation.icosphere(subdivisions=sub)
    vec=sphere.vertices
    uv=vec@rng.normal(0,3,(3,4))
    v=vec*radii*(1+np.sin(uv).sum(1,keepdims=True)*.046)+center
    col=tint[None,:]+(vec[:,2:3]+.36)*np.array([26,32,2])+rng.normal(0,4,(len(vec),1))
    leaves.append((v,sphere.faces,np.clip(col,0,255)))
for s,t,z,rx,ry,h,fall in pads:
    for j in range(104):
        angle=rng.uniform(0,6.283)
        d=rng.uniform()**.5
        a,b=np.cos(angle)*d,np.sin(angle)*d
        pt=origin[:2]+np.array([s+rx*a,t+ry*b])@axis
        r=rng.uniform(52,172)*(1.05-.17*d)
        center=np.r_[pt,origin[2]+z+h*(.99*np.sqrt(1-d*d)-.45+.27*np.sin(pt[0]/120)*np.cos(pt[1]/104))+rx*a*fall]
        r=min(r,path_tree.query(center)[0]*.81,sh.distance(boundary.exterior,sh.Point(pt))*1.1)
        if r<25 or not boundary.contains(sh.Point(pt)):
            continue
        tint=np.array([89,155,92])+np.array([40,27,-17])*(center[2]-950)/840+rng.uniform(-12,12)
        cushion(center,[r*1.23,r,.67*r],tint,2 if r>102 else 1)
        for k in range(4):
            direction=unit(rng.normal(size=3))
            offset=center+direction*[1.06,.87,.61]*r
            rad=min(r*rng.uniform(.22,.48),path_tree.query(offset)[0]*.64)
            if rad>7:
                cushion(offset,[rad*1.18,rad,rad*.78],tint+direction[2]*12,1 if rad>40 else 0)
print('canopy',len(leaves),flush=True)

def group(parts):
    v,f,c=zip(*parts)
    n=np.cumsum([0]+[len(p) for p in v])
    return np.vstack(v),np.vstack([tri+j for j,tri in zip(n,f)]),np.vstack(c)

def arrays(block):
    v,f,c=group(block)
    normals=trimesh.geometry.weighted_vertex_normals(len(v),f,
             trimesh.triangles.normals(v[f])[0],trimesh.triangles.angles(v[f]))
    return [v[:,[0,2,1]].astype('<f4'),normals[:,[0,2,1]].astype('<f4'),
            np.column_stack([c/255,np.ones(len(c))]).astype('<f4'),f.astype('<i4')]

# Cluster far geometry on a fixed grid. Keep nearby surfaces smooth.
def reduce_mesh(grouped,step):
    v,n,c,f=grouped
    _,key=np.unique(np.round(v/step).astype(int),axis=0,return_inverse=True)
    key=key.ravel()
    def avg(values):
        return np.stack([np.bincount(key,vv)/np.bincount(key) for vv in values.T],axis=1)
    tri=key[f]
    ok=np.all(tri!=np.roll(tri,1,axis=1),axis=1)
    return [avg(v).astype('<f4'),unit(avg(n)).astype('<f4'),avg(c).astype('<f4'),tri[ok].astype('<i4')]

def export(name,parts,step):
    full=arrays(parts)
    print(name,len(full[-1]))
    for lod,block in enumerate([full,reduce_mesh(full,step)]):
        with (OUT/f'{name}{lod}.bin').open('wb') as fp:
            for channel in block:
                buf=channel.tobytes()
                fp.write(struct.pack('<I',len(buf)))
                fp.write(buf)
export('trunk',bark,14.)
export('crown',leaves,45.)

# Keep ground collision at full resolution but never cook the whole crown.
v,f,_=group(bark)
tri=v[f]

cells=np.floor(tri.mean(axis=1)/64).astype(int)
with (OUT/'near.bin').open('wb') as fp:
    keys,ix=np.unique(cells,axis=0,return_inverse=True)
    order=np.argsort(ix.ravel(),kind='stable')
    edges=np.flatnonzero(np.diff(ix.ravel()[order]))+1
    for indices in np.split(order,edges):
        face=tri[indices][:,:,[0,2,1]].astype('<f4')
        points=face.reshape(-1,3)
        fp.write(struct.pack('<6fI',*points.min(0),*points.max(0),face.nbytes))
        fp.write(face.tobytes())
