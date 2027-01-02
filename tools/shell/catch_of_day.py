"""Fish profiles from snout to tail root. Each species has its own profile, fins and markings."""
from craft import *
profiles=[
 # snapper, mackerel, bream, reef fish
 ([.012,.085,.129,.149,.15,.144,.126,.094,.062,.031,.025],'c65035','ffd296','ae3b21'),
 ([.008,.054,.079,.094,.099,.096,.087,.069,.046,.023,.016],'285971','c6e1df','285166'),
 ([.016,.103,.164,.191,.202,.185,.16,.125,.082,.042,.028],'568c88','ffe8ac','305d5c'),
 ([.016,.083,.122,.134,.148,.152,.144,.12,.093,.047,.033],'944347','ffb477','803034')]
def catch(p,L,kind,seed,cooked=False):
 rnd=random.Random(seed+1549)
 prof,back,belly,fin=profiles[kind]
 if cooked:
  back=choice(['97451f','8b371e','6c341e','bb5625'])
  belly=['ffbb66','eab370','ffcc80','d68848'][kind];fin='713018'
 bend=rnd.uniform(-.096,.096);girth=rnd.uniform(.89,1.09);fork=[.12,.149,.10,.094][kind]
 def width(t):
  f=max(0,min(t*10,9.999))
  j=int(f)
  return girth*(prof[j]+(prof[j+1]-prof[j])*(f-j))
 def at(t,v,z):
  return (L*(t*.807-.353),L*(bend*(t-.24)*(t-.08)*1.74+v),z*L)
 def surface(t,u,lift=.0):
  w=width(t)
  return at(t,u*w,.46*w*sqrt(max(0,1-u*u))+lift)
 skin(p,[[at(t,width(t)*cos(k*pi/10),width(t)*.46*sin(k*pi/10))for k in range(20)]for t in [j/20 for j in range(21)]],
      lambda j,k:mix(belly,back,.5+.52*cos((k-.5)*pi/10)+.052*cos(j*.61)),caps=True)
 # Membranous tail, dorsal and pectoral fins
 for s in [-1,1]:
  def tip(k):
   u=k/6
   return at(1.132+(.092 if kind!=3 else .046)*u+.044*sin(pi*u),s*fork*u,.024*sin(u*3))
  for k in range(6):
   p.tri(at(.934,s*.016,0),tip(k),tip(k+1),shade(fin,.9+.23*(k%2)))
  curve(p,at(.927,.018*s,.0),at(1.06,s*.041,.008),tip(6),L*.007,fin,5,L*.002)
 for k in range(9):
  t=.224+.05*k
  p.tri(surface(t,.842),at(t+.088,width(t)+.05-.003*k,.001),surface(t+.121,.895),shade(fin,.95+k*.037))
 p.tri(surface(.32,-.06,.006),surface(.544,-.7,.007),surface(.399,-.52,.005),fin)
 ridge(p,[surface(.295+.047*cos(a),sin(a),.004)for a in [-1.2,-.74,-.4,0,.46,.83,1.13]],L*.006,shade(fin,.83))
 x,y,z=surface(.154,.18,.008)
 globe(p,x,y,z,L*.032,'ffe9a8',1,.45,12)
 globe(p,x,y,z+.011*L,L*.023,'352832',1,.51,10)
 globe(p,x-L*.006,y+.006*L,z+.022*L,L*.006,pearl,n=6)
 ridge(p,[surface(.012+t*.085,-.11-t*.56,.005)for t in [0,.43,.74,1]],.0045*L,tar)
 if cooked:
  for j in range(rnd.randrange(2,5)):
   t=.36+j*.095+rnd.uniform(-.02,.01)
   ridge(p,[surface(t+.077*u,u,.005)for u in [-.64,-.34,0,.36,.66]],L*.011,'572720')
   ridge(p,[surface(t+.019+.077*u,u,.008)for u in [-.49,-.23,0,.33,.51]],L*.005,'ffe09b')
  for k in range(21):
   t=rnd.uniform(.28,.868);v=rnd.uniform(-.8,.79)
   globe(p,*surface(t,v,.006),L*rnd.uniform(.003,.012),choice(['582015','74371a','cc7134']),1.22,.42,6)
 elif kind==1:
  for j in range(9):
   t=.321+j*.061
   ridge(p,[surface(t+.023*sin(a*7),a,.005)for a in [.23,.43,.59,.78,.91]],L*.006,'244554')
 else:
  for j in range(3):
   for i in range(7-j):
    globe(p,*surface(.348+.071*i+.021*j,.618-.293*j,.005),.0085*L,'ffdf96' if kind!=2 else '2c6666',.91,.41,6)
  if kind==2:ridge(p,[surface(.295+j*.047,-.24,.006) for j in range(14)],.007*L,'ebcf72')
