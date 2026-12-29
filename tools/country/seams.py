"""Check shared page edges, report departures from the original DEM, plan paired views."""
import json,zlib,struct,csv,sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.ndimage import map_coordinates
root=Path('game/terrain/atlas')
out=Path('docs/design/godot3d/homes/edges')
out.mkdir(exist_ok=True)
def block(f):
    n,k=struct.unpack('<II',f.read(8))
    data=zlib.decompress(f.read(k))
    assert len(data)==n
    return data
with (root/'full.bin').open('rb') as f:
    base=np.frombuffer(block(f),'<f4').reshape(2934,4668)
    water=np.frombuffer(block(f),'<f4').reshape(2934,4668)
def tile(i,j):
    p=root/f'{i}_{j}.bin'
    if not p.exists():return np.zeros((769,769),np.float32)
    with p.open('rb') as f:return np.frombuffer(block(f),'<f4').reshape(769,769)
@lru_cache(16)
def read(i,j):return tile(i,j)
def sample(x,y):
    i,j=(x-3)//768,(y-3)//768
    surface=map_coordinates(base,[(y-3)/6,(x-3)/6],order=1,mode='nearest')
    delta=np.zeros(len(x))
    for a,b in set(zip(i,j)):
        m=(i==a)&(j==b)
        delta[m]=read(a,b)[(y[m]-3)%768,(x[m]-3)%768]
    return surface+delta,delta
pages=json.loads((root/'manifest.json').read_bytes())['pages']
pairs=0
maximum=0.
for j in range(23):
    for i in range(37):
        a=read(i,j)
        for b,axis in [((i+1,j),0),((i,j+1),1)]:
            if b[0]>=37 or b[1]>=23:continue
            v=read(*b)
            gap=np.abs(a[:,-1]-v[:,0] if axis==0 else a[-1]-v[0])
            pairs+=1
            maximum=max(maximum,float(gap.max()))
print('pairs',pairs,'maximum gap (m)',maximum)
rows=[]
views=[]
for path in [*sorted(Path('game/town').glob('*/earth.json')),*sorted(Path('game/wheat').rglob('village.json')),Path('game/shell/island.json')]:
    m=json.loads(path.read_bytes())
    x,y=map(int,m['origin'])
    w,h=map(int,m['size'])
    for lab,ox,oy,dx,dy,n in [('north',x,y,1,0,w),('south',x,y+h,1,0,w),('west',x,y,0,1,h),('east',x+w,y,0,1,h)]:
        t=np.arange(n+1)
        u,v=ox+dx*t,oy+dy*t
        z,d=sample(u,v)
        original=map_coordinates(water,[(v-3)/6,(u-3)/6],order=1,mode='nearest')
        candidates=np.where((z>original+.1)&(z>.5))[0]
        k=n//2
        if len(candidates):k=int(candidates[np.argmin(abs(candidates-k))])
        eye=[int(u[k]),round(float(max(z[k],original[k]))+2.2,3),int(v[k])]
        prefix=path.parent.name+'-'+lab
        rows.append([prefix,len(t),int(np.sum(abs(d)>.0201)),round(float(abs(d).max()),3),int(u[abs(d).argmax()]),int(v[abs(d).argmax()]),*eye,len(views)])
        for sign in (1,-1):
            views.append([prefix+str(sign),eye,[eye[0]+sign*dy*27,eye[1]-.95,eye[2]+sign*dx*27]])
with (out/'edges.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['edge','metre_samples','modified_over_2cm','max_grade_change','mapX','mapY','cameraX','cameraHeight','cameraY','frame'])
    writer.writerows(rows)
(out/'views.json').write_text(json.dumps(views,ensure_ascii=False,indent=1)+'\n',encoding='utf8',newline='\n')
print(len(rows),len(views),sum(r[1] for r in rows),sum(r[2] for r in rows))
assert maximum<.02001 and len(views)==456
