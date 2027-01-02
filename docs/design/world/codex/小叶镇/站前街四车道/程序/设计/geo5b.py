import sys,json
Cc_=lambda g:list(getattr(g,'geoms',[g]))
OPT='A'
exec(open('/tmp/x/base.py').read())
from shapely.geometry import box,MultiPolygon
from shapely.ops import triangulate,transform
import shapely
Hh={};[Hh.__setitem__((a,b),c) for a,b,c in json.load(open('/tmp/g/v/hnew.json'))]
S0_,S1_=92,262
def gh(s,v):
  s=min(max(s,80),298.99);v=min(max(v,-74.99),38.99);i,j=int(math.floor(s)),int(math.floor(v));a,b=s-i,v-j
  return (Hh[i,j]*(1-a)+Hh[i+1,j]*a)*(1-b)+(Hh[i,j+1]*(1-a)+Hh[i+1,j+1]*a)*b
hr=lambda s:gh(s,0)
import functools
@functools.lru_cache(None)
def wp(s,v):return at(s,v)
# ---- 平面（s,v）
MED=1.05;C_,D__,E_=1.3,4.35,7.4;K_=8.0
CROSS=169.
sys.path.insert(0,'/tmp/x/v5')
from plan4 import mouth,MO
M={k:mouth(k) for k in MO};
RD=back(unary_union([shape(f['geometry']).buffer(0) for f in load('路面') if '灯火巷' in f['properties']['material']]).intersection(Polygon([at(s,-5) for s in range(185,262,3)]+[at(s,-75) for s in range(261,184,-3)])))
VE=-62.
_cut=Polygon([(209.95,-17.3),(210.5,-26.35),(215.5,-26.35),(215.5,-17.3)])
M['灯']['J4']=M['灯']['J']
M['灯']['J']=unary_union([M['灯']['J'].intersection(box(150,-17.5,250,0)),RD.intersection(box(150,VE,250,-17.4)).difference(_cut)]).buffer(.03).buffer(-.03)
_kn=[(199.655,-15.25),(200.818,-19.75)];M['灯']['J']=M['灯']['J'].difference(Polygon(_kn+[(190,-19.75),(190,-15.25)])).union(Polygon(_kn+[(203.5,-19.75),(203.5,-15.25)])).buffer(.01).buffer(-.01)      # 东边路缘接头拉直
Jl,Ll=M['匠']['J'],M['灯']['J'];Jn=Jl.union(Ll);ISL=unary_union([M[k]['isl'] for k in MO])
XB={'匠':(10.0,13.0),'灯':(10.0,13.0)}       # 走路过巷口的那一条，离大街中线
XING=unary_union([box(150,min(M[k]['sg']*a,M[k]['sg']*b),240,max(M[k]['sg']*a,M[k]['sg']*b)).intersection(M[k]['J'].buffer(.9)) for k,(a,b) in XB.items()])
BAY=Polygon([(107,-7.9),(116.5,-10.05),(130,-10.05),(138,-7.9)])
# 原来的人行道（世界坐标）换到 s,v
PV=[]
for f in load('路面'):
  if '人行道' in f['properties']['material']:
    g=shape(f['geometry']).buffer(0)
    if g.distance(Point(at(177,0)))<110:PV.append(g)
fw=Polygon([at(s,-16) for s in range(85,275,3)]+[at(s,16) for s in range(273,84,-3)])
def _old(g):return shapely.segmentize(g,1.).__class__ and transform(lambda x,y:tuple(np.array([sv(p) for p in zip(x,y)]).T),shapely.segmentize(g,1.))
old=unary_union([back(g.intersection(fw)) for g in PV]).buffer(0)
old=old.difference(box(0,-7.95,400,7.95)).intersection(box(S0_,-16,S1_,16))
OB=[]
for f in load('房子'):
  g=shape(f['geometry'])
  if g.distance(Point(at(205,-10)))<90:OB.append((f['properties'].get('id'),back(g.intersection(Polygon([at(s,-70) for s in range(85,275,3)]+[at(s,40) for s in range(273,84,-3)]))).buffer(0)))
