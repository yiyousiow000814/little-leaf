# 站前街整条街，一段一段算：W="起,止,编号" python3 geo6.py
import os,sys,io
exec(open('/tmp/x/v6/all6.py').read().split("if __name__=='__main__'")[0])
import functools
from scipy.ndimage import gaussian_filter1d as gf
S0_,S1_,WN=os.environ['W'].split(',');S0_,S1_=float(S0_),float(S1_)
H_=np.load('/tmp/x/v6/h.npy')
def gh(s,v):
  s=min(max(s,-4),1092.99);v=min(max(v,-60),46.99);i,j=int(math.floor(s)),int(math.floor(v));a,b=s-i,v-j;i+=4;j+=60
  return float((H_[i,j]*(1-a)+H_[i+1,j]*a)*(1-b)+(H_[i,j+1]*(1-a)+H_[i+1,j+1]*a)*b)
# 小巷868：旧地形的大土包是资料的错，削平（整平那条线照同一个高度做）；从街边 61.1 匀匀升到 z=7050 的 64.5
H0_=H_.copy()
for _i in range(844,890):
  for _v in range(9,47):
    _t=61.1+(64.5-61.1)*min(1,(_v-9)/36.7)+.9*max(0,min(1,(_i-878)/8));_r=H_[_i+4,_v+60]
    if _r>_t:_w=max(0,min(1,(_i-843)/5))*max(0,min(1,(890-_i)/5))*min(1,(_v-7.5)/2);H_[_i+4,_v+60]=_r*(1-_w)+_t*_w
_s=np.arange(-4,1094);_c=H_[:,60];_ok=~((_s>493)&(_s<512));_r=np.interp(_s,_s[_ok],_c[_ok]);_g=gf(_r,8.)
_w=np.clip(np.minimum((_s-262)/14,1),0,1)*np.clip((1070-_s)/12,0,1);_w=np.where(_s<102.4,0,_w);HR=_r*(1-_w)+_g*_w
hr=lambda s:float(np.interp(s,_s,HR))
@functools.lru_cache(None)
def wp(s,v):return at(s,v)
_src=open('/tmp/x/v5/geo5.py').read()
def cut(a,b):i=_src.index(a);return _src[i:_src.index(b,i)]
parts=[]
exec(cut('def tris(','AM={1:27.'))
exec(cut('def raw(name','def bus('));exec(cut('def bx(','def shelter('));exec(cut('def post(','for v in(-.0,)'))
Z5_=unary_union([box(172,-80,262,-8.05),box(172,8.05,216,40)])   # 这一块用第五版（灯火巷、广场、匠人巷）
_tr=tris
if WN=='b':
  def tris(g,step):return _tr(g.difference(Z5_),step)
WB=box(S0_,-45,S1_,45);inW=lambda s:S0_<=s<S1_
# ---- 高低
LN6=[]
for m in MT:
  if m['n'] in('匠人巷','灯火巷'):continue
  sg,ax=m['sg'],m['ax'];a=np.arange(8,m['top'],.5);o=np.array([gh(ax(x),sg*x) for x in a]);o=np.convolve(np.r_[np.repeat(o[0],3),o,np.repeat(o[-1],3)],np.ones(7)/7,'valid');h0=hr(ax(8));T=None
  for t in np.arange(21.5 if m['k']!='岛' else 27,m['top']-.5,1.):
    if abs(np.interp(t,a,o)-h0)/(t-9)*1.35<=.11:T=t;break
  m['T']=T or m['top']-.6;m['slope']=abs(np.interp(m['T'],a,o)-h0)/(m['T']-9)*1.35
  m['g']=(m['J'] if m['k']=='岛' else JK.intersection(box(m['s']-34,min(8*sg,sg*m['top']),m['s']+34,max(8*sg,sg*m['top']))));_xs=np.arange(7.9,m['T']+1.5,1.);m['g']=m['g'].intersection(Polygon([(ax(x)-26,sg*x) for x in _xs]+[(ax(x)+26,sg*x) for x in _xs[::-1]]).buffer(0)).intersection(box(0,-m['T']-.35,1200,m['T']+.35))
  m['g']=unary_union([q for q in Cc(m['g'].buffer(-.05).buffer(.05)) if q.distance(box(0,-8.1,1200,8.1))<.1]);shapely.prepare(m['g']);LN6.append(m)
WL=[m for m in LN6 if S0_-1<m['s']<S1_+1]
def nearL(s,v):
  b=None
  for m in WL:
    if m['sg']*v>0 and abs(s-m['s'])<40:
      d=m['g'].distance(Point(s,v))
      if b is None or d<b[0]:b=(d,m)
  return b
@functools.lru_cache(None)
def gsm(s,v):return float(np.mean([gh(s+i,v+j) for i in(-1,0,1) for j in(-1,0,1)]))
sm=lambda x:(lambda x:x*x*(3-2*x))(max(0.,min(1.,x)))
def pv(s,v):
  a=abs(v)
  if a<=8:return hr(s)
  q=gsm(s,v) if not 490<s<513 else hr(s);c=.07*(a-8);return hr(s)+max(-c,min(c,q-hr(s)))
def fld(m,s,v):
  a=abs(v)
  if a<=8:return hr(s)
  w=sm((a-9)/(m['T']-9));return hr(s)*(1-w)+w*gsm(s,v)
