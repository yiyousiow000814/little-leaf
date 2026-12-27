from pathlib import Path
import json,sys,os,zlib,struct
from math import *
import numpy as np
from shapely.geometry import shape
rev=Path(os.environ["CAFE_OUT"])
m=json.loads(Path("game/shell/island.json").read_bytes())
if not (rev/'new道路.json').exists():
 from survey import load
 a=load(Path(os.environ['SOURCE740']))
 for k in ['道路','房子','地块','小物件','线状物']:
  (rev/('new'+k+'.json')).write_text(json.dumps(a[k+'.geojson']['features']))
def camera_rows(rows):
 return json.dumps(json.loads(json.dumps(rows),parse_float=lambda f:round(float(f),5)),separators=(',',':'))
shots=[];index={}
def at(eye,aim,fov):
 index.setdefault(key,[]).append(len(shots))
 shots.append([1,eye,aim,eye,aim,fov])
def top(x,y,h,a,t,dist,fov=54):
 at([x+sin(a)*dist,h+t,y+cos(a)*dist],[x,h+.6,y],fov)
for d in m['homes']:
 key=str(d['id'])
 def point(p):
  x,y,z=p;u,v=d['vector']
  return [d['door'][0]+x*v+y*u,d['base']+z,d['door'][1]-x*u+y*v]
 def view(a,b,fov=65):at(point(a),point(b),fov)
 a=d['source']['parts'][0];w=a['w'];dep=a['d']
 if key=='2488':
  for x,y,h in [(0,6,3.65),(-3.35,6,4.6),(4.7,6.6,4.42),(-.6,5.05,3.69),(2.3,7,5.3),(-5.3,6.8,3.25),(3.7,8.8,7.25),(1,5.8,2.01)]:view((x,y,h),(.64,-.1,3.31),72 if y<6.8 else 62)
  view((-.22,-.61,1.74),(0,-4,1.36),76);view((3,-5.17,2.04),(-2.8,-2.16,1.25),73)
  view((-2.56,-4.56,1.86),(-5.2,-5.38,1.2),55);view((8.92,-3.14,1.875),(6.44,-5.6,.85))
  view((-.4,4.54,3.82),(0,1.16,4.42),49);view((1.,-2.49,1.6),(3,-.896,1.1))
  view((-.11,-3.05,1.651),(-1.5,-4.713,.77),53);view((2.3,-4.76,1.56),(4.14,-6.1,.86))
  view((-3.8,3.14,1.66),(-4,.771,.46));view((4.1,3.28,1.426),(3.2,.961,.73))
 elif key in ['12108','2324']:
  grill=key=='2324'
  for x in [0,-4.2,5.1,-2]:
   view((x,14.3 if grill else 12,4.8 if not x else 5.3),(0,-2.68,5.44 if grill else 3.33),50 if grill else 42)
  view((-3.6,5.45,1.63),(-1.05,0,1.63));view((2.9,5.25,1.85),(0,.32,1.95))
  if grill:
   view((-.741,-.62,1.59),(0,-5,1.5))
   view((3.12,-3.86,1.8),(0,-5,1.013),61)
   view((.941,-3.77,1.78),(0,-5,.98),59)
   view((-3.22,2.37,1.72),(-3,.2,.741),51)
   view((-1.42,6.36,2.648),(0,1.21,3.166),40);view((-2.64,-6.76,1.66),(.6,-8.51,1))
  else:
   view((-.37,-.52,1.79),(-.85,-4.66,1.23),75);view((-2.25,-5.33,1.61),(.26,-2.1,1.35),74)
   view((-2.633,2.446,1.214),(-2.976,.634,.507),48)
   view((-1.22,-2.74,1.69),(-4.07,-4.78,1.13),58)
   view((-.96,5.35,2.729),(0,1.68,2.91),38)
   view((2.56,-2.52,1.46),(3.17,-.31,.778))
 else:
  view((0,6.01,2.35),(0,-.4,2.14),67)
  view((-3.31,5.92,2.31),(0,-.8,2.05),67)
  view((2.83,4.31,2.08),(0,-.46,1.78),74)
  view((0,2.734,1.654),(0,-.1,1.534),74)
  view((0,-.42,1.745),(0,-3.4,1.32),88)
  view((.086,-1.47,1.81),(-2.97,-2.968,1.18),83)
  view((-.091,-1.47,1.81),(2.97,-2.98,1.18),83)
  view((0,-1.63,1.62),(0,.8,1.53),80)
