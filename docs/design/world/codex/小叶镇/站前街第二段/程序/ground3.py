# 第二段人行道，沿着弯的路边石铺。坐标 u 沿街、m 从路边石外沿往屋里。用法 python3 ground3.py W|X
import sys,json
WX=sys.argv[1];SQ=WX;sys.argv[1]='S' if SQ=='X' else 'N'
src=open('/tmp/k/ground2.py').read().split("SL=lin(")[0];
src=src.replace("    add(rings,c,np.array([.25,.6,1.]),uv)","    add(rings,c,np.array([.25,.6,1.]),uv)\n    if drop>.01:far(rings[-1],uv[-1],c,(3 if BIG else 1)+sub-1)")
src=src.replace("SL=lin(","SL=lin(")
def far(r,uv,c,k):
    i=[(j*k+(1 if BIG else 0))%len(r) for j in range(4)];q=r[i].copy();u=uv[i];o=q.mean(0);v=q[[0,1,2,0,2,3]]-[0,0,.003];G2.tri(v,np.tile([0,0,1.],(6,1)),np.tile(np.r_[c*.97,1.],(6,1)),u[[0,1,2,0,2,3]])
exec(src);G2=B();SQ=WX
q=json.load(open('path3.json'))[SQ];R=np.random.default_rng({'W':171,'X':172}[SQ])
pu=np.array(q['u']);xz=np.c_[q['x'],q['z']];tt=np.gradient(xz,axis=0);tt/=np.linalg.norm(tt,axis=1)[:,None]
if SQ=='X':  # 往东接到小路口
    e=np.arange(-1.4,-.01,.2);xz=np.r_[xz[0]+tt[0]*e[:,None],xz];pu=np.r_[e,pu];tt=np.r_[np.repeat(tt[:1],len(e),0),tt]
hu,hh,rr=(np.array(q[k]) for k in('hu','h','road'))
hp=lambda u:np.interp(u,hu,hh);hr=lambda u:np.interp(u,hu,rr)
def world(u,m):
    p=np.stack([np.interp(u,pu,xz[:,i]) for i in(0,1)],-1);t=np.stack([np.interp(u,pu,tt[:,i]) for i in(0,1)],-1);return p+np.stack([t[...,1],-t[...,0]],-1)*np.asarray(m)[...,None],t
SM=lambda x:(lambda t:t*t*(3-2*t))(np.clip(x,0,1))
A,Z=(0.,85.23) if SQ=='W' else (-1.35,86.6)
# 每一段的后沿：店（量两头，墙有一点斜）、小路口、别人的院子
SG=[]
for s in q['shops']:
    h=T[s['id']];p=h['位置'];w=h['宽']/2;o=np.array(p['门面正中']);r=np.array(p['往右']);E=[]
    for e in(-w,w):
        g=o+r*e;i=((xz-g)**2).sum(1).argmin();d=g-xz[i];E.append((pu[i]+d@tt[i],d@np.array([tt[i][1],-tt[i][0]])))
    dr=[d['中'] for d in h['外观']['门'] if d['面']=='S'][0];SG.append([E[0][0],E[1][0],E[0][1],E[1][1],s['u']+dr,s['id']])
GAP=[(0.,SG[0][0],3.06,3.06),(SG[2][1],SG[3][0],6.36,6.36),(SG[6][1],SG[7][0],3.08,3.08)] if SQ=='W' else [(A,SG[0][0],2.64,3.0),(SG[2][1],SG[3][0],6.58,6.58),(SG[5][1],Z,6.55,6.55)]
SG+=[[*g,None,0] for g in GAP];SG.sort()
for a,b in zip(SG,SG[1:]):  # 房子之间几厘米的缝并掉
    if abs(b[0]-a[1])<.6:c=(a[1]+b[0])/2;a[1]=b[0]=c
print([[round(v,2) if v else v for v in s] for s in SG])
TR=[]
for t in json.load(open('trees2.json'))['new']:
    g=np.array(t[:2],float);i=((xz-g)**2).sum(1).argmin();d=g-xz[i];u,m=pu[i]+d@tt[i],d@np.array([tt[i][1],-tt[i][0]])
    if abs(d@tt[i])<1 and 0<m<2 and A<u<Z:TR.append((u,m))