PV2=unary_union([back(g.intersection(Polygon([at(s,-66) for s in range(150,262,3)]+[at(s,31) for s in range(261,149,-3)]))) for g in PV]).buffer(0).union(_cut.buffer(.3).intersection(box(209,-26.35,215,-17)))
# 巷口两边：原来的人行道，补到新的路缘；匠人巷西边连到房子墙边，一次铺干净
H17731=dict(OB)[17731]
GAP=Polygon([(193.,9.5),(204.5,9.5),(204.5,24.5),(203.,31),(193.,31)]).difference(Jl)
pave=old.union(PV2).union(GAP).union(box(165,8,212,10.9)).union(box(186,-10.9,222,-8)).union(M['匠']['L'].buffer(4.3).intersection(box(165,8,200,22))).union(M['灯']['H'].buffer(3.5).intersection(box(200,-22,222,-8))).union(M['灯']['L'].buffer(3.2).intersection(box(186,-24,206,-8)))
pave=pave.buffer(.35,join_style=2).buffer(-.35,join_style=2).difference(unary_union([g for _,g in OB]))
GREEN=[back(shape(f['geometry'])).buffer(0) for f in load('地块') if f['properties']['kind'] in('garden','jgarden') and shape(f['geometry']).distance(Point(at(195,0)))<60]
pave=pave.difference(unary_union(GREEN)).difference(Jn).difference(BAY).intersection(box(S0_,VE,S1_,31)).difference(box(0,-8,400,8)).buffer(-.05).buffer(.05)
pave=unary_union([g for g in getattr(pave,'geoms',[pave]) if g.area>1.5])
# 紫房子门前的小空地（围栏和房子中间）：以前是黑的泥地和碎石板，现在跟人行道一起铺平
_fc=unary_union([back(shape(f['geometry'])).buffer(0) for f in load('地块') if f['properties']['kind']=='plaza' and shape(f['geometry']).distance(Point(at(196,-34.5)))<.5])
_fn=unary_union([back(shape(f['geometry'])) for f in load('线状物') if shape(f['geometry']).distance(Point(at(196,-32.2)))<2]).buffer(.14,cap_style='flat')
FC=_fc.buffer(.25).difference(unary_union([g for _,g in OB]).buffer(.02)).difference(_fn).difference(Jn)
pave=unary_union([pave,max(Cc_(FC),key=lambda q:q.area)]).buffer(.03).buffer(-.03).difference(unary_union([g for _,g in OB]))
pave=pave.difference(box(165,-80,181.2,-20))      # 灯火巷东边的横路：照原来，不换
_z=box(206,-34,224,-8.5);_q=_z.difference(pave).difference(Jn);_q2=_q.buffer(-2.2,join_style=1).buffer(2.2,quad_segs=24);pave=unary_union([pave,_q.difference(_q2).intersection(box(208,-33,222.5,-9.5))]).buffer(.02).buffer(-.02)
# 种东西的地方：匠人巷西边，房子和人行道中间一条，离墙 1.3 米、离路缘至少 2.6 米
BED=Polygon([(199.3,15.2),(203.0,15.2),(203.0,23.6),(202.3,23.6)]).difference(Jl.buffer(3.0)).buffer(-.5).buffer(.5,quad_segs=10)
road=box(S0_,-8.05,S1_,8.05).union(BAY)
parts=[]
def tris(g,step):
  if g.is_empty:return []
  o=[];x0,y0,x1,y1=g.bounds
  for i in np.arange(math.floor(x0/step)*step,x1,step):
    st=g.intersection(box(i,y0-1,i+step,y1+1))
    for j in np.arange(math.floor(y0/step)*step,y1,step):
      c=st.intersection(box(i,j,i+step,j+step))
      for p in getattr(c,'geoms',[c]):
        if p.geom_type!='Polygon' or p.area<1e-5:continue
        if len(p.exterior.coords)==5 and not p.interiors and abs(p.area-step*step)<1e-6:q=list(p.exterior.coords);o+=[q[:3],[q[0],q[2],q[3]]];continue
        for t in shapely.constrained_delaunay_triangles(p).geoms:o.append(list(t.exterior.coords)[:3])
  return o
def emit(name,T,col,h,kind=0):   # T 世界三角（s,v）
  V=[];U=[]
  for t in T:
    w=[(*wp(round(a,4),round(b,4)),h(a,b)) for a,b in t];a,b,c=[np.array((x,y,z)) for x,z,y in w]
    if np.cross(b-a,c-a)[1]>0:b,c=c,b;t=[t[0],t[2],t[1]]     # Godot 顺时针是正面
    V+=[*a,*b,*c];U+=[round(float(x),3) for q in t for x in q]
  parts.append(dict(name=name,v=[round(float(x),4) for x in V],u=U,c=col,k=kind))
def wall(name,ring,col,h0,h1):
  V=[]
  for (a,b),(c,d) in zip(ring,ring[1:]):
    p=[np.array((*wp(round(a,4),round(b,4)),0))[[0,2,1]] for a,b in((a,b),(c,d))];A_,B_=p[0].copy(),p[1].copy()
    a0,a1,b0,b1=h0(a,b),h1(a,b),h0(c,d),h1(c,d);q=[A_+[0,a0,0],B_+[0,b0,0],B_+[0,b1,0],A_+[0,a1,0]]
    V+=[*q[0],*q[1],*q[2],*q[0],*q[2],*q[3]]
  parts.append(dict(name=name,v=[round(float(x),4) for x in V],c=col,k=9))
