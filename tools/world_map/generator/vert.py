# heights of the tracks: one height for every 12 m of line, worked out together so that lines that meet, meet at the same height (exec'd in newrails.py; levels.py does the same for the roads)
import scipy.sparse as _sp
from scipy.optimize import linprog
VSTEP=12.
SHIPWAY=[(19330,7745,130,28.,'眠风水道'),(20610,9470,120,28.,'内海西口'),(25120,12890,130,28.,'内海南口')]      # where cargo ships pass: x,y,half length along the line,free height
def _gz(x,y): return float(H[min(H.shape[0]-1,max(0,int(y/6))),min(H.shape[1]-1,max(0,int(x/6)))])
_LPB=prep(LAND)
def vsample(l,step=VSTEP):
    n=max(2,int(round(l.length/step)));s=np.linspace(0,l.length,n+1);return s,np.array([l.interpolate(v).coords[0] for v in s])
def vground(P):
    """ground height, and what lies there: 0 land, 1 river or lake, 2 sea"""
    g=np.zeros(len(P));w=np.zeros(len(P),int)
    for i,(x,y) in enumerate(P):
        q=Point(x,y)
        if WP.contains(q): w[i]=1
        elif not _LPB.contains(q): w[i]=2
        g[i]=0 if w[i]==2 else _gz(x,y)
    return g,w
def vsolve(L,ties=(),pins=(),apart=(),flat=(),curv=1/2500.):
    """L: dicts with s,g,lo,hi,G (steepest grade),c (weight). ties: (line,i,[(line,j,w),..]); pins: (line,i,z); apart: (upper line,i,lower line,j,metres); flat: (line,i0,i1,grade)"""
    off_=np.cumsum([0]+[len(l['s']) for l in L]);N=off_[-1];r=[];b=[];er=[];eb=[]
    def add(R,B,row,v): R.append(row);B.append(v)
    c=np.concatenate([np.zeros(N)]+[l['c'] for l in L]+[l['c']*l.get('cut',1.) for l in L]);T=np.concatenate([l['g'] for l in L])
    for k,l in enumerate(L):
        ds=np.diff(l['s']);G=np.full(len(ds),l['G'])
        for a,i0,i1,g_ in flat:
            if a==k: G[max(0,i0):i1]=np.minimum(G[max(0,i0):i1],g_)
        o=off_[k]
        for i,d in enumerate(ds): add(r,b,{o+i+1:1,o+i:-1},G[i]*d);add(r,b,{o+i+1:-1,o+i:1},G[i]*d)
        for i in range(1,len(ds)): m=l.get('curv',curv)*ds[i]*ds[i-1];add(r,b,{o+i+1:1,o+i:-2,o+i-1:1},m);add(r,b,{o+i+1:-1,o+i:2,o+i-1:-1},m)
    for a,i,W_ in ties: d={off_[a]+i:1.}; [d.__setitem__(off_[q]+j,d.get(off_[q]+j,0)-w) for q,j,w in W_];add(er,eb,d,0)
    for a,i,q,j,m in apart: add(r,b,{off_[q]+j:1,off_[a]+i:-1},-m)
    def mat(R,extra):
        I=[i for i,d in enumerate(R) for _ in d];J=[j for d in R for j in d];V=[v for d in R for v in d.values()];return _sp.csr_matrix((V,(I,J)),shape=(len(R),3*N))
    A=mat(r,0);E=_sp.vstack([mat(er,0)]+[_sp.hstack([_sp.eye(N),-_sp.eye(N),_sp.eye(N)])]) if er else _sp.hstack([_sp.eye(N),-_sp.eye(N),_sp.eye(N)])
    lo=np.concatenate([l['lo'] for l in L]);hi=np.concatenate([l['hi'] for l in L])
    for a,i,z in pins: lo[off_[a]+i]=hi[off_[a]+i]=z
    q=linprog(c,A_ub=A,b_ub=b,A_eq=E,b_eq=np.concatenate([eb,T]),bounds=[(u,v) for u,v in zip(lo,hi)]+[(0,None)]*(2*N),method='highs')
    if q.x is None: print('VERT no answer',q.message);return None
    return [q.x[off_[k]:off_[k+1]] for k in range(len(L))]
def vkind(z,g,w,shore=None):
    """what the line is at each point: 0 ground, 1 bank, 2 cutting, 3 viaduct on land, 4 bridge over a river, 5 bridge over the sea, 6 tunnel, 7 tunnel under water"""
    d=z-g;k=np.where(w==1,4,np.where(w==2,5,np.where(d>5,3,np.where(d>1.2,1,np.where(d<-11,6,np.where(d<-1.2,2,0))))));k=np.where((w>0)&(d<-4),7,k)
    def runs(m):
        o=[];i=0
        while i<len(m):
            j=i
            while j<len(m) and m[j]==m[i]: j+=1
            o.append((i,j,m[i]));i=j
        return o
    for a,b,v in runs(k.copy()):                 # no bits of a few metres: a short piece takes the kind of its neighbour
        if v in(0,1,2,3) and b-a<3 and a>0 and b<len(k): k[a:b]=k[a-1] if k[a-1] in(0,1,2,3,6) and k[a-1]!=6 else (k[b] if k[b] in(0,1,2,3) else v)
        if v==6 and b-a<5: k[a:b]=2
    m=(k==4)|(k==5)                              # a bridge begins on the bank, not at the water's edge
    e=ndi.binary_dilation(m,iterations=1)&~m&(k!=6);k[e]=3
    return k,runs(k)
