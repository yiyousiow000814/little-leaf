# clipyard.py HID：院子里「人行道补边」的新石板占了哪一块，写成多边形，测试场景照这条边切掉旧人行道
import json,struct,sys,numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
H=int(sys.argv[1]);q=[b for b in json.load(open('/tmp/mq/麦丘村.json')) if b['编号']==H][0]['位置'];o=np.array(q['门面正中']);r=np.array(q['往右']);i_=np.array(q['往屋里'])
d=open(f'/tmp/gt/mqyard/院子_{H}.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=d[28+n:]
def acc(k):
    a=j['accessors'][k];b=j['bufferViews'][a['bufferView']];c={'VEC3':3,'SCALAR':1}[a['type']];t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]
    return np.frombuffer(B,t,a['count']*c,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
P=[]
for nd in j['nodes']:
    if 'mesh' not in nd:continue
    T=np.array(nd.get('translation',[0,0,0]))
    for p in j['meshes'][nd['mesh']]['primitives']:
        if 'material' not in p or j['materials'][p['material']]['name']!='人行道补边':continue
        for a in (acc(p['attributes']['POSITION'])+T)[acc(p['indices']).reshape(-1,3)]:
            n_=np.cross(a[1]-a[0],a[2]-a[0])
            if abs(n_[1])>.5*np.linalg.norm(n_)+1e-12:P.append(Polygon(a[:,[0,2]]).buffer(.002))
U=unary_union(P)
if len(sys.argv)>2: # 只要 u 在这两个数中间的一段
    a,b=map(float,sys.argv[2].split(','));U=U.intersection(Polygon([o+r*x+i_*y for x,y in((a,-4),(b,-4),(b,1),(a,1))]))
out=[]
for g in ([U] if U.geom_type=='Polygon' else U.geoms):
    c=np.array(g.exterior.coords)-o;print(round(g.area,1),'u',(c@r).min().round(2),(c@r).max().round(2),'v',(c@i_).min().round(2),(c@i_).max().round(2))
    k=g.buffer(-.02).simplify(.004)
    if g.area>.3 and k.geom_type=='Polygon':out.append(np.array(k.exterior.coords)[:-1].round(3).tolist())
json.dump(out,open(f'/tmp/n/g9/mqyard/clip_{H}.json','w'));print([len(k) for k in out])