def skeleton(p):
 # A partial spine left on a stoneware dish. Vertebrae twist away from the cheek.
 lathe(p,0,0,.661,[(0,.081),(.009,.12),(.033,.166),(.039,.168),(.037,.152),(.014,.117),(.014,0)],teal,40)
 arc(p,0,0,.698,.163,'ecb56e',.004,n=40)
 def spine(t):
  return (-.092+.18*t,.016*sin(t*4.8)-.005,.681+.007*sin(pi*t))
 for k in range(14):
  t=k/14;x,y,z=spine(t)
  p.rod((x,y,z),spine(t+.073),.0047-.0017*t,'f0d2a1',.0036-.0012*t,7)
  globe(p,x,y,z,.0056-.002*t,'fff3c7',.91,.94,8)
  for s in [-1,1]:
   if (k+s)%9==0 or k>=12:continue
   l=(.016+.032*sin(.64+k*.218))*(1-.039*k)*U(.86,1.1)
   curve(p,(x,y,z),(x+.001,y+.66*l*s,z+.013),(x+l*.71,y+l*s,z-.003),.00275,'ffe7ad',5,.0009)
 for s in [-1,1]:
  globe(p,-.094,.011*s,.686,.023,'c79557',.54,.44,12)
  curve(p,(-.118,0,.68),(-.103,.024*s,.706),(-.08,.021*s,.685),.003,'ffdb99')
  for k in range(5):
   wire(p,spine(1),(.109+.004*k,-.019+s*.006*k,.681+.002*k),.0027,'c47f45')
 globe(p,-.101,.009,.696,.007,tar,n=9)
 citrus(p,.042,-.082,.678,.032,True)
 for k in range(6):leaf(p,.079,.042,.678,k*1.77,.029,.008,'74a750')
 for k in range(13):
  a=U(0,tau);r=U(.057,.118)
  globe(p,r*cos(a),r*sin(a),.677,.004,'bf713a',1.36,.64,6)
