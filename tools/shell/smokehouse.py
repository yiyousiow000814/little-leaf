"""The open smokehouse. Plan coordinates in metres from the front opening."""
from shop_parts import *
from grocery import lathe,wire,stool,bottle,prism
from random import choice
from mesh import collision
from catch_of_day import *

lava='4c4844';red='b2583a';cedar='b98a55';tin='47565a';copper='b8703f'
def band(p,z,r,h,R,c,n=80):
 for j in range(n):
  a=j*tau/n;b=(j+1)*tau/n
  p.q((r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),(R*cos(b),R*sin(b),h),(R*cos(a),R*sin(a),h),c)

def segment(f,r,R,a,b,z,h,c,solid=False):
 def at(r,t,h):return r*sin(t),r*cos(t),h
 # Upper bevel catching light along both curved edges
 e=min(.012,h*.18)
 ring=[(r,z),(r,z+h-e),(r+e,z+h),(R-e,z+h),(R,z+h-e),(R,z)]
 l=[at(u,a,v) for u,v in ring];q=[at(u,b,v) for u,v in ring]
 for j in range(6):f.q(l[j-1],q[j-1],q[j],l[j],c,solid)
 for side in [l,q]:
  for j in range(2,6):f.tri(side[0],side[j-1],side[j],shade(c,.86),solid)

def volcanic_stone(f,r,R,a,b,z,h,c):
 # Rounded, hand-fitted individual stones. Vary the four bevels independently.
 rng=random.Random(round(1e5*a)+round(1e3*z))
 centre=(a+b)*.5
 span=(b-a)*.5
 taper=rng.uniform(-.084,.084)
 rise=rng.uniform(-.022,.022)
 rows=[]
 for level,scale in [(0,.64),(.15,.93),(.56,1),(.86,.94),(1,.62)]:
  row=[]
  for j in range(10):
   def rounded(t):return copysign(abs(t)**.61,t)
   u=rounded(cos(j*pi/5));v=rounded(sin(j*pi/5))
   theta=centre+span*(scale*u+(level-.5)*taper)
   radius=(r+R)*.5+(R-r)*.5*v*scale+rng.uniform(-.009,.009)
   row.append((radius*sin(theta),radius*cos(theta),z+level*h+rise*u+rng.uniform(-.009,.009)))
  rows.append(row)
 skin(layer(f,'basalt'),rows,lambda i,j:shade(c,[.8,.95,1,1.06][i]),caps=True)

