import sys,os,random,math;from kit2 import *
O=sys.argv[1];os.makedirs(O,exist_ok=True)
def star():
  L=Lamp()
  back=[(0,0,-.02),(0,1.15,-.105),(0,2.3,-.20),(0,3.35,-.10),(0,4.12,.27),(0,4.60,.82),(0,4.74,1.42)]
  front=[(0,0,.02),(0,.95,.10),(0,1.9,.195),(0,2.8,.285),(0,3.55,.325),(0,4.14,.292)]
  for pts,sg,w0,w1,w2 in((back,1,.13,.21,.035),(front,-1,.13,.18,.03)):
    c=lambda t,p=pts:spline(p,t)
    def fr(t):
      d=norm(sub(c(min(t+.01,1)),c(max(t-.01,0))));n=[0,-d[2]*sg,d[1]*sg];return n  # towards the opening
    W=lambda t:(w0+(w1-w0)*min(1,t/.35)**.8 if t<.35 else w1+(w2-w1)*((t-.35)/.65)**1.5)/2
    T=(lambda v:.045+.075*sin(pi*min(1,v*1.02))**1.1*(1-.25*v)) if sg>0 else (lambda v:.006+.034*(1-v)+.055*sin(pi*v))
    def outer(u,v):
      x=(u*2-1);n=fr(v);return add(add(c(v),[x*W(v),0,0]),mul(n,-T(v)*(1-abs(x)**2.4)))
    def inner(u,v):x=(u*2-1);return add(add(c(v),[x*W(v),0,0]),mul(fr(v),.0015))
    def strip(u,v):x=(u*2-1)*.17;t=.05+v*.94;return add(add(c(t),[x*W(t),0,0]),mul(fr(t),.006))
    back=lambda u,v:min(1,max(0,(v-.22)/.22))*(.17+.52*(1-abs(u*2-1))**1.2)  # the seam lights the back of the metal at night (2 Jan 2027, afternoon)
    L.surf('金属',outer,12,44,back if sg>0 else (lambda u,v:.45*(1-abs(u*2-1))*min(1,v*2)),flip=sg>0);L.surf('金属',inner,4,44,lambda u,v:(.20+.50*(1-abs(u*2-1))**1.4)*min(1,v*4),flip=sg<0);L.surf('光_白',strip,3,44,flip=sg<0)
    if sg>0: # a fine line down the back as well, so that the lamp is a lamp from behind (2 Jan 2027)
      def spine(u,v):x=(u*2-1)*.20;t=.30+.67*v;return add(add(c(t),[x*W(t),0,0]),mul(fr(t),-T(t)-.003))
      L.surf('光_背',spine,2,36)
  L.lathe('金属',[(.17,0),(.17,.022),(.10,.05),(.075,.13),(0,.14)],28)
  L.light([0,4.3,1.0],'ffeacb',3.0,9);L.light([0,2.0,.1],'ffeacb',1.0,5);return L
