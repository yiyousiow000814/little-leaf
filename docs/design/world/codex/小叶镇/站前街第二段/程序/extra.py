# 每栋的玻璃、窗里暗处、底板、布棚、热气
import sys
exec(open('/tmp/k/plants.py').read().split("# 五棵，大小不同")[0]);W=int(sys.argv[1]);J=json.load(open(f'out/f{W}.json'));h=[x for x in json.load(open('twelve.json')) if x['编号']==W][0];HW=h['宽']/2;ST=json.load(open('style.json'))[str(W)]
def quad(b,x0,x1,z0,z1,y,n,c,uv=False):
    q=np.array([[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z0],[x1,y,z1],[x0,y,z1]]);b.tri(q,np.tile(unit(np.array(n)),(6,1)),np.tile(c,(6,1)),np.array([[0,0],[x1-x0,0],[x1-x0,z1-z0],[0,0],[x1-x0,z1-z0],[0,z1-z0]]))
S=B()
for x0,x1,z0,z1,y,a,b,s in J['glass']:quad(S,x0,x1,z0,z1,y,(a,-1,b),[x1-x0,z1-z0,s,1.])
S.save(f'out/glass{W}.npz')
DJ=json.load(open(f'out/door{W}.json'));g=DJ['玻璃'];S=B();quad(S,g[0],g[1],g[2],g[3],g[4],(.006,-1,.003),[g[1]-g[0],g[3]-g[2],1,1.]);S.save(f'out/doorglass{W}.npz')
K=B();xs=sorted([-HW+.02,HW-.04]+[x for d in J['dark'] for x in d[:2]])
for a,b in zip(xs[:-1],xs[1:]):
    H=[d for d in J['dark'] if d[0]<(a+b)/2<d[1]]
    for z0,z1 in ([(-1.1,3.1)] if not H else [(-1.1,H[0][2]+.06),(H[0][3]-.05,3.1)] if H[0][2]>0 else [(H[0][3],3.1)]):quad(K,a,b,z0,z1,.016,(0,-1,0),np.r_[lin(ST['店面'])*.62,.6])
K.save(f'out/back{W}.npz')
if J['awn']:
    A=B();xa,xb,out,low=J['awn'];ns=round((xb-xa)/.30);nu,nv,ne=ns*16+1,16,7;cols=[lin(q) for q in ST['棚']];u=np.linspace(0,1,nu);X=xa+(xb-xa)*u;P=np.zeros((nv+ne,nu,3));sh=np.ones((nv+ne,nu));k=np.abs(np.sin(u*pi*ns))
    for j in range(nv):t=j/(nv-1);P[j]=np.c_[X,np.full(nu,-.105-(out-.105)*t),2.998-(2.998-low-.02)*t-.040*np.sin(pi*t)*(.72+.28*np.sin(u*pi))-.006*np.sin(u*pi*ns)*np.sin(pi*t)]
    for j in range(ne):t=(j+1)/ne;d=((.135+.075*k**.8) if not ST.get('直边') else .17+0*k)*t;P[nv+j]=np.c_[X,-out-.012-.018*np.sin(t*pi)-.012*np.sin(u*pi*18+.6)*t-.010*t,low+.012-d];sh[nv+j]=.95-(.10 if j==ne-2 else 0)
    du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);N=unit(np.cross(du,dv));N*=np.sign(N[...,2:3]-N[...,1:2]*.5+1e-9);C=np.zeros((nv+ne,nu,4));w=ST.get('棚条',.60)
    ci=(((X-xa)%w)/w>.5).astype(int) if ST.get('细条') else ((X-xa+1e-6)/w).astype(int)%2
    for i in range(nu):C[:,i,:3]=cols[ci[i]]*sh[:,i:i+1]
    C[...,3]=.9;I=np.arange((nv+ne)*nu).reshape(nv+ne,nu);q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,:-1],I[1:,1:],I[:-1,1:]],-1).ravel();A.tri(P.reshape(-1,3)[q],N.reshape(-1,3)[q],C.reshape(-1,4)[q],np.zeros((len(q),2)));A.save(f'out/awn{W}.npz')
if W==17448:
    T=B()
    for i,(x,z,w,hh) in enumerate(((-1.86,1.22,.62,1.15),(-1.36,1.04,.62,1.25),(-.84,.80,.80,1.55),(-.80,.84,.62,1.30),(-1.1,1.3,1.1,1.2),(-1.9,1.2,.5,1.0))):
        q=np.array([[x-w/2,.38-.05*i,z],[x+w/2,.38-.05*i,z],[x+w/2+.08,-.12-.08*i,z+hh],[x-w/2,.38-.05*i,z],[x+w/2+.08,-.12-.08*i,z+hh],[x-w/2+.08,-.12-.08*i,z+hh]]);T.tri(q,np.tile([0,-1.,0],(6,1)),np.tile([1,1,1,i/6],(6,1)),np.array([[0,0],[1,0],[1,1],[0,0],[1,1],[0,1.]]))
    q=np.array([[-2.3,3.7,1.3],[-1.5,3.7,1.3],[-1.5,3.6,2.7]]);T.save(f'out/steam{W}.npz')