def service(t,j,jitter):
 p=layer(t,'ceramic').sub(jitter[0],2.238,0,jitter[1])
 if j!=5:
  ceramic=['8cb7ae','ccd7cf','f4cf96','dd8849','657d82'][j]
  lathe(p,0,0,.956,[(0,.05),(.016,.119),(.05,.157),(.058,.157),(.051,.142),(.022,.113),(.021,0)],ceramic,30)
  arc(p,0,0,1.011,.149,ivory,.004)
  if j==1:
   for i,(x,y) in enumerate([(-.042,-.04),(.046,-.038),(.039,.045),(-.043,.039),(.001,.004)]):
    citrus(p,x,y,.978+.012*(i==4),.043,i==2)
   leaf(p,-.057,.007,1.,2.65,.066,.014,'609053')
  if j==2:
   # Half of a grilled fish, flesh picked clean from the tail end.
   for k in range(8):
    x=.014+.011*k
    wire(p,(x,0,.989),(x+.011,0,.988),.0037,ivory)
    for sign in (-1,1):
     wire(p,(x,0,.989),(x+.018,(.037-.003*k)*sign,.983),.0023,ivory)
   for sign in (-1,1):
    p.tri((.09,0,.987),(.127,.033*sign,.993),(.116,0,.988),'c97133')
   globe(p,-.046,0,.996,.071,'ba5827',.72,.32,16)
   globe(p,-.082,.01,1.015,.008,tar,n=8)
   for k in range(3):
    x=-.043+.02*k
    wire(p,(x-.017,-.03,1.011),(x,.027,1.012),.003,'5b2e21')
   for k in range(6):
    globe(p,.011+.012*cos(k),.032*sin(k),1.001,.009,'ffcd8d',.88,1.33,8)
   citrus(p,-.021,-.077,.984,.035)
  if j in [0,4]:
   catch(p.sub(-.024,.017,.998,U(-.43,.47)),.208,j%3,j,True)
   citrus(p,.001,-.068,.983,.034,j==0)
   for k in range(4):leaf(p,.073,.04,.981,k*1.52,.04,.012,'528648')
  if j==3:
   for k in range(5):globe(p,.05*sin(k*2),.05*cos(k*2),.994,.018,'c96730',.91,1.12,9)
 if j!=1:
  q=t.sub(.219,2.223,.969,[.23,.17,-.12,.04,.11,1.12][j])
  for s in [-1,1]:q.rod((s*.009,-.132,0),(s*.016,.127,0),.0045,tar,.008,9)
  roundbox(q,0,.073,-.007,.065,.022,.015,ivory,.006)
 if j not in [3,5]:
  u=-.248;v=2.209+U(-.052,.089)
  lathe(layer(t,"ceramic"),u,v,.957,[(0,.042),(.103,.056),(.119,.051),(.119,.043),(.033,.036)],choice([teal,'b56447',ivory]),20)
  disk(layer(t,'ceramic'),u,v,1.039,.045,.01,'7e4127')
 elif j==5:
  pottery(layer(t,'ceramic'),-.199,2.199,.956,.082,.111,'b95736')
  # A napkin left hanging over the counter beside the crossed sticks.
  cloth=layer(t,'cloth')
  rows=[[(i*.022-.091,y+.005*cos(i),h+.007*sin(i)) for i in range(9)]
        for y,h in [(2.184,.961),(2.388,.964),(2.451,.959),(2.468,.934),(2.473,.847),(2.48,.829),(2.48,.808)]]
  skin(cloth,rows,lambda i,j:teal if j==2 or i==4 else 'efddb9',False)
def grill_load(f):
 # Several irregular groups with empty grate for the next batch.
 for i,(x,y,a,l,s) in enumerate([(-.469,.217,-1.01,.401,1),(-.274,.316,-1.19,.455,0),(-.047,.405,-1.31,.376,2),(.31,.282,-2.41,.471,1),(.48,.093,-2.96,.402,3),(.317,-.255,2.57,.428,0),(-.201,-.351,.99,.492,1),(-.398,-.157,.32,.428,2)]):
  p=f.sub(x,y,0,a)
  wire(p,(-.412*l,0,.987),(.68*l+.053,0,.987),.007,'9a512c')
  catch(p.sub(0,0,.972+.062*l),l,s,i+100,True)
 for x,y,r in [(.019,-.537,.047),(.081,-.429,.061),(.457,.302,.045)]:citrus(f,x,y,.973,r)
 for i in range(3):
  p=f.sub(0,0,0,i*tau/3+.16)
  wire(p,(0,.813,1.505),(0,.825,2.61),.009,iron)
  for l in range(9):
   q=p.sub(0,.813,.999+.064*l,pi*.5*(l%2))
   line(q,[(.021*cos(k*pi/8),0,.04*sin(k*pi/8))for k in range(17)],.0058,iron,7)
def market_fish(p):
 for j,(x,y,a,l,s) in enumerate([(-.655,-.02,1.24,.409,1),(-.46,.022,1.46,.53,0),(-.233,.044,1.24,.493,2),(.022,.029,-1.46,.548,1),(.222,-.034,1.18,.518,3),(.478,.013,-1.62,.412,2),(.696,-.014,1.47,.329,0)]):
  catch(p.sub(x,y,.946+U(-.011,.009),a),l,s,47+j)
 for x,y in [(-.26,-.24),(.344,.208),(.59,-.19)]:
  for i in range(6):leaf(p,x,y,.925,i*1.141,.107,.019,choice(['7e9a42','577544']),.032)
  citrus(p,x,y,.942,.055,True)