@functools.lru_cache(None)
def base(s,v):
  if abs(v)<=8:return hr(s)
  n=nearL(s,v)
  if n is None or n[0]>6:return pv(s,v)
  d,m=n;l=sm((d-.5)/5.);return (1-l)*fld(m,s,v)+l*pv(s,v)
_OR=unary_union([OLDROAD.difference(unary_union([q['g'] for q in LN6]).buffer(.1)).buffer(-.3).buffer(.3).intersection(unary_union([q['g'].buffer(3.) for q in LN6]))]).difference(box(0,-14,1200,14)).buffer(.3);shapely.prepare(_OR)      # 接着旧路面的那些边
_OP=P0.difference(PAVE.intersection(unary_union([q['g'].buffer(4.6) for q in LN6]))).difference(unary_union([q['g'] for q in LN6]).buffer(.1)).buffer(-.3).buffer(.3).intersection(unary_union([q['g'].buffer(4.9) for q in LN6])).difference(box(0,-17,1200,17))
_OP=_OP.intersection(unary_union([box(q['s']-60,min(q['sg']*(q['T']-.5),q['sg']*60),q['s']+60,max(q['sg']*(q['T']-.5),q['sg']*60)) for q in LN6]).union(_OR.buffer(4)));shapely.prepare(_OP)
_b0=base
@functools.lru_cache(None)
def base(s,v):                     # 巷子最里面两米：贴着旧路面，高两厘米，接头盖住旧路的碎边
  h=_b0(s,v)
  if abs(v)<12:return h
  if not _OR.is_empty and abs(v)>14:
    dd=_OR.distance(Point(s,v))
    if dd<2.9:w=1-sm((dd-1.4)/1.5);h=h*(1-w)+w*(gh(s,v)+.025)
  for m in WL:
    if m['sg']*v>0 and abs(s-m['s'])<32 and abs(v)>m['T']-2.6:
      if m['g'].distance(Point(s,v))<6.5:w=sm((abs(v)-m['T']+2.6)/1.1);return h*(1-w)+w*(gh(s,v)+.025)
  return h
XT=unary_union([m['g'].intersection(box(0,8.03 if m['sg']>0 else -11.4,1200,11.4 if m['sg']>0 else -8.03)) for m in WL if m['k']=='小'])     # 小巷口：人行道连过去
ISLW=[m for m in WL if m['isl'] is not None];XB=(10.,13.)
ZX=unary_union([m['g'].buffer(.9).intersection(box(0,min(m['sg']*10,m['sg']*13),1200,max(m['sg']*10,m['sg']*13))) for m in WL if m['k']!='小'])
ZM=unary_union([box(z-1.6,-9,z+1.6,9) for z in ZEB])
def tab(v):a=abs(v);return .112+.088*sm((a-8.05)/.9)*sm((11.35-a)/.9)
if WN=='k':
  _b1=base
  @functools.lru_cache(None)
  def base(s,v):
    h=_b1(s,v)
    if s<1050 or abs(v)<=8:return h
    if v<0:w=sm((-v-8)/2.6)*sm((s-1050)/6);return h*(1-w)+w*(gh(s,v)-.005)
    w=max(sm((v-8)/5.5),sm((s-1064)/5)*sm((v-8)/2))*sm((s-1050)/6);g=gh(s,v)
    if v>9.5 and s<1066:g=min(g,gh(s,9.5)+(v-9.5)*(.05+.24*min(1,max(0,(s-1059.5)/3.))))      # 高出来的停车石板底下的土不算
    return h*(1-w)+w*(g-.005)
@functools.lru_cache(None)
def drop(s,v):
  p=Point(s,v);r=0.;d=ZX.distance(p) if not ZX.is_empty else 9
  if d<1:r=.1*max(0,1-min(m['g'].distance(p) for m in WL if m['k']!='小')/1.3)*(1-d)
  d=ZM.distance(p)
  if d<1 and abs(v)<9.4:r=max(r,.1*max(0,1-(abs(v)-8)/1.3)*(1-d))
  if not XT.is_empty:
    d=XT.distance(p)
    if d<1.2:r=max(r,(.231-tab(v))*(1-d/1.2))
  return r
exec(open('/tmp/x/v6/flat.py').read())
KN={g:sorted({round(float(k),4) for k in _PF[g][0][:,0] if 14<k<1071}) for g in(1,-1)}
exec(open('/tmp/x/v6/cutk.py').read())
def pave_h(s,v):return base(sig(s,1 if v>0 else -1),v)+.231-drop(round(s,3),round(v,3))
lanes_h=lambda s,v:base(s,v)+.11
rh=lambda s,v:base(s,v)+.109
def isl_h(s,v):
  d=ZX.distance(Point(s,v));return base(s,v)+.11+(.025 if d<=0 else .025+.115*min(1,d/.7))
