"""只给测试场景用：洞口外面的挖坡、路、护栏、绿篱、树、远山。不交给游戏"""
from base import *
import csv,glob
exec(open("street.py").read())
exec(open('side.py').read());PK=json.load(open(OUT+'植物种类.json'));DES={'灌木0':'旱0','灌木1':'旱1','灌木2':'旱1','灌木3':'旱2','花0':'旱花0','花1':'旱花1','花2':'旱花0','花3':'旱花1','石头0':'红石0','石头1':'红石1','石头2':'红石2'};PK=type('PKL',(list,),dict(index=lambda s,k:list.index(s,DES.get(k,k) if SAND else k)))(PK);PLANT=[];gp_=np.random.default_rng(91);exec(open('border.py').read());exec(open('std.py').read())
T.n='外';rg=np.random.default_rng(8);PAD=150.;PW_=SPW-22          # 东边、西边做多远
c0,_,_=at(np.array([-PAD,LEN+PW_]));x0,x1=sorted(c0[:,0]);cy=at(np.arange(-PAD,LEN+PW_,10.))[0][:,1];BX=B2(x0-10,cy.min()-120,x1+10,cy.max()+120)
if abs(c0[1,0]-c0[0,0])<abs(c0[1,1]-c0[0,1]):y0,y1=sorted(c0[:,1]);cx=at(np.arange(-PAD,LEN+PW_,10.))[0][:,0];BX=B2(cx.min()-120,y0-10,cx.max()+120,y1+10)
PU=sh.union_all(PATCH);PV=[];idx={};sg=[]
def vid(c):
    k=(round(c[0],3),round(c[1],3))
    if k not in idx:idx[k]=len(PV);PV.append(k)
    return idx[k]
FU=sh.union_all(FPATCH) if FPATCH else sh.Point(0,0).buffer(.01);lines=[P.exterior for P in PATCH+FPATCH]+[sh.segmentize(BX.exterior,10)]
for s in(np.arange(-PAD,-EXT+.1,3.),np.arange(LEN+EXT,(BR0 or LEN+PW_)+.1,3.)):
    c,n,_=at(s)
    for a in BRK:
        for e in(-1,1):lines.append(LS(c[:,:2]+n*e*a).intersection(BX.difference(PU.buffer(.3))))
for g in sh.get_parts(sh.union_all(lines,grid_size=.004)):
    if g.geom_type!='LineString':continue
    z=sh.get_coordinates(g)
    for a,b in zip(z[:-1],z[1:]):
        i,j=vid(a),vid(b)
        if i!=j:sg.append((i,j))
r=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),'pq20a18YY');V=r['vertices']+[OX,OZ];F=r['triangles'];c=V[F].mean(1);s_,d_c,_=sx(c[:,0],c[:,1]);a_c=np.abs(d_c);oo=((s_<0)|(s_>LEN))&(s_<(BR0 or 9e9)+.5);F=F[sh.contains_xy(BX.difference(PU).difference(FU),c[:,0],c[:,1])&~(oo&(a_c<APR))]
VV=np.c_[V[:,0]-OX,ground(V[:,0],V[:,1]),V[:,1]-OZ];put('老地面',GM,VV,F,V/2.4,GC(V[:,0],V[:,1],VV[:,1]),up,smooth=True)
# 远处的山：24 米一格
b=BX.bounds;gx,gy=np.arange(b[0]-1500,b[2]+1500,24.),np.arange(b[1]-1500,b[3]+1500,24.);gx=gx[(gx>30)&(gx<27900)];gy=gy[(gy>30)&(gy<17500)];X_,Y_=np.meshgrid(gx,gy);Zf=hm(X_,Y_);Zf=Zf-3.*np.clip(1-sh.distance(BX,sh.points(X_,Y_))/60,0,1);m=len(gx);i,j=np.meshgrid(np.arange(len(gy)-1),np.arange(m-1),indexing='ij');a=(i*m+j).ravel();FF=np.r_[np.c_[a,a+1,a+m+1],np.c_[a,a+m+1,a+m]];P=np.c_[X_.ravel(),Y_.ravel()];ct=P[FF].mean(1);FF=FF[~sh.contains_xy(BX.buffer(-30),ct[:,0],ct[:,1])];put('远山',GM,np.c_[P[:,0]-OX,Zf.ravel(),P[:,1]-OZ],FF,P/2.4,hexs('#cf9f6c' if SAND else '#7fa65a'),up,smooth=True)
print('地',len(F),'远山',len(FF))
# 路：照标准路段
exec(open('stdrun.py').read())
# 树
exec(open('tree.py').read())
TS=[]
for f in glob.glob(DATA+'/野树_*.csv'):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        x,y=float(r['x']),float(r['y'])
        if abs(x-OX)<1500 and abs(y-OZ)<1500:TS.append((x,y,float(r.get('树冠半径') or r.get('树冠') or 4)))