def embers(f):
 # Separate low bed of ash, incandescent gaps and flame volumes.
 hot=layer(f,'ember')
 disk(hot,0,0,.69,.695,.036,'8b321f',42)
 for i in range(144):
  a=i*2.3999632;r=.651*sqrt(i/144)
  x,y=r*cos(a),r*sin(a)
  z=U(.693,.728)
  globe(f,x,y,z,U(.052,.104),choice(['332222','533227','683128','44302c','2f2529']),U(.52,1.15),.58,7)
  if i%3:
   globe(hot,x,y,z+.039,U(.012,.043),choice(['eb5815','fd9e2c','cc3416']),.77,.37,6)
 flame=layer(f,'fire')
 for i in range(17):
  a=i*2.4;d=sqrt(i/17)*.582
  x,y=cos(a)*d,sin(a)*d
  h=U(.167,.234) if i%4 else U(.347,.497)
  r=U(.028,.064)
  skin(flame,[[(x+cos(t*tau/9)*r*w,y+sin(t*tau/9)*r*w,.716+u*h) for t in range(9)] for u,w in [(0,.45),(.13,.98),(.29,1.),(.46,.805),(.63,.54),(.77,.311),(.87,.216),(.97,.098),(1,.012)]],(i*10,round(255*h),0))


def iceboat(p):
 for s in [-1,1]:
  roundbox(p,.61*s,0,.213,.115,.52,.672,tar,.024,.01,True)
  roundbox(p,.61*s,0,.475,.158,.702,.093,wood,.026)
  for k in [-1,1]:
   wire(p,(.61*s,.314*k,.548),(.61*s,.169*k,.186),.032,oak)
   plate(p,.61*s,.361*k,.48,.025,brass)
 def hull(t,u):
  a=t*tau/56
  return (.942*cos(a)*(.693+.307*u),.389*sin(a)*(.53+.47*u)*(.894+.106*abs(sin(a))),.457+.41*u+.079*abs(cos(a))**5)
 for i in range(6):
  c=['b34226','c9542d','dc6840','ec7844','f8da9c','d65431'][i]
  ring=[hull(j,i/6) for j in range(57)]
  rim=[hull(j,(i+1)/6) for j in range(57)]
  skin(layer(p,'paint'),[ring,rim],c,False)
  ridge(p,rim,.007,shade(c,.82))
  if i in [1,3,5]:
   for j in range(2,56,5):globe(p,*hull(j,(i+.48)/6),.008,brass,n=6)
 ridge(p,rim,.021,oak)
 skin(p,[rim,[(x*.883,y*.854,h-.137) for x,y,h in rim]],'9c4e2b',False)
 # A broken, blue-green ice bed with many smaller chips.
 bed=[]
 for ring in range(7):
  r=.001+.163*ring
  bed.append([(.876*r*cos(a*.1122),.343*r*sin(a*.1122),.906-.044*r*r+U(-.011,.009)) for a in range(56)])
 skin(layer(p,"ceramic"),bed,'abcdd0')
 skin(layer(p,"ceramic"),[bed[-1],[(x*.96,y*.93,.791)for x,y,z in bed[-1]]],'84b4bc')
 for j in range(394):
  a=U(0,tau);r=sqrt(U(.001,1))
  x=.838*r*cos(a);y=.299*r*sin(a);h=U(.876,.912)
  q=layer(p,"ceramic").sub(x,y,h,U(0,pi))
  size=U(.013,.049)
  pts=[(size*cos(t*tau/5),size*U(.57,1.11)*sin(t*tau/5),U(-.01,.01)) for t in range(5)]
  spot=choice(['c6e5e2','99c8c8','b5dbdc','e9f9ed','dbefef'])
  for t in range(5):
   q.tri(pts[t-1],pts[t],(.009,.004,size*.72),shade(spot,U(.83,1.12)))
   q.tri(pts[t],pts[t-1],(0,0,-size),shade(spot,.87))
 for s in [-1,1]:
  for k in range(4):
   x=s*(.761+.028*k)
   line(p,[(x,-.188,.814),(x,-.156,.934),(x,-.104,.939)],.009,straw)
 curve(p,(-.838,-.161,.894),(-.79,-.35,.573),(-.555,-.313,.73),.013,straw)