pave=PAVE.intersection(WB).intersection(unary_union([box(0,-16,1200,16)]+[box(m['s']-30,min(0,m['sg']*(m['T']+.3)),m['s']+30,max(0,m['sg']*(m['T']+.3))) for m in WL]))
pave=pave.difference(unary_union([m['g'] for m in WL]))
pave=pave.intersection(unary_union([box(0,-16,1200,16)]+[m['g'].buffer(4.6) for m in WL]))      # 巷子里只换靠近路的人行道，再过去照原来
pave=unary_union([g for g in Cc(pave.buffer(-.04).buffer(.04)) if g.area>1.])
if WN=='k':        # 北边转角：路缘画成一条顺的弧线；小缺口补平
  from scipy.interpolate import splprep,splev
  _cp=np.array([(1057.6,8.02),(1059.2,8.05),(1060.5,8.38),(1061.6,9.0),(1062.6,9.85),(1063.4,10.95),(1063.95,12.3),(1064.28,13.7),(1064.36,15.0),(1064.2,16.1)])
  _t,_=splprep(_cp.T,s=.02);_cv=[tuple(map(float,q)) for q in np.c_[splev(np.linspace(0,1,40),_t)].T] if 0 else [tuple(map(float,q)) for q in np.array(splev(np.linspace(0,1,40),_t)).T]
  _in=Polygon([(1057.6,8.021),*_cv[1:-1],(1064.2,16.1),(1062.5,16.1),(1062.5,13.),(1060.,10.9),(1057.6,10.)])      # 弧线里面
  _out=Polygon([(1057.6,7.)]+_cv+[(1064.2,18.),(1070,18.),(1070,7.)]).difference(_in.buffer(1e-6))
  pave=pave.difference(_out.buffer(0)).union(_in.buffer(0).difference(Polygon([(1057,11.02),(1060.7,11.02),(1060.7,16.2),(1057,16.2)])).intersection(shapely.LineString(_cv).buffer(1.1)))
  pave=pave.buffer(.07,join_style=2).buffer(-.07,join_style=2).buffer(-.04).buffer(.04)
  pave=unary_union([g for g in Cc(pave) if g.area>1.])
if WN=='e':pave=pave.union(box(508.6,-11.05,511.,-10.4))      # 桥头石板边上缺一口，补齐
road=ROAD.intersection(WB);Jn=unary_union([m['g'] for m in WL]) if WL else Polygon()
ISL=unary_union([m['isl'] for m in ISLW]) if ISLW else Polygon()
LV=unary_union([m['g'].buffer(7) for m in WL]) if WL else Polygon()
emit('road',tris(road,2.),'#8b8f92',rh,1)
emit('pave',tris(pave.difference(LV),2.),'#d9ccb4',pave_h,2);emit('pave',tris(pave.intersection(LV),1.),'#d9ccb4',pave_h,2)
LC={'早市街':('#b9a88f',4),'小巷751':('#b9a88f',4)}
# 巷子尽头：新路面慢慢变成旧路面的颜色；砖巷尽头放一条界石
def _mix(t):return '#%02x%02x%02x'%tuple(round(x+(y-x)*t) for x,y in zip((0x8b,0x8f,0x92),(0xab,0xae,0xa8)))
_all=unary_union([q['g'] for q in LN6]).union(box(0,-14,1200,14))
for m in WL:
  _z=OLDROAD.difference(_all).difference(unary_union([road,pave.buffer(-.02)])).buffer(-.05,join_style=2).buffer(.05,join_style=2);_sill=m['n'] in LC
  for _i,(_a,_b) in enumerate([(0,.35)] if _sill else [(.6*q,.6*q+.6) for q in range(5)]):
    _r=_z.intersection(m['g'].buffer(_b,join_style=2).difference(m['g'].buffer(_a,join_style=2)) if _a else m['g'].buffer(_b,join_style=2));_r=unary_union([q for q in Cc(_r) if q.geom_type=='Polygon' and q.area>.02])
    if not _r.is_empty:emit('lane',tris(_r,.6),'#b9ad99' if _sill else _mix((_i+.5)/5),lambda s,v,_m=m:gh(s,v)+.135-.005*min(3,_m['g'].distance(Point(s,v))),0 if _sill else 1)
# 两块铺面相接的地方垫一条，细缝里看到的还是石板
_jb=[q.boundary for q in(XT,LV) if not q.is_empty]
if _jb:
  _jn=unary_union(_jb).buffer(.25)
  for _g,_h in((pave.intersection(_jn),pave_h),(XT.intersection(_jn),lambda s,v:base(s,v)+tab(v))):
    _g=unary_union([q for q in Cc(_g) if q.geom_type=='Polygon'])
    if not _g.is_empty:emit('pave',tris(_g,.5),'#d9ccb4',lambda s,v,_h=_h:_h(s,v)-.014,2)
