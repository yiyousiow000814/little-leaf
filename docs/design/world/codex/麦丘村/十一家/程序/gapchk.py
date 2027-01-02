import json,struct,numpy as np,sys
H=sys.argv[1];d=open(f'x{H}/house_body.glb','rb').read();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);B=d[28+n:]
def acc(i):
    a=j['accessors'][i];b=j['bufferViews'][a['bufferView']];c={'VEC3':3,'SCALAR':1,'VEC4':4,'VEC2':2}[a['type']];t={5126:'f4',5125:'u4',5123:'u2',5121:'u1'}[a['componentType']]
    return np.frombuffer(B,t,a['count']*c,b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
for m in j['meshes']:
  for p in m['primitives']:
    if 'stone' not in j['materials'][p['material']]['name']:continue
    v=acc(p['attributes']['POSITION']);f=acc(p['indices']).reshape(-1,3);c=acc(p['attributes']['COLOR_0'])[:,:3].astype(float);c/=65535 if c.max()>255 else 255 if c.max()>1 else 1
    t=v[f];k=(t[:,:,2].mean(1)>.02)&(t[:,:,2].mean(1)<.12)&(np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2])>.004);tt=t[k];cc=c[f[k]].mean(1)
    R=[]
    for x,y,z_ in [(tt[i].mean(0)[0],tt[i].mean(0)[1],i) for i in range(len(tt))]:
        pass
    lum=cc.mean(1);o=np.argsort(lum);print('石面亮度分布',np.percentile(lum,[0,2,10,50,90,100]).round(3));
    for i in o[:40]:
        s=np.ptp(tt[i],axis=0)
        if s[0]<1.5:print(tt[i].mean(0).round(2),s.round(2),cc[i].round(3))
