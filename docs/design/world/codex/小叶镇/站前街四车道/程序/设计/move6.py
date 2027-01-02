# 搬东西、拿掉旧的、地面高低
CARW=unary_union([road,Jn]).buffer(.01);WALK=unary_union([pave,XT])
TREE={'round','sakura','treepit','ginkgo','pottedtree'};FLAT={'grate','kbay','lbay','treepit','tactile','stopline','yield','refuge','busbox','blooms','dropk','cbay','signal','walksig','gdoor','cgate_g1','cgate_g2','cgate_w1','bgate','bstep'}
RAD=dict(lamp=.25,round=.55,bs_town=2.2,sakura=.55,bench=1.0,bin=.35,cafeset=1.0,tableset=1.1,table=.9,bike=.9,planter=.6)
OCC=[];MOVE=[]
def okp(s,v,r,k,self_=None):
  p=Point(s,v);e=.18 if k=='lamp' else .2
  if not WALK.buffer(-.05).contains(p.buffer(min(r,.5))) or CARW.distance(p)<r*.5+e or HU.distance(p)<r+.05:return False
  if XT.distance(p)<1.2 or ZM.buffer(.6).distance(p)<r or (not ZX.is_empty and ZX.distance(p)<r+.3):return False
  # 走路的人至少有 1.5 米
  l=WALK.intersection(LineString([(s,math.copysign(8,v)),(s,math.copysign(24,v))]));w=0
  for q in Cc(l):
    if q.is_empty:continue
    a,b=sorted((abs(q.bounds[1]),abs(q.bounds[3])))
    if a-.1<=abs(v)<=b+.1:w=max(abs(v)-r-a,b-abs(v)-r)
  if w<1.5:return False
  if k=='lamp' and any(math.hypot(s-a,v-b)<9 for a,b in LAMPS):return False
  if k in('lamp','round','ginkgo','sakura') and any(t.distance(p)<.62 for t in TACL):return False
  if k not in('lamp','round','ginkgo','sakura') and any(t.distance(p)<r+.15 for t in TACL):return False
  if k in TREE and k!='pottedtree':       # 树不站在巷口的弯里、斑马线旁边，不挡开车的人看过街的人
    if (not ZX.is_empty and ZX.distance(p)<4) or ZM.distance(p)<2.5 or any(mm['g'].distance(p)<1.5 for mm in WL):return False
  if k in TREE and k!='pottedtree' and any(math.hypot(s-a,v-b)<6 for a,b in TRS):return False
  return all(math.hypot(s-a,v-b)>r+c+.25 for a,b,c in OCC)
def kv(s,sg):        # 这里的路缘在哪里
  l=CARW.intersection(LineString([(s,0),(s,sg*14)]));return max(abs(l.bounds[1]),abs(l.bounds[3])) if not l.is_empty else 8.
SHEL={(144.7,1):(148.2,12.02),(395.9,-1):(410.4,-12.02),(412.9,1):(413.7,12.02),(670.5,1):(670.,12.02),(682.,-1):(793.,-12.02),(896.,-1):(960.,-12.02),(897.1,1):(900.,12.02),(123.6,-1):(126.8,-12.02)}
todo=[];STAY=[]
for i,k,s,v,an in OBJ:       # 停位后面的院门跟着树篱往后移
  if k.startswith('cgate') and inW(s):
    for a_,b_,sd,k_,p_ in BAYP:
      if p_.bounds[0]-1.2<s<p_.bounds[2]+1.2 and 10<v*sd<12.9:MOVE.append((i,k,s,v,s,v+sd*2.1,1.9));print('院门往后',round(s,1),round(v,1))
