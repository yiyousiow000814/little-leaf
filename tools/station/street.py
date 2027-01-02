"""Station Street. Offline map compilation, all lengths in metres."""
import json,math,sys,random,struct,zlib,io,hashlib
from math import cos,sin,pi,atan2,sqrt,hypot
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np
import shapely as shp
from shapely.geometry import shape,box as rectangle
from bisect import bisect_right
root=Path(sys.argv[1])
data=json.loads((root/'zone.json').read_bytes())
route=next(r for r in data['道路高度'] if r['名字']=='站前街')
path=route['线形'][::-1]
xs,ys,hs=zip(*path)
def slope(x):
 i=max(0,min(len(xs)-2,bisect_right(xs,x)-1))
 return atan2(ys[i+1]-ys[i],xs[i+1]-xs[i])
def interp(x,v):
 i=max(0,min(len(xs)-2,bisect_right(xs,x)-1))
 return v[i]+max(0,min(1,(x-xs[i])/(xs[i+1]-xs[i])))*(v[i+1]-v[i])
def H(x):return interp(x,hs)
def Y(x):return interp(x,ys)
def near(x,y,r=112):return 8150<x<9370 and abs(y-Y(x))<r
random.seed(740)
pick=random.choice
@lru_cache(None)
def rgb(c):
 if type(c)==tuple:return c
 return tuple(bytes.fromhex(c.lstrip('#')))
