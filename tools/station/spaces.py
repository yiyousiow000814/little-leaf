"""Walkable shells. Distances are in the original map's metres. Local +Y faces the street."""
meta['spaces']=[]
def portals(y,h,w,x,paint):
 # The door leaf nodes are moved by the same hinge transform in the walkthrough and QA.
 for side in [-1,1]:
  edge=side*w*.5
  block((edge+x+side*1.24)/2,y-.143,h/2,abs(edge-x)-1.24,.286,h,paint)
  block(x+side*1.31,y-.04,1.39,.156,.47,2.78,wood)
  block(x+side*1.258,y+.17,1.395,.074,.133,2.79,'d9b37c')
 block(x,y-.145,(h+2.78)/2,2.48,.29,h-2.78,paint)
 block(x,y+.088,2.811,2.657,.38,.118,wood)
def interval(x0,x1,y0,y1,z,h,c):
 if x1>x0 and y1>y0:block((x0+x1)*.5,(y0+y1)*.5,z-h*.5,x1-x0,y1-y0,h,c)
def roomkit():
 global buf
 origin(OX,OY,OH)
 def kit(name):
  global buf
  buf=groups['kit_'+name]
  meta.setdefault('kits',[]).append('kit_'+name)
 kit('door')
 # Hinge at x=0. Right hand leaf is mirrored from this solid frame.
 for a in [.069,1.148]:block(a,0,1.379,.135,.125,2.693,'754025')
 for z,h in [(.392,.696),(1.954,.086),(2.612,.241)]:block(.609,0,z,1.137,.124,h,'794030')
 for s in [-1,1]:
  block(.609,.074*s,.402,.883,.043,.466,'b17a46')
  block(.609,.102*s,.402,.758,.016,.361,'8b4a30')
  block(.609,s*.063,1.576,.053,.042,1.817,'f4d798')
  for z in [.741,1.96,2.487]:block(.609,.067*s,z,1.064,.047,.045,'f3d797')
  block(1.085,.085*s,1.132,.137,.034,.37,'bd8948')
  orb(1.084,.144*s,1.174,.083,gold,1,1,12)
  for z in [.37,2.392]:block(.111,s*.075,z,.212,.033,.078,'bc8542')
 kit('glassdoor')
 quad(point(.106,0,.756),point(.106,0,2.527),point(1.128,0,2.527),point(1.128,0,.756),'85b5bf')
 kit('pendant')
 pole(0,0,0,.021,.219,'633b2a')
 pole(0,0,-.12,.192,.18,'996039',.045,12)
 pole(0,0,-.33,.218,.22,'ffe393',.175,12)
 pole(0,0,-.386,.266,.066,gold,.234,12)
 orb(0,0,-.39,.123,'fff2ad',1,.68,10)
 for x,y in ring(6):beam((.191*x,.191*y,-.321),(.169*x,.169*y,-.128),.011,'855637')
 kit('cabinet')
 block(0,0,1.076,2.282,.457,2.154,'77422d')
 block(0,.241,1.207,2.066,.042,1.637,'3c2629')
 for s in [-1,1]:
  block(s*1.08,.28,1.097,.116,.18,2.144,'ae6c3b')
  block(s*.504,.284,.221,.925,.059,.324,'9b603b')
  orb(.105*s,.34,.221,.034,gold)
 for z in [.418,.844,1.234,1.655,2.083,2.164]:
  block(0,.147,z,2.346,.532,.064,'bc8152')
 for j in range(4):
  for k in range(14):
   q=-.929+.141*k
   h=random.uniform(.213,.321)
   z=.464+j*.411
   c=pick(['e9bb7e','7f9c81','ad5c40','846074','b28249','664046','58827d','d59771'])
   block(q,.317,z+h*.5,.123,.173,h,c)
   block(q,.406,z+.053,.122,.013,.017,'eabd7b')
 kit('sofa')
 block(0,0,.21,2.262,.87,.367,wood)
 block(0,-.39,.619,2.293,.194,.73,'507466')
 for j in [-1,0,1]:
  block(j*.663,-.246,.678,.632,.213,.512,'7ea080',-.127)
  block(j*.663,.076,.411,.628,.663,.201,'91ac80')
 for s in [-1,1]:block(s*1.074,.01,.494,.196,.944,.295,'658567')
 kit('bread')
 pole(0,0,0,.185,.05,iv,.26,18)
 orb(0,0,.13,.224,'bc6529',.705,.555,12)
 for i in [-1,0,1]:orb(i*.091,0,.214,.055,'e7a456',1.91,.519,9)
 kit('cake')
 pole(0,0,0,.209,.065,iv,.255,20)
 for i in range(5):pole(0,0,.064+.051*i,.204,.052,'ffe3ac' if i%2==0 else 'ad4e3e',None,24)
 for u,v in ring(8):orb(u*.152,v*.152,.33,.043,'d44b34',1,1.22)
 kit('counter')
 block(0,0,.494,2.386,.971,.975,'407465')
 block(0,0,1.004,2.486,1.086,.113,'b97d46')
 for s in [-1,1]:
  for z in [.129,.878]:block(0,.498*s,z,2.38,.051,.054,'d3aa63')
  for k in range(12):block(k*.195-1.077,.49*s,.513,.036,.049,.678,'32554b')
  for k in [-1,0,1]:disc(k*.742,.537*s,.51,.091,gold,12)
 kit('flowerpot')
 pole(0,0,0,.276,.524,'bc6c46',.38,12)
 pole(0,0,.453,.399,.106,'dc915c',None,12)
 for j in range(16):
  t=j*2.4
  x,y=cos(t)*.343,sin(t)*.343
  z=random.uniform(.715,1.342)
  beam((0,0,.45),(x,y,z),.018,'688043')
  for k in [-1,1]:
   blade(x*.754,y*.743,z-.16,1.587+k*.937,.333,'84a930',.261,.132)
  blossom(x,y,z,.149,pick(['ffad4e','f7765d','ffa099','fff7cd']))
 kit('loom')
 block(0,0,.163,2.2,.791,.313,wood)
 for s in [-1,1]:pole(s*1.026,0,.26,.055,1.749,gold)
 beam((-1.051,0,1.92),(1.051,0,1.92),.042,wood)
 for i in range(11):
  x=(i-5)*.18
  block(x,0,1.112,.157,.567,1.264,pick(['9b565f','cd887e','7b7a8a','d7b18d','a45e63','bb824a']))
  beam((x,0,1.75),(x,0,1.93),.018,gold)
 kit('post')
 block(0,0,1.11,2.241,.49,2.233,'783424')
 for i in range(6):
  for j in range(5):
   x=(i-2.5)*.342;z=.376+j*.371
   block(x,.264,z,.312,.12,.341,'ac5032')
   block(x,.334,z+.042,.212,.019,.036,'59302b')
   block(x,.337,z-.058,.113,.02,.062,iv)
 kit('time')
 block(0,0,1.059,.805,.481,2.107,'854927')
 block(0,.245,.836,.692,.074,1.213,'4d2f2b')
 block(0,0,2.166,.93,.597,.139,'b97c46')
 clock(0,.33,1.774,.312)
 pole(0,.316,.523,.023,.74,gold)
 disc(0,.352,.537,.174,gold)
 kit('camera')
 for x,y in ring(3):beam((x*.494,y*.494,0),(0,0,1.249),.045,wood)
 block(0,0,1.41,.758,.53,.648,'854e34')
 for j in range(6):block(0,.28+j*.045,1.45,.573,.034,.514,'493133')
 beam((0,.528,1.45),(0,.742,1.45),.184,gold,steps=16)
 disc(0,.75,1.45,.162,'283943')
 kit('bed')
 block(0,0,.193,1.8,2.28,.345,'815535')
 block(0,0,.439,1.776,2.232,.213,'f6dfc3')
 block(0,-1.13,.58,1.859,.117,.95,wood)
 block(0,.254,.56,1.829,1.73,.179,'84a391')
 for s in [-1,1]:orb(s*.436,-.779,.617,.396,iv,.655,.28,12)
 kit('mirror')
 block(0,0,1.234,1.428,.24,2.308,wood)
 block(0,.136,1.541,1.241,.069,1.387,'99b4bf')
 block(0,.313,.733,1.536,.743,.152,'cf9561')
 for s in [-1,1]:
  for k in range(5):orb(s*.654,.161,1.014+k*.256,.048,'ffde93')
 kit('parcel')
 block(0,0,.168,.551,.339,.336,'dda667')
 block(0,0,.167,.049,.345,.343,'774637')
 block(0,0,.17,.554,.055,.342,'774637')
 trades(kit)
