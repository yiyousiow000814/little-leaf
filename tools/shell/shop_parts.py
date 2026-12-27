"""Shell Island. Coordinates measured in metres from the centre of each front sill."""
from pathlib import Path
from math import *
import json, random
from mesh import Frame, shade, groups, write_geometry
root=Path(__file__).resolve().parents[2]
dest=root/'game/shell'
meta=dict(sites={},lights=[],parts={})
U=random.uniform
wood='8c5839'; oak='b58150'; straw='cfa675'; tar='53382c'; iron='37424a'; brass='ce9247'
ivory='ffedc8'; pearl='fff4df'; coral='e26536'; teal='307f83'; rose='c9828a'
def layer(g,kind):
 return g.sub(0,0,key=g.key.split('_')[0]+'_'+kind)
def part(g,kind,pt):
 a=layer(g,kind);meta['parts'][a.key]=[g.at(*pt),g.a];return a
def lamp(g,x,y,z,h,r,glass,reach=4):
 g.rod((x,y,h),(x,y,z+r),.016,tar)
 for t in [-1,1]:g.rod((x,y,z+t*r*.86),(x,y,z+t*r*1.15),r*.51,brass,r*.35,16)
 globe(layer(g,'lit'),x,y,z,r,glass)
 for j in range(4):
  a=j*pi/2
  line(layer(g,"shade") if g.key.startswith("Shop") else g,[(x+.99*r*cos(a)*cos(b),y+.99*r*sin(a)*cos(b),z+r*sin(b)) for b in [-1.22,-.64,0,.64,1.22]],.012,wood)
 meta['lights'].append([g.at(x,y,z-.12),glass,reach])
def line(g,v,r,c,n=6):
 for a,b in zip(v,v[1:]):g.rod(a,b,r,c,n=n)
def arc(g,x,y,z,r,c,w=.014,front=False,n=32,start=0,end=tau):
 v=[(x+r*cos(t),y if front else y+r*sin(t),z+r*sin(t) if front else z) for t in [start+(end-start)*j/n for j in range(n+1)]]
 line(g,v,w,c)
