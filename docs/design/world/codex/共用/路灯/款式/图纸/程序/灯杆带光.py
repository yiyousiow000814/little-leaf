# light from the bulb runs a little way down the iron: raises COLOR_0.r of material 铁, nothing else
import json,struct,sys,numpy as np
def run(src,dst):
  b=bytearray(open(src,'rb').read());n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=28+n
  L=[x['translation'] for x in j['nodes'] if x.get('name')=='light_0'];L=np.array(L[0]) if L else None;k=0
  def view(i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];m=4 if a['type']=='VEC4' else 3
    st=v.get('byteStride',0);assert a['componentType']==5126 and st in(0,4*m),(a,v)
    return np.frombuffer(b,'f4',a['count']*m,o+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,m)
  for m in j['meshes']:
    for q in m['primitives']:
      if j['materials'][q['material']]['name']!='铁':continue
      P=view(q['attributes']['POSITION']);C=view(q['attributes']['COLOR_0'])
      if L is None:raise SystemExit('no light in '+src)
      wall=L[1]<1;d=np.linalg.norm(P-L,axis=1)
      t=np.clip(1-d/(.9 if wall else 2.1),0,1);C[:,0]=np.maximum(C[:,0]*1.6,.92*t**1.5);k+=len(P)
  open(dst,'wb').write(b);print(dst,k)
if __name__=='__main__':run(*sys.argv[1:3])
