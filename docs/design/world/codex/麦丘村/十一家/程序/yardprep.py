# 每家院子：平台多边形、石板范围
import json,struct,sys,numpy as np
d=json.load(open('/mnt/project-files/story/整平的地/数据/麦丘村/整平.json'))
for H in map(int,sys.argv[1:]):
    P=[q for q in d['平台'] if q['家']==H];m=max(P,key=lambda q:np.ptp(np.array(q['外圈']),0).prod());m['另外']=[q for q in P if q is not m];json.dump(m,open(f'/tmp/gt/mqyard/platform_{H}.json','w'))
    b=open(f'/tmp/gt/mqyard/院子_{H}.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bn=b[28+n:];A=[]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];c={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']];t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']];return np.frombuffer(bn,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    for nd in j['nodes']:
        if 'mesh' not in nd:continue
        T=np.array(nd.get('translation',[0,0,0]))
        for q in j['meshes'][nd['mesh']]['primitives']:
            mm=j['materials'][q['material']]['name'] if 'material' in q else ''
            if '石板' in mm or '台阶' in mm:
                v=(acc(q['attributes']['POSITION'])+T)[acc(q['indices']).reshape(-1,3)];N=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);up=abs(N[:,1])>.9*np.linalg.norm(N,axis=1);A+=v[up][:,:,[0,2]].round(3).tolist()
    json.dump(A,open(f'/tmp/gt/mqyard/paved_{H}.json','w'));print(H,m['名'],m['高'],len(A))