DPIN=[];SLACK9=2.5
VNAME=['地面','路堤','路堑','高架','跨河桥','跨海桥','隧道','水下隧道']
GMAX={'横贯线':.025,'南环线':.037,'半岛线':.03,'海边线':.035,'旧城线':.03,'小叶线':.02,'北岸线':.035,'雪山线':.07,'眠风环线':.06}
STOFF={'枫林中央站':(-9.,9),'星川中央站':(9.,9),'小叶车站':(-6.4,8)}                # stations that are meant to lie below or above the ground: metres, and how many 12 m steps on each side stay level
def _stoff(x,y):
    q={'小叶车站':(9326,7120),**globals().get('STJ',{}),**globals().get('HALT',{})};n=min(q,key=lambda n:math.dist(q[n][:2],(x,y)));return STOFF.get(n) if math.dist(q[n][:2],(x,y))<45 else None
UND=[]
def rail_heights():
    UND.clear()
    R=[r for r in rails if not r.get('sd')];L=[]
    for r in R:
        s,P=vsample(r['l']);g,w=vground(P);lo=np.where(w==1,g+5.5,np.where(w==2,8.,-60.));tg=np.where(w>0,lo,ndi.gaussian_filter1d(g,1.5))
        for n9,(o_,_) in STOFF.items():          # beside an underground station the line stays below the river as well
            if o_<-7 and n9 in globals().get('STJ',{}): j=np.hypot(P[:,0]-STJ[n9][0],P[:,1]-STJ[n9][1])<300;j&=(w==1);lo=np.where(j,-60.,lo);tg=np.where(j,g-10.,tg);UND.append((len(L),np.nonzero(j)[0]))
        for x,y,h_,m,_ in SHIPWAY:
            j=np.hypot(P[:,0]-x,P[:,1]-y)
            if j.min()<60: lo=np.where((j<h_)&(w==2),m,lo);tg=np.maximum(tg,lo)
        G=GMAX.get(r['n'],.03);L.append(dict(s=s,g=tg,lo=lo,hi=np.full(len(s),900.),G=G,c=np.where(w>0,.6,1.),cut=4. if r['n']=='眠风环线' else 1.,P=P,rg=g,w=w,curv=1/900. if r['n'] in('眠风环线','雪山线') else 1/1800.))
    for q,J in UND: L[q]['hi'][J]=L[q]['rg'][J]-8.5
    ties=[];flat=[]
    for a,la in enumerate(L):                    # shared track: the later line rides on the earlier one
        for b in range(a):
            l=R[b]['l'];near=[i for i,p in enumerate(la['P']) if l.distance(Point(p))<2.2]
            for i in near:
                if any(t[0]==a and t[1]==i for t in ties): continue
                # only where they run side by side or meet at an end, not where one crosses the other
                if not(i-1 in near or i+1 in near or i in(0,len(la['s'])-1)): continue
                u=l.project(Point(la['P'][i]))/l.length*(len(L[b]['s'])-1);j=min(int(u),len(L[b]['s'])-2);f=u-j;ties.append((a,i,[(b,j,1-f),(b,j+1,f)]))
    li=len(R)-1
    for a,la in enumerate(L):
        if R[a]['n']=='眠风环线': ties.append((a,len(la['s'])-1,[(a,0,1.)]))
        for x,y in [q_[:2] for q_ in STAT]:
            j=np.hypot(la['P'][:,0]-x,la['P'][:,1]-y);i=int(j.argmin())
            if j[i]<25: flat.append((a,i-6,i+6,.004 if GMAX.get(R[a]['n'],.03)<.045 else .012));la['c'][max(0,i-5):i+6]=4
        for x,y in [q_[:2] for q_ in STAT]+[tuple(q_[:2]) for q_ in globals().get('HALT',{}).values()]+DPIN:                # platforms and yards lie on the ground, so the line has to come down to them
            j=np.hypot(la['P'][:,0]-x,la['P'][:,1]-y);i=int(j.argmin())
            if j[i]<30 and la['w'][i]==0:
                o9=_stoff(x,y)
                if o9:
                    I=np.arange(max(0,i-o9[1]),min(len(la['s']),i+o9[1]+1));gm=float(np.median(la['rg'][I]));la['g'][I]=gm+o9[0];la['c'][I]=40;la['lo'][I]=np.where(la['w'][I]==0,gm+o9[0]-1.2,la['lo'][I]);la['hi'][I]=gm+o9[0]+1.2;la['ug']=la.get('ug',[])+([i] if o9[0]<-7 else []);continue
                g0=float(np.median(la['rg'][max(0,i-3):i+4]));z0=R[a].get('vz');sk=SLACK9 if z0 is None or len(z0)!=len(la['s']) else max(SLACK9,abs(float(z0[i])-g0)+1.5);la['c'][max(0,i-3):i+4]=30
                if (x,y) in DPIN: continue
                for m_ in range(max(0,i-2),min(len(la['s']),i+3)):
                    if la['w'][m_]==0: la['lo'][m_]=max(la['lo'][m_],g0-sk);la['hi'][m_]=min(la['hi'][m_],g0+sk+1)
        x,y=9340,7120;j=np.hypot(la['P'][:,0]-x,la['P'][:,1]-y);i=int(j.argmin())
        if j[i]<60: flat.append((a,i-7,i+7,.003))
        if j[i]<60: I=np.arange(max(0,i-6),min(len(la['s']),i+7));gm=float(np.median(la['rg'][I]));la['g'][I]=gm-6.4;la['c'][I]=30
    X=[]
    for a in range(len(R)):
        for b in range(a):
            z=R[a]['l'].intersection(R[b]['l'])
            for q in getattr(z,'geoms',[z]):
                if q.is_empty or q.geom_type!='Point': continue
                i=int(np.hypot(L[a]['P'][:,0]-q.x,L[a]['P'][:,1]-q.y).argmin());j=int(np.hypot(L[b]['P'][:,0]-q.x,L[b]['P'][:,1]-q.y).argmin())
                if any(t[0]==a and abs(t[1]-i)<9 for t in ties) or any(t[0]==b and abs(t[1]-j)<9 for t in ties): continue
                X.append((a,i,b,j,q))
    zz=vsolve(L,ties,flat=flat)
    if zz is None:                               # say which platform cannot be reached, then allow it more play
        for sl in(4,7,11,16,24):
            for la in L: la['lo']=np.where(la['hi']<900,la['lo']-sl,la['lo']);la['hi']=np.where(la['hi']<900,la['hi']+sl,la['hi'])
            zz=vsolve(L,ties,flat=flat);print('platform play',sl,zz is not None)
            if zz is not None: break
    if zz is None: return None
    ap=[(a,i,b,j,7.) if zz[a][i]>=zz[b][j] else (b,j,a,i,7.) for a,i,b,j,_ in X]
    if ap: zz=vsolve(L,ties,flat=flat,apart=ap) or zz
    for r,l,z in zip(R,L,zz):
        k,ru=vkind(z,l['rg'],l['w'])
        for i in l.get('ug',[]): q=np.arange(max(0,i-11),min(len(k),i+12));k[q]=np.where(((z-l['rg'])[q]<-6.2)&(l['w'][q]==0),6,k[q]);u9=np.arange(i,min(len(k),i+26));e9=np.nonzero(k[u9]==7)[0];k[i:i+(e9.max() if len(e9) else 0)]=np.where(l['w'][i:i+(e9.max() if len(e9) else 0)]>0,7,6)
        if l.get('ug'): ru=_runs9(k)
        r['vs'],r['vz'],r['vg'],r['vk']=l['s'],z,l['rg'],k
        cut=lambda a,b:_sst(r['l'],l['s'][max(0,a)],l['s'][min(len(l['s'])-1,b)]);r['br']=[cut(a,b) for a,b,v in _merge(ru,(3,4,5))];r['tn']=[cut(a,b) for a,b,v in _merge(ru,(6,7))];r['bk']=[cut(a,b) for a,b,v in _merge(ru,(1,))];r['cu']=[cut(a,b) for a,b,v in _merge(ru,(2,))]
        gr=np.abs(np.diff(z)/np.diff(l['s']));print('height',r['n'],'steepest %.1f%%'%(gr.max()*100),{VNAME[v]:round(sum(l['s'][min(len(l['s'])-1,b)]-l['s'][a] for a,b,q in ru if q==v)) for v in range(8) if any(q==v for *_,q in ru)},'highest above ground',round((z-l['rg'])[l['w']==0].max()),'tunnels',[(round(u.length),round(u.centroid.x),round(u.centroid.y)) for u in r['tn']])
    print('rail over rail',[(R[a]['n'],R[b]['n'],round(q.x),round(q.y),round(zz[a][i]-zz[b][j],1)) for a,i,b,j,q in X])
    return R
def _runs9(k):
    o=[];i=0
    while i<len(k):
        j=i
        while j<len(k) and k[j]==k[i]: j+=1
        o.append((i,j,k[i]));i=j
    return o
def _merge(ru,ks):
    o=[]
    for a,b,v in ru:
        if v not in ks: continue
        if o and o[-1][1]==a: o[-1][1]=b
        else: o.append([a,b,v])
    return o