def port():
  L=Lamp()
  L.lathe('石',[(.245,0),(.245,.10),(.215,.16),(.215,.34),(.19,.40),(0,.40)],8)
  L.lathe('铁',[(.17,.40),(.175,.46),(.135,.54),(.115,.66),(.138,.74),(.150,.80),(.12,.86),(.095,.93)],24,sm=26)
  L.lathe('铁',[(.088,.92),(.058,2.72)],40,rib=.07,ribs=10)
  L.lathe('铜',[(.066,2.70),(.092,2.73),(.092,2.76),(.066,2.80)],24,sm=8,G=lambda y:.12)
  L.lathe('铜',[(.137,.735),(.158,.76),(.158,.80),(.137,.825)],24,sm=8)
  L.lathe('铁',[(.06,2.78),(.10,2.90),(.12,3.0),(.075,3.10),(.05,3.22),(.042,3.44)],24,sm=22,G=lambda y:max(0,(y-2.8))*.5)
  def bud(x,y,z,k):
    a=(x,y,z);g=lambda yy:max(0,1-abs(yy)/(.22*k))*.9
    L.lathe('铜',[(.02*k,-.10*k),(.05*k,-.05*k),(.085*k,.0),(.10*k,.035*k)],20,a,sm=10,G=lambda yy:.5+3*yy)
    L.lathe('光_玻璃',[(.075*k,.0),(.135*k,.10*k),(.158*k,.24*k),(.140*k,.40*k),(.112*k,.52*k),(.094*k,.60*k),(.100*k,.665*k)],80,a,rib=.035,ribs=16,sm=26,lip=.055*k)
    L.lathe('光_芯',[(.0,.05*k),(.045*k,.12*k),(.052*k,.24*k),(.03*k,.36*k),(0,.42*k)],14,a,sm=12)
    for i in range(5): # leaves that hold the glass
      t=2*pi*i/5+.3
      def leaf(u,v,t=t):
        r=spline([(.085,.005),(.143,.09),(.168,.19),(.180,.28)],v);b=t+(u*2-1)*.30*(1-v)**.6*(.55+v*1.1);q=r[0]*k+.004
        return[x+q*sin(b),y+r[1]*k,z+q*cos(b)]
      L.surf('铜',leaf,4,8,lambda u,v:.55+.35*v)
  bud(0,3.46,0,1.12);R=.43
  for i in range(3):
    t=2*pi*i/3+pi/6;s,c=sin(t),cos(t)
    L.tube('铁',[(.05*s,2.98,.05*c),(.20*s,2.80,.20*c),(.37*s,2.84,.37*c),(.455*s,3.0,.455*c),(R*s,3.12,R*c)],.030,.019,18,8,G=lambda y:max(0,y-2.85)*2)
    L.tube('铁',[(.06*s,3.14,.06*c),(.17*s,3.13,.17*c),(.235*s,3.05,.235*c),(.21*s,2.965,.21*c),(.155*s,2.985,.155*c),(.16*s,3.035,.16*c)],.014,.008,18,6,G=lambda y:.3)
    bud(R*s,3.20,R*c,.86)
  L.light([0,3.7,0],'ffc98a',2.4,10);L.light([0,3.2,.45],'ffd9a6',1.0,6);return L
def maple():
  L=Lamp();H0,H1=.40,2.80
  L.lathe('石',[(.225,0),(.225,.12),(.185,.17),(.185,.24),(0,.24)],6)
  def R(y):
    t=(y-H0)/(H1-H0);return .160-.115*t+.095*t*t
  hexp=lambda y,a,k=1.:[R(y)*k*sin(a),y,R(y)*k*cos(a)]
  def ring(y,h,k,G):
    L.lathe('木',[(R(y)*k-.03,y),(R(y)*k,y),(R(y)*k,y+h),(R(y)*k-.03,y+h)],6,G=lambda q:G)
  ring(.24,.16,1.13,.05);RL,RH=.74,2.30;ring(RL,.022,1.03,.6);ring(RH,.022,1.03,.6);ring(H1-.02,.07,1.12,.6)
  for i in range(6):
    a=2*pi*i/6;b=2*pi*(i+1)/6
    def bar(P,w,d,yaw,G,nv=1):
      dirx=[cos(yaw),0,-sin(yaw)];dz=[sin(yaw),0,cos(yaw)]
      q=[(-w,d),(w,d),(w,-d),(-w,-d)]
      for m in range(4):
        x0,z0=q[m];x1,z1=q[(m+1)%4]
        def F(u,v):
          c=P(v);x=x0+(x1-x0)*u;z=z0+(z1-z0)*u;return[c[k]+dirx[k]*x+dz[k]*z for k in range(3)]
        L.surf('木',F,1,nv,lambda u,v:G if z0<0 or z1<0 else G*.25)
    bar(lambda v:hexp(.38+(H1-.38)*v,a,1.04),.013,.013,a,.7,10)
    ym=(a+b)/2
    n=5
    for k in range(1,n):
      f=k/n
      def at(y,f=f):p,q=hexp(y,a),hexp(y,b);return[p[m]+(q[m]-p[m])*f for m in range(3)]
      # the middle slats stop short, so the leaves on the paper can be seen
      for y0,y1 in(((H0,RL),(RH,H1)) if k in(2,3) else((H0,H1),)):bar(lambda v,y0=y0,y1=y1:at(y0+(y1-y0)*v),(.0036),.009,ym,.8,8)
    def paper(u,v):
      y=H0+(H1-H0)*v;p,q=hexp(y,a,.93),hexp(y,b,.93);return[p[k]+(q[k]-p[k])*u for k in range(3)]
    L.surf('光_纸',paper,1,14)
    def roof(sgn):
      prof=[(.105,3.03),(.165,2.985),(.265,2.938),(.385,2.925)] 
      def F(u,v):
        r,y=spline(prof,v);t=abs(u*2-1);y+=.042*v**3*t**3;r*=1+.03*v*t
        if sgn<0:y-=.022+.012*(1-v)
        p=[r*sin(a),y,r*cos(a)];q=[r*sin(b),y,r*cos(b)];return[p[k]+(q[k]-p[k])*u for k in range(3)]
      return F
    L.surf('瓦',roof(1),6,8);L.surf('木',roof(-1),6,8,lambda u,v:.95-.75*v,flip=True)
    def edge(u,v):p,q=roof(1)(u,1),roof(-1)(u,1);return[p[k]+(q[k]-p[k])*v for k in range(3)]
    L.surf('木',edge,6,1,lambda u,v:.1,flip=True)
  L.lathe('瓦',[(.11,3.025),(.095,3.065),(.045,3.09),(.027,3.115),(.040,3.15),(.028,3.19),(0,3.21)],18,sm=20)
  L.lathe('木',[(.075,2.82),(.075,3.0)],6,G=lambda y:.6)
  L.light([0,1.75,0],'ffbd74',2.6,9);return L
