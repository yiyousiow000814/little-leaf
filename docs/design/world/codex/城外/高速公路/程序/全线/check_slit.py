"""python3 check_slit.py 名字 …：照片地面 + 高速的段 + 旧路合起来，从上面看还有没有露白的缝"""
import sys,json,struct
from core import *
sys.path.insert(0,'工作目录/高速/pack')
def tris(f,o,mats=None):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];R=[]
    for p in J['meshes'][0]['primitives']:
        def g(i,d,k):a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];return np.frombuffer(B,d,a['count']*k,v.get('byteOffset',0))
        if mats and J['materials'][p['material']]['name'] not in mats:continue
        P=g(p['attributes']['POSITION'],np.float32,3).reshape(-1,3)+o;ia=J['accessors'][p['indices']];F=g(p['indices'],{5125:np.uint32,5123:np.uint16}[ia['componentType']],1).reshape(-1,3);R.append(P[F])
    return np.concatenate(R).astype(float)
IX=json.load(open(HERE+'全线/索引.json'));E_='工作目录/高速/gd/环境/线/'
for a in sys.argv[1:]:
    o=json.load(open(E_+a+'.json'))['原点'];T=[tris(E_+a+'.glb',np.array(o))];bx=sh.box(o[0]-400,o[2]-400,o[0]+400,o[2]+400)
    for k,t in enumerate(IX['段']):
        if t and math.hypot(t['原点'][0]-o[0],t['原点'][2]-o[2])<800:T.append(tris(HERE+f'全线/段_{k:03d}.glb',np.array(t['原点'])))
    T=np.concatenate(T)[:,:,[0,2]];c=T.mean(1);T=T[(np.abs(c-[o[0],o[2]])<460).all(1)];A=T[:,1]-T[:,0];B=T[:,2]-T[:,0];ar=np.abs(A[:,0]*B[:,1]-A[:,1]*B[:,0]);G=sh.polygons(np.concatenate([T[ar>1e-5],T[ar>1e-5][:,:1]],1))
    d=bx.difference(sh.union_all(G,grid_size=.002).buffer(.02).buffer(-.02));g=[p for p in sh.get_parts(d) if p.area>.05 and p.buffer(-.03).area>.01];g.sort(key=lambda p:-p.area)
    print(a,'露白',len(g),'处，共',round(sum(p.area for p in g),1),'平方米')
    for p in g[:12]:s,u=su(np.array([p.centroid.x]),np.array([p.centroid.y]));print('  s',round(float(s[0]),1),'u',round(float(u[0]),1),'面积',round(p.area,2),'长',round(p.length/2,1))
