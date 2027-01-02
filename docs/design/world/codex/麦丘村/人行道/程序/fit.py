import sys,json,struct,numpy as np,shapely;sys.path.insert(0,'/tmp/pv');sys.argv=['x']
from base import *
import topo;topo.setup(P.rsplit('/',2)[0])
def rd(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    for nd in J['nodes']:
        if 'mesh' not in nd:continue
        for pr in J['meshes'][nd['mesh']]['primitives']:
            a=J['accessors'][pr['attributes']['POSITION']];v=J['bufferViews'][a['bufferView']];s=v.get('byteOffset',0)+a.get('byteOffset',0);x=np.frombuffer(B[s:s+a['count']*12],'<f4').reshape(-1,3).astype(float)
            yield (J['materials'][pr['material']]['name'] if 'material' in pr else '-'),x+np.array(nd.get('translation',[0,0,0]))
th=np.radians(231.34);c,s=np.cos(th),np.sin(th)
def rep(n,x):
    pt=shapely.points(x[:,[0,2]]);i=shapely.contains(WK,pt);e=x[:,1]-topo.road(x[:,0],x[:,2])
    top=i&(e>-.05)&(e<.35)
    if top.sum()<5:return
    d=shapely.distance(pt[top],WK.boundary);h=shapely.convex_hull(shapely.multipoints(x[top][:,[0,2]]));print(n,top.sum(),'离边最远',d.max().round(2),'高',np.percentile(e[top],[5,50,95]).round(3),[round(v,1) for v in h.bounds])
for m,x in rd('/tmp/gx/proj/maiqiu_houses/yard/yard_11090.glb'):
    if m in('门口_石板','人行道补边','车位_石板'):rep('11090 '+m,x)
for m,x in rd('/tmp/gx/proj/house_11082/paving_steps.glb'):
    w=np.c_[x[:,0]*c+x[:,2]*s+7287.26,x[:,1]+64.20,-x[:,0]*s+x[:,2]*c+8528.13];rep('11082 '+m,w)
for m,x in rd('/tmp/gx/proj/house_11082/ground.glb'):
    w=np.c_[x[:,0]*c+x[:,2]*s+7287.26,x[:,1]+64.20,-x[:,0]*s+x[:,2]*c+8528.13];rep('11082g '+m,w)
