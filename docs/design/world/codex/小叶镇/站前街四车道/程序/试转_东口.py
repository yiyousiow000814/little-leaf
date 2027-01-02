# 东端试转弯：站前街 <-> 收窄的环镇路。x 东 z 南，靠左开
exec(open('/tmp/x/base.py').read())
import csv,itertools
from multiprocessing import Pool
from shapely.ops import unary_union
cat=json.load(open('/tmp/ll3/game/terrain/fleet/catalog.json'))
CARS={'小叶镇巴士 b_dou':('b_dou',2.4,40),'长途车 b_pass':('b_pass',2.45,40),'最大的巴士 b_xing':('b_xing',2.55,42),'最长的消防车 f_yan':('f_yan',2.3,38)}
def dims(k):
  c=cat[k];a=sorted(q[2] for q in c['axles']);f,r=a[0],(a[-1] if len(a)==2 else (a[-1]+a[-2])/2);p=[q[2] for q in c['plates']];fr,bk=min(p),max(p)
  tr=max(abs(q[0]) for q in c['axles']);return (r-f),(f-fr),(bk-r),tr
E=[r for r in csv.reader(open('/tmp/x/st5/环镇路接路缘.csv',encoding='utf-8-sig'))][1:];E=np.array([[float(c) for c in r[:3]] for r in E])
import sys
IS=float(sys.argv[2]);BK=float(sys.argv[1]);E[:,2]+=BK*((E[:,0]>7092)&(E[:,0]<7133))
ring=Polygon([(a,z) for z,a,b in E]+[(b,z) for z,a,b in E[::-1]])
old=unary_union([g.buffer(0) for g in (shape(f['geometry']) for f in load('路面')) if g.intersects(box(9255,7060,9300,7170))]).intersection(box(9235,7072,9300,7158))
E0=Polygon([(b,z) for z,a,b in E]+[(9320,7158),(9320,7072)])
free=old.difference(E0).union(ring.buffer(0));street=shapely.transform(box(0,-8,60,8),atA)
med=shapely.transform(box(17,-.9,60,.9),atA);free=free.union(street).difference(med).buffer(.02).difference(unary_union([box(9285.55-IS,7123.94,9286.54-IS,7125.48),box(9285.55-IS,7129.8,9286.0-IS,7130.46)]))
cx=lambda z:float(np.interp(z,E[:,0],E[:,1]))+6.
def lane(kind,o):     # o = 离中线
  if kind=='街往东':return [at(s,o) for s in(45,35,25,18,12)]
  if kind=='街往西':return [at(s,-o) for s in(12,18,25,35,45)]
  if kind=='环往北':return [(cx(z)-o,z) for z in(7100,7094,7086,7076,7072)]
  if kind=='环往南':return [(cx(z)+o,z) for z in(7124,7130,7138,7148,7156)]
  if kind=='从北来':return [(cx(z)+o,z) for z in(7072,7076,7086,7094,7100)]
  if kind=='从南来':return [(cx(z)-o,z) for z in(7156,7148,7138,7130,7124)]
def path(a,b,R):
  P=np.array(a,float);Q=np.array(b,float);u=P[-1]-P[-2];u/=np.linalg.norm(u);w=Q[1]-Q[0];w/=np.linalg.norm(w)
  M=np.c_[u,-w];t=np.linalg.solve(M,Q[0]-P[-1]);X=P[-1]+u*t[0];th=math.acos(np.clip(u@w,-1,1));d=R*math.tan(th/2)
  A_=X-u*d;B_=X+w*d;n=np.array([-u[1],u[0]]);n=n if n@w>0 else -n;C_=A_+n*R
  a0=math.atan2(*(A_-C_)[::-1]);a1=math.atan2(*(B_-C_)[::-1]);da=(a1-a0+math.pi)%(2*math.pi)-math.pi
  arc=[C_+R*np.array([math.cos(a0+da*i/24),math.sin(a0+da*i/24)]) for i in range(25)]
  pre=[p for p in P if (p-A_)@u<-.3];post=[q for q in Q if (q-B_)@w>.3];return np.array(pre+arc+post)
