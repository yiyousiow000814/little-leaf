from math import *
from functools import lru_cache
from collections import defaultdict
import shapely as sh
import numpy as np, zlib, struct
@lru_cache(None)
def rgb(c):return tuple(bytes.fromhex(c.lstrip('#'))) if isinstance(c,str) else c
def shade(c,s):return tuple(min(255,int(v*s)) for v in rgb(c))
def emit(fp,raw):
 b=zlib.compress(raw,7);fp.write(struct.pack('<II',len(raw),len(b)));fp.write(b)
groups=defaultdict(list)
collision=[]
class Frame:
 def __init__(self,x=0,y=0,h=0,a=0,key='extra'):
  self.x,self.y,self.h,self.a,self.key=x,y,h,a,key
  self.c,self.s=cos(a),sin(a)
 def at(self,x,y,z=0):return self.x+x*self.c-y*self.s,self.y+y*self.c+x*self.s,self.h+z
 def sub(self,x,y,z=0,a=0,key=None):return Frame(*self.at(x,y,z),self.a+a,key or self.key)
 def tri(self,a,b,c,col,solid=False):
  t=(self.at(*a),self.at(*b),self.at(*c))
  groups[self.key].append((*t,rgb(col)))
  if solid:collision.append(t)
 def q(self,a,b,c,d,col,solid=False):
  self.tri(a,b,c,col,solid);self.tri(a,c,d,col,solid)
 def b(self,x,y,h,w,d,t,col,solid=False,rot=0):
  if min(w,d,t)<.001:return
  if rot:return self.sub(x,y,h,rot).b(0,0,0,w,d,t,col,solid)
  i,j,k=x-w*.5,y-d*.5,h-t*.5;l,m,n=i+w,j+d,k+t
  p=[(i,j,k),(l,j,k),(l,m,k),(i,m,k),(i,j,n),(l,j,n),(l,m,n),(i,m,n)]
  for a,b,c,e in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
   self.q(p[a],p[b],p[c],p[e],col,solid)
 def rod(self,a,b,r,col,r2=None,n=7,solid=False):
  x,y,z=a;u,v,w=b;i,j,k=u-x,v-y,w-z
  L=hypot(i,j,k)
  if L<.0001:return
  theta=atan2(j,i);c,s=cos(theta),sin(theta)
  def side(p,t,rr):
   ca,sa=cos(t)*rr,sin(t)*rr
   return (p[0]-s*ca-c*k/L*sa,p[1]+c*ca-s*k/L*sa,p[2]+hypot(i,j)/L*sa)
  lo=[side(a,t*tau/n,r) for t in range(n)]
  hi=[side(b,t*tau/n,r if r2==None else r2) for t in range(n)]
  for t in range(n):
   self.q(lo[t-1],lo[t],hi[t],hi[t-1],col,solid)
   self.tri(hi[t-1],hi[t],b,col)
 def ball(self,x,y,h,r,col,ry=1,rz=1,n=6):
  prev=None
  for phi in [-1.55,-.62,.28,.9,1.55]:
   q=[(x+cos(t*tau/n)*r*cos(phi),y+sin(t*tau/n)*r*cos(phi)*ry,h+r*sin(phi)*rz) for t in range(n)]
   if prev:
    for t in range(n):self.q(prev[t-1],prev[t],q[t],q[t-1],col)
   prev=q
 def flat(self,poly,h,col,solid=False):
  for g in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
   self.tri(*[(x,y,h) for x,y in list(g.exterior.coords)[:3]],col,solid)

def write_geometry(fp,meta):
  emit(fp,np.asarray(collision,'<f4')[:,:,[0,2,1]].tobytes())
  meta['groups']=[]
  total=0
  for k,fs in groups.items():
   triangles=np.asarray(fs,'<f4')
   verts=triangles[:,:3,[0,2,1]]
   nonzero=np.linalg.norm(np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0]),axis=1)>.000001
   verts=verts[nonzero];color=triangles[nonzero,3,:].astype('u1')
   if len(verts)==0:continue
   meta['groups'].append([k,len(verts)])
   norm=np.cross(verts[:,2]-verts[:,0],verts[:,1]-verts[:,0])
   norm/=np.linalg.norm(norm,axis=1)[:,None]
   emit(fp,verts.tobytes())
   emit(fp,np.repeat(norm,3,axis=0).tobytes())
   emit(fp,np.repeat(np.column_stack([color,np.full(len(color),255,dtype='u1')]).astype('<f4')/255.,3,axis=0).tobytes())
   total+=len(verts)