def rock():
  # one sheet of clay rolled up while soft, standing on a foot of the local stone
  L=Lamp();T=1.55;B=.30;S=2.42;R0=random.Random(5);ph=[R0.random()*6 for _ in range(9)]
  wav=lambda x,k:sin(x*k+ph[k%9])*.6+sin(x*k*2.3+ph[(k+3)%9])*.4
  def rad(q):return .064+.160*q**.95
  def top(q):return (S-1.86*q**1.05)*(1-.14*max(0,1-q/.10)**2)+.014*wav(q*6,4)+.003*wav(q*6,13)  # a hand-torn rim, not cut
  def pt(q,y,off):
    h=y/S;w=y/top(q);f=.92-.17*sin(pi*min(1,w*1.05))+.03*sin(4*h+3*q);a=.55+2*pi*T*(q-1)
    r=rad(q)*f+off+(.050+.075*q)*w**4
    r+=.035*q*max(0,1-(1-q)/.10)**2*(.4+h)+.006*wav(a+3*h,3)+.0022*sin(w*23+2.2*sin(a*.9+ph[1])+1.3*sin(w*9+ph[4]))+.002*wav(y*5+a,4)
    lean=.10*h*h;return[r*sin(a)+lean,y+B,r*cos(a)]
  def th(q,y):return (.022+.005*wav(q*7+y*2,5))*min(1,q/.05+.15)*min(1,(1-q)/.05+.15)
  def F(u,v):
    q=u;H=top(q);t=th(q,H)
    if v<.44:y=H*(v/.44);return pt(q,y,th(q,y))
    if v>.56:y=H*((1-v)/.44);return pt(q,y,-th(q,y))
    a=pi*(v-.44)/.12;return pt(q,H+t*.9*sin(a),t*cos(a))
  def G(u,v):
    q=u;y=F(u,v)[1]-B;h=y/S
    side=min(1,max(0,(v-.44)/.12))
    inn=(1.02-.26*q)*(.50+.50*math.exp(-((h-.22)/.50)**2)+.10*max(0,h-.6))
    k=min(1,max(0,((1-1/T)-q)/.10+.5));k=k*k*(3-2*k)
    cov=.060*(1-.5*h)+k*.20*math.exp(-((h-.18)/.42)**2)
    thin=max(0,1-(th(q,max(y,0))-.016)/.010)*.10*math.exp(-abs(v-.44)/.05)      # light comes through where the wall is thin, near the rim
    return(inn*side+cov*(1-side)+thin,q,max(0,y)/top(q))
  L.surf('陶',F,132,96,G,flip=True)
  # five narrow cuts that climb with the roll, amber glass set in them: some light on every side (2 Jan 2027)
  for q0,fr,hh in((.27,.76,.17),(.42,.74,.19),(.56,.68,.18),(.70,.62,.16),(.85,.55,.13)):
    def cut(x,s,o,q0=q0,fr=fr,hh=hh):
      q=q0+.016*s+x*.024*max(0,1-s*s)**.75*(1+.25*s);y=top(q0)*fr+hh*s;return pt(q,y,th(q,y)+o)
    L.surf('光_缝',lambda u,v:cut(u*2-1,v*2-1,.0025),4,18,lambda u,v:v)
    for sg in(-1,1):L.tube('陶',[cut(sg,-1+2*k/10,.002) for k in range(11)],.0065,.0065,20,6,G=lambda y:.30)
  L.lathe('石',[(.235,0),(.235,.03),(.226,.25),(.212,.295),(0,.30)],9)
  L.lathe('光_槽',[(.055,.302),(.05,.33),(0,.332)],14)
  L.light([.16,1.35,.55],'ffa85c',1.7,9);L.light([.10,2.75,.10],'ffb066',2.0,11);return L
