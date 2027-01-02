# 路面箭头和让行三角：先按米画好形状，整块放到路上，不跟着路的弯和坡变形
import math
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
import shapely
SW=.125      # 箭杆半宽：杆宽 25 厘米
def _head(x,y,a,L=1.25,w=.45):        # 尖头：底边中点 (x,y)，朝角度 a（度，0=往前，90=往左）
  r=math.radians(a);f=np.array((-math.sin(r),math.cos(r)));n=np.array((f[1],-f[0]));c=np.array((x,y));return Polygon([c-n*w-f*.01,c+n*w-f*.01,c+f*L])
def _arc(cx,cy,r,a0,a1):return LineString([(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a))) for a in np.linspace(a0,a1,17)])
_st=lambda l:l.buffer(SW,cap_style='flat',join_style='round')
def shape_(k):
  """本地坐标：y 往前，x 往右，单位米。"""
  g=[]
  if k in('左','右'):
    r=.75;g=[_st(LineString([(0,0),(0,2.1)])),_st(_arc(-r,2.1,r,0,90)),_st(LineString([(-r+.01,2.1+r),(-r-.15,2.1+r)])),_head(-r-.13,2.1+r,90,1.1,.48)]
    g=unary_union([x.buffer(.004) for x in g])
    if k=='右':g=shapely.transform(g,lambda p:p*[-1,1])
  else:
    L=5.
    if '直' in k:g+=[_st(LineString([(0,0),(0,L-1.25)])),_head(0,L-1.27,0)]
    for c,sg in(('左',1),('右',-1)):
      if c in k:
        r=.65;y=.55 if '直' in k else 1.6;h=[_st(_arc(-r,y,r,0,90)),_st(LineString([(-r+.01,y+r),(-r-.1,y+r)])),_head(-r-.08,y+r,90,.95,.42)]
        if '直' not in k:h.append(_st(LineString([(0,0),(0,y+.01)])))
        g+=[x if sg>0 else shapely.transform(x,lambda p:p*[-1,1]) for x in h]
    if 'U' in k:      # 靠左开车，掉头往右
      r=.62;y=2.0;g+=[_st(_arc(r,y,r,180,0)),_st(LineString([(2*r,y+.01),(2*r,y-.25)])),_head(2*r,y-.23,180,.95,.42)]
    g=unary_union([x.buffer(.004) for x in g])
  x0,y0,x1,y1=g.bounds;return shapely.transform(g,lambda p:p-[(x0+x1)/2,(y0+y1)/2])
_q=np.array(at(300,0));_f=np.array(at(301,0))-_q;_r=np.array(at(300,1))-_q      # 往西开（s 变大）时，右手是 v 变大
RS=1. if _f[0]*_r[1]-_f[1]*_r[0]>0 else -1.
MARKS=[]
def place(g,c,f):
  """c 世界坐标的中点，f 世界坐标的前进方向"""
  f=np.asarray(f,float);f=f/np.linalg.norm(f);r=np.array((-f[1],f[0]))*RS;c=np.asarray(c,float)
  return shapely.transform(g,lambda p:c+p[:,:1]*r+p[:,1:]*f)
def mark(k,c,f,lane,where):
  """lane：车道左右两边到中点的距离。回 (s,v) 里的形状"""
  g=place(shape_(k),c,f);MARKS.append(dict(k=k,where=where,c=[float(x) for x in c],f=[float(x) for x in np.asarray(f)/np.linalg.norm(f)],lane=[float(x) for x in lane],g=[[list(map(float,p)) for p in q.exterior.coords] for q in getattr(g,'geoms',[g])]))
  return shapely.transform(shapely.segmentize(g,.5),svA)
def giveway(a0,a1,c,out,H=2.8,B=1.35,w=.32):
  """让行：横过去一条粗虚线，前面一个大的倒三角（一边跟虚线平行，尖朝着开过来的车）。a0,a1 虚线两头；c 三角底边中点；全是世界坐标"""
  a0,a1,c=(np.asarray(x,float) for x in(a0,a1,c));L=np.linalg.norm(a1-a0);e=(a1-a0)/L;o=np.array((-e[1],e[0]));o=o if o@np.asarray(out)>0 else -o
  n=max(2,int(round((L+.3)/.9)));u=(L-.3*(n-1))/n
  D=[Polygon([a0+e*(i*(u+.3)),a0+e*(i*(u+.3)+u),a0+e*(i*(u+.3)+u)+o*w,a0+e*(i*(u+.3))+o*w]) for i in range(n)];T=Polygon([c-e*B/2,c+e*B/2,c+o*H])
  MARKS.append(dict(k='让',where='',tri=[[list(map(float,p)) for p in t.exterior.coords] for t in D+[T]]))
  return shapely.transform(shapely.segmentize(unary_union(D+[T]),.5),svA)
# ---- 牌子：红边白底的倒三角；蓝底白箭头的掉头牌。柱子跟小叶镇的灯一样的深绿
def _rt(R,r,n=5):        # 倒三角，圆角：中心在原点，R 中心到角
  o=[]
  for a in(150,270,30):
    c=np.array((math.cos(math.radians(a)),math.sin(math.radians(a))))*(R-2*r)
    for b in np.linspace(a-60,a+60,n+1):o.append((c[0]+r*math.cos(math.radians(b)),c[1]+r*math.sin(math.radians(b))))
  return o
