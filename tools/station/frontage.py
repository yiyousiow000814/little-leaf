"""Street furniture at pavement level. The door width and shop floor stay unchanged."""
def frontage(p,num,put):
 f=p['depth']*.5
 dx=p['door']
 ink=styles[num][1]
 p['open_shop']=num not in (1,10,16,23,25,28,30,89)
 p['outside']=[]
 def level(x,v):
  return H(X+C*x-S*(f+v))+.135-H0
 def pad(x,v,w,d):
  assert abs(x-dx)>w*.5+1.81,(num,x)
  assert abs(x)+w*.5<p['width']/2-.15,(num,x)
  high=max(level(x+a*w*.5,v+b*d*.5) for a in [-1,1] for b in [-1,1])
  bottom=min(level(x+a*w*.5,v+b*d*.5) for a in [-1,1] for b in [-1,1])-.057
  block(x,f+v,(bottom+high)*.5,w,d,high-bottom+.025,'987354')
  block(x,f+v,high+.048,w+.035,d+.024,.084,'d9ae7e')
  p['outside'].append([x,f+v,w,d])
  return high+.091
 def show(key,x,v=.81,scale=1,turn=0):
  w,d,h=sizes[key]
  w,d=(w*abs(cos(turn))+d*abs(sin(turn)))*scale,(d*abs(cos(turn))+w*abs(sin(turn)))*scale
  z=pad(x,v,w+.055,d+.05)
  put(key,x,f+v,z,turn,scale)
  return z
 def terrace(x,cake=True):
  z=pad(x,.991,3.831,1.493)
  put('round',x,f+.991,z,0,.816)
  put('cake' if cake else 'bread',x-.181,f+1.008,z+.71,0,.945)
  for s in [-1,1]:
   put('oak_chair',x+s*1.284,f+1.003,z,s*pi*.5,1.49)
   pole(x+.309,f+.987+s*.199,z+.711,.086,.183,iv,.118,16)
   pole(x+.309,f+.987+s*.199,z+.895,.089,.004,'59362a',None,16)
 def mail(x):
  z=pad(x,.802,.963,.985);y=f+.802
  for u,r,h,c in [(.0,.45,.128,'553b37'),(.127,.398,1.606,'b03829'),(1.731,.45,.115,'8a3222'),(1.859,.422,.078,'d29547')]:
   pole(x,y,z+u,r,h,c,None,20)
  orb(x,y,z+1.929,.448,'aa3421',1,.435,18)
  block(x,y+.393,z+1.536,.56,.137,.211,'df9b55')
  block(x,y+.473,z+1.524,.489,.045,.106,'512e24')
  block(x,y+.394,z+.932,.423,.087,.308,iv)
  for s in [-1,1]:beam((x+.203*s,y+.45,z+1.079),(x,y+.45,z+.92),.014,'a43827')
 def market(x,goods):
  z=pad(x,.836,2.88,1.162);y=f+.836
  for t in [-1,1]:
   for j in [-1,1]:pole(x+t*1.243,y+j*.425,z,.065,.885,'784532')
   block(x,y+t*.477,z+.749,2.63,.069,.218,'965635')
  for j in range(6):block(x,y+(j-2.5)*.18,z+.871,2.788,.175,.107,'bf8950')
  for j in range(-2,3):
   if goods=='tea':
    u=x+j*.479
    pole(u,y,z+.921,.183,.498,['6b8050','8e5737','41655c'][j%3],None,12)
    pole(u,y,z+1.41,.19,.055,gold,None,12)
    disc(u,y+.183,z+1.177,.112,iv)
   elif goods=='books':
    for r in range(3+j%3):block(x+j*.496,y,z+.964+r*.077,.416,.573,.074,['aa5640','8ea674','f4be66','468087'][r%4],0,.076*j*r)
   else:
    for k in [-1,1]:put('cake' if j==1 else 'bread',x+j*.521,y+.256*k,z+.927,0,.949)
 def flowers(x):
  z=pad(x,.951,3.599,1.359)
  block(x,f+.602,z+.275,3.483,.573,.55,'a06a46')
  for j in [-2,-1,0,1,2]:
   put('flowerpot',x+.664*j,f+1.281,z,j,.692)
   put('flowerpot',x+.654*j,f+.618,z+.556,j,.81)
 def pennants(x,v,n,col):
  ps=[]
  for j in range(n+1):
   u=x+(j-n*.5)*.463;ht=2.562-.263*sin(pi*j/n)
   ps.append((u,f+v,ht))
   if j:
    a,b,c=ps[-2]
    tri(point(a,b,c),point(u,b,ht),point(u-.23,b+.027,ht-.35),col[j%len(col)])
  strand(ps,.021,wood)
  for u,y,z in [ps[0],ps[-1]]:beam((u,f,z+.148),(u,y,z),.035,wood)
 if num==1:
  show('sofa',-5.1);show('oak_plant',-7.311,1.,1.35)
 elif num==2:
  show('cabinet',-4.261,.637,.932);market(4.32,'books')
 elif num==3:
  terrace(5.47,False);terrace(-5.47);show('oak_plant',8.47,.861,1.46)
 elif num==4:
  for j in range(4):show('vase',3.189+j*1.422,.86,[1.038,.654,.876,.547][j])
  show('vats',-4.77)
 elif num==5:
  mail(-2.897);show('post',5.675,.738,.894)
  z=pad(3.614,.751,1.323,.931)
  for k in range(3):put('parcel',3.577+.32*(k%2),f+.843,z+k*.353,.175*k,1.)
 elif num==6:
  market(4.66,'bread');market(7.628,'bread');show('vats',-6.5)
 elif num==7:
  market(-4.358,'books');show('desk',4.642,.89,.927)
 elif num==8:
  for j in [-1,1]:
   for k in range(4):put('vase',j*(3.323+k*1.526),f-.954,.432,0,.73+.111*(k%3))
 elif num==9:
  show('time',3.417,.79,1.02);show('time',4.792,.742,.814)
  block(-4.973,f+.202,1.651,5.106,.227,2.236,'774224')
  for k in range(3):clock(-3.32-1.649*k,f+.326,1.401+.536*sin(k*pi/2),.595)
 elif num==11:
  for x in [-8.3,-4.37,4.37,8.3]:flowers(x)
  for x in [-10.77,10.77]:show('oak_plant',x,.9,1.49)
 elif num==12:
  for x in [-10.775,-5.842,5.842,10.775]:terrace(x,x<0)
  for x in [-13.5,-3.023,3.023,13.5]:show('oak_plant',x,.828,1.32)
 elif num==13:
  show('sofa',-5.031,.938,1.086);show('cabinet',3.14,.644,.981)
  for j in range(3):show('oak_chair',5.33+1.26*j,.864,1.62,.203*j)
 elif num==14:
  for j in [-1,1]:show('loom',j*4.28,.847,1.02)
  pennants(4.25,.725,12,['d89078','fff4d6','a16079'])
 elif num==15:
  show('mannequin',-3.571,.909,1.118,.398)
  show('mannequin',-5.056,.84,.888,-.254)
  show('loom',4.87,.845,1.02)
 elif num==16:
  pennants(0,.88,14,['b55636','dda943','497376'])
  show('gallery',5.124,.524,.928)
 elif num==17:
  show('camera',-3.29,1.093,1.11,.145);show('gallery',4.867,.583,1.027);show('easel',-5.57,1.085,.931)
 elif num==18:show('piano',4.597,1.)
 elif num==19:
  show('sofa',-4.64,.834);show('oak_plant',-6.614,.853,1.17)
  put('barber',4.1,f-1.65,0,.328,1.269)
  for j in range(18):pole(2.635,f+.472,.537+j*.094,.194,.096,[iv,'c4504f',iv,'446987'][j%4],None,14)
  for z in [.509,2.271]:
   orb(2.635,f+.472,z,.218,gold)
   beam((2.635,f,z),(2.635,f+.472,z),.067,ink)
 elif num==20:
  for j in range(6):
   x=3.188+j*1.36;z=2.116+.324*cos(j*1.32)
   beam((x,f,2.817),(x,f+.768,2.817),.047,ink)
   beam((x,f+.768,2.817),(x,f+.768,z),.019,gold)
   lantern(x,f+.768,z)
 elif num==21:
  market(-4.773,'tea');show('vats',4.29);show('fruit',7.375)
 elif num==22:
  terrace(-8.59);show('fruit',5.53)
 elif num==23:
  put('piano',3.76,f-1.442,0,.072,1.3)
  show('sofa',-4.773)
 elif num==24:
  for j in range(4):show('easel',3.497+1.976*j,1.05,.993,.111*j)
 elif num==25:
  show('easel',-4.383,1.092,1.022);show('desk',5.31,.934)
 elif num==26:
  show('fruit',-7.79);show('fruit',-10.34);show('vats',4.382)
 elif num==28:show('oak_table',5.67,.975,1.353)
 elif num==30:
  market(-4.488,'books');show('sofa',4.635)
 elif num==87:flowers(4.086);flowers(-4.086)
 elif num==88:show('loom',-4.187)