with open('game/shell/island.bin','rb') as f:
 _,n=struct.unpack('<II',f.read(8));heights=np.frombuffer(zlib.decompress(f.read(n)),'<f4').reshape(m['size'][1]+1,-1)
def ground(x,y):return float(heights[round(y-15711),round(x-5457)])
roads=json.loads((rev/'new道路.json').read_bytes())
for n,d in enumerate(roads):
 key='R%02d'%(n+1);l=shape(d['geometry'])
 for frac in [.32,.68]:
  x,y=l.interpolate(frac,normalized=True).coords[0]
  x2,y2=l.interpolate(frac*l.length+min(6,l.length*.26)).coords[0]
  h=ground(x,y);top(x,y,h,atan2(x-x2,y-y2),14,8,65)
  at([x,h+1.92,y],[x2,ground(x2,y2)+1.12,y2],68)
for n,(x,y,a,w) in enumerate(json.loads(Path('game/shell/crossings.json').read_bytes())):
 key='Z'+str(n+1)
 for h in [8,2.1]:top(x,y,ground(x,y),a+.71,h,6.6,63)
for k in m['objects']:
 key='P'+k
 choices=[p for p in m['positions'] if p[0]==k]
 if not choices:continue
 for j in range(3):
  _,x,y,h,a=choices[j*len(choices)//3]
  size=2 if k in ['palm','ferryboat_s','crane_b','lighter','round','banana','orange_t'] else .61 if k in ['grate','shells','shellheap','flowerbed','blooms'] else 1
  if k in ['ferryboat_s','outrig','dinghy','lighter']:h=0
  top(x,y,h+size*.39,a+j*2.1,2.64*size,3.51*size,56)
key='overview'
for x,y,h in [(5825,15880,242),(5826,15832,96),(5827,15950,80),(5798,15996,47),(5903,15843,55),(5868,15808,46)]:top(x,y,3,-.35,h,.67*h,62)
(rev/'views.json').write_text(camera_rows(shots))
(rev/'index.json').write_text(json.dumps(index))
print(len(shots),len(index))
# Supplemental street-facing views for tight sites, detail and shoreline.
shots=[];index={}
for d in m['homes']:
 key=str(d['id'])
 if key=='2488':
  for x,y,z in [(-.04,4.67,3.49),(-1.97,4.37,3.36),(2.31,4.68,3.78),(4.91,5.66,3.71),(6.8,5.8,4.4),(-6.9,5.9,3.51),(-2.14,5.72,3.4),(-1.2,5.24,4.12),(3.15,5.18,3.21)]:
   view((x,y,z),(.08,-.3,3.43),87 if y<5 else 76)
  view((-.7,3.92,2.11),(0,.122,1.75),70)
  view((1.12,3.676,4.65),(0,1.047,4.639),59)
  view((-.22,-.77,1.74),(0,-4,1.36),76)
  view((9.516,.84,2.984),(8,-4.03,1.386),72)
 if key=='2023':
  view((4,12.5,5),(-1,-3,3.85),62);view((-6,10,4),(0,-2,3),65);view((-.5,4,4),(-3,-3.5,2),80)
 if key in ['12108','2324']:
  for v in json.loads((rev/'index.json').read_bytes())[key]:
   index.setdefault(key,[]).append(len(shots));shots.append(json.loads((rev/'views.json').read_bytes())[v])
for p in m['positions']:
 k,x,y,h,a=p
 if k in ['lighter','ferryboat_s','outrig','dinghy']:
  key='P'+k
  for j in [-1,1]:top(x,y,0,a+1.32*j,4.1,7 if k!='ferryboat_s' else 10,59)
key='quay'
for x,y in [(5786,15791),(5858,15768),(5834,15778),(5916,15834),(5821,15828),(5866,15892),(5800,15895),(5898,15990)]:top(x,y,3,-.5,25,21,65)
(rev/'extras.json').write_text(camera_rows(shots))
(rev/'detail.json').write_text(json.dumps(index))
print(index)
shots=[];index={}
key='2488';d=next(d for d in m['homes'] if d['id']==2488)
for y in [3.38,3.77,4.,4.19]:
 for x in [-.48,-1.19,.0]:
  view((x,y,3.474),(.08,-.1,3.46),[107,100,97,94][[3.38,3.77,4.,4.19].index(y)])
for x in [1.6,3.42,5.67,7.78,-3.9]:
 view((x,4.17,3.19),(0,-.6,3.11),86 if abs(x)<4 else 80)
for y in [6,7,8.5,9,10]:
 view((0,y,8.6),(1,-1,2.8),66)
for x in [-2,-1,0,1,2]:
 view((x,4.15,2.1),(0,0,2.87),92)
for k in ['12108','2324']:
 d=next(d for d in m['homes'] if str(d['id'])==k)
 for x in [-3.7,.1,4.5]:
  view((x,14.6,3.76),(0,-3,5 if k=='2324' else 3.23),52 if k=='2324' else 39)
 for x in [-2,2]:view((x,2.44,1.21),(0,.46,2.55),81)
d=next(d for d in m['homes'] if d['id']==12162)
for x in [-3,3]:view((x,3,1.24),(x,.0,1.67),75)
(rev/'last.json').write_text(camera_rows(shots))
shots=[];index={}
for d in m['homes']:
 key=str(d['id'])
 a=d['source']['parts'][0];u,v=d['vector'];cx=a['x'];cy=a['y']
 if key=='2488':cx+=1.76*v;cy-=1.76*u
 span=max(a['w']*.66,a['d'])+1.8
 if key in ('2324','2488','12108'):span+=2.52
 at([cx,d['base']+20,cy],[cx-u*.01,d['base'],cy-v*.01],54)
 shots[-1].extend([span,18.12])
for k in ['2488','12108','2324']:
 d=next(d for d in m['homes'] if str(d['id'])==k)
 for x,y,z in [(-6,24,10),(1,24,10),(7,24,10),(-6,19,12),(2,19,12),(7,19,12)]:
  view((x,y,z),(1 if k=='2488' else 0,-2,5.4 if k=='2324' else 3.24))
  shots[-1].extend([10.8 if k=='2488' else 9.62 if k=='12108' else 14.46,y-2])
(rev/'cut.json').write_text(camera_rows(shots))
shots=[];d=next(d for d in m['homes'] if d['id']==2488)
for y in [3.3,3.85,4.38]:
 for x in [-1.1,-.4,.27]:
  view((x,y,2.09),(.04,-.1,2.96),99 if y<3.5 else 93)
for x in [-1.,.5,2,3.4]:
 for z in [5.7,7.1,8.5]:
  view((x,23,z),(1,-.7,3.445),52)
  shots[-1].extend([10.7,20.4])
for i in [2324,12108,2488]:
 d=next(d for d in m['homes'] if d['id']==i)
 for x in [-2,0,2]:
  view((x,3.2,1.73),(0,.22,1.61),75)
(rev/'face.json').write_text(camera_rows(shots))
shots=[]
for k,x,y,h,a in m['positions']:
 if k in ['lighter','ferryboat_s','outrig','dinghy']:h=0
 size=2.1 if k in ['palm','ferryboat_s','crane_b','lighter','round','banana','orange_t'] else .54 if k in ['grate','shells','shellheap','flowerbed','blooms'] else 1
 top(x,y,h,a+.49,5.61*size,3.71*size,55)
(rev/'objects.json').write_text(camera_rows(shots))
shots=[];d=next(d for d in m['homes'] if d['id']==2488)
for y in [3.37,3.63,3.86]:
 for x in [-1.27,-.89,-.59,-.23]:
  view((x,y,2.42),(0,-.72,3.628),105 if y<3.5 else 100)
for x in [-.5,-1.12,1.,2.5]:
 view((x,3.73,2.12),(0,-.46,3.42),102)
for x in [-1.5,-5.,5.]:
 view((x,4.72,7.94),(.14,-1.46,2.51),79)
(rev/'front.json').write_text(camera_rows(shots))
bays=[(5871.2,15949.4),(5971.5,15927.),(5842.5,15874.),(5846.8,15853.2),(5843.9,15846.3),(5839.,15828.2)]
shots=[]
for i,(x,y) in enumerate(bays):
 _,_,h=min(m["pads"],key=lambda v:hypot(x-v[0],y-v[1]))
 for angle in [0,pi/2,pi,pi*1.5]:
  top(x,y,h,angle,9.2,4.1,53)
 for a in range(4):top(x,y,h,.46+a*pi/2,3.27,5.85,59)
(rev/'bays.json').write_text(camera_rows(shots))

shots=[]
for kind,x,h,y,a,c in m.get('cars',[]):
 for b in [.67,2.41,-.84,-2.48,0,pi,1.57,-1.57]:
  at([x+cos(a+b)*4.84,h+2.13,y+sin(a+b)*4.84],[x,h+.81,y],41)
(rev/'fleet.json').write_text(camera_rows(shots))
