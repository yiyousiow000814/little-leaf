# hgt.py HID "u,v;u,v"：院子模型里这一点的地面高（相对一楼地板）和材质
import json,struct,numpy as np,sys
H,S=sys.argv[1],sys.argv[2];q=[b for b in json.load(open('/tmp/mq/麦丘村.json')) if str(b['编号'])==H]
q=q[0]['位置'];o,r,i,FL=q['门面正中'],q['往右'],q['往屋里'],q['一楼地板海拔']
d=open(f'/tmp/gt/mqyard/院子_{H}.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=d[28+n:]
def acc(k):
    a=j['accessors'][k];b=j['bufferViews'][a['bufferView']];c={'VEC3':3,'SCALAR':1}[a['type']];t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']]
    return np.frombuffer(B,t,a['count']*c,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
M=[]
for nd in j['nodes']:
    if 'mesh' not in nd or 'colonly' in nd['name'] or '门' in nd['name']:continue
    T=np.array(nd.get('translation',[0,0,0]))
    for p in j['meshes'][nd['mesh']]['primitives']:
        v=acc(p['attributes']['POSITION'])+T;M.append((j['materials'][p['material']]['name'],v[acc(p['indices']).reshape(-1,3)]))
for s in S.split(';'):
    u,w=map(float,s.split(','));x=o[0]+r[0]*u+i[0]*w;z=o[1]+r[1]*u+i[1]*w;R=[]
    for m,t in M:
        a,b,c=t[:,0],t[:,1],t[:,2];D=(b[:,0]-a[:,0])*(c[:,2]-a[:,2])-(b[:,2]-a[:,2])*(c[:,0]-a[:,0]);D=np.where(abs(D)<1e-9,1e9,D)
        w1=((x-a[:,0])*(c[:,2]-a[:,2])-(z-a[:,2])*(c[:,0]-a[:,0]))/D;w2=((b[:,0]-a[:,0])*(z-a[:,2])-(b[:,2]-a[:,2])*(x-a[:,0]))/D;k=(D<1e8)&(w1>=0)&(w2>=0)&(w1+w2<=1)
        for h in (a[:,1]+w1*(b[:,1]-a[:,1])+w2*(c[:,1]-a[:,1]))[k]:R.append((round(float(h)-FL,3),m))
    print(u,w,sorted(R,reverse=True)[:3])
