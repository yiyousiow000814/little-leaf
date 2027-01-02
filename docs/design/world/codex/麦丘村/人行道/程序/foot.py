import json,struct,numpy as np,shapely,pickle
def tris(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    def rd(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];s=v.get('byteOffset',0)+a.get('byteOffset',0);t={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']];k={'VEC3':3,'SCALAR':1}[a['type']];return np.frombuffer(B[s:s+a['count']*k*np.dtype(t).itemsize],t).reshape(-1,k)
    for nd in J['nodes']:
        if 'mesh' not in nd:continue
        for r in J['meshes'][nd['mesh']]['primitives']:
            yield nd['name'],(J['materials'][r['material']]['name'] if 'material' in r else '-'),rd(r['attributes']['POSITION'])[rd(r['indices']).ravel()].astype(float).reshape(-1,3,3)+np.array(nd.get('translation',[0,0,0]))
def foot(ts):
    P=shapely.polygons(ts[:,:,[0,2]]);return shapely.union_all(P[shapely.area(P)>1e-5],grid_size=1e-3).buffer(.06).buffer(-.03)
G=[];th=np.radians(231.34);c,s=np.cos(th),np.sin(th)
for n,m,t in tris('/tmp/gx/proj/house_11082/ground.glb'):
    q=t.reshape(-1,3);w=np.c_[q[:,0]*c+q[:,2]*s+7287.26,q[:,1],-q[:,0]*s+q[:,2]*c+8528.13].reshape(-1,3,3);G.append(shapely.convex_hull(foot(w)))
for n,m,t in tris('/tmp/gx/proj/maiqiu_houses/yard/yard_11090.glb'):
    if m in('院子_草','外面_草','车位_石板','小路_石板','门口_石板'):G.append(foot(t))
u=shapely.union_all(G).buffer(.4).buffer(-.42);print(u.area,u.bounds);pickle.dump(u,open('foot.pkl','wb'))