def _rr(w,h,r,n=5):return [(sx*(w-r)+r*math.cos(math.radians(b)),sy*(h-r)+r*math.sin(math.radians(b))) for sx,sy,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for b in np.linspace(a,a+90,n+1)]
SIGNS=[]
def plate(p,y,f,kind,hz=2.55):
  """p 世界坐标，y 地面高，f 看牌子的车往哪里开"""
  f=np.asarray(f,float);f=f/np.linalg.norm(f);r=np.array((-f[1],f[0]))*RS;p=np.asarray(p,float)
  W=lambda x,h,d:(p[0]+r[0]*x+f[0]*d,y+h,p[1]+r[1]*x+f[1]*d);face=lambda Q,d:[W(a,hz+b,d) for a,b in Q]
  def body(Q,c):
    raw('sg_back',[face(Q,-.035)],'#8d969a');raw('sg_edge',[[W(a,hz+b,-.07),W(c_,hz+d,-.07),W(c_,hz+d,-.035),W(a,hz+b,-.035)] for (a,b),(c_,d) in zip(Q,Q[1:]+Q[:1])],'#8d969a')
  top=hz+(.42 if kind=='让' else .36)
  n=10;cc=[(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i in range(n)];Q=[]
  for r0,y0,r1,y1 in((.085,0,.07,.07),(.07,.07,.038,.14),(.038,.14,.036,top),(.036,top,.001,top+.03)):
    for (a,b),(c_,d) in zip(cc,cc[1:]+cc[:1]):Q.append([W(a*r0,y0,b*r0),W(c_*r0,y0,d*r0),W(c_*r1,y1,d*r1),W(a*r1,y1,b*r1)])
  raw('sg_post',Q,'#2f5a46')
  if kind=='让':
    body(_rt(.56,.05),0);raw('sg_red',[face(_rt(.56,.05),-.071)],'#d23a32');raw('sg_white',[face(_rt(.33,.02),-.075)],'#f7f3ea')
  else:
    body(_rr(.34,.36,.06),0);raw('sg_white',[face(_rr(.34,.36,.06),-.071)],'#f7f3ea');raw('sg_blue',[face(_rr(.31,.33,.045),-.075)],'#2f6fb5')
    t=.045;U=[]
    for a,b in zip(np.linspace(180,0,13),np.linspace(180,0,13)[1:]):
      q=lambda R,a:(R*math.cos(math.radians(a)),.07+R*math.sin(math.radians(a)));U.append([q(.12+t,a),q(.12+t,b),q(.12-t,b),q(.12-t,a)])
    U+=[[(-.12-t,-.24),(-.12+t,-.24),(-.12+t,.07),(-.12-t,.07)],[(.12-t,-.04),(.12+t,-.04),(.12+t,.07),(.12-t,.07)],[(.01,-.03),(.23,-.03),(.12,-.21)]]
    raw('sg_u',[face(q,-.079) for q in U],'#f7f3ea')
  SIGNS.append(dict(k=kind,p=[float(x) for x in p],f=[float(x) for x in f]))
def busicon():
  """巴士正面的图：车身、挡风玻璃、车灯、轮子。1.5 米宽，2.4 米长（拉长一点，开车的人看才正）"""
  b=box(-.75,.25,.75,2.4).buffer(-.18).buffer(.18);w=unary_union([box(-.6,1.05,.6,1.95).buffer(-.08).buffer(.08),box(-.42,2.1,.42,2.24)]);l=unary_union([shapely.affinity.scale(Point(x,.62).buffer(.11),1,1.4) for x in(-.5,.5)])
  return unary_union([b.difference(w).difference(l),box(-.62,0,-.34,.27),box(.34,0,.62,.27),box(-.93,1.35,-.8,1.8),box(.8,1.35,.93,1.8)])
import shapely.affinity
def mouthmarks(m,sg,E,ent,isl,Zn,mid,e0,paint,name,tr=None):
  X=lambda s,v:np.array(at(s,v),float)
  def lane(a,ex):
    lo=(ent=='hi')==ex          # 出来的车道在哪一边
    k=E('lo' if lo else 'hi',a);q=unary_union([isl,Zn]).intersection(LineString([(k-60,sg*a),(k+60,sg*a)]))
    c=mid(a) if q.is_empty else (q.bounds[0] if lo else q.bounds[2]);return k,c
  for ex in(True,False):
    a=e0+4.;k,c=lane(a,ex);c+=.12*(1 if k>c else -1);p=[(sum(lane(x,ex))/2,x) for x in(a-2.2,a,a+2.2)];p=[(s_+.06*(1 if k>c else -1),x) for s_,x in p]
    P0,P1,P2=(X(s,sg*x) for s,x in p);f=(P0-P2) if ex else (P2-P0)
    if not ex:f=P2-P0
    paint(mark('左' if ex else '直',P1,f,(np.linalg.norm(X(k,sg*a)-P1),np.linalg.norm(X(c,sg*a)-P1)),name+(' 出来' if ex else ' 进去')),.5)
  a=13.9;k,c=lane(a,True);s0,s1=sorted((k,c));o=X((s0+s1)/2,sg*(a+1))-X((s0+s1)/2,sg*a);b=15.1;k2,c2=lane(b,True)
  paint(giveway(X(s0+.25,sg*a),X(s1-.25,sg*a),X((k2+c2)/2,sg*b),o),.5)
  for b,q_ in [(b,q_) for q_ in(.45,.7,1.) for b in(14.6,15.2,15.8,16.4,17.,18.,19.,20.,13.8)]:           # 让路牌：出来的车左手边的人行道上，离路缘约 0.45 米
    k,_=lane(b,True);d=-q_ if k<_ else q_;p=Point(k+d,sg*b)
    if pave.buffer(-.3).contains(p):plate(X(p.x,p.y),pave_h(p.x,p.y),-o,'让');break
  else:print('让路牌没地方',name)