print('树',np.round(TR,2).tolist())
SL=lin('d6cab4');GR=lin('b9b6b0');YE=lin('d8b35c');ST=lin('b8ab98');z=.019;PIT=.56;BL=(1.65,2.09)
CR={'W':(18.1,21.7),'X':(64.7,68.3)}[SQ]  # 斑马线对着的一段
S_=lambda u0,u1,m0,m1,*a,**k:stone(u0,u1,-m1,-m0,*a,**k)
D=(.52,.44,.58,.46,.50,.60,.42,.56,.48);rows=[(.325,.755),(.755,1.185),(1.185,1.615)];m=2.125;i=0
while m<10:rows.append((m,m+D[i%9]));m+=D[i%9];i+=1
last={}
for k,sg in enumerate(SG):
    a,b,m0,m1,dr,id_=sg;back=(m0+m1)/2-(.285 if id_ else .0);R_=[]
    for r0,r1 in rows:
        if r0>=back-.02:break
        r1=min(r1,back)
        if r1-r0<.2 and R_ and r0>2.2:R_[-1]=(R_[-1][0],r1)
        else:R_.append((r0,r1))
    sg.append(R_)
def spans(s0,s1,r0,r1):
    sp=[(s0,s1)]
    for u,m in TR:
        if r1>m-PIT-.11 and r0<m+PIT+.11:sp=[y for c0,c1 in sp for y in ([(c0,u-PIT-.115),(u+PIT+.115,c1)] if c0<u<c1 else [(c0,c1)])]
    if r1<1.2:sp=[y for c0,c1 in sp for y in ([(c0,CR[0]),(CR[1],c1)] if c0<CR[0]<c1 else [(c0,c1)])]
    return [p for p in sp if p[1]-p[0]>.05]
def lay(s0,s1,r0,r1):
    for c0,c1 in spans(s0,s1,r0,r1):
        u=c0;f=R.uniform(.35,.8)
        while u<c1-.02:
            w=f if u==c0 else R.uniform(.52,.98);w=w if c1-u-w>.32 else c1-u
            if w>1.15:w/=2
            S_(u+.0045,u+w-.0045,r0+.0045,r1-.0045,z,SL);u+=w
# 同样深的一排跨过几段一起铺，店和店之间没有直缝
done=set();MK=[]
for k,sg in enumerate(SG):
    for r in sg[-1]:
        if (k,r) in done:continue
        j=k
        while j+1<len(SG) and r in SG[j+1][-1]:j+=1;done.add((j,r))
        lay(SG[k][0],SG[j][1],*r)
for a,b,m0,m1,dr,id_,_ in SG:
    if not id_:continue
    B_=(m0+m1)/2
    for c0,c1 in((a+.02,dr-.62),(dr+.62,b-.02)):
        for rw in range(2):
            u=c0+(0 if rw else .04)
            while u<c1-.05:w=min(R.uniform(.095,.135),c1-u);S_(u+.004,u+w-.004,B_-.055-rw*.112-.104,B_-.055-rw*.112,z-.002,ST,bev=.009,sub=1);u+=w
    lay(dr-.62,dr+.62,B_-.285,B_-.05)
def dots(u,m,w,h,nu,nm):
    for i in range(nu):
        for j in range(nm):
            c=(u+(i+.5)*w/nu,m+(j+.5)*h/nm);g=np.linspace(0,2*pi,9)[:-1];P=[[(c[0]+r*np.cos(t),c[1]+r*np.sin(t),float(hp(c[0]))+z+y) for t in g] for r,y in((.0175,0),(.0155,.0045),(.009,.006))];add(P,YE*1.05,np.array([.6,.95,1.]),[[(x[0],-x[1]) for x in r] for r in P])
u=A
while u<Z-.1:
    w=min(.4,Z-u);S_(u+.004,u+w-.004,*BL,z+.001,YE,bev=.005,sub=1);cross=CR[0]-.01<u+.2<CR[1]+.01
    if cross:dots(u+.02,BL[0]+.02,w-.04,.40,4,4)
    else:
        BIG=False
        for j in range(4):S_(u+.03,u+w-.03,BL[0]+.045+j*.1,BL[0]+.085+j*.1,z+.0055,YE*1.05,bev=.0045,sub=1,drop=.006,wob=.0006,tilt=0)
        BIG=True
    u+=w
for i in range(9):  # 过马路的地方，点状砖
    for j in range(2):u=CR[0]+i*.4;m=.34+j*.42;S_(u+.004,u+.396,m+.004,m+.412,z+.001,YE,bev=.005,sub=1);dots(u+.02,m+.02,.36,.38,4,4)
u=A
while u<Z-.1:w=min(R.uniform(.85,1.1),Z-u);w=w if Z-u-w>.3 else Z-u;S_(u+.004,u+w-.004,0,.315,z+.004,GR,bev=.018,sub=3,drop=.24);u+=w
BUS={'W':(37.4,51.1),'X':(14.9,28.8)}[SQ]  # 公车停靠格的黄线贴着路边石，这里不铺排水石条
for rw in range(2):
    u=A+rw*.07
    while u<Z-.1:
        w=R.uniform(.15,.22)
        if BUS[0]<u+w and u<BUS[1]:u+=w;continue
        S_(u+.005,u+w-.005,-.135-rw*.135,-.01-rw*.135,.012-rw*.002,GR*.92,bev=.010,sub=1,hf=hr);u+=w