for i,k,s,v,an in OBJ:
  if not inW(s) or k in FLAT or k.startswith(('zeb','aw','car_')) or abs(v)>30:continue
  r=RAD.get(k,.45)
  if k=='bs_town':
    for (a,b),t in SHEL.items():
      if abs(a-s)<1 and b*v>0:MOVE.append((i,k,s,v,t[0],t[1],2.6));OCC.append((*t,2.2))
    continue
  bad=CARW.distance(Point(s,v))<r*.5+.02 or any(abs(s-t[0])<2.4+r and abs(v-t[1])<1.2+r for t in SHEL.values()) or (k=='lamp' and ZM.distance(Point(s,v))<.3) or XT.distance(Point(s,v))<.6 or (k in TREE and k!='pottedtree' and CARW.distance(Point(s,v))<.55) or BED.distance(Point(s,v))<.1
  bad=bad or any(t.distance(Point(s,v))<min(r,.6)+.15 for t in TACL if k not in('lamp','round','ginkgo','sakura'))
  bad=bad or (k in('lamp','round','ginkgo','sakura') and any(t.distance(Point(s,v))<.62 for t in TACL))
  if k=='lamp' and not bad and A0+2<s<A1-2:       # 灯：离路缘至少 0.4 米，旁边至少能走 1.5 米
    l=[g for g in Cc(WALK.intersection(LineString([(s,math.copysign(7.9,v)),(s,math.copysign(26,v))]))) if g.distance(Point(s,v))<.3]
    w=max(abs(v)-r-min(abs(l[0].bounds[1]),abs(l[0].bounds[3])),max(abs(l[0].bounds[1]),abs(l[0].bounds[3]))-abs(v)-r) if l else 9
    bad=CARW.distance(Point(s,v))<.4 or w<1.5
  (todo if bad else STAY).append((i,k,s,v,r))
OCC+=[(s,v,r) for _,_,s,v,r in STAY]
TRS=[(s,v) for _,k,s,v,r in STAY if k in TREE and k!='pottedtree']
LAMPS=[(s,v) for _,k,s,v,r in STAY if k=='lamp']
for i,k,s,v,r in todo:
  sg=1 if v>0 else -1;b=None
  if k=='round' and math.hypot(s-94,v-11.6)<1.2:MOVE.append((i,k,s,v,99.6,17.,4.));continue       # 大树：树冠半径 5 米，放进旁边的草地，不碰房子
  if k=='lamp' and math.hypot(s-965.9,v-25.2)<1:MOVE.append((i,k,s,v,970.6,22.4,.55));continue
  if BED.distance(Point(s,v))<.1:
    if k=='sakura':MOVE.append((i,k,s,v,886.,13.6,4.))
    else:MOVE.append((i,k,s,v,None,None,1.6));print('花坛里的拿掉',k,round(s,1),round(v,1))
    continue
  for ds in np.arange(0,26 if k=='lamp' or k in TREE else 16,.5):
    for q in((s+ds,s-ds) if ds else (s,)):
      K=kv(q,sg)
      for dv in(((.45,) if K<8.3 else (1.6,2.)) if k=='lamp' else ((.75,.95) if K<8.3 else (1.75,2.)) if k in TREE else np.arange(.6,5,.4)):
        if okp(q,sg*(K+dv),r,k):b=(q,sg*(K+dv));break
      if b:break
    if b:break
  if b:MOVE.append((i,k,s,v,float(b[0]),float(b[1]),3.2 if k in TREE and k!='pottedtree' else .55 if k=='lamp' else r+.25));OCC.append((*b,r));(LAMPS if k=='lamp' else TRS).append(b) if k=='lamp' or k in TREE else None
  else:MOVE.append((i,k,s,v,None,None,r+.2));print('放不下',k,round(s,1),round(v,1))
print('搬',[(k,round(s,1),round(v,1),None if a is None else round(a,1),None if a is None else round(b,1)) for i,k,s,v,a,b,r in MOVE])
json.dump(MOVE,open(f'/tmp/x/v6/move_{WN}.json','w'))
erase=[];things['er']=erase
def er(g,y0,y1,**kw):
  for q in Cc(g):
    if q.geom_type=='Polygon' and q.area>.03:erase.append(dict(p=[[round(float(c),3) for c in at(*q_)] for q_ in shapely.segmentize(Polygon(q.exterior),3.).exterior.coords[:-1]],y0=y0,y1=y1,**kw))
