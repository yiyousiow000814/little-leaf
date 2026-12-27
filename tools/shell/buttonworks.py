"""Shell-to-button workshop, east wash lean-to and half-height swing doors."""
from shop_parts import *
from grocery import wire,stool,lathe,coil,crate,prism
from random import choice
from craft import scallop,curve,skin,ridge,roundbox
from workshop_source import restore

# The original layout functions below document dimensions and pivots. Their
# decorative joinery library was overwritten by home door hardware upstream.
# workshop() loads the pre-hardware source mesh so no moving pieces are lost.
from shapely.geometry import Point,Polygon
import shapely as sh
pink='e3c0b2'; frame='5c4938';ash='d9cfc0';reed='c7b48c';blue='53688b';red='af3a35'
palette=[rose,'809a87','d6ac51',teal,ivory,'af6e4e','84b9c8',pearl,'b54148','d18769','dbb1a7','616b93']
def pane(g,w):
 p=layer(g,'nacre')
 cols=round(w/.15)
 for i in range(cols):
  x=-w/2+(i+.5)*w/cols
  for j in range(10):
   p.b(x,0,.975+.15*j,w/cols-.005,.04,.145,choice(['f0ded3','ecdfd6','f9ead3','fff0d9','e9e1e3']))
  g.b(x-w/cols/2,0,1.65,.012,.055,1.5,wood)
 for j in range(1,10):g.b(0,0,.9+.15*j,w,.06,.012,frame)
 for j in [-1,-.333,.333,1]:g.b(w*j*.5,0,1.65,.057,.129,1.56,frame)
 for z in [.93,2.38]:g.b(0,0,z,w+.11,.214,.07,frame)


def perforated(p,x,y,z,r):
 # Genuine drilled openings in a thin shell disc, with visible inner rims.
 t=p.sub(x,y,z,U(-3,3));edge=Point(0,0).buffer(r,5)
 for u,v in [(0,0)]+[(.59*cos(j*pi/3),.59*sin(j*pi/3)) for j in range(6)]:
  edge=edge.difference(Point(u*r,v*r).buffer(.215*r,2))
 t.flat(edge,.014,choice([ivory,pearl,'eacca9','efd8d0']))
 for ring in sh.get_rings(edge):
  coords=list(ring.coords)
  for a,b in zip(coords,coords[1:]):t.q((*a,0),(*b,0),(*b,.014),(*a,.014),'d6ac8e')