def structure(g,f):
 step(g)
 disk(layer(f,'gravel'),0,0,.009,5.,1.03,'b9ab94',100,True)
 for i in range(96):
  a=i*tau/96;b=(i+1)*tau/96

  collision.append((f.at(0,0,.009),f.at(5*cos(a),5*sin(a),.009),f.at(5*cos(b),5*sin(b),.009)))
 # Mortar, individually dressed courses, and a continuously curved cap.
 for start,end in [(.23,1.9),(2.44,2.934),(3.35,6.052)]:
  count=round((end-start)*4.8/.49)
  for j in range(count):
   a=start+(end-start)*j/count;b=start+(end-start)*(j+1)/count
   segment(layer(f,'basalt'),4.64,4.96,a,b,0,.835,'332d2a',True)
   segment(f,4.58,5.04,a,b-.001,.846,.066,shade(cedar,U(.88,1.08)))
  for j in range(4):
   t=start
   while end-t>.008:
    u=min(end,t+U(.064,.133))
    if end-u<.039:u=end
    volcanic_stone(f,4.571+U(-.014,.012),5.03,t,u,.002+.211*j,.222,shade(lava,U(.79,1.24)))
    t=u
 roof=layer(f,'reed');beams=layer(f,'roof')
 tiers=[(2.62,6.15),(3.55,5.),(6.1,3.15),(8.4,1.9),(10.7,.77)]
 for i,((h,r),(H,R)) in enumerate(zip(tiers,tiers[1:])):
  band(beams,h-.105,r-.06,H-.105,R-.06,'69442d')
  n=round((H-h)/.225)
  for j in range(n):
   t=j/n;u=(j+1)/n
   a=r+(R-r)*t;b=r+(R-r)*u
   lip=.08 if i and not j else .012+.006*sin(j*2.07)
   z=h+(H-h)*t
   band(z=z,r=a+lip,h=h+(H-h)*u,R=b,c=shade('6d5238',1.05+.032*i+U(-.023,.023)),p=roof)
   band(roof,z,a-.066,z,a+lip,'6b5038')
   if not j:
    band(roof,z-.074,a+lip,z,a+lip,'735638')
    for k in range(round(a*57)):
     ang=k*tau/round(a*57);x,y=cos(ang),sin(ang)
     roof.rod(((a+lip)*x,(a+lip)*y,z-U(.051,.109)),((a-.046)*x,(a-.046)*y,z+.069),U(.011,.029),shade('a78356',U(.71,1.11)),n=5)
 band(beams,2.5,6.2,2.62,6.2,tar);band(beams,2.50,6.2,2.52,5.98,oak)
 arc(beams,0,0,2.52,6.16,wood,.047,n=88)
 for i in range(12):
  p=f.sub(0,0,0,(i+.5)*pi/6)
  p.rod((0,4.8,0),(0,4.8,3.41),.148,'805235',.119,18,True)
  b=layer(p,'roof')
  line(b,[(0,r-.094,h-.13) for h,r in tiers],.069,wood)
  b.rod((0,4.81,2.26),(0,5.64,2.86),.073,wood)
  for j in range(6):disk(p,0,4.8,2.38+.037*j,.154,.032,straw)
  if i%2:lamp(b,0,5.09,2.478,3.22,.173,'ff9b44',3.8)
  p=layer(f.sub(0,0,0,i*pi/6),'roof')
  p.rod((-1.246,4.64,2.81),(1.246,4.64,2.81),.112,'e7d5ae',n=14)
  for x in [-1.,1.]:p.rod((x,4.64,3.26),(x,4.64,2.81),.024,straw,.13,10)
  if i not in (0,4,6):
   for j in range([2,4,3,2,3][i%5]):
    x=-.836+j*.435+U(-.087,.07)
    dry_fish(p,x,4.64,U(2.406,2.551),U(.142,.205),choice(['c37941','a4583b','ce8c58','d39953']),j)
 for j in range(8):
  a=j*tau/8;beams.rod((cos(a)*.69,sin(a)*.69,10.56),(cos(a)*.69,sin(a)*.69,11.47),.045,iron)
 band(beams,11.05,1.35,12.15,.016,copper);arc(beams,0,0,11.05,1.35,brass,.042,n=64)
 for i in range(7):globe(layer(f,'smoke'),0,0,12.24+i*.55,.205,'ece1cf',1,1.27,12)
 # Copper canopy with a hot lining and seams radiating into the flue.
 hood=layer(f,'hood')
 band(hood,2.33,1.124,3.03,.34,'c97245',112)
 band(hood,3.03,.34,10.75,.49,iron)
 # Recessed fire-facing skin, soot accumulating towards the throat.
 liner=layer(f,'basalt')
 for z,r,h,R,c in [(2.325,1.104,2.4,1.02,'633928'),(2.4,1.02,2.64,.751,'412926'),(2.64,.751,3.03,.315,'241d1c')]:
  band(liner,z,r,h,R,c)
 arc(hood,0,0,2.331,1.121,'9a472c',.023,n=80)
 for h,count in [(.056,36),(.586,18)]:
  r=1.124-h*1.12
  arc(hood,0,0,2.33+h,r,'a95432',.012,n=80)
  for j in range(count):
   t=tau*j/count
   globe(hood,(r+.009)*cos(t),(r+.009)*sin(t),2.338+h,.019,'e2995b',n=8)

