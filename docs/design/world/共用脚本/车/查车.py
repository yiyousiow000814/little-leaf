# 查车的成品夹：python3 查车.py 车夹… → 每份的三角数、轮胎有没有着地、缺法线的点；只在不合格时写「不合格」
import sys,json,struct,os,glob,numpy as np
LIM=dict(近=300000,中=42000,远=10000)
def load(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);b0=28+n
    def A(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];w=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)[a['type']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];return np.frombuffer(d,t,a['count']*w,b0+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
    R=[]
    for nd in J['nodes']:
        if 'mesh' not in nd:continue
        for p in J['meshes'][nd['mesh']]['primitives']:R.append((nd['name'],np.array(nd.get('translation',(0,0,0))),A(p['attributes']['POSITION']),A(p['attributes']['NORMAL']),A(p['indices']).ravel()))
    return R
bad=0
for D in sys.argv[1:]:
    D=D.rstrip('/');out=[]
    K=json.load(open(D+'/车.json'));hd=K.get('车头') or [''];hd=[h for h in hd if h]
    for l in '近中远':
        R=load(f'{D}/车_{l}.glb');t=sum(len(x[4])//3 for x in R);nn=sum(int((np.linalg.norm(x[3],axis=1)<.5).sum()) for x in R);dz=[]
        for h in hd:H=load(f'{D}/车头_{h}_{l}.glb');dz.append(sum(len(x[4])//3 for x in H));nn+=sum(int((np.linalg.norm(x[3],axis=1)<.5).sum()) for x in H)
        T=t+max(dz or [0]);lo=min((x[2][:,1]+x[1][1]).min() for x in R if x[0].startswith('轮_')) if any(x[0].startswith('轮_') for x in R) else min((x[2][:,1]+x[1][1]).min() for x in R)
        e=[q for q,c in((f'太重',T>LIM[l]),('没着地' if lo>0 else '陷进地里',abs(lo)>.006),('缺法线',nn>0)) if c];bad+=len(e);out.append(f'{l} {T}面 底{lo*1000:+.0f}毫米 缺法线{nn}'+(' 不合格:'+'、'.join(e) if e else ''))
    print(os.path.basename(D),'|',' | '.join(out))
print('不合格',bad)