if WN=='k':er(box(1055.35,10.97,1060.74,12.02),-3.5,2.5);er(box(1058.0,10.2,1060.8,11.05),-.7,2.5);er(_ENDS.intersection(box(1060,-9,1071.2,18.2)).buffer(-.01),-.3,.45)
big=unary_union([WALK,CARW,ISL]).buffer(-.04)
_sm=unary_union([box(m['s']-34,min(m['sg']*(m['T']-1.35),m['sg']*(m['T']+2)),m['s']+34,max(m['sg']*(m['T']-1.35),m['sg']*(m['T']+2))).intersection(m['g'].buffer(4.)) for m in WL]);_sm=_sm.union(unary_union([m['g'].buffer(4.8).difference(m['g'].buffer(3.7)) for m in WL]).difference(box(0,-15,1200,15)).intersection(pave));_sm=_sm.union(_OR.buffer(1.4).intersection(Jn));_sm=_sm.union(_OP.buffer(1.3).intersection(WALK));_bi=big.intersection(_sm).buffer(-.25);big=big.difference(_sm)
er(_bi,.118,.6,small=1)
if inW(868):er(unary_union([WALK,CARW]).intersection(box(856,8.05,905,46)),-5.,5.)      # 土包上的旧路面全拿掉
cr=box(491,-20,514,20)
for i in np.arange(S0_,S1_,10):
  for j in np.arange(-40,40,10):
    c=box(i,j,min(i+10,S1_),j+10);er(big.intersection(c).difference(cr),-.35,.45);er(big.intersection(c).intersection(cr),-.35,3.6,flat2=1)
OK_=unary_union([pave.boundary]).intersection(box(S0_,-45,S1_,45)).buffer(.45).difference(HU.buffer(.1)).intersection(big.buffer(.3))
for i in np.arange(S0_,S1_,8):
  for j in range(-40,40,8):er(OK_.intersection(box(i,j,min(i+8,S1_),j+8)).difference(cr),-.7,.32)
for s,v,r in [(870.9,2.9,4.9),(969.8,3.4,5.4)]:
  if inW(s):
    er(Point(s,v).buffer(r),-.3,1.6);er(Point(969.8,7.5).buffer(1.5),.1,12.) if s>900 else None
for i,k,s,v,an in OBJ:
  if k in('yield','stopline') and S0_-1<s<S1_+1 and Jn.distance(Point(s,v))<.3:er(Point(s,v).buffer(1.3).intersection(unary_union([CARW,ISL]).buffer(-.05)),-.6,1.01)
if WN=='g':er(unary_union([CARW]).buffer(-.15).intersection(box(736,28.5,753,34)),-.4,1.01)      # 砖巷弯里的旧三角
if inW(866.6):er(Point(866.6,7.7).buffer(1.1),.02,1.6)
for i,k,s,v,an in OBJ:
  if k=='grate' and S0_<s<S1_ and WALK.contains(Point(s,v)):er(Point(s,v).buffer(.75).intersection(WALK),-.3,.7)
# 安全岛、旧停车线都是平的，跟路面一起拿掉；安全岛的柱子
for i,k,s,v,an in OBJ:
  if k=='refuge' and inW(s):er(Point(s,v).buffer(1.5),.02,2.)
