"""只给测试场景用：四周的老地面、河水、枫树、远处的房子。不交给游戏"""
from lay import *
from mk import *
import mk,csv,math
from shapely.geometry import LineString as LS
jr=np.random.default_rng(8);up=np.array([0,1.,0])
BX=box(24700,6980,25350,7480);reg=BX.difference(PATCH);RX=line(raw((24930,7206),(25080,7205.8)),25100,25345);SX=S[S[:,0]<24952];SX=SX[SX[:,0]>24908];AX=A[(A[:,0]<24952)&(A[:,0]>24908)]
_all=np.vstack([RX,SX,AX]);TL=sh.union_all([LS(t[:,:2]) for t in(RX,SX,AX)])
ln=sh.union_all([sh.segmentize(TL.buffer(k).boundary.intersection(reg),3) for k in(4.3,8.5,13.,18.)]+[sh.segmentize(PATCH.boundary,.7*1.43),sh.segmentize(BX.boundary,20),sh.segmentize(river.boundary.intersection(reg),4)],grid_size=.004)
pt_={};PV=[];sg=[]
def vid(p):
    k=(round(p[0],3),round(p[1],3))
    if k not in pt_:pt_[k]=len(PV);PV.append(p)
    return pt_[k]
for g in sh.get_parts(ln):
    q=sh.get_coordinates(g)
    for a,b in zip(q[:-1],q[1:]):
        i,j=vid(a),vid(b)
        if i!=j:sg.append((i,j))
T_=TR.triangulate(dict(vertices=np.array(PV)-[OX,OZ],segments=np.array(sg)),'pq20a14');V2=T_['vertices']+[OX,OZ];F=T_['triangles'];c=V2[F].mean(1);F=F[sh.contains_xy(reg,c)];c=V2[F].mean(1);a=V2[F[:,1]]-V2[F[:,0]];b=V2[F[:,2]]-V2[F[:,0]];f=a[:,0]*b[:,1]-a[:,1]*b[:,0]>0;F[f]=F[f][:,::-1]
z=hm(V2[:,0],V2[:,1]);dd=sh.distance(river,sh.points(V2));z=np.where(dd>0.05,np.maximum(z,waterz(V2[:,1])+.35),np.minimum(z,waterz(V2[:,1])-.8))
z0=hm(V2[:,0],V2[:,1]);w=ss(sh.distance(PATCH,sh.points(V2))/3);z=z0*(1-w)+z*w
q=np.hypot(V2[:,None,0]-_all[None,:,0],V2[:,None,1]-_all[None,:,1]);i=q.argmin(1);dq=q.min(1);zc=_all[i,2]-.55+.9*np.maximum(dq-4.3,0);z=np.where(dq<24,np.minimum(z,zc),z)
# 铁路两边的老路堑：跟着铁路挖下去
TT=sh.union_all([LS(line(raw((24930,7206),(25080,7205.8)),25046,25300)[:,:2])]);
q=sh.distance(PATCH,sh.points(V2))<.08;z[q]=top(V2[q,0],V2[q,1])
col=hexs('#899e5c')*(1+.06*jr.normal(size=(len(V2),1)));add('老地面','草地',np.c_[V2[:,0]-OX,z,V2[:,1]-OZ],F,V2/2.4,col,smooth=True)
for f in J('路面.geojson'):
    g=sh.make_valid(sh.geometry.shape(f['geometry'])).intersection(BX);p=f['properties'];m=p['material']
    for q in sh.get_parts(g):
        if q.geom_type!='Polygon' or q.area<1 or not(m in('石砖','人行道石板','步道红砖')):continue
        if m=='步道红砖' and q.intersects(river):continue
        for t in sh.get_parts(sh.constrained_delaunay_triangles(sh.segmentize(q,6))):
            e=sh.get_coordinates(t)[:3];e=e if (e[1,0]-e[0,0])*(e[2,1]-e[0,1])-(e[1,1]-e[0,1])*(e[2,0]-e[0,0])<0 else e[::-1];add('老路','土',np.c_[e[:,0]-OX,hm(e[:,0],e[:,1])+.22,e[:,1]-OZ],[(0,1,2)],e/2.4,hexs('#cfc3b2' if m!='步道红砖' else '#b98d74'))
for L in(RX,SX,AX):
    sweep('老路','道砟',L[::4],[(-1.9,-.60),(-1.42,-.235),(1.42,-.235),(1.9,-.60)],hexs('#b9ad9c'),uv=(1.6,1.6))
    for t in(-.72,.72):sweep('老路','钢轨',L[::2],[(t-.036,-.17),(t-.036,0),(t+.036,0),(t+.036,-.17)],hexs('#7f8084'))
    for i in range(0,len(L)-2,1):
        if (i*.5)%.75<.5:dd=L[i+1,:2]-L[i,:2];bx('老路','枕木',W3(L[i,:2],L[i,2]-.275),D3([-dd[1],dd[0]]),up,(1.3,.105,.125),tone('#7a5a42',.05,jr),0)
