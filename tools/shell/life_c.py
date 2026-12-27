"""The last twenty occupied work surfaces in the Shell Island household brief."""
from craft import *

ink='385459'
sage='688553'
brick='ad543a'
linen='ecd7b6'
honey='e5a23d'
sea='529892'

def ring(p,x,y,z,r,col,th=.006,n=12):
 for i in range(n):
  def at(j):return x+r*cos(tau*j/n),y+r*sin(tau*j/n),z
  p.rod(at(i),at(i+1),th,col,n=4)

def mug(p,x,y,c,up=True,z=0):
 a=layer(p,'ceramic').sub(x,y,z)
 lo,hi=(.054,.073) if up else (.073,.054)
 a.rod((0,0,0),(0,0,.125),lo,c,hi,10)
 disk(a,0,0,.127,hi-.009,.004,tar if up else ivory,10)
 curve(a,(.052,0,.026),(.153,0,.062),(.063,0,.109),.011,c,5)

def runner(p,w,d):
 a=layer(p,'cloth')
 a.b(0,0,.005,w,d,.01,linen)
 for i in [-1,1]:
  a.b(i*(w/2-.06),0,.011,.022,d,.003,brick)
  a.b(i*(w/2-.096),0,.011,.009,d,.003,honey)

def stand(p,w,h):
 for s in [-1,1]:
  p.b(s*w/2,-.18,h/2,.044,.07,h,oak)
  p.b(s*w/2,-.135,.033,.084,.465,.066,wood)
 p.b(0,-.18,h,w+.11,.07,.063,wood)