def shade(c,f):return tuple(max(0,min(255,round(k*f))) for k in rgb(c))
groups=defaultdict(list)
meta=dict(street=route,labels=[],props=[],houses=[],vehicles={},source="b1a6dd9d9237cca6aceecfc95f9434da9e1d947d")
OX,OY,OH=8952.1,7078.9,62.3
def origin(x,y,h,a=0,layer='street'):
 global X,Y0,H0,A,C,S,buf
 X,Y0,H0,A=x,y,h,a
 C,S=cos(a),sin(a)
 buf=groups[layer+'_'+str(int((x-8100)//48))+'_'+str(int((y-6800)//64))]
def point(x,y,z):return (X-OX+C*x-S*y,Y0-OY+S*x+C*y,H0-OH+z)
def tri(a,b,c,col):buf.append((a,b,c,rgb(col)))
def quad(a,b,c,d,col):
 tri(a,b,c,col);tri(a,c,d,col)
def block(x,y,z,w,d,h,col,tilt=0,rot=0):
 # box at centre. Local +y points out from the shop front.
 pts=[]
 for r in (-1,1):
  for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   u=i*w/2;v=j*d/2*cos(tilt)-r*h/2*sin(tilt)
   pts.append(point(x+u*cos(rot)-v*sin(rot),y+v*cos(rot)+u*sin(rot),z+j*d/2*sin(tilt)+r*h/2*cos(tilt)))
 for i,j,k,l in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
  quad(pts[i],pts[j],pts[k],pts[l],col)
@lru_cache(None)
def ring(n):return [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
def pole(x,y,z,r,h,col,rt=None,n=10):
 rt=r if rt is None else rt
 pts=[point(x+r*u,y+r*v,z) for u,v in ring(n)]
 top=[point(x+rt*u,y+rt*v,z+h) for u,v in ring(n)]
 for i in range(n):
  quad(pts[i-1],pts[i],top[i],top[i-1],col)
  tri(top[i-1],top[i],point(x,y,z+h),col)
def orb(x,y,z,r,col,ry=1,rz=1,n=7):
 prev=None
 for t in [-1.57,-.77,0,.77,1.57]:
  pts=[point(x+r*cos(t)*u,y+r*ry*cos(t)*v,z+r*rz*sin(t)) for u,v in ring(n)]
  if prev:
   for j in range(n):quad(prev[j-1],prev[j],pts[j],pts[j-1],col)
  prev=pts
def disc(x,y,z,r,col,n=20):
 a=[point(x+r*u,y,z+r*v) for u,v in ring(n)]
 for i in range(n):tri(point(x,y,z),a[i],a[i-1],col)
def label(x,y,z,txt,height,col='fff3c6'):
 meta['labels'].append([*point(x,y,z),-A,txt,height,col])
def prop(kind,x,y,h,a=0,scale=1):
 meta['props'].append([kind,x-OX,y-OY,h-OH,-a,scale])
iv='fff0cd';wood='956848';dark='574338';trim='477466';gold='e6b562'
def flowerbox(x,y,z,w,planter='ad7651'):
 block(x,y,z,w,.42,.31,planter)
 block(x,y,z+.12,w+.06,.46,.07,shade(planter,1.17))
 for i in range(max(2,int(w*2.6))):
  q=x-w*.44+i*w*.88/max(1,int(w*2.6)-1)
  orb(q,y,z+.245,.245,pick(['83a35d','9eaf5f','658856']),.86,.78,5)
  orb(q+.06,y+.13,z+.38,.117,pick(['f59468','ffcb61','fff2c8','e58069']),1,1,5)
def tree(x,y,r,kind='round'):
 origin(x,y,H(x)-.04,0,'tree')
 pole(0,0,0,.18*r,3.8*r,'946649',.115*r)
 green=pick(['91ad66','99b86e','709965','89a969','a2b562','7a9c66'])
 if kind=='sakura':green='e89883'
 if kind=='pine':
  for i in range(3):pole(0,0,(1.7+i*1.18)*r,(1.7-.27*i)*r,2.85*r,'59866a',.09,9)
 else:
  orb(0,0,4.45*r,1.78*r,green,.94,1.18,9)
  for i in range(5):
   t=i*2*pi/5
   orb(cos(t)*1.15*r,sin(t)*1.15*r,r*(3.98+random.uniform(-.3,.6)),r*random.uniform(.93,1.27),shade(green,random.uniform(.91,1.12)),1,1.18,7)
  orb(-.24*r,.03*r,5.74*r,1.17*r,shade(green,1.09),1,.91,8)
def arch(x,y,z,w,h,col):
 r=w*.5
 q=[point(x-r,y,z),point(x-r,y,z+h-r)]
 for j in range(1,13):
  t=pi-pi*j/12
  q.append(point(x+r*cos(t),y,z+h-r+r*sin(t)))
 q.append(point(x+r,y,z))
 for j in range(1,len(q)-1):tri(q[0],q[j],q[j+1],col)
def window(x,y,z,w,h,paint,roundtop=False,store=False):
 glass=pick(['658381','779495','77979c','64828b','628388']) if not store else pick(['557974','59716d','536f6d'])
 if roundtop:
  for j,(gap,col) in enumerate([(0,iv),(.115,paint),(.22,glass)]):arch(x,y+.06+.04*j,z+gap,w-gap*2,h-gap*2,col)
 else:
  block(x,y+.048,z+h/2,w+.19,.15,h+.19,iv)
  block(x,y+.13,z+h/2,w,.065,h,paint)
  block(x,y+.18,z+h/2,w-.19,.045,h-.19,glass)
 block(x,y+.206,z+h*.5,.068,.067,h-.095,iv)
 block(x,y+.21,z+h*.665,w-.11,.07,.073,iv)
 block(x,y+.14,z-.045,w+.36,.39,.13,iv)
 if store:
  block(x,y+.214,z+.27,w-.26,.03,.075,wood)
  for k in [-.28,-.15,.21,.32]:
   if random.random()<.69:
    pole(x+k*w,y+.225,z+.31,.096,.21,pick(['edc58b','d8c1a0','daa473']),.125,8)
    orb(x+k*w,y+.234,z+.57,.14,'96ad69',.52,1.26,6)
  for side in [-1,1]:
   block(x+side*(w*.5-.22),y+.216,z+h*.4,.205,.025,h*.58,'e1c49a')
 if not roundtop and not store:
  for side in [-1,1]:
   block(x+side*w*.365,y+.211,z+h*.39,w*.112,.018,h*.53,'ead8b1')
def canopy(x,y,z,w,paint):
 n=max(5,int(w/.391)|1)
 for i in range(n):
  u=x-w/2+(i+.5)*w/n
  c=paint if i%2==0 else 'fff3d8'
  block(u,y+.649,z-.235,w/n+.003,1.39,.095,c,-.355)
  block(u,y+1.296,z-.565,w/n,.078,.175,c)
  orb(u,y+1.296,z-.634,w/n*.50,c,.23,.64,8)
 for k in [-1,1]:block(x+k*(w*.5-.17),y+.575,z-.78,.059,1.31,.06,wood,.48)
def lantern(x,y,z):
 block(x,y+.27,z+.31,.085,.5,.078,dark)
 pole(x,y+.445,z-.23,.196,.462,'ffdc89',.227,6)
 pole(x,y+.445,z+.225,.284,.145,trim,.066,6)
 pole(x,y+.445,z-.295,.145,.07,trim,.215,6)
def clock(x,y,z,r):
 for i,(sc,c) in enumerate([(1.18,dark),(1.09,gold),(1,iv)]):disc(x,y+i*.033,z,r*sc,c,36)
 for i in range(12):
  t=i*pi/6
  disc(x+sin(t)*r*.813,y+.10,z+r*.813*cos(t),r*.05,dark,7)
 for t,f in [(.82,.72),(-1.22,.47)]:
  u,v=sin(t)*r*f,cos(t)*r*f
  quad(point(x-.04,y+.12,z),point(x+.04,y+.12,z),point(x+u+.034,y+.12,z+v),point(x+u-.034,y+.12,z+v),dark)
 disc(x,y+.14,z,r*.09,'bf8043')
def leaf(x,y,z,r):
 disc(x,y,z,r,trim,32);disc(x,y+.02,z,r*.92,gold,32);disc(x,y+.04,z,r*.865,trim,32)
 for s in [-1,1]:
  pts=[]
  for j in range(17):
   t=pi*2*j/17
   pts.append(point(x+s*r*(.26+.29*cos(t)-.12*sin(t)),y+.075,z+r*(.08+.43*cos(t)+.13*sin(t))))
  for j in range(1,len(pts)-1):tri(pts[0],pts[j],pts[j+1],gold)
 disc(x,y+.08,z-r*.38,r*.088,gold)


exec(Path(__file__).with_name('detail.py').read_text(encoding='utf8'))
exec(Path(__file__).with_name('district.py').read_text(encoding='utf8'))
exec(Path(__file__).with_name('parcels.py').read_text(encoding='utf8'))
exec(Path(__file__).with_name('spaces.py').read_text(encoding='utf8'))
def roof(x,y,z,w,d,r,c,hip=False,detail=True,profile=0):
 # hipped and gabled roofs, overlapping courses and a ridge flashing
 a=w*.5+.42;b=d*.5+.46
 end=min(a,b*.73) if hip else 0
 def p(side,u,t,lift=0):
  v=t
  if profile in [1,7,16,21,24,28]:v=t-.147*sin(pi*t)
  if profile in [3,10,14,19,22,25]:v=t+.134*sin(pi*t)
  return point(x+side*(a-end*t),y+u*b*(1-t),z+r*v+lift)
 for side in [-1,1]:
  n=max(2,round(hypot(b,r)/.67)) if detail else 1
  for j in range(n):
   t=j/n;u=(j+1)/n
   q=[p(-1,side,t),p(1,side,t),p(1,side,u),p(-1,side,u)]
   if side>0:q.reverse()
   quad(*q,shade(c,random.uniform(.972,1.036)))
   if detail:
    q=[p(-1,side,t,.02),p(1,side,t,.02),p(1,side,t+.052/n,.02),p(-1,side,t+.052/n,.02)]
    if side>0:q.reverse()
    quad(*q,shade(c,.83))
  block(x,y+side*(b-.08),z-.043,a*2,.22,.19,shade(c,.76))
  block(x,y+side*(b-.12),z-.21,a*2,.22,.15,iv)
  for j in range(n):
   t=j/n;u=(j+1)/n
   panel=[p(side,-1,t),p(side,1,t),p(side,1,u),p(side,-1,u)]
   if side<0:panel.reverse()
   quad(*panel,shade(c,.95) if hip else 'f4ddb6')
   if detail:
    for k in [-1,1]:
     h1=p(side,k,t)[2]-(H0-OH)
     h2=p(side,k,u)[2]-(H0-OH)
     beam((x+side*(a-end*t),y+k*b*(1-t),h1),(x+side*(a-end*u),y+k*b*(1-u),h2),.13,shade(c,.829))
 block(x,y,z+r,2*(a-end)+.24,.36,.24,shade(c,1.09))
def peak(x,y,z,w,h,col):
 for s in [-1,1]:
  block(x+s*w*.25,y,z+h/2,.27,.31,hypot(w*.5,h)+.24,iv,-s*atan2(w*.5,h),-pi/2)
 tri(point(x-w*.5,y,z),point(x,y,z+h),point(x+w*.5,y,z),col)
def dormer(x,y,z,c,paint,big=False):
 w=6.7 if big else 2.65
 block(x,y-2.16,z+.87,w,4.4,1.83,'f8e6bd')
 if not big:roof(x,y-2.16,z+1.78,w+.28,4.4,.97,c,True,False)
 if big:
  window(x,y+.261,z+.13,1.62,1.31,paint,False)
  for s in [-1,1]:window(x+s*2.04,y+.24,z+.13,1.39,1.31,paint)
  block(x,y+.27,z+1.647,w+.12,.26,.14,paint)
 else:window(x,y+.04,z+.2,1.49,1.32,paint)
def house(f):
 a=f['properties'];i=a['id']
 primary=a.get('street')=='站前街'
 hero=primary or i in (419,462,2082,2087,2088)
 base,n,h,total,_=data['房子高度'][str(i)]
 for part,b in enumerate(a['parts']):
  x,y,w,d,ang,typ,c=b.values()
  if not hero and not near(x,y,96):continue
  if 'door' in a and a['door'] and (a['door'][1]-y)*cos(ang)-(a['door'][0]-x)*sin(ang)<0:ang+=pi
  if i==2082:
   w,d=d,w;ang=pi/2
  if i==419:ang-=pi/2
  delta=max(0,max(H(x+q*(w*abs(cos(ang))+d*abs(sin(ang)))/2) for q in [-1,0,1])+.192-base)
  ground=base+delta if hero else H(x)+.12
  eave=h
  if i==2082 and part:eave+=.54
  origin(x,y,ground,ang,'house'+str(i) if hero else 'town')
  facade=pick(['efc89f','f6dfb9','e7ba91','eed8b9','ffe8c3','eed0a1']) if i!=439 else 'feeac7'
  if primary:facade=styles[a['number']][0]
  if hero:
   if i==2082 and part==0:
    origin(x-1.576,y,ground,ang,'house2082')
    plan(i,a,w,16.152,h,n,facade)
   elif i!=2082:
    dx=(a['door'][0]-x)*C+(a['door'][1]-y)*S
    plan(i,a,w,d,h,n,facade,dx)
   origin(x,y,ground,ang,'house'+str(i))
  else:block(0,0,eave/2-1.61,w,d,eave+3.22,facade)
  block(0,0,-1.17,w+.15,d+.14,2.29,'b49778')
  if primary:
   for k in range(1,8):block(0,d/2+.09,-k*.29,w+.081,.031,.022,'997d66')
  for side in [-1,1]:
   block(0,side*d/2,eave-.293,w+.24,.25,.172,iv)
   block(side*w/2,0,eave-.293,.25,d+.25,.172,iv)
  r=total-h
  if hero:meta['houses'].append(dict(id=i,street=a.get('street'),number=a.get('number'),name=a.get('name'),source=b,base=base,level=ground,door=a.get('door')))
  if i==419:
   for j in range(4):
    origin(x,y,ground,ang+pi*j/2,'house419')
    for k in [-1,1]:
     block(k*5.18,5.54,3,.47,.43,6.22,iv)
     window(k*3.6,5.5,1.3,1.43,3.73,wood,True)
    if j==0:clock(0,5.6,4.27,1.21)
    else:clock(0,5.6,3.54,2.14)
    if j!=0:towerdetail(eave)
   origin(x,y,ground,ang,'house419')
   for zz,sz,hh,cc in [(5.95,11.73,.25,'b07b4c'),(6.14,12.12,.16,iv),(6.32,12.31,.24,trim)]:
    block(0,0,zz,sz,sz,hh,cc)
   origin(x,y,ground,ang+pi/4,'house419')
   for j in range(7):
    pole(0,0,eave+.41+j*.95,8.96-j*1.09,.98,'537f73',7.79-j*1.09,4)
   pole(0,0,eave+7.04,1.33,.68,gold,.63,4)
   pole(0,0,eave+7.68,.11,1.38,gold)
   orb(0,0,eave+7.92,.51,gold)
   continue
  roof(0,0,eave,w,d,r,c,typ=='hip',hero,a.get('number',0) if primary else 0)
  if not hero:
   if near(x,y,52):
    backdetail(w,d,eave,ang,x,y,ground)
    continue
   for side in [-1,1]:
    for k in range(min(6,int(w/3))):
     block((k+.5-min(6,int(w/3))*.5)*2.95,side*(d/2+.04),2.42,1.43,.11,2.45,'819792')
   continue
  if primary:
   paint=styles[a['number']][1]
   skyline(a['number'],w,d,eave,r,c)
   signature(w,d,eave,r,a['number'],c)
   if typ=='gable':
    motif,sign,bays=styles[a['number']][3:]
    for u in [(k-(bays-1)*.5)*w*.64/max(1,bays-1) for k in range(bays)]:
     if motif=='florist' and abs(u)<5:continue
     if motif in ('stud','post','bay','watch','joiner','studio','belvedere','tailor') and abs(u-sign*.29*w)<.247*w:continue
     if motif in ('watch','belvedere','barber','bay') and abs(u+.334*w*(sign or -1))<.13*w:continue
     t=2.78/(d*.5+.46)
     u0=a['number']
     sill=r*(t+(-.147 if u0 in [1,7,16,21,24,28] else .134 if u0 in [3,10,14,19,22,25] else 0)*sin(pi*t))-.071
     block(u,d/2-2.32,eave+.5*sill,2.638,.205,sill+.02,'ebd7b2')
     dormer(u,d/2-2.32,eave+sill,c,paint,False)
   block(w*.31,-1.84,eave+(r+1.04)/2,1.29,1.08,r+1.04,'ba775c')
   block(w*.31,-1.84,eave+r+1.04,1.58,1.36,.35,iv)
  if primary or i in (2087,2088,462):
   num=lot_of(i,a);paint=styles[num][1]
   origin(x,y,ground,ang+pi,'house'+str(i))
   for v in range(n):
    bays=max(3,round(w/(2.69+.478*(num%4))))
    for j in range(bays):
     u=(j+.5-bays/2)*w/bays
     window(u,d/2,.745+v*3,min(1.875,w/bays-.492),1.867,paint,(num+j)%3==1)
     if v and j%3==1:flowerbox(u,d/2+.283,v*3+.582,1.822,paint)
   for side in [-1,1]:
    origin(x,y,ground,ang+pi*.5*side,'house'+str(i))
    for k in [-2,-1,0,1,2]:
     window(k*d*.18,w/2,1.2,1.54,2.08,paint,True)
     for row in range(1,n):window(k*d*.18,w/2,1.14+row*2.84,1.51,1.719,paint)
    for s in [-1,1]:
     block(s*(d/2-.3),w/2+.149,eave*.5,.474,.31,eave,'efd0a6')
     pole(s*(d/2-.67),w/2+.204,0,.067,eave,'527878')
    if typ!='hip':window(0,w/2+.49,eave+1,2.44,2.7,wood,True)
  elif i==2082:
   facade_station(w,d,eave,c,part)
   for k in range(-int(w/8),int(w/8)+1):
    u=4*k
    if (not part and abs(u)<9) or (part and not u):continue
    window(u,d/2,.17,2.79,4.4,trim,True)
    pole(u-1.86,d/2+2.7,0,.124,3.18,trim)
   block(0,d/2+1.58,3.21,w+.31,3.76,.18,trim,-.083)
   block(0,d/2+3.4,3.09,w+.36,.145,.21,gold)
   for s in [-1,1]:
    if not part:
     for t in [12,20,28]:
      block(s*t,d/2+.196,5.003,5.2,.215,.664,'e6bb80')
      for u in [-1,0,1]:block(s*t+1.5*u,d/2+.34,5,.994,.136,.467,'728c7d')
    else:
     block(s*7.62,d/2+.19,3.11,.634,.51,6.24,iv)
     lantern(s*6.32,d/2+.27,4.86)
   if part:
    block(0,d/2+.19,5.39,10,.38,1.33,trim)
    label(0,d/2+.44,5.38,'小  叶  车  站',1.14)
    clock(0,d/2+.6,7.75,1.27)
for f in data['房子']:house(f)
print('frontages',len(meta['houses']),sum(map(len,groups.values())),flush=True)


# Intersect each material with each longitudinal grade segment so long triangles
# cannot bridge a change of slope. Keep the map's original junction outlines.
def ground(x,y,z):return (x-OX,y-OY,H(x)+z-OH)
def patch(g,col,h,layer,edge=False):
 if g.is_empty:return
 for k in shp.get_parts(shp.constrained_delaunay_triangles(g)):
  a,b,c=list(k.exterior.coords)[:3]
  if not k.exterior.is_ccw:b,c=c,b
  tri(ground(*a,h),ground(*b,h),ground(*c,h),col)
 if edge:
  for p in shp.get_parts(g):
   if p.geom_type!='Polygon':continue
   for a,b in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
    if a[0]==b[0] and a[0] in xs:continue
    quad(ground(*a,h),ground(*b,h),ground(*b,-.09),ground(*a,-.09),'c9b898')
materials=defaultdict(list)
for f in data['路面']:materials[f['properties']['material']].append(shape(f['geometry']))
for f in data['地块']:
 k=f['properties']['kind']
 if k in ('water','plaza','court','walk','parking','asphalt','garden','track','lawn','park','pkwalk'):
  materials[k].append(shape(f['geometry']))
groundcolors={'柏油（大街）':('849898',0,'asphalt'),'巷子':('b4bab0',-.016,'street'),'人行道石板':('efdfc6',.13,'pave'),'步道红砖':('d4a089',.092,'pave'),'water':('70b1b1',-.063,'stream'),'plaza':('eddbbf',.058,'pave'),'court':('dbceaf',-.034,'street'),'walk':('dbbb93',.032,'pave'),'parking':('abb4a8',-.048,'street'),'asphalt':('87999a',-.021,'street'),'garden':('b1c687',-.081,'street'),'track':('afa18d',-.026,'street'),'lawn':('bfcf92',-.076,'street'),'park':('a3bc81',-.079,'street'),'pkwalk':('e4c598',-.052,'street')}
cuts=[8050,*xs,9450]
for lo,hi in zip(cuts,cuts[1:]):
 origin(lo,7110,0,0,'lawn')
 quad(ground(lo,6840,-.11),ground(hi,6840,-.11),ground(hi,7360,-.11),ground(lo,7360,-.11),'c3d39f')
for k,geos in materials.items():
 col,z,layer=groundcolors[k]
 g=shp.union_all(geos)
 for lo,hi in zip(cuts,cuts[1:]):
  if hi<g.bounds[0] or lo>g.bounds[2]:continue
  for ya in range(6900,7300,100):
   origin(lo,ya,0,0,layer)
   patch(g.intersection(rectangle(lo,ya,hi,ya+100)),col,z,layer,k=='人行道石板')
def paintmark(x,y,w,d,col='f6edcf',z=.021):
 a=[point(x+u*w/2,y+v*d/2,0) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 quad(*[(u,v,H(u+OX)-OH+z) for u,v,_ in a],col)
zebra=[q for q in data['过马路设施']['斑马线'] if q['路']=='站前街']
for q in zebra:
 x,y=q['x'],q['y'];origin(x,y,H(x),slope(x))
 for side in [-1,1]:
  for j in range(8):paintmark(0,(j*.9+.94)*side,3.58,.46)
  paintmark(-2.65*side,4*side,.23,7.46)
 block(0,0,.117,3.65,.78,.18,'ead5a9')
 for j in [-1,1]:
  pole(1.48*j,0,.12,.094,.82,trim)
  pole(1.48*j,0,.78,.11,.15,gold)
  if q.get('红绿灯'):
   pole(j*2.55,j*8.45,0,.085,3.6,trim)
   block(j*2.55,j*8.45,3.22,.38,.37,1.02,trim)
   orb(j*2.55,j*8.45+.18,2.94,.112,'78d185')
for x in range(8215,9283,6):
 origin(x,Y(x),H(x),slope(x))
 if min(abs(q['x']-x) for q in zebra)>4.62:paintmark(0,0,2.61,.14)
for f in data['桥和隧道']:
 a,b=f['geometry']['coordinates'][0],f['geometry']['coordinates'][-1]
 x=(a[0]+b[0])/2
 if abs(a[1]-Y(x))>2:continue
 origin(x,Y(x),H(x),slope(x))
 for side in [-1,1]:
  for j in range(-6,7):
   block(j,10.76*side,.56,.13,.17,1.02,trim)
   if j%3==0:
    block(j,10.76*side,.55,.39,.41,1.27,'cda87b')
    block(j,10.76*side,1.24,.48,.52,.132,iv)
  for z in [.35,.99]:block(0,10.76*side,z,12.66,.16,.13,trim)
for f in data['线状物']:
 k=f['properties']['kind']
 p=f['geometry']['coordinates']
 for (x,y),(u,v) in zip(p,p[1:]):
  if not near(x,y,75):continue
  length=hypot(u-x,v-y)
  origin((x+u)/2,(y+v)/2,H((x+u)/2),atan2(v-y,u-x))
  if k=='hedge':
   block(0,0,.43,length,.51,1.17,'81a365')
   block(0,0,1.036,length,.405,.094,'9db672')
  elif k=='lowwall':
   block(0,0,.27,length,.31,.89,'cca484')
   block(0,0,.745,length,.39,.11,iv)
  elif k=='fence':
   for z in [.39,.83]:block(0,0,z,length,.1,.125,'b6885d')
   for j in range(int(length/2)+1):block(j*2-length*.5,0,.38,.154,.16,1.24,wood)
for f in data['小物件']:
 p=f['properties'];k=p['kind'];x,y=f['geometry']['coordinates'][:2]
 if not near(x,y,89):continue
 if k in ('lamp','round','pine','sakura','birch','orange_t','ginkgo','redmaple'):
  for rec in meta['spaces']:
   ang=rec['yaw'];v=x-OX-rec['x'];u=y-OY-rec['z']
   across=v*cos(ang)-u*sin(ang)-rec['door']
   distance=v*sin(ang)+u*cos(ang)-rec['depth']/2
   if 0<distance<max(3.8,rec['approach']+.8) and abs(across)<2.56:
    shift=math.copysign(min(rec['width']*.5-1.36,10.324) if k!='lamp' else 2.684,across)-across
    x+=shift*cos(ang);y-=shift*sin(ang)
    break
 a=p['angle'];h=H(x)+.135
 origin(x,y,h,a,'props')
 if k=='bs_town':prop('shelter',x,y,h,a+pi/2,.91)
 if k=='grate':prop('drain',x,y,H(x)+.038,a+pi/2)
 if k=='tactile' and abs(y-Y(x))<12:
  block(0,0,.011,1.37,.61,.046,'dab771')
  for j in range(8):block((j-3.5)*.16,0,.04,.061,.46,.028,'f5d796')
 if k=='lamp':
  pole(0,0,0,.185,.36,trim,.156)
  pole(0,0,.3,.087,3.55,'3a635e',.056)
  pole(0,0,3.39,.13,.16,gold)
  pole(0,0,3.76,.17,.52,'fff2bc',.31,6)
  pole(0,0,4.28,.395,.26,trim,.068,6)
  orb(0,0,4.57,.09,gold)
 if k=='busbox':
  for s in [-1,1]:
   for j in range(9):paintmark(-6+j*1.5,1.46*s,.96,.095,'f5d58c')
   paintmark(6.64*s,0,.121,3,'f5d58c')
 if k=='cafesign':
  for s in [-1,1]:block(s*.51,0,.92,.107,.23,2.1,wood)
  block(0,0,1.24,1.36,.21,1.32,wood)
  block(0,.11,1.24,1.195,.032,1.14,trim)
  leaf(0,.15,1.39,.33)
  label(0,.15,.95,'Little Leaf',.18)
 if k in ('round','pine','sakura','birch','orange_t','ginkgo','redmaple'):shrub(x,y,p['scale'],k)
 if k=='pottedtree':
  pole(0,0,0,.32,.67,'b37251',.48)
  pole(0,0,.58,.51,.14,'d99b72')
  pole(0,0,.69,.086,1.29,wood)
  orb(0,0,2.1,.82,pick(['93ae66','769d63','a1b876']),1,1.17,8)
 if k in ('flowerbed','blooms','bush','greens') and near(x,y,49):
  if k in ('bush','greens'):orb(0,0,.43,.65,'92ae6b',.88,.87)
  else:flowerbox(0,0,.23,1.63)
 if k=='bench':
  for s in [-1,1]:
   block(.86*s,0,.23,.11,.52,.46,trim)
   block(.86*s,-.31,.61,.09,.09,.8,trim)
  for j in range(3):
   block(0,-.26+j*.209,.5,2.19,.186,.095,'c78c58')
   block(0,-.29,.64+j*.166,2.19,.11,.148,'ce9665')
 if k=='mapboard':
  for s in [-1,1]:block(s*.87,0,1.14,.106,.14,2.28,wood)
  block(0,0,1.72,1.95,.164,1.23,trim)
  block(0,0,1.72,1.65,.181,1.03,iv)
  block(0,0,2.36,2.2,.48,.14,wood)
 if k in ('rtable','cafeset'):
  ground_at_table=H(x)+.073
  if k=='rtable':
   pole(0,0,0,.41,.096,trim,.14)
   pole(0,0,0,.083,.84,trim)
   pole(0,0,.84,.796,.131,'d6a26d',None,18)
  else:prop('oak_table',x,y,ground_at_table,a,1.58)
  for side in [-1,1]:
   tx=x+cos(a)*side*1.13;ty=y+sin(a)*side*1.13
   prop('oak_chair',tx,ty,H(tx)+.071,a+side*pi/2,1.58)
  if k=='cafeset':
   pole(0,0,.92,.038,1.95,iv)
   for j in range(12):
    a1=pi*j/6;a2=a1+pi/6
    tri(point(0,0,3.21),point(1.62*cos(a1),1.62*sin(a1),2.57),point(1.62*cos(a2),1.62*sin(a2),2.57),iv if j%2 else 'cc784a')
   orb(0,0,3.215,.085,wood)
 if k=='planter':flowerbox(0,0,.25,2.22)
 if k=='bin':
  pole(0,0,0,.29,.92,'4d796d',.36)
  pole(0,0,.88,.38,.094,wood)
 if k=='letterbox':
  pole(0,0,0,.33,1.52,'b35742')
  pole(0,0,1.52,.43,.26,'d96c4c',.14)
  block(0,.333,1.2,.32,.06,.094,dark)
 if k=='clockf':
  pole(0,0,0,.125,3.57,trim)
  clock(0,.14,3.53,.63)
print('all',sum(map(len,groups.values())),len(meta['props']),flush=True)


out=Path('game/station')
out.mkdir(exist_ok=True)
def pack(filename,items):
 f=io.BytesIO()
 def n(i):f.write(struct.pack('<I',i))
 n(len(items))
 for key,values in items.items():
  if filename!='willow':
   g=np.asarray(values,dtype='f')
   pts=g[:,:3,:]
   nor=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
   nor/=np.maximum(1e-9,np.linalg.norm(nor,axis=1)[:,None])
   a=np.column_stack([pts.reshape(-1,3),np.repeat(nor,3,axis=0),np.repeat(g[:,3,:]/255,3,axis=0)])
  else:
   a=items[key]
   if key=='drain':
    q=a.reshape(-1,3,9);a=q[q[:,:,1].mean(1)<-57.9].reshape(-1,9)
    a[:,:2]-=(a[:,:2].min(0)+a[:,:2].max(0))/2
   if '_w' in key or '_body' in key:
    pos=[0,0,0]
    if '_w' in key:
     p=(a[:,:3].min(0)+a[:,:3].max(0))/2
     a[:,:3]-=p
     pos=p[[0,2,1]].tolist()
    meta['vehicles'][key]=pos
  a=np.ascontiguousarray(a,dtype='<f4')
  assert np.isfinite(a).all()
  _,idx,indices=np.unique(a.view('V36').ravel(),return_index=True,return_inverse=True)
  v=a[idx]
  k=key.encode();n(len(k));f.write(k);n(len(v));n(indices.size)
  f.write(v[:,[0,2,1]].tobytes());f.write(v[:,[3,5,4]].tobytes())
  f.write(np.column_stack([v[:,6:],np.ones(len(v),'f')]).tobytes())
  f.write(indices.astype('<i4').tobytes())
 b=f.getvalue()
 (out/(filename+'.bin')).write_bytes(struct.pack('<I',len(b))+zlib.compress(b,3))
 print(filename,len(items),len(b),flush=True)
if '--reuse' in sys.argv and (out/'street.json').exists():
 meta['vehicles']=json.loads((out/'street.json').read_bytes())['vehicles']
else:pack('willow',dict(np.load(root/'transport.npz')))
for bank in ['street','rooms']:
 pack(bank,{k:v for k,v in groups.items() if v and (bank=='rooms')==k.startswith(('kit_','inside_'))})
meta['blender']=json.loads((root/'transport.json').read_bytes())
(out/'street.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding='utf8')