TS=np.array(TS,float).reshape(-1,3);h0=hm(TS[:,0],TS[:,1]);inb=sh.contains_xy(BX,TS[:,0],TS[:,1]);g=np.where(inb,ground(TS[:,0],TS[:,1]),h0);s,d,_=sx(TS[:,0],TS[:,1]);a=np.abs(d);keep=(np.abs(g-h0)<.3)&~((a<17)&((s<0)|(s>LEN))&(s>-200)&(s<LEN+PW_));o=[]
for p in PO:u,t=p.loc(TS[:,0],TS[:,1]);keep&=~((t>-8)&(t<3)&(np.abs(u)<WX+2))
for (x,y,r),h,k in zip(TS,g,keep):
    if k:dm=min(np.hypot(x-p.c[0],y-p.c[1]) for p in PO);o.append((int(rg.integers(3)),0 if dm<60 else 1 if dm<150 else 2,x-OX,h,y-OZ,rg.uniform(0,6.28),np.clip(r/4.6,.6,1.4)*rg.uniform(.9,1.1)))
o=np.array(o,np.float32).reshape(-1,7);o.tofile(OUT+'树.bin');print('树',len(o),'近处',int((o[:,1]==0).sum()));ob={}
for (n,mat),v in mk.OB.items():P,N,U,Cc=[np.concatenate([a[i] for a in v]) for i in range(4)];ob.setdefault(n,{})[mat]=(P,N,U,np.c_[np.zeros(len(P)),np.ones(len(P))],np.c_[Cc,np.ones(len(P))])

import embreex.rtcore_scene as rts
from embreex.mesh_construction import TriangleMesh
_sc=rts.EmbreeScene();TriangleMesh(_sc,np.concatenate([np.concatenate([a[0] for a in v]).reshape(-1,3,3) for (n,m),v in mk.OB.items() if n in('路段','桥','老地面')]).astype(np.float32));_g=np.arange(24);_z=np.sqrt(1-(_g+.5)/24);_r=np.sqrt(1-_z*_z);HEM=np.c_[_r*np.cos(_g*2.39996),_r*np.sin(_g*2.39996),_z]
def aoc(P,N):
    _,ix,inv=np.unique(np.round(np.c_[P,N],3),axis=0,return_index=True,return_inverse=True);p,n=P[ix],N[ix];b1=np.cross(n,np.where(np.abs(n[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]));b1/=np.maximum(np.linalg.norm(b1,axis=1),1e-9)[:,None];b2=np.cross(n,b1);a=0
    for v in HEM:a=a+np.clip(_sc.run((p+n*.015).astype(np.float32),(b1*v[0]+b2*v[1]+n*v[2]).astype(np.float32),np.full(len(p),2.5,np.float32),query='DISTANCE')/2.5,0,1)
    return ((a/24)**.9)[inv.ravel()]
for n in ob:
    if n.startswith(('路段','桥','老地面')):
        for mat,(P,N,U,U2,Cc) in ob[n].items():U2[:,1]=1+np.clip(lampE(P,N),0,4)/8;Cc[:,3]=aoc(P,N) if mat not in('反光','路牌') and n!='老地面' else 1
save(OUT+'环境.glb',ob,None)
