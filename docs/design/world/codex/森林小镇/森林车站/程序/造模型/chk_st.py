# 整座车站找毛病：python3 chk_st.py 源模型文件夹 pack.json  ——挡住的窗、按不到的按钮、看得穿的缝
import sys,json,struct,glob,os,re,numpy as np
from embreex import rtcore_scene as rs;from embreex.mesh_construction import TriangleMesh
D,PK=sys.argv[1:3];P=json.load(open(PK));V=[];NM=[];ID=[]
def rd(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];out=[]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']];k={'VEC3':3,'SCALAR':1,'VEC2':2,'VEC4':4}[a['type']];return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    for m in J['meshes']:
        for p in m['primitives']:out.append((J['materials'][p['material']]['name'] if 'material' in p else '碰撞',acc(p['attributes']['POSITION'])[acc(p['indices']).ravel() if 'indices' in p else slice(None)].reshape(-1,3,3)))
    return out
SK=('碰撞','远看','件_','低')
for f in sorted(glob.glob(D+'/站_*.glb')):
    n=os.path.basename(f)[2:-4]
    if any(k in n for k in SK):continue
    for q,t in rd(f):
        if q in('glass_clear','leaf'):continue
        NM.append(n+'/'+q);V.append(t);ID.append(np.full(len(t),len(NM)-1))
V=np.concatenate(V);ID=np.concatenate(ID);S=rs.EmbreeScene();TriangleMesh(S,V.astype('f4'));print('面',len(V))
def cast(o,d,R=300.):
    r=S.run(np.asarray(o,'f4'),np.asarray(d,'f4'),query='INTERSECT',output=1,dists=np.full(len(o),R,'f4'));return r['tfar'],r['geomID']if 0 else r['primID']
if '窗' in sys.argv or len(sys.argv)<4:
    for w in P['窗']:
        p=np.array(w[:3]);n=np.array([w[3],0,w[4]]);W_,H_=w[5:7];u=np.array([n[2],0,-n[0]]);H_=H_ if H_>.3 else 1.6
        a,b=np.meshgrid(np.linspace(-.46,.46,7),np.linspace(.06,.94,7));q=p+u*(a.ravel()*W_)[:,None]+np.array([0,1.,0])*(b.ravel()*H_)[:,None]
        for side,s in(('外',1.),('里',-1.)):
            D0=float(os.environ.get('NEAR','1.28'));t,i=cast(q+n*s*(.32+D0),np.tile(-n*s,(49,1)),D0);k=(i>=0)&(i<len(ID))
            if k.mean()>.05:
                from collections import Counter;c=Counter(NM[ID[j]] for j in i[k]);print(f'窗{side} {np.round(p,2).tolist()} 宽{W_} 朝{w[3]:.0f},{w[4]:.0f} 挡 {k.mean():.0%}',c.most_common(3))
if '地' in sys.argv or len(sys.argv)<4:          # 人走的地方，从上往下打，缝里看得到 3 厘米以下的别的东西
    g=dict(rd(D+'/碰撞.glb')) if 0 else None;c=np.concatenate([t for _,t in rd(D+'/碰撞.glb')]);n=np.cross(c[:,1]-c[:,0],c[:,2]-c[:,0]);A=np.linalg.norm(n,axis=1);up=np.abs(n[:,1])/np.maximum(A,1e-9)>.97;c=c[up];A=A[up]/2
    R=np.random.RandomState(1);N=6000000;k=R.choice(len(c),N,p=A/A.sum());a,b=R.rand(2,N);f=a+b>1;a[f],b[f]=1-a[f],1-b[f];q=c[k,0]+(c[k,1]-c[k,0])*a[:,None]+(c[k,2]-c[k,0])*b[:,None]
    o=q+[0,.35,0];t,i=cast(o,np.tile([0,-1.,0],(N,1)),60.);bad=t>.35+float(os.environ.get('DP','.09'));u_,_i=cast(q[bad]+[0,.36,0],np.tile([0,1.,0],(bad.sum(),1)),1.3);bad[np.nonzero(bad)[0][u_<1.29]]=False          # 上面压着墙的不算
    print('地面打了',N,'漏',bad.sum());z=q[bad];tt=t[bad]-.35
    key=np.c_[np.floor(z[:,[0,2]]/2.),np.round(z[:,1]/.5)].astype(int);uq,inv,ct=np.unique(key,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel();tot=np.c_[np.floor(q[:,[0,2]]/2.),np.round(q[:,1]/.5)].astype(int)
    for j in np.argsort(-ct)[:45]:
        m=inv==j;ii=i[bad][m];from collections import Counter;print('缝',np.round(z[m].mean(0),2).tolist(),'点',ct[j],'深 %.2f'%np.median(tt[m]),'X %.2f~%.2f Z %.2f~%.2f'%(z[m][:,0].min(),z[m][:,0].max(),z[m][:,2].min(),z[m][:,2].max()),Counter(NM[ID[e]] if 0<=e<len(ID) else '空' for e in ii).most_common(2))

for w in P.get('按钮',[]):
    p=np.array(w[:3]);n=np.array(w[3:6]);R=np.random.RandomState(2);o=p+n*.9+R.uniform(-.25,.25,(200,3))*[1,1,1];d=p+n*.0-o;L=np.linalg.norm(d,axis=1);d/=L[:,None];t,i=cast(o,d);k=t<L-.06
    if k.mean()>.1:from collections import Counter;print('按钮挡住',np.round(p,2).tolist(),'%.0f%%'%(k.mean()*100),Counter(NM[ID[j]] for j in i[k]).most_common(2))
