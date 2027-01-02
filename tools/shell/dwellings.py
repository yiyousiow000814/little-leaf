"""Shell Island homes in the surveyed frames. Local y points out to the street."""
from craft import *
from ownership import Owners
from loofah import courtyard
from household import vessel as bowl
from random import uniform as u
from shapely.geometry import box
B=roundbox
linen='f2dfba'; indigo='496979';sage='76925f';red='bd5236';honey='e3af4c';dark='533630'
blue='62999e'
dyes=[red,teal,honey,blue,sage,rose,'856395']
def vessel(p,*args):
 bowl(layer(p,'ceramic'),*args)
def family_id(p):
 return int(p.key[4:9])
def proxy(g,x,y,w,d,h,z=0):
 g.sub(0,0,key='__hull').b(x,y,z+h/2,w,d,h,tar,True)
 groups.pop('__hull')
def knob(g,x,y,z,r=.027):
 globe(layer(g,'metal'),x,y,z,r,brass,n=10)
def frame(g,plan):
 w=plan['W'];d=plan['D'];corner=plan['id']==12109
 plaster,floor,low,tint,_=[r['颜色'][1:] for r in plan['材料']]
 # Preserve the union footprint. The yard has a separate lower landing.
 a=layer(g,'stucco'); f=layer(g,'rafters')
 poly=box(-w/2,-d,w/2,0)
 if corner:
  poly=poly.difference(box(.2,-3.4,4.5,0))
  g.b(2.35,-1.7,-.48,4.3,3.4,.94,'c4af8f',True)
  for i in range(9):
   for j in range(7):layer(g,'stone').b(.2+4.3*(i+.5)/9,-3.4*(j+.5)/7,-.007,4.3/9-.009,3.4/7-.008,.026,shade('d9c8a6',u(.9,1.03)))
 g.flat(poly,0,tar,True)
 tile=plan['id']==12157
 n=round(d/(.395 if tile else .247))
 for j in range(n):
  y=-j*d/n
  m=w/2 if not corner or y<-3.39 else .2
  if corner and y>=-3.39 and y-d/n < -3.4:
   g.b(2.35,(-3.4+y-d/n)/2,.004,4.3,-3.4-y+d/n,.008,floor)
  count=round(w/.397) if tile else 3
  cut=[-w/2]+[(-w/2+(m+w/2)*i/count if tile else (-w/2+(m+w/2)*(i+u(-.34,.34))/count))for i in range(1,count)]+[m]
  for l,r in zip(cut,cut[1:]):
   layer(g,'tile' if tile else 'boards').b((l+r)/2,y-d/n/2,.007,r-l-.007,d/n-.007,.014,shade(floor,u(.93,1.07)))
  if j%6==1:f.b((m-w/2)/2,y,3.102,m+w/2,.13,.181,wood)
 # Open roof: transverse ties and widely spaced battens.
 for j in range(round(w/.21)):
  x=-w/2+.21*j+.105
  depth=d-(3.4 if corner and x>.2 else 0)
  tint_beam=shade('bb8752',u(.89,1.08))
  if j%6==2:f.b(x,-d+depth/2,3.206,.105,depth,.12,tint_beam)
 def wall(p,l,side,offset=0):
  slots=sorted([(r['从']-offset,r['到']-offset,r['离地'],r['顶']) for r in plan['门窗'] if r['在哪面'].startswith(side)])
  p.b(l/2,0,-.508,l,.25,1,'987257',True)
  p.b(l/2,0,3.09,l,.28,.18,wood)
  def solid(x,r):
   if r-x<.001:return
   p.b((x+r)/2,0,1.6,r-x,.222,3.2,plaster,True)
   p.b((x+r)/2,0,.43,r-x,.236,.86,low)
   p.b((x+r)/2,0,.86,r-x,.258,.046,tint)
   p.b((x+r)/2,0,.074,r-x,.272,.12,wood)
   if plan['id']==12102:
    N=ceil((r-x)/.17)
    for j in range(N):p.b(x+(j+.5)*(r-x)/N,0,.46,(r-x)/N-.004,.249,.751,shade(low,u(.91,1.08)))
  last=0
  for l0,r,z,h in slots:
   solid(last,l0);last=r
   v=r-l0;x=(r+l0)/2
   p.b(x,0,(3.2+h)/2,v,.222,3.2-h,plaster,True)
   for sg in (-1,1):
    t=x+sg*(v/2+.037)
    p.b(t,0,(z+h)/2,.074,.296,h-z+.132,tint)
    for y in (-.157,.157):
     for height in [z+.115,h-.115]:knob(p,t,y,height,.01)
   p.b(x,0,h+.03,v,.304,.066 if not z else .06,tint)
   if z:
    p.b(x,0,z*.5,v,.22,z,plaster,True)
    p.b(x,0,min(z,.85)/2,v,.236,min(z,.85),low)
    p.b(x,0,.074,v,.272,.12,wood)
    p.b(x,0,.86,v,.257,.046,tint)
    p.b(x,0,z-.02,v+.22,.38,.063,tint)
    if side=='左' and plan['id']==12102:
     # Square reveal, round bronze porthole
     for j in range(48):
      def pos(k,R=False):
       t=k*tau/48
       rad=.301/max(abs(cos(t)),abs(sin(t))) if R else .262
       return x+rad*cos(t),.01,1.45+rad*sin(t)
      p.q(pos(j),pos(j,1),pos(j+1,1),pos(j+1),tint)
     arc(p,x,0,1.45,.265,brass,.032,True)
    else:
     p.b(x,0,(z+h)/2,.048,.078,h-z,tint)
     if h-z>.9:p.b(x,0,z+.67*(h-z),v,.074,.044,tint)
    if side=='前' or (side=='左' and h>=1.95):
     outside=1 if side=='前' else -1
     q=p.sub(x,0,0,0 if outside==1 else pi)
     for k in [-1,1]:
      xx=k*(v/2-.118)
      pleat(q,xx,-.181,h+.076,.28,h-z+.027,'f0cd92' if not tile else linen)
      q.b(xx,-.197,z+.332,.256,.068,.035,tint)
      q.rod((k*v*.44,.12,z-.258),(k*v*.44,.32,z-.069),.025,wood)
     q.b(0,-.202,h+.088,v+.16,.038,.034,wood)
     q.b(0,.215,z-.086,v+.19,.296,.081,wood)
     for j in range(2 if tile else 1):pottery(q,(j-.31)*v*.295,.227,z-.041,.091+j*.029,.166,tint if j else red)
    layer(p,'seaGlass').q((l0,0,z),(r,0,z),(r,0,h),(l0,0,h),ivory,True)
   else:
    from room_doors import entrance
    entrance(p.sub(x,0),v,h,tint,side=='朝小院')
    p.b(x,0,.004,v,.31,.021,oak)
  solid(last,l)
 wall(a.sub(-w/2,-.11),w if not corner else 4.7,'前',-w/2)
 wall(a.sub(-w/2,-d+.11),w,'后',-w/2)
 wall(a.sub(-w/2+.11,0,0,-pi/2),d,'左')
 wall(a.sub(w/2-.11,-3.4 if corner else 0,0,-pi/2),d-3.4 if corner else d,'右')
 if corner:
  wall(a.sub(.09,0,0,-pi/2),3.4,'院侧')
  wall(a.sub(.2,-3.51),4.3,'朝小院',.2)
 for row in plan['隔墙']:
  l,v,W,D,H=[row[t] for t in 'uvwdh']
  if corner and l==1.9:l=1.5
  x,y=l+W/2,-v-D/2
  a.b(x,y,H/2,W,D,H,low,True)
  a.b(x,y,2.51,W+.025,D+.025,.055,wood)
  a.b(x,y,.08,W if D==.1 else W+.022,D+.022,.125,tint)
  for sg in [-1,1]:a.b(x+sg*max(0,W-.07)/2,y+sg*max(0,D-.07)/2,1.25,.088 if W<.11 else .067,.088 if D<.11 else .067,2.5,tint)
 for x,y in list(poly.exterior.coords)[:-1]:
  a.b(x,y,1.59,.103,.103,3.18,tint)
 gap=plan['门窗'][0];center=(gap['从']+gap['到'])/2;ww=(gap['到']-gap['从'])/2+.145
 p=g.sub(center,0)
 p.b(0,.33,-.04,ww*2,.72,.096,oak)
 p.b(0,.83,-.091,ww*2+.11,.32,.067,'bb9470')
 for v,h,V,H in [(-.1,.012,.69,.012),(.69,.012,1.39,-.16)]:
  collision.extend([(p.at(-ww,v,h),p.at(ww,v,h),p.at(ww,V,H)),(p.at(-ww,v,h),p.at(ww,V,H),p.at(-ww,V,H))])
