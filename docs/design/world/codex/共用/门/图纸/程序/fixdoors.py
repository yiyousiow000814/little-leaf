# 门的小毛病：python3 fixdoors.py 旧门夹 新门夹   （2027-01-01，用户说「都修好」）。加的零件记在 dooradds.json，画图纸时照它起名
import sys,os,json,struct,re,numpy as np
_n0=__name__;A0=sys.argv[1:];sys.argv=['x',A0[0],'-'];exec(open('doors.py').read().split("if __name__=='__main__' and OUT=='-'")[0])
from fixlamps import box,prism
def rd(f):
  g=eng.Glb(f);return g,[dict(node=q['name'],t=np.array(q.get('translation',[0,0,0]),float),mat=g.j['materials'][p['material']]['name'],it=g.j['accessors'][p['indices']]['componentType'],I=g.acc(p['indices']).ravel().astype(int),**{k:g.acc(v).astype(float) for k,v in p['attributes'].items()}) for q in g.j['nodes'] if 'mesh' in q for p in g.j['meshes'][q['mesh']]['primitives']]
def wr(f,g,M):
  J=json.loads(json.dumps(g.j));bn=bytearray();acc=[];views=[]
  def put(d,ct,n,t,tg,ex={}):
    views.append(dict(buffer=0,byteOffset=len(bn),byteLength=len(d),target=tg));bn.extend(d);bn.extend(b'\0'*(-len(bn)%4));acc.append(dict(bufferView=len(views)-1,componentType=ct,count=n,type=t,**ex));return len(acc)-1
  it=iter(M);new={}
  for q in J['nodes']:
    if 'mesh' not in q:continue
    assert q['mesh'] not in new;new[q['mesh']]=1
    for p in J['meshes'][q['mesh']]['primitives']:
      m=next(it);P=m['POSITION']
      for k in p['attributes']:
        a=m[k].astype('<f4');p['attributes'][k]=put(a.tobytes(),5126,len(a),f'VEC{a.shape[1]}',34962,dict(min=[float(x) for x in a.min(0)],max=[float(x) for x in a.max(0)]) if k=='POSITION' else {})
      c=5125 if len(P)>65535 else m['it'];p['indices']=put(m['I'].astype('<'+eng.CT[c]).tobytes(),c,len(m['I']),'SCALAR',34963)
    if q['name'].startswith('门扇'):q['translation']=[float(x) for x in next(m['t'] for m in M if m['node']==q['name'])]
  J.update(accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(bn))]);j=json.dumps(J,ensure_ascii=False,separators=(',',':')).encode();j+=b' '*(-len(j)%4);open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bn))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bn),b'BIN\0')+bytes(bn))
