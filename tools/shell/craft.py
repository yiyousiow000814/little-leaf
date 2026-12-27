"""Small hand-finished forms for the island workshop and kitchen. Z up, metres."""
from shop_parts import *
from mesh import rgb,collision
from grocery import lathe,wire
from random import choice
def mix(a,b,t):
 t=max(0,min(t,1))
 return tuple(round(u+(v-u)*t)for u,v in zip(rgb(a),rgb(b)))
def skin(p,rings,c,closed=True,caps=False):
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  for j in range(0 if closed else 1,len(a)):
   p.q(a[j-1],a[j],b[j],b[j-1],c(k,j) if callable(c) else c)
 if caps:
  for k,pts in [(0,rings[0][::-1]),(-1,rings[-1])]:
   for j in range(2,len(pts)):p.tri(pts[0],pts[j-1],pts[j],c(k,j) if callable(c) else c)
def loop(w,d,r,n=4):
 r=min(r,w*.499,d*.499)
 return [(a*(w*.5-r)+r*cos(k*pi/2+j*pi/(2*n)),b*(d*.5-r)+r*sin(k*pi/2+j*pi/(2*n)))for k,(a,b)in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])for j in range(n+1)]
def roundbox(g,x,y,z,w,d,h,c,r=.03,b=.006,solid=False,rot=0):
 p=g.sub(x,y,z,rot)
 r=min(r,w*.48,d*.48)
 b=min(b,h*.43,r*.84)
 rings=[]
 for t,s in [(-h/2,b),(-h/2+b,0),(h/2-b,0),(h/2,b)]:
  rings.append([(a,v,t)for a,v in loop(w-2*s,d-2*s,r-s,3)])
 skin(p,rings,lambda i,j:shade(c,[.84,1,1.08,1][i]),caps=True)
 if solid:
  # Keep existing coarse collision volumes separate from trim and round-overs.
  proxy=Frame(*p.at(0,0),p.a,'__hull')
  proxy.b(0,0,0,w,d,h,c,True)
  groups.pop('__hull')
def curve(p,a,b,c,r,col,n=8,end=None):
 pts=[tuple((1-t)**2*u+2*t*(1-t)*v+t*t*w for u,v,w in zip(a,b,c))for t in [j/n for j in range(n+1)]]
 for j in range(n):
  k=((end if end!=None else r)-r)/n
  p.rod(pts[j],pts[j+1],r+k*j,col,r+k*(j+1),6)
def leaf(p,x,y,z,a,l,w,c,h=.008):
 q=p.sub(x,y,z,a)
 skin(q,[[(l*t,w*sin(pi*t)**.75*j,h*(sin(pi*t)*(.9-.53*abs(j))+.53*t))for j in [-1,0,1]]for t in [0,.18,.47,.76,1]],lambda i,j:shade(c,.92+.083*j),False)
def citrus(p,x,y,z,r,green=False):
 rind='9eaf46' if green else 'ed9e29'
 disk(p,x,y,z+.008,r,.009,rind)
 disk(p,x,y,z+.009,r*.91,.002,'fff5bf')
 for i in range(7):
  a=2*pi*i/7
  for j in range(3):
   def point(k):return (x+r*.814*cos(a+k),y+r*.814*sin(a+k),z+.01)
   p.tri((x+.003*cos(a+.4),y+.003*sin(a+.4),z+.01),point(.057+j*.26),point(.057+(j+1)*.26),'c7d564' if green else 'ffcf48')
def ridge(p,pts,r,c):
 for a,b in zip(pts,pts[1:]):p.rod(a,b,r,c,n=5)
def scallop(g,x,y,z,r,c,angle=0,upright=.25):
 # Fluted convex fan on its hinge with a scalloped lip and a darker underside.
 p=g.sub(x,y,z,angle)
 rows=[]
 for k in [0,.22,.55,.78,.98,1.]:
  row=[]
  for j in range(23):
   a=(j-11)*.106
   t=k*(1-.019*(j%2)-.27*(abs(j-11)/11)**3)
   h=.28*sin(pi*t)*cos(a)+.028*(j%2)*t+.049*t
   row.append((r*sin(a)*t,r*(t*cos(a)*cos(upright)-h*sin(upright)),r*(t*cos(a)*sin(upright)+h*cos(upright))))
  rows.append(row)
 skin(p,rows,lambda i,j:shade(c,(.8 if i==0 else .935 if i<4 else .81)+.11*(j%2)),False)
def pottery(p,x,y,z,r,h,c):
 lathe(p,x,y,z,[(0,r*.58),(.024*h,r*.72),(.18*h,r*.73),(.6*h,r),(.85*h,r*.97),(.94*h,.93*r),(h,r),(h,.82*r),(.73*h,.82*r)],c,22)
 arc(p,x,y,z+h*.91,r*.95,ivory,.032*r,n=22)
 disk(p,x,y,z+h*.79,r*.81,h*.06,tar)
 for j in range(14):
  a=j*2.401
  leaf(p,x,y,z+h*.798,a,r*(.83+.86*j/14),.247*r,['758e50','acc05e','608751','4e7245'][j%4],r*(1.2-.052*j))
