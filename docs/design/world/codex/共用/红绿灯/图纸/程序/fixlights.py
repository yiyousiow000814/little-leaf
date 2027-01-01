# 2027-01-01 接好五支红绿灯空的地方。python3 fixlights.py 旧模型夹 新模型夹
import sys,glbio,numpy as np
from math import sin,cos,pi
A,B=sys.argv[1:3]
def eave(x,z,cy,ax,z0,z1,h):   # 屋檐底：跟 five.py 的 roof 一样，厚 0.018
  u=np.abs(x/ax);v=(z-z0)/(z1-z0);return cy+.030*(ax/.315)*u**2.4+h*(1-np.abs(v*2-1))-.018
def raise_(M,mat,y,lo,hi,roof):   # 柱顶每个点抬到屋檐底上面 14.5 毫米（在屋檐的厚度里面）
  for m in M:
    if m[0]==mat:
      P=m[1];k=(np.abs(P[:,1]-y)<1e-4)&(P[:,0]>lo)&(P[:,0]<hi);assert k.any();P[k,1]=eave(P[k,0].astype(float),P[k,2].astype(float),*roof)+.0145;print(mat,int(k.sum()),'点，抬到',P[k,1].min().round(4),P[k,1].max().round(4))
for n in('白鹤城','白鹤城_行人','星川_横臂','小叶镇','小叶镇_行人'):
  M=glbio.read(f'{A}/{n}.glb')
  if n=='白鹤城':
    for lo,hi in((-.25,-.2),(.2,.25)):raise_(M,'黑木',4.15,lo,hi,(4.165,.315,-.09,.25,.05))      # 两根竖框
  if n=='白鹤城_行人':raise_(M,'黑木',2.74,-.05,.05,(2.75,.125,-.10,.10,.045))                       # 柱子
  if n=='星川_横臂':                                                                                # 横臂灯牌接头往后接到横臂里面 3 毫米
    for m in M:
      if m[0]=='暗钢':P=m[1];k=(P[:,0]>3.94)&(P[:,0]<4.02)&(P[:,1]>6.04)&(P[:,1]<6.12)&(P[:,2]<0);assert k.any();P[k,2]=-.030;print('接头',int(k.sum()))
  if n.startswith('小叶镇'):                                                                         # 行人灯的遮阳叶下面加一小段叶柄
    for m in M:
      if m[0]=='绿铁':
        for y in(2.44,2.15):
          a=np.array([.128,y+.062,-.02]);b=np.array([.1425,y+.1365,-.02]);d=(b-a)/np.linalg.norm(b-a);e=np.array([0,0,1.]);f=np.cross(d,e);S,K=8,3;P=[];N=[]
          for j in range(K+1):
            v=j/K;c=a+(b-a)*v+np.array([-.003,0,0])*sin(pi*v);r=.009-.003*v
            for i in range(S+1):t=2*pi*i/S;q=e*cos(t)+f*sin(t);P.append(c+q*r);N.append(q)
          I=[];o=len(m[1])
          for j in range(K):
            for i in range(S):p=o+j*(S+1)+i;I+=[p,p+S+2,p+1,p,p+S+1,p+S+2]
          # 法线朝外的方向跟三角一致
          Pn=np.array(P);t0=np.array(I[:3])-o;g=np.cross(Pn[t0[1]]-Pn[t0[0]],Pn[t0[2]]-Pn[t0[0]])
          if g@N[t0[0]]<0:I=[x for k in range(0,len(I),3) for x in(I[k],I[k+2],I[k+1])]
          m[1]=np.r_[m[1],np.array(P,'f4')];m[2]=np.r_[m[2],np.array(N,'f4')];m[3]=np.r_[m[3],np.tile(np.array([[0,0,0,1]],'f4'),(len(P),1))];m[4]=np.r_[m[4],np.array(I,m[4].dtype)]
  glbio.write(f'{B}/{n}.glb',M)
