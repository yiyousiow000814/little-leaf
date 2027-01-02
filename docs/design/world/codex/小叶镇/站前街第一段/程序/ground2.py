# 整段人行道：石板、贴墙小石条、盲道、路边石、排水石条、树坑。用法 python3 ground2.py S|N
import sys,numpy as np,json,math
exec(open('/tmp/k/plants.py').read().split("L=B();F=B()")[0]);SQ=sys.argv[1];SD=SQ[0];R=np.random.default_rng({'S':65,'N':66,'S2':67,'N2':68,'N3':69}[SQ]);BIG=True
F=json.load(open('floors.json'));k={'S':'8960.68','N':'8926.62'}[SD];uu,vv=json.load(open('side.json'))[k];Y0=61.2 if SD=='S' else 60.6
hp=lambda u:np.interp(u,uu,vv)-Y0-.0;hr=lambda u:hp(u)-.125
T={x['编号']:x for x in json.load(open('twelve.json'))};HS=[(F[str(w)]['u'],T[w]['宽']/2,F[str(w)]['n'],[d['中'] for d in T[w]['外观']['门'] if d['面']=='S'][0]) for w in T if F[str(w)]['side']==k and (w==17651)==(SQ=='N2')]
if SQ[0]=='S':HS.append((9.14,.57,-1.554,9.))
tr=json.load(open('/tmp/w/out/trees.json'))['new'];p=T[17449 if SD=='S' else 17653]['位置'];O=np.array(p['门面正中']);r=np.array(p['往右']);i_=np.array(p['往屋里'])
U0,U1=(-23.35,19.0) if SD=='S' else (-14.45,17.15)
if SQ=='N':U0=-8.
if SQ=='N3':U0,U1=-14.45,-8.
if SQ=='S2':U0,U1=19.0,23.15
if SQ=='N2':U0,U1=36.2,43.75
TR=[(float((np.array(q[:2])-O)@r),float(-(np.array(q[:2])-O)@i_)) for q in tr];TR=[t for t in TR if U0<t[0]<U1 and 4<t[1]<9]
KB=6.175 if SD=='S' else 7.30;print(SD,TR)
G=B()
def add(rings,col,ao,uvs,capn=(0,0,1)):
    """rings: [m][k][3] 从外往里；最后一圈封顶。平滑法线"""
    A=np.array(rings);m,k=A.shape[:2];P=np.concatenate([A.reshape(-1,3),A[-1].mean(0)[None]]);T_=[]
    for i in range(m-1):
        for j in range(k):a=i*k+j;b=i*k+(j+1)%k;T_+=[(a,b,b+k),(a,b+k,a+k)]
    for j in range(k):T_.append(((m-1)*k+j,(m-1)*k+(j+1)%k,m*k))
    T_=np.array(T_);N=smooth_n2(P,T_);C=np.c_[np.tile(col,(len(P),1)),np.r_[np.repeat(ao,k),1.]];U=np.concatenate([np.array(uvs).reshape(-1,2),np.array(uvs)[-1].mean(0)[None]])
    t=T_.ravel();G.tri(P[t],N[t],C[t],U[t])
def smooth_n2(P,T):
    n=np.zeros_like(P);f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3):np.add.at(n,T[:,k],f)
    n=unit(n);return n*np.sign(n[:,2:3]+1e-6)
def stone(u0,u1,n0,n1,z,col,bev=.007,wob=.0022,tilt=.0035,sub=3,drop=.05,dome_=0.,hf=None):
    cu,cn=(u0+u1)/2,(n0+n1)/2;a,b=(u1-u0)/2,(n1-n0)/2;r=min(a,b)*.10+.004
    base=[]
    for (s,t) in((1,1),(-1,1),(-1,-1),(1,-1)):
        t0={(1,1):0,(-1,1):90,(-1,-1):180,(1,-1):270}[(s,t)]
        for q in((0,45,90) if BIG else (45,)):an=math.radians(t0+q);base.append((s*(a-r)+r*math.cos(an),t*(b-r)+r*math.sin(an)))
        nx=dict(zip(((1,1),(-1,1),(-1,-1),(1,-1)),((-1,1),(-1,-1),(1,-1),(1,1))))[(s,t)]
        p=np.array(base[-1]);e=np.array((nx[0]*(a-r)+(0 if t==nx[1] else nx[0]*r),nx[1]*(b-r)+(0 if s==nx[0] else nx[1]*r)))
        for q in range(1,sub):base.append(tuple(p+(e-p)*q/sub))
    base=np.array(base)+R.normal(0,wob,(len(base),2));l=np.linalg.norm(base,axis=1,keepdims=True)
    tx,tn,dz=R.normal(0,tilt),R.normal(0,tilt),R.normal(0,.0016);rings=[];uv=[]
    for ins,zz in((0,-drop),(0,-bev),(bev*1.1,-.0004)):
        q=base*(1-ins/np.maximum(np.abs(base).max(1,keepdims=True),1e-6)) 
        zq=(hf or hp)(cu+q[:,0])+z+zz+dz+q[:,0]*tx+q[:,1]*tn;rings.append(np.c_[cu+q[:,0],-(cn+q[:,1]),zq]);uv.append(np.c_[q[:,0]+cu,q[:,1]+cn])
    c=col*R.uniform(.86,1.07)*np.array([R.uniform(.97,1.025),1,R.uniform(.94,1.05)])
    add(rings,c,np.array([.25,.6,1.]),uv)