AM={1:27.,-1:32.};D13={1:.10,-1:-.16}
Jd={1:Jl,-1:Ll}
CL=back(LineString([f for f in roads if f['properties'].get('name')=='灯火巷'][0]['geometry']['coordinates']));_cl=np.array([(c[1],c[0]) for c in CL.coords]);_cl=_cl[_cl[:,0].argsort()]
cls=lambda v:float(np.interp(v,_cl[:,0],_cl[:,1]))
# 灯火巷的坡：过街 8 到 13 米每米 3.5 厘米，13 到 16 米慢慢变，往后每米 9.5 厘米，一直到碰到原来的坡
GR=.095
_a=np.arange(8,75,.25);_o=np.array([gh(cls(-a),-a) for a in _a]);_o=np.convolve(np.r_[np.repeat(_o[0],8),_o,np.repeat(_o[-1],8)],np.ones(17)/17,'valid')
_g=np.interp(_a,[8,12.4,14.4],[.035,.035,GR]);_n=hr(cls(-8))-np.r_[0,np.cumsum((_g[1:]+_g[:-1])/2*.25)]
_k=int(np.argmax((_n<=_o)&(_a>18)));AJ=float(_a[_k]);_n[_k:]=_o[_k:];_ns=np.convolve(np.r_[np.repeat(_n[0],6),_n,np.repeat(_n[-1],6)],np.ones(13)/13,'valid');_n=np.where(_a>14.5,_ns,_n);_sl=-np.diff(_n)/.25;print('坡',[(round(float(_a[i])),round(float(_sl[i])*100,1)) for i in range(0,240,12)])
NL=lambda a:float(np.interp(a,_a,_n));OL=lambda a:float(np.interp(a,_a,_o))
print('高出',[(a,round(NL(a)-OL(a),2)) for a in range(8,66,4)],'原坡%',[round((OL(a)-OL(a+8))/8*100,1) for a in range(13,64,8)]);print('灯火巷新的坡碰到旧坡: 离大街中线',AJ,'最陡',round(float(-np.diff(_n).min()/.25*100),1),'%','原来 13 米处',round(OL(13),2),'现在',round(NL(13),2))
LCL=LineString([(s,v) for v,s in _cl]);SQSIDE=lambda s,v:s>cls(v)
def field(s,v):
  a=abs(v)
  if a<=8:return hr(s)
  if v>0:
    if a<=13:return hr(s)+.10*(a-8)/5
    w=min(1,(a-13)/14);return (1-w)*(hr(s)+.10)+w*gh(s,v)
  w=max(0,min(1,(a-13)/10));u=max(0,min(1,(a-55)/6.5));return (hr(s)-hr(cls(-8)))*(1-w)+NL(a)+u*(gh(s,v)-OL(a))
@functools.lru_cache(None)
def gsm(s,v):return float(np.mean([gh(s-.26*q,v+q) for q in(-4,-3,-2,-1,0,1,2,3,4)]))     # 沿巷子抹平的地面
@functools.lru_cache(None)
def base(s,v):
  if abs(v)<=8:return hr(s)
  if v>0 and not 168<s<224:return max(hr(s),gh(s,v)) if abs(v)<13 else gh(s,v) if abs(v)<16 else hr(s)
  if v<0 and s>216 and v>-12.3:return hr(s)-.02*(abs(v)-8)*min(1,(s-216)/6)*0+0
  if v<0 and not 180<s<236:return hr(s)
  d=Jd[1 if v>0 else -1].distance(Point(s,v))
  if v<0 and SQSIDE(s,v):                                            # 靠广场的人行道：跟巷子一样的坡，往外高 2%，不跟着旧地面起伏
    w=max(0,min(1,(abs(v)-55)/6));q=max(0,min(1,(-12.3-v)/5))*max(0,1-max(0,s-216)/8) if s>216 else 1
    return field(s,v)+.02*min(d,5)*(1-w)*q+w*(gh(s,v)-field(s,v))*max(0,min(1,(d-.3)/3))
  l=max(0,min(1,(d-.5)/4.5));l=l*l*(3-2*l);return (1-l)*field(s,v)+l*(gh(s,v) if v>0 or v>-13 else gsm(s,v))
lanes_h=lambda s,v:base(s,v)+.11+.025*max(0,min(1,(abs(v)-20)/4))
XL=Jn.boundary
@functools.lru_cache(None)
def drop(s,v):       # 过街的地方路缘降平
  p=Point(s,v);d=XING.distance(p)
  if d>1.:return 0.
  q=max(0,1-Jn.distance(p)/1.3);return .1*q*(1-d)
