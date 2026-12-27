"""Courtyard and the grandson's chest in the corner house. Metres, Z up."""
from craft import *
from household import vessel

PAVING=.006
yolk='f3ac35'
scarlet='c13727'
sprout='668535'


def hen(p,body,wing,tail,peck=False):
 # The bird looks along local +X. Feet straddle the animation pivot.
 for side in (-1,1):
  y=side*.047
  x=side*.022
  p.rod((x,y,.009),(-.025,y,.14),.011,yolk,n=6)
  for s in (-1,0,1):
   p.rod((x,y,.012),(x+.052-.013*abs(s),y+.031*s,.005),.008,yolk,.003,5)
  p.rod((x,y,.012),(x-.026,y,.006),.007,yolk,.003,5)
 globe(p,0,0,.191,.171,body,.74,.74,n=14)
 for i in range(-2,3):
  tip=(-.22+.022*abs(i),i*.032,.363-.032*abs(i)+.038*peck)
  root=(-.099,i*.021,.218)
  mid=(-.18,i*.033,.301-.015*abs(i)+.019*peck)
  p.rod(root,mid,.031,tail,.035,n=7)
  p.rod(mid,tip,.035,shade(tail,1.12),.005,n=7)
 for side in (-1,1):
  globe(p,-.03,side*.101,.198,.119,wing,.352,.611,n=12)
  for j in range(3):
   x=-.105+.039*j
   globe(p,x,side*(.133-.006*(2-j)),.196-.013*j,.026,shade(body,1.08),.345,.55,n=8)
 # One hen bends down to the feed. Keep the head round above the neck.
 x,z=(.209,.148) if peck else (.124,.343)
 p.rod((.075,0,.21),(x,0,z),.098,body,.064,12)
 globe(p,x,0,z,.079,body,.91,1.06,n=12)
 for i in range(3):
  globe(p,x-.039+i*.034,0,z+.075,.024,scarlet,.68,1.5-.26*abs(1-i),n=8)
 for side in (-1,1):
  globe(p,x+.034,side*.065,z+.015,.013,'29252a',n=8)
  globe(p,x+.038,side*.075,z+.019,.004,pearl,n=6)
  globe(p,x+.053,side*.012,z-.057,.017,scarlet,.85,1.89,n=8)
 p.rod((x+.059,0,z-.011),(x+.126,0,z-(.051 if peck else .027)),.029,yolk,.003,7)


def flock(g):
 # Two distinct runs on the open tiles, both clear of the outward door swing.
 meta['hens']={}
 for i,(x,y,x1,y1,colors) in enumerate([
    (1.635,-.59,2.26,-.48,('fff5dd','e7bb79','865339')),
    (.74,-1.97,2.05,-1.66,('c37135','9e4a2d','413a36'))]):
  p=layer(g,'hen'+str(i))
  meta['hens'][p.key]=dict(start=g.at(x,y,PAVING),end=g.at(x1,y1,PAVING))
  hen(p.sub(x,y,PAVING,atan2(y1-y,x1-x)),*colors)
 soft=layer(g,'cloth')
 hen(soft.sub(2.93,-1.43,PAVING,2.83),'e39741','a6592e','513c33',True)
 hen(soft.sub(4.006,-1.64,PAVING,1.25),'fff1cf','efe5d3','545361')
 # Shallow, glazed feeding bowl and millet.
 bowl=layer(g,'ceramic').sub(2.55,-1.303,PAVING)
 vessel(bowl,0,0,0,.17,.079,'b65d3a')
 disk(bowl,0,0,.057,.13,.006,'c68835',18)
 for i in range(24):
  r=.024*sqrt(i)
  globe(bowl,r*cos(2.4*i),r*sin(2.4*i),.056,.016,yolk if i%3 else ivory,.7,.68,n=6)
 # Enamel water pail, rolled lip and a swivel handle.
 p=layer(g,'metal').sub(4.268,-1.367,PAVING,-.23)
 lathe(p,0,0,0,[(0,.122),(.244,.153),(.244,.146),(.043,.119)],'518b89',20)
 arc(p,0,0,.244,.151,ivory,.009,n=18)
 disk(layer(p,'mirror'),0,0,.186,.14,.006,'79b5bd',20)
 arc(p,0,0,.207,.158,iron,.007,True,15,0,pi)
 for side in (-1,1):globe(p,.154*side,0,.207,.017,brass,n=8)
 # Narrow split vanes curved away from the shaft.
 for x,y,a,c in [(2.08,-.93,.7,ivory),(2.56,-1.73,2.35,'955437'),
                 (3.19,-1.88,-.7,pearl),(3.04,-1.8,.34,ivory),(1.39,-1.14,1.9,'99633f')]:
  q=soft.sub(x,y,PAVING+.006,a)
  curve(q,(-.028,0,0),(.064,.011,.014),(.144,.034,.005),.003,oak,n=4,end=.001)
  for i in range(7):
   t=i/7
   for side in (-1,1):
    q.tri((.14*t,.032*t,.011*t),(.14*t+.022,.032*t+.005,.011*t),
          (.14*t+.032,.032*t+.023*side*sin((t+.09)*pi),.004),c)


