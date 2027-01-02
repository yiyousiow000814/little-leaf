# 小叶镇, third form of the leaf (2 Jan 2027): a real blade with thickness on a thin stalk, so the lamp shows under it from every side.
# make7.py OUT   (K=.45 for the far version), then raise.py IN OUT as for the others
import sys,math;from kit2 import *
O=sys.argv[1];V0=.25   # share of the leaf that is only stalk
def clip(L):
  for P,*_ in L.m.values():
    for p in P:p[2]=max(p[2],.004)
  return L
def leaf(L,p,phi,l,w,rise,droop,T=.011,r=.0115,twist=.10,v0=V0):
  o=[sin(phi),0,cos(phi)];s=[cos(phi),0,-sin(phi)]
  def mid(v):
    out=l*(v-.10*sin(pi*v)*(1-v));return[p[0]+o[0]*out,p[1]+rise*v-droop*v*v,p[2]+o[2]*out]
  top=(1./1.85)**1.*(.85/1.85)**.85
  def W(q):return w*(max(q,0)**1.*max(1-q,0)**.85/top)
  def S(x,q):                                  # middle sheet of the blade, x -1..1, q 0..1
    v=v0+(1-v0)*q;c=mid(v);a=W(q);h=a*(.36*abs(x)**1.7)+.007*sin(q*17+x)*abs(x)**2;t=twist*sin(pi*q)*x*a
    return[c[0]+s[0]*x*a-o[0]*h*.45,c[1]+h*.9+t,c[2]+s[2]*x*a-o[2]*h*.45]
  def nrm(x,q):
    x=min(max(x,-.97),.97);q=min(max(q,.02),.98);e=.01
    return norm(cross(sub(S(x,q+e),S(x,q-e)),sub(S(x+e,q),S(x-e,q))))
  def F(u,q):                                  # once round the closed section: upper face, edge, lower face
    a=2*pi*u;x=-cos(a);n=nrm(x,q);k=T*min(1,W(q)/(.35*w))*(.35+.65*(1-abs(x)**2.2));z=math.copysign(abs(sin(a))**.55,sin(a))
    return add(S(x*.995,q),mul(n,k*z))
  def G(u,q):return(1. if u<.5 else 0.,.5-.5*cos(2*pi*u),q)
  L.surf('光_叶',F,28,20,G,close=True)
  # stalk and middle rib, one tapering piece under the blade
  n0=lambda v:mul(nrm(0,(v-v0)/(1-v0)),-T*.9*min(1,max(0,(v-v0)/.12)))
  L.tube('铁',[add(mid(t),n0(t)) for t in(0,.12,.24,.36,.5,.65,.8,.92,1)],r,.0035,26,8,G=lambda y:.35)
  for sg in(-1,1):L.tube('铁',[S(sg,q) for q in(0,.04,.1,.2,.35,.5,.65,.8,.92,1)],.0052,.0036,24,5,G=lambda y:.3)
def leaf_town():
  L=Lamp()
  L.lathe('石',[(.21,0),(.21,.05),(.18,.09),(.17,.15),(0,.15)],10)
  c=[(0,.12,0),(.012,.9,-.012),(-.012,1.8,.012),(.010,2.6,.008),(.012,2.95,0),(.012,3.22,0)]
  L.tube('铁',c,.056,.020,46,12,G=lambda y:max(0,(y-2.9))*.25)
  L.lathe('铁',[(.13,.14),(.10,.20),(.075,.34),(.062,.55)],18,sm=12)
  for i in range(5):
    t=2*pi*i/5;L.tube('铁',[(.135*sin(t),.15,.135*cos(t)),(.082*sin(t),.27,.082*cos(t)),(.058*sin(t+.3),.62,.058*cos(t+.3))],.017,.006,10,6)
  L.lathe('铁',[(.020,3.14),(.030,3.20),(.052,3.27),(.050,3.30)],18,(.012,0,0),sm=8,G=lambda y:.25)
  L.lathe('光_滴',[(0,3.285),(.046,3.30),(.076,3.385),(.066,3.47),(.032,3.545),(0,3.60)],24,(.012,0,0),sm=16,G=lambda y:(y-3.285)/.315)
  leaf(L,[.012,3.232,.022],.10,.60,.225,.80,.42);leaf(L,[.012,3.232,-.022],pi-.12,.50,.19,.92,.40)
  L.light([0,3.42,.1],'ffdca0',2.4,11);return L
def leaf_wall():
  L=Lamp();L.lathe('铁',[(0,-.24),(.028,-.20),(.034,-.05),(.03,.02),(0,.05)],12,(0,0,.0),sm=12)
  L.tube('铁',[(0,-.12,.02),(0,-.10,.07),(0,-.03,.11),(0,.03,.13)],.014,.010,10,7,G=lambda y:.4)
  leaf(L,[.02,.02,.11],1.25,.27,.14,.46,.14,.007,.007);leaf(L,[-.02,.02,.11],-1.05,.23,.12,.52,.12,.007,.007)
  L.lathe('光_滴',[(.0,.02),(.03,.035),(.036,.075),(.024,.13),(0,.16)],14,(0,0,.13),sm=10,G=lambda y:(y-.02)/.14)
  L.light([0,.10,.60],'ffd993',.62,6);return clip(L)
for n,f in(('小叶镇_大街',leaf_town),('小叶镇_墙上',leaf_wall)):print(n,f().save(f'{O}/{n}.glb'))
