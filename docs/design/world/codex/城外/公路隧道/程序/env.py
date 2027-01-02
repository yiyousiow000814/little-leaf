"""只给测试场景用：四周的山、外面的路、树。不交给游戏"""
from lay import *
from mk import *
import mk,triangle as TR,pickle,shapely as sh
from shapely.geometry import LineString as LS,Point
up=np.array([0,1.,0]);rg=np.random.default_rng(8)
_b=PATCH.bounds;BX=B2(_b[0]-95,_b[1]-95,_b[2]+95,_b[3]+95)
a=np.arange(0,d_[-1],3.);RP=np.c_[cs(a),cz(a)];k=(RP[:,0]>_b[0]-130)&(RP[:,0]<_b[2]+130)&(RP[:,1]>_b[1]-130)&(RP[:,1]<_b[3]+130);RP=RP[k]
sg=[];PV=[];idx={}
def vid(q):
    k=(round(q[0],3),round(q[1],3))
    if k not in idx:idx[k]=len(PV);PV.append(k)
    return idx[k]
RL=LS(RP[:,:2]);ln=sh.union_all([sh.segmentize(PATCH.exterior,1.5),sh.segmentize(BX.exterior,12)]+[sh.segmentize(RL.buffer(r).boundary.intersection(BX.difference(PATCH.buffer(.5))),5) for r in(RH+.5,RH+3.5)],grid_size=.004)
for g in sh.get_parts(ln):
    if g.geom_type!='LineString':continue
    q=sh.get_coordinates(g)
    for x,y in zip(q[:-1],q[1:]):
        i,j=vid(x),vid(y)
        if i!=j:sg.append((i,j))