def hearth(g,f,plan):
 for j in range(44):
  a=-pi+.32+j*(tau-.64)/44;b=a+(tau-.64)/44
  segment(layer(f,'basalt'),2.048,2.43,a,b,0,.87,'403831',True)
  for row in range(4):
   # Stagger joints except at the two ends of the service opening.
   offset=.044*(row%2)
   volcanic_stone(f,1.996,2.478,a+(offset if j else 0),b+(offset if j<43 else 0),row*.213,.216,shade(lava,U(.84,1.18)))
  segment(f,2.034,2.45,a,b-.001,.85,.105,shade(cedar,U(.91,1.097)))
 seats=[]
 for j,item in enumerate(plan['items'][2:8]):
  x=item['u']+.22;y=-item['v']-.22
  p=g.sub(x,y,0,U(-.49,.41))
  disk(p,0,0,.565,.167,.565,wood,18,True)
  for i in range(5):disk(p,0,0,.275+.025*i,.179,.022,straw)
  disk(p,0,0,.62,.22,.083,oak,22,True)
  lathe(p,0,0,.61,[(0,.221),(.014,.218),(.019,.193),(.019,0)],shade(tar,U(.92,1.25)),32)
  seats.append((p,x,y))
 for j,(p,x,y) in enumerate(seats):
  a=j*pi/3+.33*j
  wire(p,(.166*cos(a),.166*sin(a),.084),(.165*cos(a+.07),.165*sin(a+.07),U(.21,.33)),.004,'68402a')
  for r in [.089,.147,.168]:arc(p,.006,-.007,.632,r,wood,.004,n=20)
  a=atan2(-x,y+5)
  t=f.sub(0,0,0,a)
  # Let each service draw from its own stream. Preserve the original three
  # jitter draws per stool so the grate, fish and ice boat stay unchanged.
  jitter=(U(-.036,.031),U(-.11,.122))
  state=random.getstate()
  service(t,j,jitter)
  random.setstate(state)
 for i in range(26):
  a=i*tau/26;b=(i+1)*tau/26
  for j in range(4):segment(layer(f,'basalt'),.71,.936,a,b-.01,j*.194,.186,shade(lava,U(.91,1.16)),True)
  segment(f,.709,.95,a,b-.003,.752,.098,shade(red,U(.93,1.1)))
 disk(f,0,0,.681,.85,.67,'3f2218',32,True)
 embers(f)
 # The circular grid and its adjustable suspension.
 arc(layer(f,'metal'),0,0,.964,.807,iron,.023,n=52)
 for i in range(-11,12):
  x=i*.07;y=sqrt(.807**2-x*x)
  wire(layer(f,'metal'),(x,-y,.96),(x,y,.96),.009,iron)
 grill_load(f)
 meta['lights'].append([f.at(0,0,1.51),'ff8b35',4.25])