def vine_leaf(g,a,size,c):
 # Five-lobed blade cupped along a raised midrib.
 p=g.sub(0,0,0,a)
 edge=[(.01,0),(-.08,-.36),(.23,-.29),(.34,-.61),(.56,-.37),
       (.62,-.405),(.71,-.212),(1,0),(.72,.2),(.63,.39),(.57,.34),
       (.32,.57),(.23,.27),(-.065,.33)]
 for i,(x,y) in enumerate(edge):
  u,v=edge[i-1]
  p.tri((.37*size,0,.088*size),(size*u,size*v,-size*u*u*.14),
        (size*x,size*y,-size*x*x*.14),shade(c,1.03 if i%2 else .95))


def gourd(p,length,c):
 # Fluted skin, a slight bend, and a dry blossom tip.
 rings=[]
 for t,r in [(0,.013),(.12,.033),(.43,.051),(.78,.064),(.95,.055),(1,.011)]:
  row=[]
  for i in range(16):
   a=tau*i/16
   radius=r*(1+.14*(i%2))
   row.append((.076*t*t+radius*cos(a),radius*sin(a),-t*length))
  rings.append(row)
 skin(p,rings,lambda i,j:shade(c,.89+.19*(j%2)),caps=True)
 globe(p,.076,0,-length,.018,'96653a',n=6)


