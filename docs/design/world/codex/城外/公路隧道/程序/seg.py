"""细的和简单的洞身，每一段从第几米到第几米，要一样"""
from lay import *
import struct
def parts(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];R={}
    for nd in j['nodes']:
        v=[]
        for p in j['meshes'][nd['mesh']]['primitives']:
            m=j['materials'][p['material']]['name'];q=j['accessors'][p['attributes']['POSITION']];w=j['bufferViews'][q['bufferView']];P=np.frombuffer(B,np.float32,q['count']*3,w.get('byteOffset',0)).reshape(-1,3);R[nd['name'],m]=P
    return R
a,b=parts(OUT+'洞身.glb'),parts(OUT+'远处.glb');bad=[]
for (k,m),P in a.items():
    if m!='拱顶' or ('远'+k,m) not in b:continue
    r=[sx(Q[:,0]+OX,Q[:,2]+OZ)[0] for Q in(P,b['远'+k,m])];v=[round(float(x),1) for q in r for x in(q.min(),q.max())];print(k,v) if max(abs(v[0]-v[2]),abs(v[1]-v[3]))>1 else None