cyl=lambda x,y0,y1,z,r,n=12:prism([(x+r*np.cos(a),z+r*np.sin(a)) for a in np.linspace(0,2*np.pi,n+1)[:-1]],y0,y1)
def go(n,ops):
  f=f'{A0[0]}/模型/{n}.glb';g,M=rd(f);ps,_=load(f);log=[]
  W=lambda p:next(m for m in M if m['node']==(p.node if p.node!='门扇_固定' else '框') and m['mat']==p.matname)
  sel=lambda nm,c=None,nd=None:[p for p in ps if p.name==nm and (nd is None or p.node==nd) and (c is None or c(p))]
  def vt(p):m=W(p);i=np.unique(p.I);assert np.abs(m['POSITION'][i]+m['t']-p.pr['P'][i]).max()<1e-4,(n,p.name);return m,i
  def shift(q,v):
    assert q,(n,v)
    for p in q:m,i=vt(p);m['POSITION'][i]+=v;p.pr['P'][i]+=v
  def ext(q,ax,cond,to):   # 一头的点移到一个位置
    assert q,n
    for p in q:
      m,i=vt(p);X=m['POSITION'][i,ax]+m['t'][ax];k=cond(X);assert 0<k.sum()<len(i),(n,p.name,k.sum(),len(i));m['POSITION'][i[k],ax]=to-m['t'][ax];p.pr['P'][i[k],ax]=to
  def foot():   # 门框、门套两条腿的下头是斜的（45 度），只有尖角碰地：拉平
    for p in ps:
      if p.node=='框' and p.name in('外门套','里门套','门框','石门套','墙套') and p.size[0]>.5 and p.size[1]>1.5:
        m,i=vt(p);P=p.pr['P'][i];xo=max(abs(p.lo[0]),abs(p.hi[0]));d=xo-abs(P[:,0]);k=(P[:,1]<.45)&(d<.3);b=k&(abs(P[:,1]-p.lo[1]-d)<.003);assert b.sum()>=8,(n,p.name,b.sum());P[k,1]-=d[k];assert P[k,1].min()>p.lo[1]-.01,(n,p.name);m['POSITION'][i]=P-m['t'];p.pr['P'][i]=P;foot.n+=1
  foot.n=0;foot()
  def add(name,like,Q,node=None):   # 颜色和材料跟 like 一样
    m=W(like);m=m if node is None else next(x for x in M if x['node']==node and x['mat']==like.matname);i=np.unique(like.I);C=np.median(like.pr['C'][i],0)[:m['COLOR_0'].shape[1]];U2=np.median(like.pr['UV2'][i],0);c=np.concatenate([np.array(q,float) for q in Q]);cc=c.mean(0);P=[];N=[];U=[];I=[];o=len(m['POSITION'])
    for q in Q:
      q=np.array(q,float);v=np.cross(q[1]-q[0],q[2]-q[0]);v/=np.linalg.norm(v)
      if (q.mean(0)-cc)@v<0:q,v=q[::-1],-v
      a=int(abs(v).argmax());u=q[:,[2,1]] if a==0 else q[:,[0,2]] if a==1 else q[:,[0,1]];s=o+sum(map(len,P));P.append(q-m['t']);N.append(np.tile(v,(len(q),1)));U.append(u);I+=[s+x for k in range(1,len(q)-1) for x in(0,k,k+1)]
    k=sum(map(len,P));m['POSITION']=np.r_[m['POSITION'],np.concatenate(P)];m['NORMAL']=np.r_[m['NORMAL'],np.concatenate(N)];m['TEXCOORD_0']=np.r_[m['TEXCOORD_0'],np.concatenate(U)];m['TEXCOORD_1']=np.r_[m['TEXCOORD_1'],np.tile(U2,(k,1))];m['COLOR_0']=np.r_[m['COLOR_0'],np.tile(C,(k,1))];m['I']=np.r_[m['I'],I];log.append((name,m['node'],c.min(0).round(5).tolist(),c.max(0).round(5).tolist()))
  def pivot(nd,t):
    for m in M:
      if m['node']==nd:d=np.array(t,float)-m['t'];m['POSITION']-=d;m['t']=np.array(t,float)
  ops(sel,shift,ext,add,pivot);os.makedirs(A0[1]+'/模型',exist_ok=True);wr(f'{A0[1]}/模型/{n}.glb',g,M);foot_n.append(foot.n);return log
def feet(sel,ext):   # 拉手脚伸到玻璃
  for nd in('门扇_左','门扇_右'):
    gl=max(p.hi[2] for p in sel('玻璃',nd=nd));q=sel('拉手脚',nd=nd);ext(q,2,lambda z:z<min(p.lo[2] for p in q)+.01,gl-.001)
def xy(sel,shift,ext,add,pivot):
  feet(sel,ext);L=sel('气窗边柱')[0];B=lambda a,b:add('气窗木条',L,box((a[0],a[1],-.078),(b[0],b[1],-.047)))
  for a,b in((-.982,-.968),(-.502,-.478),(-.012,.012),(.478,.502),(.968,.982)):B((a,2.368),(b,2.777))
  for a,b in((2.368,2.397),(2.753,2.777)):
    for x in(-.970,-.480,.010,.500):B((x+.0005,a),(x+.4695,b))
