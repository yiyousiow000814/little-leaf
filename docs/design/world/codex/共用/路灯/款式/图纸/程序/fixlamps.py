# 接好五款路灯的灯头：python3 fixlamps.py 旧模型夹 新模型夹   （2027-01-01，用户说「都修好」）
# 近的、远的、高的、低的都用同一组数改；在「没有抬高」的坐标里改好，再照 lift 抬回去
import sys,os,json,glob,struct,eng,numpy as np
def lift(v,A):
  a,b,d,s=A;y=v[:,1];t=np.clip((y-a)/(b-a),0,1);k=1+(s-1)*t*t*(3-2*t);return np.c_[v[:,0]*k,np.where(y<a,y,np.where(y<b,a+(y-a)*(1+d/(b-a)),b+d+(y-b)*s)),v[:,2]*k]
def unlift(v,A):
  a,b,d,s=A;y=v[:,1];y=np.where(y<a,y,np.where(y<b+d,a+(y-a)/(1+d/(b-a)),b+(y-b-d)/s));t=np.clip((y-a)/(b-a),0,1);k=1+(s-1)*t*t*(3-2*t);return np.c_[v[:,0]/k,y,v[:,2]/k]
def read(f):
  g=eng.Glb(f);return g,[dict(mat=g.j['materials'][p['material']]['name'],I=g.acc(p['indices']).ravel().astype(int),**{k:g.acc(v).astype(float) for k,v in p['attributes'].items()}) for p in g.j['meshes'][0]['primitives']]
def write(f,g,M):
  J=json.loads(json.dumps(g.j));bn=bytearray();acc=[];views=[]
  def put(d,ct,n,t,tg,ex={}):
    views.append(dict(buffer=0,byteOffset=len(bn),byteLength=len(d),target=tg));bn.extend(d);bn.extend(b'\0'*(-len(bn)%4));acc.append(dict(bufferView=len(views)-1,componentType=ct,count=n,type=t,**ex));return len(acc)-1
  assert len(J['meshes'])==1
  for q,m in zip(J['meshes'][0]['primitives'],M):
    for k in q['attributes']:
      a=m[k].astype('<f4');q['attributes'][k]=put(a.tobytes(),5126,len(a),f'VEC{a.shape[1]}',34962,dict(min=[float(x) for x in a.min(0)],max=[float(x) for x in a.max(0)]) if k=='POSITION' else {})
    i=m['I'].astype('<u4');q['indices']=put(i.tobytes(),5125,len(i),'SCALAR',34963)
  J.update(accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(bn))]);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bytes(bn))
def add(m,Q,code):   # 平的面，朝外
  c=np.concatenate([np.array(q,float) for q in Q]).mean(0);P=[];N=[];U=[];I=[];o=len(m['POSITION'])
  for q in Q:
    q=np.array(q,float);v=np.cross(q[1]-q[0],q[2]-q[0]);v/=np.linalg.norm(v)
    if (q.mean(0)-c)@v<0:q,v=q[::-1],-v
    a=int(abs(v).argmax());u=q[:,[2,1]] if a==0 else q[:,[0,2]] if a==1 else q[:,[0,1]];s=o+sum(map(len,P));P.append(q);N.append(np.tile(v,(len(q),1)));U.append(u);I+=[s+x for k in range(1,len(q)-1) for x in(0,k,k+1)]
  n=sum(map(len,P));m['POSITION']=np.r_[m['POSITION'],np.concatenate(P)];m['NORMAL']=np.r_[m['NORMAL'],np.concatenate(N)];m['TEXCOORD_0']=np.r_[m['TEXCOORD_0'],np.concatenate(U)];m['COLOR_0']=np.r_[m['COLOR_0'],np.tile([code,0,0,m['COLOR_0'][0,3]],(n,1))];m['I']=np.r_[m['I'],I]
