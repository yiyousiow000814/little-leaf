# 拍照用的周围（地、路、房子、树），不进成品：python3 scene_r.py leaf|oasis|… -> gdc/photo/<名>_ground/road/town.bin、<名>_trees.json。站内坐标
import sys,pickle,math,json,numpy as np,shapely
from shapely.geometry import box,Polygon,LineString
from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf
ID=sys.argv[1];exec(open(f'/tmp/t/scene_{ID}.py').read())          # REG,O,RNG,rule(X,Z,h),HOLE,GONE,NOTREE,色
r=pickle.load(open(f'/tmp/t/r_{REG}.pkl','rb'));hx,hy=r['h0'];G=gf(np.maximum(r['h'],-12),.5)
def raw(X,Z):return mc(G,[(np.asarray(Z,float)+O[2])/6-.5-hy,(np.asarray(X,float)+O[0])/6-.5-hx],order=1,mode='nearest')-O[1]
def H(X,Z):X=np.asarray(X,float);Z=np.asarray(Z,float);return rule(X,Z,raw(X.ravel(),Z.ravel()).reshape(X.shape))
lin=lambda h:np.array([((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in(int(h[i:i+2],16)/255 for i in(1,3,5))],'f4')
V,N,C=[],[],[]
def add(p,n,c):p=np.asarray(p,float).reshape(-1,3);V.append(p);N.append(np.broadcast_to(n,p.shape));C.append(np.broadcast_to(c,p.shape))
def quad(a,b,c,d,col,out=None):
    p=np.array([a,b,c,a,c,d],float);n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n)+1e-9
    if out is not None and n@np.asarray(out,float)<0:n=-n
    add(p,n,col)
def save(n):
    v,no,c=map(np.concatenate,(V,N,C));t=v.reshape(-1,3,3);f=np.einsum('ij,ij->i',np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),no.reshape(-1,3,3)[:,0])>0;ix=np.arange(len(v)).reshape(-1,3);ix[f]=ix[f][:,::-1];ix=ix.ravel();np.c_[v[ix],no[ix],c[ix],np.ones(len(v))].astype('<f4').tofile(f'/tmp/t/gdc/photo/{ID}_{n}.bin');print(n,len(v)//3);V.clear();N.clear();C.clear()
def nrm(X,Z,e=1.):g1=(H(X+e,Z)-H(X-e,Z))/2/e;g2=(H(X,Z+e)-H(X,Z-e))/2/e;n=np.stack([-g1,np.ones_like(g1),-g2],-1);return n/np.linalg.norm(n,axis=-1,keepdims=True)
nz=lambda x,y:np.sin(x*.21+1.7*np.sin(y*.13))*np.sin(y*.19+1.3*np.sin(x*.11))+.45*np.sin(x*.063+y*.047)*np.sin(y*.071-x*.02)
# 地：近处一米一格，远处五米一格
def grid(x0,x1,z0,z1,s,skip=None,dy=0.):
    X,Z=np.meshgrid(np.arange(x0,x1+.01,s),np.arange(z0,z1+.01,s));h=H(X,Z)+dy-.14*shapely.contains_xy(RDU,X,Z);n=nrm(X,Z,s*.5);t=np.clip(nz(X,Z)*.5,0,.6)[...,None];c=lin(GRA)*(1-t)+lin(GRB)*t;c=np.where(shapely.contains_xy(RDU,X,Z)[...,None],lin(ROADC),c);P=np.stack([X,h,Z],-1)
    i,j=[q.ravel() for q in np.meshgrid(np.arange(X.shape[0]-1),np.arange(X.shape[1]-1),indexing='ij')];cx,cz=X[i,j]+s/2,Z[i,j]+s/2;k=np.ones(len(i),bool)
    if skip:k&=~((cx>skip[0])&(cx<skip[1])&(cz>skip[2])&(cz<skip[3]))
    for a,b,c_,d in HOLE:k&=~((cx>a)&(cx<b)&(cz>c_)&(cz<d))
    i,j=i[k],j[k];ix=np.stack([i,j,i+1,j+1,i,j+1,i,j,i+1,j,i+1,j+1],1).reshape(-1,2);V.append(P[ix[:,0],ix[:,1]]);N.append(n[ix[:,0],ix[:,1]]);C.append(c[ix[:,0],ix[:,1]])
RDU=shapely.transform(shapely.unary_union([shapely.make_valid(g) for g,p in r['路面'] if g.distance(shapely.Point(O[0],O[2]))<140]),lambda p:p-[O[0],O[2]]).buffer(.25);shapely.prepare(RDU)          # 路面下面的地压低一点，草不会冒出来
NR=NEAR;grid(*NR,1.);grid(-RNG,RNG,-RNG,RNG,5.,NR,-.06)
q=np.random.RandomState(4);A=np.linspace(0,2*math.pi,181)
for R_,y0,hh,c,sd in HILLS:          # 远山
    q=np.random.RandomState(sd);f=sum(q.uniform(.3,1)*np.sin(A*k+q.uniform(0,6))/k**.5 for k in(3,5,9,17,31));f=(f-f.min())/(f.max()-f.min())
    for i in range(180):P_=lambda j,y:(R_*math.cos(A[j]),y,R_*math.sin(A[j]));quad(P_(i,y0),P_(i+1,y0),P_(i+1,y0+hh*(.3+.7*f[(i+1)%180])),P_(i,y0+hh*(.3+.7*f[i%180])),lin(c),(0,1,0));N[-1]=np.broadcast_to((0.,1.,0.) if ID!='oasis' else (-.03*math.cos(A[i]),1.,-.03*math.sin(A[i])),N[-1].shape)
save('ground')
L=lambda g:shapely.transform(g,lambda p:p-[O[0],O[2]]);far=box(-RNG+2,-RNG+2,RNG-2,RNG-2)
for a,b,c_,d in HOLE+ROADHOLE:far=far.difference(box(a,c_,b,d))
if "NEWST" in globals():far=far.difference(NEWST);shapely.prepare(far)
def drape(g,c,dy,s=4.):
    g=shapely.make_valid(g).intersection(far)
    if g.is_empty:return
    x0,z0,x1,z1=g.bounds
    for i in range(int((x0+RNG)//s),int((x1+RNG)//s)+1):
        for j in range(int((z0+RNG)//s),int((z1+RNG)//s)+1):
            b=box(-RNG+i*s,-RNG+j*s,-RNG+(i+1)*s,-RNG+(j+1)*s)
            if not g.intersects(b):continue
            k=g.intersection(b)
            for u in getattr(k,'geoms',[k]):
                if u.geom_type!='Polygon' or u.area<.01:continue
                for t in shapely.constrained_delaunay_triangles(u).geoms:p=np.array(t.exterior.coords)[:3];add(np.c_[p[:,0],H(p[:,0],p[:,1])+dy,p[:,1]],(0,1,0),lin(c))
for g,p in r['路面']:
    m=p.get('material','');g=L(g)
    if not g.intersects(far):continue
    if '柏油' in m:drape(g.buffer(1.1),ROADC,.03)
    drape(g,*((ROADC,.05) if '柏油' in m else ('#d9ccb2',.16) if '人行道' in m or '铺地' in m else (globals().get('WALKC','#c9a58c'),.14)))
for q in PLATES():add([q[0],q[1],q[2],q[0],q[2],q[3]],(0,1,0),lin(q[4]))
save('road');cn=0
for g,p in r['房子']:
    if p.get('kind')=='canopy' or p.get('id') in GONE:continue
    for b in p.get('parts',[]):
        x,z=b['x']-O[0],b['y']-O[2]
        if abs(x)>RNG-20 or abs(z)>RNG-20 or any(a-1<x<b_+1 and c_-1<z<d+1 for a,b_,c_,d in HOLE) or STN(x,z):continue
        a=b['angle'];uu=np.array([math.cos(a),math.sin(a)]);vv=np.array([-uu[1],uu[0]]);w,d=b['w']/2,b['d']/2;y=float(H(x,z));y0=min(float(H(x+s*uu[0]*w+e*vv[0]*d,z+s*uu[1]*w+e*vv[1]*d)) for s in(-1,1) for e in(-1,1))-.3;ht=y+3.05*p.get('floors',2)+.35
        Q=lambda s,e,h:(x+uu[0]*s+vv[0]*e,h,z+uu[1]*s+vv[1]*e);wc=lin(WALLS[(p.get('id') or cn)%len(WALLS)]);rc=lin(ROOFS[(p.get('id') or cn)%len(ROOFS)]);wh,gl,sh=lin('#fbf5e8'),lin('#8fb0bf'),lin(SHUT)
        for s0,e0,s1,e1,nn in((-w,d,w,d,(vv[0],0,vv[1])),(-w,-d,w,-d,(-vv[0],0,-vv[1])),(-w,-d,-w,d,(-uu[0],0,-uu[1])),(w,-d,w,d,(uu[0],0,uu[1]))):
            quad(Q(s0,e0,y0),Q(s1,e1,y0),Q(s1,e1,ht),Q(s0,e0,ht),wc,nn);L_=math.hypot(s1-s0,e1-e0);m=int(L_/2.9)
            if abs(x)+abs(z)>260:continue
            for f in range(p.get('floors',2)):
                for i in range(m):
                    t=(i+.5)/m;cs,ce=s0+(s1-s0)*t,e0+(e1-e0)*t;ds,de=(s1-s0)/L_,(e1-e0)/L_;h_=y+3.05*f+.95
                    for a0,a1,h0,h1,cc,off in((-.62,.62,-.08,1.58,wh,.03),(-.5,.5,0,1.5,gl,.05),(-1.05,-.62,-.02,1.52,sh,.05),(.62,1.05,-.02,1.52,sh,.05)):
                        pp=lambda a_,k:tuple(np.array(Q(cs+ds*a_,ce+de*a_,h_+k))+np.array(nn)*off);quad(pp(a0,h0),pp(a1,h0),pp(a1,h1),pp(a0,h1),cc,nn)
        W_,D_=w+.45,d+.45;rh=min(w,d)*.72;rf=b.get('roof')
        if rf=='flat':quad(Q(-w,-d,ht),Q(w,-d,ht),Q(w,d,ht),Q(-w,d,ht),lin('#e2d5ba'),(0,1,0))
        else:
            long=w>=d;A_,B_=(W_,D_) if long else (D_,W_);QQ=(lambda s,e,h:Q(s,e,h)) if long else (lambda s,e,h:Q(e,s,h));hip=A_-B_ if rf=='hip' else A_
            for e in(-1,1):quad(QQ(-A_,e*B_,ht),QQ(A_,e*B_,ht),QQ(hip,0,ht+rh),QQ(-hip,0,ht+rh),rc,(0,1,0))
            for s in(-1,1):
                t=np.array([QQ(s*A_,-B_,ht),QQ(s*A_,B_,ht),QQ(s*hip,0,ht+rh)]);n=np.cross(t[1]-t[0],t[2]-t[0]);n/=np.linalg.norm(n);o=np.array(QQ(s,0,0))-np.array(QQ(0,0,0));add(t,n*(1 if n@o>0 else -1),rc if rf=='hip' else wc)
        cn+=1
print('房子',cn);save('town')
OUT=[];q=np.random.RandomState(9)
T=[(g.x-O[0],g.y-O[2],1.0 if p['kind']=='round' else .8) for g,p in r['小物件'] if p['kind'] in('round','sakura','tree','oak','bigtree','palm','pine')]+TREES
for i,(x,z,s,*y_) in enumerate(T):
    if not y_ and(abs(x)>RNG-10 or abs(z)>RNG-10 or NOTREE(x,z)):continue
    n=math.hypot(x,z)<75;OUT.append([f"{'gghgpgh'[q.randint(7)]}{1+i%2}{'n' if n else 'f'}",round(x,2),round(y_[0]-.05 if y_ else float(H(x,z))-.1,3),round(z,2),round(float(q.uniform(0,6.28)),2),round(s*float(q.uniform(.9,1.12)),2)])
json.dump(OUT,open(f'/tmp/t/gdc/photo/{ID}_trees.json','w'));print('树',len(OUT))
if ID=='oasis':          # 四周的椰枣树：成品的树形，只在拍照时放
    PL=pickle.load(open('/tmp/t/oasout/palms.pkl','rb'));PM_=[(-44,-8,1.1),(-48,-14,.9),(38,-8,1.),(46,-5,1.1),(46,-24,.95),(-46,-24,1.),(30,47,1.),(12,50,1.1),(-10,46,.95),(-26,49,1.05),(-48,47,1.),(52,46,1.05),(20,60,1.),(-34,62,1.1),(0,70,1.)]+[(g.x-O[0],g.y-O[2],1.) for g,p in r['小物件'] if p['kind']=='palm' and abs(g.x-O[0])<190 and abs(g.y-O[2])<190 and not(abs(g.x-O[0])<62 and -34<g.y-O[2]<80)][:60]
    for i,(x,z,s) in enumerate(PM_):
        v,n,c=PL[i%4];a=i*1.7;Ry=np.array([[math.cos(a),0,-math.sin(a)],[0,1,0],[math.sin(a),0,math.cos(a)]]);V.append(v*s@Ry+[x,float(H(x,z))-.05,z]);N.append(n@Ry);C.append(c)
    print('椰枣树',len(PM_));save('palms')
