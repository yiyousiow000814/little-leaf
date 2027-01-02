"""Rebated hinge and hanger components, measured from each opening."""
from math import cos, sin, tau
from shop_parts import layer, meta, oak, wood
# The rail and the pin coordinates are shared with the animation pivots.
GAP=.004
PANEL=.036
PIN_DEPTH=PANEL/2+.0075
TRACK_Z=2.224
WHEEL_R=.055
rail='4a4237'
bronze='84512d'
edge='e2ab5b'
gold='bf8040'

def screw(p,x,y,h,t=-1):
 p.rod((x,y,h),(x,y+t*.0035,h),.010,edge,.0088,12)
 a=1.26*sin(x*26+h*19)
 p.rod((x-.006*cos(a),y+t*.0037,h-.006*sin(a)),(x+.006*cos(a),y+t*.0037,h+.006*sin(a)),.0012,'573421',n=5)

def sliding(f,leaf,plane):
 # Brackets sit behind the rolling plane. Hangers run on the room side.
 f.b(.56,.068,2.232,2.367,.052,.194,wood)
 f.b(.56,.087,2.323,2.408,.092,.033,oak)
 for x in [-.497,.108,.566,1.022,1.617]:
  f.b(x,.122,TRACK_Z-.032,.05,.071,.038,bronze)
  f.b(x,.102,TRACK_Z-.009,.071,.017,.118,rail)
 f.b(.56,plane,TRACK_Z-.032,2.292,.038,.064,rail)
 f.b(.56,plane,TRACK_Z-.005,2.296,.042,.01,gold)
 for x in [-.548,1.668]:
  f.b(x,plane,TRACK_Z+.009,.05,.055,.132,bronze)
  screw(f,x,plane+.028,TRACK_Z+.047,1)
 # Lower guide engages the overlapping stile at both ends of travel.
 f.b(.56,plane,.023,.08,.093,.016,rail)
 for t in (-1,1):f.b(.56,plane+t*.04,.037,.08,.008,.042,bronze)
 spec=meta['doors'][leaf.key]
 spec['rollers']=[]
 for i,x in enumerate([-.43,.43]):
  h=TRACK_Z+WHEEL_R
  leaf.b(x,.039,2.086,.077,.025,.386,rail)
  leaf.b(x,.054,2.08,.052,.006,.355,bronze)
  for z in [1.935,2.048]:
   leaf.rod((x,.012,z),(x,.063,z),.016,bronze,n=12)
   screw(leaf,x,.064,z,1)
  leaf.rod((x,-.032,h),(x,.065,h),.016,rail,n=14)
  leaf.rod((x,.022,h),(x,.062,h),.038,rail,n=16)
  leaf.rod((x,.061,h),(x,.074,h),.022,edge,.018,8)
  wheel=layer(f,'roller'+str(i))
  wheel.rod((x,plane-.017,h),(x,plane+.017,h),WHEEL_R,rail,n=28)
  for t in [-1,1]:
   wheel.rod((x,plane+.015*t,h),(x,plane+.021*t,h),.048,gold,n=24)
   for j in range(5):
    a=tau*j/5
    wheel.rod((x+.036*cos(a),plane+.02*t,h+.036*sin(a)),(x+.036*cos(a),plane+.023*t,h+.036*sin(a)),.0057,bronze,n=8)
  spec['rollers'].append([wheel.key,f.at(x,plane,h),WHEEL_R])


def inset_hinges(f,leaf,side,half,plane):
 # Each plate seats in its own rebate. Its exposed face lies 0.65 mm
 # inside a 4 mm reveal. Short rolled ends meet at the shared seam axis.
 x=-side*(half-GAP/2)
 for z in (.27,1.064,1.836):
  for moving,node in enumerate((f,leaf)):
   s=-side if moving else side
   y=0 if moving else plane
   a=x-s*GAP/2
   node.b(a-s*.0006,y,z,.0025,.032,.100,bronze)
   for k in (-1,0,1):
    h=z+k*.034
    v=y+(.005 if k else -.004)
    node.rod((a-s*.0003,v,h),(a+s*.00092,v,h),.0046,gold,.004,12)
    node.b(a+s*.0007,v,h,.001,.005,.001,rail)
   for k in range(moving,5,2):
    h=z+.020*(k-2)
    node.rod((x,y-PIN_DEPTH,h-.0097),(x,y-PIN_DEPTH,h+.0097),
             .006,('aa713a' if moving else 'b87e42'),n=18)
    node.b(a-s*.0006,y-.019,h,.0025,.012,.018,bronze)
  for k in (-1,1):
   f.rod((x,plane-PIN_DEPTH,z+k*.049),(x,plane-PIN_DEPTH,z+k*.052),.0058,gold,.0047,16)
 return f.at(x,plane-PIN_DEPTH)