SL=lin('d6cab4');GR=lin('b9b6b0');YE=lin('d8b35c');ST=lin('b8ab98');z=.019;PIT=.56
def wall(u):
    for a,h,n,d in HS:
        if a-h<=u<a+h:return n
    return 0.
segs=sorted((max(U0,a-h),min(U1,a+h),n,a+d) for a,h,n,d in HS if a+h>U0 and a-h<U1)
for a,b,n,d in segs:
    if d>b:continue
    for q0,q1 in((a+.1,d-.62),(d+.62,b-.1)):
        for rr in range(2):
            u=q0+(.0 if rr else .04)
            while u<q1-.05:w=min(R.uniform(.095,.135),q1-u);stone(u+.004,u+w-.004,n+.055+rr*.112,n+.055+rr*.112+.104,z-.002,ST,bev=.009,sub=1);u+=w
rows=[];n=.285;D=(.50,.42,.58,.46,.52,.44,.56,.60)
BL=(4.40,4.84) if SD=='S' else (5.36,5.80);n1=BL[0]-.04+(.3 if SQ=='N2' else 0);m_=0
while n<n1-.25:
    d=D[m_%8];m_+=1;rows.append((n,min(n+d,n1)));n+=d
if rows[-1][1]<n1:rows[-1]=(rows[-1][0],n1)
rows=[(-2.3,-1.86),(-1.86,-1.36),(-1.36,-.92),(-.92,-.44),(-.44,.055),(.055,.285)]+rows;EX=len(SQ)>1
x=BL[1]+.035;rest=KB-.01-x;nn=round(rest/.6)
rows+=[] if EX else [(x+rest*j/nn,x+rest*(j+1)/nn) for j in range(nn)]
for i,(a,b) in enumerate(rows):
    sp=[(U0,U1)]
    if b<.3:sp=[(q0,q1) for q0,q1,n,d in segs if a>=n-(.5 if n<-.5 else .05)] # 只在房子退后的地方
    if b<=.285 and a>0:sp=[(d-.62,d+.62) for q0,q1,n,d in segs if n>-.5 and d<q1]+[s for s in sp if s[0]>9]
    for tu,tn_ in TR:
        if b>tn_-PIT-.11 and a<tn_+PIT+.11:sp=[y for s0,s1 in sp for y in ([(s0,tu-PIT-.115),(tu+PIT+.115,s1)] if s0<tu<s1 else [(s0,s1)])]
    for s0,s1 in sp:
        u=s0;first=R.uniform(.35,.8)
        while u<s1-.02:
            w=(first if u==s0 else R.uniform(.52,.98));w=w if s1-u-w>.32 else s1-u
            if w>1.15:w=w/2
            stone(u+.0045,u+w-.0045,a+.0045,b-.0045,z,SL);u+=w
u=U1 if EX else U0
while u<U1-.1:
    stone(u+.004,u+.396,*BL,z+.001,YE,bev=.005,sub=1);BIG=False
    for j in range(4):stone(u+.03,u+.37,BL[0]+.045+j*.1,BL[0]+.085+j*.1,z+.0055,YE*1.05,bev=.0045,sub=1,drop=.006,wob=.0006,tilt=0)
    BIG=True;u+=.4
u=U1 if EX else U0
while u<U1-.1:w=min(R.uniform(.85,1.1),U1-u);stone(u+.004,u+w-.004,KB,KB+.315,z+.004,GR,bev=.018,sub=3,drop=.24);u+=w
for rr in range(2):
    u=U1 if EX else U0+rr*.07
    while u<U1-.1:w=R.uniform(.15,.22);stone(u+.005,u+w-.005,KB+.325+rr*.135,KB+.45+rr*.135,.012-rr*.002,GR*.92,bev=.010,sub=1,hf=hr);u+=w
G.save(f'out/paving{SQ}.npz')
S=B()
def sheet(u0,u1,n0,n1,zz,col,hf,a=.55):
    us=np.linspace(u0,u1,max(2,round((u1-u0)/.5)));V=[]
    for i in range(len(us)-1):V+=[(u,-n,float(hf(u))+zz) for u,n in((us[i],n0),(us[i+1],n0),(us[i+1],n1),(us[i],n0),(us[i+1],n1),(us[i],n1))]
    V=np.array(V);S.tri(V,np.tile([0,0,1.],(len(V),1)),np.tile(np.r_[col,a],(len(V),1)),np.c_[V[:,0],-V[:,1]])
SAND=lin('8f8472');sheet(U0,U1,-.02,n1 if EX else KB+.1,.010,SAND,hp)
if not EX:sheet(U0,U1,KB+.3,KB+.60,.003,SAND,hr)
for q0,q1,n,d in segs:
    if n<-.5:sheet(q0,min(U1,q1),n-.02,0,.010,SAND,hp)
S.save(f'out/sand{SQ}.npz')