def family(g,f):
 for j in range(12):
  a=-1.83+j*.08;b=a+.08
  segment(f,3.97,4.557,a,b-.003,.36,.086,cedar,True)
  if j%3==0:segment(f,4.067,4.48,a,a+.036,0,.369,wood,True)
 padded_bench(layer(f,"cloth"))
 p=g.sub(-3.52,-4.17)
 disk(p,0,0,.633,.103,.618,wood,18,True)
 disk(p,0,0,.66,.42,.064,cedar,32,True)
 skeleton(p.sub(-.045,.065,0,-.384))
 for j in range(5):scallop(p,-.154+j*.077,-.159+.009*j,.662,U(.039,.058),choice([ivory,coral,'e2b8ab']),U(-.31,.48))
 for h in [.606,.647]:arc(p,0,0,h,.419,'925232',.006,n=42)
 for k in range(4):
  q=p.sub(0,0,0,k*pi/2)
  wire(q,(.03,0,.353),(.249,0,.597),.023,wood)
 bottle(p,.217,.069,.66,.041,.179,teal)
 for j in range(23):
  x=U(-3.36,-3.01);y=U(-3.75,-3.49)
  disk(layer(g,'pearl'),x,y,.014,.012,.004,choice([pearl,'88bcb5','d6ada1']),8)
 for j in range(14):
  x=.82+.092*sin(j*4.13);y=-1.54+.149*cos(j*2.64)
  disk(layer(g,'pearl'),x,y,.014,.009, .004,pearl,8)
 for j in [-1,1]:
  p=g.sub(1.944+.098*j,-1.48+.071*j,0,.31*j)
  globe(p,0,0,.037,.071,wood,1.96,.29,14)
  line(p,[(-.064,0,.054),(0,-.07,.109),(.067,.018,.053)],.014,teal)
 # Dish return, cloth and fuel
 # Clip the inner corner so there is room to round the counter with a full basin.
 prism(g,[(-2.648,-8.655),(-1.812,-8.655),(-1.812,-8.134),(-1.999,-7.945),(-2.648,-7.945)],.005,.566,wood,True)
 for h in [.083,.478]:wire(g,(-1.997,-7.927,h),(-1.795,-8.137,h),.033,wood)
 for j in range(6):g.b(-2.595+.108*j,-7.938,.298,.105,.027,.542,shade(cedar,U(.79,.99)))
 for h in [.083,.478]:
  g.b(-2.32,-7.916,h,.662,.036,.064,wood)
  for x in [-2.574,-2.04]:wire(g,(x,-7.917,h),(x,-7.888,h),.01,brass)
 for j in [-1,1]:
  x=-2.23+j*.202
  lathe(g,x,-8.28,.57,[(0,.139),(.227,.201),(.24,.19),(.049,.141)],teal,24)
  disk(g,x,-8.28,.735,.181,.009,'729f9a')
  for z in [.639,.802]:arc(g,x,-8.28,z,.176 if z<.7 else .197,'d1b585',.008)
  arc(g,x,-8.28,.787,.174,wood,.009,True,22,0,pi)
  for k in range(11):
   a=k*2.4
   arc(g,x+.144*sin(a),-8.28+.139*cos(a),.738,U(.004,.013),pearl,.0019,n=8)
  if j<0:
   for i in range(3):lathe(layer(g,"ceramic"),x,-8.28,.662+i*.042,[(0,.047),(.09,.118),(.088,.108),(.013,0)],ivory)
 rows=[]
 for y,z in [(-8.117,.577),(-7.964,.581),(-7.905,.568),(-7.883,.52),(-7.869,.416),(-7.872,.256)]:
  rows.append([(-2.34+j*.014,y+.009*sin(1.28*j)*(.6-z)*3,z+.013*sin(j*.37)*(1.8-2*z))for j in range(16)])
 skin(layer(g,"cloth"),rows,lambda i,j:shade('a64e3e' if j in [2,4,13] else 'ebddc8',.923+.08*sin(j*1.28)),False)
 for j in [-1,1]:
  p=g.sub(2.05+.205*j,-8.43)
  disk(p,0,0,.479,.141,.456,tar,16,True)
  rows=[]
  for z,r in [(.01,.152),(.055,.187),(.29,.196),(.473,.18),(.56,.125 if j<0 else .147),(.633,.058 if j<0 else .168),(.677,.093 if j<0 else .162)]:
   rows.append([((r+.009*sin(4*k+z*9))*cos(tau*k/26),r*sin(tau*k/26),z+.046*z*cos(2*k)) for k in range(26)])
  skin(layer(p,"cloth"),rows,lambda i,k:shade('bb905e' if j>0 else 'c6a77a',.94+.06*sin(k*1.6)))
  if j>0:
   disk(p,0,0,.636,.151,.152,tar)
   for k in range(18):globe(p,U(-.097,.097),U(-.1,.1),U(.644,.689),.054,choice([lava,'33292b','272326']),1,.75,7)
  else:
   for z in [.604,.621,.637]:arc(p,0,0,z,.087,red,.009)
   disk(p,0,0,.642,.062,.039,tar)
 for i in range(3):
  lathe(g,1.84+.067*i,-8.127,.019+.052*i,[(0,.05),(.055,.112),(.086,.12),(.083,.111),(.014,.052)],'754634',16)
 fan=g.sub(2.221,-8.132,.041,-.193)
 wire(fan,(0,0,0),(0,-.076,.456),.019,wood)
 for k in range(21):
  a=(k-10)*.081
  if k!=14:
   wire(fan,(0,-.05,.336),(.25*sin(a),-.111,.446+.219*cos(a)),.014,shade(straw,.83+.083*(k%2)))
 for k in range(6):
  r=.152+.019*k
  ridge(fan,[(r*sin(i*.078),-.108,.415+r*.92*cos(i*.078))for i in range(-9,10)],.004,wood)
 stool(g.sub(.97,-6.36),.198,.45,wood)
 lathe(g,.966,-6.36,.452,[(0,.066),(.043,.109),(.084,.112),(.081,.099),(.032,.071)],'cf9471',20)
 for k in range(8):arc(g,.966,-6.36,.499+k*.005,.112-k*.004,pearl,.004,n=16)
 globe(g,.966,-6.36,.52,.091,pearl,1,.261)
 curve(g,(.881,-6.36,.497),(.794,-6.36,.507),(.768,-6.31,.523),.037,ivory,7,.012)