_sg5=lambda s,v:float(np.interp(s,[0,247,250.5,252.5,256,258,262,400],[0,247,251.5,251.5,257,257,262,400])) if v<-8 else s      # 两扇店门前 2 米平
def pave_h(s,v):return base(_sg5(s,v),v)+.231-drop(round(s,3),round(v,3))
def isl_h(s,v):
  d=XING.distance(Point(s,v));return base(s,v)+.11+(.025 if d<=0 else .025+.115*min(1,d/.7))
rh=lambda s,v:hr(s)+.109
Z5_=unary_union([box(172,-80,262,-8.05),box(172,8.05,216,40)])
_tr=tris
_trz=lambda g,step:_tr(g.intersection(Z5_),step)
tris=_trz;KN={1:[],-1:[247.,250.5,252.5,256.,258.,262.]}
exec(open('/tmp/x/v6/cutk.py').read())
emit('road',tris(road,2.),'#8b8f92',rh,1)
LV=unary_union([Jn,pave.intersection(box(170,VE,232,31)).difference(box(0,-8.1,400,8.1))])
emit('pave',tris(pave.difference(BED).difference(LV),2.),'#d9ccb4',pave_h,2);emit('pave',tris(pave.difference(BED).intersection(LV),1.),'#d9ccb4',pave_h,2)
emit('laneJ',tris(Jl.difference(ISL),1.),'#b9a88f',lanes_h,4);emit('laneL',tris(Ll.difference(ISL),1.),'#bb8f7c',lanes_h,4)
# 路缘石
kerb=pave.buffer(0);rim=None
near=road.union(Jn).buffer(.12);rimz=kerb.boundary.intersection(near).intersection(box(S0_,VE+.1,S1_,30.9)).intersection(Z5_)
kb=rimz.buffer(.2).intersection(kerb);emit('kerb',tris(kb,1.),'#a89b88',lambda s,v:pave_h(s,v)+.004,0)
for l in getattr(shapely.segmentize(rimz,1.),'geoms',[rimz]):
  c=list(addk(l).coords);wall('kerbside',c,'#8f8474',lambda s,v:base(s,v)-.05,lambda s,v:pave_h(s,v)+.004)
# 等候岛：跟着车走的弯做，边上一圈浅色石，走路那一段降平
ik=ISL.difference(ISL.buffer(-.22));emit('islkerb',tris(ik,.5),'#e4d8bd',isl_h,0)
sf=ISL.buffer(-.22);PL=unary_union([M['匠']['isl'].intersection(box(150,14.0,240,40)),M['灯']['isl'].intersection(box(150,-40,240,-14.0))]).buffer(-.55).buffer(.0)
PL=unary_union([g.buffer(-.15).buffer(.15) for g in getattr(PL,'geoms',[PL]) if g.area>1.2]) if not PL.is_empty else PL
emit('islpave',tris(sf.difference(PL),.5),'#c3a07c',isl_h,3)
if not PL.is_empty:emit('soil',tris(PL,.5),'#6f8f4a',lambda s,v:isl_h(s,v)+.03,5)
for g in getattr(ISL,'geoms',[ISL]):
  c=list(shapely.segmentize(g.exterior,.5).coords);wall('islside',c,'#b3a78f',lambda s,v:base(s,v),isl_h)
emit('soil',tris(BED.buffer(-.14),1.),'#6f8f4a',lambda s,v:pave_h(s,v)+.05,5);emit('bedkerb',tris(BED.difference(BED.buffer(-.14)),.5),'#b9ad99',lambda s,v:pave_h(s,v)+.09,0)
for r in(BED,BED.buffer(-.14)):wall('bedside',list(shapely.segmentize(r.exterior,.5).coords),'#9f9482',lambda s,v:pave_h(s,v)-.02,lambda s,v:pave_h(s,v)+.09)
# 绿带
med=box(S0_,-MED,S1_,MED).difference(box(CROSS-1.85,-3,CROSS+1.85,3));meds=[]
for p in med.geoms:meds.append(p.buffer(-.9).buffer(.9,quad_segs=10) if False else p)
md=[]
for p in med.geoms:
  x0,_,x1,_=p.bounds;md.append(box(x0,-MED,x1,MED).buffer(-.45).buffer(.45,quad_segs=10))
md=unary_union(md)
mt=lambda s,v:hr(s)+.28
emit('medkerb',tris(md.difference(md.buffer(-.18)),1.),'#b9ad99',mt,0);emit('soil',tris(md.buffer(-.18),1.),'#6f8f4a',lambda s,v:hr(s)+.32,5)
for p in []:
  c=list(shapely.segmentize(p.exterior,1.).coords);wall('medside',c,'#9f9482',lambda s,v:hr(s),mt)
