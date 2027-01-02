"""No. 12. Metres, +Y towards street, Z above finished floor. Independent model."""
from shop_parts import *
from random import choice
from shapely.geometry import Polygon
from shapely import orient_polygons, constrained_delaunay_triangles, get_parts

drift='a08c74'
blue='23656b'
linen='e9d7aa'
red='b84935'
brine='579c91'
def wire(g,a,b,r=.009,c=tar):g.rod(a,b,r,c,n=6)
def prism(g,outline,z,h,c,solid=False):
 for t in get_parts(constrained_delaunay_triangles(Polygon(outline))):
  p=list(orient_polygons(t).exterior.coords)[:3]
  g.tri(*[(x,y,z+h) for x,y in p],c,solid)
  g.tri(*[(x,y,z) for x,y in reversed(p)],shade(c,.72),solid)
 for a,b in zip(outline,outline[1:]+outline[:1]):
  g.q((*a,z),(*b,z),(*b,z+h),(*a,z+h),shade(c,.88),solid)
def lathe(g,x,y,z,rows,c,n=14):
 last=None
 for h,r in rows:
  pts=[(x+cos(t*tau/n)*r,y+sin(t*tau/n)*r,z+h) for t in range(n)]
  if last:
   for j in range(n):g.q(last[j-1],last[j],pts[j],pts[j-1],c)
  last=pts
def coil(g,x,y,z,r,h,c):
 g.rod((x,y,z),(x,y,z+h),r*.83,shade(c,.78),r,n=16)
 for i in range(6):arc(g,x,y,z+h*(i+.5)/6,r*(.85+.026*i),shade(c,U(.9,1.1)),h*.079,n=14)
 for i in range(8):
  a=i*pi/4
  wire(g,(x+.87*r*cos(a),y+.87*r*sin(a),z),(x+r*cos(a),y+r*sin(a),z+h),.009,wood)
def crate(g,w,d,h,c=oak):
 g.b(0,0,.022,w,d,.044,wood)
 for s in [-1,1]:
  for t in [-1,1]:g.b(s*(w/2-.033),t*(d/2-.033),h/2,.046,.046,h,straw)
  for i in range(3):
   z=(i+.5)*h/3
   g.b(0,s*(d/2-.013),z,w,.026,h*.285,shade(c,U(.85,1.16)))
   g.b(s*(w/2-.014),0,z,.027,d-.02,h*.286,shade(c,U(.83,1.08)))
def stool(g,r,h,c):
 disk(g,0,0,h,r,.065,c,18,True)
 for i in range(3):
  a=i*tau/3
  g.rod((r*.9*cos(a),r*.9*sin(a),0),(r*.57*cos(a),r*.57*sin(a),h-.034),.028,wood,.038,9,True)
 arc(g,0,0,.21,r*.72,wood,.015,n=16)
def bottle(g,x,y,z,r,h,c):
 if g.key.startswith("Shop"):g=layer(g,"ceramic")
 lathe(g,x,y,z,[(0,r*.91),(.05*h,r),(.65*h,r),(.77*h,r*.9),(.84*h,r*.42),(.98*h,r*.42)],c,12)
 disk(layer(g,'metal') if g.key.startswith('Shop') else g,x,y,z+h,r*.48,h*.085,brass,12)
 disk(g,x,y,z+h*.5,r*1.016,.13*h,shade(c,1.24),12)
def hall(g):
 floor=layer(g,'plank')
 layer(g,'stone').b(0,-4.2,-.39,9.4,8.4,.774,'87765d',True)
 for i in range(35):
  x=-4.35;v=-.35-(i+.5)*7.7/35
  while x<4.349:
   l=min(U(2,4.46),4.35-x)
   if 4.35-x-l<.54:l=4.35-x
   floor.b(x+l/2,v,-.012,l-.006,7.7/35-.006,.034,shade('b08f66',U(.9,1.07)))
   for a in (x+.046,x+l-.046):disk(floor,a,v,.006,.009,.004,tar,6)
   x+=l
 step(g)
 for x in [-2.925,2.925]:
  g.b(x,-.06,.917,2.5,.575,.075,drift)
  for j in range(10):
   a=x+(j-4.5)*.235
   for y in [.024,1.017]:
    plate(g,a,y,2.60-.48*(y-.02),.012,iron)
   layer(g,'cloth').q((a-.118,.02,2.6),(a+.118,.02,2.6),(a+.118,1.02,2.12),(a-.118,1.02,2.12),shade('e0703c',U(.87,1.1)))
  for a in [x-.91,x+.91]:
   wire(g,(a,.03,.963),(a,.959,2.13),.028,wood)
   wire(g,(a,.016,2.587),(a,1.02,2.106),.04,drift)
   g.b(a,.036,2.595,.146,.058,.139,iron)
  g.b(x,1.014,2.117,2.39,.064,.072,coral)
 stone=layer(g,'coral')
 for f,width,op in [(g.sub(0,-.175),9.4,[(-4.1,-1.75,.95,2.6),(-1.2,1.2,0,2.5),(1.75,4.1,.95,2.6)]),(g.sub(0,-8.225),9.4,[(2.4,3.6,0,2.5)])]+[(g.sub(i*4.525,-4.2,0,pi/2),7.7,[]) for i in [-1,1]]:
  def block(a,b,l,u):
   if (b-a)*(u-l)<.00001:return
   layer(f,'coral').b((a+b)/2,0,(u+l)/2,b-a,.35,u-l,'eadfcb',True)
  t=-width/2
  for a,b,l,u in op:
   block(t,a,0,3.2);block(a,b,0,l);block(a,b,u,3.2)
   for side in [a-.051,b+.051]:f.b(side,0,(l+u)/2,.101,.396,u-l,drift)
   f.b((a+b)/2,0,u+.061,b-a+.306,.43,.121,wood)
   t=b
  block(t,width/2,0,3.2)
 # Eight full-height boards stacked against the inside pier.
 for i in range(8):
  x=1.302+.052*i
  y=-.543-.012*sin(i*1.71)
  layer(g,'paint').b(x,y,1.219,.042,.31,2.432,shade(teal,.78+.039*i),True)
  for z in [.27,2.24]:
   g.b(x,y+.156,z,.044,.012,.109,drift)
   plate(g,x,y+.164,z,.009,brass,.007,8)
  g.b(x,y,2.44,.041,.21,.027,oak)
  for notch in range(i+1):
   h=1.53+.025*notch
   g.tri((x-.02,y-.156,h),(x+.006,y-.156,h+.008),(x-.02,y-.156,h+.012),'193e41')
 for z in [.405,1.897]:
  g.b(1.48,-.733,z,.51,.056,.062,wood)
  for x in [1.246,1.724]:g.b(x,-.519,z,.038,.421,.066,wood)
 # Rear door swings out from the left jamb. No static barrier across the passage.
 door=part(g,'left',(2.41,-8.36,0))
 for j in range(7):door.b(2.49+j*.17,-8.36,1.234,.166,.077,2.468,shade(brine,U(.85,1.06)))
 for z in [.22,2.18]:
  door.b(3,-8.31,z,1.17,.05,.104,drift)
  door.b(2.57,-8.278,z,.32,.029,.077,iron)
  disk(g,2.41,-8.38,z+.08,.027,.16,iron)
 wire(door,(2.48,-8.304,.25),(3.51,-8.304,2.14),.042,drift)
 plate(door,3.48,-8.21,1.14,.057,brass,.125)
 plate(door,3.48,-8.403,1.14,.064,brass,.083)
 for z in [.24,2.15]:
  door.b(2.615,-8.413,z,.39,.034,.073,iron)
  for x in [2.47,2.64,2.78]:plate(door,x,-8.426,z,.017,brass,.026)
 g.b(3,-8.565,-.042,1.32,.44,.086,drift,True)
 g.q((2.34,-8.77,0),(3.66,-8.77,0),(3.66,-9.12,-.128),(2.34,-9.12,-.128),drift,True)
 # Broad split strings, tied back below the lintel
 for s in [-1,1]:
  for i in range(10):
   b=layer(g,'beads')
   x=s*(.53+.066*i);last=(x,.014,2.51)
   for j in range(23):
    z=2.45-.089*j
    pt=(x+s*(1.22-abs(x))*.81*sin(pi*(j+1)/31),.014+.02*sin(i+j*.27),z)
    wire(b,last,pt,.004,wood);last=pt
    globe(b,*pt,.029 if j%4 else .038,choice([ivory,pearl,teal,ivory,'efa575']),.74,1.22,8)