FK=Polygon()
if WN=='k':        # 西头北边的转角：旧路口的路面碎了，补一块，接到旧路面上
  FK=unary_union([q for q in Cc(unary_union([OLDROAD,_out.buffer(0)]).intersection(box(1052,7.98,1069.72,17)).difference(unary_union([pave,Jn,road])).buffer(-.02).buffer(.02)) if q.geom_type=='Polygon' and q.area>.1])
  emit('road',tris(FK,.7),'#8b8f92',rh,1);road=road.union(FK)
  # 接旧路：往西、往北各盖出去 4.2 米，盖在真实的旧路面上面（1.4 厘米，到头 3 毫米），不靠剪旧路，旧三角整块拿掉也不露底
  _wn={};exec(open('/tmp/x/pk/westan.py').read().split("if __name")[0],_wn)
  @functools.lru_cache(None)
  def _oh(s,v,lo=.02,hi=.2):
    x,z=at(s,v);g=gh(s,v);r=[q[0] for dx,dz in((0,0),(.08,0),(-.08,0),(0,.08),(0,-.08)) for q in _wn['hit'](float(x)+dx,float(z)+dz) if g+lo<q[0]<g+hi]
    return max(r) if r else g+.10
  _CO=box(1040,-7.95,1069.7,17.);_RE=unary_union([q for q in Cc(OLDROAD.intersection(box(1055,-7.95,1073.9,21.2)).difference(unary_union([road,pave,Jn,_CO]))) if q.geom_type=='Polygon' and q.area>.02])
  def _eh(s,v):
    d=_CO.distance(Point(s,v))
    if d<.05:return rh(s,v)
    c=shapely.ops.nearest_points(_CO,Point(s,v))[0];r0=rh(round(c.x,2),round(c.y,2));w=min(1,d/1.5);o=_oh(s,v)+(.014 if d<2.8 else max(.003,.014-.011*(d-2.8)/1.4))
    return max(r0*(1-w)+w*o,o-.014+.014*min(1,d/.4))
  for _q in range(6):
    _eq=_RE.intersection(_CO.buffer(.7*_q+.7,join_style=2)).difference(_CO.buffer(.7*_q,join_style=2));_eq=unary_union([q for q in Cc(_eq) if q.geom_type=='Polygon' and q.area>1e-4])
    if not _eq.is_empty:emit('road',tris(_eq,.35),_mix((_q+.5)/6),_eh,1)
  _ul=_CO.boundary.buffer(.22).intersection(unary_union([road,_RE]).buffer(.02)).intersection(box(1055,-7.9,1070,17.3))      # 接缝底下垫一条，不漏黑缝
  _ul=unary_union([q for q in Cc(_ul) if q.geom_type=='Polygon' and q.area>.01])
  def _uh(s,v):
    c=shapely.ops.nearest_points(_CO.boundary,Point(s,v))[0];return min(rh(round(c.x,2),round(c.y,2)),_eh(round(c.x+.06,2),round(c.y,2)) if c.x>1069.6 else 1e9)-.007
  emit('road',tris(_ul,.35),'#8b8f92',_uh,1)
  _ENDS=_RE
  # 转角的人行道往北再盖 3 米在旧石板上，尽头一条界石
  _pn=unary_union([q for q in Cc(unary_union([q for _,q in PAV0]).intersection(box(1058,16.0,1068,19.4)).difference(pave)) if q.geom_type=='Polygon' and q.area>.05 and q.distance(pave)<.1])
  def _nh(s,v):
    w=min(1,max(0,(v-16.05)/1.5));o=_oh(s,v,.05,.5)+.012;return pave_h(s,v)*(1-w)+w*max(o,gh(s,v)+.2)
  emit('pave',tris(_pn,.5),'#d9ccb4',_nh,2)
  _pz=_pn.intersection(box(1050,19.05,1070,19.4));emit('edge',tris(_pz,.35),'#b9ad99',lambda s,v:_nh(s,v)+.008,0)
  _pt=unary_union([q for k,q in LANDS if k=='tact']).intersection(_pn.difference(_pz));_pt=unary_union([q for q in Cc(_pt) if q.geom_type=='Polygon' and q.area>.02])
  if not _pt.is_empty:emit('tact',tris(_pt,.35),'#e8ae3a',lambda s,v:_nh(s,v)+.012,6)
  print('接旧盲道',round(_pt.area,2))
  for _l in Cc(_pn):wall('edge',list(shapely.segmentize(_l.exterior,.45).coords),'#b9ad99',lambda s,v:gh(s,v)-.05,lambda s,v:_nh(s,v)-.001)
  # 人行道跟旧石板相接：压一条界石，盖住碎边
  _pe=unary_union([q for q in Cc(unary_union([q for _,q in PAV0]).intersection(box(1069.45,-16,1070.35,-7.9))) if q.geom_type=='Polygon' and q.area>.02])
  emit('edge',tris(_pe,.45),'#b9ad99',lambda s,v:gh(s,v)+.25 if s>1069.9 else max(gh(s,v)+.25,pave_h(s,v)+.008),0)
  for _l in Cc(_pe):wall('edge',list(shapely.segmentize(_l.exterior,.45).coords),'#b9ad99',lambda s,v:gh(s,v)+.05,lambda s,v:gh(s,v)+.25 if s>1069.9 else max(gh(s,v)+.25,pave_h(s,v)+.008))
  # 北边转角停车的石板比人行道高 1.6 米：直直的矮挡墙，墙后一条窄花池
  _wa,_wb=1055.7,1060.7;_wt=lambda s,v:71.34
  emit('wcap',tris(box(_wa,11.03,_wb,11.36),.5),'#e4d8bd',_wt,0)
  emit('soil',tris(box(_wa,11.36,_wb,12.0),.5),'#6f8f4a',lambda s,v:71.28,5)
  _r=box(_wa,11.03,_wb,12.0).exterior;_q=list(shapely.segmentize(_r,.5).coords)
  wall('wcapside',_q,'#d3c6a8',lambda s,v:71.24,_wt);wall('wside',list(shapely.segmentize(box(_wa+.03,11.06,_wb-.03,11.97).exterior,.5).coords),'#c0b294',lambda s,v:min(gh(s,v),69.5)-.5,lambda s,v:71.24)