RF=box(CROSS-1.85,-MED,CROSS+1.85,MED);emit('refuge',tris(RF,1.),'#c3a07c',lambda s,v:hr(s)+.135,3)
# 线
W_='#f1efe6';ln=lambda s,v:hr(s)+.130
def stripe(a,b,v,w=.14):emit('line',tris(box(a,v-w/2,b,v+w/2),2.),W_,ln,0)
ZB=(CROSS-1.6,CROSS+1.6)
for sg in(-1,1):
  for a,b in((S0_,ZB[0]-1.68),(ZB[1]+1.68,S1_)):
    L=box(a,-.07,b,.07)
    for x in np.arange(a,b-3,10.):stripe(x,x+4,sg*D__)
  _q=[M['匠'],M['灯']][sg<0]['J'].bounds;lip=[(_q[0]+.3,_q[2]-.3)] if sg>0 else [(M['灯']['lo'][1][0]+.3,M['灯']['hi'][1][0]-.3)]
  if sg>0:lip=[(M['匠']['lo'][1][0]+.3,M['匠']['hi'][1][0]-.3)]
  gaps=sorted(lip+([(107,138)] if sg<0 and OPT=='A' else [])+[(ZB[0]-1.68,ZB[1]+1.68)]);x=S0_
  for a,b in gaps+[(S1_,S1_)]:
    if a>x:stripe(x,a,sg*E_)
    x=b
  for a,b in lip:
    for x in np.arange(a+.3,b-.5,1.5):stripe(x,x+.6,sg*E_)
  if sg<0 and OPT=='A':
    for x in np.arange(107.5,137.5,2.):stripe(x,x+1,sg*E_)
  for x in np.arange(1.15,7.7,.9):emit('zebra',tris(box(ZB[0],sg*x-.225 if sg>0 else -x-.225,ZB[1],sg*x+.225 if sg>0 else -x+.225),2.),W_,ln,0)
  # 停车线
  s=ZB[0]-1.5 if sg<0 else ZB[1]+1.5;emit('stop',tris(box(s-.17,*sorted((sg*1.25,sg*E_)),s+.17,*[]) if False else box(s-.17,min(sg*1.25,sg*E_),s+.17,max(sg*1.25,sg*E_)),2.),W_,ln,0)
# 巴士停位
if OPT=='A':b=box(116.5,-9.9,130,-7.5)
else:b=box(116.5,-7.25,130,-4.6)
emit('bus',tris(b.difference(b.buffer(-.13)),2.),'#e8b73c',ln,0)
# 巷口：斑马线、让行线、导流线、箭头
LN=lambda s,v:lanes_h(s,v)+.022
def paint(g,step=1.):
  if not g.is_empty:emit('paint',tris(g,step),W_,LN,0)
def raw(name,Q,col):           # Q: 四边形，世界坐标 (x,y,z)
  V=[]
  for q in Q:
    q=[np.array(a,float) for a in q]
    for i in range(1,len(q)-1):V+=[*q[0],*q[i],*q[i+1]]
  parts.append(dict(name=name,v=[round(float(x),4) for x in V],c=col,k=9))
exec(open('/tmp/x/v6/marks.py').read())
for k,m in M.items():
  sg=m['sg'];a0,a1=XB[k];drive=m['J'].difference(ISL.buffer(.25)).buffer(-.25)
  x0,_,x1,_=m['J'].intersection(box(0,min(sg*a0,sg*a1),400,max(sg*a0,sg*a1))).bounds
  zz=unary_union([box(x,min(sg*a0,sg*a1),x+.45,max(sg*a0,sg*a1)) for x in np.arange(x0+.2,x1,.9)]).intersection(drive)
  paint(unary_union([g for g in getattr(zz,'geoms',[zz]) if g.area>.75]))
  # 走线（离路缘）：进、出
  Ex=m['L'] if m['ent']=='hi' else m['H'];En=m['H'] if m['ent']=='hi' else m['L']
  corr=Ex.buffer(4.2,quad_segs=20).difference(Ex.buffer(.35)).intersection(m['J'])
  # 岛尖往后：两条线收成一条中线，中间斜线
  core=m['core'];iv=m['isl'].bounds;tip=iv[3] if sg>0 else -iv[1]
  ax=LineString([m['L'].interpolate(0)]) if False else None
  E=m['E'];sh={'匠':0.,'灯':-1.3}[k];e0=tip+.9;e1=tip+7.5
  mid=lambda a:((E('lo',a)+.12)+(E('hi',a)))/2+sh*max(0,min(1,(a-e0)/(e1-e0)))*1.03
  cw=lambda a:(core.intersection(LineString([(150,sg*a),(240,sg*a)])).bounds)
  A_=np.arange(e0,e1+.01,.3);le,ri=[],[]
  b0=cw(e0)
  for a in A_:
    t=(a-e0)/(e1-e0);c=mid(a);h0=(b0[2]-b0[0])/2;c0=(b0[0]+b0[2])/2+(E('lo',a)-E('lo',e0));cc=c0*(1-t)**2+c*(1-(1-t)**2);h=h0*(1-t)+.02
    le.append((cc-h,sg*a));ri.append((cc+h,sg*a))
  _T=m.get('T',99.);_f=min(e1,_T-.2);_q0=(le[0][0]+ri[0][0])/2;_q1=mid(_f) if _T>50 else (E('lo',_f)+E('hi',_f))/2;_m0=mid
  _sl=(_m0(_f+1.)-_m0(_f))*(_f-e0) if _T>50 else _q1-_q0
  def mid(a,_m0=_m0,_q0=_q0,_q1=_q1,e0=e0,_f=_f,_sl=_sl):        # 从岛尖顺顺地接到中线，没有折角
    if a>_f:return _m0(a)
    t=max(0.,(a-e0)/(_f-e0));h=t*t*(3-2*t);return _q0*(1-h)+_q1*h+(t**3-2*t*t+t)*(_q1-_q0)+(t**3-t*t)*_sl
  Zn=LineString([(mid(a),sg*a) for a in np.linspace(e0,_f,15)]).buffer(.075,cap_style='flat');paint(Zn,.5)      # 岛尖往后：一条顺的实线
  a=e1+.3
  while a<(30. if sg>0 else 27.):b=min(a+3,31);paint(LineString([(mid(a),sg*a),(mid(b),sg*b)]).buffer(.07,cap_style='flat'));a+=5
  m['mid']=mid;m['next']=a
  mouthmarks(m,sg,E,m['ent'],m['isl'],Zn,mid,e0,paint,str(k))
