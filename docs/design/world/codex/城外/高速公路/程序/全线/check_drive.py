"""照游戏里的碰撞开一遍：每条车道每 2 米从 4.8 米高往下看，第一下就要碰到路面；再横着看有没有东西挡。python3 check_drive.py"""
from core import *
import exit as EX,embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
O=HERE+'全线/';IX=json.load(open(O+'索引.json'));CP=json.load(open(HERE+'零件.json'))['碰撞'];nm=IX['零件'];V=[];o0=np.array([0.,0,0])
for k,t in enumerate(IX['段']):
    if not t:continue
    o=np.array(t['原点']);V.append(np.fromfile(O+f'段_{k:03d}_碰撞.bin',np.float32).reshape(-1,3).astype(float)+o);R=np.fromfile(O+f'段_{k:03d}.bin',np.float32).reshape(-1,13).astype(float)
    for n in set(R[:,0].astype(int)):
        c=CP.get(nm[n])
        if not c:continue
        c=np.array(c);q=R[R[:,0].astype(int)==n];a=q[:,4];X=np.stack([np.cos(a),q[:,5],np.sin(a)],1)*q[:,6:7];Z=np.stack([-np.sin(a),0*a,np.cos(a)],1)*q[:,8:9]
        P=q[:,None,1:4]+X[:,None]*c[None,:,:1]+Z[:,None]*c[None,:,2:];P[...,1]+=c[None,:,1]*q[:,7:8];V.append(P.reshape(-1,3)+o)
V=np.concatenate(V).reshape(-1,3,3);V=V[:len(V)];mid=V.mean((0,1));bad=0
def ray(P,D,T):
    """按 2 公里一块查，免得小数不够"""
    out=np.full(len(P),np.inf);key=np.floor(P[:,[0,2]]/2000).astype(int);vc=V.mean(1)
    for kk in np.unique(key,axis=0):
        c=(kk+.5)*2000;m=(key==kk).all(1);w=(np.abs(vc[:,[0,2]]-c)<1060).all(1)
        if not w.any():continue
        org=np.array([c[0],0,c[1]]);sc=rts.EmbreeScene();TriangleMesh(sc,(V[w]-org).astype(np.float32));out[m]=sc.run((P[m]-org).astype(np.float32),D[m].astype(np.float32),np.full(m.sum(),T,np.float32),query='DISTANCE')
    return out
def go(name,c,h,t,tag):
    global bad
    P=np.c_[c[:,0],h+4.8,c[:,1]];d=ray(P,np.tile([0,-1.,0],(len(P),1)),9.);r=~(d<9)          # 刚好射在三角边上会漏，挪一点再射
    if r.any():d[r]=ray(P[r]+[.037,0,.023],np.tile([0,-1.,0],(int(r.sum()),1)),9.)
    g=h+4.8-np.where(d<9,d,99);e=np.abs(g-h)>.08
    if e.any():bad+=1;print('路面不平或踩空',name,int(e.sum()),'处',[(int(tag[i]),round(float(g[i]-h[i]),2)) for i in np.flatnonzero(e)[:6]])
    for hh in(.35,1.2):
        q=np.diff(np.c_[c[:,0],h,c[:,1]],axis=0);l=np.linalg.norm(q,axis=1);k=l<9;d2=ray(np.c_[c[:-1,0],h[:-1]+hh,c[:-1,1]],q/np.maximum(l,1e-9)[:,None],9.);e=k&(d2<l*.98)
        if e.any():bad+=1;print('有东西挡',name,'高',hh,int(e.sum()),'处',[int(tag[i]) for i in np.flatnonzero(e)[:6]])
S=np.arange(S0+1,S1-1,2.);S=S[~np.any([(S>a-EXT-1)&(S<b+EXT+1) for a,b in TUNS],0)]
for u in(-11.9,-9.6,-8.7,-7.8,-5.4,-4.4,-3.4,3.4,4.4,5.4,7.8,8.7,9.6,11.9):go(f'车道 {u}',xy(S,u),cz(S),None,S)
for q in EX.RAMPS:
    k_=slice(min(9,len(q.L)//3),None)          # 头 25 米还在慢慢变宽，车从旁边车道并过来
    for w in(-.45,0,.45):go(f'匝道 {q.n}{q.j} {round(q.L[-1])} 米 {w}',(q.P+q.N*(q.h*w)[:,None])[k_],q.z[k_],None,q.L[k_])
print('开完一遍，不合格',bad,'面',len(V))