if WN=='a':        # 东头 s 14：两边人行道往东再盖 3.4 米在旧石板上，尽头一条界石；盲道接上
  _wn={};exec(open('/tmp/x/pk/westan.py').read().split("if __name")[0].replace('west.json','east.json'),_wn)
  @functools.lru_cache(None)
  def _oh(s,v):
    x,z=at(s,v);g=gh(s,v);r=[q[0] for dx,dz in((0,0),(.08,0),(-.08,0),(0,.08),(0,-.08)) for q in _wn['hit'](float(x)+dx,float(z)+dz) if g+.05<q[0]<g+.5]
    return max(r) if r else g+.24
  def _nh(s,v):
    w=min(1,max(0,(14-s)/1.5));return pave_h(14.02,v)*(1-w)+w*(_oh(s,v)+(.012 if s>11.5 else .008))
  _op=unary_union([q for _,q in PAV0]);_tc=unary_union([q for k,q in LANDS if k=='tact'])
  for _sg in(1,-1):
    _pn=_op.intersection(box(10.6,min(7.9*_sg,11.6*_sg),14.02,max(7.9*_sg,11.6*_sg)));_pn=max(Cc(_pn),key=lambda q:q.area)
    _pz=_pn.intersection(box(10.6,-20,10.95,20));emit('pave',tris(_pn.difference(_pz),.5),'#d9ccb4',_nh,2);emit('edge',tris(_pz,.35),'#b9ad99',lambda s,v:_nh(s,v)+.006,0)
    _pt=unary_union([q for q in Cc(_tc.intersection(_pn.difference(_pz))) if q.geom_type=='Polygon' and q.area>.02])
    if not _pt.is_empty:emit('tact',tris(_pt,.35),'#e8ae3a',lambda s,v:_nh(s,v)+.012,6)
    for _l in Cc(_pn):wall('edge',list(shapely.segmentize(_l.exterior,.45).coords),'#b9ad99',lambda s,v:gh(s,v)-.05,lambda s,v:_nh(s,v)-.001)
    print('东头人行道',_sg,[round(x,1) for x in _pn.bounds],round(_pt.area,2))
for m in WL:
  c,k=LC.get(m['n'],('#8b8f92',1));_mz=OLDROAD.difference(_all).intersection(m['g'].buffer(1.)).buffer(0);shapely.prepare(_mz)
  def _lh(s,v,_z=_mz):      # 靠近旧路的几米，不低于旧路面，免得旧路面冒出来
    h=lanes_h(s,v)
    if _z.is_empty or abs(v)<13:return h
    d=_z.distance(Point(s,v));D_,C_=(8,.08) if WN=='j' else (5,.05);return h if d>D_ else h+min(C_*min(1,(D_-d)/2),max(0,gh(s,v)+.134-h))
  emit('lane',tris(m['g'].difference(ISL).difference(XT),1.),c,_lh,k)
  _tz=_mz.buffer(0) if _mz.is_empty else OLDROAD.difference(_all).intersection(m['g'].buffer(3.)).buffer(0)
  _gz=unary_union([m['g'],_tz,pave]).buffer(.08).buffer(-.08)
  _uj=unary_union([m['g'].boundary.buffer(.22).intersection(_gz),_tz.boundary.buffer(.2).intersection(pave.buffer(.2)).intersection(_gz)]).intersection(_mz.buffer(5.)).difference(box(-9,-12,1300,12))      # 巷尾接缝底下垫一条
  _uj=unary_union([q for q in Cc(_uj) if q.geom_type=='Polygon' and q.area>.01])
  if not _uj.is_empty:emit('lane',tris(_uj,.5),c,lambda s,v,_g=m['g']:min(_lh(s,v),gh(s,v)+.135-.005*min(3,_g.distance(Point(s,v))),pave_h(s,v)-.03)-.012,k)
_U=unary_union([pave,XT,road]);_gp=_U.buffer(.1,join_style=2).buffer(-.1,join_style=2).difference(_U).difference(Jn.difference(XT)).intersection(box(S0_,-46,S1_,46));_gp=unary_union([q.buffer(.015) for q in Cc(_gp) if q.geom_type=='Polygon' and 2e-5<q.area<.2 and q.buffer(-.1).is_empty and q.distance(pave)<.03]).intersection(unary_union([box(0,8.03,1200,46),box(0,-46,1200,-8.03)]))
if WN=='b':_gp=_gp.difference(Z5_)
if not _gp.is_empty:emit('pave',tris(unary_union([q for q in Cc(_gp) if q.geom_type=='Polygon']),.5),'#d9ccb4',lambda s,v:(base(s,v)+tab(v) if XT.distance(Point(s,v))<.02 else pave_h(s,v))-.006,2)      # 圆角留下的小三角洞
print('补小洞',0 if _gp.is_empty else len(Cc(_gp)),round(_gp.area,3))
if not XT.is_empty:emit('pave',tris(XT,.5),'#d9ccb4',lambda s,v:base(s,v)+tab(v),2)
near=unary_union([road,Jn]).buffer(.12);rimz=pave.boundary.intersection(near).difference(XT.buffer(.15)).intersection(box(S0_+.02,-45,S1_-.02,45))
if WN=='b':rimz=rimz.difference(Z5_)
emit('kerb',tris(rimz.buffer(.2).intersection(pave),1.),'#a89b88',lambda s,v:pave_h(s,v)+.004,0)
for l in Cc(shapely.segmentize(rimz,1.)):
  if l.geom_type=='LineString' and l.length>.05:wall('kerbside',list(addk(l).coords),'#8f8474',lambda s,v:base(s,v)-.05,lambda s,v:pave_h(s,v)+.004)