# 停位后面的树篱、矮墙：往后移到离中线 13.1 米，人行道留够宽
HL=[]
for f in load('线状物'):
  g=shape(f['geometry'])
  if g.geom_type!='LineString' or g.distance(A)>20:continue
  L_=list(shapely.segmentize(back(g),.5).coords)
  if not(min(c[0] for c in L_)<S1_ and max(c[0] for c in L_)>S0_):continue
  def mv_(c):
    for a,b,sd,k,p in BAYP:
      if p.bounds[0]-1.2<c[0]<p.bounds[2]+1.2 and 10<c[1]*sd<13.1:return (c[0],sd*13.1)
    return None
  n=[mv_(c) for c in L_]
  if not any(n) or not any(inW(c[0]) for c,q in zip(L_,n) if q):continue
  i0=min(i for i,q in enumerate(n) if q);i1=max(i for i,q in enumerate(n) if q);w=f['properties'].get('thick',.3);h=f['properties'].get('height',1.)
  er(LineString(L_[max(0,i0-1):i1+2]).buffer(w/2+.3),-.3,2.)
  N_=[q or c for c,q in zip(L_,n)][max(0,i0-1):i1+2];B_=None
  B_=max(Cc(LineString(N_).buffer(w/2,join_style=2,cap_style='flat')),key=lambda q:q.area)
  HL.append(dict(kind=f['properties']['kind'],line=[[round(float(x),3) for x in at(*c)] for c in N_],thick=w,height=h));print('往后移',f['properties']['kind'],[round(x,1) for x in B_.bounds])
  col='#4e8434' if f['properties']['kind']=='hedge' else '#cbb9a0';top=lambda s,v:max(gh(s,v),base(s,v))+.12+h
  T_=max(Cc(B_.buffer(-.1)),key=lambda q:q.area);r=[c for c in shapely.segmentize(B_.exterior,.5).coords];emit('newhedge',tris(T_,.5),col,top,5)
  for (a,b) in zip(r[:-1],r[1:]):
    qa=T_.exterior.interpolate(T_.exterior.project(Point(a))).coords[0];qb=T_.exterior.interpolate(T_.exterior.project(Point(b))).coords[0]
    W_=lambda c,y:(float(at(*c)[0]),y,float(at(*c)[1]))
    raw('newhedge',[[W_(a,top(*a)-h-.4),W_(b,top(*b)-h-.4),W_(b,top(*b)-.12),W_(a,top(*a)-.12)],[W_(a,top(*a)-.12),W_(b,top(*b)-.12),W_(qb,top(*qb)),W_(qa,top(*qa))]],col)
if WN=='i':        # 868 路口两边的树篱：土包拿掉以后重新种直，挨着人行道的退开一点
  _so=unary_union([WALK,CARW,ISL])
  for f in load('线状物'):
    g=shape(f['geometry'])
    if g.geom_type!='LineString' or g.distance(A)>60 or f['properties']['kind']!='hedge':continue
    w=f['properties'].get('thick',.3);h=f['properties'].get('height',1.);L_=back(g)
    Z_=L_.intersection(box(843,8,891.5,46)).union(L_.intersection(_so.buffer(.9)).intersection(box(S0_,-46,S1_,46)).intersection(box(0,-46,1200,-8)))
    if Z_.is_empty or Z_.length<.5:continue
    K_=L_ if L_.length<14 else L_.intersection(Z_.buffer(2.))
    K_=K_.intersection(box(S0_,-46,S1_,46))
    er(K_.buffer(w/2+.35),-4.,4.)
    top=lambda s,v,h=h:max(gh(s,v),base(s,v) if SO_.distance(Point(s,v))<1.5 else -99)+.1+h
    SO_=_so
    for B_ in Cc(K_.buffer(w/2,join_style=2,cap_style='flat').difference(_so.buffer(.06)).difference(HU).buffer(-.08).buffer(.08,join_style=2)):
      if B_.geom_type!='Polygon' or B_.area<.25:continue
      T_=max(Cc(B_.buffer(-.1)),key=lambda q:q.area) if not B_.buffer(-.1).is_empty else None
      if T_ is None or T_.geom_type!='Polygon':continue
      r=[c for c in shapely.segmentize(B_.exterior,.5).coords];emit('newhedge',tris(T_,.5),'#4e8434',top,5)
      for (a,b) in zip(r[:-1],r[1:]):
        qa=T_.exterior.interpolate(T_.exterior.project(Point(a))).coords[0];qb=T_.exterior.interpolate(T_.exterior.project(Point(b))).coords[0]
        W_=lambda c,y:(float(at(*c)[0]),y,float(at(*c)[1]))
        raw('newhedge',[[W_(a,top(*a)-h-.5),W_(b,top(*b)-h-.5),W_(b,top(*b)-.12),W_(a,top(*a)-.12)],[W_(a,top(*a)-.12),W_(b,top(*b)-.12),W_(qb,top(*qb)),W_(qa,top(*qa))]],'#4e8434')
      HL.append(dict(kind='hedge',line=[[round(float(x),3) for x in at(*c)] for c in r],thick=w,height=h));print('重种',[round(x,1) for x in B_.bounds])