def prism(pts,y0,y1):   # 平躺的多边形往上推
  B=[(x,y0,z) for x,z in pts];T=[(x,y1,z) for x,z in pts];n=len(pts);return [B,T]+[[B[k],B[(k+1)%n],T[(k+1)%n],T[k]] for k in range(n)]
def box(lo,hi):return prism([(lo[0],lo[2]),(hi[0],lo[2]),(hi[0],hi[2]),(lo[0],hi[2])],lo[1],hi[1])
def hit(T,o,d):   # 从 o 往 d 看，打到的距离
  a=T[:,0];e1=T[:,1]-a;e2=T[:,2]-a;h=np.cross(d,e2);D=(e1*h).sum(1);ok=abs(D)>1e-12;D=np.where(ok,D,1);s=o-a;u=(s*h).sum(1)/D;q=np.cross(s,e1);v=(q@d)/D;t=(e2*q).sum(1)/D;return np.sort(t[ok&(u>=-1e-5)&(v>=-1e-5)&(u+v<=1+1e-5)&(t>1e-5)])
def fix(n,M,near,ps=None):   # near：近的那款，没有抬高的坐标，用来量
  W={m['mat']:m for m in M};S={m['mat']:m for m in near};tri=lambda m:m['POSITION'][m['I'].reshape(-1,3)];did='';P=lambda k:W[k]['POSITION']
  if n.startswith('小村子'):
    w='墙' in n;top=.22 if w else 3.8;q=P('木');k=(abs(q[:,1]-top)<.003)&(abs(q[:,0])<.105)&(abs(q[:,2])<.135);assert k.sum()>3,n;T=tri(S['木']);T=T[T[:,:,1].min(1)>top+.005];d=[]
    if w:   # 帽子原来没有底面，补一片
      m=W['木'];o=len(m['POSITION']);m['POSITION']=np.r_[q,[(-.12,.23,.004),(.12,.23,.004),(.12,.23,.16),(-.12,.23,.16)]];q=m['POSITION'];k=np.r_[k,[False]*4];m['NORMAL']=np.r_[m['NORMAL'],[[0,-1.,0]]*4];m['TEXCOORD_0']=np.r_[m['TEXCOORD_0'],[(-.12,0),(.12,0),(.12,.156),(-.12,.156)]];m['COLOR_0']=np.r_[m['COLOR_0'],np.tile([.35,0,0,m['COLOR_0'][0,3]],(4,1))];m['I']=np.r_[m['I'],o+np.array([0,1,2,0,2,3])];T=np.r_[T,[[(-.12,.23,.004),(.12,.23,.004),(.12,.23,.16)],[(-.12,.23,.004),(.12,.23,.16),(-.12,.23,.16)]]]
    for i in np.where(k)[0]:
      h=hit(T,np.array([q[i,0]*.98,top,q[i,2]*.98 if not w else q[i,2]-.0005]),np.array([0,1.,0]));d.append(h[0]);q[i,1]=top+h[0]+.003
    did=f'弯木上头加长 {min(d)*1000:.0f}～{max(d)*1000:.0f}'
  elif n.startswith('枫林城') and '檐' not in n:
    add(W['木'],prism([(0,.130),(.1125,.065),(.1125,-.065),(0,-.130),(-.1125,-.065),(-.1125,.065)],3.402,3.428),.6);add(W['木'],prism([(0,.1155),(.100,.0578),(.100,-.0578),(0,-.1155),(-.100,-.0578),(-.100,.0578)],3.588,3.6195),.6);did='木框口和檐底各加一块六角板'
  elif n.startswith('雪山村庄') and '墙' not in n:
    q=P('旧铁');a=q[:,1]>3.7;c=0
    for s,e in((( .0125,.0265),(.009,.090)),((.0145,-.0255),(.0605,-.0735)),((-.030,-.0015),(-.0895,.0235))):
      s,e=np.array(s),np.array(e);ax=np.array([s*.55])[0];k=a&(np.hypot(q[:,0]-s[0]*.8,q[:,2]-s[1]*.8)<.018);w=np.clip((4.07-q[k,1])/(4.07-3.78),0,1)[:,None];q[k]=q[k]+np.c_[w*(e-s)[0],w*-.012,w*(e-s)[1]];c+=k.sum()
    assert c==a.sum(),(n,c,a.sum());did='三根帽撑的脚往外踩到劈木上'
  elif n.startswith('海边小镇'):
    if '墙' in n:add(W['铜'],prism([(.106*np.cos(t),.185+.106*np.sin(t)) for t in np.linspace(0,2*np.pi,17)[:-1]],-.204,-.192),.6);did='铜座中间加一块圆底板'
    else:q=P('铜');k=(q[:,1]<3.4285)&(q[:,1]>3.42);assert k.sum()>5;q[k,1]-=.0140;did='铜座底往下 14'
  elif n.startswith('雾泉乡'):
    w='墙' in n;cz=.13 if w else 0;sc=.58 if w else 1;L=sorted([p for p in ps if p.name.startswith('百叶')],key=lambda p:-p.c[1]);D=[p for p in ps if p.name in('光筒','木柱','托木')];TD=np.concatenate([p.pr['P'][p.I] for p in D]);top=next(p for p in ps if p.name=='顶木');r=.011*sc;c=0
    for p in L:
      y=p.lo[1]+.45*p.size[1];T=p.pr['P'][p.I]
      for d in((1,0,0),(-1,0,0),(0,0,1),(0,0,-1)):
        d=np.array(d,float);o=np.array([0,y,cz]);a=hit(TD,o+[1e-4,0,2e-4],d);b=hit(T,o+[1e-4,0,2e-4],d)
        if not len(b):continue
        x0=(a[a<b[0]+.002].max() if len(a) and (a<b[0]+.002).any() else .0)-.004;x1=b[0]+.004
        if x1-x0<.006:continue
        e=np.abs(np.array([d[2],0,d[0]]))*r;A=o+d*x0-e-[0,r,0];B=o+d*x1+e+[0,r,0];add(W['木'],box(np.minimum(A,B),np.maximum(A,B)),.32);c+=1
    t=next(p for p in ps if p.name=='光筒').hi[1];add(W['木'],box((-.012*sc,t-.006,cz-.012*sc),(.012*sc,top.lo[1]+.006,cz+.012*sc)),.32);did=f'百叶里面加 {c} 根小横木，顶木下面加一根小柱'
  return did