def galley(g):
 for j in range(3):
  x=j-1
  g.b(x,-8.8,.426,.997,.584,.84,shade(wood,1-.06*j),True)
  for s in [-1,1]:
   roundbox(g,x+s*.242,-8.5,.449,.461,.032,.703,cedar,.009)
   roundbox(g,x+s*.242,-8.482,.449,.391,.016,.61,'a9754b',.007)
   for k in [-1,1]:plate(g,x+s*.435,-8.46,.451+k*.238,.013,tar)
   globe(g,x+s*.063,-8.437,.633,.027,brass,n=10)
 ceramic=layer(g,"ceramic")
 for i in range(15):
  for j in range(3):
   if 1<=i<=4 and j<=1:continue
   ceramic.b(-1.4+i*.2,-8.6-j*.2,.868,.197,.197,.078,shade('fff2da',U(.92,1.02)))
 ceramic.b(-.9,-8.706,.853,.79,.392,.017,teal)
 for s in [-1,1]:
  ceramic.b(-.9+.39*s,-8.706,.881,.024,.395,.06,ivory)
  ceramic.b(-.9,-8.706+.19*s,.881,.79,.022,.06,ivory)
 line(layer(g,"metal"),[(-.93,-8.99,.9),(-.93,-8.99,1.206),(-.93,-8.949,1.266),(-.93,-8.731,1.266),(-.93,-8.704,1.192)],.023,brass,12)
 for x in [.21,1.27]:disk(g,x,-9.,1.59,.031,.719,tar)
 g.b(.74,-9,1.55,1.21,.077,.066,tar)
 knife_rack(g)
 roundbox(g,.726,-8.753,.934,.913,.402,.052,cedar,.058,.008,rot=.06)
 for k in range(3):citrus(g,1.265+.066*k,-8.734+.033*k,.912,.061,k==0)
 pottery(layer(g,"ceramic"),-1.326,-8.973,.907,.094,.119,'8aa98e')
 for j in range(18):
  x=U(.37,1.016);wire(g,(x,-8.86,.961),(x+.074,-8.71,.961),.002,wood)
 catch(g.sub(.702,-8.71,1.001,.09),.528,2,29)
 bottle(g,-.27,-8.82,.91,.063,.25,teal)

def street(g):
 p=layer(g,'roof')
 for s in [-1,1]:
  wire(p,(s*.875,.69,3.),(s*.875,.51,3.47),.026,wood)
  wire(p,(s*.875,.51,3.37),(s*.875,1.29,3.37),.025,iron)
  wire(p,(s*.875,1.29,3.37),(s*.875,1.29,2.95),.016,brass)
 globe(p,-.323,1.297,3.01,1.116,'503429',.073,.444,36)
 for s in [-1,1]:
  p.tri((.406,1.302,3.01),(1.436,1.30,3.01+s*.477),(1.217,1.304,3.01),'703e2b')
 plate(p,-1.147,1.364,3.086,.065,brass)
 arc(p,-.51,1.364,3.01,.44,brass,.017,True,18,2.43,3.91)
 for j in [-1,0,1]:
  x=-.206+j*.335;h=.43-.111*abs(j)
  m=layer(g,'lit');globe(m,x,1.39,2.919,.122,'ff8124',.17,1.18)
  m.tri((x-.121,1.395,2.94),(x+.043,1.395,2.913+h),(x+.119,1.395,2.94),'ffaa41')
  globe(m,x,1.416,2.904,.066,ivory,.22,1.43)
 p=g.sub(-3,.2)
 iceboat(p)
 market_fish(p)
 p=g.sub(1.95,.15)
 for s in (-1,1):
  p.b(.376*s,0,.51,.061,.072,1.38,oak,True)
  p.rod((.376*s,0,.89),(.376*s,-.181,-.092),.034,wood,n=10)
 roundbox(p,0,0,.654,.90,.092,1.092,wood,.032,.009,True)
 for k in [-1,1]:
  for h in [.171,1.146]:plate(p,.392*k,.067,h,.013,brass)
  wire(p,(.378*k,-.21,.25),(.389*k,0,.25),.007,brass)
 p.b(0,.049,.654,.83,.017,1.017,'294343')
 for j,v in enumerate([12,9,7]):
  z=.957-j*.307
  fish(p,-.221,.092,z,.137,[ivory,coral,'99c9cc'][j])
  coin(p,.075,.078,z,.055);numeral(p,.256,.078,z,v,.149,ivory)

def grill(g,plan):
 f=g.sub(0,-5)
 structure(g,f);hearth(g,f,plan);family(g,f);galley(g);street(g)