exec(open('/tmp/x/v5/lines5.py').read())
# 盲道
YL='#eab23a'
def yel(g):emit('tact',tris(g.intersection(pave.union(ISL.buffer(-.25)).union(RF)),.5),YL,lambda s,v:(hr(s)+.143 if abs(v)<2 else isl_h(s,v)+.008 if ISL.distance(Point(s,v))<.01 else pave_h(s,v)+.008),6)
def yy(k):   # 盲道在巷口的弯：走到过街那一条的中间
  m=M[k];y=sum(XB[k])/2;q=m['J'].intersection(LineString([(150,m['sg']*y),(240,m['sg']*y)])).bounds;return q[0],q[2],y
TC=[]
for sg,k in((-1,'灯'),(1,'匠')):
  x0,x1,y=yy(k);pts=[(S0_,sg*9.9)]+([(104,-9.9),(113,-12.55),(133,-12.55),(141,-9.9)] if sg<0 else [])+[(x0-5.5,sg*9.9),(x0-3.4,sg*y),(x1+3.4,sg*y),(x1+5.5,sg*9.9),(S1_,sg*9.9)]
  yel(LineString(pts).buffer(.15,cap_style='flat',join_style='mitre'))
  z=box(150,min(sg*(y-1.3),sg*(y+1.3)),240,max(sg*(y-1.3),sg*(y+1.3)))
  yel(Jn.buffer(.95).difference(Jn.buffer(.35)).intersection(z));yel(M[k]['isl'].buffer(-.3).difference(M[k]['isl'].buffer(-.85)).intersection(z))
  yel(box(CROSS-1.6,min(sg*8.35,sg*8.95),CROSS+1.6,max(sg*8.35,sg*8.95)));yel(box(CROSS-.15,min(sg*8.9,sg*9.9),CROSS+.15,max(sg*8.9,sg*9.9)))
  yel(box(CROSS-1.6,min(sg*.4,sg*.95),CROSS+1.6,max(sg*.4,sg*.95)))
# 巴士和候车亭（示意）
def raw(name,Q,col):           # Q: 四边形，世界坐标 (x,y,z)
  V=[]
  for q in Q:
    q=[np.array(a,float) for a in q]
    for i in range(1,len(q)-1):V+=[*q[0],*q[i],*q[i+1]]
  parts.append(dict(name=name,v=[round(float(x),4) for x in V],c=col,k=9))
def frame(s,v,f):
  a=np.array(at(s,v));t=np.array(at(s+1,0))-np.array(at(s-1,0));t/=np.linalg.norm(t);t*=f;r=np.array([-t[1],t[0]]);sl=(hr(s+4)-hr(s-4))/8*f
  return lambda x,y,z:(a[0]+t[0]*x+r[0]*z,hr(s)+.109+sl*x+y,a[1]+t[1]*x+r[1]*z)
def rrect(x0,x1,y0,y1,r,n=5):
  o=[]
  for cx,cy,a0 in((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)):
    for k in range(n+1):a=math.radians(a0+90*k/n);o.append((cx+r*math.cos(a),cy+r*math.sin(a)))
  return o