if __name__=='__main__':
  SRC,OUT=sys.argv[1:3];sys.argv=['x',SRC+'/..'];import lamps
  A5=('小村子','枫林城','雪山村庄','雾泉乡','海边小镇')
  for f in sorted(glob.glob(SRC+'/*.glb')+glob.glob(SRC+'/远/*.glb')):
    n=os.path.basename(f)[:-4]
    if not n.startswith(A5) or '檐' in n:continue
    g,M=read(f);A=next((q['extras']['lift'] for q in g.j['nodes'] if 'lift' in q.get('extras',{})),None)
    _,S=read(f'{SRC}/{n}.glb')
    if A:   # 都先换成低的那款的坐标
      AL=next(q['extras']['lift'] for q in eng.Glb(f"{SRC}/{n.rsplit('_',1)[0]}_低.glb").j['nodes'] if 'lift' in q.get('extras',{}))
      for m in M+S:m['POSITION']=lift(unlift(m['POSITION'],A),AL)
    d=fix(n,M,S,lamps.load(f'{SRC}/{n}.glb')[0] if n.startswith('雾泉乡') else None)
    if not d:continue   # 雪山村庄挂墙的本来就接住
    if A:
      for m in M:m['POSITION']=lift(unlift(m['POSITION'],AL),A)
    o=f.replace(SRC,OUT);os.makedirs(os.path.dirname(o),exist_ok=True);write(o,g,M);print('远' if '/远/' in f else '近',n,d)
