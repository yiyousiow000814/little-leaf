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
# 陷进墙和拱顶：牌面、灯罩、反光片一点都不能碰到墙；别的零件只有安装脚可以进墙
SINK=[];FOOT=dict(灯=.14,风机=.10,电缆架=.06,车道灯=.06,长杆=.02,灯线=.03,石圈=.04,绿横条=.01)
for k_,v_ in mk.PARTS.items():
    if k_ in('','凹洞','栏杆','检修门'):continue
    for t_,m_ in zip(v_,mk.PMAT[k_]):
        p=t_.reshape(-1,3);s_h,x_h,rz_h=sx(p[:,0]+OX,p[:,2]+OZ);h_=p[:,1]-rz_h;ax_=np.abs(x_h)
        if s_h.min()<TH or s_h.max()>LEN-TH:continue
        dp_=np.where(h_<SPR,ax_-W,(np.hypot(ax_/W,np.maximum(h_-SPR,0)/RISE)-1)*RISE);i_=int(dp_.argmax());lim=-.002 if m_ in('牌','灯罩','反光') else FOOT.get(k_,.03)
        if dp_[i_]>lim:SINK.append((k_,m_,round(float(s_h[i_]),1),'右' if x_h[i_]>0 else '左',round(float(h_[i_]),2),round(float(dp_[i_]),3)))
_n={}
for q in SINK:_n.setdefault(q[:2],[]).append(q[2:])
print('陷进墙',len(SINK),{k:(len(v),max(v,key=lambda a:a[3])) for k,v in _n.items()})
# 看过去叠不叠：开车（两边车道，5 到 25 米外）和走路（同一边和对面走道，3 到 8 米外）看电话牌，后面有没有灯线
OVL=[]
if '电话牌' in _T:
    w_=np.unique(np.round(_T['灯线'].reshape(-1,3),2),axis=0)
    for c,e in NS:
        for who,xe,he,ds in(('开车同边',e*1.8*(RH/6),1.4,(5,8,12,18,25)),('开车对面',-e*1.8*(RH/6),1.4,(5,8,12,18,25)),('走路同边',e*(RH+W)/2,1.68,(3,5,7)),('走路对面',-e*(RH+W)/2,1.68,(3,5,8,12))):
            for d_ in ds:
                for q in(-1,1):
                    s0_=c+q*d_
                    if not 0<s0_<LEN:continue
                    E_=at_(s0_,xe,he);v=w_-E_;L=np.linalg.norm(v,axis=1);g=L<d_+3.5;h=_S['电话牌'].run(np.tile(E_,(g.sum(),1)).astype(np.float32),(v[g]/L[g][:,None]).astype(np.float32),L[g].astype(np.float32),query='OCCLUDED')>=0
                    if h.any():OVL.append((round(c),who,q*d_))
print('灯线叠在电话牌后面',len(OVL),OVL[:12])
print('互相穿过',len(HIT),HIT[:30])

if os.environ.get('HITONLY'):sys.exit()