def padded_bench(f):
 for j,(a,b,c) in enumerate([(-1.83,-1.607,'cb9568'),(-1.607,-1.301,'e9d4ae'),(-1.301,-1.11,'b96e4a'),(-1.11,-.87,'edc48f')]):
  def pt(t,r,h):
   q=a+.004+(b-a-.008)*t
   return (r*sin(q),r*cos(q),h+.003*sin(t*36))
  rows=[]
  for k in range(21):
   t=k/20;e=min(1,t*16,(1-t)*16)
   rows.append([pt(t,r,.447+e*h)for r,h in [(4,.012),(4,.041),(4.027,.069),(4.17,.083),(4.33,.086),(4.508,.068),(4.543,.025),(4.525,.001)]])
  skin(f,rows,lambda i,k:shade(c,1-.108*(k==1 or k==7)+.012*sin(i*3)),False)
  ridge(f,[pt(i/16,3.999,.477) for i in range(17)],.009,'9a6446')
  for k in range(17):
   wire(f,pt((k+.11)/17,4.041,.521),pt((k+.58)/17,4.041,.521),.003,ivory)
  if j in [1,3]:
   for s in [.32,.36,.395]:ridge(f,[pt(s,4.011+i*.055,.519+.018*sin(pi*i/9))for i in range(10)],.005,'c18059')
def knife_rack(g):
 for j,l in enumerate([.193,.273,.238,.311,.189]):
  p=g.sub(.305+j*.211,-8.926,1.375)
  c=['67412b','885039','a65732','78462e','355850'][j]
  w=[.035,.052,.066,.036,.024][j]
  p.rod((0,0,-.015),(0,0,.143),.021,c,.025,n=12)
  for h in [.006,.126]:disk(p,0,0,h,.024,.015,brass)
  for h in [.038,.086]:plate(p,0,.022,h,.005,ivory,.012,9)
  edge=[(w*.45,.0),(-w*.46,.0),(-w*.56,-l),(.54*w,-l*.85),(w*1.18,-l*.588),(.97*w,-.019)]
  if j==2:edge=[(.03,0),(-.04,0),(-.04,-l),(.074,-l),(.074,-.02)]
  for k in range(2,len(edge)):layer(p,'metal').tri(*[(x,.01,z) for x,z in [edge[0],edge[k-1],edge[k]]],'99a4aa')
  ridge(p,[(x,.011,z)for x,z in edge[2:]],.003,'dfe6dd')
  arc(p,0,.013,.155,.026,brass,.005,True,14)
def dry_fish(p,x,y,z,w,c,j):
 # Tail-tied and head-tied fish alternate along the beam.
 a=.22*sin(21*j+x*7)
 def po(u,v,h):
  return x+w*(u*cos(a)+v*sin(a)),y+h*w,z+w*(v*cos(a)-u*sin(a))
 rows=[]
 for i,r in enumerate([.03,.26,.34,.37,.31,.24,.091,.055,.28]):
  rows.append([po(r*cos(k*pi/5),.976-i*.24,.133*sin(k*pi/5))for k in range(10)])
 skin(p,rows,lambda i,j:shade(c,.79+.18*sin(j*pi/10)+.062*i),caps=True)
 for s in [-1,1]:globe(p,*po(.018,.718,s*.135),w*.061,tar,n=7)
 for v in [.27,.06,-.16]:wire(p,po(-.21,v,.104),po(.193,v-.117,.122),w*.023,'e6b06b')
 wire(p,(x,y,2.77),po(0,.85,0),.006,straw)