def bus(s,v,f):
  F=frame(s,v,f);X0,X1=-3.9,3.9
  def sec(x):
    e=max(0,abs(x)-3.45)/.45;k=.32*(1-math.sqrt(max(0,1-e*e)));h=1.16-k*.8;t=2.95-k*1.2;b=.38+k*.5;r=.3
    w=[(h*.97,b),(h,b+.12),(h,1.18)];up=[(h,1.18),(h,2.0),(h*.985,t-r)]+[(h*.985-r+r*math.cos(a),t-r+r*math.sin(a)) for a in np.linspace(0,math.pi/2,6)[1:]]
    return w,up
  xs=[-3.9,-3.85,-3.75,-3.6,-3.45]+list(np.linspace(-3,3,7))+[3.45,3.6,3.75,3.85,3.9];G_=[];U_=[]
  for a,b in zip(xs,xs[1:]):
    for k,out in((0,G_),(1,U_)):
      p,q=sec(a)[k],sec(b)[k]
      for i in range(len(p)-1):
        for sg in(1,-1):out.append([F(a,p[i][1],sg*p[i][0]),F(b,q[i][1],sg*q[i][0]),F(b,q[i+1][1],sg*q[i+1][0]),F(a,p[i+1][1],sg*p[i+1][0])])
      if k:
        for sg in(1,):out.append([F(a,p[-1][1],-p[-1][0]),F(b,q[-1][1],-q[-1][0]),F(b,q[-1][1],q[-1][0]),F(a,p[-1][1],p[-1][0])])
  for x in(-3.9,3.9):
    for k,out in((0,G_),(1,U_)):
      p=sec(x)[k]
      for i in range(len(p)-1):out.append([F(x,p[i][1],-p[i][0]),F(x,p[i][1],p[i][0]),F(x,p[i+1][1],p[i+1][0]),F(x,p[i+1][1],-p[i+1][0])])
  raw('bus_g',G_,'#3c8a55');raw('bus_c',U_,'#f2e8d2')
  gl=[];fr=[]
  for sg in(1,-1):
    for x in(-2.75,-1.5,-.25,1.0,2.35):
      w=.52 if x<2 else .48;y0=1.32 if x<2 or sg>0 else .62
      fr.append([F(a,b,sg*1.166) for a,b in rrect(x-w-.05,x+w+.05,y0-.05,2.37,.2)]);gl.append([F(a,b,sg*1.172) for a,b in rrect(x-w,x+w,y0,2.32,.17)])
  for x,y0 in((3.91,1.35),(-3.91,1.45)):gl.append([F(x,b,a) for a,b in rrect(-.78,.78,y0,2.4,.2)])
  raw('bus_f',fr,'#4b5a52');raw('bus_w',gl,'#6f8ea6')
  raw('bus_l',[[F(3.915,b,a+z) for a,b in rrect(-.15,.15,.78,.96,.08)] for z in(-.72,.72)],'#fff3cf');raw('bus_r',[[F(-3.915,b,a+z) for a,b in rrect(-.11,.11,.8,1.05,.05)] for z in(-.74,.74)],'#c8452f')
  T_=[];R_=[];H_=[]
  for x in(-2.45,2.55):
    for sg in(1,-1):
      c=[(x+.44*math.cos(a),.44+.44*math.sin(a)) for a in np.linspace(0,2*math.pi,25)[:-1]];T_.append([F(a,b,sg*1.175) for a,b in c]);R_.append([F(x+(a-x)*.62,.44+(b-.44)*.62,sg*1.18) for a,b in c]);H_.append([F(x+(a-x)*.40,.44+(b-.44)*.40,sg*1.185) for a,b in c])
      for (a,b),(c_,d) in zip(c,c[1:]+c[:1]):T_.append([F(a,b,sg*1.175),F(c_,d,sg*1.175),F(c_,d,sg*.9),F(a,b,sg*.9)])
  raw('bus_t',T_,'#2c2c30');raw('bus_rim',R_,'#efe6d2');raw('bus_hub',H_,'#3c8a55')
def bx(F,x0,x1,y0,y1,z0,z1):
  c=lambda a,b,d:F((x0,x1)[a],(y0,y1)[b],(z0,z1)[d]);return [[c(0,0,0),c(1,0,0),c(1,1,0),c(0,1,0)],[c(0,0,1),c(1,0,1),c(1,1,1),c(0,1,1)],[c(0,0,0),c(0,0,1),c(0,1,1),c(0,1,0)],[c(1,0,0),c(1,0,1),c(1,1,1),c(1,1,0)],[c(0,1,0),c(1,1,0),c(1,1,1),c(0,1,1)],[c(0,0,0),c(1,0,0),c(1,0,1),c(0,0,1)]]