exec(Path(__file__).with_name("trades.py").read_text(encoding="utf8"))
exec(Path(__file__).with_name("plans.py").read_text(encoding="utf8"))
roomkit()
exec(Path(__file__).with_name("frontage.py").read_text(encoding="utf8"))
exec(Path(__file__).with_name("fitout.py").read_text(encoding="utf8"))
def plan(i,a,w,d,h,n,paint,doorX=0):
 # Floors are built in the footprint. Store where each rigid piece is for the collision walk.
 global buf
 old=buf
 buf=groups['inside_'+str(i)]
 level=H0; front=d/2
 span=min(5.44,d-4.74)
 num=lot_of(i,a)
 sx=lots[num][2] if num in lots else min(w*.5-1.92,8.4)
 rise=3.
 p=dict(id=i,x=X-OX,z=Y0-OY,y=level-OH,yaw=-A,door=doorX,width=w,depth=d,levels=n,stair=sx,run=span,items=[],solid=[],lights=[],name=a.get("name") or ("站前街 "+str(a.get("number",i))))
 meta['spaces'].append(p)
 p['study']=lots[num][0] if num in lots else p['name']
 p['ink']=styles[num][1] if num in styles else '674938'
 def solid(x,y,z,b,l,height,col):
  block(x,y,z+height/2,b,l,height,col)
  p["solid"].append([x,y,z,b,l,height])
 def put(name,x,y,z,ang=0,scale=1,foot=None):
  p["items"].append([name,x,y,z,ang,scale])
  if foot:
   b,l,hh=foot
   p["solid"].append([x,y,z,abs(b*cos(ang))+abs(l*sin(ang)),abs(l*cos(ang))+abs(b*sin(ang)),hh])
 # Central entrance to the station projects ahead of the wings.
 if i==2082:
  portals(front,h,16,0,paint)
  for s in [-1,1]:
   block(8.0*s,front-1.58,h/2,.22,3.22,h,paint)
   block(s*(w/4+4),front-3.27,h/2,w/2-8,.264,h,paint)
   p['solid'].append([s*(w/4+4),front-1.66,0,w/2-8,3.31,h])
 elif i==419:portals(front,h,w,doorX,paint)
 else:
  buf=old
  elevation(lot_of(i,a),front,w,h,n,doorX)
  buf=groups["inside_"+str(i)]
 block(0,-front+.124,h/2,w,.247,h,paint)
 for s in [-1,1]:block(s*(w/2-.125),-1.59 if i==2082 else 0,h/2,.25,d-(3.18 if i==2082 else 0),h,paint)
 ceiling=front-3.15 if i==2082 else front
 for z in [0,h]:
  if i==2082:interval(-8,8,ceiling,front,z,.165,iv if z else '88a6a5')
  interval(-w/2,w/2,-front,ceiling,z,.149,'e9caa0' if z else lots[num][3] if num in lots else {2082:'88a6a5',454:'b2c798',453:'88563b',439:'b87746',451:'bf665a',456:'b37c74',419:'809898',455:'9a6542'}.get(i,['ae784c','865638','9aa9a4','ba8660'][i%4]))
 block(0,0,-1.36,w,ceiling+front,2.68,'aa835e') if i!=2082 else None
 # Three double-height spaces. Preserve a clear path around the void on the stair side.
 bx,by={439:(3.75,2.18),453:(2.89,2.35),454:(3.86,2.22)}.get(i,(0,0))
 p['balcony_path']=math.copysign(bx+.89,sx) if bx else 0.
 def slab(x0,x1,y0,y1):
  if not bx or k!=1 or x1<=-bx or x0>=bx or y1<=-by or y0>=by:
   interval(x0,x1,y0,y1,z,.149,'b87746')
   return
  for l,r,b,t in [(x0,-bx,y0,y1),(bx,x1,y0,y1),(-bx,bx,y0,-by),(-bx,bx,by,y1)]:
   interval(l,r,b,t,z,.149,'b87746')
 # actual open stairwell with a full landing at both ends
 for k in range(n):
  z=k*rise
  if k:
   for x0,x1,y0,y1 in [(-w/2,sx-1.1,-front,ceiling),(sx+1.1,w/2,-front,ceiling),(sx-1.1,sx+1.1,-front,-span/2),(sx-1.1,sx+1.1,span/2,ceiling)]:
    slab(x0,x1,y0,y1)
   if bx and k==1:
    p['solid'].append([0,0,z-.04,bx*2+.17,by*2+.17,1.099])
    corners=[(bx,by),(-bx,by),(-bx,-by),(bx,-by),(bx,by)]
    for (ax,ay),(ex,ey) in zip(corners,corners[1:]):
     length=math.hypot(ex-ax,ey-ay)
     for zz,r,c in [(-.103,.129,p['ink']),(.129,.058,wood),(.884,.025,gold),(1.021,.074,wood)]:
      beam((ax,ay,z+zz),(ex,ey,z+zz),r,c)
     count=round(length/.238)
     for j in range(count):
      t=j/count
      pole(ax+(ex-ax)*t,ay+(ey-ay)*t,z,.028 if j%5 else .06,1.011,p['ink'])
     orb(ax,ay,z+1.056,.111,gold)
    if i==439:
     beam((0,0,5.87),(0,0,3.317),.036,gold)
     put('fanlight',0,0,3.38,0,1.79)
     p['lights'].append([0,0,2.48])
    if i==453:
     clock(0,-by+.156,4.36,1.05)
     block(0,-by,4.363,2.227,.208,2.224,p['ink'])
     for s in [-1,1]:beam((s*.805,-by,5.453),(s*.805,-by,5.862),.052,gold)
   if i==2082:interval(-8,8,ceiling,front,z,.159,'b87746')
   if k==n-1:
    p['solid'].append([sx,span/2+.033,z,2.268,.104,1.018])
    for j in [-1,1]:
     beam((sx+j*1.084,-span/2,z+1.031),(sx+j*1.084,span/2,z+1.031),.059,wood)
     for index in range(15):
      pole(sx+j*1.084,span/2-index*span/15,z-.015,.028,1.047,wood)
    for j in range(-6,7):pole(sx+j*.169,span/2+.033,z,.032,1.028,wood)
    block(sx,span/2+.033,z+1.028,2.164,.131,.091,wood)
  if k<n-1:
   for j in range(18):
    t=span/18;zr=z+(j+1)/6
    mid=span/2-(j+.5)*t
    block(sx,mid,zr-.119,2.13,t+.008,.238,'9f643d')
    if k==0:
     block(sx,mid,zr/2,2.079,t+.003,zr,'845438')
     if j>6:
      for side in [-1,1]:
       block(sx+1.044*side,mid,(zr-.267)/2,.058,t-.021,zr-.317,p['ink'])
       if j%3==1:block(sx+1.076*side,mid,(zr-.265)/2,.041,.049,zr-.372,'dfad65')
    block(sx,span/2-j*t-.017,zr-.022,2.14,.072,.044,'e4b67a')
    if j%2==0:
     for s in [-1,1]:pole(sx+s*1.016,span/2-(j+.5)*t,zr,.043,.921,wood,None,6)
   for s in [-1,1]:
    beam((sx+s*1.037,span/2,z+.041),(sx+s*1.037,-span/2,z+3.041),.078,wood)
    beam((sx+s*1.016,span/2,z+1.02),(sx+s*1.016,-span/2,z+4.02),.06,'bc8444')
    p['solid'].append([sx+s*1.026,0,z,.153,span,3.95])
  tint=styles[num][1] if num in styles else ['497065','8c5844','806752','566678','996956','7c5952'][i%6] if i!=439 else '356859'
  dress(p,num,i,k,w,d,sx,z,tint,solid,put)
  # carved wood skirting, wall panels, ceiling joists
  for s in [-1,1]:
   for zz,col in [(.5,tint),(1.008,wood),(.094,wood),(2.766,wood)]:
    height=.913 if zz==.5 else .129
    block(s*(w/2-.286),(ceiling-front)/2,z+zz,.132,ceiling+front-.4,height,col)
    if s<0:block(0,-front+.298,z+zz,w-.417,.117,height,col)
   for v in range(1,round(d/3)):
    y=-front+d*v/round(d/3)
    if y<ceiling-1:block(s*(w/2-.33),y,z+1.44,.184,.174,2.89,wood)
  spacing=3.31+(i%5)*.326
  for j in range(-int((w-1)/(2*spacing)),int((w-1)/(2*spacing))+1):
   u=spacing*j/4
   if abs(u*4-sx)<1.36:continue
   if bx and not k and abs(u*4)<bx+.13:
    for s in [-1,1]:block(u*4,s*(front+by)/2,z+2.789,.152,front-by,.119,'865432')
   else:block(u*4,(ceiling-front)/2,z+2.789,.152,d-(front-ceiling),.119,'865432')
   for v in [-1,1]:
    y=v*(min(5.5,d*.225))
    if i==462 and abs(u*4)<1:continue
    put('fanlight' if not j and i in (439,453,454,455,458,450,460,448,436,2082) else 'pendant',u*4,y,z+2.766)
    p['lights'].append([u*4,y,z+2.221])
  for v in [-1,1]:
   for j in range(2):
    y=v*(1.74+j*3.43)
    if abs(y)>d*.5-1 or (v==1 and y>ceiling-.45):continue
    # luminous transom panels
    block(-w/2+.296,y,z+1.834,.133,2.533,1.357,'794328')
    block(-w/2+.379,y,z+1.834,.058,2.37,1.228,'ffdd94')
    for dy in [-.74,0,.74]:block(-w/2+.421,y+dy,z+1.821,.061,.041,1.29,wood)
    block(-w/2+.413,y,z+2.071,.079,2.445,.054,wood)
  if i!=419:
   for s in [-1,1]:
    if k<n-1:
     for off in [0,1]:
      zz=z+3*off
      pole(sx+s*1.02,(.5-off)*span,zz,.078,1.04,'7d4931')
      orb(sx+s*1.02,(.5-off)*span,zz+1.06,.112,gold)
   for y in [-front+.454,ceiling-.567]:
    block(0,y,z+2.695,w-.5,.18,.164,wood)
    block(0,y,z+2.591,w-.52,.129,.048,'edb567')
   if i!=2082:
    for s in [-1,1]:
     for y in [-4.69,.23,5.151]:
      if abs(w/2*s-sx)<3:continue
      if i==462:continue
      u=s*(w*.5-.626)
      beam((u+s*.31,y,z+2.33),(u,y,z+2.118),.028,'75422d')
      lantern(u,y,z+2.146)
  if i==462:
   # A central corridor with four rooms off it, with the stair landing clear.
   for j in range(4):
    u=(j-1.5)*w/4
    for s in [-1,1]:
     solid(u+s*(w/16+.43),-4,z,w/8-.86,.18,2.84,iv)
    if j<3:solid(u+w/8/1,-d/4-2,z,.172,front-4,2.84,iv)
    put('bed',u-2,-front+1.93,z,0,1,[1.84,2.36,.86])
    put('cabinet',u+2,-front+.747,z,0,1,[2.35,.74,2.22])
    label(u,-3.87,z+2.24,str(100*(k+1)+j+1),.272,'8f5f36')
    put('sofa',u,front-1.36,z,pi,1,[2.35,.99,1.04])
   continue
  if i==419:
   for s in [-1,1]:
    put('time',-2.91,s*2.5,z,0,1,[.95,.71,2.27])
    clock(2.11*s,-front+.454,z+1.69,.737)
   put('cabinet',0,-front+.74,z,0,1,[2.39,.73,2.23])
   continue
  if i==2082:
   for s in [-1,1]:
    for u in range(5,35,4):
     if s>0 and u in (5,9):continue
     for v in [-1,1]:
      put('sofa',s*u,-1.444+v*1.33,z,0 if v>0 else pi,1,[2.34,1.02,1.041])
     put('pendant',s*u,-1.47,z+2.718)
    for u in range(3,14,3):put('counter',s*u,-front+2,z,0,1,[2.52,1.12,1.09])
    put('oak_plant',s*2.3,front-2,z,0,1.15,[.794,.787,1.86])
   continue
 p['outside']=[]
 p['open_shop']=i==2082
 if num in lots:frontage(p,num,put)
 # Exterior tread widths follow the total elevation change and connect to the pavement.
 dy=front+.36
 rise=max(.018,level-H(X+C*doorX-S*dy)-.13)
 steps=max(1,math.ceil(rise/.174));run=.56+.254*(steps-1)
 p.update(steps=steps,approach=run,drop=rise,side_entry=i in (441,442,443,444,445,446))
 if p['side_entry']:
  # Corner return. Keep the signal and the house across the alley where they are.
  for _ in range(3):
   rise=level-H(X+C*(doorX-run-1.02)-S*(front+1.46))-.13
   steps=math.ceil(rise/.171);run=1.24+.254*(steps-1)
  p.update(steps=steps,approach=run,drop=rise)
  interval(doorX-1.24,doorX+1.31,front,front+2.24,0,rise+.43,'bd8b65')
  interval(doorX-1.24,doorX+1.31,front,front+2.24,.009,.048,'efd2a3')
  for j in range(1,steps):
   end=doorX-1.24-.254*(j-1)
   interval(end-.254,end,front+.69,front+2.24,-rise*j/steps,rise+.43,'ae774d')
   interval(end-.269,end,front+.67,front+2.24,.009-rise*j/steps,.049,'efd2a3')
  strand([(doorX+1.26,front+.56,.9),(doorX+1.26,front+2.21,.9),(doorX-1.24,front+2.21,.9),(doorX-run,front+2.21,.9-rise)],.055,'684533')
  for xx,zz in [(1.26,.0),(.014,0),(-1.24,0),(-run,-rise),(-(run+1.24)/2,-rise*.5)]:
   pole(doorX+xx,front+2.21,zz-.07,.046,.96,wood)
   orb(doorX+xx,front+2.21,zz+.9,.087,gold)
  buf=old
  return
 for j in range(steps):
  y0=front+(0 if j==0 else .56+.254*(j-1))
  y1=front+.56+.254*j
  z=-rise*j/steps
  interval(doorX-1.68,doorX+1.68,y0,y1,z-.011,rise+1,'ac774b')
  interval(doorX-1.72,doorX+1.72,y0,y1+.021,z+.009,.051,'e6bc83')
 buf=old