T_=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),'pq20a16');V=T_['vertices']+[OX,OZ];F=T_['triangles'];c=V[F].mean(1);F=F[sh.contains_xy(BX.difference(PATCH),c[:,0],c[:,1])]
from scipy.spatial import cKDTree
kt=cKDTree(RP[:,:2]);dd,i=kt.query(V);z=hm(V[:,0],V[:,1]);s_,_,z_=sx(V[:,0],V[:,1]);rz=np.where((s_>-78)&(s_<S_[-1]-1),z_,RP[i,2])-.14;z=np.where(dd<RH+3.6,rz,np.clip(z,rz-np.maximum(dd-RH-3.5,0)/1.4,rz+np.maximum(dd-RH-3.5,0)*.9) if 1 else z);_dp=((s_<0)&PO[0].deep)|((s_>LEN)&PO[1].deep);z=np.where(_dp,hm(V[:,0],V[:,1]),z);onp=(sh.distance(PATCH.exterior,sh.points(V))<.05)&(dd>RH+7.9);z[onp]=hm(V[onp,0],V[onp,1])
def up_f(V,F):n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=F.copy();f=n[:,1]<0;F[f]=F[f][:,::-1];return F
_v=np.fromfile(OUT+'盖土点.bin',np.float32).reshape(-1,3);_d,_j=cKDTree(_v[:,[0,2]]).query(V-[OX,OZ]);_on=sh.distance(PATCH.exterior,sh.points(V[:,0],V[:,1]))<.02;z=np.where(_on&(_d<.01),_v[_j,1],z)
VV=np.c_[V[:,0]-OX,z,V[:,1]-OZ];add('老地面',GMAT,VV,up_f(VV,F),V/2.4,gcol(V[:,0],V[:,1]),smooth=True)
# 外面的路
for s in(np.r_[np.arange(-79,-1.,1.),-TH-.01],np.r_[LEN+TH+.01,np.arange(LEN+1.5,S_[-1]-1,1.)]):
    for a,b,mat,h,col in((-RH,RH,'柏油',0,'#8b898a'),(-RH-.5,-RH,'土',-.02,'#b5aa92'),(RH,RH+.5,'土',-.02,'#b5aa92'))+(() if NAR else ((-3.675,-3.525,'标线',.012,'#f3eee0'),(3.525,3.675,'标线',.012,'#f3eee0'),(-.075,.075,'标线',.012,'#f3eee0'))):
        if len(s)<2:continue
        m=5 if mat=='柏油' else 2;xs=np.linspace(a,b,m);c,n,_=at(s);P=np.array([(c[i,0]+n[i,0]*x-OX,c[i,2]+h,c[i,1]+n[i,1]*x-OZ) for i in range(len(s)) for x in xs]);U=np.array([(x,q) for q in s for x in xs])[:,::-1];FF=np.array([(i*m+j,i*m+j+1,i*m+j+m) for i in range(len(s)-1) for j in range(m-1)]+[(i*m+j+1,i*m+j+m+1,i*m+j+m) for i in range(len(s)-1) for j in range(m-1)])
        if b-a<.2 and a>-1 and b<1:FF=FF[[((i//1)%(len(s)-1))%9<5 for i in range(len(FF))]]
        add('老路',mat,P,up_f(P,FF),U,hexs(col),smooth=True)
# 树：两种，各三档
def tree(ob,seed,h,rad,cols,core,q):
    g=np.random.default_rng(seed);bark=hexs('#6f5847');tr=[np.array([0,-.5,0]),np.array([.05,1.3,.02]),np.array([.2,2.6,-.05]),np.array([.1,3.7,.1])];tube(ob,'木',tr,[.38,.27,.22,.17],bark,10 if q>.5 else 6,False);cl=[]
    for k in range(10):
        a=k*2.4+g.uniform(-.3,.3);r=rad*(.25+.75*((k+.5)/10)**.5)*g.uniform(.85,1.);y=h*.50+(1-(r/rad)**2)*h*.34+g.uniform(-.3,.4);e=np.array([math.cos(a)*r*.82,y,math.sin(a)*r*.82]);s=tr[2+k%2];m=(s+e)/2+up*-.25;cl.append((e,g.uniform(1.45,2.0)))
        if q>.2:tube(ob,'木',[s,(s+m)/2+up*.1,m,(m+e)/2,e],[.12,.10,.08,.05,.03],bark,6,False)
    cl.append((np.array([0,h*.88,0]),1.9));V=[];F=[];C=[];N_=[]
    for e,r in cl:
        for _ in range(int(150*r*r*q)):
            v=g.normal(size=3);v/=np.linalg.norm(v);p=e+v*np.array([r*1.1,r*.66,r*1.1])*(g.uniform(.6,1.)**.5)*(1+.14*math.sin(v[0]*7+e[0])*math.cos(v[2]*6));n_=v*np.array([.8,1.2,.8])+(p-np.array([0,h*.55,0]))/rad*.7;n_/=np.linalg.norm(n_);j=n_+g.normal(0,.45,3);j/=np.linalg.norm(j);a=np.cross(j,[.2,1,.1]);a/=np.linalg.norm(a);b=np.cross(j,a);t=g.uniform(0,6.28);a,b=a*math.cos(t)+b*math.sin(t),-a*math.sin(t)+b*math.cos(t);s=g.uniform(.24,.38)*q**-.42;o=len(V)
            V+=[p+(a*x+b*y)*s for x,y in((0,-.55),(.42,-.1),(.3,.3),(0,.62),(-.3,.3),(-.42,-.1))];F+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+5)];f_=(p[1]-h*.5)/(h*.5);c=hexs(cols[min(4,max(0,int(g.normal(1.4+2.*f_,.7))))])*g.uniform(.96,1.04);C+=[c]*6;N_+=[n_]*6
        from scipy.spatial import ConvexHull
        P=g.normal(size=(20,3));P/=np.linalg.norm(P,axis=1)[:,None];hl=ConvexHull(P);Fh=hl.simplices.copy();f=np.cross(P[Fh[:,1]]-P[Fh[:,0]],P[Fh[:,2]]-P[Fh[:,0]]);s=(f*hl.equations[:,:3]).sum(1)<0;Fh[s]=Fh[s][:,::-1];add(ob,'叶',e+P*np.array([r*.88,r*.46,r*.88]),Fh,None,hexs(core),smooth=True)
    add(ob,'叶',V,F,None,np.clip(np.array(C),0,1),N=np.array(N_))
G1=['#4f7a45','#5f8d4c','#6f9d55','#82ad5f','#95bb6b'];G2=['#416b4a','#4e7b50','#5c8a57','#6d9a60','#7fa86b']
for l,q in enumerate((1.,.16,.045)):
    tree(f'树0_{l}',1,8.6,4.4,G1,'#47693f',q);tree(f'树1_{l}',2,9.6,4.2,G2,'#3c5f42',q);tree(f'树2_{l}',3,7.8,4.5,G1,'#4b6d40',q)
T=[]
for r in json.load(open('/home/user/m/trees.json')):
    x,y=float(r['x']),float(r['y']);s,x_,z_=sx(x,y);s,x_=s[0],abs(x_[0])
    if not BX.contains(Point(x,y)) or kt.query((x,y))[0]<11 and not(0<s<LEN) or -14<s<5 and x_<19 or LEN-5<s<LEN+14 and x_<19:continue
    inp=PATCH.contains(Point(x,y));T.append((x,y,inp,np.clip(float(r['树冠半径'])/4.6,.65,1.45),int(rg.integers(3))))
pickle.dump((T,),open(OUT+'t.pkl','wb'))
v=np.fromfile(OUT+'盖土点.bin',np.float32).reshape(-1,3);top=cKDTree(v[:,[0,2]])
o=[]
for x,y,inp,k,t in T:
    if inp:_,i=top.query((x-OX,y-OZ),3);h=v[i,1].max() if 0 else float(np.median(v[i,1]))
    else:h=float(hm(np.array([x]),np.array([y]))[0])
    dm=min(np.hypot(x-p.c[0],y-p.c[1]) for p in PO);o.append((t,0 if dm<42 else 1 if dm<110 else 2,x-OX,h,y-OZ,rg.uniform(0,6.28),k*rg.uniform(.9,1.1)))
np.array(o,np.float32).tofile(OUT+'树.bin');ob={};print('树',len(o))
for (n,mat),v in OB.items():P,N,U,C=[np.concatenate([a[i] for a in v]) for i in range(4)];ob.setdefault(n,{})[mat]=(P,N,U,np.c_[np.zeros(len(P)),np.ones(len(P))],np.c_[C,np.ones(len(P))])
save(OUT+'环境.glb',ob,None)