def trellis(g):
 rng=random.Random(12109)
 p=layer(g,'wood')
 f=layer(g,'cloth')
 # Canopy extends over the seats. Uprights sit beyond the table corners.
 for x in (2.23,4.36):
  for y in (-3.19,-2.057):
   p.rod((x,y,0),(x,y,2.81),.051,wood,.044,9,True)
   p.rod((x,y,2.19),(x+(.373 if x<3 else -.373),y,2.681),.032,oak)
   for i in range(3):arc(p,x,y,2.557+.021*i,.048,straw,.011,n=9)
 for y in (-3.19,-2.057):p.b(3.295,y,2.68,2.37,.097,.099,wood)
 for i in range(11):
  x=2.17+i*.222
  p.rod((x,-3.314,2.76),(x,-1.53,2.76),.036,oak,n=7)
  pts=[]
  for j in range(12):
   y=-3.19+.14*j
   u=x+.073*sin(1.25*j+i)
   z=2.805+.019*sin(2*j+i)
   pts.append((u,y,z))
   for side in (-1,1):
    a=rng.uniform(-.85,.85)+(pi if side<0 else 0)
    vine_leaf(f.sub(u,y,z+rng.uniform(0,.048)),a,rng.uniform(.145,.278),
              rng.choice(['58813e','86a645','608d47','91ae54','487443']))
   if (i*13+j)%11==3:
    for k in range(5):
     a=k*tau/5
     globe(f,u+.037*cos(a),y+.037*sin(a),z+.084,.03,'ffd454',sz=.58,n=6)
    globe(f,u,y,z+.09,.021,'d88720',n=6)
  line(f,pts,.009,sprout,n=5)
 for side,x in enumerate((2.23,4.36)):
  v=[(x+.055*cos(i*.8),-2.057+.055*sin(i*.8),.12*i) for i in range(24)]
  line(f,v,.014,sprout,n=5)
  for i in range(4,24):
   vine_leaf(f.sub(*v[i]),rng.uniform(0,tau),rng.uniform(.148,.256),rng.choice([sprout,'89aa4a']))
 for i,(x,y,z,length) in enumerate([(2.44,-2.57,2.43,.59),(2.72,-1.91,2.19,.64),
        (3.01,-2.29,2.51,.426),(3.33,-1.86,2.38,.518),(3.74,-2.38,2.13,.67),
        (4.03,-2.63,2.37,.478),(4.16,-1.75,2.49,.426)]):
  curve(f,(x-.05,y,2.81),(x+.108,y,2.66),(x,y,z),.013,sprout,end=.008)
  gourd(f.sub(x,y,z),length,['94aa41','72a14b','aac453'][i%3])
  for j in range(3):
   vine_leaf(f.sub(x,y,z+.064*j),j*2.1+i,.174,sprout)
 # Slatted drying tray with red chillies and rings of sliced squash.
 tray=p.sub(3.66,-2.74,.739,.12)
 for i in range(10):tray.b(.067*(i-4.5),0,.015,.061,.411,.03,straw)
 for s in (-1,1):tray.b(0,s*.204,.032,.671,.022,.057,oak)
 food=layer(tray,'cloth')
 for j in range(9):
  x=-.265+.032*j
  curve(food,(x,-.14,.043),(x-.05,.032,.071),(x+.059,.137,.038),
        .018,scarlet if j%3 else coral,n=4,end=.004)
  food.rod((x,-.14,.043),(x+.018,-.17,.043),.008,sprout)
 for i in range(9):
  x=.079+.094*(i%3)
  y=.109*(i//3-1)
  arc(food,x,y,.048,.034,'f2ad44',.014,n=10)
  arc(food,x,y,.047,.048,sprout,.004,n=10)


def keepsakes(g):
 # Small paintings stand behind the old row of stones, facing into the bedroom.
 p=layer(g,'cloth').sub(2.825,-3.767,.55,pi)
 for i,(x,w,h) in enumerate([(.163,.237,.283),(.359,.209,.247),(.556,.241,.316)]):
  q=p.sub(x,.021*i,0,(-.09,.08,-.126)[i])
  q.b(0,0,h/2,w,.009,h,pearl if i!=1 else ivory)
  # A short wooden peg holds each sheet against a thin batten.
  brace=layer(q,'wood')
  brace.b(0,-.017,h/2,.023,.026,h,oak)
  brace.b(0,-.055,.008,.077,.103,.016,wood)
  brace.b(0,.006,h-.013,.021,.019,.047,straw)
  plate(q,.05,.007,h-.059,.031,yolk,.003,12)
  if i==0:
   q.b(0,.007,.062,w-.024,.004,.044,'76b5c6')
   q.tri((-.082,.011,.085),(.074,.011,.085),(0,.012,.041),teal)
   q.tri((-.059,.012,.098),(.013,.012,.21),(.013,.012,.098),coral)
  elif i==1:
   q.b(0,.007,.074,.105,.004,.091,'e4a45b')
   q.tri((-.078,.012,.116),(.073,.012,.116),(-.017,.012,.177),scarlet)
   q.b(.017,.013,.055,.028,.005,.051,teal)
  else:
   for j in range(6):
    a=tau*j/6
    plate(q,.052*cos(a),.011,.158+.052*sin(a),.032,rose,.005,12)
   plate(q,0,.015,.158,.03,yolk,.005,12)
   q.b(0,.008,.051,.011,.004,.072,sprout)
 # Broken cross spar and torn panel. The loose half lies flat on the lid.
 q=p.sub(-.347,.088,.232,.077)
 top=(.031,0,.184)
 foot=(-.041,.031,-.229)
 left=(-.271,0,.011)
 centre=(0,.017,0)
 torn=(.115,.017,-.012)
 q.tri(top,left,centre,coral)
 q.tri(left,foot,centre,'63b2a2')
 q.tri(centre,foot,(.204,.044,-.067),yolk)
 q.tri(top,centre,torn,'5098b3')
 q.tri(top,torn,(.138,.041,.039),teal)
 rods=layer(q,'wood')
 rods.rod(top,foot,.007,oak)
 rods.rod(left,torn,.007,wood)
 rods.rod((.042,.177,-.221),(.211,.094,-.221),.007,wood)
 curve(q,foot,(-.129,.209,-.226),(-.241,.146,-.225),.004,scarlet)
 for x,y in [(-.126,.143),(-.214,.156)]:
  for side in (-1,1):
   q.tri((x,y,-.221),(x-.029,y+.029*side,-.216),(x+.027,y+.036*side,-.218),coral)


def courtyard(g):
 trellis(g)
 flock(g)
 keepsakes(g)
