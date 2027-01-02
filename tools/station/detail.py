# Details shared by the street façades, in local metres.
from contextlib import contextmanager
@contextmanager
def surface(name):
 global buf
 old=buf
 buf=groups[name+'_'+str(int((X-8100)//32))+'_'+str(int((Y0-6800)//48))]
 yield
 buf=old
def beam(a,b,r,c,rt=None,steps=7):
 if rt is None:rt=r
 x,y,z=a;u,v,w=b;dx=u-x;dy=v-y;dz=w-z
 length=hypot(dx,dy,dz)
 if length<1e-6:return
 t=atan2(dy,dx)
 ax,ay=-sin(t),cos(t)
 bx,by,bz=-cos(t)*dz/length,-sin(t)*dz/length,hypot(dx,dy)/length
 q=[(ax*l+bx*m,ay*l+by*m,bz*m) for l,m in ring(steps)]
 q1=[point(x+r*i,y+r*j,z+r*k) for i,j,k in q]
 q2=[point(u+rt*i,v+rt*j,w+rt*k) for i,j,k in q]
 for j in range(steps):quad(q1[j-1],q1[j],q2[j],q2[j-1],c)
def strand(ps,r,c):
 for a,b in zip(ps,ps[1:]):beam(a,b,r,c)
def torus(x,y,z,r,t,c):
 strand([(x+r*cos(i*pi/18),y,z+r*sin(i*pi/18)) for i in range(37)],t,c)
def blade(x,y,z,t,r,c,width=.39,forward=.04):
 # folded lanceolate leaf with a raised midrib
 u=cos(t)*r;v=sin(t)*r
 a=point(x,y,z);b=point(x+u,y+forward,z+v)
 m=point(x+u*.445,y+forward*.65+.095*r,z+v*.445)
 for s in (-1,1):
  p=point(x+u*.39-s*v*width,y+forward*.36,z+v*.39+s*u*width)
  tri(a,m,p,shade(c,1+.085*s))
  tri(p,m,b,shade(c,1.09+.08*s))
def blossom(x,y,z,r,c):
 for i in range(5):
  t=i*1.257+z*2
  blade(x,y,z,t,r,c,.56,r*.45)
 disc(x,y+r*.34,z,r*.34,'ffbc49',7)
def cascade(x,y,z,l,flowers=True,n=10):
 t=random.random()*6.28
 prev=(x,y,z)
 for j in range(n):
  k=j/n
  u=x+.12*(sin(t+k*4)-sin(t));v=y+.055*sin(k*4);w=z-k*l
  if j>0:beam(prev,(u,v,w),.011,'657138',steps=4)
  prev=(u,v,w)
  for s in [-1,1]:
   blade(u,v,w,-1.6+s*random.uniform(.6,1.66),(.22-.085*k)*random.uniform(.77,1.22),pick(['5f894a','91b34e','72a643','426f48','afc954']))
  if flowers and j%3==1:blossom(u+.024,v+.052,w,.063,pick(['fff6d5','ff977e','fbe9a1']))
def flowerbox(x,y,z,w,planter='ac6744'):
 block(x,y,z,w,.46,.262,planter)
 block(x,y,z+.105,w+.085,.491,.066,shade(planter,1.25))
 block(x,y,z-.082,w+.03,.491,.048,shade(planter,.81))
 block(x,y,z+.13,w-.054,.39,.042,'4e472d')
 for u in (-.39,.39):
  block(x+u*w,y,z-.16,.072,.52,.18,'39534a')
 for i in range(round(6*w)):
  u=x-w*.46+i*w*.92/(round(w*6)-1)
  h=z+random.uniform(.21,.397)
  for j in range(5):
   blade(u,y+.132,h-.065,random.uniform(-pi,pi),random.uniform(.14,.32),pick(['679543','4a7843','86ad55','b2c54c','718f35']),.32,random.uniform(-.21,.12))
  if i%2==0:blossom(u,y+.231,h+.045,random.uniform(.084,.131),pick(['f68861','ffbb45','fff6d5','ffc186','ff9492']))
  if i%6==3:cascade(u,y+.269,z+.23,random.uniform(.31,.66),False,4)
def canopy(x,y,z,w,paint):
 # Continuous convex canvas, narrow stitched edge and scalloped valance.
 n=max(5,int(w/.43)|1);step=w/n
 for j in range(n):
  l=x-w/2+j*step;r=l+step
  col=paint if j%2==0 else 'fff1ce'
  def at(u,t):return point(u,y+.028+1.39*sin(t*1.35),z-.064*t-.531*(1-cos(t*1.35)))
  for k in range(7):
   quad(at(l,k/7),at(r,k/7),at(r,(k+1)/7),at(l,(k+1)/7),col)
  y1=y+.028+1.39*sin(1.35);z1=z-.064-.531*(1-cos(1.35))
  for k in range(7):
   def hem(t,h=0):return point(l+t*step,y1+.009+h,z1-.11-.125*sin(pi*t)**.68+h)
   quad(point(l+k*step/7,y1,z1),point(l+(k+1)*step/7,y1,z1),hem((k+1)/7),hem(k/7),col)
   quad(hem(k/7),hem((k+1)/7),hem((k+1)/7,.016),hem(k/7,.016),shade(col,.74))
 beam((x-w*.5,y1-.05,z1-.057),(x+w*.5,y1-.05,z1-.057),.038,wood)
 for s in [-1,1]:
  u=x+s*(w*.5-.058)
  beam((u,y,z-.98),(u,y1-.05,z1-.057),.029,'544532')
  beam((u,y,z-.43),(u,y1-.05,z1-.057),.031,'544532')
def lantern(x,y,z):
 # Enamel bracket, brass finial, cut amber glass.
 c='24473e'
 ps=[(x,y+.11+.49*cos(t*.0982),z+.2+.25*sin(t*.0982)) for t in range(17)]
 strand(ps,.027,c)
 block(x,y+.071,z+.21,.145,.145,.467,c)
 y+=.603
 for level,r,h,rt,col in [(-.43,.035,.08,.086,gold),(-.35,.076,.108,.199,c),(-.245,.205,.046,.205,gold),(-.202,.161,.366,.219,'ffd47d'),(.162,.261,.044,.252,gold),(.203,.27,.149,.061,c),(.35,.078,.09,.033,gold)]:
  pole(x,y,z+level,r,h,col,rt,8)
 for i,j in ring(8):beam((x+.165*i,y+.165*j,z-.2),(x+.222*i,y+.222*j,z+.16),.011,c,steps=5)
def shopwindow(x,y,z,w,h,paint,num,j,s):
 # Shop interior behind a projecting bay, real shelves, drapes and exhibits.
 depth=.525 if num in [9,11,12,13,15] else .345
 Y=y+depth
 block(x,y+.022,z+h/2,w+.15,.05,h+.16,'243b3e')
 for k in range(6):
  block(x,y+.058,z+.11+h*(k+.5)*.133,w-.06,.04,h*.133-.005,shade('84503b',1.14-.104*k))
 for side in [-1,1]:
  block(x+side*(w/2-.07),y+depth*.47,z+h/2,.16,depth,h+.1,shade(paint,.81))
  block(x+side*(w/2-.08),Y,z+h/2,.109,.121,h+.14,'ffdfad')
  for i in range(4):
   u=x+side*(w/2-.19-.067*i)
   block(u,y+depth*.47,z+h*.537,.073,.087,h*.955,shade('bd7748',.71+i*.116))
 for k in [0,.73,1]:
  block(x,Y+.018,z+h*k,w,.106,.077,iv)
 for side in [-1,1]:
  block(x+side*w*.204,Y+.031,z+h*.5,.049,.079,h,'f5e1be')
 block(x,Y+.024,z-.084,w+.27,.34,.173,'e4bd88')
 block(x,y+depth*.52,z-.04,w,depth,.13,wood)
 block(x,y+depth*.5,z+h,w,.98*depth,.077,'87634d')
 for k in [-1,0,1]:
  u=x+k*w*.271
  block(u,y+.098,z+h*.87,w*.255,.085,h*.208,'ffbf6b' if k==0 else 'b37541')
  pole(u,y+depth*.57,z+1.29,.012,.645,'574032')
  pole(u,y+depth*.57,z+1.33,.139,.15,'ba7536',.037,9)
  orb(u,y+depth*.57,z+1.298,.078,'ffe288',1,1.34,9)
 for row in range(2):
  y1=y+depth*.59;z1=z+.162+row*.52
  block(x,y1,z1,w-.24,depth*.69,.052,'d19c5e')
  if num==9:
   for k in [-1,0,1]:clock(x+k*w*.244,y1,z1+.232,.161)
  elif num==11:
   for k in [-1,0,1]:
    v=x+k*w*.248
    pole(v,y1,z1+.03,.081,.2,pick(['f4d79a','ac7d51','ffd394']),.117,8)
    for i in range(6):blade(v,y1,z1+.212,i*.45+.4,.19,pick(['7ba33c','a8b657','699534']))
    for i in [-1,0,1]:blossom(v+i*.11,y1+.084,z1+.32,.081,pick(['e7625c','ffa132','fff5d5']))
  elif num==12:
   for k in [-1,0,1]:
    v=x+k*w*.259
    pole(v,y1,z1+.033,.165,.052,'f7dfa7',.21)
    if (k+row+j)%3==0:
     for i in range(4):pole(v,y1,z1+.09+.046*i,.163,.046,'fff2c2' if i%2 else 'dc7737',None,14)
     for i in [-1,0,1]:orb(v+i*.077,y1,z1+.30,.047,'da483a',1,1.3)
    else:
     orb(v,y1,z1+.145,.176,'d58b3b',.64,.595,10)
     for m in [-1,0,1]:orb(v+m*.068,y1+.022,z1+.213,.052,'f4ba6c',1.56,.58,7)
  else:
   for k in range(8):
    v=x+w*(k-3.5)*.086
    pole(v,y1,z1+.025,.062,random.uniform(.144,.32),pick(['ae7346','efbd71','cba476','88a581','e3916e']),.085,6)
 with surface('glass'):
  quad(point(x-w*.48,Y-.042,z),point(x-w*.48,Y-.042,z+h),point(x+w*.48,Y-.042,z+h),point(x+w*.48,Y-.042,z),'82aaa1')

def ornament(y,w,h,num,paint):
 # Cast brackets, plaster bands, split shutters, downpipes, vine runners.
 span=w/2
 for side in [-1,1]:
  x=side*(span-.311)
  pole(x,y+.461,.09,.074,h-.31,'586555')
  for i in range(1,int(h)):
   pole(x,y+.461,i,.09,.076,'b89152')
  block(x-side*.137,y+.164,h*.5,.61,.277,h-.37,'edd4a4')
  for j in range(7,int(h*2)-1):
   block(x-side*.137,y+.326,j*.5,.64,.091,.431,'ffe7ba')
  for j in range(1,round(span/.94)):
   block(side*j*.917,y+.276,h-.41,.13,.45,.177,'a57447')
  if num in (5,9,11,12,13,15,17,19):
   for k in range(3):
    cascade(x-side*(.27+k*.218),y+.541,h-.353,random.uniform(1.15,2.69),True,19)
   for j in range(20):
    a=side*(span-.5-j*.224);b=h-.43-.15*sin(j*.333)
    for k in range(4):
     blade(a,y+.529,b,random.uniform(0,6.28),random.uniform(.2,.41),pick(['a4b54b','90a83c','538047','728e30']),.37,.12)
    if j%4==1:cascade(a,y+.543,b,random.uniform(.52,1.09),True,9)
  if num==12:
   for i in range(5):
    a=side*(1.69+i*.097)
    cascade(a,y+.62,3.376,.62+.19*i,True,9)
   for i in range(14):
    a=side*(1.64+i*.249);b=3.45+.117*sin(i*.427)
    for k in range(3):
     blade(a,y+.536,b,random.uniform(0,6.28),random.uniform(.19,.38),pick(['a4c04b','81a83c','537447','728e30']),.32,.11)
    if i%3==1:blossom(a,y+.649,b,.106,'f9a24d')
   for i in range(11):
    a=side*(.8+i*.38);b=5.608-.37*sin(i*.313)
    blade(a,y+.435,b,random.uniform(.69,2.49),random.uniform(.135,.262),'98a94e',.24)
    blade(a,y+.437,b,random.uniform(3.65,5.52),random.uniform(.166,.292),'829f43',.28)
    beam((a,y+.425,b),(a+side*.383,y+.425,5.608-.37*sin((i+1)*.313)),.021,wood)
   torus(0,y+.612,5.47,.51,.031,gold)
   for i in range(4):
    a=side*(1.9+i*.18)
    block(a,y+1.382,-.625,.127,.027,1.13,shade('a66a3c',.82+i*.09))
 if num in (5,9,11,12,13,15,17,19):
  for s in [-1,1]:
   for i in range(1,round(w/2)-1):
    z=3.17
    a=s*i
    if i<2:continue
    block(a,y+.346,z,.087,.405,.255,wood)
 if num==12:
  # transom and numbered brass plaque
  block(0,y+.393,2.932,2.65,.18,.241,trim)
  block(0,y+.492,2.932,.615,.069,.315,'b48748')
  label(0,y+.547,2.941,'12',.222)

  # hanging trade sign
  x=-6.94
  beam((x,y+.21,3.62),(x,y+2.51,3.62),.043,'394c42')
  beam((x,y+.19,4.18),(x,y+1.51,3.62),.032,'394c42')
  for t in (1.64,2.2):beam((x,y+t,3.64),(x,y+t,3.18),.014,gold)
  old=X,Y0,H0,A
  u,v,z=point(x,y+1.92,2.797)
  for k in [-1,1]:
   origin(u+OX,v+OY,z+OH,old[3]+k*pi/2,'house439')
   leaf(0,.076,0,.476)
   torus(0,.104,0,.472,.045,gold)
  origin(*old,'house439')

def shrub(x,y,r,kind='round'):
 origin(x,y,H(x)-.07,0,'tree')
 if kind=='pine':
  pole(0,0,0,.126,3.45*r,'7a5239')
  for i in range(4):pole(0,0,(1.7+i*.97)*r,(1.85-.32*i)*r,2.66*r,'558261',.032,13)
  return
 trunk='84613f'
 beam((0,0,0),(.18*r,-.071,2.34*r),.248*r,trunk,.154*r,10)
 beam((.18*r,-.071,2.34*r),(-.28*r,.06,4.63*r),.162*r,trunk,.06*r)
 col=pick(['80a74c','799d4e','97b84c','669552','a4b346'])
 if kind=='sakura':col='ffa49c'
 if kind=='redmaple':col='c46035'
 with surface('foliage'):
  for j in range(18):
   a=j*2.4
   u,v=cos(a)*.432,sin(a)*.432
   for k in (-1,0,1):blade(u,v,.187,1.5+k*.89,.23+.11*sin(a*2),pick(['6e9338','a7bb4a','91b24e']),.251,.091)
   if j%3==0:blossom(u,v,.413,.096,pick(['ffc85a','fffbd4','e58660']))
  for i in range(8):
   t=i*2.399
   q=(1.32-i*.098)*r
   u=cos(t)*q;v=sin(t)*q;w=(3.11+.383*i+random.random()*.689)*r
   beam((.077,0,w*.615),(u,v,w),r*.091,trunk,r*.026)
   rad=r*random.uniform(1.03,1.58)
   c=shade(col,.69+.052*i)
   orb(u,v,w,rad*.93,c,1,.861,8)
   for j in range(4):
    a=j*1.571+t
    orb(u+.663*rad*cos(a),v+.663*rad*sin(a),w+rad*(.192+.192*cos(a*3)),rad*.573,shade(c,1.05+.07*j),1,.748,6)
   for j in range(42 if near(x,y,45) else 12):
    b=random.uniform(0,6.28);f=random.uniform(-1.31,1.34)
    ex=u+cos(b)*cos(f)*rad;ey=v+sin(b)*cos(f)*rad;ez=w+sin(f)*rad*.854
    cc=shade(c,random.uniform(.87,1.21)+.16*sin(f))
    for k in range(3):
     blade(ex,ey,ez,random.uniform(-pi,pi),r*random.uniform(.21,.57),cc,.432,random.uniform(-.32,.32))

def cornice(w,d,h,i,c):
 y=d*.5
 for s in (-1,1):
  # rounded crest capping, rain chain, brass collars
  beam((-w*.5,y+.54,h-.117),(w*.5,y+.54,h-.117),.086,'814b36',steps=12)
  for k in range(int(w//1.34)):
   beam((-w*.5+1.34*k,y+.54,h-.117),(-w*.5+1.34*k+.047,y+.54,h-.117),.094,'cea35c')
  x=s*w*.5
  for j in range(3):
   block(x-s*.202,y+.11,1.44+j*1.07,.48,.255,.104,'daa87a')
  if i==439:
   for k in range(4):
    x=s*(k+2)*w/11
    # Recessed balcony rails over each group of arched lights
    for j in [-1,1]:
     block(x+j*1.127,y+.134,4.42,.334,.184,1.46,'43695c')
     for q in range(8):
      block(x+j*1.127,y+.244,3.826+.176*q,.297,.071,.115,'678771',-.27)
     for q in [.03,1.36]:block(x+j*1.127,y+.255,3.728+q,.337,.071,.066,'2d5045')
    block(x,y+.353,3.56,2.778,.763,.184,'ab774c')
    for j in range(-6,7):
     pole(x+j*.207,y+.667,3.63,.016,.57,'344535',None,6)
     orb(x+j*.207,y+.668,4.092,.037,gold,1,1.1,6)
    beam((x-1.326,y+.67,4.203),(x+1.326,y+.67,4.203),.035,wood)
    for j in [-1,1]:
     beam((x+j*1.284,y+.67,4.203),(x+j*1.284,y+.071,4.203),.034,wood)
    if k!=1:flowerbox(x,y+.758,3.825,1.59,'486657')
    else:
     for j in [-1,1]:cascade(x+j*.981,y+.702,4.18,.83,True,9)
   for j in range(6):
    cascade(1.943*s+s*j*.213,y+1.451,.15,.94*random.uniform(.42,1.),True,8)
   # Match the hanging sign faces with a turned wooden edge.
   beam((-7.018,y+1.92,2.797),(-6.862,y+1.92,2.797),.489,wood,steps=32)
   for u in range(4):
    for v in range(4):
     q=s*(3.4+u*.35)
     blade(q,y+.53,5.67-v*.044,random.uniform(-pi,pi),.197,pick(['598753','7f9f40','94b156']),.3,.086)
 if i==439:
  # dormer front follows the roof up to the ridge
  front=y-2.006
  for s in [-1,1]:
   for j in range(4):
    v=front-.16-j*1.25
    beam((s*3.80,v,h+3.51),(0,v,h+6.02),.146,wood)
   q=[point(s*3.926,front+.33,h+3.59),point(0,front+.33,h+6.21),point(0,front-4.91,h+6.21),point(s*3.926,front-4.91,h+3.59)]
   if s<0:q.reverse()
   quad(*q,c)
   beam((s*3.926,front+.37,h+3.59),(0,front+.37,h+6.21),.171,'864e38',steps=12)
   beam((s*3.794,front+.41,h+3.393),(0,front+.41,h+5.92),.061,'f6cf8c')
   block(s*3.33,front+.03,h+2.636,.213,.208,1.951,wood)
   beam((s*2.217,front+.121,h+3.71),(s*2.217,front+.121,h+4.395),.101,wood)
   for u in range(5):
    cascade(s*(3.411-u*.24),front+.416,h+3.69,.5+random.random()*.75,True,7)
  tri(point(-3.91,front,h+3.59),point(0,front,h+6.21),point(3.91,front,h+3.59),'ffdcaa')
  block(0,front+.103,h+3.658,7.09,.21,.145,wood)
  torus(0,front+.153,h+4.604,.74,.082,wood)
  disc(0,front+.14,h+4.604,.74,trim,44)
  torus(0,front+.196,h+4.604,.616,.034,gold)
  leaf(0,front+.24,h+4.604,.56)
  for s in [-1,1]:
   block(s*1.123,front-.027,h+2.825,.104,.19,1.727,wood)
   flowerbox(s*2.04,front+.292,h+1.976,1.72,'a86e3c')
  beam((0,front+.426,h+6.21),(0,front-5.832,h+6.21),.17,wood)
  pole(0,front+.21,h+6.208,.052,.71,gold)
  orb(0,front+.21,h+6.723,.119,gold,1,1.21,12)
def towerdetail(h):
 for s in [-1,1]:
  for z in [.374,.55,5.84]:
   block(0,5.609,z,11.74,.348,.104,'ac753e')
  for t in [2.98,4.52]:
   x=s*t
   pole(x,5.679,.39,.143,5.53,'e7bf8d')
   for z in [.59,1.024,5.431,5.72]:
    pole(x,5.679,z,.22,.146,wood)
  lantern(s*4.529,5.76,3.839)
  for j in range(4):
   cascade(s*(5.45-j*.241),5.99,h-.16,random.uniform(.979,2.04),True,14)
  # copper standing seams
  for x in [0,1.527,3.046,4.58,6.197]:
   beam((x*s,6.405,h+.394),(.35*s*x/6.405,.449,h+7.349),.055,'9d985f')
  for k in range(12):
   block(k*.958-5.336,5.794,h-.394,.18,.43,.285,wood)
 torus(0,5.742,3.54,2.433,.089,'ae8247')
 torus(0,5.725,3.54,1.965,.029,'c09048')
 for j in range(60):
  t=j*pi/30
  disc(1.898*cos(t),5.721,3.54+1.898*sin(t),.021,'81552d')
 for t,f in [(.82,.72),(-1.22,.47)]:
  beam((-.321*sin(t),5.804,3.54-.321*cos(t)),(2.14*f*sin(t),5.804,3.54+2.14*f*cos(t)),.069,'4c3a2b',.036)
 orb(0,5.822,3.54,.126,gold)
def facade_station(w,d,h,c,part):
 y=d*.5
 iron='305854';edge='c8944c'
 if part:
  for s in [-1,1]:
   x=s*6.78
   for a in [x-.385,x+.385]:
    block(a,y+.232,3.19,.274,.44,6.38,'f5d5a4')
    for z in [.267,.758,4.18,5.78,6.19]:
     block(a,y+.251,z,.412,.51,.127,'b9875d')
   for j in range(5):
    cascade(s*(6.98-j*.283),y+.61,6.438,random.uniform(1.079,2.14),True,17)
   for j in range(6):
    blade(s*(3.51+j*.31),y+.452,6.134,random.uniform(.26,2.99),.267,'829d55',.318)
   for j in range(6):
    x=s*(1.127+.435*j)
    blade(x,y+.537,7.675-j*.127,.38 if s==1 else 2.762,.472,gold,.21)
    blade(x,y+.537,7.675-j*.127,-.65 if s==1 else 3.791,.359,gold,.23)
    beam((x,y+.485,7.675-j*.127),(x+s*.435,y+.485,7.548-j*.127),.04,edge)
  torus(0,y+.772,7.75,1.518,.083,edge)
  torus(0,y+.74,7.75,1.171,.027,wood)
  for t,f in [(.82,.72),(-1.22,.47)]:
   beam((0,y+.793,7.75),(1.27*f*sin(t),y+.793,7.75+1.27*f*cos(t)),.044,wood)
  for s in [-1,1]:
   beam((0,y+.40,9.68),(s*7.98,y+.40,6.633),.166,'855039')
   beam((0,y+.41,9.476),(s*7.98,y+.41,6.43),.068,edge)
   tri(point(0,y+.251,9.751),point(s*7.98,y+.251,6.593),point(0,y+.251,6.593),'f1c78f')
   quad(point(0,y+.357,9.71),point(s*8.18,y+.357,6.642),point(s*8.18,y-3.11,6.642),point(0,y-3.11,9.71),c)
  pole(0,y+.29,9.697,.057,.941,edge)
  orb(0,y+.29,10.47,.128,gold,1,1.18,12)
 for k in range(-int(w/8),int(w/8)+1):
  x=k*4
  if (not part and abs(x)<9) or (part and not x):continue
  # Deep fanlights and brass framed doors under the arcade.
  for side in [-1,1]:
   u=x+side*.578
   block(u,y+.276,1.241,1.128,.163,2.41,iron)
   block(u,y+.38,1.518,.916,.086,1.491,'487474')
   for z in [.172,.675,.84,2.217]:block(u,y+.43,z,1.01,.037,.048,edge)
   block(u,y+.44,1.52,.049,.065,1.46,'dec09a')
   pole(x+side*.161,y+.491,.959,.029,.593,gold)
   beam((x,y+.265,3.06),(x+side*.886,y+.265,3.885),.035,iv)
   block(x+side*1.46,y+.166,2.154,.145,.146,4.296,'c9a278')
  x-=1.86
  for z,r,b in [(0,.217,.31),(.31,.162,.206),(.509,.176,.061),(2.387,.148,.162),(2.515,.171,.126),(2.765,.171,.256)]:
   pole(x,y+2.7,z,r,b,iron if z<.44 or z>2.65 else edge,None,10)
  for side in (-1,1):
   if abs(x+2*side)>w*.5:continue
   ps=[(x+side*.954*(1-cos(t*.15708)),y+2.7,2.22+.837*sin(t*.15708)) for t in range(11)]
   strand(ps,.052,iron)
   torus(x+side*.312,y+2.699,2.747,.146,.026,edge)
  if abs(x+2)<w*.5:
   for j in range(9):block(x+j*.452,y+1.57,3.345,.035,3.74,.039,'47726b',-.083)
   for z in [3.017,3.263]:block(x+2,y+3.434,z,4.01,.042,.042,iron)
   pole(x+2,y+2.164,2.353,.118,.383,'ffe092',.162)
   pole(x+2,y+2.164,2.724,.208,.349,iron,.041)
   if not part and k%2==0:flowerbox(x+2,y+.417,5.031,3.18,iron)
def backdetail(w,d,h,ang,x,y,ground):
 for j in range(4):
  origin(x,y,ground,ang+j*pi/2,'town')
  l,m=(w,d) if j%2==0 else (d,w)
  if l<5 or h<2.5:continue
  for s in (-1,1):block(s*(l/2-.21),m/2+.062,h*.5,.356,.195,h,'ffdaaa')
  block(0,m/2+.128,.455,l,.217,.229,'b48765')
  for row in range(min(4,int(h/2.65))):
   n=min(8,round(l/3.68))
   for i in range(n):
    u=(i+.5-n*.5)*l/n
    v=m/2+.15;z=row*2.87+1.634
    block(u,v,z,1.526,.167,1.883,'ffebc7')
    block(u,v+.088,z,1.33,.12,1.687,'627a7c')
    block(u,v+.158,z,.059,.059,1.689,iv)
    block(u,v+.161,z+.184,1.398,.061,.069,iv)
    block(u,v+.156,z-.91,1.768,.287,.164,'be8554')