def personalize(g,p,k,w,d,h,c):
 if k==12167 or not 12147<=k<=12168 or k==12157:return False
 q=p.sub(0,0,h+.002)
 m=layer(q,'metal')
 f=layer(q,'cloth')
 ceramic=layer(q,'ceramic')
 paint=layer(q,'paint')
 if k==12147:
  # Three worn music stands and the faded carpet under the ensemble.
  rug=layer(p,'cloth')
  rug.b(0,0,.009,w*.97,1.49,.009,'a54b3f')
  for s in [-1,1]:
   rug.b(0,s*.666,.015,w*.91,.04,.005,straw)
   rug.b(s*w*.445,0,.015,.04,1.365,.005,straw)
  for j in range(9):rug.b((j-4)*.209,.554,.016,.092,.092,.004,ink,rot=.785)
  for i in [-1,0,1]:
   t=m.sub(.642*i,-.12+.21*abs(i),0,-i*.58)
   disk(t,0,0,.021,.137,.021,iron,10)
   t.rod((0,0,0),(0,0,.57),.019,brass)
   t.b(0,0,.49,.477,.048,.337,iron)
   t.b(0,.037,.337,.49,.093,.026,brass)
   for s in [-1,1]:
    t.b(s*.105,.029,.499,.203,.013,.289,ivory)
    for j in range(5):t.b(s*.105,.037,.446+.022*j,.167,.005,.004,oak)
 elif k==12148:
  # Brought down from the rafters, with a dusty rim and a folded blanket.
  for x in [-.492,.492]:
   curve(q,(x,-.373,.124),(x,0,-.049),(x,.373,.124),.036,wood,8)
   for s in [-1,1]:q.b(x,.21*s,.261,.055,.049,.437,oak)
  q.b(0,0,.117,1.068,.454,.062,wood)
  for s in [-1,1]:
   q.b(0,s*.21,.464,1.073,.053,.053,'b79a72')
   for j in range(8):q.b((j-3.5)*.115,s*.21,.294,.022,.026,.33,oak)
   q.b(s*.49,0,.316,.046,.41,.375,oak)
  f.ball(-.297,0,.225,.15,ivory,1.31,.55)
  f.b(.17,0,.224,.554,.358,.164,sea)
  for j in range(4):f.b(.16+.078*j,0,.311,.023,.356,.011,ivory)
 elif k==12149:
  q.rod((-.25,0,.005),(-.25,0,.57),.285,'b9874d',.403,18)
  disk(q,-.25,0,.575,.363,.014,'754929',18)
  for i in range(15):
   a=tau*i/15
   q.rod((-.25+.286*cos(a),.286*sin(a),.005),(-.25+.402*cos(a),.402*sin(a),.61),.015,straw,n=4)
  for i in range(6):ring(q,-.25,0,.093*i+.06,.301+.019*i,straw,.013,16)
  curve(q,(-.628,0,.568),(-.25,0,1.42),(.128,0,.568),.026,oak)
  for j in range(8):
   a=j*.88
   q.b(.562+.163*cos(a),.164*sin(a),.007+.004*j,.26,.021,.008,sage,rot=a)
 elif k==12150:
  q.b(0,0,.02,.028,d*.95,.04,tar)
  for i in range(3):
   y=(i-1)*.219
   q.rod((-.786,y,.005),(-.786,y,.164),.057,wood,.075,10)
   disk(q,-.786,y,.168,.055,.01,tar,10)
   line(m,[(-.775,y,.045),(-.48,y,.026),(-.25,y,.102)],.022,iron,5)
  f.b(.579,.046,.012,.616,.511,.021,ivory,rot=-.093)
  for i in range(7):
   t=paint.sub(.409+i*.062,.046,.04,.14*sin(i))
   t.rod((0,-.151,0),(0,.148,0),.013,[brick,honey,sage][i%3],n=5)
   t.rod((0,.148,0),(0,.192,0),.013,oak,.001,5)
 elif k==12151:
  runner(q,1.69,.686)
  for j in range(4):
   x=(j-1.5)*.392
   disk(ceramic,x,.016,.03,.132,.017,ivory,12)
   mug(q,x,.016,[sea,brick,honey,sage][j],j==2,.03)
 elif k==12152:
  stand(q,1.81,1.27)
  for i in range(5):
   t=m.sub((i-2)*.336,-.18)
   z=1.11-.064*(i%3)
   wire(t,(0,0,z),(0,0,1.252),.007,tar)
   t.rod((0,0,z-.057),(0,0,z),.138,[teal,brick,brass][i%3],.055,10)
   for j in range(2+i%3):
    x=(j-(1+i%3)/2)*.069
    wire(t,(x,0,z-.042),(x,0,z-.165),.004,wood)
    t.rod((x,0,z-.165),(x,0,z-.514+.038*j),.014,brass,n=5)
   wire(t,(0,.04,z),(0,.04,.284),.004,wood)
   t.b(0,.04,.256,.064,.012,.128,ivory)
  for i in range(4):m.b(.162+i*.077,.178,.018,.027,.32-.035*i,.033,brass)
 elif k==12153:
  for i in range(4):
   x=(i-1.5)*.503
   t=.429+.044*(i%3)
   lathe(ceramic,x,0,0,[(0,.119),(.157,.197),(t-.095,.184),(t,.143)],[brick,teal,ink,wood][i],12)
   q.rod((x,0,t),(x,0,t+.035),.24,straw,.126,14)
   q.rod((x,0,t+.035),(x,0,t+.163),.125,straw,.082,12)
   disk(f,x,0,t+.073,.125,.029,brick if i%2 else teal,12)
 elif k==12154:
  f.ball(-.14,0,.099,.762,'b87a50',.486,.129,12)
  for i in range(16):
   a=tau*i/16
   f.ball(-.14+.694*cos(a),.311*sin(a),.178,.132,c if i%4 else linen,.81,1.19)
  f.ball(-.125,0,.159,.517,linen,.39,.13)
  t=ceramic.sub(.011,0,.251,.313)
  t.b(0,0,0,.318,.055,.047,ivory)
  for s in [-1,1]:
   for j in [-1,1]:t.ball(.145*s,.028*j,0,.047,ivory)
  ceramic.rod((.871,0,0),(.871,0,.115),.109,brick,.139,10)
  disk(ceramic,.871,0,.117,.12,.01,'7c4839',10)
 elif k==12155:
  q.b(0,-.156,.434,1.945,.395,.861,tar)
  q.b(0,.115,.086,1.998,.282,.141,wood)
  q.b(0,-.156,.883,2.039,.443,.049,wood)
  for j in range(24):
   x=(j-11.5)*.077
   if j not in [3,14]:paint.b(x,.147,.179,.073,.215,.048,ivory)
   if j%7 not in (2,6) and j<23:paint.b(x+.039,.103,.223,.032,.117,.045,'241b1a')
  for i in range(4):ring(q,.562+.054*i,-.146+.029*sin(i*3),.911,.081,'75462f',.005)
  mug(q,-.737,-.121,sea,z=.91)
 elif k==12156:
  for s in [-1,1]:
   q.b(.92*s,0,.337,.068,.403,.674,wood)
   for z in [.112,.606]:q.b(0,.178*s,z,1.861,.044,.072,oak)
  for j in range(5):
   x=(j-2)*.351
   lathe(m,x,0,0,[(0,.105),(.077,.136),(.733,.136),(.819,.098),(.862,.043)],sea if j!=1 else honey,12)
   disk(m,x,0,.753,.138,.067,ivory,12)
   disk(m,x,0,.936,.047,.089,brass,8)
   m.b(x,0,.945,.149,.038,.025,iron)
   curve(m,(x,.027,.89),(x+.214,.099,.83),(x+.112,.186,.38),.013,iron,6)
 elif k==12158:
  runner(q,1.925,.731)
  for i in range(5):
   t=q.sub((i%2-.5)*.768 if i<4 else .017,0,.018+.337*(i//2),.033*sin(i*2))
   for j in range(6):
    x=(j-2.5)*.136
    line(t,[(x,-.311,0),(x,-.265,.232),(x,0,.335),(x,.265,.232),(x,.311,0)],.012,oak,4)
   for y,z in [(-.304,.02),(-.26,.22),(0,.331),(.26,.22),(.304,.02)]:t.b(0,y,z,.707,.021,.019,wood)
   t.ball(.097,0,.214,.093,coral,1,.71)
  for j in range(5):disk(q,.866,.239-.117*j,.014,.014,.005,tar,6)
 elif k==12159:
  f.b(0,0,.011,1.796,.753,.021,'82b8b2')
  for i in range(4):
   x=-.638+.373*i;y=.139*sin(i*2.4)
   for j in range(3):f.ball(x,y,.023+.003*j,.187-.036*j,['5c9c9b','d5cc93','7d9254'][j],.8,.019,8)
  line(f,[(-.843,.237,.041),(-.462,-.181,.041),(.056,.029,.041),(.498,-.187,.041),(.765,.132,.041)],.005,brick,4)
  disk(m,.715,.212,.073,.108,.051,brass,14)
  disk(m,.715,.212,.075,.088,.006,ivory,14)
  m.tri((.687,.205,.079),(.742,.211,.079),(.749,.287,.079),brick)
  for s in [-1,1]:
   x=.937*s
   q.rod((x,-.257,0),(x,-.257,.512),.011,oak)
   f.tri((x,-.257,.497),(x,-.257,.313),(x-.232*s,-.257,.388),brick if s<0 else ivory)
 elif k==12160:
  q.b(-.442,-.069,.473,.842,.513,.946,wood)
  for j in range(12):
   z=.044+.078*j
   y=.208 if j!=6 else .337
   q.b(-.442,y,z,.788,.047,.069,shade(oak,.92+.054*(j%3)))
   disk(m,-.443,y+.033,z+.015,.019,.031,brass,6)
  q.b(-.442,.259,.483,.77,.137,.019,tar)
  for j in range(5):ceramic.ball(-.741+.15*j,.249,.516,.045,pearl,.87,.61)
  q.b(.249,-.124,.039,.553,.31,.076,oak)
  for j in range(3):scallop(ceramic,.067+.183*j,-.179,.079,.09,pearl,.07,.27)
  disk(layer(q,'mirror'),.36,.191,.039,.108,.017,'93c4c0',16)
  ring(m,.36,.191,.037,.116,brass,.011,16)
  wire(q,(.477,.191,.031),(.739,.11,.025),.026,tar)
  q.ball(.728,.301,.005,.101,'916344',.59,.032)
 elif k==12161:
  # The place settings are parked at the ends outside the playing area.
  for s in [-1,1]:
   paint.b(0,s*.412,.005,w*.965,.013,.009,ivory)
   x=s*.821
   disk(ceramic,x,.02,.027,.159,.022,ivory,14)
   disk(ceramic,x,.02,.031,.12,.006,'c7dfcf',12)
   mug(q,x,-.252,sea if s>0 else brick)
  return False
 elif k==12162:
  for s in [-1,1]:
   for t in [-1,1]:
    q.rod((s*.743,t*.392,.008),(s*.743,-t*.054,.951),.017,oak,n=6)
   rows=[]
   for i in range(13):
    x=(i-6)*.13;drop=.062*cos(x*2)
    rows.append([(x,s*.382*u,(.853-drop)*(1-u)+.013*sin(i*2)*u+.024) for u in [0,.52,.935,1]])
   skin(f,rows,lambda i,j:teal if j==3 or i in [1,10] else linen,False)
  q.rod((-.79,0,.893),(.79,0,.893),.024,wood)
  f.ball(-.427,0,.104,.192,sea,1.35,.53)
  points=[((i-5)*.149,.026,.806-.238*sin(i*pi/10))for i in range(11)]
  line(m,points,.006,iron,4)
  for i,pt in enumerate(points):layer(q,'lit').ball(*pt,.038,honey if i%2 else ivory)
 elif k==12163:
  stand(q,1.824,1.123)
  for i in range(6):
   x=(i-2.5)*.279;z=.717-.103*(i%3)
   wire(f,(x,-.175,z+.147),(x,-.175,1.122),.008,straw)
   f.ball(x,-.175,z,.127,linen if i%2 else ivory,.97,1.31)
   f.rod((x,-.175,z+.073),(x,-.175,z+.217),.103,linen,.029,8)
   disk(f,x,-.175,z+.209,.044,.031,brick,8)
   ceramic.ball(x,-.16,.048,.121,'eac883',1,.391)
  disk(q,.642,.183,.327,.184,.057,oak,12)
  for i in range(3):
   a=i*tau/3
   q.rod((.642+.147*cos(a),.183+.147*sin(a),.006),(.642+.111*cos(a),.183+.111*sin(a),.304),.022,wood)
 elif k==12164:
  for i in [-1,0,1]:
   t=m.sub(.605*i,-.16)
   t.rod((0,0,0),(0,0,.068),.161,iron,.121,10)
   t.rod((0,0,.065),(0,0,.17),.106,brass,.064,10)
   layer(t,'lit' if i!=0 else 'ceramic').ball(0,0,.277,.132,'ffcb76' if i!=0 else '736052',1,1.24,8)
   t.rod((0,0,.397),(0,0,.474),.145,iron,.074,10)
   arc(t,0,0,.468,.107,brass,.009,True,8,0,pi)
  f.ball(.003,.204,.071,.368,teal,.456,.185)
  for s in [-1,1]:f.ball(.082*s,.191,.126,.093,ink,.61,.12)
 elif k==12165:
  stand(q,1.792,1.213)
  for i in range(6):
   x=(i-2.5)*.282
   for j in range(4):
    a=j*1.94+i
    end=(x+.068*cos(a),-.185+.078*sin(a),.733+.12*sin(a))
    wire(q,(x,-.18,1.215),end,.007,sage)
    f.ball(*end,.047,[sage,'788f47','8c9d56'][i%3],.7,2.16)
   disk(f,x,-.18,1.083,.051,.034,brick,8)
  stone=layer(q,'stone')
  stone.b(0,0,.029,1.865,.735,.057,'91877a')
  lathe(stone,-.279,.002,.057,[(0,.119),(.051,.178),(.219,.237),(.224,.203),(.07,.102)],'737879',14)
  stone.rod((-.274,0,.179),(-.017,.082,.544),.071,'a9a695',.048,9)
  for i in range(7):leaf(f,.401,.02,.062,i*.898,.235,.054,sage,.05)
 elif k==12166:
  for s in [-1,1]:
   t=paint.sub(s*w*.25,0)
   t.b(0,0,.021,w*.5-.011,d-.013,.042,teal if s<0 else brick)
   for j in range(4):
    x=.264*(j%2*2-1);y=.203*(-1 if j<2 else 1)
    disk(layer(t,'ceramic'),x,y,.068,.126,.023,ivory,12)
    mug(t,x+.163,y,honey if s<0 else sea,z=.043)
 elif k==12168:
  # A reversed diamond left in the weft and two shuttles on the near lip.
  for i in range(5):
   for j in range(3):
    f.b(-.692+i*.061,.091+j*.08,.019,.06,.079,.009,brick if abs(i-2)+abs(j-1)==1 else honey)
  for s in [-1,1]:
   a=q.sub(.42*s,.277,.028,.153*s)
   a.ball(0,0,.033,.202,wood,.273,.161)
   layer(a,'cloth').ball(0,0,.057,.118,brick if s==1 else teal,.338,.24)
  return False
 else:return False
 return True