def clip(L):  # nothing goes into the wall
  for P,*_ in L.m.values():
    for p in P:p[2]=max(p[2],.004)
  return L
def star_w():
  L=Lamp();pts=[(0,-.62,.03),(0,-.30,.045),(0,.02,.085),(0,.28,.17),(0,.44,.32)]
  c=lambda t:spline(pts,t)
  def nr(t):d=norm(sub(c(min(t+.01,1)),c(max(t-.01,0))));return[0,d[2],-d[1]]   # to the wall
  W=lambda t:(.03+.10*sin(pi*min(1,t*.9+.08))**.8)/2
  L.surf('金属',lambda u,v:add(add(c(v),[(u*2-1)*W(v),0,0]),mul(nr(v),-.030*sin(pi*v)*(1-abs(u*2-1)**2.4))),10,30,flip=False)
  L.surf('金属',lambda u,v:add(add(c(v),[(u*2-1)*W(v),0,0]),mul(nr(v),.0015)),4,30,lambda u,v:.4*min(1,v*5),flip=True)
  L.surf('光_白',lambda u,v:add(add(c(.12+.85*v),[(u*2-1)*W(.12+.85*v)*.3,0,0]),mul(nr(.12+.85*v),.006)),3,30,flip=True)
  L.slab('金属',(0,-.36,.012),(.07,.34,.024));L.light([0,.20,.40],'ffeacb',.75,7);return clip(L)
def bud1(L,x,y,z,k):
  a=(x,y,z)
  L.lathe('铜',[(.02*k,-.10*k),(.05*k,-.05*k),(.085*k,.0),(.10*k,.035*k)],20,a,sm=10,G=lambda yy:.5+3*yy)
  L.lathe('光_玻璃',[(.075*k,.0),(.135*k,.10*k),(.158*k,.24*k),(.140*k,.40*k),(.112*k,.52*k),(.094*k,.60*k),(.100*k,.665*k)],80,a,rib=.035,ribs=16,sm=26,lip=.055*k)
  L.lathe('光_芯',[(.0,.05*k),(.045*k,.12*k),(.052*k,.24*k),(.03*k,.36*k),(0,.42*k)],14,a,sm=12)
  for i in range(5):
    t=2*pi*i/5+.3
    def leaf(u,v,t=t):
      r=spline([(.085,.005),(.143,.09),(.168,.19),(.180,.28)],v);b=t+(u*2-1)*.30*(1-v)**.6*(.55+v*1.1);q=r[0]*k+.004
      return[x+q*sin(b),y+r[1]*k,z+q*cos(b)]
    L.surf('铜',leaf,4,8,lambda u,v:.55+.35*v)