def drive(k,W,P):
  L,fo,ro,_=dims(k);ln=LineString(P);f=np.array(P[0]);d0=np.array(P[1])-f;d0/=np.linalg.norm(d0);r=f-d0*L;S_=[];st=0
  for t in np.arange(0,ln.length,.4):
    f=np.array(ln.interpolate(t).coords[0]);h=f-r;D_=np.linalg.norm(h);h/=D_;mv=h*(D_-L);r=r+mv;h=(f-r)/L
    g=np.array(ln.interpolate(min(t+.1,ln.length)).coords[0])-np.array(ln.interpolate(max(0,t-.1)).coords[0]);g/=np.linalg.norm(g)
    st=max(st,abs(math.degrees(math.asin(np.clip(h[0]*g[1]-h[1]*g[0],-1,1)))));n=np.array([-h[1],h[0]])
    S_.append(Polygon([f+h*fo+n*W/2,f+h*fo-n*W/2,r-h*ro-n*W/2,r-h*ro+n*W/2]))
  return unary_union(S_),st
MV=[('出来左转往北','街往东','环往北'),('出来右转往南','街往东','环往南'),('从北来右转进街','从北来','街往西'),('从南来左转进街','从南来','街往西')]
ringE=shapely.transform(box(-90,0,90,0.01),lambda c:c)
def one(a):
  n,(mn,ka,kb)=a;k,W,mx=CARS[n];best=None
  ctr=Polygon([(cx(z),z) for z in range(7072,7158,4)]+[((cx(z)+20),z) for z in range(7156,7071,-4)])   # 中线以东
  for oa in((5.2,5.875,6.5) if ka.startswith('街') else (1.8,1.95,2.1,2.25)):
    for ob in((2.825,4.3,5.875) if kb.startswith('街') else (1.8,1.95,2.1,2.25)):
      for R in np.arange(11,20.1,1.5):
        try:P=path(lane(ka,oa),lane(kb,ob),R)
        except Exception:continue
        s,st=drive(k,W,P)
        if st>mx:continue
        out=s.intersection(box(9235,7073,9300,7157)).difference(free);o=out.area;far=max([0]+[q.distance(free) for q in [Point(c) for c in shapely.get_coordinates(out)]]) if o>1e-4 else 0
        cl=s.distance(free.boundary.intersection(box(9240,7074,9300,7156))) if o<.01 else 0
        bad=s.intersection(ctr.difference(box(9200,7105,9320,7126.5))) if '北' in kb else s.intersection(box(9200,7000,9400,7200).difference(ctr).difference(box(9200,7105,9320,7126.5)).intersection(ring)) if '南' in kb else Polygon()
        c=bad.area;v=(round(far,2)>0,round(far,2),round(min(c,99),1),-round(cl,2))
        if best is None or v[:3]<best[0][:3] or (v[:3]==best[0][:3] and v[3]<best[0][3]):best=(v,oa,ob,R,round(st),s,out)
  return n,mn,best
if __name__=='__main__':
  for n,(k,W,m) in CARS.items():L,f,r,t=dims(k);print(n,'长',round(L+f+r,2),'宽',W,'轴距',round(L,2),'轮距',round(t*2,2))
  print('free',round(free.area))
  for n,mn,b in Pool(2).map(one,[(n,m) for n in CARS for m in(MV[1],) if n!='长途车 b_pass']):
    print(n,mn,b and ('压出去最多',b[0][1],'越过中线 m2',b[0][2],'最近路缘',-b[0][3],'从离中线',b[1],'到',b[2],'半径',b[3],'打轮',b[4]),[round(x,1) for x in b[6].bounds] if b and b[0][1]>0 else '')
