"""Address-specific pieces and utility cores in the remaining coastal houses."""
from craft import *
from home_layouts import fronts,families,layout
from room_doors import install, entrance
from home_layouts import ladder
import life_a,life_b,life_c
import math
from random import choice, uniform as jitter
B=roundbox
dyes=['486b76','b85942','70a495','e6ae54','c88475','748353','77577d']
def pot(g,x,y,z,r,h,c):
 lathe(g,x,y,z,[(0,r*.7),(.18*h,r),(.72*h,r),(.91*h,.68*r),(h,.75*r)],c,12)
 disk(g,x,y,z+h+.009,r*.74,.012,wood,12)
def flowers(p,x,y,h):
 pot(p,x,y,h,.095,.176,teal)
 for i in range(7):
  v=cos(i)*.134;w=sin(i)*.129;z=h+jitter(.33,.51)
  p.rod((x,y,h+.162),(x+v,y+w,z),.007,'638454')
  p.ball(x+v,y+w,z,.045,choice([ivory,rose,'e6a635']),rz=.7)
def bathroom(g,n,c,side):
 # Single wet wall. The first 1.25 m stays clear for the inward hinge arc.
 p=g.sub(0,1.08)
 for s in [-1,1]:
  p.b(.875*s,0,1.25,.65,.10,2.5,'eddac0',True)
  p.b(1.16*s,-1.08,1.25,.092,2.16,2.5,'eddac0',True)
  p.b(1.16*s,-1.08,2.51,.108,2.23,.063,wood)
  p.b(1.16*s,-1.08,.19,.107,2.19,.35,c)
 p.b(0,-2.155,1.25,2.38,.085,2.5,'eee2c9',True)
 p.b(0,0,2.517,2.38,.133,.061,wood)
 install(p,0,'eddac0',[(side,0,0,c,True)])
 for i in range(8):
  for j in range(7):
   p.b((i-3.5)*.275,-.184-.296*j,.012,.269,.289,.009,shade('a4c2b5',jitter(.92,1.06)))
 q=p.sub(-.68,-1.68)
 for j in range(7):q.b(0,.108*(j-3),.035,.77,.098,.045,shade(oak,jitter(.86,1.14)))
 q.rod((0,-.369,.34),(0,-.369,2.06),.018,brass)
 q.rod((0,-.369,2.06),(0,-.04,2.06),.017,brass)
 q.rod((0,-.04,2.05),(0,-.04,1.988),.05,brass,.116,14)
 for t in [-.1,.1]:plate(q,t,-.329,1.05,.034,brass)
 q=p.sub(.04,-1.76)
 B(q,0,-.23,.56,.412,.179,.498,ivory)
 lathe(q,0,.035,0,[(0,.145),(.211,.116),(.373,.204),(.399,.193)],ivory,18)
 B(q,0,.08,.43,.41,.49,.06,pearl,.165,solid=True)
 s=p.sub(.742,-1.834)
 B(s,0,0,.42,.635,.451,.795,c,solid=True)
 B(s,0,0,.825,.675,.485,.054,oak)
 lathe(s,0,.02,.86,[(0,.13),(.13,.201),(.141,.19),(.038,.12)],ivory)
 curve(s,(0,-.14,.87),(0,-.21,1.28),(0,.03,1.021),.018,brass)
 plate(s,0,-.182,1.55,.276,wood)
 plate(layer(s,'mirror'),0,-.173,1.55,.245,'a6c5c4',.01)
 for j in range(1+(n-1)//4):
  x=(-1 if j==0 else 1)*.236
  disk(s,x,-.054,.967,.06,.115,ivory)
  for i in range(j*4,min(j*4+4,n)):
   dx=(i%4-1.5)*.026
   s.rod((x+dx,-.049,.926),(x+dx*1.54,-.049,1.062),.008,dyes[i%7])
   s.b(x+dx*1.54,-.049,1.065,.013,.021,.029,pearl)
def kitchen(p,n,c,recipe,cabinet,cup):
 for j in [-1,0,1]:cabinet(p.sub(j*.76,0),.748,.54,.81,c)
 B(p,0,0,.852,2.342,.604,.069,oak)
 B(p,-.709,.01,.915,.62,.469,.051,iron)
 for x in [-.885,-.56]:disk(p,x,.01,.955,.142,.019,'262e37')
 pot(p,-.886,0,.962,.151,.211,iron)
 if '两口' in recipe or '蒸笼' in recipe:pot(p,-.549,0,.962,.14,.186,oak if '蒸' in recipe else coral)
 B(p,.72,.01,.897,.572,.427,.055,ivory,.084)
 B(p,.72,.01,.926,.477,.362,.015,'719597',.085)
 curve(p,(.72,-.219,.895),(.72,-.29,1.421),(.72,.01,1.12),.018,brass)
 for h in [1.45,1.946]:
  B(p,0,-.177,h,2.3,.24,.048,oak)
  for x in [-.953,.953]:p.rod((x,-.278,h-.203),(x,-.089,h),.021,wood)
 for j in range(n):cup(p,(j-(n-1)*.5)*.217,-.157,1.476,dyes[j%7])
 for i in range(11 if '罐' in recipe else 4):
  pot(p,-.97+.19*i,-.143,1.973,.079,jitter(.147,.255),choice(dyes))
 if '鱼干' in recipe:
  p.rod((-.45,.051,1.946),(.52,.051,1.946),.009,tar)
  for j in range(6):
   x=j*.159-.393
   p.ball(x,.051,1.746,.049,'c28452',.62,3.3)
   p.tri((x,.05,1.85),(x-.059,.05,1.943),(x+.059,.05,1.943),oak)
 else:
  for j in range(4):
   x=-1.044+.117*j
   p.rod((x,.008,1.76),(x,.008,1.936),.013,wood)
   p.ball(x,.008,1.733,.045,wood,.41,1.45)
 if '空' not in recipe:
  B(p,.025,.029,.906,.47,.289,.035,straw)
  for j in range(5):p.ball(-.125+j*.069,.026+.05*sin(j*3.5),.973,.052,choice(['d78432','bd5433','a3ad52']))
def net(p,w,h,z):
 for i in range(15):
  x=w*(i/14-.5)
  for j in range(9):
   def pt(t):return (x+.025*sin(t*4),.08*sin(i),z-t*h/9+.21*(2*x/w)**2)
   p.rod(pt(j),pt(j+1),.006,'668579',n=4)
   if i:
    a,b,d=pt(j)
    p.rod((a,b,d),(a-w/14,.08*sin(i-1),d+.021*(7-i)),.006,'678574',n=4)
  if not i%3:p.ball(x,.08*sin(i),z+.21*(2*x/w)**2,.056,coral)
def details(p,k,w,d,h,c):
 # Distinct work in progress on each islander's work surface.
 q=p.sub(0,0,h+.004)
 if k in [12143,12140,12160]:
  for t in [-1,1]:
   B(q,t*w*.227,0,.018,w*.37,d*.72,.041,shade(oak,.86))
   for j in range(12):
    x=w*(t*.227+(j%4-1.5)*.082);y=(j//4-1)*.122
    a=q.sub(x,y,.042,jitter(-1.,1.))
    a.ball(0,0,.011,.039,choice([ivory,pearl,rose]),1.21,.5)
    for i in range(-2,3):a.rod((0,-.039,.013),(i*.016,.026,.024),.003,ivory)
  if k==12140:
   for i in range(3):q.b((i-1)*.22,.31,.015,.18,.042,.029,dyes[i])
 elif k in [12104,12129]:
  if k==12129:
   for i in range(8):
    for j in range(8):
     x=(i-3.5)*.074;y=(j-3.5)*.074
     q.b(x,y,.006,.074,.074,.012,ivory if (i+j)%2 else wood)
     if (i*7+j*5)%6==0:disk(q,x,y,.04,.028,.03,iron if i>3 else pearl)
  else:
   for j in range(9):
    a=q.sub(.24*cos(j*2.3),.21*sin(j*2.3),.003*j,j)
    a.b(0,0,.005,.069,.104,.008,pearl)
    disk(a,0,0,.011,.014,.004,coral,6)
   for j in range(3):disk(q,j*.053,.012,.012,.019,.011,brass)
 elif k in [12145,12168,12122,12135,12133]:
  for i in range(32):
   x=(i-15.5)*w/36
   for j in range(10):
    q.b(x,(j-4.5)*d/11,.007,w/36-.002,d/11,.012,[straw,teal,ivory,oak][int((j+abs(i-16)+int(i>16))%7)%4])
   q.rod((x,.451*d,.006),(x,.451*d+jitter(.05,.131),-.051),.005,straw)
  if k==12168:
   for i in [-1,1]:q.b(i*w*.43,0,.62,.06,.087,1.24,wood)
   q.b(0,0,1.18,w,.074,.067,oak)
   for j in range(29):q.rod(((j-14)*w/36,0,1.16),((j-14)*w/36,.1,.02),.008,ivory)
 elif k in [12114,12110,12116,12155]:
  B(q,-.14,-.01,.176,.544,.31,.349,wood,.053)
  q.b(-.14,.15,.184,.49,.023,.255,iron)
  for i in range(5):plate(q,-.319+.089*i,.193,.144,.035,dyes[i],.036,10)
  for i in range(9):disk(q,.31+.081*(i%3),-.09+.073*(i//3),.017,.031,.014,brass,10)
  if k==12155:
   B(q,0,-.195,.415,w*.93,.283,.853,tar)
   for j in range(24):
    if j not in [3,14]:q.b((j-11.5)*w*.036,.121,.04,w*.034,.232,.05,ivory)
    if j%7 not in [2,6]:q.b((j-11.5)*w*.036+.028,.057,.08,.025,.144,.034,iron)
  if k==12116:q.rod((-.12,0,.33),(-.38,.183,.713),.039,brass,.217,19)
 elif k in [12111,12138,12152,12121,12139,12163]:
  q.rod((-w*.41,-.21,1.17),(w*.41,-.21,1.17),.022,oak)
  for s in [-1,1]:q.rod((s*w*.41,-.21,1.17),(s*w*.41,-.21,3.1-h),.009,wood)
  if k in [12111,12138]:net(q.sub(0,-.21),w*.72,.881,1.01)
  else:
   for j in range(7):
    x=(j-3)*w*.11;z=jitter(.39,.89)
    q.rod((x,-.21,z),(x,-.21,1.17),.006,tar)
    q.ball(x,-.21,z,.072,choice(dyes),.72,1.67)
    if k==12152:q.rod((x,-.21,z),(x,-.21,z-.27),.012,brass)
 elif k in [12105,12144,12165]:
  for i in range(4):flowers(q,(i-1.5)*w*.212,.01,0)
 elif k in [12113,12136,12153,12125,12156,12149,12158]:
  for i in range(4):
   pot(q,(i-1.5)*w*.22,0,0,w*.093,.51 if k==12156 else .287,choice([oak,brass,c]))
 elif k in [12137,12147,12117,12141]:
  for i in [-1,0,1]:
   a=q.sub(w*i*.288,0,0,-i*.23)
   a.rod((0,0,0),(0,0,.732),.019,wood)
   B(a,0,0,.488,w*.26,.053,.354,oak)
   a.b(0,.035,.489,w*.234,.017,.307,'a7c5c4' if k in [12117,12141] else ivory)
   if k==12137:a.ball(0,.045,.49,.068,dyes[i+3],.21,1.33)
 elif k==12161:
  q.b(0,0,.071,.023,d,.14,ivory)
  for i in [-1,1]:
   disk(q,i*.314,.151*i,.023,.086,.021,coral)
   q.b(i*.419,.151*i,.013,.156,.051,.022,wood)
  q.ball(.286,-.192,.028,.028,pearl)
 else:
  B(q,-.033,0,.008,w*.63,d*.762,.015,choice([ivory,c,'dda776']))
  for i in [-1,1]:
   disk(q,i*w*.226,.027*i,.034,.131,.022,pearl)
   disk(q,i*w*.226,.027*i,.036,.104,.003,shade(ivory,.86))
  pot(q,0,-.09,.016,.076,.147,c)
def furnish(bed,chair,cabinet,table,cup,pleat,owners):
 sites=json.loads((dest/'island.json').read_bytes())['homes']
 meta['families']={}
 for site in sites:
  k=site['id']
  if k not in families or fronts[k][-1]=='sample':continue
  owners.begin(k,meta)
  random.seed(k)
  n,material,recipe=families[k]
  kind,side,*_=fronts[k]
  key='Home'+str(k)
  g=Frame(*site['door'],site['base']+.008,atan2(-site['vector'][0],site['vector'][1]),key+'_body')
  meta['sites'][key]=[g.at(0,0),g.a]
  items=layout(k)
  meta['families'][key]=items
  c=site['paint']
  # Use the inside edge of both jambs. Stop perpendicular to the wall,
  # before the leaf could sweep across shoes by recessed doorways.
  entrance(g.sub(0,-.024),site['width']-.04,2.526,c,False,angle=90)
  # Recessed entries only have a long return to the left.
  for i in range(n):
   x=(1 if i%2 else -1)*(1.03+i//2*.29)
   if k in (12124,12136,12163):x=-1.021-i*.255
   for t in (-1,1):
    q=g.sub(x+.064*t,-.407,.008,jitter(-.18,.18))
    q.ball(0,0,.047,.059,dyes[(k+i)%7],1.87,.81)
    q.rod((0,-.031,.059),(0,-.031,.29 if kind=='fish' else .115),.052,shade(dyes[(k+i)%7],.84),.049,9)
  for tag,x,y,axis,w,d in items:
   p=g.sub(x,y,0,axis*pi/2)
   if tag=='bath':
    bathroom(p,n,c,side)
    meta['lights'].append([p.at(0,-.26,2.23),'ffdfb7',2.36,.77])
    disk(layer(p,'lit'),0,-.26,2.318,.126,.086,ivory)
    p.rod((0,-.26,2.31),(0,-.26,3.14),.011,wood)
   elif tag=='kitchen':kitchen(p,n,c,recipe,cabinet,cup)
   elif tag in ('single','double','bunk','crib'):
    bed(p,w-.089,d-.092,choice(dyes),k%5==1)
    if tag in ('bunk','crib'):
     height=1.94 if tag=='bunk' else .86
     if tag=='bunk':
      bed(p.sub(0,0,1.17),w-.087,d-.09,dyes[(k+2)%7])
      rungs=ladder(p,items,x,y,axis,w,d,k,straw,wood)
     for i in [-1,1]:
      for t in [-1,1]:p.b(i*(w/2-.05),t*(d/2-.05),height/2,.064,.068,height,wood)
      if tag=="bunk" and i==rungs:continue
      p.b(i*(w/2-.05),0,height,.06,d-.05,.056,oak)
      for j in range(11):p.b(i*(w/2-.05),j*d*.081,height-.165,.022,.027,.33,straw)
    if k==12104:p.b(.485,0,.006,.021,d,.01,ivory)
   elif tag=='hammock':
    def pt(i,t):
     u=i/24
     return ((u-.5)*2.31,.405*t*sin(pi*u),1.53-(.82-.22*t*t)*sin(pi*u))
    skin(layer(p,'cloth'),[[pt(i,t/4)for i in range(25)] for t in range(-4,5)],lambda i,j:[ivory,teal,teal][i%3],False)
    for i in [0,24]:p.rod(pt(i,0),((i-12)*.101,0,3.14),.019,oak)
    proxy=p.sub(0,0,key='__hammock')
    proxy.b(0,0,.804,2.07,.66,.34,wood,True)
    groups.pop('__hammock')
   elif tag=='work':
    z=.38 if k in (12104,12145,12122) else .757
    W=w-.116;D=min(.88,d-.73)
    if k in (12104,12146):
     for l,r,t in [(.081,.47,.065),(z-.06,.232,z-.126),(z,.624,.06)]:disk(p,0,0,l,r,t,oak,36,True)
     D=.78
    elif k!=12167:table(p,W,D,z,teal if k==12161 else choice([oak,'bd8654','a46b46']))
    if k!=12167:
     maker=life_a if k<=12124 else life_b if k<=12146 else life_c
     if not maker.personalize(g,p,k,W,D,z,c):details(p,k,W,D,z,c)
     if d>=1.61:
      for j in range(min(2,n)):
       a=p.sub((-1 if j else 1)*.16,(1 if not j else -1)*(d*.5-.212),0,j*pi+jitter(-.182,.13))
       if z<.5:B(a,0,0,.083,.404,.38,.163,choice(dyes),.083,.047,True)
       else:chair(a,choice([wood,c,teal]))
       if k==12118 and j==0:
        for i in (-1,1):curve(a,(i*.183,-.342,.076),(i*.183,0,-.024),(i*.183,.335,.075),.027,wood)
    else:
     disk(p,0,0,.008,.58,.006,'c89762',36)
    lamp=layer(g,'shade').sub(x,y,2.391)
    lamp.rod((0,0,.26),(0,0,.795),.013,wood)
    lamp.rod((0,0,0),(0,0,.27),.276,choice([c,straw,'dd9652']),.104,20)
    disk(layer(lamp,'lit'),0,0,-.003,.243,.014,ivory)
    meta['lights'].append([g.at(x,y,2.224),'ffe4bd',6.9,2.14])
   elif tag=='desk':
    table(p,w-.19,.704,.798,oak)
    chair(p.sub(0,.514,0,jitter(-.25,.25)),c)
    for j in range(4):
     B(p,-.415+.028*j,0,.832+.059*j,.39,.289,.058,dyes[(k+j)%7],rot=jitter(-.1,.1))
    flowers(p,.63,-.135,.798)
   else:
    height=.805 if tag=='chest' else 1.767
    cabinet(p,w-.09,d-.12,height,c if tag=='chest' else wood)
    if k==12114 and tag=='chest':
     for i in range(4):
      a=p.sub((i-1.5)*.327,-.172,1.235)
      plate(a,0,0,0,.151,wood)
      plate(a,0,.012,0,.129,ivory,.022)
      for t in (i*2.7,3*i+.671):a.rod((0,.024,0),(.114*cos(t),.024,.114*sin(t)),.007,iron)
    elif tag=='chest':
     flowers(p,-.463,0,height+.012)
     for j in range(3):pot(p,.043+.181*j,.025,height+.012,.078,jitter(.133,.23),choice(dyes))
    else:
     for j in range(2):B(p,0,.022,height+.078+j*.13,.744-j*.112,.409,.125,choice(dyes),.048,.018)
  if k==12143:
   for j in range(61):
    t=j*.239;r=.038+j*.008
    g.ball(r*cos(t),-.97+r*sin(t),.009,.035,choice([pearl,ivory,rose]),1,.41)
  if k==12101:
   for i in range(24):
    x=-1.05-.067*i
    g.rod((x,-.21,1.316),(x,-.21,1.631),.009,oak)
    g.ball(x,-.21,1.315,.036,wood,.4,1.71)
  owners.end(k,meta)
  print(k,len(items),flush=True)
