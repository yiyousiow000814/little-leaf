"""盖土和外面的地接得上吗：从上往下看，两份地一起，哪里看得穿"""
from check import *
import check
X=dict(glb('盖土'));X.update({k:v for k,v in glb('环境').items() if k[0] in('老地面','老路')});X.update(glb('洞口'));X.update({k:v for k,v in glb('洞身').items()});S3=scene(np.concatenate(list(X.values())))
for p,P in zip(PO,PATCH):
    e=sh.get_coordinates(sh.segmentize(P.exterior,.1));o=(np.random.default_rng(1).uniform(-.04,.04,e.shape)+e);O=np.c_[o[:,0]-OX,np.full(len(o),p.z+80),o[:,1]-OZ];d=S3.run(O.astype(np.float32),np.tile([0,-1.,0],(len(O),1)).astype(np.float32),query='DISTANCE');h=p.z+80-d;g=ground(o[:,0],o[:,1]);u,t=p.loc(o[:,0],o[:,1]);k=(h<g-.3)&(np.abs(sx(o[:,0],o[:,1])[1])>15);print(p.nm,'接缝看得穿',int(k.sum()),[(round(float(a),1),round(float(b),1),round(float(c),1)) for a,b,c in zip(u[k],t[k],(g-h)[k])][:: max(1,int(k.sum())//8)])