def pendant(g,x,y,z=2.47,r=.22,power=1.7,reach=5.5):
 # Fixtures hang from battens, also where cords fall between the tie beams.
 q=layer(g,'shade').sub(x,y,z)
 q.rod((0,0,3.17-z),(0,0,.42*r),.012,tar)
 # A cross piece rests on the two nearest ties.
 spec=plans[family_id(g)]
 d=spec['D']
 n=round(d/(.395 if family_id(g)==12157 else .247))
 k=max(1,1+6*floor((-y*n/d-1)/6))
 stop=min(d,(k+6)*d/n)
 layer(g,'rafters').b(x,-(k*d/n+stop)*.5,3.149,.087,stop-k*d/n,.092,wood)
 disk(q,0,0,3.129-z,.064,.043,wood,12)
 bulb=layer(q,'lit')
 if family_id(g)==12102:
  # Oil lantern with a broad foot, rolled cap and crossed wire guards.
  lathe(bulb,0,0,0,[(t*r,v*r) for t,v in [(-.74,.51),(-.42,.68),(.37,.6),(.72,.48)]],'ffdda0',20)
  for h in [-.82,.72]:disk(q,0,0,(h+.09)*r,.781*r,.18*r,iron)
  q.rod((0,0,.8*r),(0,0,1.13*r),.79*r,teal,.36*r,18)
  disk(q,0,0,1.27*r,.43*r,.17*r,brass,16)
  for i in range(4):
   f=q.sub(0,0,0,i*pi/2)
   line(f,[(.67*r,0,-.82*r),(.85*r,0,.16*r),(.69*r,0,.75*r)],r*.059,brass)
   for a in [-1,1]:
    line(f,[(.72*r,0,-.73*r),(.525*r,.525*a*r,0),(0,.72*a*r,.74*r)],r*.022,iron,4)
 elif family_id(g)==12157:
  # Open rattan bell. Alternating strands wind in opposite directions.
  globe(bulb,0,0,-.12*r,.52*r,'ffdfac',sz=1.18)
  def point(t,a):
   v=(.33+.84*sin(t*1.82))*r
   return v*cos(a),v*sin(a),r*(1.03-1.61*t)
  for i in range(14):
   for sign in [-1,1]:
    line(q,[point(j/6,i*tau/14+sign*j*.121) for j in range(7)],.037*r,oak if sign==1 else straw,4)
  for t in [0,.44,.95,1]:
   arc(q,0,0,point(t,0)[2],point(t,0)[0],wood if t==.95 else straw,.047*r,n=18)
 else:
  # Scalloped linen shade with olive piping.
  globe(bulb,0,0,-.29*r,.43*r,'ffe6b2')
  def ring(k):
   return [(cos(a)*v*r,sin(a)*v*r,r*(.87-1.31*k+.094*k*cos(8*a))) for i in range(49)
           for a in [i*tau/48] for v in [.57+.62*k+.035*cos(8*a)]]
  skin(q,[ring(1),ring(.34),ring(0)],linen,False)
  for t in [0,1]:line(q,ring(t),r*.047,sage,5)
  disk(q,0,0,.922*r,.611*r,.078*r,oak,16)
 meta['lights'].append([g.at(x,y,z-.54*r),'ffe1b7',reach,power*1.23])
def task_light(g,x,y,z,a=0):
 # Swivel fittings point into the room along local +Y.
 q=layer(g,'shade').sub(x,y,z,a)
 c={12102:teal,12157:red,12109:sage}[family_id(g)]
 plate(q,0,.024,0,.074,iron,.041,14)
 line(q,[(0,0,0),(0,.193,.073),(0,.229,-.011)],.016,brass)
 q.rod((0,.229,-.116),(0,.229,-.012),.133,c,.054,18)
 arc(q,0,.229,-.116,.132,ivory,.008,n=18)
 globe(layer(q,'lit'),0,.229,-.125,.06,'ffe4a7',sz=1.13,n=12)
 meta['lights'].append([q.at(0,.29,-.214),'ffdaa0',2.78,.82])
def table(p,w,d,h,c=oak):
 k=family_id(p)
 for i in (-1,1):
  for j in (-1,1):
   x=i*(w/2-.073);y=j*(d/2-.068)
   if k==12109:
    p.b(x,y,h*.47,.065,.071,h*.94,wood if j==1 else oak)
    if j==1:p.b(x,0,h*.32,.048,d-.12,.05,wood)
   elif k==12102:
    p.rod((x*1.04,y*1.04,.014),(x,y,h-.056),.046,wood,.057,8)
    if j==1:
     p.b(x,0,.176,.05,d-.117,.062,wood)
     for a in (-1,1):disk(p,x,a*y,.206,.051,.06,teal,8)
   else:
    leg=layer(p,'paint')
    leg.rod((x*1.06,y*1.06,.014),(x,y,h-.056),.032,c,.051,10)
    if j==1:leg.rod((x,y,.22),(x,-y,.22),.019,c)
 B(p,0,0,h-.099,w-.108,d-.105,.1,wood,.021)
 B(p,0,0,h-.036,w,d,.072,c,.046,.009,True)
 for i in range(1,5):p.b(0,(i/5-.5)*d,h+.0008,w-.05,.004,.002,shade(c,.72))
 if k==12109:
  for i in [-1,1]:
   for j in [-1,1]:disk(layer(p,'metal'),i*(w/2-.074),j*(d/2-.071),h+.002,.009,.004,iron,8)
 proxy(p,0,0,w-.08,d-.08,h-.065)
def chair(p,c,h=.45,back=True):
 k=family_id(p)
 if k==12157:p=layer(p,'paint')
 table(p,.405,.399,h,c)
 if not back:return
 for s in [-1,1]:p.rod((s*.17,.159,h-.06),(s*.17,.226,h+.465),.023,c,n=9)
 if k==12102:
  for x in [-.16,-.08,0,.08,.16]:
   p.rod((x,.162,h),(x,.21,h+.366),.014,wood)
  curve(p,(-.201,.194,h+.392),(0,.269,h+.49),(.201,.194,h+.392),.051,c)
 elif k==12109:
  B(p,0,.204,h+.328,.426,.044,.164,c,.019)
  for s in [-1,1]:plate(layer(p,'metal'),s*.17,.231,h+.327,.011,iron,.053,9)
 elif c==red:
  for i in range(4):p.rod(((i-1.5)*.08,.167,h),((i-1.5)*.083,.22,h+.419),.015,c)
  B(p,0,.22,h+.421,.405,.051,.102,c)
 else:
  for j in range(2 if c==teal else 3):B(p,0,.204+j*.011,h+.199+.112*j,.405,.046,.079,c,.019)
def cup(g,x,y,z,c):
 g=layer(g,"ceramic")
 lathe(g,x,y,z,[(0,.046),(.022,.053),(.114,.06),(.125,.057),(.122,.051),(.04,.046)],c,20)
 disk(g,x,y,z+.091,.051,.012,'723b23')
 arc(g,x+.065,y,z+.067,.035,c,.009,True,12,-1.8,1.8)
def cabinet(p,w,d,h,c):
 if c not in (oak,wood):p=layer(p,"paint")
 B(p,0,0,h/2,w,d,h,c,.026,.01,True)
 for i in [-1,1]:
  x=i*w*.244
  B(p,x,d/2+.009,h/2,w*.46,.041,h-.104,shade(c,.85))
  if family_id(p)==12109:
   for j in range(4):p.b(x+(j-1.5)*w*.106,d/2+.03,h/2,w*.106-.006,.019,h-.171,c)
   for a in [-1,1]:p.b(x,d/2+.048,h/2+a*h*.26,w*.43,.021,.053,wood)
   knob(p,i*.066,d/2+.073,h*.53)
  elif family_id(p)==12102:
   for j in range(3):p.b(x,d/2+.03,h/2+(j-1)*(h-.142)/3,w*.46-.051,.019,(h-.155)/3,c)
   arc(layer(p,'metal'),x,d/2+.059,h*.57,min(.072,w*.089),iron,.012,True,10,pi,tau)
   for a in [-1,1]:plate(layer(p,'metal'),x+a*min(.072,w*.089),d/2+.061,h*.57,.017,iron,.034,10)
  else:
   B(p,x,d/2+.03,h/2,w*.46-.059,.019,h-.187,c)
   globe(layer(p,'ceramic'),i*.066,d/2+.055,h*.58,.029,ivory,n=10)
 B(p,0,0,h-.022,w+.035,d+.041,.063,oak)
def jar(p,x,y,z,r,h,c):
 p=layer(p,"ceramic")
 lathe(p,x,y,z,[(0,.71*r),(.05*h,.94*r),(.19*h,r),(.69*h,r),(.84*h,.81*r),(.86*h,.67*r),(.99*h,.65*r)],c,18)
 disk(p,x,y,z+h,r*.77,h*.107,oak)
 arc(p,x,y,z+h*.49,r,ivory,.007,n=17)