# 河水
w=river.intersection(BX);v=[];
for t in sh.get_parts(sh.constrained_delaunay_triangles(sh.segmentize(w,8))):e=sh.get_coordinates(t)[:3];e=e if (e[1,0]-e[0,0])*(e[2,1]-e[0,1])-(e[1,1]-e[0,1])*(e[2,0]-e[0,0])<0 else e[::-1];v.append(e)
v=np.concatenate(v);add('河水','河水',np.c_[v[:,0]-OX,waterz(v[:,1]),v[:,1]-OZ],np.arange(len(v)).reshape(-1,3),v/2.4,hexs('#6fb0b4'))
# 人行桥
for a,b in(((24977.3,7179.3),(25021.2,7171.9)),):
    a,b=np.array(a),np.array(b);n=24
    for i in range(n):p=a+(b-a)*(i+.5)/n;z_=20.6+1.1*math.sin(math.pi*(i+.5)/n);bx('老路','石',W3(p,z_),D3(b-a),up,(np.hypot(*(b-a))/n/2+.01,.2,1.2),tone('#b98d74',.03),.02)
    for s in(-1,1):
        r_=np.array([-(b-a)[1],(b-a)[0]])/np.hypot(*(b-a))*1.15*s;tube('老路','铁',[W3(a+(b-a)*t+r_,21.9+1.1*math.sin(math.pi*t)) for t in np.linspace(0,1,20)],.04,hexs('#8c4a3c'),6);[tube('老路','铁',[W3(a+(b-a)*t+r_,20.7+1.1*math.sin(math.pi*t)),W3(a+(b-a)*t+r_,21.9+1.1*math.sin(math.pi*t))],.025,hexs('#8c4a3c'),6) for t in np.linspace(0,1,40)]
# 房子：简单的块和坡顶
RO=['#5f6670','#6b6f74','#7a5648','#575d66'];WA=['#e6dccb','#d9c7ac','#c9a98a','#b9866a','#efe7da'];nh=0
for f in J('房子.geojson'):
    g=sh.geometry.shape(f['geometry'])
    if not g.intersects(BX):continue
    for q in sh.get_parts(sh.make_valid(g)):
        if q.geom_type!='Polygon' or q.area<8:continue
        q=q.simplify(.4);z_=max(hm(*q.centroid.coords[0]),0)+0;z_=float(z_);h=3.1*f['properties'].get('floors',1)+.6;r=sh.get_coordinates(sh.minimum_rotated_rectangle(q))[:4];wc=tone(WA[int(jr.integers(5))],.03);rc_=tone(RO[int(jr.integers(4))],.04);e=fix(sh.get_coordinates(q.exterior)[:-1]);n=len(e)
        for i in range(n):a,b=e[i],e[(i+1)%n];V=[W3(a,z_-2),W3(b,z_-2),W3(b,z_+h),W3(a,z_+h)];add('房子','石',V,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],None,wc)
        A,B,C,D=r
        if np.hypot(*(B-A))<np.hypot(*(C-B)):A,B,C,D=B,C,D,A
        u=(B-A)/np.hypot(*(B-A))*.5;v_=(C-B)/np.hypot(*(C-B))*.6;rh=np.hypot(*(C-B))*.28;m1,m2=(A+D)/2-u,(B+C)/2+u;zt=z_+h-.2;V=[W3(A-u-v_,zt),W3(B+u-v_,zt),W3(m2,zt+rh+.3),W3(m1,zt+rh+.3),W3(D-u+v_,zt),W3(C+u+v_,zt)];F=[(0,1,2),(0,2,3),(4,3,2),(4,2,5),(0,3,4),(1,5,2)];add('房子','石',V,F+[t[::-1] for t in F],None,rc_);nh+=1