def globe(g,x,y,z,r,col,sy=1,sz=1,n=16):
 last=None
 for i in range(n//2+1):
  a=pi*(i/(n//2)-.5)
  pts=[(x+r*cos(a)*cos(t*tau/n),y+r*sy*cos(a)*sin(t*tau/n),z+r*sz*sin(a)) for t in range(n)]
  if last:
   for j in range(n):g.q(last[j-1],last[j],pts[j],pts[j-1],shade(col,.95+.065*sin(a)))
  last=pts
def disk(g,x,y,z,r,h,c,n=24,solid=False):
 g.rod((x,y,z-h),(x,y,z),r,c,n=n,solid=solid)
def plate(g,x,y,z,r,c,deep=.055,n=36):
 g.rod((x,y-deep,z),(x,y,z),r,c,n=n)
def plinth(g,w,d):
 g.b(0,-d/2,-.49,w,d,.963,'89765f',True)
 for i in range(round(d/.22)):
  t=d/round(d/.22);g.b(0,-(i+.5)*t,-.024,w,t-.004,.054,shade('b08f66',U(.9,1.13)))
def step(g):
 g.b(0,0,-.054,2.48,.53,.135,oak,True)
 g.q((-1.25,.25,.01),(1.25,.25,.01),(1.25,1.55,-.157),(-1.25,1.55,-.157),oak,True)
 for j in range(6):g.b(0,.36+.215*j,-.025-.027*j,2.51,.211,.055,shade(oak,U(.89,1.1)))
def walls(g,x,y,w,h,col,openings=(),angle=0,t=.3):
 f=g.sub(x,y,0,angle)
 def block(a,b,l,u):
  if b-a<.005 or u-l<.005:return
  f.b((a+b)/2,0,(l+u)/2,b-a,t,u-l,col,True)
  if col=='eadfcb':
   for i in range(round((u-l)/.29)):
    hh=(u-l)/round((u-l)/.29)
    dx=a
    while dx<b-.005:
     end=min(dx+U(.35,.84),b)
     if b-end<.21:end=b
     f.b((end+dx)/2,0,l+(i+.5)*hh,end-dx-.014,t+U(.014,.045),hh-.014,shade(col,U(.88,1.06)))
     dx=end
 p=-w/2
 for a,b,l,u in openings:
  block(p,a,0,h);block(a,b,0,l);block(a,b,u,h)
  for j in [a,b]:f.b(j,0,(u+l)*.5,.121,t+.095,u-l+.09,wood)
  for j in [l,u]:
   if j>0:f.b((a+b)/2,0,j,b-a+.22,t+.16,.116,tar)
  p=b
 block(p,w/2,0,h)
def hip(g,w,d,y,ridge,z,top,c):
 f=layer(g,'reed')
 def ring(a,dh):
  return [(sx*(w*(1-a)+ridge*a),y+sy*(d*(1-a)+.08*a),z+(top-z)*(.76*a+.24*a*a)+dh) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 edge=ring(0,-.33)
 g.q(*edge,tar)
 last=edge
 for i in range(18):
  for a,off in [(i/18,.003),((i+1)/18,-.012)]:
   now=ring(a,off)
   for j in range(4):f.q(last[j-1],last[j],now[j],now[j-1],shade(c,.953 if off>0 else .98+.035*sin(i*11)))
   last=now
 f.q(*last,c)
 for i in [-1,1]:
  g.b(0,y+i*(d-.12),z-.335,w*2-.2,.202,.173,wood)
  g.b(i*(w-.123),y,z-.337,.197,d*2-.2,.17,wood)
  for j in [-1,1]:
   line(f,[ring(t/18,.0)[{(-1,-1):0,(1,-1):1,(1,1):2,(-1,1):3}[i,j]] for t in range(19)],.088,shade(c,.94),10)
 g.rod((-ridge-.4,y,top),(ridge+.4,y,top),.106,wood,n=18)
 for j in [-1,1]:
  for k in range(3):g.rod((j*(ridge+.088*k),y,top),(j*(ridge+.088*k+.046),y,top),.118,straw,n=18)
def shell(g,x,y,z,r,c):
 for j in range(7):
  a=(j-3)*.31
  g.rod((x,y,z),(x+r*sin(a),y+.16*r*cos(a),z+r*cos(a)),r*.04,shade(c,.93+.07*(j%2)),r*.175,8)
def button(g,x,y,z,r,c,flat=False):
 if flat:disk(g,x,y,z,r,r*.3,c,12)
 else:
  plate(g,x,y,z,r,c,r*.31,18)
  arc(g,x,y+.003,z,r*.8,shade(c,.81),r*.049,True,16)
 for j in [-1,1]:
  if flat:disk(g,x+r*.27*j,y,z+.002,r*.116,.003,tar,7)
  else:plate(g,x+r*.27*j,y+.006,z,r*.122,tar,.009,8)
def fish(g,x,y,z,r,c):
 f=g.sub(x,y,z)
 globe(f,0,0,0,r,c,.32,.422,16)
 for s in [-1,1]:
  f.tri((.7*r,0,0),(1.55*r,0,s*.49*r),(1.38*r,0,0),shade(c,.77))
  f.tri((-.32*r,0,.33*r),(.31*r,0,.66*r),(.52*r,0,.31*r),shade(c,.75))
  globe(f,-.613*r,.241*r*s,.09*r,r*.087,iron,n=8)
  for j in range(4):
   a=(j-1.4)*.237*r
   f.rod((a,s*.27*r,.16*r),(a+.145*r,s*.315*r,-.092*r),.03*r,shade(c,.73),n=5)
def icon(g,x,z,t):
 c=ivory
 if t==4:fish(g,x,.1,z,.165,c);return
 if t in [0,1]:
  globe(g,x,.09,z-.044,.125 if t==0 else .079,c,.52,1.13 if t==0 else 1.56)
  disk(g,x,.09,z+.16,.069 if not t else .04,.056 if not t else .133,c)
  disk(g,x,.09,z+.11,.047,.054,c)
 else:
  arc(g,x,.093,z+.037,.113,c,.018,True,18,0,pi)
  if t==2:g.rod((x,.09,z-.13),(x,.09,z+.035),.107,c,.161,14)
  else:
   globe(g,x,.093,z-.034,.098,c)
   for a in [-1,1]:g.b(x,.095,z-.025+a*.116,.22,.064,.047,c)

# Coordinates are read from the facing side of each tag. Prices aren't painted
# on props. Rebuild the numbers group alone when changing a seasonal price.
def numeral(f,x,y,z,v,h,c):
 glyph={
 '1':[(.06,.78),(.36,1),(.36,0)],
 '2':[(0,.8),(.12,.95),(.33,1),(.52,.94),(.61,.81),(.57,.64),(.02,.05),(0,0),(.63,0)],
 '3':[(.02,.91),(.21,1),(.44,.98),(.58,.88),(.56,.68),(.32,.54),(.24,.54),(.48,.51),(.61,.38),(.59,.18),(.45,.045),(.26,0),(.04,.073)],
 '4':[(.46,0),(.46,1),(.0,.32),(.64,.32)],
 '5':[(.55,1),(.05,1),(.025,.58),(.31,.61),(.5,.57),(.615,.39),(.58,.18),(.42,.036),(.22,0),(.02,.07)],
 '7':[(0,.99),(.62,.99),(.15,0)],
 '9':[(.11,.0),(.32,.06),(.54,.35),(.58,.64),(.53,.85),(.41,.975),(.18,.98),(.026,.88),(.0,.655),(.09,.52),(.27,.46),(.53,.55)],
 '0':[(.3+.279*cos(j*pi/9),.5+.492*sin(j*pi/9)) for j in range(19)]}
 t=layer(f,'numbers')
 v=str(v);x-=.434*h*(len(v)-1)
 for k in v:
  if k==':':
   for w in [-.18,.18]:plate(t,x,y,z+h*w,h*.076,c,h*.044,10)
  else:
   path=[(x+h*(i-.31),y,z+h*(j-.5)) for i,j in glyph[k]]
   line(t,path,.061*h,c,8)
   for i,j,l in path:globe(t,i,j,l,.061*h,c,1,1,8)
  x+=.868*h
def coin(f,x,y,z,r):
 t=layer(f,'numbers')
 plate(t,x,y,z,r,'b4722c',.008,24)
 plate(t,x,y+.003,z,.87*r,'ffda68',.006,24)
 arc(t,x,y+.005,z,r*.69,'e29438',.072*r,True,20)
 # Embossed leaf, with a recessed midrib and a short petiole.
 def pt(u,v):return (x+r*(u*.65-v*.76),y+.007,z+r*(u*.76+v*.65))
 for side in [-1,1]:
  for i in range(6):
   a=i/6;b=(i+1)/6
   t.q(pt(a-.44,0),pt(a-.44,side*.32*sin(pi*a)),pt(b-.44,side*.32*sin(pi*b)),pt(b-.44,0),'fff4ad' if side>0 else 'cb7925')
 t.rod(pt(-.58,0),pt(.29,0),.038*r,'814724',n=6)
def ticket(f,x,y,z,v):
 f.b(x,y,z,.222,.021,.147,wood)
 f.b(x,y+.012,z,.207,.009,.13,ivory)
 coin(f,x-.048,y+.028,z,.036)
 numeral(f,x+.044,y+.025,z,v,.093,'42271c')