things['newline']=HL
_old=unary_union([OLDROAD]+[q for _,q in PAV0]).intersection(box(S0_-3,-45,S1_+3,45)).difference(unary_union([WALK,CARW]).buffer(.02)).buffer(-.05);shapely.prepare(_old)
gr=[];SO=unary_union([WALK,CARW,ISL]);shapely.prepare(SO);shapely.prepare(HU)
bb=[at(s,v) for s in np.arange(S0_,S1_,4) for v in(-40,-20,0,20,40)];X0,X1=min(p[0] for p in bb)-2,max(p[0] for p in bb)+2;Z0,Z1=min(p[1] for p in bb)-2,max(p[1] for p in bb)+2
GP=np.array([(x,z) for x in range(int(X0),int(X1)+1) for z in range(int(Z0),int(Z1)+1)]);QA=svA(GP)
for (x,z),(s,v) in zip(GP,QA):
  if not(S0_<=s<S1_ and abs(v)<38) or 490<s<514:continue
  p=Point(s,v);d=SO.distance(p)
  if d>3.2:continue
  h=base(round(float(s),2),round(float(v),2));o=gh(s,v)
  if d<.9:
    c_=CARW.distance(p);u_=pave_h(float(s),float(v))-.05 if WALK.distance(p)<.9 else h+.05
    g=h-.2 if c_<=.02 or (d<.02 and c_<.6) or c_<=WALK.distance(p) else u_-((.18 if not XT.is_empty and XT.distance(p)<2.2 else .08) if d<.02 else 0)
    if d>=.02 and HU.distance(p)<2.5 and abs(v)>11:g=min(g,max(o,h-.2))
  else:
    if HU.distance(p)<.3:continue
    g=h+.18;w=.45*(d-.9);g=max(g-w-.12,min(g+w,o))
  if d>0 and _old.distance(p)<.6:       # 旁边还留着旧铺面的：地面只许往下，不许冒上来
    if g>=o-.03:continue
    g-=.03
  if d<.75 or abs(g-o)>.01:gr.append([int(x),int(z),round(g,3)])
if inW(868):       # 土包那一片的地面和上面的旧东西都落下来
  have={(q[0],q[1]) for q in gr};_o=lambda s,v:(lambda s,v,i,j:float((H0_[i+4,j+60]*(1-(s-i))+H0_[i+5,j+60]*(s-i))*(1-(v-j))+(H0_[i+4,j+61]*(1-(s-i))+H0_[i+5,j+61]*(s-i))*(v-j)))(s,min(v,45.9),int(s),int(min(v,45.9)))
  sink=[]
  for (x,z),(s,v) in zip(GP,QA):
    if 843<s<891 and 8<v<45.9:
      d=gh(s,v)-_o(s,v)
      if d<-.05:
        if HU.distance(Point(s,v))>1.35:sink.append([int(x),int(z),round(d,3)])      # 房子自己不动
        if (int(x),int(z)) not in have:gr.append([int(x),int(z),round(gh(s,v),3)]+([round(d,3)] if _old.distance(Point(s,v))<1.2 else []))
  things['sink']=sink;print('土包',len(sink),min(q[2] for q in sink))