def shelter(s,v):               # 背朝房子：z+ 是往北（路）
  F=frame(s,v,1);g=[]
  sd=1 if (np.array(F(0,0,1))[[0,2]]-np.array(F(0,0,0))[[0,2]])@(np.array(at(s,0))-np.array(at(s,v)))>0 else -1
  B=lambda *a:bx(F,a[0],a[1],a[2]+.12,a[3]+.12,*sorted((sd*a[4],sd*a[5])))
  g+=B(-1.95,-1.87,0,2.4,-.55,-.47)+B(1.87,1.95,0,2.4,-.55,-.47)+B(-.04,.04,0,2.4,-.55,-.47)+B(-1.95,-1.87,0,2.4,.3,.38)+B(1.87,1.95,0,2.4,.3,.38)+B(-2.1,2.1,2.4,2.5,-.65,.7)+B(-1.9,1.9,.35,.42,-.54,-.5)
  raw('sh_g',g,'#3d6b50');raw('sh_roof',B(-2.14,2.14,2.5,2.56,-.69,.74),'#5d9670');raw('sh_b',B(-1.6,1.6,.42,.49,-.42,-.02)+B(-1.5,-1.4,0,.42,-.35,-.1)+B(1.4,1.5,0,.42,-.35,-.1),'#b98a5c')
  raw('sh_p',B(2.55,2.62,0,2.5,.45,.52),'#3d6b50');raw('sh_s',B(2.3,2.87,2.05,2.6,.46,.51),'#f2e8d2')
# 柱子：斑马线缺口两根、岛的走路那一段四角
def post(s,v,z):
  F=lambda x,y,w:(at(s,v)[0]+x,z+y,at(s,v)[1]+w);n=10;c=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)];Q=[]
  def ring(r0,y0,r1,y1):
    for (a,b),(c_,d) in zip(c,c[1:]+c[:1]):Q.append([F(a*r0,y0,b*r0),F(c_*r0,y0,d*r0),F(c_*r1,y1,d*r1),F(a*r1,y1,b*r1)])
  for p in((.075,0,.06,.05),(.06,.05,.055,.78),(.055,.78,.07,.8),(.07,.8,.07,.86),(.07,.86,.03,.92),(.03,.92,.001,.93)):ring(*p)
  raw('post',Q,'#3d6b50');Q=[];ring(.0585,.6,.058,.68);raw('postw',Q,'#f4ecd6')
for v in(-.0,):
  for d in():post(CROSS+d,v,hr(CROSS)+.135)
for k,m in M.items():
  sg=m['sg'];
  for a in(XB[k][0]-.25,XB[k][1]+.25):
    b=m['isl'].intersection(LineString([(150,sg*a),(240,sg*a)])).bounds
    for x in(b[0]+.42,b[2]-.42):post(x,sg*a,isl_h(x,sg*a))
# 东西的位置
things=dict(hedge=[],lamp=[],car=[])
def W3(s,v,h):x,z=at(s,v);return [round(float(x),3),round(float(h),3),round(float(z),3)]
rng=np.random.default_rng(3)
for p in []:
  x0,_,x1,_=p.bounds;low=3.5
  for x in np.arange(x0+1.0,x1-.9,.62):
    for v in(-.34,.34):
     if min(abs(x-CROSS),99)>3.:things['hedge'].append([*W3(x+rng.uniform(-.12,.12),v+rng.uniform(-.07,.07),hr(x)+.30),float(rng.uniform(.85,1.15)),float(rng.uniform(0,6.28))])
for g_ in [PL,BED]:
  for g in getattr(g_,'geoms',[g_]):
    if g.is_empty:continue
    x0,y0,x1,y1=g.bounds;q=g.buffer(-.32)
    for x in np.arange(x0,x1,.62):
      for y in np.arange(y0,y1,.62):
        p=Point(x+rng.uniform(-.14,.14),y+rng.uniform(-.14,.14))
        if q.contains(p) and rng.random()<.86:things['hedge'].append([*W3(p.x,p.y,(isl_h(p.x,p.y) if g_ is PL else pave_h(p.x,p.y))+.02),float(rng.uniform(.62,1.05)),float(rng.uniform(0,6.28))])
exec(open('/tmp/x/v5/square5.py').read())
dr=lambda s:math.atan2(*(np.array(at(s-1,0))-np.array(at(s+1,0)))[::-1])
things['cars']=[[*W3(s,v,hr(s)+.11),dr(s)+(0 if v<0 else math.pi),k] for s,v,k in((214,2.9,0),(236,-5.9,1),(150,5.9,2),(141,-2.9,1),(0,0,0)) if s]
things['bus']=[]
_p=(187.2,11.3);things['zm']=[*W3(*_p,isl_h(*_p)),dr(187.2)]
exec(open('/tmp/x/v5/erase5.py').read().replace('/tmp/g/v/geo.json','/tmp/x/v6/geo5b.json'))
json.dump(MARKS,open('/tmp/x/v6/marks_5.json','w'))