def port_w():
  L=Lamp()
  L.tube('铁',[(0,-.30,.02),(0,-.36,.12),(0,-.30,.235),(0,-.14,.235),(0,-.06,.225)],.024,.016,18,8,G=lambda y:.25)
  L.tube('铁',[(0,-.10,.02),(0,-.15,.10),(0,-.235,.115),(0,-.245,.06),(0,-.20,.055)],.012,.007,16,6,G=lambda y:.3)
  L.lathe('铜',[(.0,-.42),(.03,-.40),(.045,-.36)],16,(0,0,.03));L.slab('铁',(0,-.20,.012),(.11,.46,.024));bud1(L,0,.03,.225,.92)
  L.light([0,.30,.50],'ffc98a',.95,7);return clip(L)
def maple_w():
  L=Lamp();w,d,h=.30,.15,.92
  def q(mat,a,b,c,e,G=None):L.surf(mat,lambda u,v:[a[k]+(b[k]-a[k])*u+(e[k]-a[k])*v for k in range(3)],1,8,G)
  X=w/2-.01;D=d-.012
  q('光_纸',(-X,-h/2,D),(X,-h/2,D),0,(-X,h/2,D));q('光_纸',(X,-h/2,D),(X,-h/2,0),0,(X,h/2,D));q('光_纸',(-X,-h/2,0),(-X,-h/2,D),0,(-X,h/2,0))
  for x in(-w/2,w/2):L.slab('木',(x,0,d),(.026,h+.03,.026),0,.4)
  for x in(-.10,-.05,0,.05,.10):
    for y0,y1 in((-h/2,-h/2+.20),(h/2-.20,h/2)):L.slab('木',(x,(y0+y1)/2,d),(.009,y1-y0,.018),0,.7)
  for sx in(-1,1):
    for z in(.05,.10):L.slab('木',(sx*w/2,0,z),(.018,h,.009),0,.7)
  for y in(-h/2,-h/2+.20,h/2-.20,h/2):L.slab('木',(0,y,d/2+.004),(w+.034,.026 if abs(y)>.4 else .016,d+.024),0,.35)
  def roof(u,v):x=(u*2-1);return[x*(w/2+.02+.07*v),h/2+.13-.10*v**.8+.022*abs(x)**3*v,.0+.255*v]
  L.surf('瓦',roof,10,8);L.surf('木',lambda u,v:add(roof(u,v),[0,-.018,0]),10,8,lambda u,v:.8-.6*v,flip=True)
  L.light([0,-.1,.46],'ffbd74',1.0,6);return clip(L)
def rock_w():
  L=Lamp()
  wav=lambda x,k:sin(x*k+1.3)*.6+sin(x*k*2.3+.4)*.4
  def pt(a,v,o):   # half a rolled sheet, leaning on the wall, open to the top; the rim runs down to one side
    H=.66-.34*a;y=-.34+H*v*1.05;r=.045+.125*v**.8+.030*v**5+o+.003*wav(a*5,3);t=pi*(a*1.02-.51)
    return[r*1.12*sin(t),y+.008*wav(a*6,4)*v,.012+r*cos(t)]
  def F(u,v):
    if v<.46:return pt(u,v/.46,.009)
    if v>.54:return pt(u,(1-v)/.46,-.009)
    b=pi*(v-.46)/.08;p=pt(u,1,.009*cos(b));p[1]+=.009*sin(b);return p
  L.surf('陶',F,48,60,lambda u,v:((1. if v>.5 else 0)*(.55+.45*min(1,(1-v)/.46))+.62*(1 if v<.46 else 0)*(.45+.55*min(1,v/.46))+.10*math.exp(-abs(v-.46)/.05),u*.35,(v/.46 if v<.5 else (1-v)/.46)*.5),flip=True)
  L.lathe('光_槽',[(.03,-.27),(.028,-.25),(0,-.249)],12,(0,0,.06));L.slab('石',(0,-.36,.05),(.13,.05,.10))
  L.light([0,.50,.34],'ffb066',.9,7);return clip(L)
for n,f in(('星川_墙上',star_w),('灯河港_墙上',port_w),('枫林城_巷子檐下',maple_w),('红岩村_墙上',rock_w),('星川_步行街',star),('灯河港_街上',port),('枫林城_大街',maple),('红岩村_路边',rock)):
  if os.environ.get('ONLY') and n not in os.environ['ONLY'].split(','):continue
  print(n,f().save(f'{O}/{n}.glb'))