if ISLW:
  emit('islkerb',tris(ISL.difference(ISL.buffer(-.22)),.5),'#e4d8bd',isl_h,0);sf=ISL.buffer(-.22)
  PL=unary_union([m['isl'].intersection(box(0,14 if m['sg']>0 else -40,1200,40 if m['sg']>0 else -14)) for m in ISLW]).buffer(-.7).buffer(.15);PL=unary_union([g for g in Cc(PL) if g.area>1.2])
  emit('islpave',tris(sf.difference(PL),.5),'#c3a07c',isl_h,3)
  if not PL.is_empty:emit('soil',tris(PL,.5),'#6f8f4a',lambda s,v:isl_h(s,v)+.03,5)
  for g in Cc(ISL):wall('islside',list(shapely.segmentize(g.exterior,.5).coords),'#b3a78f',lambda s,v:base(s,v),isl_h)
else:PL=Polygon()
# ---- 绿带
CUTS=[(z-1.85,z+1.85) for z in ZEB]+[(616.5,637.5),(858.,883.5)]+OPEN
med=box(A0+3,-MED,A1-3,MED).difference(unary_union([box(a,-3,b,3) for a,b in CUTS]))
md=[box(p.bounds[0],-MED,p.bounds[2],MED) for p in Cc(med)];md=[p for p in md if p.bounds[2]-p.bounds[0]>1.2]
md=unary_union([p.buffer(-.45).buffer(.45,quad_segs=10) for p in md]).intersection(WB);mt=lambda s,v:hr(s)+.28
emit('medkerb',tris(md.difference(md.buffer(-.18)),1.),'#b9ad99',mt,0);emit('soil',tris(md.buffer(-.18),1.),'#6f8f4a',lambda s,v:hr(s)+.32,5)
for p in Cc(md):wall('medside',list(shapely.segmentize(p.exterior,1.).coords),'#9f9482',lambda s,v:hr(s),mt)
RF=unary_union([box(z-1.85,-MED,z+1.85,MED) for z in ZEB if inW(z)]) if any(inW(z) for z in ZEB) else Polygon()
if not RF.is_empty:emit('refuge',tris(RF,1.),'#c3a07c',lambda s,v:hr(s)+.135,3)
# ---- 大街的线
exec(open('/tmp/x/v6/marks.py').read())
W_='#f1efe6';ln=lambda s,v:base(s,v)+.130
def L_(g,c=W_,n='line'):
  g=g.intersection(WB) if not g.is_empty else g
  if not g.is_empty:emit(n,tris(g,2.),c,ln,0)
def stripe(a,b,v,w=.14):L_(box(a,v-w/2,b,v+w/2))
JCT=[(616.5,637.5),(858.,883.5)]
# 停车线：(s, 边, 箭头外, 箭头里)；往西的车（v<0）停在东边
STOP=[(ZEB[2]-3.1,-1,0),(ZEB[2]+3.1,1,0),(ZU-3.1,-1,'U'),(ZU+3.1,1,'U'),(613.5,-1,('直左','直')),(649.3,1,('直','直右')),(851.8,-1,('直左','直右')),(886.5,1,('直左','直右')),(1068.,-1,('左','右')),(17.,1,('左','右'))]
if os.environ.get('STOPX'):STOP=eval(os.environ['STOPX'])
for z in ZEB:
  for sg in(-1,1):
    for x in np.arange(1.15,7.7,.9):L_(box(z-1.6,min(sg*x-.225,sg*x+.225),z+1.6,max(sg*x-.225,sg*x+.225)),n='zebra')
for s,sd,k in STOP:L_(box(s-.17,min(sd*1.25,sd*E_),s+.17,max(sd*1.25,sd*E_)),n='stop')
def minus(a,b,G):
  o=[];x=a
  for g,h in sorted(G)+[(b,b)]:
    if g>x:o.append((x,min(g,b)))
    x=max(x,h)
  return [(p,q) for p,q in o if q-p>.4]
ZG=[(z-3.4,z+3.4) for z in ZEB]
for sg in(-1,1):
  sol=[(s-24,s) if sd<0 else (s,s+24) for s,sd,_ in STOP if sd==sg];nog=ZG+JCT+[(s-.2,s+3.5) if sd<0 else (s-3.5,s+.2) for s,sd,_ in STOP if sd==sg]
  for a,b in minus(A0+4,A1-4,nog):
    for c,d in minus(a,b,sol):
      n=max(1,round((d-c)/10));g=(d-c)/n
      for i in range(n):stripe(c+i*g+g*.3,c+i*g+g*.7,sg*D__)
    for c,d in sol:
      c,d=max(a,c),min(b,d)
      if d-c>1:stripe(c,d,sg*D__)
  LG=[]
  for m in MT:
    if m['sg']==sg:g=m['J'].intersection(box(0,-8.6,1200,8.6)).bounds;LG.append((g[0]+.2,g[2]-.2,0))
  for a,b,sd,k,p in BAYP:
    if sd==sg:LG.append((p.bounds[0],p.bounds[2],1))
  for a,b in minus(A0+3,A1-3,[(a,b) for a,b,_ in LG]+ZG):stripe(a,b,sg*E_)
  for a,b,t in LG:
    for c,d in minus(a,b,ZG):
      for x in np.arange(c+.3,d-.5,1.5 if not t else 2.):stripe(x,x+(.6 if not t else 1.),sg*E_)
for a,b,sd,k,p in BAYP:
  q=box(a,min(sd*9.9,sd*7.6),b,max(sd*9.9,sd*7.6));L_(q.difference(q.buffer(-.13)),'#e8b73c','bus')
  c_=(a+b)/2;d_=1 if sd<0 else -1;f_=(np.array(at(c_+1,sd*8.75))-np.array(at(c_-1,sd*8.75)))*d_
  L_(shapely.transform(shapely.segmentize(place(shapely.transform(busicon(),lambda p:p-[0,1.2]),np.array(at(c_,sd*8.75)),f_),.5),svA),'#e8b73c','bus')
