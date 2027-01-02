"""查：设备互相穿过、陷进墙、挡路、漏光、盖土进洞、地面有没有洞。读 out 里的 glb 和 零件.pkl。只印不合格的"""
from base import *
import struct,pickle,embreex.rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh as TM
def glb(f):
    b=open(OUT+f+'.glb','rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];R={}
    def A(i):q=j['accessors'][i];v=j['bufferViews'][q['bufferView']];t={5126:np.float32,5125:np.uint32,5123:np.uint16}[q['componentType']];c={'VEC3':3,'SCALAR':1}[q['type']];return np.frombuffer(B,t,q['count']*c,v.get('byteOffset',0)).reshape(-1,c)
    for nd in j['nodes']:
        for p in j['meshes'][nd['mesh']]['primitives']:R.setdefault((nd['name'],j['materials'][p['material']]['name']),[]).append((A(p['attributes']['POSITION'])+np.array(nd.get('translation',(0,0,0))))[A(p['indices']).ravel()].reshape(-1,3,3))
    return {k:np.concatenate(v) for k,v in R.items()}
def scene(T):s=rs.EmbreeScene();TM(s,T.astype(np.float32));return s
bad=0
def say(*a):
    global bad;bad+=1;print('不合格',*a)
PT=pickle.load(open(OUT+'零件.pkl','rb'))          # {(洞,名字):[(材质,三角形)]}
def loc(p,k):s,x,rz=sx(p[:,0]+OX,p[:,2]+OZ);return s,x-k*TCU,p[:,1]-rz
OKP={frozenset(p) for p in(('石圈','绿横条'),('逃生门','绿横条'),('石圈','护墙'),('风机线','风机'),('风机线','电缆架'))}
for k,n in((-1,'左'),(1,'右')):
    TT_={a:np.concatenate([t for _,t in v]) for (m,a),v in PT.items() if m==n and a};SS={a:scene(t) for a,t in TT_.items()}
    for a,t in TT_.items():
        o=t.reshape(-1,3);d=t[:,[1,2,0]].reshape(-1,3)-o;L=np.linalg.norm(d,axis=1);g=L>1e-4;o,d,L=o[g],d[g]/L[g][:,None],L[g]
        for b in TT_:
            if a==b or frozenset((a,b)) in OKP:continue
            h=SS[b].run(o.astype(np.float32),d.astype(np.float32),L.astype(np.float32),query='OCCLUDED')>=0
            if h.any():s,x,hh=loc(o[h],k);say(n+'洞',a,'穿过',b,'沿线',sorted({round(float(v)) for v in s})[:5],'高',round(float(hh[0]),2))
    FOOT=dict(灯=.05,风机=.10,风机线=.02,电缆架=.06,车道灯=.06,石圈=.05,绿横条=.01,喇叭=.06,摄像头=.06,电话牌=.03,大牌=.06,逃生牌=.01)
    for a,v in PT.items():
        if a[0]!=n or a[1] in('','凹洞','护墙','逃生门','井盖'):continue
        for m,t in v:
            s,x,h=loc(t.reshape(-1,3),k);ax=np.abs(x);dp=np.where(h<SPR,ax-W,(np.hypot(ax/W,np.maximum(h-SPR,0)/RISE)-1)*RISE);i=int(dp.argmax());lim=-.002 if m in('牌','灯罩','反光') else FOOT.get(a[1],.03)
            if dp[i]>lim:say(n+'洞',a[1],m,'陷进墙',round(float(dp[i]),3),'沿线',round(float(s[i]),1),'高',round(float(h[i]),2));break
    # 挡路：车道和路肩 4.8 米以下、走道 2.1 米以下
    for f in('灯和牌子','栏杆','洞身'):
        for (ob,m),t in glb(f).items():
            if not ob.split('_')[0].endswith(n):continue
            p=t.reshape(-1,3);s,x,h=loc(p,k);u=k*x+TCU;i=(s>-1)&(s<LEN+1);a=i&(u>RI+.02)&(u<RO-.02)&(h>.06)&(h<4.8);b=i&(u>RO+PAR+.06)&(u<U1-.10)&(h>HK+.05)&(h<2.1+HK)
            if ob.startswith('逃生门') or ob.startswith('门扇'):b[:]=False
            if a.any():say(ob,m,'挡车道',int(a.sum()),'沿线',round(float(s[a][0]),1),'离中线',round(float(u[a][0]),2),'高',round(float(h[a][0]),2))
            if b.any() and not(ob.startswith('凹洞') and (u[b]>U1-.16).all()):say(ob,m,'挡走道',int(b.sum()),'沿线',round(float(s[b][0]),1),'离中线',round(float(u[b][0]),2),'高',round(float(h[b][0]),2))
# 漏光：人在洞里每 3 米往四面看，洞外看喇叭口边上；视线一定要碰到东西
A={};[A.update(glb(f)) for f in('洞身','洞口','灯和牌子')];S=scene(np.concatenate([t for (o,m),t in A.items() if m!='叶']));g=np.random.default_rng(3);D0=g.normal(size=(1500,3));D0/=np.linalg.norm(D0,axis=1)[:,None]
for T.k,T.n in((-1,'左'),(1,'右')):
    hole={}
    for s in np.arange(3,LEN-2,3.):
        E=at_(s,0,2.4);d=S.run(np.tile(E,(1500,1)).astype(np.float32),D0.astype(np.float32),query='DISTANCE')
        for i in np.where(d>1e5)[0]:
            R=E+D0[i]*np.arange(.5,140,.25)[:,None];a,b,h=loc(R,T.k);o=(np.abs(b)>W+.1)|(h<-.3)|((np.hypot(b/W,np.maximum(h-SPR,0)/RISE)-1)*RISE>.12)
            if o.any() and .1<a[o.argmax()]<LEN-.1:hole[round(float(a[o.argmax()]))]=hole.get(round(float(a[o.argmax()])),0)+1
    if hole:say(T.n+'洞漏光',sum(hole.values()),'条，沿线',sorted(hole.items())[:8])
B=glb('盖土');S2=scene(np.concatenate([S_ for S_ in B.values()]+[t for (o,m),t in A.items() if m!='叶']))
for p in PO:          # 从上往下看：洞口四周的地面和墙不能有洞
    X_,Y_=np.meshgrid(np.arange(-28,28.1,.11),np.arange(-12,EXT-.6,.11));q=p.c+p.r*X_.ravel()[:,None]+p.o*Y_.ravel()[:,None];O=np.c_[q[:,0]-OX,np.full(len(q),p.z+60),q[:,1]-OZ];d=S2.run(O.astype(np.float32),np.tile([0,-1.,0],(len(O),1)).astype(np.float32),query='DISTANCE');k=d>1e5
    if k.any():i=np.where(k)[0];say(p.nm,'地面有洞',int(k.sum()),[(round(float(X_.ravel()[a]),1),round(float(Y_.ravel()[a]),1)) for a in i[:: max(1,len(i)//6)]])
    # 开车、走路、从坡上看出去，只许看到天
    for E_ in((0,20,1.7),(-8,25,1.7),(8,25,1.7),(15,14,3.),(-15,14,3.),(0,30,12.),(20,20,14.),(-20,20,14.)):
        q=p.xy(E_[0],E_[1]);E=np.array([q[0]-OX,p.z+E_[2],q[1]-OZ]);tx=np.r_[np.linspace(-WX-1,WX+1,420)];tz=np.linspace(-.3,7.4,60);a,b=np.meshgrid(tx,tz);w=p.c+p.r*a.ravel()[:,None]+p.o*.05;R=np.c_[w[:,0]-OX,p.z+b.ravel(),w[:,1]-OZ]-E;L=np.linalg.norm(R,axis=1);d=S2.run(np.tile(E,(len(R),1)).astype(np.float32),(R/L[:,None]).astype(np.float32),query='DISTANCE');k=(d>L+300)&(b.ravel()<COPF(a.ravel())-.1);ins=np.zeros(len(R),bool)
        for c in(-TCU,TCU):ins|=(np.abs(a.ravel()-c)<W)&(b.ravel()<SPR+RISE*np.sqrt(np.maximum(1-((a.ravel()-c)/W)**2,0)))
        k&=~ins
        if FILL:k=k&~((np.abs(a.ravel())>WX-.15)&(b.ravel()>float(COPF(WX))-.45))          # 低的那一边，墙头外面本来就看得到天
        if k.any():i=np.where(k)[0];say(p.nm,'墙边漏光，站在',E_,int(k.sum()),[(round(float(a.ravel()[v]),1),round(float(b.ravel()[v]),1)) for v in i[::max(1,len(i)//4)]])
V=np.concatenate(list(B.values())).reshape(-1,3);s,d,h=sx(V[:,0]+OX,V[:,2]+OZ);h=V[:,1]-h
for k in(-1,1):
    x=d-k*TCU;i=(s>1.2)&(s<LEN-1.2)&(np.abs(x)<W+.5)&(h<CR+.4)&(h>-.5)
    if i.any():say('盖土离洞顶太近',k,int(i.sum()),round(float(h[i].min()),2))
# 脚下：洞里整个路面、走道，洞口外的路和走道，碰撞不能有洞
TC_=scene(np.fromfile(OUT+'碰撞.bin',np.float32).reshape(-1,3,3))
for s0,s1,u0,u1 in((-TH+.12,LEN+TH-.12,RI-.8,U1-.05),(-EXT+1,-TH-.1,1.6,13.5),(LEN+TH+.1,LEN+EXT-1,1.6,13.5)):
    for k in(-1,1):
        s,u=np.meshgrid(np.arange(s0,s1,.217),np.arange(u0,u1,.053));s,u=s.ravel(),k*u.ravel();O=Y3(s,u,np.full(len(s),1.9));d=TC_.run(O.astype(np.float32),np.tile([0,-1.,0],(len(O),1)).astype(np.float32),query='DISTANCE');b=d>2.6
        if b.any():say('脚下有洞',int(b.sum()),'沿线',sorted({round(float(v)) for v in s[b]})[:6],'离中线',sorted({round(float(v),1) for v in u[b]})[:6])
# 路面、护栏脚、沟里和沟边有草就不合格（中间绿篱除外）
for f,w in(('草.bin',None),('植物.bin',None),('环境草.bin',None),('环境植物.bin','植')):
    if not os.path.exists(OUT+f):continue
    q=np.fromfile(OUT+f,np.float32);n=9 if '草' in f else 7;q=q.reshape(-1,n);p=q[:,:3] if '草' in f else q[:,1:4];s,d,rz=sx(p[:,0]+OX,p[:,2]+OZ);a=np.abs(d);k=(a<WLB+.02)&((s<-TH)|(s>LEN+TH))&(p[:,1]-rz<4)
    if '植' in f:k&=a>1.6
    if k.any():say(f,'有',int(k.sum()),'丛草长在路面或排水沟边，第一处沿线',round(float(s[k][0])+SA,1),'离中线',round(float(d[k][0]),2))
print(KEY,'检查完，不合格',bad)