def pillows(p,w,d,c,quilt=False):
 p=layer(p,'cloth')
 B(p,0,0,.39,w,d,.222,linen,.097,.076)
 # Draped side panels, rolled top edge and a different fold on each bunk.
 neat=family_id(p)==12102
 phase=0 if neat else p.x*1.7+p.y+.77*p.h
 def pt(i,j):
  x=i/28-.5
  t=j/24
  crease=sin(x*13+phase+t*3)
  side=max(0,(abs(x)-.428)*14)
  foot=max(0,(t-.917)*12)
  fold=(1-t)**3*(.013 if neat else .048)*crease
  z=.577+.011*cos(t*14+phase+x)+.009*crease+.022*exp(-((t-.064)*23)**2)
  z-=max((.174+.052*cos(phase))*side**2,.156*foot**2)
  if quilt:z-=.007*((i%4==0)+(j%4==0))
  return x*(w+.068)+.008*sin(t*21+phase)*side,d*(-.22+.726*t)+fold,z
 def fabric(j,i):
  if quilt:return [teal,linen,red,honey,sage,rose,indigo][(3*((i-1)//4)+2*(j//4)+j//8)%7]
  if j in (0,19,21):return linen
  return shade(c,.91 if j==1 else 1)
 rows=[[pt(i,j) for i in range(29)] for j in range(25)]
 skin(p,rows,fabric,False)
 for edge in [rows[0],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]]:
  line(p,edge,.011,linen if quilt else shade(c,.81),5)
 for i in range(2 if w>1.3 else 1):
  x=w*(i-.5)*.48 if w>1.3 else 0
  q=p.sub(x,-d*.34,.519,u(-.14,.12))
  width=min(.72,w*.73)
  def pillow(a,b):
   fill=max(0,(1-a*a)*(1-b*b))**.45
   return (width*.5*a*(1-.1*b*b),.212*b*(1-.08*a*a),.133*fill+.008*sin(14*a+b*3))
  top=[[pillow(i/8,j/5) for i in range(-8,9)] for j in range(-5,6)]
  skin(q,top,ivory,False)
  skin(q,[[(a,b,-.77*h) for a,b,h in row] for row in reversed(top)],linen,False)
  for edge in [top[0],top[-1],[r[0] for r in top],[r[-1] for r in top]]:
   line(q,edge,.006,linen,4)
def bed(p,w,d,c,quilt=False):
 B(p,0,0,.182,w,d,.31,wood,solid=True)
 B(p,0,-d*.481,.41,w,.078,.79,wood)
 pillows(p,w,d,c,quilt)
def pleat(p,x,y,z,w,h,c):
 p=layer(p,"cloth")
 def pt(i,t):
  s=i/32
  return x+(s-.5)*w*(1-.2*t),y+.035*cos(s*14*pi)+.027*sin(t*4+s),z-h*t+.013*t*sin(s*14*pi)
 skin(p,[[pt(i,t/5) for i in range(33)] for t in range(6)],lambda k,j:shade(c,.93+.1*cos(j*pi*.44)),False)
def rug(p,x,y,r):
 p=layer(p,"cloth")
 disk(p,x,y,.02,r,.008,'d9b87a',64)
 for k in [.62,.73,.81,.85,.93,.985]:arc(p,x,y,.022,r*k,oak if k>.78 else linen,.008,n=48)
def kitchen(p,w,n,c):
 for i in range(3):cabinet(p.sub((i-1)*w/3,0),w/3-.012,.545,.843,c)
 B(p,0,0,.863,w,.601,.058,'c28e55')
 # Stove, foot rail, sink, taps.
 t=layer(p,"metal").sub(-w*.278,0,.898)
 B(t,0,0,.03,.602,.477,.053,iron)
 r=.203 if n<7 else .244
 lathe(t,0,0,0,[(.06,.102),(.09,r),(.286,r),(.293,r+.012),(.304,r)],iron,28)
 globe(t,0,0,.305,r,'888d84',sz=.28)
 knob(t,0,0,.374,.037)
 for i in [-1,1]:B(t,i*r*1.12,0,.238,.13,.072,.045,tar)
 s=layer(p,"ceramic").sub(w*.31,0,.9)
 B(s,0,0,0,.565,.431,.038,ivory,.076)
 B(s,0,0,.018,.483,.332,.012,'7d9391',.086)
 curve(layer(s,"metal"),(0,-.191,0),(0,-.26,.54),(0,.023,.215),.019,brass)
 p.b(0,.284,.917,w,.038,.05,wood)
 for h in [1.42,1.95]:
  B(p,0,-.157,h,w-.03,.252,.049,oak)
  for x in [-.45*w,.45*w]:p.rod((x,-.269,h-.211),(x,-.04,h),.022,wood)
 if n==2:
  for j in range(12):
   jar(p,(j-5.5)*.189,-.14,1.45,.085,u(.189,.28),choice(['be833d','74834f','d89565','955138']))
  B(p,.05,.05,.929,.462,.27,.055,linen)
  for j in range(7):globe(p,(j%4-1.5)*.1,.005+(j//4)*.097,.985,.041,choice([pearl,'ebce9a']),sz=1.23,n=12)
 elif n==7:
  B(p,-1.19,.464,.089,.684,.301,.152,oak)
  for j in range(7):cup(p,(j-3)*.19,-.15,1.45,dyes[j])
  for j in range(6):disk(p,.85+.05*cos(j),-.16,1.476+.022*j,.075,.021,'d9a453')
 else:
  cup(p,.242,.108,.903,teal)
  vessel(p,-.011,-.041,.902,.115,.08,ivory)
 for i in range(5 if n>1 else 1):
  for j in range(2+i%3):vessel(p,(i-(2 if n>1 else 0))*.281,-.149,1.985+.033*j,.119,.084,ivory)
 kitchen_tools(p,w,n)
 # Mount at the edge of the pot shelf, clear of the hanging spatulas.
 task_light(p,-w*.169,-.046,1.942)
def basket(q,r,h):
 lathe(q,0,0,0,[(0,r*.73),(.71*h,r),(h,.98*r),(h,.902*r),(.21*h,.72*r)],oak,20)
 for j in range(6):arc(q,0,0,(j+1)*h/6,min(.996,.74+.06*(j+1))*r,straw,.009,n=18)
 for i in [-1,1]:arc(q,0,i*r*.86,h-.008,r*.35,wood,.013,True,10,0,pi)
def kitchen_tools(p,w,n):
 # A short rail below the upper shelf. Leave the cookware and tap clear.
 q=layer(p,'metal')
 q.rod((-.45*w,.042,1.908),(-.21*w,.042,1.908),.014,iron)
 for end in (-.45,-.21):q.rod((end*w,.042,1.908),(end*w,-.103,1.948),.012,iron)
 for j in range(3):
  x=-w*.42+j*.159
  q.rod((x,.044,1.91),(x,.044,1.645),.017,wood if j!=2 else iron)
  arc(q,x,.042,1.902,.029,brass,.009,True,8)
  if j==0:
   q.b(x,.044,1.609,.088,.011,.104,iron)
   for k in range(3):q.b(x+(k-1)*.021,.051,1.611,.009,.006,.064,'998778')
  else:globe(q,x,.047,1.612,.059,iron if j==1 else oak,.31,1.23,n=12)
 # Oil flask and salt crock on the high shelf beside the stacked bowls.
 x=w*.365
 jar(p,x,-.15,1.979,.074,.149,'aec8be')
 lathe(layer(p,'ceramic'),x+.167,-.15,1.979,[(0,.062),(.161,.064),(.21,.028),(.26,.027)],'9b8d36',14)
 disk(p,x+.167,-.15,2.255,.027,.03,wood,12)
 for j in range(3):vessel(p,-.34*w,-.126,(1.448 if n==7 else 1.981)+.041*j,.113,.079,blue if j==1 else ivory)
 # Cutting board on edge with a small handle.
 b=p.sub(.37*w,.209,1.721)
 B(b,0,-.197,0,.239,.032,.314,oak)
 b.b(0,-.197,.193,.052,.031,.109,oak)
 plate(b,0,-.173,.213,.012,tar,.112,10)
 q=p.sub(-w*.44,.114,.895)
 basket(q,.134,.137)
 for j in range(7):
  a=j*2.4
  globe(layer(q,'paint'),.074*cos(a),.074*sin(a),.143,.041,[red,honey,sage][j%3],sz=1.44,n=10)
  leaf(q,.062*cos(a),.062*sin(a),.166,a,.126,.039,sage,.063)
 x=w*.176
 p.rod((x-.133,.326,.781),(x+.133,.326,.781),.016,wood)
 for sg in (-1,1):p.rod((x+sg*.124,.263,.781),(x+sg*.124,.327,.781),.016,wood)
 pleat(p,x,.351,.794,.24,.379,{1:blue,2:linen,7:red}[n])
def wash(g,n,shower,toilet,sink):
 p=g.sub(*shower)
 for j in range(7):B(p,0,(j-3)*.116,.052,.828,.108,.073,shade(oak,u(.8,1.12)))
 p.rod((0,-.327,.5),(0,-.327,2),.023,brass)
 curve(p,(0,-.327,1.89),(0,-.313,2.263),(0,.033,2.033),.019,brass)
 p.rod((0,.032,2.04),(0,.032,1.96),.037,iron,.111,16)
 for i in [-1,1]:knob(p,.13*i,-.34,1.16)
 if n==2:chair(p,oak,.36,False)
 t=layer(g,"ceramic").sub(*toilet)
 B(t,0,-.219,.562,.387,.154,.452,ivory)
 lathe(t,0,.035,0,[(0,.149),(.22,.13),(.355,.21),(.41,.204)],ivory,22)
 B(t,0,.069,.437,.414,.467,.055,'e5d6b8',.198)
 proxy(t,0,0,.392,.56,.715)
 if n==7:B(t,0,.467,.103,.339,.267,.18,oak)
 if n==2:t.rod((.29,-.28,.747),(.29,.252,.747),.026,brass)
 p=g.sub(*sink)
 l=1.29 if n==7 else .49
 cabinet(p,l,.401,.79,sage if n==2 else blue)
 for j in ([-.31,.31] if n==7 else [0]):
  vessel(p,j,.028,.815,.199,.094,pearl)
  curve(p,(j,-.15,.81),(j,-.14,1.2),(j,0,.956),.013,brass)
  B(p,j,-.177,1.422,.396,.037,.551,wood)
  B(layer(p,"mirror"),j,-.15,1.422,.353,.021,.503,'a1bdbb')
  if n==1:
   q=layer(p,'cloth').sub(.224,-.12,1.535)
   q.b(0,0,0,.174,.012,.183,pearl)
   numeral(q,0,.01,.04,'05:30',.037,indigo)
   numeral(q,0,.01,-.039,'17:45',.037,red)
   knob(q,.006,.013,.083,.011)
   # Open folding razor in its wall bracket.
   m=layer(p,'metal')
   m.rod((-.222,-.125,1.173),(-.24,-.126,1.392),.017,tar,.024)
   m.rod((-.222,-.125,1.173),(-.169,-.125,1.294),.013,'b2c5bf',.022)
   plate(m,-.222,-.102,1.173,.013,brass,.04,12)
   p.b(-.218,-.142,1.152,.116,.092,.035,wood)
 for j in range(2 if n>1 else 1):
  x=.172 if not j else -.17
  disk(p,x,-.114,.931,.046,.126,teal if j else red)
  for i in range(j,n,2 if n==7 else 1):
   if j and n==2:break
   t=.032*(i-n/2)
   p.rod((x,-.12,.911),(x+t,-.12,1.062),.007,dyes[i])
   p.b(x+t,-.11,1.053,.011,.023,.029,ivory)
 q=g.sub(*shower)
 q.rod((-.37,-.369,1.643),(.37,-.369,1.643),.016,wood)
 for i in range(n):pleat(q,(i-(n-1)/2)*.102,-.303,1.64,.09 if n==7 else .183,.43+u(-.05,.039),dyes[i])
def shoes(g,n,boots=False):
 for i in range(n):
  for j in [-1,1]:
   x=(i-(n-1)/2)*.301+j*.064
   y=u(-.105,.106);a=u(-.24,.24)
   if n==7:
    y+=(.038,-.206,.117,-.056,.027,-.16,.07)[i]
    a+=(.237,-.14,.39,-.176,-.307,.41,-.12)[i]
    x+=(-.05,.019,.026,.09,.034,.03,-.02)[i]
   p=layer(g,'cloth').sub(x,y,.02,a)
   c=[tar,teal,red,indigo,wood,rose,honey][i]
   r=.059 if i<4 else .048
   globe(p,0,0,.034,r,dark,2,.44,n=10)
   globe(p,0,.018,.066,r,c,1.79,.76,n=12)
   h=.303 if boots else .127
   lathe(p,0,-.05,.01,[(.06,r*.91),(h*.85,r*.96),(h,r*1.085),(h,r*.86),(.079,r*.75)],c)
   disk(p,0,-.05,h-.019,r*.82,.014,tar)
   arc(p,0,-.05,h+.006,r*1.04,honey,.006,n=12)
def picture(p,x,y,h,w,c):
 B(p,x,y,h,w,.029,w*.687,wood)
 p.b(x,y+.018,h,w*.91,.009,w*.61,linen)
 plate(p,x+.2*w,y+.025,h+.12*w,.085*w,honey,.004)
 p.tri((x-.44*w,y+.027,h-.27*w),(x-.15*w,y+.027,h+.148*w),(x+.27*w,y+.027,h-.27*w),c)
 p.tri((x-.17*w,y+.028,h-.28*w),(x+.174*w,y+.028,h+.037*w),(x+.44*w,y+.028,h-.28*w),blue)
def sailboat(p,L,c,build=False):
 # Bent ribs define the keel and the two broad strakes.
 def at(i,s,t):
  a=i/14;f=sin(pi*a)**.73
  return ((a-.5)*L,s*.173*L*f*t,L*(.027+.134*t*t+.086*(1-f)))
 for i in range(1,14):
  line(p,[at(i,s,t) for s,t in [(-1,1),(-1,.58),(0,0),(1,.58),(1,1)]],.009,oak,5)
 for s in [-1,1]:
  for j in range(1 if build and s==1 else 5):
   skin(p,[[at(i,s,t) for i in range(15)]for t in [j/5,(j+1)/5]],shade(c,1.1-.052*j),False)
  line(p,[at(i,s,1) for i in range(15)],.011,ivory)
 if not build:
  p.rod((0,0,.08*L),(0,0,L*.755),.009,tar)
  for sg in [-1,1]:
   skin(p,[[((.024+t*(1-a)*.335)*L*sg,.062*L*sin(t*pi)*(1-a),(.229+.45*a)*L) for t in [0,.2,.5,.8,1]] for a in [0,.93]],ivory if sg>0 else c,False)
def sailor(g):
 bed(g.sub(-2.4,-6.15),1.086,2.17,red)
 for i in range(3):
  B(g,-1.848,-6.85+.7*i,.178,.06,.64,.229,teal)
  knob(g,-1.808,-6.85+.7*i,.18)
 for y in [-7.204,-5.091]:B(g,-2.4,y,1.151,1.092,.09,2.101,teal)
 B(g,-2.4,-6.152,2.134,1.11,2.19,.109,teal)
 pleat(g.sub(-1.90,-6.86,0,pi/2),0,0,2.073,.576,1.37,honey)
 arc(g,-1.6,-5.6,.017,.073,'663e2e',.004)
 kitchen(g.sub(-.5,-7.45),2.4,1,teal)
 p=g.sub(-2.575,-2.7,0,pi/2)
 table(p,2.69,.742,.898)
 for j in range(23):globe(p,u(-1.21,1.24),u(-.3,.3),.899,u(.01,.044),choice(dyes),u(.4,1.5),.061,n=8)
 for i in [-1,1]:B(p,.35*i,0,.94,.052,.42,.083,tar)
 sailboat(p.sub(0,0,.974),1.22,'b37541',True)
 for i in range(3):
  disk(p,.94,.19*i-.22,1.019,.076,.113,dyes[i])
  disk(p,.94,.19*i-.22,1.023,.06,.009,shade(dyes[i],.7))
 for i in range(24):
  q=g.sub(u(-2.25,-1.896),u(-3.92,-3.17),.044,u(-pi,pi))
  skin(q,[[(.028*cos(t*.41),.01*sg+.004*t,.027*sin(t*.41)) for sg in [-1,1]] for t in range(22)],straw,False)
 for i in range(5):B(p,0,-.249,2.68+i*.042,2.61,.093,.033,oak)
 for i in [-1,1]:p.rod((i,-.249,2.621),(i,-.249,3.18),.024,tar)
 q=g.sub(-1.7,-2.45)
 for i in range(5):layer(q,"metal").rod((0,0,.146),(.226*cos(i*tau/5),.226*sin(i*tau/5),.043),.026,iron if i else red)
 disk(q,0,0,.49,.044,.341,iron)
 disk(q,0,0,.551,.234,.092,red)
 arc(q,0,0,.824,.216,tar,.021,start=-1,end=1)
 for i in [-1,1]:q.rod((.132,.166*i,.52),(.132,.166*i,.82),.014,iron)
 p=g.sub(2.725,-3.15,0,-pi/2)
 for j in range(4):
  B(p,0,0,.209+j*.537,2.89,.447,.057,wood)
  if j>2:break
  for i in range(4):
   if j==2 and i==2:
    # A clean hull silhouette in a fine grey layer of dust.
    q=layer(p,'paint').sub(.366,0,1.3125)
    for h in range(20):
     x0=(h-10)*.031
     x1=x0+.031
     for sg in [-1,1]:
      q.q((x0,.16*sg,0),(x1,.16*sg,0),(x1,.067*sg*sin((h+1)*pi/20),0),(x0,.067*sg*sin(h*pi/20),0),'aa8c72')
    continue
   sailboat(p.sub(-1.068+.717*i,0,.237+j*.537,u(-.07,.07)),u(.48,.616),dyes[(i+2*j)%7])
 for i in [-1,1]:B(p,1.406*i,0,.925,.055,.45,1.85,wood)
 proxy(p,0,0,2.89,.43,1.85)
 # A narrow, striped sailcloth mat with bound edges.
 q=layer(g,'cloth').sub(.625,-4.12)
 B(q,0,0,.021,1.45,1.98,.011,'b99b76')
 for sg in (-1,1):
  for j in range(3):q.b(0,sg*(.834+j*.046),.028,1.438,.026,.003,indigo if j!=1 else linen)
 p=g.sub(.625,-4.12)
 disk(p,0,0,.098,.268,.078,wood)
 disk(p,0,0,.712,.073,.636,oak)
 disk(p,0,0,.75,.423,.064,oak,48)
 vessel(p,.16,.07,.751,.098,.044,ivory)
 cup(p,-.161,.085,.752,teal)
 chair(g.sub(.16,-3.56,0,.72),oak)
 chair(g.sub(.66,-4.84,0,pi+.16),wood)
 B(layer(g,"cloth"),.66,-4.84,.474,.368,.31,.062,honey,rot=.16)
 for i in range(17):g.b(.66+u(-.11,.11),-4.84+u(-.092,.092),.507,.019,.003,.002,ivory,rot=u(-2,2))
 p=g.sub(-2.15,-.57,0,pi)
 cabinet(p,1.47,.482,.48,teal)
 for i in [-1,1]:p.b(.546*i,0,.51,.062,.48,.02,brass)
 shoes(g.sub(-1.163,-.48),1,True)
 p=g.sub(2.801,-.74,0,pi/2)
 pleat(p,0,0,1.568,.55,.991,honey)
 p.rod((.32,0,.03),(.32,0,1.14),.025,wood)
 plate(p,0,.06,1.632,.216,oak)
 wash(g,1,(2.525,-7.325),(1.21,-7.405),(2.72,-6.05,0,pi/2))
 table(g.sub(-1.85,.549),1.5,.4,.44,wood)
 g.rod((-2.39,.6,.462),(-2.16,.55,.47),.012,tar)
 disk(g,-2.39,.6,.527,.037,.061,wood)
 # Leave the passage around the open door to the coat hooks.
 p=g.sub(2.155,-2.51)
 proxy(p,0,0,.606,1.19,1.04)
 chair(p,teal,.347)
 for sg in [-1,1]:
  line(p,[(sg*.275,.51,.027),(sg*.275,-.55,.944),(sg*.275,.511,.368),(sg*.275,-.336,.019)],.023,wood)
 for i in range(10):
  x=(i-4.5)*.057
  line(layer(p,"cloth"),[(x,-.578,.913),(x,-.145,.297),(x,.559,.362)],.029,ivory if i%2 else teal,9)
 B(layer(p,"cloth"),0,.403,.451,.535,.241,.091,red)
 # Put the stool beside the footrest to keep the bathroom aisle open.
 p=g.sub(2.701,-1.448,0,.118)
 table(p,.432,.372,.475,oak)
 B(p,0,0,.594,.381,.151,.237,wood)
 plate(layer(p,'metal'),-.066,.083,.594,.084,iron,.024)
 for j in range(5):
  p.b(-.066,.087,.594+(j-2)*.028,.143-.012*abs(j-2),.008,.008,straw)
 knob(p,.119,.093,.554,.031)
 p.b(.119,.079,.642,.106,.011,.041,linen)
 arc(p,0,0,.704,.089,tar,.014,True,12,0,pi)
 p.rod((.152,0,.709),(.201,0,.957),.005,iron)
 B(g,-2.612,-4.458,.231,.534,.495,.429,oak)
 for j in range(9):B(g,u(-2.76,-2.45),u(-4.6,-4.31),.455,.067,.073,u(.38,.7),choice([oak,wood,straw]))
 picture(g,-2.442,-7.86,1.92,.627,teal)
 task_light(g,-2.366,-7.162,1.17)

 task_light(g,-2.979,-3.283,1.941,-pi/2)
 pendant(g,-.61,-3.68,2.52,.24,2.19,6.93)
 pendant(g,-.29,-6.42,2.55,.164,1.01,3.76)
def schoolbag(p,c):
 B(p,0,0,-.204,.234,.157,.31,c,.069,.048)
 B(p,0,.079,-.262,.186,.062,.109,shade(c,.79),.036,.022)
 B(p,0,.085,-.134,.201,.029,.083,shade(c,1.14),.03)
 knob(p,0,.107,-.163,.014)
 arc(p,0,0,-.047,.048,wood,.012,True,12,0,pi)
 for a in [-1,1]:
  curve(p,(a*.079,-.044,-.089),(a*.196,-.081,-.168),(a*.095,-.042,-.285),.015,oak)
def family_entry(g):
 p=layer(g,'cloth').sub(2.65,-.566,0,pi)
 for j,h in enumerate([1.46,1.09,1.632,.883,1.267,1.57,.981]):
  x=(j-3)*.302
  m=layer(p,'metal')
  m.rod((x,-.37,h),(x,-.19,h+.031),.019,iron)
  knob(m,x,-.19,h+.034)
  q=p.sub(x,-.209,h)
  if j in [1,3,6]:
   schoolbag(q,dyes[j])
   continue
  c=honey if j==2 else dyes[j]
  L=.706 if j in [2,5] else .555
  # Rolled collar, full shoulders, cuffed sleeves, pockets and a button band.
  rings=[]
  for z,w,d in [(L,.245,.157),(L-.09,.24,.14),(.17,.218,.13),(.089,.275,.154),(.023,.114,.115)]:
   rings.append([(a,b,-z+.009*cos(32*a)) for a,b in loop(w,d,.051,3)])
  skin(q,rings,c,caps=True)
  globe(q,0,-.008,-.062,.085,shade(c,1.12),sy=.8,sz=.98,n=12)
  for sg in [-1,1]:
   line(q,[(sg*.091,0,-.117),(sg*.141,.047,-.247),(sg*.109,.089,-.423)],.049,c,9)
   q.rod((sg*.11,.088,-.41),(sg*.102,.099,-.45),.05,shade(c,.77),n=10)
   B(q,sg*.057,.068,-L+.14,.073,.021,.083,shade(c,.88))
  q.b(0,.073,-L/2-.027,.012,.022,L-.068,shade(c,.72))
  for n in range(4):knob(q,0,.089,-.163-n*.092,.01)
  if j==5:schoolbag(q.sub(0,.182,-.119),indigo)
 mat=layer(g,'cloth').sub(.025,-1.317,.019,.057)
 B(mat,0,0,0,1.221,.589,.016,'a07751')
 for sg in [-1,1]:
  for j in range(3):mat.b(0,sg*(.177+.04*j),.009,1.181,.019,.004,teal if j==1 else straw)
  for j in range(17):
   mat.rod((sg*.6,(j-8)*.032,0),(sg*(.631+.012*cos(j)),(j-8)*.032+.014,-.003),.008,straw,n=4)
 q=g.sub(1.818,-1.265,.016)
 basket(q,.254,.281)
 proxy(q,0,0,.46,.46,.293)
 for j in range(6):
  x=.134*cos(j*2.4);y=.137*sin(j*2.4)
  if j%2:B(layer(q,'paint'),x,y,.262,.126,.12,.136,dyes[j],rot=j*.44)
  else:globe(layer(q,'cloth'),x,y,.294,.079,dyes[j],n=12)
 globe(layer(q,'cloth'),.053,0,.389,.096,straw,n=12)
 for a in (-1,1):
  globe(layer(q,'cloth'),.053+a*.078,0,.448,.039,straw,n=10)
  globe(layer(q,'paint'),.053+a*.038,.081,.401,.01,tar,n=8)
 # Closed, leaning umbrella with scalloped folds and a crook handle.
 q=g.sub(4.04,-.442,.016,pi)
 q.rod((0,0,0),(-.143,0,.959),.013,wood)
 arc(q,-.076,0,.959,.067,oak,.014,True,12,0,pi)
 for j in range(9):
  a=j*tau/9
  layer(q,'cloth').rod((-.019,0,.127),(-.112+.093*cos(a),.093*sin(a),.724+.035*sin(5*a)),.012,blue if j%2 else indigo,.043,8)
 arc(q,-.069,0,.461,.086,linen,.011,n=15)
def family(g):
 p=g.sub(.25,-3.675)
 table(p,2.4,.95,.76,'a26238')
 table(g.sub(-.1,-2.87,0,-.043),1.498,.34,.458,'d8ab6f')
 globe(g,-.1,-2.87,.461,.19,'b88c50',.62,.021)
 for j,(x,y,t,c) in enumerate([(-1.34,-3.69,1.48,red),(-.42,-4.54,2.92,teal),(1.83,-3.78,-1.39,honey)]):
  q=g.sub(x,y,0,t);chair(q,c,.566 if j==2 else .448)
  if j==2:q.b(0,-.186,.249,.39,.131,.045,wood)
 t=g.sub(.69,-4.483)
 t.rod((0,0,.017),(0,0,.447),.208,wood,.17,13)
 disk(t,0,0,.47,.184,.033,oak)
 arc(t,0,0,.474,.126,wood,.006)
 for j in range(7):
  x,y=[(-.93,0),(-.59,.274),(-.19,.294),(.31,.32),(.73,-.269),(-.49,-.287),(.034,-.308)][j]
  cup(p,x,y,.762,dyes[j])
 for x,y in [(-.726,-.16),(.526,.226),(.086,-.13)]:vessel(p,x,y,.761,.133,.04,ivory)
 for j in range(3):B(p,.9,.097,.766+j*.018,.331,.279,.014,[linen,red,blue][j],.009,rot=u(-.31,.34))
 for j in range(6):layer(p,"paint").b(.54+u(-.13,.16),-.086+u(-.071,.11),.77,.115,.014,.015,dyes[j],rot=u(-.95,.51))
 ink=layer(p,'paint')
 for j in range(9):
  globe(ink,.986+.089*sin(j*3.1),-.29+.033*cos(j*2.38),.763,.011+.005*(j%4),indigo,1.24,.079,n=10)
 for j in range(4):
  x=.745+.052*j
  line(ink,[(x-.021,-.403,.764),(x+.016,-.349,.764),(x,-.311,.764),(x+.048,-.269,.764)],.005,dyes[j])
 lathe(layer(p,'ceramic'),1.097,-.165,.762,[(0,.056),(.077,.052),(.093,.032),(.116,.032)],indigo)
 disk(ink,1.097,-.165,.875,.025,.006,tar)
 kitchen(g.sub(3.95,-3.95,0,pi/2),3.9,7,teal)
 bed(g.sub(-3.75,-4.475),.992,2.049,'cc6e45')
 for i in range(3):B(layer(g,"cloth"),-4.027,-4.52+.547*i,.69,.349,.501,.37,[sage,honey,red][i],.126,.059,rot=u(-.14,.14))
 globe(g,-3.822,-4.06,.55,.039,red)
 q=g.sub(-3.34,-1.2)
 rug(q,0,0,.81)
 for i in range(20):
  a=tau*i/21
  scallop(q,.682*cos(a),.68*sin(a),.024,u(.078,.133),choice([pearl,rose,straw]),a-pi/2)
 for i in range(11):B(q,u(-.33,.36),u(-.31,.36),.085,.121,.115,.12,choice(dyes),rot=u(0,pi))
 t=q.sub(-.178,.411,0,-.27)
 B(t,0,0,.113,.363,.191,.079,red)
 for x,y in [(-.114,-.106),(-.114,.106),(.135,0)]:plate(t,x,y+.028,.092,.077,indigo)
 globe(t,.081,0,.214,.086,honey)
 picture(g.sub(-4.36,-1.024,0,-pi/2),0,0,1.32,.74,blue)
 p=g.sub(2.65,-.566,0,pi)
 shoes(p,7)
 family_entry(g)
 for x,y in [(.68,-6.27)]:
  g.b(x,y,1.245,.119,.06,2.46,oak)
  for j in range(3):
   for i in range(5):g.b(x+.01*(j-1),y+.031,.665+j*.289+i*.12,.059+.009*i,.006,.012,dyes[j])
 bed(g.sub(-3.225,-8.375),2.048,1.647,indigo)
 t=g.sub(-3.525,-6.66,0,pi)
 cabinet(t,1.339,.48,1.899,wood)
 for h in [1.029,1.128]:curve(t,(-.167,.281,h),(.012,.381,h-.05),(.166,.288,h),.01,linen)
 for x,y,a in [(3.775,-8.625,0),(1.825,-9.175,pi/2)]:
  q=g.sub(x,y,0,a)
  bed(q,.945,2.048,honey if not a else rose)
  for s in [-1,1]:
   for k in [-1,1]:B(q,.436*s,.98*k,.88,.064,.064,1.71,straw)
  B(q,0,0,1.216,.94,2.04,.082,oak)
  pillows(q.sub(0,0,.953),.921,1.96,teal if not a else red)
  for j in [1.566,1.703]:B(q,-.44,0,j,.052,2.02,.06,oak)
  for i in [-1,1]:q.b(-.44,.521+.186*i,.875,.05,.052,1.672,oak)
  for j in range(5):q.b(-.44,.521,.176+j*.24,.066,.391,.048,oak)
  if not a:pleat(q.sub(-.464,-.222,0,pi/2),0,0,1.197,1.58,.867,linen)
 wash(g,7,(.125,-9.205),(-1.21,-9.305),(.345,-7.85,0,pi/2))
 q=g.sub(-2.44,.52)
 for x in [-.614,.614]:
  arc(q,x,0,.36,.334,iron,.029,True,40)
  for i in range(14):q.rod((x,0,.36),(x+.332*cos(tau*i/14),0,.36+.332*sin(tau*i/14)),.005,straw)
 line(q,[(-.614,0,.36),(0,0,.289),(-.137,0,.773),(-.614,0,.36)],.028,red)
 line(q,[(-.137,0,.773),(.454,0,.786),(0,0,.289)],.026,red)
 line(q,[(.614,0,.36),(.43,0,.969),(.52,.215,1.02)],.024,teal)
 B(q,-.138,0,.82,.256,.154,.069,tar)
 B(q,-.613,0,.772,.344,.196,.061,sage)
 jar(q,1,0,0,.161,.296,blue)
 p=g.sub(2.85,-6.065)
 cabinet(p,1.49,.437,.854,teal)
 for i in [-1,1]:p.b(.709*i,0,1.362,.067,.423,1.031,wood)
 p.b(0,-.21,1.34,1.462,.046,1.033,indigo)
 for i in range(3):
  p.b(0,0,1.178+.346*i,1.486,.45,.049,wood)
  for j in range(5 if i!=1 else 4):vessel(p,(j-2)*.256,0,.882+i*.346,.108,.121,ivory)
 layer(p,'seaGlass').q((-.67,.208,1.18),(.67,.208,1.18),(.67,.208,1.86),(-.67,.208,1.86),ivory)
 p=layer(g,"metal").sub(3.95,-1.3,0,pi/2)
 B(p,0,0,.812,.679,.592,1.594,'cee5d5',.078,.05,True)
 for h in [.36,1.159]:B(p,0,.299,h,.65,.082,.651 if h<.5 else .894,ivory,.041)
 for i in range(4):
  x=(i%2-.5)*.279;z=.856+i//2*.381
  t=p.sub(x,.355,z)
  if i==0:picture(t,0,0,0,.252,dyes[i])
  else:
   t.b(0,0,0,.215,.017,.287,linen)
   if i==1:
    t.b(.003,.019,-.039,.105,.019,.092,red)
    t.tri((-.088,.033,.004),(.086,.033,.004),(0,.033,.101),teal)
   if i==2:
    for j in range(7):plate(t,.05*cos(j*tau/7),.017,.046*sin(j*tau/7),.031,honey,.005)
    plate(t,0,.024,0,.035,red,.005)
   if i==3:
    globe(t,0,.02,0,.048,blue,sy=.28,sz=.72)
    t.tri((.02,.019,0),(.091,.019,.052),(.091,.019,-.05),teal)
  scallop(p,x,.386,z+.036,.078,rose,.24,1.433)
 B(p,-.262,.356,1.145,.026,.041,.422,brass)
 for j in range(5):B(layer(g,"cloth"),-3.02,-5.596,.072+j*.08,.43,.436,.087,dyes[j],.051,.037,rot=u(-.25,.24))
 task_light(g,-2.53,-9.676,1.37)

 task_light(g,3.481,-6.296,2.135)
 pendant(g,.234,-3.625,2.464,.253,2.09,6.7)
 for x,y in [(-2.89,-8),(-.4,-7.3),(1.781,-7.6),(2.69,-1.86),(-3,-2.15)]:pendant(g,x,y,2.615,.154,.97,4.18)
def garden(g):
 bed(g.sub(-3.775,-1.425,0,pi),.949,2.049,'e1b253')
 for i,(x,y,r,c) in enumerate([(-3.87,-1.62,.206,'c4622c'),(-3.549,-1.31,.157,'63743b'),(-3.908,-1.106,.175,'e6a630'),(-3.638,-1.96,.125,'bd5528')]):
  arc(g,x,y,.581,r*.72,'a4743d',.008)
  for j in range(10):
   a=j*tau/10
   globe(g,x+.53*r*cos(a),y+.53*r*sin(a),.575+r*.693,r*.533,shade(c,u(.936,1.062)),sz=1.342,n=14)
  g.rod((x,y,.581+r),(x+.035,y,.58+r*1.69),.027,sage,.013)
 arc(g,-3.54,-.757,.582,.124,'b17e3b',.009)
 p=g.sub(-3.95,-3.475,0,-pi/2)
 table(p,1.638,.591,.804)
 for i in range(8):
  x=(i%4-1.5)*.392;y=(i//4-.5)*.245
  pottery(p,x,y,.812,u(.083,.119),u(.121,.208),choice([red,ivory,wood,blue]))
  p.b(x+.08,y,.981,.019,.012,.341,oak)
  B(p,x+.08,y,1.103,.104,.025,.101,linen)
  leaf(p,x+.077,y+.014,1.068,1.6,.078,.024,sage,.014)
 p=g.sub(-1.825,-4.175)
 table(p,1.25,.846,.75)
 B(p,.552,.351,.026,.14,.142,.028,straw)
 chair(p.sub(.125,.713,0,.124),oak)
 chair(p.sub(-.184,-.733,0,pi-.11),sage)
 vessel(p,-.297,-.135,.752,.182,.13,blue)
 for i in range(55):
  a=i*2.4;r=.016*sqrt(i)
  globe(p,-.297+r*cos(a),-.135+r*sin(a),.859-.095*r+.012*sin(i),.019,'91af49',.74,.75,n=8)
 for i in range(27):globe(p,u(-.18,.305),u(-.215,.214),.769,.017,choice([sage,'aab652']),.73,.77,n=9)
 for i in range(6):
  x=u(.307,.51);y=u(-.319,.176)
  curve(p,(x,y,.771),(x-.078,y+.02,.801),(x-.045,y+.17,.773),.017,sage,end=.004)
 for x in [-.053,.053]:arc(p,x,.149,.781,.049,iron,.004)
 p.b(0,.149,.781,.024,.009,.009,iron)
 for i in [-1,1]:p.rod((i*.10,.149,.781),(i*.074,.277,.777),.004,iron)
 for x in [-.479,.464]:cup(p,x,.293,.751,ivory if x<0 else red)
 kitchen(g.sub(-.584,-7.55),2.917,2,sage)
 for j in range(2):
  y=-6.88-.535*j;jar(g,1.178,y,.017,.249,.605,indigo if j else red)
  globe(g,1.178,y,.643,.125,'827362',sz=.557)
 bed(g.sub(3.375,-6.8),1.642,2.092,teal,True)
 # Wall hook beside the bed foot. Nothing loose in the transfer aisle.
 p=g.sub(4.235,-5.49,0,pi/2)
 p.b(0,0,.917,.425,.081,.166,oak)
 p.rod((-.064,.024,.94),(-.064,.141,.94),.019,brass)
 knob(p,-.064,.14,.94)
 p.rod((-.129,.092,.028),(-.129,.092,.96),.02,wood,.023,12)
 disk(p,-.129,.092,.088,.024,.062,tar)
 disk(p,-.129,.092,.902,.024,.032,brass)
 arc(p,-.064,.092,.96,.065,wood,.023,True,19,-.47,pi)
 # A shielded wall night light, above the handle.
 p=layer(p,"shade")
 meta["lights"].append([p.at(0,.305,1.36),"ffe1b7",2.63,.79])
 p.b(0,.013,1.389,.171,.055,.282,wood)
 p.rod((0,.033,1.51),(0,.172,1.51),.019,brass)
 globe(layer(p,'lit'),0,.17,1.356,.088,'ffdfa6',sz=1.24)
 for h in (1.254,1.474):disk(p,0,.17,h,.091,.021,brass)
 p.rod((0,.17,1.468),(0,.17,1.523),.024,brass)
 for i in range(4):p.rod((.089*cos(i*pi/2),.17+.089*sin(i*pi/2),1.25),(.089*cos(i*pi/2),.17+.089*sin(i*pi/2),1.461),.007,wood)
 p=g.sub(4,-4.45,0,pi/2)
 cabinet(p,1.493,.491,1.897,oak)
 B(layer(p,"mirror"),.32,.296,1.142,.432,.027,1.068,'9bb3ac')
 scallop(p,.187,.321,1.535,.183,ivory,-.146,1.46)
 wash(g,2,(-3.825,-7.425),(-2.54,-7.525),(-4.025,-6.125,0,-pi/2))
 shoes(g.sub(-1.653,-.553),2,True)
 g.rod((-1.423,-.365,.135),(-1.552,-.398,1.343),.023,wood)
 g.rod((-1.423,-.365,.352),(-1.421,-.365,.027),.046,straw,.124,14)
 for j in range(2):
  p=g.sub(.073,-1.24-.65*j,0,pi/2)
  plate(p,0,.056,1.539,.257,straw)
  globe(p,0,.057,1.539,.16,oak,sy=.844)
  arc(p,0,.097,1.539,.15,red if j else indigo,.017,True)
  curve(p,(-.143,.07,1.519),(0,.063,.683),(.143,.072,1.532),.009,ivory if j else tar)
 p=g.sub(3.3,-2.675)
 table(p,1.658,.887,.739,'b9a489')
 p=g.sub(3.5,-.675)
 cabinet(p,1.59,.834,.795,wood)
 for i in range(11):p.b((i-5)*.154,0,.869,.151,.969,.072,shade(red,u(.87,1.07)))
 B(p,0,.486,.421,.538,.039,.471,teal)
 arc(p,0,.525,.463,.089,brass,.011,True,14,pi,tau)
 for i in [-1,1]:
  for j in range(6):p.b(i*(.333+j*.077),.456,.499,.035,.026,.401,oak)
 jar(g,.723,-.579,0,.251,.664,wood)
 g.rod((1.14,-.421,.044),(1.248,-.552,1.37),.022,oak)
 B(g,1.088,-.421,.059,.209,.052,.102,iron)
 cabinet(g.sub(2.825,-3.9,0,pi),1.444,.39,.54,teal)
 for i in range(5):globe(g,2.36+i*.103,-3.915,.592,.059,'998974',sz=.684)
 p=g.sub(1.18,-5.95)
 jar(p,0,0,0,.216,.436,'aa7d4b')
 for i in range(8):globe(p,.101*cos(i),.098*sin(i),.468,.066,shade(wood,u(.7,1.1)),sz=1.62)
 # Pepper and garlic strings hung out of the passage.
 g.b(-1.28,-4.58,2.928,3.984,.094,.158,wood)
 for j in range(8):
  x=-2.93+j*.463
  g.rod((x,-4.58,2.891),(x,-4.58,2.326),.009,tar)
  for i in range(10):
   y=-4.58+.046*sin(i*2.2);a=x+.049*cos(i*2.2);z=2.789-i*.048
   if j%2:globe(g,a,y,z,.046,ivory,sz=1.08,n=12)
   else:curve(g,(a,y,z),(a+.08*cos(i),y+.037,z-.084),(a+.044*cos(i),y-.014,z-.17),.034,choice([red,'aa3821','e56128']),end=.004)

 task_light(g,-4.281,-4.122,1.523,-pi/2)
 pendant(g,-1.71,-3.19,2.41,.226,1.91,6.91)
 pendant(g,2.871,-5.31,2.462,.163,1.51,5.15)
 pendant(g,-.539,-6.39,2.563,.175,1.31,4.28)



def wall_group(g,k):
 # Small ledges and hanging mementos occupy blank plaster beside openings.
 x,y,a,w,tint={
  12102:(-2.681,-.229,pi,.423,teal),
  12157:(-3.221,-9.673,0,.901,blue),
  12109:(1.609,-6.789,-pi/2,.822,sage)
 }[k]
 p=g.sub(x,y,0,a)
 picture(p,-.092*w,.014,1.859,w*.71,tint)
 p.b(.014,.095,1.323,w,.198,.042,oak)
 for sg in [-1,1]:p.rod((sg*.341*w,0,1.173),(sg*.341*w,.154,1.315),.014,wood)
 pottery(layer(p,'ceramic'),-.204*w,.103,1.349,.072,.134,tint)
 if k==12102:
  scallop(layer(p,'ceramic'),.084,.129,1.348,.097,rose,0,1.245)
 else:
  B(p,.207,.102,1.361,.252,.147,.036,indigo,rot=.11)
  B(p,.221,.096,1.397,.221,.145,.036,red,rot=-.076)
  plate(p,.361,.024,2.189,.132,wood,.035)
  plate(layer(p,'mirror'),.361,.035,2.189,.114,'accdc7',.031)
  arc(p,.361,.033,2.189,.121,straw,.012,True,20)
def details(g,k):
 wall_group(g,k)
 # Hooks, a shared set of hand-turned wall fittings and individual belongings.
 if k==12102:
  for x,y,w,d,h in [(-1.7,-2.45,.4,.4,.55),(.625,-4.12,.72,.72,.74),(-2.62,-4.46,.48,.45,.47)]:proxy(g,x,y,w,d,h)
  p=g.sub(-3.051,-2.697,0,-pi/2)
  picture(p,-1.038,.006,1.87,.671,teal)
  p.b(.327,.027,1.61,1.839,.078,.088,wood)
  # Hanging chisels and double-handed drawknife.
  for j in range(5):
   x=-.412+j*.123
   h=1.361+.113*cos(j*.624)
   disk(p,x,.112,1.634,.017,1.634-h,iron,9)
   B(p,x,.112,h,.055,.032,.092,'889188',.006)
   disk(p,x,.112,1.758,.028,.153,red if j==1 else oak,12)
   disk(p,x,.112,1.638,.03,.042,brass)
  for x in [.418,.861]:disk(p,x,.083,1.692,.025,.237,oak)
  p.b(.639,.09,1.505,.48,.021,.053,iron)
  # Bentwood patterns.
  for j in range(3):curve(p,(-.46,.097,2.227+.083*j),(.03,.091,1.964+.08*j),(1.158,.08,2.294+.04*j),.016,oak)
  q=p.sub(.797,.414,.901,.15)
  B(q,0,0,.043,.293,.121,.08,wood)
  B(q,0,0,.108,.071,.077,.081,iron)
  knob(q,.089,0,.103,.038)
  for i in range(4):q.rod((.213,.141,.05),(.214+.041*i,.178,.337),.01,oak)
  disk(q,.213,.141,.128,.055,.128,blue)
  for y in [-.12,.16]:
   p.b(0,.426+y,.912,1.582,.029,.016,'714030')
  # Set the case against the finished wall, beyond the 22 cm wall core.
  p=g.sub(.079,-.22,1.766,pi)
  plate(p,0,.043,0,.23,wood,.045,64)
  plate(p,0,.056,0,.216,brass,.014,64)
  plate(p,0,.06,0,.201,'f7e8c7',.007,64)
  arc(p,0,.058,0,.211,'b8783f',.009,True,64)
  arc(p,0,.061,0,.193,'ac8659',.002,True,64)
  for i in range(60):
   t=i*tau/60
   r=.153 if i%15==0 else .164 if i%5==0 else .177
   p.rod((r*cos(t),.063,r*sin(t)),(.184*cos(t),.063,.184*sin(t)),.005 if i%5==0 else .0015,tar,n=8)
  for t,r,w,y in [(pi*1.19,.111,.012,.071),(pi*.41,.151,.008,.083)]:
   p.rod((-.024*cos(t),y,-.024*sin(t)),(r*cos(t),y,r*sin(t)),w,iron,w*.42,12)
  plate(p,0,.094,0,.015,brass,.034,20)
  # Interior starboard shelf. Small trawlers alongside the sailboats.
  p=g.sub(2.72,-3.15,0,-pi/2)
  for i in range(3):
   x=(1-i)*.717-.351
   B(p,x,.053,.293+.537*i,.168,.094,.098,teal if i!=2 else red)
   B(p,x,.053,.361+.537*i,.179,.099,.027,wood)
  for a in [.086,.096,.108]:arc(g,-1.596,-5.6,.017,a,'8a5b38',.003)
  # Weather gear and walking stick on the entry wall.
  p=g.sub(2.862,-.737,0,pi/2)
  p.b(0,-.057,1.599,.818,.166,.064,wood)
  for i in [-1,1]:p.rod((i*.083,.053,1.51),(i*.195,.106,1.104),.048,honey)
  p.b(0,.124,1.227,.017,.015,.489,oak)
  for i in range(4):knob(p,.03,.124,1.37-.12*i,.011)
  for i in range(10):g.rod((-1.17+sin(i)*.064,-.481,.268),(-1.161+sin(i)*.146,-.491+.085*cos(i),.402+u(0,.1)),.005,straw)
  # A little half-furled canvas below the stored timbers.
  for j in range(4):arc(p,0,.061,1.675,.12+.032*j,straw,.018,True)
  picture(g.sub(3.052,-4.876,0,pi/2),0,0,1.563,.581,blue)
 elif k==12157:
  proxy(g,-2.46,.52,1.756,.26,.96)
  proxy(g,.69,-4.483,.323,.317,.408)
  proxy(g,-3.02,-5.596,.408,.41,.426)
  p=g.sub(-4.323,-4.472,0,-pi/2)
  picture(p,-.168,0,1.574,1.362,teal)
  picture(p,.912,0,1.274,.453,red)
  # Seaside sewing on the end opposite the children's pencils.
  q=g.sub(-.663,-3.968,.768,-.12)
  B(q,0,0,.015,.242,.244,.028,teal,.023)
  for i in range(3):
   x=i*.056-.051
   disk(q,x,0,.094,.017,.065,rose if i!=1 else honey)
   for h in [.04,.094]:disk(q,x,0,h,.022,.008,oak)
  curve(q,(0,0,.07),(.079,-.15,.029),(.172,.019,.012),.004,rose)
  # Ledge seats against the plaster. The three miniature keepsakes sit
  # on its top surface and line up with the three openings.
  p=g.sub(-.425,-6.30)
  p.b(0,.068,2.306,4.072,.143,.043,wood)
  p.b(0,.135,2.328,4.078,.018,.017,oak)
  for x in (-1.457,-.755,1.103,1.521):
   p.b(x,.039,2.261,.052,.088,.057,wood)
  for j,x in enumerate([-1.775,.025,1.775]):
   q=p.sub(x,.076,2.403,(.047,-.052,.032)[j])
   B(q,0,0,0,.219,.044,.152,wood)
   q.b(0,.023,0,.195,.007,.132,linen)
   if j==0:
    q.tri((-.061,.029,-.031),(.008,.029,.051),(.008,.029,-.031),red)
    q.b(.002,.03,-.039,.138,.008,.014,teal)
   elif j==1:
    plate(q,0,.031,0,.044,teal,.006)
    plate(q,-.002,.035,.008,.026,pearl,.006)
   else:
    plate(q,-.044,.031,.027,.021,honey,.006)
    q.tri((-.071,.029,-.045),(.027,.029,.039),(.087,.029,-.045),sage)
  q=g.sub(3.28,-6.242)
  q.b(0,0,1.402,.089,.038,.716,oak)
  # Children's corner, play sail, wall pegs, rolling toys.
  p=g.sub(-2.112,-.146,0,pi)
  curve(p,(-1.323,.081,2.481),(0,.115,1.961),(1.86,.084,2.431),.008,wood,n=22)
  for j in range(10):
   a=(j+.5)*.1
   x=-1.323*(1-a)**2+1.86*a*a;z=2.481*(1-a)**2+3.922*a*(1-a)+2.431*a*a
   p.tri((x-.092,.083,z),(x+.092,.083,z),(x,.078,z-.196),dyes[j%7])
  for j in range(3):globe(g,-3.784,-4.637+.071*j,.537,.032,choice(dyes))
  p=g.sub(4.351,-2.552,0,pi/2)
  p.b(0,.012,1.541,1.285,.078,.062,wood)
  for i in range(4):
   x=(i-1.5)*.259
   p.rod((x,.061,1.525),(x,.061,1.27),.014,iron)
   plate(p,x,.094,1.224,.079,brass if i==1 else iron)
  for i in range(3):p.b(-.96,.356,.929,.031,.374,.065,wood)
  # The tang of the brass bell at the patched bicycle grip.
  knob(g,-1.935,.688,1.043,.042)
 else:
  proxy(g,1.178,-7.142,.461,1.022,.661)
  proxy(g,1.18,-5.954,.369,.362,.593)
  proxy(g,.68,-.55,.57,.405,.607)
  p=g.sub(4.342,-6.835,0,pi/2)
  picture(p,0,0,1.603,.673,sage)
  for i in range(2):
   q=g.sub(.071,-1.24-.65*i,0,pi/2)
   for j in range(7):arc(q,0,.063,1.539,.164+j*.014,shade(straw,.79+.091*(j%2)),.006,True)
   q.rod((0,-.07,1.65),(0,.068,1.665),.022,wood)
  # Clay seed trays and garden equipment.
  p=g.sub(-4.331,-3.487,0,-pi/2)
  p.b(0,.021,1.973,1.652,.123,.061,wood)
  for i in range(3):
   x=(i-1)*.467
   B(p,x,.068,1.658,.29,.033,.308,ivory,.009)
   for j in range(3):
    globe(p,x+.058*cos(j*2.09),.103,1.657+.063*sin(j*2.09),.042,[red,honey,rose][i],sy=.237,n=12)
   p.rod((x,.091,1.767),(x,.091,1.988),.008,tar)
   knob(p,x,.104,1.765,.017)
  p=g.sub(3.53,-1.109,0,pi)
  # Slatted coop with a round entrance, working latch and ramp.
  for x in [-.566,.566]:
   p.b(x,.017,.467,.386,.029,.387,tar)
   for j in range(5):p.b(x+(j-2)*.073,.041,.467,.025,.03,.409,oak)
  B(p,0,.047,.439,.632,.06,.61,teal)
  plate(p,0,.096,.487,.21,tar,.019)
  arc(p,0,.104,.487,.213,straw,.019,True)
  for i in range(7):B(p,0,.134+.085*i,.257-.034*i,.365,.093,.041,oak)
  p.b(0,.084,.693,.23,.066,.034,brass)
  for s in [-1,1]:p.b(s*.134,.07,.677,.019,.098,.062,brass)
  courtyard(g)


builders={12102:sailor,12157:family,12109:garden}
owners=Owners()
plans={k:json.loads((Path(__file__).parent/'plans'/f'home{k}.json').read_bytes()) for k in builders}
for k,fn in builders.items():
 owners.begin(k,meta)
 spec=plans[k]
 m=spec['地图位置'];key='Home'+str(k)
 random.seed(k)
 g=Frame(*m['门面正中'],m['一楼地面海拔'],atan2(*m['往右一米'][::-1]),key+'_body')
 meta['sites'][key]=[g.at(0,0),g.a]
 frame(g,spec)
 from room_doors import install
 install(g,k,spec["材料"][2]["颜色"][1:])
 fn(g)
 details(g,k)
 owners.end(k,meta)
from neighbours import furnish
furnish(bed,chair,cabinet,table,cup,pleat,owners)
with (dest/'homes.bin').open('wb') as fp:write_geometry(fp,meta)
owners.write(dest/'homes_owners.json',meta)
(dest/'homes.json').write_bytes(json.dumps(meta,indent=1).encode())
print(meta['sites'],sum(n for k,n in meta['groups']))