def hb(sel,shift,ext,add,pivot):feet(sel,ext);ext(sel('门柱'),2,lambda z:z<-.2,-.220)
def jc(sel,shift,ext,add,pivot):feet(sel,ext);s=sel('感应器')+sel('感应器红窗');shift(s,[0,.008,0])
def lg(sel,shift,ext,add,pivot):feet(sel,ext)
def jq(sel,shift,ext,add,pivot):feet(sel,ext);shift(sel('感应器')+sel('感应器红窗'),[0,0,-.0050])
def xs(sel,shift,ext,add,pivot):
  o=lambda p:p.c[2]>-1;shift(sel('感应器',o)+sel('感应器红窗',o),[0,0,-.0105]);o=lambda p:p.c[2]<-1;shift(sel('感应器',o)+sel('感应器红窗',o),[0,0,-.0845])
def yd(sel,shift,ext,add,pivot):
  q=sel('夹间侧墙');ext(q,2,lambda z:z>-.45,-.3845);ext(q,2,lambda z:z<-1.8,-1.8755);o=lambda p:p.c[2]>-1;shift(sel('感应器',o)+sel('感应器红窗',o),[0,.0305,0]);h=sel('扶手')
  for p in h:
    s=np.sign(p.c[0])
    for z in(-.72,-1.125,-1.53):a,b=sorted((s*.998,s*1.0265));add('扶手座',p,box((a,.992,z-.012),(b,1.008,z+.012)))
def sm(sel,shift,ext,add,pivot):
  h=sel('合页座');shift(h,[0,0,.008])
  for p in h:
    s=np.sign(p.c[0]);a,b=sorted((s*.800,s*.832));add('合页座底片',p,box((a,p.lo[1]+.004,.0350),(b,p.hi[1]-.004,.0535)))
  for nd,x in(('门扇_左',-.798),('门扇_右',.798)):pivot(nd,(x,0,.064))
def lc(sel,shift,ext,add,pivot):pivot('门扇',(-.616,0,-.288))
def bm(sel,shift,ext,add,pivot):ext(sel('门闩挡'),2,lambda z:z>-.04,-.0255)
def fh(sel,shift,ext,add,pivot):p=sel('门上的座')[0];add('座上的轴',p,cyl(-.170,2.080,2.119,-.134,.006))
foot_n=[]
OPS={'自动门_小叶镇':xy,'自动门_海边小镇':hb,'自动门_长桥镇':jc,'自动门_灯河港':lg,'自动门_旧城区':jq,'两道自动门_雪山村庄':xs,'自动门_云端城市':yd,'沙漠店门':sm,'老城重门':lc,'薄木板门':bm,'防火门':fh}
if _n0=='__main__':
  R={}
  no=lambda *a:None
  for n in sorted(os.path.basename(f)[:-4] for f in glob.glob(A0[0]+'/模型/*.glb')):
    if '风幕' in n:continue
    R[n]=go(n,OPS.get(n,no));print(n,len(R[n]),foot_n[-1])
    if n not in OPS and not foot_n[-1]:open(f'{A0[1]}/模型/{n}.glb','wb').write(open(f'{A0[0]}/模型/{n}.glb','rb').read())
  J=json.load(open(A0[0]+'/模型.json'));t0=open(A0[0]+'/模型.json').read()
  for n in J['模型']:   # 三角数和转轴跟着改
    f=f'{A0[1]}/模型/{n}.glb'
    if not os.path.exists(f) or open(f,'rb').read()==open(f'{A0[0]}/模型/{n}.glb','rb').read():continue
    g=eng.Glb(f);J['模型'][n]['三角']=sum(g.j['accessors'][p['indices']]['count'] for m in g.j['meshes'] for p in m['primitives'])//3
    for q in g.j['nodes']:
      if q['name'] in J['模型'][n].get('门扇原点',{}):x,y,z=q['translation'];J['模型'][n]['门扇原点'][q['name']]=[round(x,4)+0.,round(-z,4)+0.,round(y,4)+0.]
  ind=next((i for i in(None,1,2,4) if json.dumps(json.loads(t0),ensure_ascii=False,indent=i).strip()==t0.strip()),1);open(A0[1]+'/模型.json','w').write(json.dumps(J,ensure_ascii=False,indent=ind)+('\n' if t0.endswith('\n') else ''))
  R={k:v for k,v in R.items() if v}
  json.dump(R,open('dooradds.json','w'),ensure_ascii=False)
