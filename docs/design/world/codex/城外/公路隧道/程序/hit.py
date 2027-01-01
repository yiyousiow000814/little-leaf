# ================= 查：设备之间、设备和长杆、绿横条、石圈有没有互相穿过。用每个三角形的边去碰别人的面
import embreex.rtcore_scene as _rs
from embreex.mesh_construction import TriangleMesh as _TM
OKP={frozenset(p) for p in(('灯线','长杆'),('灯','灯线'),('石圈','长杆'),('石圈','绿横条'))}          # 本来就连着的：灯线从长杆出来；长杆和横条从石圈前面过去
_T={k:np.concatenate([t.reshape(-1,3,3) for t in v]) for k,v in mk.PARTS.items() if k};HIT=[];_S={}
for k,t in _T.items():_S[k]=_rs.EmbreeScene();_TM(_S[k],t.astype(np.float32))
for a,t in _T.items():
    o=t.reshape(-1,3);d=t[:,[1,2,0]].reshape(-1,3)-o;L=np.linalg.norm(d,axis=1);g=L>1e-4;o,d,L=o[g],d[g]/L[g][:,None],L[g]
    for b in _T:
        if a==b or frozenset((a,b)) in OKP:continue
        h=_S[b].run(o.astype(np.float32),d.astype(np.float32),L.astype(np.float32),query='OCCLUDED')>=0
        if h.any():
            p=o[h];s_h,x_h,rz_h=sx(p[:,0]+OX,p[:,2]+OZ);z_=p[:,1]-rz_h
            for c_ in sorted({(round(float(v)),x>0) for v,x in zip(s_h,x_h)})[:6]:HIT.append((a,b,c_[0],'右' if c_[1] else '左'))
print('互相穿过',len(HIT),HIT[:30])

if os.environ.get('HITONLY'):sys.exit()
