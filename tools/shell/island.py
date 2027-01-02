"""Compile the Shell Island survey to metre-scale Godot surfaces and collision."""
import math,io,json,sys,struct,zlib,random,hashlib
from pathlib import Path
from zipfile import ZipFile
from math import sin,cos,pi,atan2,hypot,sqrt
from collections import defaultdict
from functools import lru_cache
import shapely as sh
from shapely.geometry import shape,Point,Polygon,LineString,box
from shapely.affinity import rotate,translate
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates,gaussian_filter,distance_transform_edt
root=Path(__file__).resolve().parents[2]
dest=Path(sys.argv[2]) if len(sys.argv)>2 else root/'game/shell'
src=Path(sys.argv[1])
from survey import load
atlas = load(src) if src.suffix=='.xz' else None
if atlas is None:survey_zip=ZipFile(src)
def data(k):
 if atlas is not None:return atlas[k]
 return json.loads(survey_zip.read('贝壳岛3D资料/'+k))
def items(k):
 return data(k+'.geojson')['features']
def raw_features(k):
 for g in items(k):yield g['properties'],shape(g['geometry'])
from frontage import residential_survey
features=residential_survey(raw_features)
def chunk(fp):
 n,b=struct.unpack('<II',fp.read(8));return zlib.decompress(fp.read(b))
if atlas is not None:
 H=atlas['高度图_16位.png']
else:
 with (root/'game/terrain/archipelago.bin').open('rb') as fp:
  world=json.loads(chunk(fp));H=np.frombuffer(chunk(fp),'<f4').reshape(2934,4668)
levels={v[0]:v for v in data('房子高度.json')['房子']}
houses=list(features('房子'))
original_doors={p['id']:p['door'][:] for p,g in houses if 'door' in p}
offsets={} if atlas is not None else {12155:.63,12167:-.63,12162:0.,12166:-2.24}
for i,(p,g) in enumerate(houses):
 dx=offsets.get(p['id'],0)
 if not dx:continue
 for part in p['parts']:part['x']+=dx
 p['door'][0]+=dx
 houses[i]=p,translate(g,dx,0)
assert len(houses)==len(levels)==76
ox,oz=5457,15711
W,D=738,612
zz,xx=np.mgrid[oz:oz+D+1,ox:ox+W+1]
surface=map_coordinates(H,[(zz-3)/6,(xx-3)/6],order=1)
# A fine surface bridges between survey posts, exact platform levels and entries.
def local(poly,r):
 x,y,u,v=poly.bounds
 return np.s_[max(0,int(y-oz)-r):min(D+1,int(v-oz)+r+2),max(0,int(x-ox)-r):min(W+1,int(u-ox)+r+2)]
def grade(poly,h,r=3.6,apron=.54):
 s=local(poly,7)
 d=sh.distance(sh.points(xx[s],zz[s]),poly)
 t=np.clip(1-(d-apron)/r,0,1)
 surface[s]+=t*t*(3-2*t)*(h-surface[s])
def ground(x,y):
 i,j=int(x-ox),int(y-oz)
 if not (0<=i<W and 0<=j<D):return 0.
 a,b=x-ox-i,y-oz-j
 return float((1-a)*(1-b)*surface[j,i]+a*(1-b)*surface[j,i+1]+(1-a)*b*surface[j+1,i]+a*b*surface[j+1,i+1])
for p,g in houses:grade(g,levels[p['id']][1]-.105)
R=5
mask=Image.new('RGB',(W*R,D*R))
draw=ImageDraw.Draw(mask)
def xy(q):return [(round((x-ox)*R),round((y-oz)*R)) for x,y,*_ in q]
def paint(poly,col):
 for g in sh.get_parts(poly):
  if g.geom_type!='Polygon':continue
  draw.polygon(xy(g.exterior.coords),fill=col)
  for hole in g.interiors:draw.polygon(xy(hole.coords),fill=(0,0,0))
for p,g in features('地块'):
 k=p['kind']
 if k in ['sandlot','parking','court']:paint(g,(82,0,0))
 if k=='sandp':paint(g,(41,0,246))
 if k=='park':paint(g,(0,130,0))
 if k=='reef':paint(g,(0,0,100))
# Feather soft sand around yards before painting public paths.
soil=np.asarray(mask).copy()
zone=soil[:,:,0]==82
mix=gaussian_filter(zone.astype('f'),1.72)
soil[:,:,0]=np.where(zone|(soil[:,:,0]==0),np.rint(82*mix),soil[:,:,0])
mask=Image.fromarray(soil)
draw=ImageDraw.Draw(mask)
del soil,mix,zone
for p,g in features('地块'):
 if p['kind'] in ('pkisle','parking','pkwalk','gravelc'):paint(g,(136,0,0))
from frontage import plan,cuts,routes
pieces,carriage,footway,retired=plan(features,sh.MultiPoint(list(original_doors.values())))
# Keep the local shore continuous across 6 m grid lines. Lock the whole
# road corridor, pads and houses, and leave the shared height image alone.
protected=sh.union_all([carriage,footway]+[g for p,g in houses])
shore=surface.copy()
smooth=gaussian_filter(shore,2.75)
for cx,cz,radius in [(5732,15855,32),(5957,15832,28),(5779,15826,20),(5773,15806,15)]:
 sl=local(Point(cx,cz),radius)
 X,Z=xx[sl],zz[sl]
 dist=sh.distance(sh.points(X,Z),protected)
 def fade(v):
  v=np.clip(v,0.,1.)
  return v*v*(3-2*v)
 t=fade((radius-np.hypot(X-cx,Z-cz))/8)*fade((dist-.9)/3.8)*fade((4.-abs(shore[sl]))/2.1)
 if cx==5773:
  # Keep the hard landing and adjacent road profile exactly as surveyed.
  t*=fade((15810.-Z)/3.)*fade((5782.-X)/4.)
 du=.98*np.cos(.31*X+.13*Z)+.56*np.sin(.67*Z-.24*X)
 dv=1.16*np.sin(.4*X+.17*Z)+.62*np.cos(.31*Z-.7*X)
 delta=t*(map_coordinates(smooth,[Z-oz+dv,X-ox+du],order=1)-shore[sl])
 if cx==5773:
  # Apply after grading so smoothing the pier cannot affect the lane mesh.
  strand_slice,strand_delta=sl,delta
 else:
  surface[sl]+=delta
# The stone landing runs all the way to the two piers.
from frontage import grocery_landing
storefront=grocery_landing()
footway=footway.union(storefront.difference(carriage))
pieces=[(p,footway if p['material']=='人行道石板' else g) for p,g in pieces]
entries,crosscuts,probes=cuts(features,carriage)
service=next(g.buffer(0) for p,g in features('地块') if p['kind']=='dve')
entries=entries.union(service.buffer(.03).intersection(footway))
def paving():
 for p,g in pieces:
  if offsets and p['material']=='步道红砖' and g.distance(Point(5823.3,15812.5))<.04 and g.area<3.:
   g=translate(g,offsets[12166],0).difference(next(b for a,b in houses if a['id']==12166))
  yield p,g
for p,g in paving():
 m=p['material']
 paint(g, (255,0,0) if m=='柏油' else (210,0,0) if m in ['人行道石板','石砖'] else (154,0,0))
for p,g in features('小物件'):
 if p['kind'].startswith('coral_'):
  x,y=xy(g.coords)[0];r=R*(1.1+p['scale'])
  draw.ellipse([x-r,y-r,x+r,y+r],fill=(0,0,215))
rng=random.Random(740)
pick=rng.choice
U=rng.uniform
tau=2*pi
tan='d8ab73';cream='fff1cc';timber='8b5137';dark='59342c';pine='38685c';gold='f2ad50';blue='418791';leaf='79983c';red='ce6045'
from mesh import Frame, groups, collision, shade, rgb, emit
from ownership import Owners
from streets import bake
bake(features,paving,emit,dest,entries,crosscuts)

def worldpoly(f,g):return translate(rotate(g,f.a,(0,0),use_radians=True),f.x,f.y)
def localpoly(f,g):return rotate(translate(g,-f.x,-f.y),-f.a,(0,0),use_radians=True)
# Separate detail random stream keeps surveyed trees and interior generation fixed.
detail=random.Random(41)
def blossom(f,x,y,z,r,col):
 for j in range(5):
  a=j*tau/5
  u,v=cos(a)*r,sin(a)*r
  f.q((x,y,z),(x+.51*u-.35*v,y-.17*r,z+.51*v+.35*u),(x+u,y+.14*r,z+v),(x+.51*u+.35*v,y-.17*r,z+.51*v-.35*u),col)
 f.tri((x-.25*r,y+.084*r,z-.22*r),(x+.25*r,y+.084*r,z-.19*r),(x,y+.16*r,z+.26*r),gold)
def blade(g,base,angle,reach,rise,width,arch,color,roll=0.):
 # Cupped leaf with a cambered midrib. Tip and petiole meet at the same points.
 x,y,z=base;c,s=cos(angle),sin(angle)
 def point(t,side=0):
  b=width*side*(.86 if t>.61 else 1)
  skew=roll*width*4*t*(1-t)
  return x+c*t*reach-s*(b+skew),y+s*t*reach+c*(b+skew),z+t*rise+arch*4*t*(1-t)+roll*b-.29*abs(b)
 a=point(.36);b=point(.69);tip=point(1)
 for sign in [-1,1]:
  u=point(.36,sign);v=point(.69,sign)
  hue=shade(color,1+sign*.065)
  g.tri(base,u,a,shade(hue,.88))
  g.q(a,u,v,b,hue)
  g.tri(b,v,tip,shade(hue,1.08))
def bloom(f,x,y,z,r,col,angle):
 # Cup-shaped blossoms face outwards, tilted toward the light.
 c,s=cos(angle),sin(angle)
 def petal(t,d,h):
  u,v=cos(t)*r*d,sin(t)*r*d
  return (x+c*u-s*(h*r-.62*v),y+s*u+c*(h*r-.62*v),z+.78*v+.63*h*r)
 for i in range(5):
  t=tau*i/5+angle
  a,b=petal(t-.54,.67,.28),petal(t+.54,.67,.28)
  p=(x,y,z)
  f.tri(p,a,b,shade(col,.91))
  f.q(a,petal(t-.25,1,.37),petal(t+.25,1,.37),b,col)
 for i in range(5):f.tri(petal(i*tau/5,.26,.22),petal((i+1)*tau/5,.26,.22),petal(0,0,.43),'ffbd49')
def plume(g,x,y,z,w,ht,col,phase):
 for i in range(8):
  a=phase+i*2.4;u=(i+.5)/8
  blade(g,(x,y,z),a,w*(1.12-u*.69),ht*(.13+.97*u+.14*sin(i*4+phase)),w*(.108+.035*cos(i)),ht*(.27-.1*u),shade(col,.81+.31*u+.08*sin(i*5.42)),.32*cos(a))
def vine(g,x,y,z,length,col,seed):
 rr=random.Random(seed*13+x)
 p=(x,y,z)
 for j in range(max(2,int(length/.083))):
  v=(j+1)*.083
  q=(x+.063*(sin(v*7+seed)-sin(seed)),y+.051*sin(v*4),z-v)
  g.rod(p,q,.009,'59702d',.007,3)
  k=.88-.33*(v/length)+rr.uniform(.04,.38)
  blade(g,q,(.21 if j%2 else 2.92)+rr.uniform(-.64,.48),.158*k,-.108*k,.066*k,.048*k,rr.choice(['568443','79983b','94b74d']),rr.uniform(-.62,.65))
  if rr.random()<.29:bloom(g,q[0],q[1]+.03,q[2],.072*k,col,rr.uniform(-.7,.7))
  p=q
