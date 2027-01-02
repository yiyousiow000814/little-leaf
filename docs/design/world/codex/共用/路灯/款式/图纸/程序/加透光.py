# 加透光.py 进 出 : writes how much lamplight comes through the clay wall into COLOR_0.b of the red rock lamps.
# It also turns the clay right side out: until 149b8e3c every clay face looked inward, so a cull_back material saw straight through.
# And it lets the foot of the roll down 10 mm into the stone (there was a gap of up to 5 mm) and draws the lowest 0.45 m in,
# so the clay stands on the stone; it used to hang up to 44 mm over the edge.
# Nothing else changes: other positions, COLOR_0.r, UV and the light nodes stay byte for byte. Running it twice is safe.
import json,struct,sys,os,glob,random
from math import sin,cos,pi,exp
import numpy as np
S=2.42;R0=random.Random(5);ph=[R0.random()*6 for _ in range(9)]        # same numbers as rock() in make.py
wav=lambda x,k:sin(x*k+ph[k%9])*.6+sin(x*k*2.3+ph[(k+3)%9])*.4
top=lambda q:(S-1.86*q**1.05)*(1-.14*max(0,1-q/.10)**2)+.014*wav(q*6,4)+.003*wav(q*6,13)
th=lambda q,y:(.022+.005*wav(q*7+y*2,5))
def sm(a,b,x):t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def street(q,w):                       # q along the roll, w share of the height there, outer face only
  y=w*top(q);h=y/S
  light=.74+.26*exp(-((h-.25)/.45)**2)                       # the light sits low inside and climbs
  layer=1-.22*sm(.57,.76,q)                                  # where the roll lies over itself light has two walls to cross
  foot=sm(.02,.22,y);rim=sm(.008,.085,top(q)-y);edge=(1-sm(.958,1.0,q))*sm(.0,.06,q)
  wall=min(1.05,exp(-(th(q,y)-.0200)/.022))                 # the wall is not equally thick
  return light*layer*foot*rim*edge*wall
def wall(u,w):                         # u across the half sheet, w height share 0..1
  light=.55+.45*exp(-((w-.45)/.40)**2);side=sm(.02,.16,u)*(1-sm(.84,.98,u))
  return light*side*sm(.06,.26,w)*(1-sm(.84,.985,w))*(.86+.14*sin(u*9+1.3))
HEX=.2123*cos(pi/6)                       # top of the six sided stone: distance from the middle to a side
def hexr(t):return HEX/cos((t-pi/6)%(pi/3)-pi/6)        # corners at 30, 90, 150 ... degrees
def foot(P,Nn):
  b=P[P[:,1]<.3005];a=np.arctan2(b[:,2],b[:,0]);r=np.hypot(b[:,0],b[:,2]);n=72;k=np.ones(n)
  for t,q in zip(a,r):
    i=int((t%(2*pi))/(2*pi)*n);k[i]=min(k[i],(hexr(t)-.008)/q)
  w=np.array([min(k[(i+d)%n] for d in range(-4,5)) for i in range(n)]);g=np.array([exp(-(d/2.2)**2) for d in range(-5,6)]);g/=g.sum()
  w=np.array([sum(g[d+5]*w[(i+d)%n] for d in range(-5,6)) for i in range(n)])
  def F(p):
    t=(np.arctan2(p[:,2],p[:,0])%(2*pi))/(2*pi)*n-.5;i=np.floor(t).astype(int);e=t-i;q=w[i%n]*(1-e)+w[(i+1)%n]*e
    u=np.clip((.75-p[:,1])/.45,0,1);u=u*u*(3-2*u);s=1-(1-q)*u;return np.c_[p[:,0]*s,p[:,1],p[:,2]*s]
  h=1e-4;J=np.stack([(F(P+np.eye(3)[c]*h)-F(P-np.eye(3)[c]*h))/(2*h) for c in range(3)],2);m=np.einsum('nij,nj->ni',np.linalg.inv(J).transpose(0,2,1),Nn);return F(P),m/np.linalg.norm(m,axis=1)[:,None]
def run(f,g):
  d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=bytearray(d[28+n:])
  for p in j['meshes'][0]['primitives']:
    if j['materials'][p['material']]['name']!='陶':continue
    def arr(k,c):
      a=j['accessors'][p['attributes'][k]];o=j['bufferViews'][a['bufferView']].get('byteOffset',0);return o,np.frombuffer(B,'<f4',a['count']*c,o).reshape(-1,c).copy()
    oc,C=arr('COLOR_0',4);_,T=arr('TEXCOORD_0',2);C[:,2]=0;N=len(C)
    if '墙上' in f:
      k=1. if '/远/' not in f else .36;nu,nv=max(4,round(48*k)),max(3,round(60*k));assert (nu+1)*(nv+1)==N,(nu,nv,N)
      for i in range(N):
        v=(i//(nu+1))/nv
        if v<=.46:C[i,2]=wall((i%(nu+1))/nu,v/.46)
    else:
      k=.68 if '/远/' not in f else .36;nu,nv=round(132*k),round(96*k);M=(nu+1)*(nv+1);assert M<N
      C[M:,2]=.22*(C[M:,0]>.25) # the lips of the cuts are thick
      for i in range(M):
        v=(i//(nu+1))/nv
        if v<=.44:C[i,2]=street((i%(nu+1))/nu,v/.44)
    if '墙上' not in f:
      a=j['accessors'][p['attributes']['POSITION']];po,Q=arr('POSITION',3);old=repr(a['min'][1])
      if a['min'][1]>.295:
        no,Nn=arr('NORMAL',3);Q2,N2=foot(Q.astype(float),Nn.astype(float));near=Q[:,1]<.75;Q[near]=Q2[near];Nn[near]=N2[near];B[no:no+Nn.nbytes]=Nn.tobytes()
        Q[Q[:,1]<.3005,1]=.29;B[po:po+Q.nbytes]=Q.tobytes();new=repr(float(Q[:,1].min()));H=d[20:20+n].decode();q='"min": [%r, %s, %r]';k0=q%(a['min'][0],old,a['min'][2]);assert H.count(k0)==1 and len(new)==len(old)
        d=d[:20]+H.replace(k0,q%(a['min'][0],new,a['min'][2])).encode()+d[20+n:]
    v=j['accessors'][p['indices']];vo=j['bufferViews'][v['bufferView']].get('byteOffset',0);it={5125:'<u4',5123:'<u2'}[v['componentType']]
    I=np.frombuffer(B,it,v['count'],vo).reshape(-1,3).copy();_,P=arr('POSITION',3);P=P.astype(float);P-=P.mean(0);t=P[I];vol=(t[:,0]*np.cross(t[:,1],t[:,2])).sum()/6
    if vol<0:                                                  # wound inside out
      B[vo:vo+I.nbytes]=I[:,[0,2,1]].tobytes();no,Nn=arr('NORMAL',3);B[no:no+Nn.nbytes]=(-Nn).astype('<f4').tobytes()
    print('volume',vol.round(4),'turned' if vol<0 else 'kept')
    B[oc:oc+C.size*4]=np.clip(C,0,1).astype('<f4').tobytes();print(os.path.basename(f),N,'b max',C[:,2].max().round(2),'mean',C[:,2].mean().round(2))
  open(g,'wb').write(d[:28+n]+bytes(B))
S_,O=sys.argv[1:3]
for f in sorted(glob.glob(S_+'/红岩村*.glb')+glob.glob(S_+'/远/红岩村*.glb')):
  g=f.replace(S_,O,1);os.makedirs(os.path.dirname(g),exist_ok=True);run(f,g)