def canopy(g):
 r=layer(g,'reed')
 def ring(t):
  return [(s*(5.7-4.2*t),-3.9+v*(5.4-5.39*t),3.08+4.17*t) for s,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 def down(a,h):return (*a[:2],a[2]-h)
 a=ring(0);b=ring(1)
 for i in range(4):
  x,y=a[i-1],a[i];u,v=b[i-1],b[i]
  r.q(x,y,v,u,'b99a63')
  r.q(*(down(p,.38) for p in (x,u,v,y)),'937044')
  r.q(down(x,.38),down(y,.38),y,x,'947048')
  wire(r,x,u,.065,'c7a76c')
  wire(r,down(x,.34),down(u,.34),.097,wood)
  for j in range(156):
   q=j/156
   def at(t,h,off):
    p=ring(t)
    return tuple(p[i-1][k]*(1-q-off)+p[i][k]*(q+off) for k in (0,1))+(3.08+4.17*t-h,)
   over=U(.001,.009)
   r.q(at(-over,.04,0),at(-over,.04,.0066),at(.076,-.026,.0066),at(.076,-.026,0),shade('b8995f',U(.76,1.08)))
   # Clustered, torn tips, below an intact fascia
   for tip in range(3):
    off=.0021*tip
    r.tri(at(-over,.194,off),at(-over,.191,off+.0022),at(-over,.28+U(.013,.109),off+.001),shade('a58756',U(.81,1.14)))
  # Broken, overlapping thatch courses, stepped at each lip.
  for row in range(1,15):
   def pt(t,q,h):
    ringpts=ring(t)
    return tuple(ringpts[i-1][k]*(1-q)+ringpts[i][k]*q for k in [0,1])+(3.08+t*4.17+h,)
   count=48
   for j in range(count):
    qa=j/count;qb=(j+1)/count
    ta=row/16+.0013*sin(j*1.31+row);tb=row/16+.0013*sin((j+1)*1.31+row)
    lip_a=pt(ta,qa,.034);lip_b=pt(tb,qb,.034)
    r.q(lip_a,lip_b,pt(tb+.065,qb,.005),pt(ta+.065,qa,.005),shade('b99a63',U(.938,1.057)))
    r.q(pt(ta,qa,0),pt(tb,qb,0),lip_b,lip_a,'a08455')
 # Notch the ridge pole into the crown, following it around with two-ply cord.
 r.rod((-1.67,-3.9,7.285),(1.67,-3.9,7.285),.113,drift,n=28)
 for i in range(7):
  x=-1.41+.47*i
  for j in [-1,1]:
   u=x+j*.019
   line(r,[(u,-3.9+.118*cos(t*pi/20),7.285+.118*sin(t*pi/20)) for t in range(-3,24)],.016,wood)
   for side in [-1,1]:
    wire(r,(u,-3.9+side*.105,7.235),(u+.023*j,-3.9+side*.34,6.96),.015,wood)
 for y in [-1.58,-3.68,-5.78,-7.48]:
  layer(g,"reedBeam").b(0,y,3.111,8.83,.172,.191,wood)
  for s in [-1,1]:wire(layer(g,"reedBeam"),(4.3*s,y,3.1),(3.24*s,y,4.01),.081,drift)
 for x in [-5.16,-1.75,1.75,5.16]:
  g.rod((x,1.1,-.32),(x,1.1,2.98),.116,drift,.103,16,True)
  for h in [.05,.11,2.46,2.51,2.56]:disk(g,x,1.1,h,.121,.037,straw)
  wire(g,(x,1.1,2.205),(x+copysign(.69,3-abs(x))*copysign(1,x),1.1,2.85),.061,wood)
  wire(g,(x,1.1,2.34),(x,.32,2.873),.063,wood)
 wire(g,(-5.4,1.1,2.97),(5.4,1.1,2.97),.104,drift)
 # Planted spar held by the outer cheek of the corner assembly.
 pole=-6.07
 g.rod((pole,1.1,-.21),(pole,1.1,6.4),.076,ivory,.051,18,True)
 disk(g,pole,1.1,.127,.121,.32,'9c805c')
 disk(g,pole,1.1,.162,.098,.045,iron)
 for z in (.247,2.33,2.51):
  g.b((pole-5.16)*.5,1.1,z,.91,.108,.076,wood)
  for k in range(3):
   h=z+(k-1)*.022
   for px in [pole,-5.16]:arc(g,px,1.1,h,.084 if px==pole else .121,straw,.012,n=14)
   for side in [-1,1]:wire(g,(pole,1.1+.083*side,h),(-5.16,1.1+.12*side,h),.011,straw)
  for j in range(4):
   wire(g,(pole+.145+j*.019,1.002,z-.043),(pole+.145+j*.019,1.002,z+.046),.012,oak)
 wire(g,(-5.25,1.1,2.25),(pole+.09,1.1,2.565),.031,wood)
 globe(g,pole,1.1,6.418,.075,brass)
 for h in [5.59,6.31]:disk(g,pole,1.1,h,.082,.042,wood)
 wire(g,(pole-.07,1.1,.24),(pole-.07,1.1,6.32),.009,linen)
 flag=layer(g,'flag')
 for i in range(26):
  def at(j,z):return (pole+.055+j*1.05/26,1.10,z-.034*j/26)
  flag.q(at(i,5.6),at(i+1,5.6),at(i+1,6.3),at(i,6.3),'f8bc31')

def carvings(board):
 # Carved silhouettes share a shallow relief, so the basket stays on
 # the plaque even when the camera looks up from below.
 base='2f7f86'
 def relief(x,points,col=ivory,depth=.091):
  pts=[(x+u,v) for u,v in points]
  for face in get_parts(constrained_delaunay_triangles(Polygon(pts))):
   tri=list(orient_polygons(face).exterior.coords)[:3]
   board.tri(*[(u,depth,v) for u,v in reversed(tri)],col)
  for p,q in zip(pts,pts[1:]+pts[:1]):
   board.q((p[0],.059,p[1]),(q[0],.059,q[1]),(q[0],depth,q[1]),(p[0],depth,p[1]),shade(col,.72))
 x=-1.025
 relief(x,[(-.126,-.13),(-.143,-.057),(-.111,.05),(-.05,.103),(-.086,.174),(-.021,.159),(.028,.178),(.083,.16),(.053,.105),(.108,.055),(.144,-.069),(.118,-.144),(.05,-.158),(-.078,-.155)])
 wire(board,(x-.052,.097,.102),(x+.056,.097,.102),.013,oak)
 for v in [-.058,-.012,.034]:
  for k in [-1,1]:wire(board,(x,.096,v-.018),(x+k*.028,.096,v+.009),.009,straw)
 x=-.515
 relief(x,[(-.088,-.168),(-.09,.039),(-.04,.094),(-.04,.177),(.04,.177),(.04,.094),(.09,.039),(.088,-.168)])
 board.b(x,.096,.181,.107,.019,.033,brass)
 plate(board,x,.102,-.049,.045,straw,.013)
 arc(board,0,.079,.012,.128,ivory,.022,True,20,0,pi)
 relief(0,[(-.183,.021),(.183,.021),(.118,-.126),(-.118,-.126)])
 for x in [-.068,0,.068]:wire(board,(x,.096,-.027),(x*.75,.096,-.091),.008,oak)
 x=.515
 arc(board,x,.074,.107,.072,ivory,.014,True,15,0,pi)
 relief(x,[(-.125,.056),(0,.135),(.125,.056),(.083,.042),(.083,-.092),(.114,-.141),(-.114,-.141),(-.083,-.092),(-.083,.042)])
 board.b(x,.096,-.024,.105,.018,.123,brass)
 x=1.023
 relief(x,[(-.194,.006),(-.129,.076),(-.043,.102),(.037,.083),(.102,.023),(.179,.091),(.156,.005),(.181,-.089),(.103,-.025),(.025,-.083),(-.063,-.084),(-.132,-.058)])
 plate(board,x-.097,.099,.024,.018,base,.012)
 arc(board,x-.082,.096,.012,.069,straw,.009,True,9,-1.06,1.11)

def storefront(g):
 # Canted transom with brass pins and five raised ivory pictograms.
 a=layer(g,'stern').sub(0,1.665,3)
 for x in [-1.16,1.16]:g.b(x,1.44,2.917,.1,.4,.142,wood)
 outline=[(-1.55,-.09),(-1.38,.409),(-.8,.476),(0,.51),(.85,.47),(1.39,.41),(1.55,-.09),(1.32,-.399),(.65,-.46),(-.68,-.46),(-1.32,-.397)]
 for i,(x,h) in enumerate(outline):
  u,v=outline[i-1]
  a.tri((0,.06,0),(x,.06,h),(u,.06,v),'2f7f86')
  a.tri((0,-.08,0),(u,-.08,v),(x,-.08,h),blue)
  a.q((x,.06,h),(x,-.08,h),(u,-.08,v),(u,.06,v),blue)
  wire(a,(x,.064,h),(u,.064,v),.021,straw)
 for s in [-1,1]:
  for h in [-.266,.263]:plate(a,s*1.314,.075,h,.024,brass,.03)
 carvings(a)
 for i,x in enumerate([-4.72,-4.14,-3.5,-2.86,-2.27,2.33,2.98,3.57,4.18,4.74]):
  t=g.sub(x,1.078,U(2.29,2.35),U(-.15,.15))
  wire(t,(0,-.22,.605),(0,0,.18),.012,wood)
  if i in [0,4,7]:
   globe(t,0,0,.11,.148,[brine,coral,blue][i%3],n=20)
   for z in [.059,.16]:disk(t,0,0,z,.15,.014,ivory)
   disk(t,0,0,.287,.044,.062,brass)
  elif i in [2,8]:
   plate(t,0,.03,.113,.151,iron,.069)
   arc(t,0,.033,.113,.146,brass,.011,True,16)
   wire(t,(0,0,.25),(.06,0,.49),.026,tar)
  elif i in [3,6]:
   t.rod((0,0,-.061),(0,0,.186),.143,straw,.036,18)
   for k in range(14):wire(t,(.139*cos(k),.139*sin(k),-.064),(0,0,.195),.011,oak)
   disk(t,0,0,.142,.071,.04,teal)
   wire(t,(0,0,.139),(0,0,.571),.019,drift)
  else:
   coil(t,0,0,-.04,.162,.215,oak)
   arc(t,0,0,.17,.159,drift,.014,True,14,0,pi)
 # Pier crates. Uneven nested heaps, not rows.
 for i in range(3):
  t=g.sub(-3.68+.71*i,.63,0,U(-.044,.044))
  crate(t,.647,.57,.514,drift)
  t.b(0,0,.365,.59,.505,.06,wood,True)
  ticket(t,0,.298,.266,[3,4,2][i])
  for side in [-1,1]:
   for h in [.07,.419]:plate(t,.248*side,.291,h,.011,iron,.012,8)
  for norm in range(2):
   for j in range(4-norm):
    for l in range(3-norm):
     x=(j-1.5+.5*norm)*.134+U(-.018,.018)
     y=(l-1+.5*norm)*.142+U(-.02,.02)
     z=.462+.109*norm+U(-.01,.021)-.083*y
     if i==0:
      globe(t,x,y,z,.069,choice(['8a5138','ae6b46','985e39']),.98,1.18)
      disk(t,x,y,z+.077,.028,.009,linen,9)
      for h in [-.029,.012]:arc(t,x,y,z+h,.068,'c28e69',.003,n=10)
     if i==1:
      globe(t,x,y,z,.068,choice(['8eae29','b5c93c','7fa733','c8d649']),.98,1.07)
      wire(t,(x,y,z+.06),(x+.02,y,z+.086),.006,wood)
      if l==1:t.tri((x,y,z+.066),(x+.09,y,z+.094),(x+.05,y+.042,z+.07),'49883a')
     if i==2 and j%2==0:
      v=t.sub(x+.043,y,z,U(-.34,.34))
      for k in [-1,0,1]:
       pts=[(.106*cos(a*.32),k*.039*sin(a*.32),.089-.109*sin(a*.32)) for a in range(11)]
       line(v,pts,.022,choice(['ffcb32','ffd75a','f5bc2e']),8)
       for p in (pts[0],pts[-1]):globe(v,*p,.017,wood,n=8)
 for x in [2.15,3.73]:
  for y in [.53,.87]:g.b(x,y,.201,.094,.092,.466,wood,True)
  wire(g,(x,.475,.11),(x,.413,.943),.043,drift)
 for j in range(3):g.b(2.95,.534+.164*j,.421,2,.153,.068,drift,True)
 wire(g,(1.96,.44,.784),(3.88,.44,.784),.054,coral)
 globe(g,3.534,.44,.784,.127,coral,.38,1,18)
 g.b(3.51,.435,.784,.74,.077,.223,coral)
 g.b(3.73,.479,.784,.123,.016,.212,ivory)
def hull(g):
 f=layer(g,'hull')
 curve=[(0,2.9),(.5,3.35),(.78,4),(.85,4.8),(.85,6.4)]
 for sign in [-1,1]:
  for j in range(1,len(curve)):
   x,v=curve[j-1];u,w=curve[j]
   inner=lambda x,y:(sign*max(0,x-.3),-y-(.425 if x==0 else .12 if x<.6 else 0))
   a=(sign*x,-v);b=(sign*u,-w)
   prism(g,[a,b,inner(u,w),inner(x,v)],.926,.074,'c2996c',True)
   for i in range(5):
    def at(x,v,z):return (x*sign*(.828+.181*z),-v-.118*(1-z)*min(1.,(6.4-v)),z)
    z=.013+i*.183;h=z+.176
    col=teal if i<4 else ivory
    p,q,r,s=at(x,v,z),at(u,w,z),at(u,w,h),at(x,v,h)
    f.q(p,q,r,s,shade(col,U(.87,1.056)),True)
    f.q(s,r,at(u,w,h+.008),at(x,v,h+.008),blue)
   for h in [.19,.374,.557,.739]:
    wire(f,at(x,v,h),at(u,w,h),.009,blue)
   for i in range(4):
    yy=-v-(w-v)*i/4;xx=sign*(x+(u-x)*i/4)
    if i==0:disk(f,xx*.954,yy-.04,1.003,.016,.006,brass,9)
   wire(layer(g,'metal'),(*a,.92),(*b,.92),.029,brass)
   wire(g,(sign*(u*.83-.067),-w-.1*min(1.,6.4-w),.041),(sign*(u-.084),-w,.915),.037,drift)
  prism(g,[(sign*.556,-6.399),(sign*.841,-6.399),(sign*.841,-6.361),(sign*.556,-6.361)],.018,.907,blue)
 # Worn varnish and a sleeping cat's hollow.
 for k in range(42):
  x=U(-.171,.171);y=U(-.113,.113)
  if hypot(x,y*1.6)<.176:disk(g,x,-3.222+y,1.004+U(0,.002),U(.021,.055),.005,'e5bc8c',10)
 for side in [-1,1]:
  for j in range(5):
   x=side*.716;y=-4.72-.323*j
   if side<0:jar(g,x,y,1,.093,.253,choice([rose,brine,coral,'92bb84',linen]),j)
   elif j==1:
    for k in range(4):layer(g,'cloth').b(x,y-.081,1.013+k*.024,.236,.21,.022,linen,rot=U(-.08,.08))
    layer(g,'cloth').b(x,y-.081,1.102,.032,.214,.011,blue)
 # A paper parcel set down with one flap and the binding still loose.
 parcel=layer(g,'cloth').sub(.704,-5.465,1.003,-.08)
 parcel.b(0,0,.056,.195,.29,.108,'c7894f')
 parcel.b(.022,0,.113,.161,.291,.008,'e0b676')
 parcel.q((-.097,-.145,.104),(-.097,.145,.104),(-.145,.124,.203),(-.169,-.118,.168),'edc98f')
 for sign in (-1,1):
  line(parcel,[(0,.145*sign,.01),(0,.147*sign,.118),(0,.04*sign,.121),(-.045,.015*sign,.123),(-.122,.062*sign,.15)],.006,red)
 metal=layer(g,'metal')
 # Mechanical scales
 metal.b(.713,-6.05,1.052,.246,.359,.106,blue)
 plate(metal,.715,-5.98,1.235,.153,brass,.12)
 wire(metal,(.714,-6.059,1.084),(.714,-6.059,1.407),.041,brass)
 plate(metal,.715,-5.971,1.235,.132,ivory,.009)
 wire(metal,(.715,-5.96,1.235),(.767,-5.96,1.316),.009,red)
 disk(metal,.715,-6.05,1.414,.127,.027,brass)
 # Visible sweets above the child's small step
 for i in range(2):
  x=.681;y=-4.54-.232*i
  disk(g,x,y,1.021,.097,.02,brass)
  layer(g,'seaGlass').rod((x,y,1.02),(x,y,1.227),.092,'c5edef',n=16)
  for j in range(84):
   theta=j*2.413;d=.054+.012*sin(.64*j)
   morsel(layer(g,'ceramic').sub(x+d*cos(theta),y+d*sin(theta),1.034+.00214*j,theta+1.57),.014,choice([red,coral,ivory,brine]),True)
  disk(g,x,y,1.247,.098,.027,wood)
  globe(g,x,y,1.272,.021,brass,n=10)
 t=g.sub(-.021,-5.386,0,.13)
 stool(t,.237,.524,drift)
 for k,c in enumerate([blue,linen,red]):
  t.b(0,0,.55+.052*k,.428,.387,.052,c,rot=.07*k)
  for j in range(5):t.b(-.166+j*.079,.197,.55+.052*k,.032,.015,.046,ivory)
 t.b(-.192,.386,.119,.311,.16,.227,'986048')
 t.b(-.192,.469,.119,.279,.014,.186,tar)
 for i in range(6):t.b(-.283+.025*i,.484,.119,.014,.018,.155,straw)
 for z in [.074,.166]:plate(t,-.102,.488,z,.028,brass)
 wire(t,(-.279,.36,.21),(-.4,.36,.521),.005,iron)
 # Fan lies beside the radio, with a split cane rim and raised midrib.
 f=t.sub(.265,.273,.035,-.33)
 wire(f,(0,-.192,0),(0,.106,.011),.013,wood)
 for j in range(23):
  a=(j-11)*.119
  def at(v):
   u=a+v*.119
   r=.213+.051*cos(2*u)+.006*sin(8*u)
   return (r*sin(u)*.69,r*cos(u),.018*cos(u)+.003*sin(9*u))
  f.tri((0,-.041,0),at(1),at(0),shade('f4d897',.975+.025*(j%2)))
  wire(f,at(0),at(1),.005,oak)
  wire(f,(0,-.041,.004),at(0),.0025,'a98243')
  for frac in (.48,.78,.925):
   def plait(pt):return (pt[0]*frac,pt[1]*frac-.041*(1-frac),pt[2]*frac+.0035)
   wire(f,plait(at(0)),plait(at(1)),.0024,'dab667')
 for j in range(6):wire(f,(-.016,-.044+j*.008,.011),(.016,-.044+j*.008,.011),.004,teal)
def jar(g,x,y,z,r,h,c,i):
 # Noodles, beans, sweets, buttons, split peas and oil.
 f=g.sub(x,y,z)
 typ=i%6
 H=h*[1.03,.88,.77,.87,.76,1.02][typ]
 profiles=[[(0,.79),(.09,.83),(.83,.83),(.91,.76)],[(0,.68),(.24,1),(.63,1),(.85,.74),(.92,.74)],[(0,.91),(.14,.99),(.67,.95),(.81,.84),(.91,.82)],[(0,.61),(.59,.95),(.76,.92),(.91,.69)],[(0,.71),(.1,.94),(.86,.94),(.91,.96)],[(0,.72),(.56,.72),(.74,.34),(.91,.34)]]
 profile=profiles[typ];cap=profile[-1][1]*r
 glass=layer(f,'seaGlass')
 # A rolled heel and a narrowed lip break up the reflection at each end.
 rows=[(.001,r*profile[0][1]*.93),(.006,r*profile[0][1])]+[(v*H,u*r) for v,u in profile[1:]]
 lathe(glass,0,0,0,rows,'eff7eb',20+i%5)
 lid=[wood,oak,brass,teal,'bc7749',wood][typ]
 disk(layer(f,'metal') if typ in (2,3,4) else f,0,0,H,cap*1.08,.108*H,lid,20)
 # The glass shader supplies view-dependent reflections. No opaque upright stripe.

 fill=[.65,.36,.74,.48,.23,.56,.69][i%7]
 food=layer(f,'ceramic')
 if typ==0:
  for j in range(57):
   a=j*2.4;d=.7*r*sqrt(j/57)
   wire(food,(d*cos(a),d*sin(a),.006),(d*cos(a+.07),d*sin(a+.07),H*(.78+.055*sin(7*a))),.0047,shade(straw,1.16+.11*sin(7*a)))
 elif typ==5:
  disk(food,0,0,H*min(.54,fill),r*.69,H*min(.54,fill)-.004,'ad6028',16)
 else:
  # Model the visible rind and the top of the fill. Interior bulk is a shaped core.
  colours={1:['923e29','743421','bc6634'],2:[coral,teal,ivory,'f5b353'],3:[rose,teal,pearl,oak],4:['e5d788','ebbf6d','d6904a']}[typ]
  radius={1:.011,2:.014,3:.013,4:.009}[typ]
  pitch=.011 if typ==3 else radius*1.51
  count=max(1,int((fill*H-.007)/pitch))
  rng=random.Random(601+i*11+round(x*100))
  def bound(t):
   for (a,u),(b,v) in zip(profile,profile[1:]):
    if t<=b:return r*(u+(v-u)*(t-a)/(b-a))-.004
  core=[]
  for row in range(count):
   height=.006+pitch*(row+.55)
   d=bound(height/H)-radius*1.17
   core.append((height,d-.003))
   while d>0:
    steps=max(1,round(tau*d/(radius*2.15)))
    for k in range(steps):
     a=(k+.46*row)*tau/steps+rng.uniform(-.06,.06)
     pos=(d*cos(a),d*sin(a),height+rng.uniform(-.002,.002))
     tone=rng.choice(colours)
     if typ==3:disk(food,*pos,radius,.01,tone,8)
     else:
      bean=food.sub(*pos,a+pi/2+rng.uniform(-.6,.6))
      morsel(bean,radius,tone,typ==2)
    if row!=count-1:break
    d-=radius*2
  lathe(food,0,0,0,core,shade(colours[0],.78),12)
def morsel(p,r,c,wrapped):
 # Twenty triangles per curved kernel. End points lie on the long axis,
 # with a dip in the inner edge of the bean and flared ends on candy.
 def ring(x):
  return [(x*r,.77*r*cos(i*tau/5),.715*r*sin(i*tau/5))for i in range(5)]
 a=ring(-.66);b=ring(.66)
 for i in range(5):
  p.q(a[i-1],a[i],b[i],b[i-1],c)
  for sign,k in [(-1,a),(1,b)]:
   p.tri(k[i-1],k[i],(sign*r*1.19,.19*r,0),shade(c,.94))
 if wrapped:
  for sign in [-1,1]:
   p.tri((sign*r,0,0),(sign*1.43*r,-.47*r,.32*r),(sign*1.39*r,.46*r,-.29*r),shade(c,1.26))

def mixed_shelf(q,col):
 # Stacked tins, one rolled onto its side, and the last bottle behind them.
 m=layer(q,'metal')
 for i in range(3):
  x=-.31+.012*sin(i*3);y=.041-.013*i
  disk(m,x,y,.091*(i+1),.088,.09,[col,brine,red][i])
  for z in [.008,.089]:disk(m,x,y,.091*i+z,.092,.008,brass)
 p=m.sub(-.027,.089,.065,-.21)
 p.rod((-.114,0,0),(.114,0,0),.062,linen,n=20)
 for x in [-.114,-.065,.077,.114]:
  p.rod((x-.006,0,0),(x+.006,0,0),.065,brass if abs(x)>.1 else red,n=20)
 bottle(q,.133,-.088,0,.072,.269,blue)
 jar(q,.327,.061,0,.086,.285,col,2)
def racks(g):
 for sign,n in [(-1,5),(1,4)]:
  length=5.6 if sign<0 else 3.9
  pitch=length/n
  f=g.sub(4.132*sign,-1.3-length/2,0,sign*pi/2)
  f.b(0,-.202,1.05,length,.039,2.1,tar,True)
  for j in range(n+1):f.b((j-n*.5)*pitch,0,1.05,.051,.445,2.1,wood,True)
  for k in range(6):
   z=.074+.398*k
   f.b(0,0,z,length,.448,.048,drift,True)
   f.b(0,.216,z-.006,length,.03,.074,wood)
   if k==5:break
   for i in range(n):
    if (i,k) in [(1,2),(3,0)]:continue
    u=(i+.5-n/2)*pitch
    typ=(i*2+k+int(sign))%5
    col=choice([brine,straw,rose,blue,red,linen,'94aa68','7c9aad'])
    if i==k:ticket(f,u-.195,.244,z-.034,[3,4,5,7,2][k])
    if (sign,i,k) in [(-1,2,2),(-1,0,3),(-1,4,1),(1,1,1),(1,3,3)]:
     mixed_shelf(f.sub(u,0,z+.024),col)
     continue
    if sign==1 and typ in (1,3):
     for j in range(2):
      x=u-.212+.435*j
      if typ==1:
       for l in range(3):arc(f,x,.06,z+.19,.123-.025*l,oak,.014,True,14)
       f.b(x,.061,z+.317,.064,.099,.054,linen)
      else:
       f.b(x,.045,z+.189,.31,.022,.298,straw)
       for t in range(6):button(f,x-.094+.094*(t%3),.091,z+.124+.12*(t//3),.037,choice([pearl,brine,ivory,rose]))
     continue
    if sign==1 and typ==2:
     for dx in [-.212,.211]:
      plate(layer(f,'metal'),u+dx,.064,z+.174,.118,iron,.06)
      arc(layer(f,'metal'),u+dx,.069,z+.174,.108,brass,.009,True,14)
      wire(f,(u+dx+.065,.05,z+.26),(u+dx+.172,.049,z+.361),.019,wood)
     continue
    for j in range(4):
     if i==2 and k==1 and j>0:continue
     x=u+pitch*(j-1.5)*.225+U(-.023,.018);y=U(-.036,.107)
     c=col if j<3 else choice([ivory,brine,straw])
     if (j==2 and (i+2*k)%5==0) or (i==0 and k==0 and j==3):continue
     if typ in [0,4] and sign>0:bottle(f,x,y,z+.024,.066,U(.225,.343),c)
     elif typ==2 and sign<0:
      from craft import roundbox
      pack=f.sub(x,y,z+.024,U(-.13,.11))
      roundbox(pack,0,0,.125,.176,.154,.25,c,.012,.006)
      pack.b(0,0,.127,.014,.157,.253,straw)
      pack.b(0,0,.136,.179,.159,.012,straw)
      shell(pack,0,.086,.138,.061,pearl if j%2 else oak)
     else:jar(f,x,y,z+.024,.091,U(.275,.318),c,(i*3+k*7+(j==3)*2+int(j==1 and i==3))+6*j)
 # Leaning stock ladder
 for y in [-2.97,-3.4]:wire(g,(-3.571,y,.01),(-3.917,y,2.07),.031,oak)
 for j in range(7):wire(g,(-3.6-.048*j,-2.91,.202+.284*j),(-3.6-.048*j,-3.46,.202+.284*j),.023,straw)
 # Individual pane stock. Cover the bottom and pinch the foot in five slots.
 g.b(4.05,-6.1,.083,.599,1.396,.162,wood,True)
 for i,h in enumerate([.82,1.1,.973,1.19,1.045]):
  x=3.818+.109*i
  pane=layer(g,'seaGlass')
  a=(x,-6.68,.16);b=(x,-5.55,.16)
  c=(x+.023,-5.55,.16+h);d=(x+.023,-6.68,.16+h)
  pane.q(a,b,c,d,'ecf6ed')
  for u,v in [(b,c),(c,d),(d,a)]:wire(g,u,v,.0055,'91b5a5')
  for y in [-5.655,-6.53]:
   for side in [-1,1]:g.b(x+side*.023,y,.203,.024,.22,.087,drift)
 for y in [-5.456,-6.746]:
  for x in [3.79,4.292]:g.b(x,y,.31,.066,.081,.62,wood)
  g.b(4.05,y,.545,.59,.084,.075,drift)
  for j in range(5):g.b(3.838+j*.109,y,.413,.022,.078,.235,oak)
def kitchen(g):
 # Earthenware crocks, open rice, coopered casks on wedges.
 for i in range(3):
  x=-3.54+i*.644;y=-7.643
  t=layer(g,'ceramic').sub(x,y,0)
  c=[red,'a7683f','7f5241'][i]
  lathe(t,0,0,0,[(0,.171),(.1,.23),(.51,.302),(.65,.293),(.72,.234),(.764,.26)],c,22)
  disk(t,0,0,.692,.215,.672,c,16,True)
  arc(t,0,0,.76,.252,linen,.019,n=24)
  if i!=1:disk(t,0,0,.777,.243,.064,straw)
  else:
   globe(t,0,0,.716,.241,ivory,1,.274)
   wire(t,(.09,0,.767),(.196,.145,.974),.019,wood)
  for j in range(10):shell(t,.276*sin(j*.59),.276*cos(j*.59),.476,.048,linen)
 for x in [-1.57,-1.014]:
  for s in [-1,1]:g.b(x+.15*s,-7.65,.179,.109,.63,.326,wood,True)
  g.rod((x,-7.96,.57),(x,-7.343,.57),.269,oak,n=18,solid=True)
  for y in [-7.42,-7.832]:plate(layer(g,'metal'),x,y,.57,.278,iron,.043)
  arc(g,x,-7.337,.57,.248,drift,.018,True)
  wire(g,(x,-7.353,.434),(x,-7.181,.434),.031,brass)
  wire(g,(x,-7.19,.385),(x,-7.19,.524),.025,brass)
  disk(g,x,-7.207,.064,.139,.039,brass)
  disk(g,x,-7.207,.071,.119,.028,wood)
 from craft import roundbox
 metal=layer(g,'metal')
 roundbox(metal,1.15,-7.76,.453,1.692,.55,.838,'d4e3db',.045,.011,True)
 roundbox(metal,1.15,-7.76,.044,1.673,.542,.092,'51483a',.021,.008,True)
 for j in range(8):metal.b(1.624+.034*j,-7.482,.243,.014,.012,.112,'738e82')
 for x in [.739,1.567]:
  roundbox(metal,x,-7.76,.892,.82,.54,.056,'fcf4dc',.028,.011)
  metal.b(x,-7.477,.849,.706,.029,.027,'638180')
  metal.b(x,-7.424,.845,.273,.074,.047,iron)
  for side in [-1,1]:metal.b(x+side*.339,-7.5,.78,.058,.078,.125,brass)
 metal.b(1.154,-7.475,.108,1.679,.058,.079,blue)
 g.b(-.21,-7.764,.281,.78,.502,.54,drift,True)
 for j in range(4):g.b(-.21,-7.503,.082+.123*j,.751,.03,.106,wood)
 disk(g,-.318,-7.76,.71,.179,.161,red)
 disk(g,-.318,-7.76,.751,.164,.049,iron)
 lathe(g,-.318,-7.76,.747,[(0,.101),(.038,.158),(.166,.179),(.19,.17)],iron)
 disk(g,-.318,-7.76,.852,.163,.014,ivory)
 wire(g,(-.3,-7.76,.84),(-.085,-7.737,1.078),.015,wood)
 globe(g,.041,-7.67,.623,.095,ivory,1,.86)
 for j in range(2):
  t=g.sub(-.507+.53*j,-8.031,1.38+j*.138)
  t.b(0,0,0,.437,.019,.298,ivory)
  if j:plate(t,.112,.026,.062,.042,straw)
  if j:t.tri((-.17,.022,-.057),(.05,.022,-.057),(.032,.022,.121),teal)
  else:fish(t,-.04,.04,.018,.097,brine)
  t.b(0,.022,-.079,.367,.009,.031,blue)
  plate(t,0,.032,.131,.012,brass)
def life(g):
 # A card game interrupted mid-trick
 t=g.sub(-2.92,-2.15)
 disk(t,0,0,.682,.304,.675,'974e3a',28,True)
 for j in range(16):
  a=j*pi/8
  wire(t,(.304*cos(a),.304*sin(a),.04),(.306*cos(a),.306*sin(a),.657),.008,tar)
 for z in [.119,.573]:disk(t,0,0,z,.316,.038,iron)
 disk(t,0,0,.716,.381,.052,drift,36,True)
 for i in range(9):
  p=t.sub(U(-.212,.202),U(-.185,.157),.72+.003*i,U(-1.3,1.3))
  p.b(0,0,0,.071,.106,.003,ivory)
  for s in [-1,1]:disk(p,.012*s,.022*s,.003,.011,.002,red if i%2 else blue,8)
 for x,y in [(.258,.056),(-.096,-.232)]:
  disk(layer(t,"ceramic"),x,y,.735,.069,.018,ivory)
  disk(layer(t,"ceramic"),x,y,.816,.049,.089,brine)
  disk(t,x,y,.818,.039,.008,'5e341d')
  arc(layer(t,"ceramic"),x+.05,y,.78,.025,teal,.008,True,10)
 stool(g.sub(-3.522,-1.774,0,.721),.159,.413,drift)
 stool(g.sub(-3.225,-2.703,0,-.34),.187,.48,red)
 crate(g.sub(-2.347,-2.534,0,.299),.391,.343,.36,oak)
 for i in range(3):g.sub(-2.347,-2.534,0,.299).b(0,(i-1)*.112,.366,.395,.103,.024,straw,True)
 # Handcart with unpacked flour, tied bale and a lifted lid
 t=g.sub(-2.27,-5.864,0,-.036)
 t.b(0,0,.184,.93,1.68,.088,drift,True)
 for s in [-1,1]:
  for y in [-.57,.57]:t.rod((s*.31,y,.094),(s*.42,y,.094),.094,iron,n=14)
  wire(t,(s*.411,-.775,.206),(s*.411,-.82,1.07),.028,iron)
 wire(t,(-.415,-.82,1.07),(.415,-.82,1.07),.035,wood)
 crate(t.sub(-.19,.445,.232),.472,.73,.262)
 for i in range(6):bottle(t,-.306+.212*(i%2),.238+.216*(i//2),.26,.071,.369,brine)
 t.b(.012,-.375,.442,.757,.605,.428,'be935b',True)
 t.b(.012,-.356,.662,.703,.548,.024,tar)
 for x in [-.141,.16]:
  for j in range(2):
   layer(t,'cloth').b(x,-.49+.234*j,.718,.263,.22,.113,linen,rot=U(-.077,.077))
   t.b(x,-.49+.234*j,.779,.024,.22,.014,wood)
 t.q((-.369,-.67,.66),(.39,-.67,.66),(.39,-.784,1.009),(-.369,-.784,1.009),oak)
 globe(layer(t,'cloth'),.231,.17,.501,.197,linen,1,1.32)
 disk(t,.231,.17,.778,.145,.061,ivory)
 for j in range(21):
  globe(t,.236+.083*sin(j*4),.153+.067*cos(j*2),.783,.006,ivory,1,.45,6)
 # Cash jar & neighbours' produce
 t=g.sub(2.6,-3.425)
 for x in [-.176,.176]:
  for y in [-.801,.801]:t.b(x,y,.387,.061,.062,.758,wood,True)
 t.b(0,0,.759,.492,1.745,.074,drift,True)
 for j in range(2):
  y=.554-.49*j
  coil(t,0,y,.801,.196,.104,straw)
  for i in range(8):
   x=.119*cos(i*.79);yy=y+.119*sin(i*.79);z=U(.94,.968)
   globe(t,x,yy,z,.058,choice([red,coral,'df5634']) if j==0 else choice(['86a537','b5d469']),n=18)
   wire(t,(x,yy,z+.045),(x-.01,yy,z+.076),.005,wood)
   t.tri((x,yy,z+.066),(x+.028,yy+.03,z+.094),(x+.056,yy,z+.081),'508148')
  globe(t,0,y,.96,.065,red if not j else '95ac36',n=18)
 for j in range(4):t.b(-.066,-.362,.817+.043*j,.285,.214,.041,[blue,linen,red,ivory][j],rot=U(-.135,.146))
 jar(t,0,-.673,.798,.104,.232,teal,2)
 for i in range(5):disk(t,U(-.187,-.127),U(-.624,-.516),.806+i*.003,.022,.005,brass,12)
 coil(t,0,.364,0,.183,.386,oak)
 t=g.sub(1.219,-4.849,0,-.076)
 crate(t,.407,.548,.274,drift)
 for i in range(4):t.b(0,(i-1.5)*.138,.285,.415,.129,.024,oak,True)
 # 24 shell mail cubbies and the timetable under the counter windows
 f=g.sub(3.05,-.528,0,pi)
 f.b(0,-.13,.438,2.1,.022,.872,tar,True)
 for i in range(9):f.b(-1.04+.26*i,0,.438,.024,.309,.877,oak)
 for j in range(4):f.b(0,0,.023+.28*j,2.1,.319,.037,drift)
 for i in range(24):
  x=-.91+.26*(i%8);z=.065+.28*(i//8)
  f.b(x,.139,z+.047,.225,.021,.117,wood)
  shell(f,x,.16,z,.079,[ivory,brine,'eb9061','efbc6c'][i%4])
  if i%5 in [0,3]:f.b(x,.031,z+.103,.139,.044,.171,linen,rot=U(-.19,.19))
 f=g.sub(-2.9,-.399,.467,pi)
 f.b(0,0,0,1.41,.06,.795,drift)
 f.b(0,.036,0,1.31,.009,.697,'244047')
 f.tri((-.559,.047,-.064),(-.154,.047,-.064),(-.183,.047,.222),ivory)
 f.b(-.342,.047,-.117,.486,.013,.061,coral)
 numeral(f,.286,.064,0,'15:00',.166,ivory)
 shell(g,-2.33,-.106,.958,.268,'efad85')
def joinery(g):
 r=layer(g,'reedBeam')
 # Close the wall heads with fitted timber soffits and mitred rafters.
 for s in [-1,1]:
  r.b(0,-3.9+5.313*s,2.704,11.25,.135,.151,'795233')
  r.b(5.57*s,-3.9,2.697,.121,10.774,.17,'795233')
  for j in range(6):
   r.b(0,-3.9+s*(5.31-.178*j),2.747+.124*j,11.23-j*.22,.175,.177,drift)
 for y in [.042,-8.441]:
  r.b(0,y,3.135,9.69,.28,.218,wood)
 for s in [-1,1]:
  r.b(s*4.66,-4.2,3.126,.27,8.34,.215,wood)
  for i in range(6):
   r.b(s*(4.263-.18*i),-4.2,3.216,.178,7.93,.061,shade(drift,U(.8,1.07)))
  r.b(s*3.217,-4.2,3.14,.147,8.12,.18,wood)
  for j in range(9):
   v=1.409-j*.174 if s>0 else -9.217+j*.174
   z=2.61+j*.128
   r.b(0,v,z,11.24-j*.214,.177,.092,shade(drift,U(.8,1.04)))
  for j in range(6):
   x=s*(5.592-j*.17)
   r.b(x,-3.9,2.63+j*.154,.179,10.34-j*.35,.076,shade(drift,U(.84,1.09)))
  for j in range(10):
   v=-8.48+1.03*j
   wire(r,(s*5.599,v,2.596),(s*4.673,v,3.453),.06,wood)
  for j in range(7):
   y=-.455-.159*j if s>0 else -7.95+.159*j
   r.b(0,y,3.205,6.47,.155,.086,shade(drift,U(.83,1.1)))
  for j in range(13):
   x=(j-6)*.767
   wire(r,(x,.046 if s==1 else -8.17,3.532),(x,1.46 if s==1 else -9.25,2.524),.061,wood)
 for y in [-1.58,-3.68,-5.78,-7.48]:
  for x in [-3.19,3.19]:
   r.b(x,y,3.022,.31,.243,.16,drift)
   for dx in [-.092,.092]:plate(r,x+dx,y+.133,3.017,.021,iron,.043)
 for x in [-4.306,4.306]:
  for y in [-.412,-7.979]:g.b(x,y,1.59,.145,.134,3.22,drift)
  g.b(x,-4.21,.085,.133,7.59,.16,wood)
  g.b(x,-4.71,2.957,.145,.242,.226,wood)
  plate(g,x,-4.576,2.958,.058,brass)
 for x,w in [(-3.04,2.56),(1.272,2),(3.983,.67)]:g.b(x,-7.99,.071,w,.118,.148,wood)

 # Tool drawer under the register, hung cloth and cord.
 for s in [-1,1]:
  for j in range(4):
   g.b(.549*s,-6.026,.234+.18*j,.073,.579,.168,oak)
   wire(g,(.502*s,-6.134,.234+.18*j),(.502*s,-5.93,.234+.18*j),.013,brass)
  for j in range(8):
   y=-4.843-.194*j
   for h in [.169,.636,.885]:
    x=s*.85*(.828+.181*h)
    g.rod((x-.012*s,y,h),(x+.012*s,y,h),.012,brass,n=7)
 for j in range(6):
  y=-3.963+.063*j;h=.667+.021*cos(j)
  layer(g,"cloth").q((2.34,y,.807),(2.334,y+.063,.807),(2.319,y+.063,h),(2.319,y,h),brine if j in [1,4] else linen)
 # Split access plank repair, brass stitching and two worn fragments.
 for x,y,w in [(-1.64,-3.32,.53),(1.31,-2.22,.384),(-1.761,-6.18,.74)]:
  f=layer(g,'plank')
  f.b(x,y,.006,w,.196,.008,shade(drift,1.07))
  for i in [-1,1]:
   for j in [-1,1]:disk(g,x+i*(w/2-.031),y+.06*j,.011,.009,.004,iron,7)
 for x,y in [(-3.34,-1.692),(-3.018,-2.795),(-2.59,-2.551),(-2.732,-1.578)]:
  for j in range(3):
   a=U(-.3,.32)
   g.b(x+.017*j,y+.006*j,.006,.005,U(.08,.175),.003,shade(oak,U(.71,1.13)),rot=a)
 # Open boxes of supplies and hooks at the end of the right rack
 for i in range(3):
  x=3.979;y=-1.289-.137*i
  wire(g,(x,y,1.956),(x-.118,y,1.946),.006,brass)
  wire(g,(x-.118,y,1.946),(x-.118,y,1.79),.005,iron)
  arc(g,x-.073,y,1.79,.045,iron,.007,True,10,pi,tau)
 for x in [-.383,.36]:
  for j in range(4):
   y=-6.056+.084*j
   g.b(x,y,.024,.191,.076,.039,oak)


def grocery(g):
 hall(g);canopy(g);storefront(g);hull(g);racks(g);kitchen(g);life(g);joinery(g)
 for x,y in [(-2.6,-2),(2.6,-2),(0,-4.4),(-2.6,-6.6),(2.6,-6.6)]:
  lamp(layer(g,'reedBeam'),x,y,2.45,3.09,.166,'ffe4ae',4.45)
  for j in [-1,1]:arc(layer(g,'shade'),x,y,2.45+j*.073,.154,brass,.006,n=18)
  wire(layer(g,'reedBeam'),(x,y,3.077),(x,min([-1.58,-3.68,-5.78,-7.48],key=lambda p:abs(p-y)),3.077),.035,wood)
 wire(layer(g,'reedBeam'),(-4.35,-4.7,2.976),(4.35,-4.7,2.976),.016,tar)
 for i,x in enumerate([-2,1.9]):
  t=layer(g,'basket'+str(i))
  plate(t,x,-4.67,2.946,.083,iron,.068)
  plate(t,x,-4.66,2.946,.035,brass,.018)
  for s in [-1,1]:wire(t,(x,-4.7,2.942),(x+s*.248,-4.7,2.559),.012,wood)
  coil(t,x,-4.7,2.25,.271,.31,oak)