S=B();SAND=lin('8f8472')
def sheet(u0,u1,m0,m1,zz,hf):
    us=np.linspace(u0,u1,max(2,round((u1-u0)/.5)));V=[]
    for x,y in zip(us,us[1:]):V+=[(u,m,float(hf(u))+zz) for u,m in((x,m0),(y,m1),(y,m0),(x,m0),(x,m1),(y,m1))]
    V=np.array(V);S.tri(V,np.tile([0,0,1.],(len(V),1)),np.tile(np.r_[SAND,.55],(len(V),1)),V[:,:2]*[1,-1])
for a,b,m0,m1,dr,id_,_ in SG:sheet(a,b,.2,(m0+m1)/2+(.02 if id_ else 0),.010,hp)
sheet(A,BUS[0],-.285,.02,.003,hr);sheet(BUS[1],Z,-.285,.02,.003,hr)
# 弯到真的街上，切成几块，每块自己的原点
def wallao(u,m):  # 墙脚暗一点，写在顶点上
    o=np.ones_like(m)
    for a,b,m0,m1,dr,id_,_ in SG:
        if id_:k=(u>=a-1e-6)&(u<b);o[k]=(.55+.45*SM(((m0+m1)/2-m+.02)/.44))[k]
    return o
def shift(u,m):
    d=np.zeros_like(m)
    for a,b,m0,m1,dr,id_,_ in SG:
        k=(u>=a-1e-6)&(u<b);c=(m0+m1)/2;mw=m0+(m1-m0)*np.clip((u-a)/(b-a),0,1);d[k]+=((mw-c)*SM((m-(c-1.6 if c>4 else 2.1))/(1.4 if c>4 else .4)))[k]
    if SQ=='W':d+=.187*SM((u-80.5)/4.4)*SM((m-.35)/.8)*(1-SM((m-2.4)/1.4))
    return m+d
CH=np.linspace(A,Z,5);J=[]
for i in range(4):
    uc=(CH[i]+CH[i+1])/2;o,t=world(np.array([uc]),np.array([0.]));o,t=o[0],t[0];I=np.array([t[1],-t[0]]);y0=round(float(hp(uc)),3);nm=f'{SQ}{i+1}'
    for bld,fn in((G,'paving'),(G2,'far'),(S,'sand')):
        v,n,c,uv=(np.concatenate(getattr(bld,k)) for k in('v','n','c','uv'));cu=np.repeat(v[:,0].reshape(-1,3).mean(1),3);k=(cu>=CH[i])&(cu<(CH[i+1] if i<3 else 1e9))
        v,n,c,uv=v[k],n[k],c[k].copy(),uv[k];c[:,3]*=wallao(v[:,0],v[:,1]);w,tl=world(v[:,0],shift(v[:,0],v[:,1]));d=w-o;il=np.c_[tl[:,1],-tl[:,0]];nw=tl*n[:,:1]+il*n[:,1:2]
        np.savez(f'out/{fn}{nm}.npz',v=np.c_[d@t,d@I,v[:,2]-y0].astype('f'),n=np.c_[nw@t,nw@I,n[:,2]].astype('f'),c=c.astype('f'),uv=uv.astype('f'))
    print(nm,k.sum()//3);poly=[]
    J.append(dict(k=nm,O=[round(float(o[0]),4),y0,round(float(o[1]),4)],R=[round(float(x),6) for x in t],I=[round(float(x),6) for x in I]))
def edge(us,ms):return [[round(float(x),3) for x in w] for w in world(np.array(us),np.array(ms))[0]]
front=np.arange(A,Z+.01,2.);out=edge(front,np.full(len(front),-.27))+edge([Z],[-.27])
for a,b,m0,m1,dr,id_,_ in SG[::-1]:out+=edge([b,a],[m1,m0])
cut=[]
for a,b,m0,m1,dr,id_,_ in SG:
    n=max(1,round((b-a)/6))
    for i in range(n):
        x,y=a+(b-a)*i/n,a+(b-a)*(i+1)/n;uc=(x+y)/2;o,t=world(np.array([uc]),np.array([0.]));cut.append(dict(k='c',O=[float(o[0][0]),float(hp(uc)),float(o[0][1])],R=[float(v) for v in t[0]],I=[float(t[0][1]),float(-t[0][0])],a=-(y-x)/2,b=(y-x)/2,kerb=.26,back=-(max(m0,m1)+(.6 if id_ else .04)),flat=1))
json.dump(dict(frames=J,poly=out,cut=cut,trees=TR),open(f'side3{SQ}.json','w'));print('铺好 高',hp(A),hp(Z))