things['ground']=gr
exec(open('/tmp/x/v6/joint.py').read())
things['mv']=[]
for i,k,s,v,a,b,r in MOVE:
  p=at(s,v)
  if a is None:things['mv'].append([*map(float,p),r,0.,-60.,0.]);continue
  q=at(a,b);things['mv'].append([*map(float,p),r,float(q[0]-p[0]),round((pave_h(a,b) if WALK.distance(Point(a,b))<.01 else base(a,b)+.2)-(gh(s,v)+.12),3),float(q[1]-p[1])])
things['lift']=dict(p=[])
for i,k,s,v,a,b,r in MOVE:
  if k in TREE and k!='pottedtree' and a is not None:
    sqh=lambda w:box(a-w,b-w,a+w,b+w);emit('pit',tris(sqh(.72),.5),'#b9ad99',lambda s,v:pave_h(s,v)+.012,0);emit('soil',tris(sqh(.6),.5),'#6b5642',lambda s,v:pave_h(s,v)+.018,5)
LF=WALK.difference(HU)
things['dy']=[]
for x in range(int(X0),int(X1)+1):
  pass
Q=GP[np.abs(QA[:,1])<20];qq=QA[np.abs(QA[:,1])<20]
for (x,z),(s,v) in zip(Q,qq):
  if S0_-1<=s<S1_+1 and LF.distance(Point(s,v))<1.2 and not 490<s<514:
    d=pave_h(round(float(s),2),round(float(v),2))-(gh(s,v)+.12)
    if WN=='k' and v>10.6 and s>1050:continue      # 高出来的停车石板、土坡不动
    if abs(d-.1)>.0:things['dy'].append([int(x),int(z),round(d-.11,3)])
SG=[]
for s,sd,_ in STOP:            # 每条停车线一支灯：站在车的左手边，路缘里面
  if inW(s) and 20<s<1060:
    t=s+(.6 if sd<0 else -.6);v=sd*(kv(t,sd)+.62);a=np.array(at(s-sd*3,0))-np.array(at(s,0));SG.append([*W3(t,v,pave_h(t,v)),math.atan2(-a[0],-a[1]),sd])
things['sig']=SG
things['oldsig']=[[*map(float,at(s,v)),.5] for i,k,s,v,an in OBJ if k in('signal','walksig') and inW(s) and abs(v)<16]
things.update(patch=[],over=[],vans=[],nodes=[],cars=[],bus=[],q=[])
_E=[]
for _g in Cc(SO.buffer(.03).buffer(-.03)):
  if _g.geom_type=='Polygon' and _g.area>3:
    for _r in [_g.exterior]:
      for _d in np.arange(0,_r.length,.5):
        _p=_r.interpolate(_d)
        if S0_+.2<_p.x<S1_-.2:_E.append([round(_p.x,2),round(_p.y,2),round(pave_h(_p.x,_p.y) if pave.distance(_p)<.06 else base(_p.x,_p.y)+.11,3)])
json.dump(dict(g=SO.intersection(WB).wkt,e=_E),open(f'/tmp/x/v6/edge_{WN}.json','w'))
json.dump(dict(parts=parts,things=things),open(f'/tmp/g/v/_geo_{WN}.json','w'));os.replace(f'/tmp/g/v/_geo_{WN}.json',f'/tmp/g/v/geo_{WN}.json');print(WN,len(parts),sum(len(p['v']) for p in parts)//9,'树丛',len(things['hedge']),'地面点',len(gr),'拿掉',len(erase),'坡',[(m['n'],round(m['T'],1),round(m['slope']*100,1)) for m in WL])