# 枫树三种
def maple(ob,seed,h=8.,rad=4.3,cols=('#b8352a','#c8452b','#d65a30','#a52c2a','#e0763c'),core='#7d2a26'):
    g=np.random.default_rng(seed);bark=hexs('#6b4d3c');tr=[np.array([0,-.4,0]),np.array([.05,1.1,.02]),np.array([.2,2.2,-.05]),np.array([.1,3.1,.1])];tube(ob,'木',tr,[.34,.25,.21,.17],bark,10,False);cl=[]
    for k in range(9):
        a=k*2.4+g.uniform(-.3,.3);r=rad*(.25+.75*((k+.5)/9)**.5)*g.uniform(.85,1.);y=h*.52+(1-(r/rad)**2)*h*.33+g.uniform(-.2,.3);e=np.array([math.cos(a)*r*.82,y,math.sin(a)*r*.82]);s=tr[2+k%2];m=(s+e)/2+up*-.25;tube(ob,'木',[s,(s+m)/2+up*.1,m,(m+e)/2,e],[.12,.10,.08,.05,.03],bark,7,False);cl.append((e,g.uniform(1.45,1.95)))
    cl.append((np.array([0,h*.88,0]),1.9));V=[];F=[];C=[];N_=[]
    for e,r in cl:
        for _ in range(int(150*r*r)):
            v=g.normal(size=3);v/=np.linalg.norm(v);q=e+v*np.array([r*1.1,r*.62,r*1.1])*(g.uniform(.55,1.)**.5)*(1+.12*math.sin(v[0]*7+e[0])*math.cos(v[2]*6));n_=v*np.array([.8,1.2,.8])+(q-np.array([0,h*.55,0]))/rad*.7;n_/=np.linalg.norm(n_);j=n_+g.normal(0,.45,3);j/=np.linalg.norm(j);a=np.cross(j,[.2,1,.1]);a/=np.linalg.norm(a);b=np.cross(j,a);t=g.uniform(0,6.28);a,b=a*math.cos(t)+b*math.sin(t),-a*math.sin(t)+b*math.cos(t);s=g.uniform(.24,.40);o=len(V)
            V+=[q+(a*x+b*y)*s for x,y in((0,-.5),(.55,-.1),(.2,.15),(0,.62),(-.2,.15),(-.55,-.1))];F+=[(o,o+1,o+2),(o,o+2,o+3),(o,o+3,o+4),(o,o+4,o+5)];f_=(q[1]-h*.5)/(h*.5);c=hexs(cols[min(4,max(0,int(g.normal(1.2+1.9*f_,.8))))])*g.uniform(.94,1.05);C+=[c]*6;N_+=[n_]*6
        rock(ob,'叶',e,1.,hexs(core),g,np.array([r*.85,r*.42,r*.85]))
    add(ob,'叶',V,F,None,np.clip(np.array(C),0,1),N=np.array(N_))
def rock(ob,mat,c,r,col,rg,sc):
    from scipy.spatial import ConvexHull
    P=rg.normal(size=(20,3));P/=np.linalg.norm(P,axis=1)[:,None];h=ConvexHull(P);F=h.simplices.copy();f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);s=(f*h.equations[:,:3]).sum(1)<0;F[s]=F[s][:,::-1];add(ob,mat,c+P*sc,F,None,col,smooth=True)
maple('枫树0',1);maple('枫树1',2,7.2,4.0);maple('枫树2',3,8.6,4.1,('#c8452b','#d65a30','#e0763c','#b8352a','#e8954a'));maple('枫树3',4,7.6,3.9,('#7d8f45','#9aa04a','#b9a64a','#c98a3c','#8a9a48'),'#5f6a38')
TREE=[]
for f in J('小物件.geojson'):
    p=f['properties'];x,y=f['geometry']['coordinates']
    if p.get('kind')=='redmaple' and BX.contains(Point(x,y)):TREE.append((int(jr.integers(3)),x-OX,float(top(x,y)) if PATCH.contains(Point(x,y)) else float(hm(x,y)),y-OZ,jr.uniform(0,6.28),p.get('scale',1)*jr.uniform(.72,.84)))
cutz=toe.buffer(9)
for r in csv.DictReader(open('/tmp/tn/in/野树.csv',encoding='utf-8-sig')):
    x,y=float(r['x']),float(r['y'])
    if BX.contains(Point(x,y)) and not cutz.contains(Point(x,y)):TREE.append(((int(jr.integers(3)) if '枫' in r['种类'] else 3),x-OX,float(top(x,y)) if PATCH.contains(Point(x,y)) else float(hm(x,y)),y-OZ,jr.uniform(0,6.28),np.clip(float(r['树冠半径'])/4.6,.6,1.4)))
np.array(TREE,np.float32).tofile('/tmp/tn/out/树.bin');print('树',len(TREE),'房子',nh)
o={}
for (ob,mat),v in OB.items():
    P,N,U,C=[np.concatenate([a[i] for a in v]) for i in range(4)];o.setdefault(ob,{})[mat]=(P,N,U,np.c_[np.zeros(len(P)),np.ones(len(P))],np.c_[C,np.ones(len(P))])
save('/tmp/tn/out/环境.glb',o,None)
