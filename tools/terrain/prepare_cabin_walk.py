# Rebuild additional thin wall collisions and QA waypoints from the ten interior models.
from pathlib import Path
import json,struct
tp=Path(__file__).resolve().parents[2]/'game/terrain/sleeper'
def read(p):return json.loads(p.read_bytes())
import numpy as np
def readwalls(i,h=1.3):
 b=(tp/(i+'_near.bin')).read_bytes();l=struct.unpack_from('<I',b,12)[0];data=json.loads(b[20:20+l]);a=np.zeros((490,86),dtype=bool)
 def acc(k):
  aa=data['accessors'][k];v=data['bufferViews'][aa['bufferView']];size=3 if aa['type']=='VEC3' else 1
  return np.frombuffer(b,dtype={5126:'f',5123:'H',5125:'I',5121:'B'}[aa['componentType']],count=aa['count']*size,offset=l+28+v.get('byteOffset',0)+aa.get('byteOffset',0)).reshape(-1,size)
 for n in data['nodes']:
  if n.get('name','').startswith('动_房门') or 'mesh' not in n:continue
  for p in data['meshes'][n['mesh']]['primitives']:
   pos=acc(p['attributes']['POSITION'])+n.get('translation',[0,0,0]);f=pos[acc(p['indices']).reshape(-1,3)]
   for tri in f[(f[:,:,1].min(1)<h)&(f[:,:,1].max(1)>=h)]:
    vs=[]
    for j in range(3):
     x,y=tri[j-1],tri[j]
     if (x[1]<h)!=(y[1]<h):vs.append(x+(y-x)*((h-x[1])/(y[1]-x[1])))
    pts=((np.linspace(*vs,101)[:,[0,2]]+[9.8,1.71])/.04).astype(int);a[pts[:,0].clip(0,489),pts[:,1].clip(0,85)]=True
 return a
import numpy as np,scipy.ndimage as nd
def grid(j):
 a=np.zeros((490,86))
 for x,y,z,r,h,b in j['方块']:
  section=a[max(0,round((x+9.8)/.04)):round((r+9.8)/.04),max(0,round((z+1.71)/.04)):round((b+1.71)/.04)]
  np.maximum(section,h,out=section)
 return a

from collections import deque
mask={};clear={};routes={}
for i in sorted(f.stem for f in tp.glob('[12]_?.json')):
 a=grid(read(tp/(i+'.json')));wall=readwalls(i)
 x,z=np.mgrid[-9.78:9.8:.04,-1.69:1.72:.04];ax=abs(x);az=abs(z)
 left=i not in ['1_1','2_1'];right=i not in ['1_6','2_4']; line=i[0]=='1'
 ends=((x<0)&left)|((x>0)&right)
 gate=ends&(ax>(9.39 if line else (9.35 if i=="2_2" else 8.23)))&(az<.50)
 if i in ('1_4','1_5'):gate|=(ax>7.92)&(ax<8.47)&(z>.54)&(z<1.52)
 if i=='2_2':gate|=(ax>8.21)&(ax<8.91)&(z<-.66)&(z>-1.46)
 if i in ('1_4','1_5'):
  # Keep aisle lighting clear and close the centre opening into the bathrooms.
  wall|=(ax>8.18)&(ax<8.24)&(az<.53)
 a[wall]=4;a[gate]=0
 mask[i]=np.packbits(wall&~gate,bitorder='little').tobytes().hex()
 clear[i]=np.packbits(gate,bitorder='little').tobytes().hex()
 a=nd.maximum_filter(a,7)
 a[((az>.35)&ends&(ax>(9.4 if i in ("1_4","1_5","2_2") else (8.22 if line else 8.6))))|(az>1.5)]=4
 start=(0 if left else (50 if line else 95),42);goal=(489 if right else 415,42)
 queue=deque([start]);prev={start:None}
 while queue:
  p=queue.popleft();j,k=p
  if j==goal[0] and abs(k-42)<(1 if right else 10):break
  for r in [(j+1,k),(j,k+1),(j,k-1),(j-1,k)]:
   if 0<=r[0]<490 and 0<=r[1]<86 and r not in prev and abs(a[r]-a[p])<.205:queue.append(r);prev[r]=p
 else:
  print(i,'BLOCKED',a[start],max(prev),max(prev)[0]*.04-9.78);continue
 path=[]
 while p!=None:path.append(p);p=prev[p]
 path.reverse()
 nodes=[path[0]]+[path[k] for k in range(1,len(path)-1) if path[k-1][0]!=path[k+1][0] and path[k-1][1]!=path[k+1][1]]+[path[-1]]
 print(i,len(path),len(nodes),nodes[:8])
 routes[i]=nodes
assert len(routes)==10
(tp/'aisles.json').write_text(json.dumps(dict(walls=mask,open=clear,walk=routes),indent=1)+'\n',newline='\n')
