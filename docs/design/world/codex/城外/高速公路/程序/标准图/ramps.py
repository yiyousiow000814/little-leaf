"""匝道：网页资料里的平面 + 现在的路面高度，算出每一点的高度。输出 出入口.json；只印太陡、对不上的"""
import sys,os,json,numpy as np
os.environ.setdefault('TUN','高速_6330');sys.path.insert(0,'工作目录/高速/mk')
import lay
from lay import cs,cz,hm
from scipy.spatial import cKDTree
from scipy.interpolate import CubicHermiteSpline
import shapely as sh
W='工作目录/资料/';H=json.load(open(W+'page/hwy.json'));G=json.load(open(W+'wd/高速.json'));RH=json.load(open(W+'wd/道路高度.json'))['道路']
dec=lambda l:np.array(l,float).reshape(-1,2)
g=np.arange(0,lay._s[-1],1.);C=cs(g);KT=cKDTree(C);Tn=np.gradient(C,axis=0);Tn/=np.hypot(*Tn.T)[:,None];Nn=np.c_[-Tn[:,1],Tn[:,0]]
def proj(p):_,i=KT.query(p);v=p-C[i];return g[i]+(v*Tn[i]).sum(1),(v*Nn[i]).sum(1)
car=[r for r in RH if r['种类'] in('hw','main','rural','street','lane','ramp') or float(r['宽'])>=5]
LN=[sh.LineString(np.array(r['线形'])[:,:2]) for r in car];TR=sh.STRtree(LN)
def road(p,d=14.):
    """旧路：最近的一条，位置和高度"""
    q=sh.Point(*p);k=[i for i in TR.query(q,'dwithin',d)];
    if not len(k):return None
    i=min(k,key=lambda i:q.distance(LN[i])-.3*float(car[i]['宽']));a=np.array(car[i]['线形']);L=np.r_[0,np.cumsum(np.hypot(*np.diff(a[:,:2],axis=0).T))];s=LN[i].project(q);return i,s,float(np.interp(s,L,a[:,2])),q.distance(LN[i])
OUT=[];bad=[]
for i,r in enumerate(H['r']):
    p=dec(r['p']);h=np.array(r['h']) if 'h' in r else np.full(len(p),3.3);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];s,d=proj(p);z=np.full(len(p),np.nan);e=int(np.sign(np.median(d[:max(3,r.get('ns') or 3)])))
    ns=r.get('ns') or 0;on=np.abs(d)-h<13.2+1.5
    if not r['o']:
        k=np.arange(len(p))<=ns;z[k]=cz(s[k])
        if r.get('n2'):k2=np.arange(len(p))>=r['n2'];z[k2]=cz(s[k2])
        else:
            fd=(r.get('fd') or 0)+34 if r.get('j')==1 else 24
            for j in np.where(L>L[-1]-fd)[0]:
                q=road(p[j],13. if r.get('j')==1 else 6.)
                if q:z[j]=q[2]
    OUT.append(dict(i=i,r=r,p=p,h=h,L=L,s=s,d=d,z=z,e=e,ns=ns))
json.dump([[round(float(np.nanmin(o['z'])),1) if np.isfinite(o['z']).any() else None] for o in OUT],open('/tmp/z.json','w'))
def fill(o):
    z,L=o['z'],o['L'];k=np.isfinite(z);b=np.where(k)[0]
    if not len(b) or b[-1]<len(z)-1 and not k[-1]:return None
    gap=np.where(np.diff(b)>1)[0];mx=0
    for a in gap:
        i,j=b[a],b[a+1];m0=(z[i]-z[max(i-5,0)])/max(L[i]-L[max(i-5,0)],1e-6) if i>4 else 0;jj=min(j+5,len(z)-1);m1=(z[jj]-z[j])/max(L[jj]-L[j],1e-6) if jj>j else 0
        q=CubicHermiteSpline([L[i],L[j]],[z[i],z[j]],[m0,m1]);z[i:j+1]=q(L[i:j+1]);mx=max(mx,abs(z[j]-z[i])/(L[j]-L[i]))
    return mx
if __name__=='__main__':
    for o in OUT:
        if o['r']['o']:continue
        m=fill(o);z=o['z']
        if m is None:print(o['i'],o['r']['n'],'尾巴没有旧路高度',np.isfinite(z).sum());continue
        gr=np.abs(np.diff(z)/np.maximum(np.diff(o['L']),.5));nat=hm(o['p'][:,0],o['p'][:,1]);dz=z-nat;print(o['i'],o['r']['n'],'出' if not o['r']['i'] else '入','高差',round(z[o['ns']]-z[-1],1),'中间平均坡',round(m*100,1),'最陡',round(gr.max()*100,1),'填挖',round(dz.min(),1),round(dz.max(),1))
