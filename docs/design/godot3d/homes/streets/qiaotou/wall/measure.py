"""Check the actual 1 m terrain triangles and existing wall plinths on lane 21."""
from pathlib import Path
import json
import struct
import sys

import numpy as np
import shapely as sh
sys.path.insert(0,'tools/country')
from entry_audit import decode
from places import read
import doorway_walk as dw
import qiao_walls as repair

atlas=Path("game/terrain/atlas")
with (atlas/'full.bin').open('rb') as f:dem=read(f).reshape(2934,4668)
masks=[]
for tile in ['9_6.bin','10_6.bin']:
 with (atlas/tile).open("rb") as f: mat=read(f).copy()
 for name in json.loads((Path('game/terrain/world.gd').read_text('utf-8').split('foundations.clear()')[1].split('for path in ')[1].split(':')[0])):
  if not (atlas.parent/(name+'.bin')).exists():continue
  with (atlas.parent/(name+'.bin')).open('rb') as f:
   while data:=f.read(20):
    k,t=struct.unpack('<16sI',data)
    if k.rstrip(b'\x00').decode()!=tile:f.seek(t*8,1);continue
    for i,h in struct.iter_unpack("<If",f.read(t*8)):mat[i]=h
 masks.append(mat.reshape(769,769))
def elev(x,z):
 i,j=(x-3)//6,(z-3)//6
 a,b=(x-3)%6/6,(z-3)%6/6
 base=(1-b)*((1-a)*dem[j,i]+a*dem[j,i+1])+b*((1-a)*dem[j+1,i]+a*dem[j+1,i+1])
 return base+masks[(x-3)//768-9][z-4611,(x-3)%768]
def ground(x,z):
 i,j=int(x),int(z)
 a,b=x-i,z-j
 return elev(i+1,j)*min(a,1-b)+elev(i,j+1)*min(b,1-a)+ (elev(i,j)*(1-a-b) if a+b<1 else elev(i+1,j+1)*(a+b-1))
def block(fp,offset):
 fp.seek(offset)
 return np.concatenate([np.frombuffer(dw.packet(fp),'<f4').reshape(-1,3,k) for k in (3,3,4)],axis=2)


axis=[[7684.8,4983.2],[7685.4,4970.8],[7688.4,4939.8],[7688.5,4933.5],[7687.6,4921.1],[7684.2,4909.2],[7677.9,4898.4],[7670.1,4888.8],[7661.3,4879.9],[7638.4,4858.8],[7629.6,4850]]
gates={int(k):[x,y,z,a,b] for k,x,y,z,a,b,*_ in dw.entrances("qiaotou")[0] if 11735<=int(k)<=11744}
m,tails=repair.load()
v=m[:,:,:3].astype(float)
spans=[(i,i+10) for i in tails]
fp=(Path("game")/repair.SOURCE).open("rb")
lane=sh.LineString(axis)
caps=[]
for i,j in spans:
 mid0=(v[i,0]+v[i+1,2])/2;mid1=(v[i,1]+v[i,2])/2
 x,z=(mid0[[0,2]]+mid1[[0,2]])*.5
 if abs(x-7670)>70 or abs(z-4900)>80:continue
 g=sh.Point(x,z)
 s=lane.project(g)
 if lane.distance(g)>16 or s<21 or s>147:continue
 key=min(gates,key=lambda k:np.hypot(gates[k][0]-x,gates[k][2]-z))
 caps.append((key,i,mid0,mid1))

stone=block(fp,3502217)
cc=(np.round(stone[:,0,6:9]*255)==[199,187,166]).all(1)
pp=np.flatnonzero(np.diff(np.r_[0,cc,0])).reshape(-1,2)

def plinth(a,b):
 for j,e in pp:
  q=stone[j:j+2,:,:3]
  if np.linalg.norm(q.mean((0,1))[[0,2]]-((a+b)*.5)[[0,2]])<.2:return j


def edges(arr):
 return np.stack([arr[0,0,:3],arr[0,1,:3],arr[0,2,:3],arr[1,2,:3]])
def edgegap(p):
 return max(q[1]-ground(q[0],q[2]) for a,b in zip(p,np.roll(p,1,axis=0)) for q in np.linspace(a,b,max(2,int(np.linalg.norm(a-b)/.05)+2)))
def panelgap(i,j):
 if j is None:
  return edgegap(edges(m[i:])-[0,1.077,0])
 points=edges(stone[j:]);points[:,1]=np.min(stone[j:j+10,:,1]);return edgegap(points)

_,patch=decode(repair.ROOT/"qiao_walls.bin",True)
spans,fragments=patch[repair.SOURCE,repair.OFFSET]
buffer=fragments[0][1]
patched={}
for first,last in zip(spans[::2],spans[1::2]):
    n=last-first
    if first in repair.CAPS:
        n=repair.CAPS[first][1]*44
    patched[first],buffer=buffer[:n],buffer[n:]
assert len(buffer)==0
print("door vicinity,count,worst old wall base - soil mm,worst new wall base - soil mm")
for home in sorted(gates):
    checks=[]
    for key,i,a,b in caps:
        if key!=home:continue
        j=plinth(a,b)
        old=panelgap(i,j)
        new=old
        if i in patched:
            mm=patched[i]
            if i in repair.CAPS:
                # Source stone pedestal stays. Every step sits below the original top.
                for k in range(0,len(mm),44):
                    assert np.ptp(mm[k+10:k+12,:,1])<.0001
                    if j is None:
                        bottom=mm[k+2:k+10:2,0,:3]
                        gap=edgegap(bottom)
                        new=gap if k==0 else max(gap,new)
            else:
                new=edgegap(mm[2:10:2,0,:3])
            if i in repair.REVEALS:
                x,y,z,u,w=gates[home]
                assert ((mm[:,:,:3]-[x,y,z])@[u,0,w]).min()>.847
        checks.append((old,new))
    assert max(q[1] for q in checks)<=0
    print(home,len(checks),*(np.max(checks,axis=0)*1000).round(2),sep=",")
print("checked",len(caps),"frontage panels")