def arr(s,v,d,k):          # d=+1 往西开（s 变大）
  c=np.array(at(s,v));f=(np.array(at(s+1,v))-np.array(at(s-1,v)))*d;return mark(k,c,f,(1.45,1.45),f'大街 {s:.0f} 米 '+('往西' if d>0 else '往东'))
def clr(s,sd):          # 离斑马线至少 6.2 米，往停车线那边挪
  for z in ZEB:
    if abs(s-z)<6.2:s=z-6.2*sd
  return s
for s,sd,k in STOP:
  if not k:continue
  d=-sd
  for o in(8.,26.):
    if k=='U':L_(arr(clr(s+sd*(o+(14 if o<9 else 10)),sd),sd*2.825,d,'直U'),n='paint');L_(arr(clr(s+sd*(o+14),sd),sd*5.875,d,'直'),n='paint') if o<9 else None
    else:L_(arr(clr(s+sd*o,sd),sd*5.875,d,k[0]),n='paint');L_(arr(clr(s+sd*o,sd),sd*2.825,d,k[1]),n='paint')
# ---- 巷口的线
LN=lambda s,v:lanes_h(s,v)+.022
def paint(g,step=1.):
  if not g.is_empty:emit('paint',tris(g,step),W_,LN,0)
MM=[]
for m in WL:
  sg,ax=m['sg'],m['ax'];J=m['g']
  ed=lambda a,J=J,ax=ax,sg=sg:(lambda q:min(((g.bounds[0],g.bounds[2]) for g in Cc(q) if g.length>1),key=lambda e:abs((e[0]+e[1])/2-ax(a)),default=(ax(a)-2.5,ax(a)+2.5)))(J.intersection(LineString([(ax(a)-30,sg*a),(ax(a)+30,sg*a)])))
  if m['isl'] is not None:
    A_=np.arange(8.05,m['T']+.3,.25);e=[ed(a) for a in A_];m['L']=LineString([(x[0],sg*a) for x,a in zip(e,A_)]);m['H']=LineString([(x[1],sg*a) for x,a in zip(e,A_)])
    m['E']=lambda q,a,ed=ed,T=m['T']:ed(min(max(a,8.1),T))[0 if q=='lo' else 1];m['ent']='hi' if sg>0 else 'lo';MM.append(m)
  elif m['k']=='灯':
    zz=unary_union([box(x,min(sg*10,sg*13),x+.45,max(sg*10,sg*13)) for x in np.arange(ed(11.5)[0]-6,ed(11.5)[1]+6,.9)]).intersection(J.buffer(-.25));paint(unary_union([g for g in Cc(zz) if g.area>.75]))
    a=14.4;lo,hi=ed(a);mid=(lo+hi)/2;out=(lo+.35,mid-.1) if sg>0 else (mid+.1,hi-.35)
    if m['w']>6:
      paint(box(out[0],min(sg*a,sg*(a+.34)),out[1],max(sg*a,sg*(a+.34))).intersection(J));pts=[(sum(ed(x))/2,sg*x) for x in np.arange(a,m['T'],.5)]
      _k=np.polyfit([p[1] for p in pts],[p[0] for p in pts],1) if len(pts)>1 else None;pts=[(float(np.polyval(_k,y)),y) for y in(pts[0][1],pts[-1][1])] if len(pts)>1 else pts      # 中线拉直
      if len(pts)>1:paint(LineString(pts).buffer(.07,cap_style='flat'))
    else:paint(box(*((lo+.35,min(sg*a,sg*(a+.34)),min(mid-.1,lo+4.2),max(sg*a,sg*(a+.34))) if sg>0 else (max(mid+.1,hi-4.2),min(sg*a,sg*(a+.34)),hi-.35,max(sg*a,sg*(a+.34))))).intersection(J))
  else:              # 小巷：让行的尖牌线，没有中线；路边两条短线
    a=12.1;lo,hi=ed(a);mid=(lo+hi)/2;x0,x1=(lo+.3,mid) if sg>0 else (mid,hi-.3)
    if hi-lo>=9:x0,x1=(lo+.3,lo+4.) if sg>0 else (hi-4.,hi-.3);mid=x1 if sg>0 else x0
    if 1:
      XW=lambda s,v:np.array(at(s,v),float);_w=min(1.1,(x1-x0)*.55);paint(giveway(XW(x0,sg*a),XW(x1-.15,sg*a),XW((x0+x1)/2-.05,sg*(a+.95)),XW(mid,sg*(a+1))-XW(mid,sg*a),H=2.1,B=_w,w=.28).intersection(J.buffer(.02)))
      for b in(a+.4,a+1,a+1.8,a+2.6,a-.6,a-1.4,a-2.2):
        e_=ed(b);k_=(e_[0]-.4) if sg>0 else (e_[1]+.4);p=Point(k_,sg*b)
        if unary_union([pave,XT]).buffer(-.1).contains(p) and JK.distance(p)>.25:plate(XW(k_,sg*b),pave_h(k_,sg*b),XW(mid,sg*a)-XW(mid,sg*(a+1)),'让');break
      else:print('让路牌没地方',m['n'])