def bed(f,x,y,z,r,c,seed,flowers=True):
 rr=random.Random(seed)
 palette=rr.choice([('326446','549258','8fb74f'),('416942','668c39','98b641'),('376652','538959','8bbc7c')])
 for j in range(12):
  a=j*2.4+seed;v=j/12
  u=r*rr.uniform(.23,.54)
  p=(x+cos(a)*u,y+sin(a)*u,z)
  blade(f,p,a+rr.uniform(-.49,.49),r*(1.22-.74*v),r*(v*1.56-.18),r*rr.uniform(.158,.294),r*(.5-.23*v),palette[j//4],rr.uniform(-.45,.45))
 if flowers:
  for j in range(rr.randint(3,5)):
   a=seed+2.4*j;v=r*rr.uniform(.49,1.07)
   p=(x+.17*v*cos(a),y+.17*v*sin(a),z)
   q=(x+v*cos(a),y+v*sin(a),z+r*rr.uniform(1.,1.81))
   m=tuple((b+e)*.5 for b,e in zip(p,q))
   f.rod(p,q,.042*r,palette[0],.023*r,3)
   blade(f,m,a+1.09,.68*r,.21*r,.177*r,.172*r,palette[1])
   bloom(f,*q,r*rr.uniform(.285,.459),c if j!=3 else cream,rr.uniform(-1.22,1.22))
def arbor(g,x,y,z,k):
 for i in range(3):
  a=i*2.4+k
  q=(x+.194*cos(a),y+.21*sin(a),z+.08*sin(a))
  g.rod((x,y,z-.05),q,.018,'756037',.008,4)
  for j in range(4):
   t=a+j*1.66
   blade(g,q,t,.185+.063*sin(t+k),.119*cos(t*3),.088,.093,['457449','739c43','96b548','68913a'][j],.36*sin(t))
def trim(g,L,h,paint,idx):
 if L<1.3:return
 # Fascia, inset shadow line and projecting rafter tails.
 g.b(L/2,.127,h-.224,L,.196,.124,'84563d')
 g.b(L/2,.196,h-.283,L,.091,.042,tan)
 g.b(L/2,.275,h-.084,L,.58,.159,timber)
 g.b(L/2,.537,h-.116,L,.075,.084,shade(paint,1.1))
 for side in [-1,1]:
  x=L-.121 if side>0 else .121
  g.b(x,.122,h*.5,.153,.13,h-.13,timber)
  for z in [.21,.58,h-.408]:g.b(x,.146,z,.201,.16,.091,tan)

def pot(f,x,y,h,r,c,flowers=True):
 f.rod((x,y,h),(x,y,h+r*1.6),r*.68,'b65b39',r,9)
 f.rod((x,y,h+r*1.5),(x,y,h+r*1.8),r*1.1,'df9260',r,9)
 f.rod((x,y,h+r*1.77),(x,y,h+r*1.82),r*.975,'563731',n=10)
 f.rod((x,y,h+r*1.31),(x,y,h+r*1.415),r*.975,'f3c487',n=10)
 bed(f,x,y,h+1.815*r,r,c,x*321+31*y+f.x,flowers)
def lamp(f,x,y,z,r=.17):
 f.rod((x,y,z-r),(x,y,z+r),r,'ffdf87',r*.87,8)
 f.rod((x,y,z+r),(x,y,z+1.74*r),r*1.32,dark,.045,8)
 f.rod((x,y,z-1.3*r),(x,y,z-r),r*.87,timber,r*1.05,8)
 for a in range(4):f.rod((x+cos(a*pi/2)*r,y+sin(a*pi/2)*r,z-r),(x+cos(a*pi/2)*r,y+sin(a*pi/2)*r,z+r),.015,dark,n=4)


# Eaves are built in overlapping courses with a dipped profile and raised hips.
def roof(f,w,d,h,r,kind,col):
 w+=1.24;d+=1.24
 if kind=='cone':
  n=26
  def ring(t):
   return [((w/2)*(1-t)*cos(i*tau/n),(d/2)*(1-t)*sin(i*tau/n),h+r*(t*.71+.29*t*t)) for i in range(n)]
 else:
  rx=1 if kind=='gable' else max(.015,(w-d)/w)
  ry=.012 if kind=='gable' else max(.015,(d-w)/d)
  def ring(t):
   return [(x*w*.5*(1-t+rx*t),y*d*.5*(1-t+ry*t),h+r*(t*.79+.21*t*t)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  n=4
 if kind=='thatch':
  f=f.sub(0,0,key='Thatch_'+f.key)
  # Keep the existing per-address stream for the room generator.
  count=max(5,int(r*3.4))
  for i in range(count):
   row=ring(i/count)
   for j in range(n):
    a,b=row[j-1],row[j]
    U(.959,1.034)
    if i<8:
     for _ in range(max(1,int(hypot(a[0]-b[0],a[1]-b[1])/.39))):
      U(.05,.23);U(.88,1.14)
  return fronts.thatch(f,ring,r,col)
 e=ring(0)
 if kind!='cone':f.q(*reversed(e),timber)
 for j in range(n):
  f.rod(e[j-1],e[j],.111,dark,n=6)
  if kind!='cone':
   f.rod(e[j-1],ring(.54)[j-1],.139,shade(col,1.14))
   f.rod(ring(.54)[j-1],ring(1)[j-1],.128,shade(col,1.14))
 if kind=='gable':
  for j in [1,3]:f.tri(e[j],e[j+1 if j==1 else 0],ring(1)[j],tan)
 count=max(5,int(r*3.4)) if kind!='cone' else 15
 for i in range(count):
  lo=ring(i/count);hi=ring((i+1.03)/count)
  for j in range(n):
   if kind=='gable' and j%2==0:continue
   a,b,c,d1=lo[j-1],lo[j],hi[j],hi[j-1]
   g=shade(col,(.835+.217*i/count)*U(.959,1.034))
   f.q(a,b,c,d1,g)
   def lower(p):return p[0],p[1],p[2]-.059
   f.q(a,lower(a),lower(b),b,shade(g,.72))
   if kind=='cone' or i>7:continue
   splits=max(1,int(hypot(a[0]-b[0],a[1]-b[1])/.39))
   def lerp(a,b,t):return tuple(i+(j-i)*t for i,j in zip(a,b))
   for k in range(splits):
    t=(k+.24*(i%2))/splits
    u,v=lerp(a,b,t),lerp(d1,c,t)
    f.rod(u,v,.032,shade(g,U(1.01,1.19)),n=4)
 if kind!='cone':
  top=ring(1)
  f.rod(top[0],top[2],.15,shade(col,1.19))
  f.q(*top,col)
 else:
  f.rod((0,0,h+r-.42),(0,0,h+r),.23,gold,.085,10)
  for i in range(0,n,2):f.rod(e[i],ring(.52)[i],.046,shade(col,1.23),n=5);f.rod(ring(.52)[i],(0,0,h+r),.045,shade(col,1.2),n=5)

def opening(f,w,h,paint,plaster,accent,bay):
 sill,head=.97,2.46
 f.b(0,0,sill/2,w,.16,sill,plaster,True)
 if f.key=='H2023':
  f.b(0,0,(head+3.652)/2,w,.16,3.652-head,plaster,True)
  f.b(0,0,(5.61+h)/2,w,.16,h-5.61,plaster,True)
 else:f.b(0,0,(head+h)/2,w,.16,h-head,plaster,True)
 f.b(0,-.112,.371,w,.046,.622,shade(paint,.843))
 for z in [.087,.645]:f.b(0,-.129,z,w+.036,.062,.093,timber if z<.1 else tan)
 f.b(0,.013,sill,w+.26,.465,.113,timber)
 f.b(0,.046,sill+.043,w+.22,.45,.053,cream)
 f.b(0,.018,head,w+.186,.277,.108,timber)
 f.b(0,.093,head+.068,w+.25,.334,.066,shade(paint,1.13))
 f.b(0,.095,head+.109,w+.31,.36,.029,tan)
 sash=shade(cream,.96) if bay%3 else shade(tan,1.14)
 family=int(f.key.lstrip('H')) if f.key.startswith('H') and f.key[1:].isdigit() else bay
 transom=[1.76,2.035,1.928,2.097][family%4]
 pane=f.sub(0,0,key='WindowGlass%d_%d'%(f.x//15,f.y//15))
 half=w*.5-.05
 pane.q((-half,.014,1.019),(half,.014,1.019),(half,.014,2.406),(-half,.014,2.406),cream)
 for z in [1.053,transom,2.376]:
  f.b(0,.017,z,w-.056,.094,.053,sash)
 for i in range(1,4 if family%2 else 2):
  f.b((i/(4 if family%2 else 2)-.5)*(w-.127),.027,(2.39+transom)*.5,.029,.05,2.39-transom,sash)
 f.b(0,.033,(1.035+transom)*.5,.063,.106,transom-1.035,sash)
 f.b(.025,.097,1.52,.042,.029,.119,'a46d36')
 f.rod((.025,.125,1.55),(-.066,.125,1.509),.014,gold,n=5)
 for sg in (-1,1):
  f.b(sg*w/2,0,1.727,.11,.23,1.565,timber)
  f.b(sg*(w*.5-.064),.031,1.71,.067,.114,1.394,sash)
  f.b(sg*w/2,.125,1.734,.111,.052,1.438,paint)
  f.b(sg*w*.32,.154,.83,.094,.195,.182,timber)
  # Folded linen falls behind the glass from a separate rail.
  if family%5!=2:
   def drape(j,i):
    t=j/8;u=i/12;fold=cos(u*6*pi)
    width=(.34-.238*sin(min(1.,t/.78)*pi*.5)+.057*t**5)*w
    return sg*(w*.49-u*width),-.131+.024*fold-.041*sin(t*4.1),2.394-t*(1.251+.023*fold+.05*u)
   for j in range(8):
    for i in range(12):
     f.q(drape(j,i),drape(j,i+1),drape(j+1,i+1),drape(j+1,i),shade('fff0d4',.964+.05*cos((i+.5)*pi*.5)))
   f.b(sg*w*.435,-.122,1.421,.147*w,.114,.051,accent)
  if family%3!=1:
   wing=f.sub(sg*(w*.5+.045),.166,0,sg*(.19+.16*sin(bay*3.1+sg)))
   wing.b(sg*.158,0,1.717,.307,.056,1.412,shade(paint,.68))
   for j in range(12):
    z=1.125+j*.107
    wing.q((sg*.032,.026,z+.087),(sg*.293,.026,z+.087),(sg*.293,.069,z),(sg*.032,.069,z),shade(paint,1.11))
   for x in [.02,.296]:wing.b(sg*x,.052,1.718,.041,.055,1.428,paint)
   for z in [1.051,1.72,2.378]:wing.b(sg*.158,.055,z,.303,.057,.069,paint)
   for z in [1.172,2.25]:wing.b(sg*.034,.094,z,.129,.024,.042,dark)
 if bay%4==0:
  f.b(0,.34,.866,w+.042,.265,.238,timber)
  f.b(0,.353,1.003,w,.205,.022,'5f422d')
  f.b(0,.462,.993,w+.079,.045,.059,tan)
  f.b(0,.471,.769,w+.061,.032,.049,'935937')
  for sg in (-1,1):f.b(sg*w*.363,.471,.861,.046,.035,.244,'543e32')
  for j in range(3):
   bed(f,(j-1)*w*.334,.341,1.,.161+.021*sin(j+bay),accent if j!=1 else cream,bay*3+j)
  vine(f,-w*.34,.49,1.049,.34,cream,bay)
def entrance(f,w,paint,accent,mode):
 # Recessed lintel, sliding or folded door, brass, scalloped cloth and corbels.
 for s in [-1,1]:
  f.b(s*(w/2+.05),0,1.31,.14,.315,2.62,timber,True)
  f.b(s*(w/2+.05),.11,.2,.215,.22,.4,tan)
  f.rod((s*w*.53,.07,2.14),(s*w*.53,.76,2.73),.065,timber,n=5)
 f.b(0,.03,2.62,w+.46,.37,.16,dark)
 f.b(0,.07,2.742,w+.49,.29,.099,cream)
 for side in (-1,1):
  panel=f.sub(side*(w*.5+.1),.17,0,side*.19)
  for i in range(5):panel.b(side*(.07+.121*i),0,1.28,.114,.081,2.44,shade(paint,1.02+.035*i))
  for z1 in [.27,2.21]:panel.b(side*.309,.049,z1,.61,.036,.116,shade(paint,.74))
  panel.ball(side*.51,.09,1.17,.051,gold)
 lamp(f,w/2+.89,.24,2.08)

from household import domestic_table, linen_press
def table(f,w,depth,accent,theme,address=None,paint=None):
 f.b(0,0,.786,w,depth,.112,'bc8050',True)
 for x in [-w*.41,w*.41]:
  for y in [-depth*.37,depth*.37]:f.b(x,y,.38,.116,.116,.76,timber,True)
 if theme=='home':
  domestic_table(f,address,paint,accent)
 elif theme=='fish':
  for j in [-.26,.26]:
   x=j*w;f.rod((x,0,.845),(x,0,.88),.25,cream,n=14)
   f.ball(x,0,.91,.174,'db8351',.44,.36)
   f.tri((x+.097,0,.931),(x+.212,.078,.894),(x+.212,-.078,.894),gold)
 elif theme=='buttons':
  for j in range(14):
   x=U(-w*.45,w*.45);y=U(-.26,.26)
   f.rod((x,y,.85),(x,y,.904),.096,pick([cream,accent,gold]),n=9)
   for u in [-.028,.028]:f.rod((x+u,y,.905),(x+u,y,.91),.014,dark,n=5)
 elif theme in ("library","map","artist","journal","inks","book","canvas","watch","globes","kites","star"):
  for j in range(3):
   f.b(-.398,.04,.883+j*.084,.401,.5,.081,[cream,accent,blue][j],rot=.14*j)
  f.b(.13,.087,.857,.457,.614,.018,cream,rot=-.1)
  for j in range(6):f.b(.116+.009*j,.241-j*.066,.871,.267,.011,.009,blue,rot=-.1)
  if theme in ('globes','star','map'):
   f.rod((.507,.24,.863),(.507,.24,1.152),.038,gold)
   f.ball(.507,.24,1.224,.214,blue,n=12)
   f.rod((.507,.24,1.212),(.507,.24,1.239),.216,gold,n=14)
  else:
   f.rod((.517,.24,.86),(.517,.24,1.077),.12,blue)
   for j in range(4):f.rod((.516,.24,.936),(.361+.109*j,.21,1.404-.04*j),.024,accent)
 elif theme in ("honey","jam","citrus","coffee","grocery","orchard","fruit","bread","tea","bakery","salt","seed"):
  for u in [-1,1]:
   x=u*.39
   f.rod((x,0,.85),(x,0,1.02),.289,tan,.37,12)
   for j in range(8):
    v=j*tau/7
    f.ball(x+cos(v)*.214*(j<7),sin(v)*.214*(j<7),1.032+.119*(j==7),.112,[gold,leaf,accent][(j+int(u))%3],1,1.1)
 elif theme in ("seam","dye","pigments","sails","net","loom","weaver","reed","fabric","rope","garland","basket"):
  for j in range(6):
   x=(j%3-1)*.46;y=(j//3-.5)*.423
   f.rod((x,y,.848),(x,y,1.287),.067,tan)
   f.rod((x,y,.908),(x,y,1.226),.151,[cream,accent,blue,red,pine,gold][j])
   for h in [.89,1.235]:f.rod((x,y,h),(x,y,h+.025),.172,timber)
 elif theme in ("oars","surf","boats","fishers","beach","anchor","toys","winds","carver","gull"):
  f.ball(0,0,.971,.635,timber,.29,.248,12)
  f.rod((0,0,.944),(0,0,1.835),.027,tan)
  f.tri((.036,0,1.782),(.52,0,1.176),(.036,0,1.123),accent)
  f.tri((-.034,0,1.58),(-.48,0,1.181),(-.034,0,1.12),cream)
 else:
  for j in (-1,0,1):pot(f,.438*j,0,.85,.147+.062*(j==0),accent)
def bench(f,w,paint):
 f.b(0,0,.449,w,.51,.092,shade(timber,1.23),True)
 for x in [-w*.39,w*.39]:
  f.b(x,-.19,.52,.086,.085,1.04,paint)
  f.b(x,.2,.21,.086,.085,.42,paint)
 for i in range(2):f.b(0,-.214,.72+i*.215,w,.101,.178,paint,True)
def crates(f,r=1):
 for x,y,z in [(-.39,0,0),(.39,.06,0),(-.22,0,.63)][:r]:
  f.b(x,y,z+.315,.745,.615,.605,'b77943',True)
  for i in [-.244,.244]:f.b(x,y+.312,z+.31+i,.76,.048,.08,tan)
  f.rod((x-.34,y+.344,z+.105),(x+.34,y+.344,z+.53),.049,tan,n=4)
def barrel(f,x,y):
 f.rod((x,y,0),(x,y,.94),.393,'ab633b',.389,11,True)
 for z1 in [.12,.74,.91]:f.rod((x,y,z1),(x,y,z1+.067),.413,'555049',n=11)



paints=['418378','598da0','bd5743','5f8157','d19648','465d77','a55c69','568e89']
accents=['ef8852','f4bc4c','cf5053','83a455','589cb6','ca6740','d87d8b','43877a']

def church(f):
 # Gallery along the west wall, open nave, 20 risers with a continuous walk ramp.
 f.b(3.6,0,3.1,3.62,10.95,.2,'a26a43',True)
 for y in [-4.3,0,4.3]:f.b(1.93,y,1.52,.207,.237,3.04,timber,True)
 f.b(1.86,-.96,4.14,.11,8.91,.13,timber,True)
 for i in range(18):f.b(1.86,3.4-i*.50,3.64,.056,.056,.94,tan)
 for i in range(20):
  f.b(.993,-2.1+.30*i,.16*(i+1)-.079,1.57,.303,.153,'b67b4c')
  f.b(.993,-2.1+.30*i,.16*(i+1)-.02,1.61,.319,.052,tan)
  if i%3==0:f.b(.184,-2.11+.30*i,.16*(i+1)+.44,.064,.074,.9,timber)
 f.rod((.19,-2.25,.94),(.19,3.75,4.14),.071,timber)
 f.rod((.99,-2.25,-.12),(.99,3.75,3.09),.137,timber)
 pf=[f.at(x,y,z) for x,y,z in [(.165,-2.45,.01),(1.8,-2.45,.01),(1.8,3.67,3.21),(.165,3.67,3.21)]]
 collision.extend([(pf[0],pf[1],pf[2]),(pf[0],pf[2],pf[3])])
 f.b(.99,4.41,3.102,1.68,1.52,.20,timber,True)
 for j in range(4):
  for x in [-4.92,-1.13]:bench(f.sub(x,-1.9+j*1.61,0,pi),1.96,timber)
 f.b(-3,-.22,.016,1.52,9.18,.019,'ba5350')
 for dx in [-.62,.62]:f.b(-3+dx,-.22,.034,.059,9.12,.02,gold)
 table(f.sub(-3,-4.36),2.91,1.06,cream,'bell')
 for dx in [-1,1]:
  pot(f,-3+dx*1.73,-4.27,0,.38,cream)
  lamp(f,-3+dx,-4.35,1.31,.225)
 for j in range(12):
  a=tau*j/12
  f.rod((-3,-5.41,3.43),(-3+1.28*cos(a),-5.41,3.43+1.28*sin(a)),.155,pick([gold,blue,cream]),.072,8)
 for i in [-4,-1,2,4]:
  f.b(0,i,6,11.16,.15,.208,timber)
  lamp(f,-2.95,i,4.76,.27)
  f.rod((-2.95,i,4.99),(-2.95,i,5.98),.024,dark)
# Explicit fit-out by street address. First item faces the entrance, second occupies a flank.

def interior(f,k,poly,door,theme,paint,accent):
 if k==2023:church(f);return
 if k in (2168,13485,12103,12106,17157,17158):
  if k==2168:
   for j in range(6):f.b(0,-1.55,.29+j*.371,.82,.128,.072,timber)
  elif k!=13485:
   if k==12103:barrel(f,-.99,-.43)
   if k==12106:bench(f.sub(0,-1.0),1.41,paint)
   if k==17157:crates(f.sub(-.445,-.55),1)
   if k==17157:
    for j in range(3):pot(f,-.81+j*.52,-.5,0,.189,accent)
    for x in [-1.1,-.86]:
     f.rod((x,-.96,.18),(x,-1.04,1.47),.026,tan)
     f.b(x,-.96,.16,.182,.04,.287,'637478')
   if k==17158:
    f.b(-.74,-.6,.46,1.26,.54,.09,timber)
    for x in [-1.23,-.28]:f.b(x,-.6,.224,.11,.49,.44,dark)
    for j in range(3):
     x=-1.16+j*.38
     f.rod((x,-.62,.544),(x+.22,-.62,.544),.022,tan)
     f.b(x,-.62,.548,.064,.178,.074,'66767b')
   for i in range(3):
    x=(i-1)*.44
    f.b(x,-poly.bounds[3]+.165,1.31+.136*i,.343,.147,.112,tan)
    lamp(f,x,-poly.bounds[3]+.157,1.49+.136*i,.127)
  return
 c=poly.centroid
 aisle=LineString([(door.x,door.y),(door.x,door.y-1.6),(c.x,c.y)]).buffer(.74)
 safe=poly.buffer(-.245).difference(aisle)
 # Bedside worktops face the centre, with closed backs on the walls.
 plan=[]
 def place(pos,w,d,fn):
  nonlocal safe
  footprint=worldpoly(pos,box(-w/2,-d/2,w/2,d/2))
  if not safe.covers(footprint):return False
  safe=safe.difference(footprint.buffer(.145));fn(f.sub(pos.x,pos.y,0,pos.a));plan.append([pos.x,pos.y,w,d]);return True
 x0,y0,x1,y1=poly.bounds
 options=[]
 for a,b in zip(list(poly.exterior.coords),list(poly.exterior.coords)[1:]):
  dx,dy=b[0]-a[0],b[1]-a[1]
  L=hypot(dx,dy)
  for j in range(max(1,int(L/1.3))):
   t=(j+.5)/max(1,int(L/1.3))
   options.append(Frame(a[0]+dx*t,a[1]+dy*t,0,atan2(dy,dx)))
 if k==2324:options=[Frame(4.91*cos(j*tau/18),4.91*sin(j*tau/18),0,j*tau/18+pi/2) for j in range(18)]
 rng.shuffle(options)
 options.sort(key=lambda a:a.y if k in [12108,2488,2324,2473] else a.y*.35+U(-.84,.84))
 def along(w,d,fn):
  for loc in options:
   if place(loc.sub(0,d/2+.41),w,d,fn):return True
  return False
 def bed(g):
  g.b(0,0,.36,1.39,2.25,.54,timber,True);g.b(0,0,.681,1.43,2.26,.201,cream)
  g.b(0,.397,.804,1.45,1.55,.166,paint);g.b(0,.77,.896,1.455,.12,.018,accent)
  g.ball(0,-.647,.84,.53,cream,.55,.255,9)
  g.b(0,-1.08,.92,1.54,.107,.65,timber)
 if k==2473:
  for x in [-1.55,-1.03]:f.b(x,-1.87,1.04,.066,.082,2.08,timber)
  for j in range(7):f.b(-1.29,-1.87,.19+.27*j,.55,.08,.056,tan)
  f.rod((.95,-1.43,0),(.95,-1.43,1.25),.154,pine)
  f.rod((.95,-1.43,1.1),(.95,-.99,1.1),.068,'ae8653')
  f.rod((.95,-.99,1.1),(.95,-.99,.969),.066,'ae8653')
  f.rod((.95,-1.43,1.25),(1.56,-1.43,.92),.035,dark)
  f.rod((.95,-.99,.04),(.95,-.99,.43),.145,'789493',.21)
  for j in range(3):
   x=j*1.8-1.9
   barrel(f,x,-1.39)
   for r in [.344,.481,.595]:
    for i in range(16):
     def pt(t):return (x+cos(t)*r,-1.91,1.81+sin(t)*r)
     f.rod(pt(i*pi/8),pt((i+1)*pi/8),.059,red,n=5)
 else:
  options.sort(key=lambda pos:-abs(pos.x-door.x)+.46*pos.y)
  if theme=="home":along(1.64,2.4,bed)
  if k%4==0:along(1.55,.845,lambda g:linen_press(g,1.53,paint,k))
  along(1.67,1.13,lambda g:table(g,1.63,.97,accent,theme,k,paint))
  if k%3!=0:along(1.77,.67,lambda g:bench(g,1.6,paint))
  for i in range(2):along(.82,.82,lambda g:pot(g,0,0,0,.298,accent))
 if k!=2473 and poly.contains(c.buffer(1.18)):
  for r,col,h in [(1.16,paint,.013),(1.051,cream,.018),(.99,accent,.022),(.92,paint,.026)]:
   f.rod((c.x,c.y,h-.012),(c.x,c.y,h),r,col,n=22)

 f.rod((c.x,c.y,2.73),(c.x,c.y,3.176),.023,timber)
 lamp(f,c.x,c.y,2.654,.202)


shop_ids={12108:'grocery',2488:'button',2324:'grill'}
addresses=[]
floors={k:material for k,n,material,*_ in json.loads((Path(__file__).parent/'plans/families.json').read_bytes())}
finishes={'宽木板':('a07a52',.31),'窄木板':('c9a272',.16),'旧船板':('8f6f4c',.24),'水泥地':('b9ae98',0),'红陶砖':('c97f5a',.32),'压平的石灰地':('cdb79a',0)}
import house_fronts as fronts
from home_layouts import layout as house_layout

def tall_fittings(entry,items):
 # Same door-local plan as neighbours.furnish, independent of prior binary exports.
 return [worldpoly(entry.sub(x,y,0,axis*pi/2),box(-w/2,-d/2,w/2,d/2))
         for tag,x,y,axis,w,d in items if tag in ('bath','wardrobe','kitchen','bunk')]

def fit_windows(side,left,right,proposed,fittings,street):
 # The original glazing stays in place wherever the room behind it is clear.
 margin=min(.4,(right-left-.78)/2) if street else .38
 spans=[(left+margin,right-margin)]
 def reserve(a,b):
  spans[:]=[(l,r) for x,y in spans for l,r in ((x,min(a,y)),(max(b,x),y)) if r-l>=.78]
 for shape in fittings:
  strip=localpoly(side,shape).intersection(box(left,-.58,right,.02))
  if not strip.is_empty:
   x,_,y,_=strip.bounds
   reserve(x-.11,y+.11)
 keep=[]
 adjust=[]
 gap=.42 if street else .76
 for i,(s,w,sill,head) in enumerate(proposed):
  if any(a<=s-w/2+.0001 and b>=s+w/2-.0001 for a,b in spans):
   keep.append((s,w,sill,head,i))
   reserve(s-w/2-gap,s+w/2+gap)
  else:adjust.append((s,w,sill,head,i))
 for s,w,sill,head,i in adjust:
  candidates=[]
  for a,b in spans:
   width=min(w,b-a)
   if width<.78:continue
   centre=max(a+width/2,min(s,b-width/2))
   candidates.append((abs(centre-s)+1.35*(w-width),centre,width))
  if not candidates:continue
  _,centre,width=min(candidates)
  keep.append((centre,width,sill,head,i))
  reserve(centre-width/2-gap,centre+width/2+gap)
 return sorted(keep)

walkways=[]
owners=Owners()
for idx,(p,g) in enumerate(houses):
 k=p['id'];a=p['parts'][0]
 _,h,_,wh,rh,top=levels[k]
 rng.seed(k)
 ang=a['angle'];cx=a['x'];cy=a['y']
 if 'door' in p:
  ex,ey=p['door']
  if k==2023:ang=a['angle']
  elif k==2324:ang=atan2(ey-cy,ex-cx)-pi/2
  elif -(ex-cx)*sin(ang)+(ey-cy)*cos(ang)<0:ang+=pi
 elif k==2168:ang=pi
 f=Frame(cx,cy,h,ang,'H'+str(k))
 poly=sh.orient_polygons(localpoly(f,g).simplify(.082))
 if k in (2324,2168):
  n=14 if k==2324 else 7
  poly=Polygon([(a['w']*.5*cos(pi/2+tau*(j+.5)/n),a['w']*.5*sin(pi/2+tau*(j+.5)/n)) for j in range(n)])
 door=localpoly(f,Point(*p['door'])) if 'door' in p else Point(0,a['d']/2)
 edges=[LineString([v,u]) for u,v in zip(poly.exterior.coords,list(poly.exterior.coords)[1:])]
 line=min((l for l in edges if l.length>1.55),key=lambda l:l.distance(door))
 w=min(2.16 if p.get('name') else 1.51,line.length-.29)
 t=max(.14+w/2,min(line.length-.14-w/2,line.project(door)))
 o=line.interpolate(t)
 ax,ay=line.coords[0];bx,by=line.coords[1];rot=atan2(by-ay,bx-ax)
 entry=f.sub(o.x,o.y,0,rot)
 theme={2023:'chapel',2168:'tower',2324:'fish',2473:'fire',2488:'buttons',12108:'grocery',13485:'jetty'}.get(k)
 if not theme:theme='storage' if k in (12103,12106,17157,17158) else 'home'
 paint={2023:'388692',2324:'755377',2473:'b74a38',2488:'478290',12108:'3e8666'}.get(k,paints[(idx*3+idx//8)%8])
 accent=accents[(idx+idx//6)%8]
 plaster=pick(['ffdfa9','ffeac6','f8e3b1','f3d8ae','f6edcd','f9dfc3'])
 room_paint=paint
 custom_front=theme=='home' and k not in (12102,12157,12109)
 if custom_front:plaster,paint=fronts.colours(k)
 if k==2023:plaster='fff3d8'
 if k in shop_ids:
  plan=json.loads((Path(__file__).parent/'plans'/(shop_ids[k]+'.json')).read_bytes())
  m=plan['地图位置']
  h=m['一楼地面海拔']
  entry=Frame(*m['门面正中'],h,atan2(*m['往右一米'][::-1]),'H'+str(k))
  w=2.28 if k==2324 else 2.4
  theme=plan['key']
 info=dict(id=k,theme=theme,base=h,original=original_doors.get(k),dx=offsets.get(k,0),door=[entry.x,entry.y],vector=[-entry.s,entry.c],width=w,

           depth=min(3.25,a['d']*.54),paint=paint,accent=accent,source=p)
 if k==2168:
  # The spiral arrives at the open east-northeast grid bay, not at a post.
  direction=(cos(-pi/8),sin(-pi/8))
  info.update(theme="pavilion",door=[5909.2+3.7*direction[0],15916.6+3.7*direction[1]],vector=direction,width=2.07,base=6.99)
  addresses.append(info)
  continue
 addresses.append(info)
 ramp=worldpoly(entry,box(-w/2-.24,-.34,w/2+.24,2.32))
 walkways.append(ramp.buffer(.59))
 grade(ramp,h-.118,2.22,.26)
 paintmask=worldpoly(entry,box(-w/2-.19,.1,w/2+.19,3.33))
 draw.polygon(xy(paintmask.exterior.coords),fill=(144,0,0))
 if k in shop_ids:continue
 owners.begin(k)
 # Keep the same deterministic trim stream and mapped roofs for the neighbours.
 # Replaced shells never enter the exported surfaces or physics.
 bespoke=k in (12102,12157,12109)
 if bespoke:
  previous={name:len(fs) for name,fs in groups.items()}
  old_faces=len(collision)
  assert abs(wh-3.2)<.001,levels[k]
 if custom_front:
  fittings=tall_fittings(entry,house_layout(k))
  material=floors[k]
  tone,stride=finishes[material]
  f.flat(poly,0,shade(tone,.71 if stride else 1.),True)
  tile=material=='红陶砖'
  dye=random.Random(k+318)
  if stride:
   for j in np.arange(poly.bounds[1],poly.bounds[3],stride):
    for x in np.arange(poly.bounds[0],poly.bounds[2],stride if tile else 40):
     cell=box(x,j,x+(stride if tile else 40)-.006,j+stride-.006)
     for piece in sh.get_parts(cell.intersection(poly)):
      if piece.area>.001:f.flat(piece,.006,shade(tone,dye.uniform(.94,1.06)))
 else:f.flat(poly,.0,'c48d58',True)

 for j in np.arange(poly.bounds[1]+.175,poly.bounds[3],.36):
  board=poly.intersection(LineString([(-22,j),(22,j)]))
  for e in sh.get_parts(board):
   if e.length>.14:
    u,_,v,_=e.bounds
    tone=shade('c28c5d',U(.91,1.09))
    if not custom_front:f.b((u+v)/2,j,.004,v-u,.343,.008,tone)
 for i,l in enumerate(edges):
  L=l.length
  if L<.026:continue
  x,y=l.coords[0];X,Y=l.coords[1]
  side=f.sub(x,y,0,atan2(Y-y,X-x))

  side.b(L/2,0,-.69,L,.31,1.329,'9d8166',True)
  side.b(L/2,0,-.061,L,.354,.112,timber)
  side.b(L/2,0,wh-.061,L,.26,.198,timber)
  side.b(0,0,wh/2,.18,.222,wh,timber,True)
  if k==13485:continue
  trim(side,L,wh,paint,idx)
  def panel(u,v):
   if v-u<=.001:return
   mid=(u+v)/2
   side.b(mid,0,wh*.5,v-u,.164,wh,plaster,True)
   if custom_front:
    side.b(mid,0,.18,v-u,.226,.32,shade(plaster,.81))
    side.b(mid,0,.35,v-u,.239,.059,tan)
    return
   side.b(mid,0,.352,v-u,.201,.627,shade(paint,1.06))
   side.b(mid,-.114,.376,v-u,.043,.617,shade(paint,.843))
   side.b(mid,-.123,.087,v-u,.061,.119,timber)
   if v-u>.23:
    for row in range(2):
     amount=max(1,round((v-u)/.56)+row)
     for j in range(amount):
      side.b(u+(j+.5)*(v-u)/amount,.125,.191+.258*row,(v-u)/amount-.021,.089,.24,detail.choice(['ccae88','e6cc9a','d5b89a','d4ab79']) if k%3==1 else shade(paint,detail.uniform(.85,1.07)))
   for z1 in [.091,.645,2.883]:side.b(mid,0,z1,v-u,.235,.079,tan)
   if k==2023:side.b(mid,0,3.27,v-u,.231,.149,timber)
  ranges=[(0,L)]
  if l==line:
   ranges=[(0,t-w/2),(t+w/2,L)]
   side.b(t,0,(wh+2.59)/2,w,.17,wh-2.59,plaster,True)
  for left,right in ranges:
   width=right-left
   count=int(width/(2.68+.22*(idx%3)))
   if count==0 and width>=1.86 and (k in (2324,2023) or L>4):count=1
   if custom_front:
    if l==line:
     occupied=fronts.prop_side(k,t-w/2,line.length-t-w/2)
     proposed=[(left+s,ww,sill,head) for s,ww,sill,head in fronts.windows(k,-1 if left==0 else 1,width,occupied)]
     # These offset doors have no second usable return. Let in daylight
     # beside the clock rack and above the planter, below the porch light.
     if k==12110 and left>0:proposed=[(left+.81,.78,1.02,1.94)]
     if k==12124 and left==0:proposed=[(width/2,.78,1.09,1.94)]
    else:
     proposed=[(left+(r+.5)*width/count,min(width/count-.76,[1.32,1.49,1.69,1.85][(idx+i)%4]),.97,2.46)
               for r in range(count)]
    last=left
    for s,ww,sill,head,r in fit_windows(side,left,right,proposed,fittings,l==line):
     panel(last,s-ww/2)
     if l==line:fronts.casement(side.sub(s,0),k,ww,wh,sill,head,paint,plaster)
     else:
      opening(side.sub(s,0),ww,wh,paint,plaster,accent,r+idx+i)
      if last>left:side.b((last+s-ww/2)/2,0,wh*.5,.126,.235,wh,timber)
     last=s+ww/2
    panel(last,right)
    continue
   if not count:panel(left,right);continue
   for r in range(count):
    u=left+r*width/count;v=u+width/count
    s=(u+v)*.5;ww=min(v-u-.76,[1.32,1.49,1.69,1.85][(idx+i)%4])
    panel(u,s-ww*.5);panel(s+ww*.5,v)
    opening(side.sub(s,0),ww,wh,paint,plaster,accent,r+idx+i)
    if r>0:side.b(u,0,wh*.5,.126,.235,wh,timber)
    if k==2023:
     upper=side.sub(s,0,3.65)
     for dx in [-.5,.5]:upper.b(dx*ww,0,.98,.114,.253,2.06,timber)
     for h1 in [0.,1.96]:
      upper.b(0,.025,h1,ww+.19,.283,.101,paint)
      upper.b(0,.055,h1+.045,ww+.241,.32,.043,tan)
     for t1 in [-1,0,1]:
      u=t1*ww*.306
      glaze=upper.sub(u,.024,0,key='WindowGlassChoir')
      x1=ww*.156
      glaze.q((-x1,0,.02),(x1,0,.02),(x1,0,1.95),(-x1,0,1.95),cream)
      for sign in [-1,1]:
       upper.b(u+sign*x1,.039,.98,.052,.099,1.95,pine)
       upper.rod((u+sign*x1,.075,1.54),(u,.075,1.84),.024,tan,n=5)
       upper.rod((u+sign*x1,.075,1.54),(u,.075,1.28),.024,tan,n=5)
      upper.b(u,.04,.69,2*x1,.086,.044,paint)
      upper.ball(u,.083,1.54,.067,gold,ry=.37)
 if k!=13485:
  if custom_front:
   left,right=t-w/2,line.length-t-w/2
   sign=fronts.door(entry,w,paint,k,left,right,lamp)
   fronts.belongings(entry,k,sign,right if sign>0 else left,w,paint,accent,pot,bench,crates)
  else:
   entrance(entry,w,paint,accent,idx%6)
   if line.length-t-w/2>2.33 and k%3 and k!=12162:bench(entry.sub(w/2+1.28,.653),1.54,paint)
   if t-w/2>1.52 and k not in (12118,12108,12141,12162):pot(entry,-w/2-.73,.72,0,.313,accent)
  entry.b(0,.342,-.048,w+.228,.986,.101,tan) if k!=12162 else entry.b(0,.044,-.047,w+.18,.309,.088,tan)
  if k!=12162:entry.b(0,.98,-.083,w+.42,.38,.065,'b59573')
 # One smooth collision ramp above the two visual treads. Sink its toe below grade.
 for y0,z0,y1,z1 in ([(-.16,.004,.121,.004),(.121,.004,1.32,-.143)] if k==12162 else [(-.16,.004,.77,.004),(.77,.004,1.616,-.174)]):
  a0,b0,c0,d0=[entry.at(s*(w/2+.112),v,u) for s,v,u in [(-1,y0,z0),(1,y0,z0),(1,y1,z1),(-1,y1,z1)]]
  collision.extend([(a0,b0,c0),(a0,c0,d0)])
 if k==2023:
  roof(f,11.2,11.2,wh,3.17,'thatch',p['parts'][0]['color'])
  bell=f.sub(-4.73,0,wh)
  bell.b(0,0,.17,3.44,3.44,.41,tan)
  bell.b(0,0,.41,3.58,3.58,.136,timber)
  for sg in [-1,1]:
   for v in [-1,1]:bell.b(sg*1.52,v*1.52,1.62,.274,.274,3.25,timber)
  bell.b(0,0,3.072,3.67,3.67,.29,paint)
  bell.rod((0,0,.94),(0,0,2.551),1.06,'cd8339',.511,16)
  bell.rod((0,0,.756),(0,0,.994),1.18,gold,1.162,16)
  bell.ball(0,0,.68,.304,dark)
  roof(bell,3.53,3.53,3.24,2.36,'cone',p['parts'][1]['color'])
 else:
  for j,b in enumerate(p['parts']):
   roof(Frame(b['x'],b['y'],h,b['angle'],f.key),b['w'],b['d'],wh,(rh-wh)*(1 if j==0 else .794),b['roof'],b['color'])
 f.flat(poly,wh-.098,shade(tan,1.13))
 for i in np.arange(poly.bounds[1]+.74,poly.bounds[3],1.79):
  for sl in sh.get_parts(poly.intersection(LineString([(-30,i),(30,i)]))):
   if sl.length>.23:f.b(sl.centroid.x,i,wh-.18,sl.length,.139,.184,timber)
 room=f.sub(0,0,key='I'+str(k))
 if not custom_front:interior(room,k,poly,o,theme,room_paint,accent)

 if bespoke:
  for name,fs in groups.items():
   if name!='Thatch_H'+str(k): del fs[previous.get(name,0):]
  del collision[old_faces:]
  spec=json.loads((Path(__file__).parent/'plans'/f'home{k}.json').read_bytes())
  point=spec['地图位置'];gap=spec['门窗'][0]
  sill=Frame(*point['门面正中'],h,atan2(*point['往右一米'][::-1]))
  xy0=sill.at((gap['从']+gap['到'])/2,0)[:2]
  assert hypot(xy0[0]-p['door'][0],xy0[1]-p['door'][1])<.16
  info.update(door=xy0,width=gap['到']-gap['从'],vector=[-sill.s,sill.c],paint=spec['材料'][3]['颜色'][1:])
 if k==2473:barrel(entry,2.76,.72)
 owners.end(k)

print('buildings',len(addresses),'maximum door snap',max(hypot(*(np.array(d['door'])-d['original']-[d['dx'],0])) for d in addresses if d['original']),flush=True)


# Coastal vegetation. Bent fronds, not sunbursts. Each leaflet has a swept tip.
def leaf_frame(f):
 return f.sub(0,0,key='Leaves%d_%d'%(f.x//40,f.y//40))
def accents_frame(f):
 return f.sub(0,0,key='LeavesDetail%d_%d'%(f.x//26,f.y//26))
def palm(f,s,banana=False):
 a=U(0,tau);h=U(5.1,8.4)*s if not banana else U(2.48,3.55)
 dx,dy=cos(a)*s*.81,sin(a)*s*.81
 def at(t):return (dx*t*t,dy*t*t,h*t)
 for j in range(13):
  f.rod(at(j/13),at((j+1)/13),(.25-.076*j/13)*s,pick(['9b674a','996441','85543a']),(.217-.07*j/13)*s,7,True)
 f.rod((0,0,-.37),at(.22),.363*s,'75513a',.221*s,n=8)
 for j in range(3):f.ball(dx+.21*cos(j*2.1),dy+.21*sin(j*2.1),h-.28,.24,'96622e',rz=1.32)
 canopy=leaf_frame(f)
 for j in range(14):
  theta=j*2.401+a
  tilt=j/13
  L=s*(3.48-.89*tilt)*U(.9,1.15) if not banana else 1.95
  arm=canopy.sub(dx,dy,h,theta)
  color=shade(pick(['689537','46865b','749c39','398357']),.78+.43*tilt)
  def mid(t):return (L*t,.21*sin(t*pi),L*(sin(t*2.842)*.358+t*(tilt-.58)))
  def outer(t,side):
   wid=L*(.187 if banana else .152)*(.038+.962*max(0,sin(t*pi))**.71)
   x,y,z=mid(t+.131*sin(t*pi))
   return x,y+side*wid,z-wid*(.56+.287*sin(theta+t*3))
  for side in [-1,1]:
   for j1 in range(19):
    u=j1/19;v=(j1+1)/19
    if banana:
     arm.q(mid(u),mid(v),outer(v,side),outer(u,side),shade(color,1+.032*sin(j1)))
    else:
     if side==1:arm.rod(mid(u),mid(v),.009*L*(1-.8*u),shade(color,1.09),n=3)
     wave=sin(theta*12+side*j1*8.39)
     wid=max(0.,sin(pi*u))**.68
     blade(arm,mid(u),side*(.92+.17*wave),L*(.05+.254*wid),-L*wid*(.147+.046*wave+.063*u),L*(.018+.028*wid),.033*L*wid,shade(color,.98+.076*wave+.03*side),.12*wave)
clusters=[]
def spray(g,x,y,z,r,col,seed,count):
 # Open ends, hanging leaves in fans around the outside of a compact crown.
 if count>=12:
  X,Z,Y=g.at(x,y,z)
  clusters.append((X,Y,Z,r,seed,*[v/255 for v in rgb(col)]))
 for i in range(max(5,count//3)):
  a=seed+2.39996*i
  t=1.71*(i+.5)/max(5,count//3)-.84;edge=sqrt(1.-t*t)
  dx,dy=cos(a),sin(a)
  length=r*(.287+.078*cos(i*4.83))
  u=x+r*dx*edge*.86;v=y+r*dy*edge*.86;h=z+r*t*.79
  tint=shade(col,.98+.185*t+.135*sin(i*35+seed))
  for side in (-1,1):
   X=dx-.49*dy*side;Y=dy+.49*dx*side
   tip=(u+X*length,v+Y*length,h+length*(t-.38+.51*cos(i*7.3+side)))
   m=(u+X*length*.48,v+Y*length*.48,(h+tip[2])*.5+.28*length)
   for sign in (-1,1):
    b=(m[0]+sign*length*.29*Y,m[1]-sign*length*.29*X,m[2]-.151*length)
    g.q((u,v,h),m,tip,b,shade(tint,1+.074*sign))
def green(f,s):
 # Staggered scaffold branches. A different bend, crown spread and leaf hue per tree.
 rr=random.Random(round(f.x*17+f.y*103))
 theta=rr.uniform(0,tau);lean=s*rr.uniform(.132,.418)
 col=rr.choice(['638e42','7d9c3e','5d914f','71993f'])
 canopy=leaf_frame(f)
 tips=accents_frame(f)
 def trunk(t):return (lean*t*t*cos(theta),lean*t*sin(theta),s*(t*2.83-.12))
 for i in range(4):
  f.rod(trunk(i/4),trunk((i+1)/4),s*(.205-.03*i),'895738',s*(.18-.03*i),8,True)
 for j in range(9):
  a=theta+j*2.398+rr.uniform(-.19,.19);d=j/8
  u=trunk(.41+d*.48);reach=s*(1.62-.96*d)*rr.uniform(.78,1.14)
  def point(t):
   rot=a+.44*(t-.5)
   return u[0]+cos(rot)*reach*t,u[1]+sin(rot)*reach*t,u[2]+s*t*(1.08+.57*d+.21*sin(j*7))+.2*s*t*(1-t)
  for m in range(3):f.rod(point(m/3),point((m+1)/3),(.113-.03*m)*s,'805136',(.086-.03*m)*s,6)
  if j<4:
   f.rod((0,0,.39*s),(.45*s*cos(a),.45*s*sin(a),-.12),.096*s,'734732',.048*s,6)
  for i in range(5):
   b=a+rr.uniform(-.42,.42)+i*1.67
   x,y,z=point(rr.uniform(.72,1.))
   p=(x+.52*s*cos(b),y+.52*s*sin(b),z+s*(.23+.33*sin(i*3.98)))
   f.rod(point(.68),p,s*.047,'745337',s*.016,4)
   size=s*rr.uniform(.58,.836)*(1.13 if j>6 else 1)
   hue=shade(col,.888+.222*d+rr.uniform(-.09,.078))
   canopy.ball(*p,size*.64,shade(hue,.71),1.12,.82,6)
   spray(tips,*p,size,hue,b,16)
   if f.key.startswith('objects') and j%3==0 and i==1:
    tips.ball(p[0],p[1],p[2]-size*.484,s*.089,'eb9e32',1,1.05,6)
def bushes(f,r):
 g=leaf_frame(f)
 tips=accents_frame(f)
 for k1 in range(5):
  x,y=U(-r,r),U(-r,r)
  size=r*U(.37,.73);col=pick(['467948','78a442','528246','739643'])
  g.ball(x,y,.271*r,size*.668,shade(col,.74),1,.846,7)
  spray(tips,x,y,.29*r,size,col,x*6,18)
  plume(tips,x,y,.17*r,size*1.26,size*1.09,shade(col,1.08),k1)
  if k1%2:
   colour=pick(['ffc84a',cream,'f77e69'])
   for i in range(6):
    u=i*2.42
    blossom(tips,x+cos(u)*size*.696,y+sin(u)*size*.696,r*.325+size*(.827+.131*sin(u*3)),size*.217,colour)
def jetty(id,poly):
 # Flat pier at the charted quay height with a continuous timber fascia.
 top=2.1
 s=poly.simplify(.12)
 f=Frame(key='pier'+str(id))
 f.flat(s,top,tan,True)
 for u,v in zip(s.exterior.coords,list(s.exterior.coords)[1:]):
  L=hypot(u[0]-v[0],u[1]-v[1])
  f.rod((*u,top-.18),(*v,top-.18),.26,'956542',n=6)
  for i in range(int(L/3.85)):
   x,y=np.array(u)+(np.array(v)-u)*(i+.5)/int(L/3.85)
   f.rod((x,y,-4),(x,y,top+.37),.186,timber,n=8,solid=True)
   for j in range(3):f.rod((x,y,top+.043+j*.069),(x,y,top+.103+j*.069),.198,cream,n=8)
 rec=np.asarray(s.minimum_rotated_rectangle.exterior.coords)
 vec=rec[1:]-rec[:-1];a=vec[np.argmax(np.linalg.norm(vec,axis=1))]
 frame=Frame(*s.centroid.coords[0],top,atan2(a[1],a[0]),f.key)
 strip=localpoly(frame,s)
 x0,y0,x1,y1=strip.bounds
 for x in np.arange(x0+.1,x1,.37):
  for part in sh.get_parts(strip.intersection(LineString([(x,y0-1),(x,y1+1)]))):
   if part.length>.14:frame.b(x,part.centroid.y,-.072,.353,part.length,.167,shade('be895c',U(.83,1.11)))
def vessel(f,r):
 for i in range(14):
  s=-1+i/7;t=s+1/7
  def rail(t,k,z):return (k*r*(1.16-.98*t*t),t*r*3,(z+.235*t*t)*r)
  for k in [-1,1]:
   f.q(rail(s,k,.71),rail(t,k,.71),rail(t,k,-.25),rail(s,k,-.25),blue)
   f.rod(rail(s,k,.72),rail(t,k,.72),.081*r,cream)
  f.q(rail(s,-1,.69),rail(t,-1,.69),rail(t,1,.69),rail(s,1,.69),tan)
 f.b(0,-.25*r,1.22*r,1.62*r,2.5*r,1.1*r,cream)
 f.b(0,-.24*r,1.46*r,1.642*r,2.54*r,.45*r,'38667a')
 f.b(0,-.24*r,1.86*r,1.91*r,2.81*r,.2*r,red)
 f.rod((0,0,1.87*r),(0,0,3.36*r),.057,dark)
 f.tri((0,0,3.36*r),(0,.81*r,3.0*r),(0,0,2.93*r),gold)
 for sign in [-1,1]:
  f.q(rail(sign,-1,-.25),rail(sign,1,-.25),rail(sign,1,.71),rail(sign,-1,.71),blue)
  f.rod(rail(sign,-1,.72),rail(sign,1,.72),.081*r,cream)
  for j in range(4):
   y1=(-1.48+.825*j)*r
   f.b(.824*sign*r,y1,1.452*r,.079*r,.077*r,.546*r,tan)
   if j<3:f.b(.844*sign*r,y1+.381*r,1.593*r,.024*r,.569*r,.039*r,'8ab8be')
  for j in [-.74,0,.74]:f.b(j*r,(-.24+1.276*sign)*r,1.452*r,.082*r,.063*r,.567*r,cream)
  for j in range(13):
   u=-.91+j*.151
   a=rail(u,sign,1.11);b=rail(u+.151,sign,1.11)
   f.rod(a,b,.023*r,'916344',n=5)
   if j%2==0:f.rod(a,rail(u,sign,.72),.032*r,cream,n=6)
  f.rod((0,0,3.09*r),(0,sign*1.59*r,1.34*r),.013*r,dark,n=5)
  for y1 in [-1.57,1.42]:
   for j in range(18):
    def pt(i):return (1.023*r*sign,(y1+.213*cos(i*tau/18))*r,(.743+.213*sin(i*tau/18))*r)
    f.rod(pt(j),pt(j+1),.057*r,cream if j%6<=1 else red,n=6)
 f.b(0,-.24*r,1.977*r,1.89*r,2.79*r,.063*r,cream)
 f.b(0,-.84*r,2.066*r,.863*r,.65*r,.113*r,tan)
 f.rod((.453*r,-1.24*r,1.853*r),(.453*r,-1.24*r,2.45*r),.17*r,pine)
 f.rod((.453*r,-1.24*r,2.31*r),(.453*r,-1.24*r,2.39*r),.183*r,gold)
# Collision follows the same longitudinal axis as the Blender mesh.
from fleet_specs import specs,variant
def park(x,y,z,a,model,c):
 length,width,height,wb,rad=specs[model]
 cars.append([model,x,z,y,a,c])
 f=Frame(x,y,z,a,'hull')
 f.b(0,0,.52,length-.09,width,.86,c,True)
 f.b(-.115,0,(height+.85)*.5,length*.644,width-.16,height-.85,c,True)
 del groups[f.key]
# Individual drives are oriented plots, with an open edge at the lane.
drives=[sh.make_valid(g).buffer(0) for p,g in features('地块') if p['kind']=='dvf']
drive_map=sh.union_all(drives)
# Fit parking pads on the steep street to the running road profile instead
# of projecting the individual house terraces through the kerb.
roadbed=gaussian_filter(surface,3.25)
profiles_by_id={row[0]:row[1:] for row in probes}
pads=[]
for i,plot in enumerate(drives):
 x,y=plot.centroid.coords[0]
 level=ground(x,y)
 if i in profiles_by_id:
  u,v,a,end=profiles_by_id[i]
  target=map_coordinates(roadbed,[[v+sin(a)*(end-1.05)-oz],[u+cos(a)*(end-1.05)-ox]],order=1)[0]
  level=float(np.clip(level,target-.067,target+.067))
 if i>=6 and i in profiles_by_id:
  # Keep a level pedestrian landing. Rise from the gutter at the road
  # edge rather than running the slope through the full footway.
  level=float(map_coordinates(roadbed,[[v+sin(a)*end-oz],[u+cos(a)*end-ox]],order=1)[0])+.079
 grade(plot,level,1.84,.52)
 pads.append([x,y,level])
# Build the driveway from the flat plot to the gutter. Only the local mesh
# changes, never the source DEM. Continue the grade into the carriageway.
profiles=[]
for i,x,y,a,end in probes:
 c,t=cos(a),sin(a)
 edge=Point(x,y).distance(drives[i].boundary.intersection(LineString([(x,y),(x+9*c,y+9*t)])))
 h=pads[i][2]
 tie=map_coordinates(roadbed,[[y+t*end-oz],[x+c*end-ox]],order=1)[0]
 slope=np.clip((tie-h)/(end-edge),-.068,.068)
 sample=local(drives[i],11)
 u,v=xx[sample]-x,zz[sample]-y
 along,across=u*c+v*t,abs(u*t-v*c)
 def ease(z):
  z=np.clip(z,0.,1.)
  return z*z*(3-2*z)
 amount=ease((along-edge+2.1)/1.5)*ease((end+5.1-along)/4.5)*ease((4.52-across)/2.86)
 target=h+slope*np.clip(along-edge,0,end-edge+.35)
 if i>=6:
  target=h-.079*ease((along-end+2.45)/2.45)
  foundation=sh.union_all([b for _,b in houses if drives[i].distance(b)<12])
  clearance=sh.distance(sh.points(xx[sample],zz[sample]),foundation)
  amount*=ease((clearance-.26)/1.1)
 surface[sample]+=amount*(target-surface[sample])
 profiles.append([i,x,y,a,end,edge,h])
(dest/'street_links.json').write_text(json.dumps(dict(retired=retired,profiles=profiles,axes={i:list(q.coords) for i,q in routes(features)}),indent=1),encoding="utf-8",newline="\n")
# Level the local tyre contact patches before meshing the kerbs. The 6 m source stays intact.
from shapely.ops import nearest_points
sandlots=sh.union_all([g.buffer(0) for p,g in features('地块') if p['kind']=='sandlot'])
sand_traces=[]
hard=sh.union_all([footway,carriage])
car_space=[]
# The pickup's front right tyre used to be on the public walk. Set it
# 1.32 m farther back in its existing sand lot, along its own axis.
def yard_point(prop,point):
 if prop['kind']=='car2' and point.equals(Point(5719.1,15930.5)):
  a=prop['angle']
  return Point(point.x-1.32*cos(a),point.y-1.32*sin(a))
 return point
yard_cars=[]
for prop,point in features('小物件'):
 if prop['kind'] not in ('van','car','car_r','car_w','car_g','car_v','car_y','car2','car_b'):continue
 x,y=point.coords[0];a=prop.get('angle',0)
 rect=worldpoly(Frame(x,y,0,a),box(-2.24,-1.03,2.24,1.03))
 adjusted=yard_point(prop,point)
 car_space.append(rect)
 if not drive_map.covers(point) and not service.covers(point):yard_cars.append((variant(prop["kind"],len(car_space)-1,False),adjusted.x,adjusted.y,a))
 if (sandlots.covers(point) or any(p['kind']=='dvg' and g.covers(point) for p,g in features('地块'))) and not drive_map.covers(point):
  # Follow the parked vehicle's axis where possible, never cross a building.
  candidates=[]
  for side in [-1,1]:
   ray=LineString([(x,y),(x+side*cos(a)*26,y+side*sin(a)*26)])
   hit=ray.intersection(hard)
   if not hit.is_empty:candidates.append(nearest_points(point,hit)[1])
  candidates.append(nearest_points(point,hard)[1])
  strip=worldpoly(Frame(x,y,0,a),box(-2.41,-1.26,2.41,1.26))
  for to in candidates:
   approach=LineString([point,to]).buffer(1.31)
   if not any(poly.intersects(approach) for _,poly in houses):
    strip=strip.union(approach);break
  sand_traces.append(strip.buffer(.21))
 if drive_map.covers(point):continue
 grade(worldpoly(Frame(x,y,0,a),box(-1.42,-.94,1.42,.94)),ground(x,y),1.68,1.12)
car_space=sh.union_all(car_space)
rng.seed(2023)
gate=sh.union_all(walkways)
plots=sh.union_all([g for p,g in houses])
keep=gate.union(plots.buffer(.26))
import verge as verge_details
fixtures=verge_details.fixtures(carriage,footway,entries.union(crosscuts),features)
verge_details.fair(surface,xx,zz,hard,sh.union_all([plots,gate.intersection(plots.buffer(1.28)),car_space]),drives,addresses)
sh.prepare(keep)
# Blue channel above sea level stores a softly feathered sand/shell track.
track=sh.union_all(sand_traces).difference(plots).difference(hard)
def blue_mask(poly,value):
 for g in sh.get_parts(poly):
  if g.geom_type=='Polygon':draw.polygon(xy(g.exterior.coords),fill=(103,0,value))
for m,val in [(.43,28),(.23,74),(.0,143),(-.18,195),(-.34,248)]:blue_mask(track.buffer(m),val)
# Survey service driveway. Cut the private pavers to the back of the public walk.
blue_mask(service.difference(hard),208)
f=Frame(key="DriveService")
for poly in sh.get_parts(service.difference(hard.buffer(-.014))):
 if poly.area<.001:continue
 for tile in sh.get_parts(sh.intersection(poly,sh.box(*[v.ravel() for v in (lambda x,y:(x,y,x+.5,y+.5))(*np.mgrid[5862:5877:.5,15900:15911:.5])]))):
  if tile.area<.0001:continue
  for tri in sh.get_parts(sh.constrained_delaunay_triangles(tile)):
   f.tri(*[(x,y,ground(x,y)+.035) for x,y in list(tri.exterior.coords)[:3]],tan,True)
print('surveyed sandy car plots',len(sand_traces),'service',round(service.area,2))
for j,(p,g) in enumerate(features('地块')):
 k=p['kind']
 if k in ('pier','quay'):jetty(j,g)
 # stall_k is a marked parking bay, never a sales booth.
def family_side_gate():
 # Ease the hump between the two existing yards. Do not move foundations.
 centre=Point(5906.55,15831.)
 sample=local(centre,5)
 dx,dy=xx[sample]-centre.x,zz[sample]-centre.y
 length=hypot(4.2,1.9)
 u,v=(dx*4.2-dy*1.9)/length,(dy*4.2+dx*1.9)/length
 falloff=ease((3.45-abs(u))/1.5)*ease((3.1-abs(v))/1.91)
 falloff*=ease((sh.distance(sh.points(xx[sample],zz[sample]),plots)-.25)/.5)
 surface[sample]+=falloff*(3.178-.261*u-surface[sample])
 # Use one elevation per post. Neighbouring rails meet the same post on slopes.
 link=LineString([(5905.6,15828.9),(5907.5,15833.1)])
 for direction,anchor in [(1,(5903.7,15824.6)),(-1,(5909.4,15837.2))]:
  span=link.length/2-.825
  end=0 if direction>0 else link.length
  pts=[Point(anchor),link.interpolate(end),link.interpolate(end+direction*span)]
  for a,b in zip(pts,pts[1:]):
   n=round(a.distance(b)/.87)
   ang=atan2(b.y-a.y,b.x-a.x)
   for i in range(n+1):
    if i==0 and (a!=pts[0] or direction<0):continue
    q=LineString([a,b]).interpolate(i/n,normalized=True)
    f=Frame(q.x,q.y,ground(q.x,q.y),ang,'fenceGate')
    f.b(0,0,.427,.137,.137,1.1,'a4754d',True)
    f.b(0,0,.979,.163,.163,.085,cream)
   for i in range(n):
    left,right=[LineString([a,b]).interpolate(j/n,normalized=True) for j in (i,i+1)]
    f=Frame(left.x,left.y,ground(left.x,left.y),ang,'fenceGate')
    for z in (.29,.679):
     def rim(pt):
      return [(left.distance(pt),y,ground(pt.x,pt.y)-f.h+z+h) for y,h in ((-.049,-.055),(-.049,.055),(.049,.055),(.049,-.055))]
     l,r=rim(left),rim(right)
     for k in range(4):f.q(l[k-1],l[k],r[k],r[k-1],tan,True)
family_side_gate()
for j,(p,g) in enumerate(features('线状物')):
 if p['kind'] not in ('fence','hedge'):continue
 if p['kind']=='fence':
  if list(g.coords)==[(5906.7,15833.),(5907.8,15831.7),(5905.1,15829.3)]:continue
  if list(g.coords)==[(5903.7,15824.6),(5905.6,15828.9)]:continue
  if list(g.coords)[:2]==[(5907.5,15833.1),(5909.4,15837.2)]:g=LineString(list(g.coords)[1:])
 for a,b in zip(list(g.coords),list(g.coords)[1:]):
  L=math.dist(a,b);n=max(1,round(L/.96))
  for m in range(n):
   pos=np.array(a)+(np.array(b)-a)*(m+.5)/n
   if keep.contains(Point(*pos)) or drive_map.distance(Point(*pos))<.42 or car_space.distance(Point(*pos))<.28:continue
   x,y=pos;f=Frame(x,y,ground(x,y),atan2(b[1]-a[1],b[0]-a[0]),'fence'+str(j//7))
   margin=hard.distance(Point(x,y))
   if p['kind']=='hedge':
    if margin>.11:bushes(f,min(.57,margin*.48))
   elif LineString([a,b]).distance(hard)<.1 and hard.distance(LineString([pos-(np.array(b)-a)*.5/n,pos+(np.array(b)-a)*.5/n]))<.095:continue
   else:
    for sg in [.29,.679]:f.b(0,0,sg,L/n+.018,.106,.123,tan,True)
    f.b(-L/n*.48,0,.427,.126,.132,1.1,'a4754d',True)
    f.b(-L/n*.48,0,.979,.163,.163,.085,cream)
from frontage import bend,planter
from kerbs import construct
# A single continuous crossfall through the western bend. Match the existing
# contours outside it, and keep the two house foundations undisturbed.
sample=local(bend,16)
u,v=xx[sample]-bend.x,zz[sample]-bend.y
distance=np.hypot(u,v)
rise=(ground(bend.x,bend.y+7)-ground(bend.x,bend.y-7))/14.
tilt=(ground(bend.x+7,bend.y)-ground(bend.x-7,bend.y))/14.
protected=plots.union(gate)
grade_mix=ease((11.2-distance)/4.1)*ease((sh.distance(sh.points(xx[sample],zz[sample]),protected)-.3)/1.7)
target=ground(bend.x,bend.y)+v*np.clip(rise,-.072,.072)+u*np.clip(tilt,-.042,.042)
surface[sample]+=grade_mix*(target-surface[sample])

lift=construct(Frame,verge_details.tie_ins(ground,profiles),paving,features,collision,gate.buffer(-.51),entries,crosscuts,carriage,footway)
# Low coral-stone planting ring. Keep the outer paving exposed beside the kerb.
def garden():
 x,y=planter.coords[0]
 f=Frame(key='Planter')
 rr=random.Random(12101)
 def pt(a,r,z):
  u,v=x+cos(a)*r,y+sin(a)*r
  return u,v,ground(u,v)+.025+z
 for j in range(32):
  a=j*tau/32;b=a+tau/32
  f.tri(pt(0,0,.25),pt(a,1.80,.116),pt(b,1.80,.116),'826544')
  b-=.006
  tint=rr.choice(['e7d2a6','ddc49f','e3c79d','ead8b3'])
  for lo,hi,col in [((1.93,-.06),(1.93,.095),'b08f6d'),((1.93,.095),(1.9,.146),tint),((1.9,.146),(1.71,.146),tint),((1.71,.146),(1.71,.07),'9d7655')]:
   f.q(pt(a,*lo),pt(b,*lo),pt(b,*hi),pt(a,*hi),col,True)
 for j in range(110):
  r=1.56*sqrt(j/110)
  a=j*2.4
  z=.21-.108*r/1.56
  size=rr.uniform(.22,.4)*(1.21-r*.32)
  if j<8:plume(f,*pt(a,r,z),.44,.69,'6d9841',a)
  else:bed(f,*pt(a,r,z),size,rr.choice(['fff3cc','ffbf52','ffe299','e68963']),j*9,j%3!=0)
garden()
from courts import lay, bed as driveway_bed
back_edges={}
for j,g in enumerate(drives):
 f=Frame(key='Drive'+str(j))
 z=pads[j][2]
 # The private brick course ends at the back of the public slabs.
 # The walk already covers the throat. Avoid coplanar faces there.
 base=g.difference(footway.buffer(-.016))  # overlap the cut by 16 mm for float32 sampling
 if j>=6:
  profile=next(row for row in profiles if row[0]==j)
  back_edges[str(j)]=lay(j,base,profile)
  driveway_bed(f,base,profile,back_edges[str(j)],ground)
  continue
 for part in sh.get_parts(sh.constrained_delaunay_triangles(base)):
  tri=list(sh.orient_polygons(part).exterior.coords)[:3]
  f.tri(*[(x,y,z+.042) for x,y in tri],'c9b99d',True)
 for loop in sh.get_parts(sh.orient_polygons(base)):
  for a,b in zip(loop.exterior.coords,list(loop.exterior.coords)[1:]):
   f.q((*a,z-.22),(*b,z-.22),(*b,z+.042),(*a,z+.042),'a29170')
surface[strand_slice]+=strand_delta
# Resolve the final model against the same survey order used by park().
tyres=verge_details.tread_points(root/'game/shell')
# Do not resample the chassis at the centre after adjusting the four
# tyres. A changed corner can also contribute to that centre sample.
rest_levels={name:ground(x,y) for name,x,y,_ in yard_cars}
verge_details.settle_yards(surface,xx,zz,ground,yard_cars,hard.union(plots),tyres)
shell_court=sh.union_all([g for p,g in features('地块') if p['kind']=='court'])
# Keep vegetation off the repositioned vehicle as well as the original track.
car_space=car_space.union(sh.union_all([worldpoly(Frame(x,y,0,a),box(-2.24,-1.03,2.24,1.03)) for _,x,y,a in yard_cars]))
import chime_square,carports,harbour_props,yard_surfaces,grove
square=chime_square.area()
grade(Point(5909.2,15916.6).buffer(4.3),6.79,2.4)
piers=sh.union_all([g.buffer(0) for p,g in features('地块') if p['kind'] in ('pier','quay')])
public_parking=carports.build(features,ground)
courtyards=yard_surfaces.build(features,ground,paving)
def village_pavilion(base,rng):
 owners.begin(2168)
 chime_square.pavilion(base,rng)
 owners.end(2168)
facilities=chime_square.build(ground,village_pavilion)
deck_clearance=sh.union_all([piers.buffer(.84),public_parking.buffer(.23),courtyards,facilities])
counts=defaultdict(int)
positions=[]
parked=[]
cars=[]
plain_cars=0
pavement=sh.union_all([g.buffer(0) for p,g in paving() if p["material"]=="人行道石板"])
# Relocate verge furniture with the kerb. Never shift houses or parking pads.
from shapely.ops import nearest_points
verge=carriage.buffer(.43)
# Replace the survey's obsolete spiral and its obstructing palm.
def furniture():
 for p,g in features('小物件'):
  k=p['kind']
  if k in ('shells','chime','palm') and square.covers(g):continue
  if k=='bin' and g.equals(Point(5840.6,15820.6)):g=Point(5838.85,15818.4)
  if k=='tableset' and g.equals(Point(5807.1,15985.4)):g=Point(5808.85,15984.6)
  if k=='ladder' and g.equals(Point(5769.1,15800.2)):g=Point(5769.24,15800.94)
  if k=='palm' and g.equals(Point(5952.8,15846.4)):g=Point(5950.6,15847.8)
  yield p,yard_point(p,g)
 for x,y in chime_square.PLAN['palms']:
  yield dict(kind='palm',scale=.87),Point(x,y)
 yield dict(kind='palm',angle=1.2,scale=.8),Point(5706,15914.6)
 for x,y,k,a,size in [(5871.1,15744.3,'coral_a',.4,1.4),(5870.6,15745.4,'coral_c',2.9,1.3),
                       (5878.5,15748,'coral_b',1.5,1.3),(5879,15746,'coral_d',.1,1.48)]:
  yield dict(kind=k,angle=a,scale=size),Point(x,y)
for j,(p,g) in enumerate(furniture()):
 k=p['kind']
 if k in ('lamp','yield','sign','lantern') and verge.covers(g):
  g=nearest_points(g,verge.boundary)[1]
 if k=='crate' and carriage.distance(g)<.82:continue
 x,y=g.coords[0];h=ground(x,y)+lift(x,y)
 if k=='lamp' and piers.covers(g):h=2.11
 if k=='umbrella':
  # Nearest supporting plank, keeping the marker in the survey untouched.
  import shapely.ops
  dock=next(poly for prop,poly in features('地块') if prop['kind']=='pier')
  if atlas is None:x,y=shapely.ops.nearest_points(dock.buffer(-1.55),g)[0].coords[0]
  h=2.1
 if k in harbour_props.KINDS or k in ('greens','psign','arrow','evpost','paypost','bayg','bayh','giveway','cport_w','solcan'):
  if k=='swimrope':h=0.
  if piers.distance(g)<.18 and not k.startswith('coral'):h=2.11
  if k in ('ladder','bollard','hoist','shellheap') and y<15810:h=2.11
  a=p.get('angle',0.)
  positions.append([k,x,y,h,a])
  counts[k]+=1
  if k in harbour_props.KINDS:
   f=Frame(x,y,h,a,'Harbour%d_%d'%(x//36,y//36))
   harbour_props.build(f,k,p.get('scale',1.))
   if k=='hammock':
    for side in (-1,1):
     u,v,_=f.at(side*2.15,0)
     palm(Frame(u,v,ground(u,v),a,f.key),.91)
  continue
 if h<-.18 and k not in ['ferryboat_s','outrig','dinghy','lighter']:h=2.1
 if k in ('palm','bush','round','orange_t') and (drive_map.distance(g)<.51 or car_space.distance(g)<.48):continue
 if keep.contains(g) and k not in ['bell','awning_b','shells','palm']:continue
 a=p.get('angle',0);s=p.get('scale',1.)
 if (k,x,y) in fixtures:
  x,y,a=fixtures[k,x,y]
  h=ground(x,y)+lift(x,y)
 f=Frame(x,y,h,a,'objects%d_%d'%(x//36,y//36))
 positions.append([k,x,y,h,a])
 if k in ['palm','banana']:palm(f,s,k=='banana')
 elif k in ['round','orange_t','pottedtree']:green(f,s)
 elif k in ['bench']:bench(f,1.91,pine)
 elif k in ['bush','flowerbed','blooms']:
  if hard.distance(g)>.16:bushes(f,min(.65,hard.distance(g)*.46))
 elif k in ('grate','tactile'):
  verge_details.mount(f,k)
 elif k in ('sp_25','sp_35'):
  f.rod((0,0,-.04),(0,0,2.15),.044,pine)
  f.rod((0,0,2.15),(0,.063,2.15),.338,red,n=32)
  f.rod((0,.063,2.15),(0,.071,2.15),.275,cream,n=32)
  f.rod((0,0,2.15),(0,-.009,2.15),.336,'849894',n=32)
  # A snail silhouette marks slow traffic, without written speed signs.
  f.rod((-.177,.093,2.045),(.184,.093,2.045),.031,pine)
  f.rod((.114,.093,2.05),(.172,.093,2.173),.037,pine)
  for dx in (-.045,.045):
   f.rod((.171,.093,2.163),(.171+dx,.093,2.223),.011,pine)
  f.rod((-.051,.075,2.169),(-.051,.091,2.169),.126,pine,n=26)
  for j1 in range(26):
   def spiral(t):return (-.051+cos(t*.297)*.004*t,.1,2.169+sin(t*.297)*.004*t)
   f.rod(spiral(j1),spiral(j1+1),.009,cream)
 elif k in ['lamp','lantern','yield','sign']:
  # Clear the grocery's 2.6 m deep eave trim. Keep the corner lamp below the canopy.
  under_eave=(k=='lamp' and hypot(x-5860.72,y-15893.89)<.08)
  z,r=(2.104,.177) if under_eave else (3.01,.235)
  f.rod((0,0,-.13),(0,0,z-.13),.099,pine,.065,7,True)
  lamp(f,0,0,z,r)
 elif k=='barrel':barrel(f,0,0)
 elif k in ['basket','crate']:crates(f,2)
 elif k.startswith('car') or k=='van':
  # The unspecified paint choices stay independent of vegetation RNG.
  palette="465d77 598da0 5f8157 5f8157 a55c69 d19648 5f8157 465d77 5f8157 5f8157 d19648 418378 bd5743 465d77 418378".split()
  colour=palette[plain_cars%len(palette)]
  if k in ('car','car2','van'):plain_cars+=1
  driveway=next((i for i,plot in enumerate(drives) if plot.covers(g)),None)
  model=variant(k,len(cars),driveway!=None)
  if driveway!=None:
   # Smallest longitudinal correction that keeps both axles and bumpers on the plot.
   half=specs[model][0]/2
   bounds=rotate(box(-half,-1.07,half,1.07),a,(0,0),use_radians=True)
   safe=drives[driveway].buffer(-.045)
   for nudge in sorted(range(-130,131),key=abs):
    u=x+.01*nudge*cos(a);v=y+.01*nudge*sin(a)
    body=translate(bounds,u,v)
    if safe.covers(body) and body.distance(pavement)>.02:break
   else:
    # Existing older plots can have a separate apron, invisible in the dvf polygon.
    u,v=x,y
    if driveway>=6:raise ValueError((x,y,'parking geometry'))
   height=pads[driveway][2]+.048
   parked.append([driveway,x,y,u,v,a,k])
   x,y,h=u,v,height
   colour={'car_r':'be5846','car_b':'547fa4','car_g':'568973'}.get(k,colour)
  if service.covers(g):h=ground(x,y)+.035
  elif driveway is None:
   h=rest_levels[model]+(.021 if shell_court.covers(g) else 0.)
  positions[-1]=[k,x,y,h,a]
  park(x,y,h,a,model,{'car_g':'658b78','car_r':'b64d38','car_w':'f0dfbd','car_v':'78758d','car_b':'497a9b','car_y':'dfa341'}.get(k,colour))
 elif k in ['cloth','chime','bell','ropecoil','lifering']:
  for v in [-1,1]:f.rod((v*.846,0,-.18),(v*.846,0,2.16),.06,timber)
  f.b(0,0,2.092,1.85,.107,.12,tan)
  if k in ['ropecoil','lifering']:
   for n in range(20):
    def rt(j):return (.52*cos(j*tau/20),0,1.499+.52*sin(j*tau/20))
    f.rod(rt(n),rt(n+1),.081,cream if n%5==1 else (red if k=='lifering' else tan))
  elif k in ['bell','chime']:
   for v in [-1,0,1]:
    f.rod((v*.384,0,2.06),(v*.384,0,1.79),.019,dark)
    f.rod((v*.384,0,1.514),(v*.384,0,1.79),.146,gold,.068)
    f.ball(v*.384,0,1.473,.051,timber)
  else:
   for n in range(3):f.b((n-1)*.53,0,1.57,.482,.04,.971,[cream,blue,accent][n])
 elif k in ['zeb6','zeb4','zeb8']:
  pass # Terrain-conforming paint in streets.bin.
 elif k=='sandpit':
  for q in range(4):f.sub(0,0,0,q*pi*.5).b(0,1,.047,2.,.121,.21,tan)
 elif k in ['shells','stone','drift']:
  for t1 in range(7):
   q=U(-.5,.5);v=U(-.5,.5)
   f.ball(q,v,.065,U(.089,.21),pick([tan,'f6d2a6',cream,'db9081']),1,.62,5)
 elif k in ['ferryboat_s','outrig','dinghy','lighter']:vessel(Frame(x,y,0,a,f.key),1.64 if k=='ferryboat_s' else .834)
 elif k=='crane_b':
  f.rod((0,0,0),(0,0,5.93),.23,timber,solid=True)
  f.rod((0,0,4.84),(4.84,0,5.03),.176,timber)
  f.rod((0,0,5.86),(4.84,0,5.03),.037,dark)
  f.rod((4.7,0,5.03),(4.7,0,2.36),.038,dark)
  f.b(4.7,0,2.19,.42,.42,.47,gold)
 elif k=='umbrella':
  f.rod((0,0,0),(0,0,2.47),.064,timber)
  f.rod((0,0,2.22),(0,0,2.96),1.46,red,.06,10)
 else:continue
 counts[k]+=1
# Coastal windbreaks are part of the ground cover, outside the surveyed village.
for i in range(1970):
 x=U(5540,6111);y=U(15773,16232);h=ground(x,y)
 if h<2.55 or (5680<x<6018 and y<16013) or sin(x*.055+y*.04)+sin(y*.074-x*.013)<.57:continue
 f=Frame(x,y,h,0,'wind%d_%d'%(x//48,y//48))
 if i%4 in (0,1):continue
 else:bushes(f,U(.89,1.84))
# Add garden masses where the survey reserves sand plots, away from access.
garden_exclusion=sh.union_all([carriage.union(footway).buffer(.82),planter.buffer(3.2),square,deck_clearance,Point(5865.9,15813).buffer(7.3)])
sh.prepare(garden_exclusion)
for p,g in features('地块'):
 if p['kind'] not in ('sandlot','park'):continue
 for j in range(13):
  pt=g.boundary.interpolate(U(0,1),normalized=True)
  if garden_exclusion.intersects(pt) or car_space.distance(pt)<1.1 or drive_map.distance(pt)<.72 or keep.distance(pt)<1.76 or ground(pt.x,pt.y)<2.28:continue
  x,y=pt.x,pt.y
  f=Frame(x,y,ground(x,y)-.09,0,'greens%d_%d'%(x//39,y//39))
  if j in (2,8):green(f,U(.75,1.37))
  elif j in (4,10) and p['kind']=='park':palm(f,U(.69,1.06))
  else:bushes(f,U(.47,1.17))
# Salt-tolerant clusters along the banks, leaving lanes and all entrances clear.
rng.seed(43488)
roads=sh.union_all([r for v,r in paving()])
free=sh.union_all([deck_clearance,keep.buffer(.57),drive_map.buffer(.34),track,service,car_space.buffer(.16),roads.buffer(.21)]+[g.buffer(.19) for p,g in features('地块') if p['kind'] in ('parking','pkwalk','pkisle')])
sh.prepare(free)
wild=grove.plant(ground,sh.union_all([roads,gate,public_parking,drive_map,car_space]),free)
for i in range(2800):
 x=U(5520,6130);y=U(15779,16245);h=ground(x,y)
 if not .95<h<3.45 or y<15833 or free.intersects(Point(x,y)):continue
 if sin(x*.092+y*.026)+cos(y*.141-x*.038)<.24:continue
 f=Frame(x,y,h,0,'coast%d_%d'%(x//52,y//52))

 for j in range(7):
  u=x+U(-3.31,3.31);v=y+U(-2.31,2.31)
  if ground(u,v)<.67 or free.intersects(Point(u,v)):continue
  r=U(.31,.85);b=Frame(u,v,ground(u,v)-.068,0,f.key)
  if j%4==0:b.ball(0,0,.04,.67*r,pick(['c89c7b','d6b899','ae927f']),1.33,.72,6)
  else:plume(leaf_frame(b),0,0,.02,r,r*U(1.,1.57),pick(['6e954c','729b53','88a43a','4b8162']),i)
# Kilometre anchored seed points. Runtime instancing draws only nearby tufts.
cover=[]
field=np.asarray(mask)
for j in range(20400):
 x,y=(U(5522,6134),U(15767,16251)) if j<12900 else (U(5682,6012),U(15790,15989))
 h=ground(x,y)
 if h<.69 or free.intersects(Point(x,y)):continue
 wave1=sin(.128*x+.228*y)+sin(.16*y-.371*x)+.66*sin(x*.044-y*.069)
 if wave1<-.55 and j<12900:continue
 for i in range(11):
  u=x+U(-2.17,2.17);v=y+U(-1.37,1.37)
  if free.intersects(Point(u,v)) or field[int((v-oz)*R),int((u-ox)*R),0]>53:continue
  ht=ground(u,v)
  if ht<.6:continue
  scale=U(.64,1.27)*(.66 if j>=12900 else 1.)
  kind=1 if ht<2.34 else (2+j%3 if wave1>.79 and j%5 in (1,2) else 0)
  cover.append((u,ht-.034,v,scale,U(0,tau),kind))
# Use the same meadow instances across the whole garden, independent of
# the shape of the parking area. Fewer, shorter blades on worn ground.
lawn_rng=np.random.default_rng(247103)
exclusion=sh.union_all([deck_clearance,keep.buffer(.14),roads.buffer(.10),car_space.buffer(.12)]+[
 g.buffer(.12) for p,g in features('地块') if p['kind'] in ('parking','pkwalk','pkisle')])
sh.prepare(exclusion)
footprints=[]
for i,x,y,a,road_end,end,h in profiles:
 if i<6:continue
 footprints.append(worldpoly(Frame(x,y,h,a),box(back_edges[str(i)],-1.465,end+.05,1.465)))
brickwork=sh.union_all(footprints)
for i,x,y,a,road_end,end,level in profiles:
 if i<6:continue
 points=lawn_rng.uniform(-8.4,8.4,(3120,2))
 for dx,dy in points:
  r=hypot(dx,dy)
  if r>8.4:continue
  u=x+dx;v=y+dy
  density=.49+.21*sin(2.72*u+v)+.18*sin(3.16*v-u)+.12*cos(7*u-4.39*v)
  if lawn_rng.random()>density*min(1.,(8.4-r)/3):continue
  if field[int((v-oz)*R),int((u-ox)*R),0]>30:continue
  pt=Point(u,v)
  if exclusion.intersects(pt):continue
  gap=brickwork.distance(pt)
  if gap<.065:continue
  size=lawn_rng.uniform(.134,.36)*(.78+.35*density)*min(1.,.43+gap)
  if gap<.55*size:continue
  ht=ground(u,v)
  along=dx*cos(a)+dy*sin(a);across=abs(dy*cos(a)-dx*sin(a))
  if drives[i].covers(pt):
   rise=1.-np.clip(max((across-1.50)/.164,(back_edges[str(i)]-.035-along)/.132),0.,1.)
   ht=max(ht,ht-.017+rise*(level+.059-ht))
  cover.append((u,ht-.012,v,size,lawn_rng.uniform(0,tau),0))
# Tufts spread beyond their seed, including on elevated quay planks.
grass=np.asarray(cover,'<f4')
block=sh.union_all([deck_clearance,roads,brickwork,service,drive_map.buffer(-.08)])
sh.prepare(block)
cover=grass[~sh.contains_xy(block,grass[:,0],grass[:,2])]
np.array(clusters,dtype='<f4').tofile(dest/'festoons.bin')
print('grass clumps',len(cover),'leaf clusters',len(clusters))
(dest/'meadow.bin').write_bytes(np.asarray(cover,'<f4').tobytes())
meta=dict(grove=wild,chimes=[[x,ground(x,y)+3.65,y] for x,y in chime_square.PLAN['poles']],source=hashlib.sha256(src.read_bytes()).hexdigest(),homes=addresses,back_edges=back_edges,objects=counts,positions=positions,pads=pads,parked=parked,cars=cars,origin=[ox,oz],size=[W,D],resolution=R)
def write(path):
 with path.open('wb') as fp:
  emit(fp,surface.astype('<f4').tobytes());emit(fp,mask.tobytes())
  emit(fp,np.asarray(collision,'<f4')[:,:,[0,2,1]].tobytes())
  meta['groups']=[]
  total=0
  for k,fs in groups.items():
   if not fs:continue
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
 print('triangles',total,'collision',len(collision),'groups',len(meta['groups']),'props',sum(counts.values()))
 (dest/'island.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),encoding="utf-8",newline="\n")
scratch=dest/'island.tmp'
write(scratch)
scratch.replace(dest/'island.bin')
owners.write(dest/'island_owners.json',meta)