def facade(g):
 g.b(0,-4,-.491,11.5,8,.98,'ac9582',True)
 floor=layer(g,'tiles')
 for j in range(18):
  for i in range(26):
   floor.b((i-12.5)*10.9/26,-.3-(j+.5)*7.4/18,.002,10.9/26-.005,7.4/18-.005,.025,shade('e1cfb9' if (i+j)%2 else 'ecdfcc',U(.962,1.024)))
 step(g)
 openings=[(-5.1,-1.75,.9,2.4),(1.75,5.1,.9,2.4)]
 wall=layer(g,'stucco')
 walls(wall,0,-.15,11.5,3.2,pink,[openings[0],(-1.2,1.2,0,2.56),openings[1]])
 walls(wall,0,-7.85,11.5,3.2,pink,[(-4.48,-2.93,.98,2.4),(-1.75,2.1,.9,2.4)])
 walls(wall,-5.6,-4,7.404,3.2,pink,[(.4,2.6,.9,2.4)],pi/2)
 walls(wall,5.6,-4,7.404,3.2,pink,[(-1.6,-.2,0,2.56)],pi/2)
 pane(g.sub(-5.6,-2.5,0,pi/2),2.2)
 for s in [-1,1]:pane(g.sub(s*3.425,-.112),3.35)
 for x,w in [(-3.705,1.55),(.175,3.85)]:pane(g.sub(x,-7.86),w)
 # Broken-shell aggregate both inside and out; no printed symbols.
 for i in range(260):
  x=choice([-1,1])*U(1.62,5.59);z=U(.19,.78)
  y=.017 if i%2 else -.297
  plate(g,x,y,z,U(.012,.034),choice([ivory,pearl,'d1a49c']),.025,8)
  if i%4==1:plate(g,x,y+.003,z,.011,'af7e6b',.01,8)
 for s in [-1,1]:
  g.b(s*2,.66,1.51,.236,.241,3.04,frame,True)
  for z in [.18,2.54,2.72]:g.b(s*2,.66,z,.279,.295,.112,wood)
  g.b(s*1.203,-.09,1.26,.093,.3,2.51,frame)
  leaf=part(g,'left' if s<0 else 'right',(s*1.16,-.08,0))
  for j in range(6):
   x=s*(j+.5)*.192
   leaf.b(x,-.081,.589,.189,.082,1.134,shade(rose,U(.95,1.06)))
   for k in range(4):milled(leaf,x,-.027,.234+k*.219,.048+.006*sin(j+k),choice([ivory,pearl,'d99f94']),(j+k)%3)
  for z in [.107,1.084]:
   leaf.b(s*.58,-.081,z,1.148,.112,.091,'aa5559')
   leaf.b(s*1.009,-.018,z,.28,.023,.046,brass)
   disk(g,s*1.155,-.06,z+.076,.028,.148,brass)
  globe(leaf,s*.106,-.007,.97,.044,brass)
 roof=layer(g,'roof')
 # Sloping lined roof with the gable let into it, rather than a flat ceiling.
 def ring(a,dz):
  return [(u*(6.45-3.15*a),-3.975+v*(4.725-4.55*a),2.86+4.29*a+dz)for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 strawtop=layer(g,'reed')
 for j in range(4):
  for k in range(23):
   a=ring(k/23,0);b=ring((k+1)/23,-.036);l=ring(k/23,-.045)
   strawtop.q(a[j-1],a[j],b[j],b[j-1],shade(reed,U(.92,1.03)))
   strawtop.q(a[j-1],a[j],l[j],l[j-1],'967751')
  a=ring(0,-.255);b=ring(1,-.255);c=ring(0,0)
  roof.q(a[j-1],a[j],b[j],b[j-1],'ad895d')
  roof.q(a[j-1],a[j],c[j],c[j-1],wood)
  wire(roof,a[j],b[j],.101,frame)
  wire(roof,c[j],ring(1,0)[j],.079,'d4b585')
 roof.q(*ring(1,0),reed)
 for v in [-2.28,-4.28,-6.28]:
  roof.b(0,v,3.094,10.98,.169,.18,frame)
  for s in [-1,1]:wire(roof,(s*5.34,v,3.06),(s*2.55,v,5.46),.074,wood)
 for x in [-4,-2,0,2,4]:
  for s in [-1,1]:wire(roof,(x,-3.975+4.67*s,2.61),(x*.7,-3.975+.19*s,6.887),.057,wood)
 roof.b(0,-3.974,7.102,6.77,.386,.129,straw)
 for s in [-1,1]:
  def pt(x,y,t=0):return s*x,y,6.833-1.258*x+t
  for k in range(18):
   l=k*2.888/18;r=(k+1)*2.888/18
   strawtop.q(pt(l,1.15),pt(l,-4),pt(r,-4,-.038),pt(r,1.15,-.038),'c2a57c')
   strawtop.q(pt(r,1.15),pt(r,-4),pt(r,-4,-.041),pt(r,1.15,-.041),wood)
  roof.q(pt(0,1.15,-.22),pt(2.888,1.15,-.22),pt(2.888,-4,-.22),pt(0,-4,-.22),wood)
  roof.q(pt(0,1.15),pt(2.888,1.15),pt(2.888,1.15,-.225),pt(0,1.15,-.225),frame)
  wire(roof,pt(0,1.163,-.17),pt(2.888,1.163,-.17),.064,oak)
  roof.b(s*2.875,-1.41,3.055,.075,5.14,.31,frame)
 roof.tri((-2.82,.653,3),(2.82,.653,3),(0,.653,6.59),pink)
 roof.b(0,.665,2.855,4.3,.233,.315,frame)
 for j in range(-5,6):milled(roof,j*.377,.838,2.855,.118+.011*cos(j),palette[abs(j)+2],abs(j)%4)
 p=layer(g,'pearl')
 plate(p,0,.815,4.35,1.05,pearl,.137,80)
 for r,c,w in [(.961,'fbeddb',.084),(.816,'d5ab93',.028),(.749,ivory,.014)]:arc(p,0,.837,4.35,r,c,w,True,70)
 for s in [-1,1]:
  x=s*.291
  for z in [4.043,4.657]:
   plate(roof,x,.829,z,.134,frame,.019,32);arc(p,x,.837,z,.148,'cda49b',.025,True)
  for j in [-1,1]:
   line(roof,[(x+.033*j+.026*sin(t*tau),.814+.192*sin(t*pi),4.043+.614*t)for t in [i/19 for i in range(20)]],.051,'b92232' if j<0 else 'dc4034',10)

def yard(g):
 g.b(8,-5.2,-.39,4.5,4.8,.804,ash,True)
 roof=layer(g,'roof')
 for x,y in [(10.1,-2.95),(10.1,-5.05),(7.9,-2.95)]:
  g.b(x,y,1.3,.302,.302,2.6,ash,True)
  for h in [.1,2.48]:g.b(x,y,h,.38,.38,.184,'bdb1a2')
 g.b(8,-7.45,1.3,4.5,.3,2.6,ash,True)
 for y in [-7.3,-7.6]:
  roof.q((5.75,y,2.59),(10.25,y,2.59),(10.25,y,2.696),(5.75,y,3.661),ash)
 roof.q((10.25,-7.6,2.59),(10.25,-7.3,2.59),(10.25,-7.3,2.696),(10.25,-7.6,2.696),ash)
 for y in [-3,-5.02,-7.42]:wire(roof,(5.74,y,3.58),(10.51,y,2.557),.091,frame)
 for j in range(17):
  a=5.741+.286*j;b=a+.289;z=3.8-.215*(a-5.741)
  layer(g,'reed').q((a,-2.54,z),(a,-7.87,z),(b,-7.87,z-.087),(b,-2.54,z-.087),'b59568')
  roof.q((a,-2.54,z),(b,-2.54,z-.087),(b,-2.54,z-.228),(a,-2.54,z-.141),wood)
 roof.q((5.74,-2.54,3.66),(5.74,-7.87,3.66),(10.6,-7.87,2.615),(10.6,-2.54,2.615),'9c774a')
 line(roof,[(10.54,-7.89,2.646),(10.54,-2.58,2.646),(10.54,-2.58,2.492),(7.74,-2.58,2.403),(7.74,-2.58,1.17),(7.74,-3.46,1.09)],.071,'507977',12)
 rinse(g)
 for j in range(6):
  h=.241+j*.41
  for i in range(7):
   roundbox(g,6.104+i*.636,-7.288,h,.626,.046,.394,shade('d2c5ae',U(.9,1.073)),.017,.008)
 for v in [-2.818,-4.957,-7.253]:
  wire(roof,(10.145,v,2.205),(9.448,v,2.738),.052,wood)
 for k in range(4):disk(roof,7.74,-2.58,1.277+.331*k,.084,.066,brass)
 for x in [7.74,8.907,10.04]:
  wire(roof,(x,-2.57,2.407+.039*(x-7.74)),(x,-2.72,3.55-.215*(x-5.74)),.019,iron)
 # Edge of the shell heap flattens into individual discarded pieces.
 for i in range(185):
  a=U(0,tau);r=sqrt(U(.003,1))
  x=-4.15+cos(a)*r;y=1.19+.437*r*sin(a)
  h=.64*(1-r)+U(.005,.089)
  p=g.sub(x,y,h,U(-pi,pi))
  if r<.89:globe(p,0,0,-.091,.154,choice(['d4b9a0','c2947a','cfad97']),.8,.61,7)
  if i%4:scallop(p,0,0,-.021,U(.113,.232),choice([pearl,'e4b999','dd9274','ffe3bb','c9978d']),U(-pi,pi),U(.12,.94))
  else:perforated(p,0,0,.048,.102)
 roundbox(g,-4.15,1.19,.039,1.44,.603,.098,'aa8872',.295,.021,True)
 outside(g)

def machines(g,plan):
 wire(g,(-5.2,-1.35,2.8),(5.2,-1.35,2.8),.042,iron)
 for x in [-4.98,-1.63,1.63,4.98]:
  wire(layer(g,'roof'),(x,-1.35,2.804),(x,-1.35,3.43),.031,frame)
  g.rod((x-.064,-1.35,2.8),(x+.064,-1.35,2.8),.077,brass,n=12)
 for j,t in enumerate(plan['items'][5:9]):
  x=t['u']+.65;p=g.sub(x,-.834)
  roundbox(p,0,0,.737,1.296,.841,.082,shade(oak,.93+.045*j),.048,.012,True)
  for k in [-1,1]:
   roundbox(p,k*.487,0,.685,.046,.754,.057,wood,.009)
   plate(p,k*.549,.411,.734,.012,brass)
  for i in range(45):
   u=U(-.537,.431);v=U(-.307,.364)
   disk(p,u,v,.78,U(.001,.006),.002,choice([ivory,'ceb797']),7)
  for s in [-1,1]:
   for v in [-.296,.296]:
    p.b(.532*s,v,.36,.082,.079,.71,frame,True)
    plate(p,.532*s,.429,.738,.013,brass)
   p.b(.53*s,0,.171,.064,.72,.116,iron)
  p.b(0,0,.296,.914,.167,.044,iron)
  p.b(-.16,-.184,.186,.422,.271,.051,iron)
  for n in range(6):p.b(-.32+n*.063,-.184,.215,.014,.241,.01,brass)
  y=-.516
  wheel=part(p,'wheel'+str(j),(.359,-.276,1.173))
  # Vertical wheel in the XY facade plane, drive shaft runs east-west.
  p.rod((.33,y,2.8),(.404,y,2.8),.162,iron,n=22)
  if j!=2:
   p.rod((.32,y,1.173),(.42,y,1.173),.16,iron,n=24)
   wire(p,(.369,y,1.173),(.369,-.273,1.173),.052,brass)
   roundbox(p,.369,-.407,1.168,.187,.156,.181,teal,.045,.018)
   for s in [-1,1]:
    line(p,[(.37,y+.16*s,2.802),(.37,y+.16*s,1.173)],.022,'783d22')
    line(p,[(.37,y+.16*cos(k*pi/16),1.173-.16*sin(k*pi/16) if s<0 else 2.802+.16*sin(k*pi/16))for k in range(17)],.022,'783d22')
   arc(wheel,.359,-.276,1.173,.241,iron,.027,True)
   plate(wheel,.359,-.251,1.173,.062,brass)
   for i in range(8):wire(wheel,(.359,-.276,1.173),(.359+.226*cos(i*pi/4),-.276,1.173+.226*sin(i*pi/4)),.014,iron)
   p.b(.359,-.095,1.01,.094,.155,.45,iron)
   wire(p,(.359,-.217,.212),(.359,-.189,1.163),.019,brass)
   p.rod((.359,-.09,1.173),(.359,-.272,1.173),.041,iron)
   punch=layer(p,'punch')
   disk(punch,-.117,-.213,1.33,.038,.436,brass)
   disk(punch,-.117,-.213,.913,.058,.041,iron)
   perforated(p,-.104,-.217,.824,.095)
  else:
   roundbox(p,.298,-.09,.787,.522,.522,.014,'558890',.021,.005,rot=-.09)
   for u in [.152,.189,.227]:wire(p,(u,-.217,.809),(u+.039,-.23,.809),.008,brass)
   curve(p,(.388,-.214,.81),(.462,-.269,.818),(.501,-.175,.811),.008,iron)
   disk(p,.487,-.161,.839,.027,.046,'7e5144')
   for k in [-1,1]:wire(p,(.204,.248+k*.021,.793),(.45,.246+k*.009,.792),.008,iron)
   for i,r in enumerate([.085,.061,.037]):
    arc(p,.147+i*.134,-.061,.805,r,brass,.012,n=17)
    disk(p,.167+i*.128,-.266,.814,.024,.025,iron)
   wire(p,(.073,.108,.803),(.49,.129,.803),.015,iron)
   arc(p,.489,.13,.805,.036,iron,.009)
   line(p,[(.37,y,2.782),(.39,y,2.17),(.51,y,1.94),(.53,y,2.12)],.022,wood)
  press(p,j)
  seat=g.sub(x-.114,-1.398,0,j*.567)
  for a in [0,tau/3,tau*2/3]:
   leg=seat.sub(0,0,0,a)
   leg.rod((0,.149,.012),(0,.087,.445),.026,wood,.033,n=10,solid=True)
   disk(leg,0,.144,.066,.03,.063,tar)
  arc(seat,0,0,.167,.124,wood,.012)
  disk(seat,0,0,.476,.168,.051,frame,24,True)
  lathe(seat,0,0,.461,[(0,.173),(.022,.158),(.026,.141),(.02,0)],shade(oak,U(.84,1.17)),24)
 # Real staves, offset metal hoops and the driving spindle
 wire(g,(2.84,-6.1,.866),(5.183,-6.1,.866),.066,iron)
 for i in range(2):
  x=3.441+1.112*i
  p=part(g,'drum'+str(i),(x,-6.1,.866))
  p.rod((x-.441,-6.1,.866),(x+.441,-6.1,.866),.459,wood,n=8)
  p.rod((x+.44,-6.1,.866),(x-.447,-6.1,.866),.458,wood,n=8)
  for j in range(8):
   def at(u,t):return (x+u,-6.1+.482*cos(t),.866+.482*sin(t))
   a=j*pi/4+.006;b=a+pi/4-.012
   def stave(u,t):
    return tuple(a*(1-t)+b*t for a,b in zip(at(u,j*pi/4),at(u,(j+1)*pi/4)))
   for k in range(3):
    l=k/3+.007;r=l+.319
    p.q(stave(-.439,l),stave(-.439,r),stave(.439,r),stave(.439,l),shade(oak,U(.811,1.078)-.05*i))
   if j==(i+1)*2:
    for u in [-.223,.223]:wire(p,stave(u,.18),stave(u,.82),.019,iron)
    wire(p,stave(-.223,.5),stave(.223,.5),.023,brass)
    globe(p,*stave(0,.5),.053,brass,n=10)
   for u in [-.33,.33]:globe(p,*at(u,a),.023,brass,n=7)
  for s in [-1,1]:
   p.rod((x+s*.29,-6.1,.866),(x+s*.36,-6.1,.866),.498,iron,n=8)
   g.b(x+.484*s,-6.1,.431,.093,.248,.888,wood,True)
  roundbox(g,x,-6.1,.138,1.062,.943,.21,frame,.053,.022,True)
  for k in [-1,1]:
   roundbox(g,x,-6.1+.423*k,.243,1.059,.101,.06,wood,.023)
   for u in [-.421,.421]:disk(g,x+u,-6.1+.419*k,.286,.023,.021,brass,6)
  g.rod((x-.441,-6.1,.866),(x+.441,-6.1,.866),.424,wood,n=8,solid=True)
  for s in [-1,1]:
   g.b(x+.484*s,-6.1,.869,.104,.284,.089,iron)
   wire(g,(x+.484*s,-5.981,.729),(x+.484*s,-5.718,.229),.04,wood)
 for y,z in [(-1.35,2.8),(-6.1,2.8),(-6.1,.866)]:g.rod((5.078,y,z),(5.162,y,z),.149,iron,n=18)
 for s in [-1,1]:
  line(g,[(5.116,-1.35,2.8+s*.14),(5.116,-6.1,2.8+s*.14)],.022,wood)
  wire(g,(5.116,-6.1+.14*s,2.8),(5.116,-6.1+.14*s,.866),.021,wood)
 wire(g,(5.12,-6.1,2.8),(5.12,-6.1,3.42),.04,frame)


def retail(g):
 p=g.sub(-5.175,-5.5,0,-pi/2)
 p.b(0,0,1.104,3.2,.438,2.2,tar,True)
 for i in range(16):
  for j in range(10):
   drawer(p,i,j,palette)
 for h in [.054,2.203,2.244]:roundbox(p,0,0,h,3.28,.531,.058,frame if h!=2.203 else oak,.028)
 for x in [-1.612,1.612]:roundbox(p,x,0,1.1,.053,.509,2.162,frame,.021)
 p=g.sub(-1.6,-4.6)
 disk(p,0,0,.697,.51,.69,wood,24,True)
 p=part(p,'carousel',(0,0,.78))
 disk(p,0,0,.783,.899,.1,oak,48,True)
 for j in range(12):
  a=p.sub(0,0,0,j*pi/6)
  a.tri((0,0,.79),(-.23,.864,.79),(.23,.864,.79),shade(palette[j],.82))
  a.rod((0,0,.799),(.23,.86,.799),.016,brass)
  for i in range(8+(j*7)%9):
   y=.32+.136*(i//4)+U(-.039,.043)
   milled(a,(-.163+.107*(i%4))*y+U(-.016,.016),y,.807+.006*(i%3),U(.028,.042),shade(palette[j],U(.88,1.12)),j%4,True)
 for j in range(19):
  t=j*2.39996;r=.041*sqrt(j)
  button(p,r*cos(t),r*sin(t),.821+.006*(j%3),.031,palette[(j*5)%12],True)
 arc(p,0,0,.79,.887,brass,.021,False,48)
 roundbox(g,1.55,-3.6,.44,1.9,.6,.88,rose,.062,.013,True)
 for h in [.083,.158,.842]:
  roundbox(g,1.55,-3.6,h,1.935,.647,.046,frame if h<.1 else oak,.045)
 for x in [1.09,2.014]:
  roundbox(g,x,-3.292,.451,.773,.043,.485,'b1696d',.016)
  roundbox(g,x,-3.263,.451,.712,.024,.436,'ce8d83',.011)
  for k in [-1,1]:
   for h in [.285,.615]:plate(g,x+.309*k,-3.242,h,.012,brass)
 for x in [.66,1.55,2.446]:
  g.b(x,-3.284,.492,.089,.064,.934,'a05c4a')
 for z in [.119,.784,.926]:
  g.b(1.55,-3.276,z,1.926,.077,.077,wood)
 for x in [1.09,2.014]:
  button(g,x,-3.202,.457,.167,pearl)
 g.b(1.55,-3.6,.916,1.931,.619,.066,'466485')
 for j in range(3):
  x=.885+j*.347
  g.b(x,-3.54,.955,.296,.351,.015,ivory)
  for i in range(6):button(g,x-.063+.124*(i%2),-3.64+.105*(i//2),.98,.047,palette[3*j+i],True)
 for j in range(10):
  x=1.825+.062*j
  button(g,x,-3.446,1.203,.031,palette[j])
 g.rod((1.763,-3.475,1.203),(2.451,-3.475,1.203),.009,iron)
 for x in [1.763,2.451]:disk(g,x,-3.475,1.223,.017,.192,brass)

 layer(g,'seaGlass').b(1.55,-3.6,1.013,1.86,.573,.012,pearl)
 for s in [-1,1]:
  g.b(1.55+s*.93,-3.6,.987,.044,.621,.083,wood)
  g.b(1.55,-3.6+.29*s,.987,1.904,.042,.082,wood)
  wire(g,(-4.76,-6.39+.234*s,.024),(-4.95,-6.39+.234*s,2.21),.032,frame)
 for j in range(7):
  x=-4.77-.026*j;z=.19+.291*j
  wire(g,(x,-6.623,z),(x,-6.155,z),.024,wood)
 wire(g,(-4.939,-7.12,2.22),(-4.939,-3.85,2.22),.023,brass)
 for j in range(58):
  a=U(0,tau);r=U(.018,.268)
  button(p,r*cos(a),r*sin(a),.814+.009*(j%4),.034,choice(palette),True)
 for x,y,h,a in [(-2.75,-4.30,.442,.37),(-.55,-5.15,.48,.14),(-1.79,-5.871,.388,-.6)]:
  stool(g.sub(x,y,0,a),.183,h,wood)
 # Order parcel tied with red cord
 p=g.sub(2.256,-3.701,1.026,-.157)
 package(p)
 # Mending chair, missing button on the coat
 p=g.sub(1.5,-4.30,0,.19)
 roundbox(p,0,0,.459,.49,.481,.066,blue,.059,.02,True)
 for s in [-1,1]:
  p.b(s*.201,.176,.231,.041,.053,.46,frame,True)
  p.b(s*.201,-.211,.455,.045,.056,.91,frame,True)
 p.b(0,-.215,.817,.452,.049,.116,frame)
 jacket(p)
 # Short swaying line of rejects with a two-button head
 for j in range(22):
  x=-.36+.051*j;y=-5.61-.114*sin(j*.41)
  button(g,x,y,.027,.037 if j<20 else .062,palette[(j//3)%9],True)
  if j%4==1:button(g,x,y+.085,.026,.024,teal,True)

def table(g,x,y,w,d,h):
 g.b(x,y,h-.04,w,d,.078,oak,True)
 for s in [-1,1]:
  for k in [-1,1]:g.b(x+s*(w/2-.08),y+k*(d/2-.084),h*.49,.072,.076,h*.98,frame,True)
def life(g):
 table(g,4.2,-3.3,2.1,.7,.78)
 for i in [-1,1]:
  stool(g.sub(4.22+.54*i,-3.945,0,i*.25),.174,.41+.067*i,blue if i<0 else wood)
  p=g.sub(4.2+.618*i,-3.29,.78,U(-.05,.05))
  crate(p,.665,.5,.109)
  for j in range(52):
   u,v=U(-.29,.29),U(-.208,.205)
   button(p,u,v,.061+.013*(j%4),.032,choice(palette) if i<0 else 'cfb09a',True)
 for j in range(24):button(g,4.22+U(-.19,.19),-3.33+U(-.17,.2),.79+.01*(j%2),.024,pearl,True)
 for j in range(5):
  z=.26+.329*j
  for s in [-1,1]:g.b(.2,-7.2+.32*s,z,3.59,.048,.072,wood,True)
  for i in range(42):g.b(-1.53+i*.084,-7.2,z,.012,.631,.011,'a38360')
  for i in range(9):g.b(.2,-7.47+i*.067,z,3.53,.01,.009,'b99b78')
  for i in range(34-j*3):button(g,-1.34+i*.092,U(-7.39,-6.97),z+.023,.04,pearl,True)
 for x in [-1.55,1.95]:g.b(x,-7.21,.866,.083,.651,1.72,wood,True)
 table(g,-3.575,-7.225,1.75,.75,.657)
 for j in range(4):
  p=g.sub(-4.26+j*.304,-7.22+U(-.13,.13),.666,U(-.187,.22))
  c=palette[[2,7,3,8][j]]
  parcel(p,c,j)
 globe(g,-2.936,-7.221,.763,.116,teal,1,.83)
 disk(g,-2.936,-7.221,.864,.071,.035,brass)
 arc(g,-2.936,-7.221,.839,.115,frame,.012,True,22,0,pi)
 curve(g,(-2.885,-7.22,.744),(-2.769,-7.22,.756),(-2.753,-7.22,.854),.043,teal,9,.017)
 for k in range(2):
  a=-3.065+k*.166
  lathe(g,a,-6.993,.66,[(0,.028),(.068,.048),(.072,.041),(.012,.031)],ivory,18)
  disk(g,a,-6.993,.709,.039,.004,'865134')
  arc(g,a,-6.993,.711,.045,teal,.003,n=18)
 sacks(g)
 for x,y in [(-2,-2.28),(-2,-6.28),(1.61,-2.28),(2.92,-4.28)]:
  p=layer(g,'roof')
  lamp(p,x,y,2.524,3.09,.15,'ffdfba',4.55)
  lathe(p,x,y,2.551,[(0,.253),(.056,.223),(.147,.125),(.155,.058)],ivory,24)
  arc(p,x,y,2.551,.252,brass,.012,n=29)

def drying_line(g):
 # Back wall above the drums. Shorter second cord still being strung.
 q=g.sub(3.65,-7.68,2.36)
 cord=layer(q,'cloth')
 for x in (-1.24,1.24):
  q.rod((x,-.026,0),(x,.109,0),.035,oak,n=10)
 def at(t):return (2.48*t-1.24,.076+.035*sin(t*pi),-.235*sin(t*pi))
 ridge(cord,[at(i/24) for i in range(25)],.008,wood)
 for i in range(11):
  t=.035+.093*i
  p=q.sub(*at(t),.18*sin(i*4.3))
  count=[2,4,3,4,5,3,4,2,3,4,1][i]
  def pt(j):return (.034*sin(.84*j+i)*j*.28,.017*sin(1.4*j),-.179*j)
  line(layer(p,'cloth'),[pt(j) for j in range(count+1)],.005,straw)
  for j in range(1,count+1):
   x,y,h=pt(j)
   scallop(layer(p,'nacre'),x,y+.021,h,.108+.018*sin(7*i+j),[ivory,pink,'df956c',pearl,'92b7af'][(i+2*j)%5],.13*sin(i+j),1.22)
   globe(layer(p,'nacre'),x,y,h,.021,teal if j==count else oak,n=8)
  if i==10:line(layer(p,'cloth'),[pt(1),(.037,.055,-.47),(.016,.041,-.65)],.005,straw)

def apron(g):
 cloth=layer(g,'cloth')
 for side in (-1,1):
  curve(cloth,(0,.063,.075),(.095*side,.072,-.046),(.12*side,.091,-.212),.016,straw)
  curve(cloth,(.216*side,.081,-.49),(.39*side,.132,-.63),(.3*side,.12,-.869),.013,teal)
 def point(u,v):
  return (.23*u*(.47+.57*min(1,2.91*v))+.032*v,.103+.02*cos(u*10+v*2)+.041*v,-.2-.94*v+.021*v*sin(5*u))
 rows=[[point((j-8)/8,v) for j in range(17)] for v in (0,.18,.33,.41,.53,.69,.87,.9,.976,1)]
 skin(cloth,rows,lambda i,j:shade(straw if i in (6,8) else teal,.94+.08*sin(j*.85)),False)
 def pocket(u,v):
  x,y,h=point(u,v)
  return x,y+.026,h
 skin(cloth,[[pocket(j/8,v)for j in range(-4,5)]for v in [.44,.46,.62,.66]],lambda i,j:ivory if not i else '569e94',False)
 for u in (-.36,.36):plate(layer(g,'metal'),*pocket(u,.47),.012,brass,.01,10)

def tools_and_apron(g):
 # Right wall just inside the east door. No projection into the door opening.
 q=g.sub(5.437,-2.77,2.04,pi/2)
 roundbox(q,0,0,0,2.11,.049,.145,wood,.016)
 metal=layer(q,'metal')
 for x in [-.786,-.484,-.136,.47]:
  q.rod((x,0,.006),(x,.129,.066),.026,oak,.034,10)
 apron(q.sub(.47,0,0))
 for i,x in enumerate([-.786,-.484]):
  u=q.sub(x,.096,.027)
  arc(layer(u,'metal'),0,0,0,.046,brass,.011,True,16)
  u.rod((0,0,-.042),(0,0,-.216),.034,red if i else oak,.027,12)
  disk(layer(u,'metal'),0,0,-.195,.035,.031,brass,12)
  if i:layer(u,'metal').b(0,0,-.339,.069,.023,.264,'a4afac')
  else:u.rod((-.119,0,-.245),(.118,0,-.245),.067,straw,n=14)
 # Pair of tongs, burnished ends and a brass pivot.
 for j in [-1,1]:
  line(metal,[(-.136+.081*j,.086,-.43),(-.136,.083,-.19),(-.136-.065*j,.081,-.042),(-.136,.078,.081)],.018,iron)
  wire(q,(-.136+.081*j,.086,-.43),(-.136+.034*j,.084,-.274),.024,red)
 plate(metal,-.136,.113,-.19,.031,brass,.048)

def workshop(g,plan):
 restore(g,meta)
 drying_line(g)
 tools_and_apron(g)