M={m['n']:m for m in MM}
_t=cut('for k,m in M.items():\n  sg=m',"exec(open('/tmp/x/v5/lines5.py')").replace("XB[k]","XB").replace("{'匠':0.,'灯':-1.3}[k]","0.").replace('(150,sg*a),(240,sg*a)','(0,sg*a),(1200,sg*a)').replace("box(0,min(sg*a0,sg*a1),400,","box(0,min(sg*a0,sg*a1),1200,").replace("(30. if sg>0 else 27.):b=min(a+3,31)","m['T']-1:b=min(a+3,m['T'])").replace("m['J']","m['g']")
exec(_t)
# ---- 盲道：沿街一条，巷口、停位绕过去
YL='#eab23a';AP=unary_union([pave,XT,ISL.buffer(-.25),RF])
def ya(s,v):
  if abs(v)<2:return hr(s)+.143
  p=Point(s,v)
  if not ISL.is_empty and ISL.distance(p)<.01:return isl_h(s,v)+.008
  if not XT.is_empty and XT.distance(p)<.01:return base(s,v)+tab(v)+.008
  return pave_h(s,v)+.022
TACL=[]
yel=lambda g:None if g.is_empty else emit('tact',tris(g.intersection(AP),.5),YL,ya,6)
for sg in(-1,1):
  K=[]
  for a,b,sd,k,p in BAYP:
    if sd==sg:K+=[(p.bounds[0]-1.5,9.9),(a-3,10.78),(b+3,10.78),(p.bounds[2]+1.5,9.9)] if p.bounds[2]-p.bounds[0]<34 else [(p.bounds[0]-1.5,9.9),(p.bounds[0]+4,10.78),(p.bounds[2]-4,10.78),(p.bounds[2]+1.5,9.9)]
  for m in MT:
    if m['sg']==sg and m['k']!='小':
      q=m['J'].intersection(LineString([(0,sg*11.5),(1200,sg*11.5)])).bounds;K+=[(q[0]-4.5,9.9),(q[0]-2.4,11.5),(q[2]+2.4,11.5),(q[2]+4.5,9.9)]
  K.sort();P_=[(A0,sg*9.9)]+[(a,sg*b) for a,b in K]+[(A1,sg*9.9)];yel(LineString(P_).buffer(.15,cap_style='flat',join_style='mitre').intersection(WB));TACL.append(LineString(P_))
  for z in ZEB:
    if inW(z):yel(box(z-1.6,min(sg*8.35,sg*8.95),z+1.6,max(sg*8.35,sg*8.95)));yel(box(z-.15,min(sg*8.9,sg*9.9),z+.15,max(sg*8.9,sg*9.9)));yel(box(z-1.6,min(sg*.4,sg*.95),z+1.6,max(sg*.4,sg*.95)))
for m in WL:
  if m['k']=='小':continue
  sg=m['sg'];z=box(m['s']-40,min(sg*10.2,sg*12.8),m['s']+40,max(sg*10.2,sg*12.8));yel(m['g'].buffer(.95).difference(m['g'].buffer(.35)).intersection(z).intersection(pave))
  if m['isl'] is not None:yel(m['isl'].buffer(-.3).difference(m['isl'].buffer(-.85)).intersection(z))
# ---- 柱子
for z in ZEB:
  if inW(z):[post(z+d,0,hr(z)+.135) for d in(-.62,.62)]
for s_,d_ in((OPEN[1][0]-.9 if OPEN[1][0]<OPEN[0][0] else OPEN[0][0]-.9,1),(max(OPEN[0][1],OPEN[1][1])+.9,-1)):
  if inW(s_):plate(at(s_,0),hr(s_)+.3,(np.array(at(s_+1,0))-np.array(at(s_-1,0)))*d_,'掉头',2.35)
for m in ISLW:
  for a in(9.75,13.25):
    q=m['isl'].intersection(LineString([(0,m['sg']*a),(1200,m['sg']*a)]))
    if not q.is_empty:
      b=q.bounds
      for x in((b[0]+.42,b[2]-.42) if b[2]-b[0]>1.6 else ((b[0]+b[2])/2,)):post(x,m['sg']*a,isl_h(x,m['sg']*a))
things=dict(hedge=[],lamp=[],car=[])
def W3(s,v,h):x,z=at(s,v);return [round(float(x),3),round(float(h),3),round(float(z),3)]
rng=np.random.default_rng(3)
for p in Cc(md):
  x0,_,x1,_=p.bounds
  for x in np.arange(x0+1.0,x1-.9,.62):
    if min(abs(x-z) for z in ZEB)>3.:
      for v in(-.34,.34):things['hedge'].append([*W3(x+rng.uniform(-.12,.12),v+rng.uniform(-.07,.07),hr(x)+.30),float(rng.uniform(.85,1.15)),float(rng.uniform(0,6.28))])
for g in Cc(PL):
  if g.is_empty:continue
  x0,y0,x1,y1=g.bounds;q=g.buffer(-.3)
  for x in np.arange(x0,x1,.62):
    for y in np.arange(y0,y1,.62):
      p=Point(x+rng.uniform(-.14,.14),y+rng.uniform(-.14,.14))
      if q.contains(p):things['hedge'].append([*W3(p.x,p.y,isl_h(p.x,p.y)+.02),float(rng.uniform(.62,1.05)),float(rng.uniform(0,6.28))])
exec(open('/tmp/x/v6/move6.py').read())
json.dump(MARKS,open(f'/tmp/x/v6/marks_{WN}.json','w'))
