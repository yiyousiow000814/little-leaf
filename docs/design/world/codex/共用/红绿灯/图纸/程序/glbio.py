# 读进来、改、照原来的格式写回去（格式跟做红绿灯的 kit2.py 的 save 一样）
import json,struct,numpy as np,eng
def read(f):
  g=eng.Glb(f);out=[]
  for p in g.j['meshes'][0]['primitives']:
    A=p['attributes'];out.append([g.j['materials'][p['material']]['name'],g.acc(A['POSITION']).copy(),g.acc(A['NORMAL']).copy(),g.acc(A['COLOR_0']).copy(),g.acc(p['indices']).ravel().copy()])
  return out
def write(f,M):
  bn=b'';acc=[];views=[];prims=[];mats=[]
  def put(d,ct,n,t,tg,ex={}):
    nonlocal bn
    views.append(dict(buffer=0,byteOffset=len(bn),byteLength=len(d),target=tg));bn+=d;bn+=b'\0'*(-len(bn)%4);acc.append(dict(bufferView=len(views)-1,componentType=ct,count=n,type=t,**ex));return len(acc)-1
  for name,P,N,C,I in M:
    P,N,C=[np.asarray(x,'<f4') for x in(P,N,C)];I=np.asarray(I,'<u4');D=[[float(x) for x in q] for q in(P.min(0),P.max(0))]
    p=put(P.tobytes(),5126,len(P),'VEC3',34962,dict(min=D[0],max=D[1]));n=put(N.tobytes(),5126,len(N),'VEC3',34962);c=put(C.tobytes(),5126,len(C),'VEC4',34962);i=put(I.tobytes(),5125,len(I),'SCALAR',34963)
    mats.append(dict(name=name,doubleSided=True));prims.append(dict(attributes=dict(POSITION=p,NORMAL=n,COLOR_0=c),indices=i,material=len(mats)-1))
  j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='signal',mesh=0)],meshes=[dict(primitives=prims)],materials=mats,accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(bn))]),ensure_ascii=False).encode();j+=b' '*(-len(j)%4)
  open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bn)
