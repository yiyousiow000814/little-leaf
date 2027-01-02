# 第 6 版 = 新做的墙、柱、门、栏杆 + 第 5 版的草地（院子_草、外面的地、人行道补边），再拿掉跟 11082、坡上两家重复的
import sys,json,struct,re,numpy as np;sys.path.insert(0,'/tmp/x')
from cmp import acc
from gl import rd
R='/home/user/little-leaf/docs/design/world/codex/麦丘村/整平的地/Godot/整平/麦丘村/整平.glb'
import os,subprocess
V5='/tmp/w/v5.glb'
if not os.path.exists(V5):open(V5,'wb').write(open(R,'rb').read())
a,ab=rd('/tmp/lv/data/mqnew/整平.glb');b,bb=rd(V5);OUT=sys.argv[1]
GR={'院子_草','人行道补边','外面_草'}
def drop(c):
  x=(c[:,0]>7276.9)&(c[:,0]<7285.2)&(c[:,2]>8528.3)&(c[:,2]<8536.6)
  return x|((np.abs(c[:,0]-7294.82)<.6)&(np.abs(c[:,2]-8634.52)<.6))|((np.abs(c[:,0]-7297.98)<.6)&(np.abs(c[:,2]-8636.02)<.6))
bu=bytearray();AC=[];BV=[];ME=[];NO=[];MT=[dict(m) for m in a['materials']];mi={m['name']:i for i,m in enumerate(MT)}
IM=[];PAD=lambda:bu.extend(b'\0'*(-len(bu)%4))
for im in a['images']:
  v=a['bufferViews'][im['bufferView']];d=ab[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];PAD();BV.append(dict(buffer=0,byteOffset=len(bu),byteLength=len(d)));bu+=d;IM.append({**im,'bufferView':len(BV)-1})
CTS={5126:'<f4',5123:'<u2',5125:'<u4'}
def put(x,ty,ct,mm=False):
  PAD();d=x.astype(CTS[ct]);r=d.tobytes();BV.append(dict(buffer=0,byteOffset=len(bu),byteLength=len(r)));bu.extend(r);o=dict(bufferView=len(BV)-1,componentType=ct,count=len(d),type=ty)
  if mm:o.update(min=[float(v) for v in d.min(0)],max=[float(v) for v in d.max(0)])
  AC.append(o);return len(AC)-1
TY={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}
def prim(j,by,q,o,cut=False):
  m=j['materials'][q['material']]['name'] if 'material' in q else None
  I=acc(j,by,q['indices']).astype(int).reshape(-1,3);at={k:acc(j,by,v) for k,v in q['attributes'].items()};P=at['POSITION']
  if cut and m in('门柱_石','门柱帽_石','车位_石板',None):
    c=(P[I]+o).mean(1);k=drop(c)&((m is not None)|((P[I]+o)[:,:,1].max(1)<66));
    if k.any():
      I=I[~k];u,i=np.unique(I,return_inverse=True);I=i.reshape(-1,3);at={e:v[u] for e,v in at.items()};print('拿掉',m,int(k.sum()))
      if not len(I):return None
  n=len(at['POSITION']);r=dict(attributes={k:put(v,TY[v.shape[1]],5126,k=='POSITION') for k,v in at.items()},indices=put(I.reshape(-1),'SCALAR',5123 if n<65535 else 5125))
  if m:
    if m not in mi:mi[m]=len(MT);MT.append({k:v for k,v in next(x for x in b['materials'] if x['name']==m).items()})
    r['material']=mi[m]
  return r
B={n['name']:n for n in b['nodes']};done=set();Nn={}
def add(n,pr,ch=None):
  ME.append(dict(primitives=pr,name=n['name'].split('-')[0]));o={k:v for k,v in n.items() if k not in('mesh','children')};o['mesh']=len(ME)-1;NO.append(o);Nn[n['name']]=len(NO)-1
kids=[]
for n in a['nodes']:
  if re.match(r'大门(47|57)_',n['name']) or '外面的地' in n['name']:continue
  g=n['name'];o=np.array(n.get('translation',[0,0,0]));isb=g.startswith('块_') and '-' not in g and '远看' not in g;pr=[]
  for q in a['meshes'][n['mesh']]['primitives']:
    m=a['materials'][q['material']]['name'] if 'material' in q else None
    if isb and m in GR:continue
    r=prim(a,ab,q,o,g.startswith('块_'))
    if r:pr.append(r)
  if isb and g in B:
    bn=B[g];assert np.allclose(bn.get('translation'),o);done.add(g)
    pr+=[prim(b,bb,q,o) for q in b['meshes'][bn['mesh']]['primitives'] if b['materials'][q['material']]['name'] in GR]
  add(n,pr)
  if n.get('children'):kids.append((g,[a['nodes'][c]['name'] for c in n['children']]))
for n in b['nodes']:
  g=n['name']
  if '外面的地' in g or (g.startswith('块_') and '-' not in g and '远看' not in g and g not in done):
    pr=[prim(b,bb,q,None) for q in b['meshes'][n['mesh']]['primitives'] if '外面的地' in g or b['materials'][q['material']]['name'] in GR]
    if pr:add(n,pr)
for g,c in kids:NO[Nn[g]]['children']=[Nn[x] for x in c]
ch={c for n in NO for c in n.get('children',[])};PAD()
j=dict(asset=a['asset'],scene=0,scenes=[dict(nodes=[i for i in range(len(NO)) if i not in ch])],nodes=NO,meshes=ME,materials=MT,accessors=AC,bufferViews=BV,buffers=[dict(byteLength=len(bu))],images=IM,textures=a['textures'],samplers=a['samplers'])
J=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
open(OUT,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(bu))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(bu),b'BIN\0')+bu);print(len(NO),round(os.path.getsize(OUT)/1e6,1),'没有碰撞的门',[n['name'] for n in NO if re.match(r'大门\d+_[左右]$',n['name']) and not n.get('children')])
