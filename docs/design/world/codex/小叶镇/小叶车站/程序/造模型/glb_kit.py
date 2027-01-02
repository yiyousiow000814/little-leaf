# 出 glb 的共用部分（海边、小叶、绿洲……）：先有 M、col、np、math、re，再 exec 这一份。做旧、缝的记号、脚下的影子、窗光
def _vn(p,s):          # 平滑的随机深浅，-1 到 1
    q=p+[s*17.3,s*9.1];a=np.floor(q).astype(int);f=q-a;f=f*f*(3-2*f);H=lambda i,j:np.modf(np.abs(np.sin((a[:,0]+i)*127.1+(a[:,1]+j)*311.7+s*74.7)*43758.5453))[0]
    return ((H(0,0)*(1-f[:,0])+H(1,0)*f[:,0])*(1-f[:,1])+(H(0,1)*(1-f[:,0])+H(1,1)*f[:,0])*f[:,1])*2-1
def worn(k,L,a,gr,grey='#aaa78f'):          # 用久了的深浅：大块的慢，小块的轻，暗的地方偏灰。L = 切多细，a = 深浅多少，gr = 灰多少
    import ao as _a
    x=M[k];A=[np.asarray(q) for q in x.arrays()]
    if L:A=_a.split(A,L,.10)
    v,n,c=A[:3];f=np.abs(n);p=np.where((f[:,1]>.5)[:,None],v[:,[0,2]],np.where((f[:,0]>f[:,2])[:,None],v[:,[2,1]],v[:,[0,1]]));s=.55*_vn(p*.38,1)+.30*_vn(p*.95,2)+.25*_vn(p*2.3,3);t=np.clip(-s+.15*_vn(p*.2,4),0,1)[:,None]*gr
    lu=(c*[.3,.6,.1]).sum(1,keepdims=True);gc=col(grey);gc=gc/(gc*[.3,.6,.1]).sum();c=np.clip((c*(1-t)+gc*lu*t)*(1+a*s)[:,None],0,1);x.v,x.n,x.c,x.uv,x.kd=[v],[n],[c],[A[3]],[A[4]]
INROOM=False;WALLK=False;LAMPS=[];WINQ=[];WOUT=[]
g=open('/tmp/t/glb_out.py').read();g=g[g.index('from PIL import Image'):g.index("S_=lambda f")]
def rp(a,b):
    global g
    assert a in g,a;g=g.replace(a,b)
ROT=lambda q:np.stack([-q[:,2],q[:,1],q[:,0]],1);warp=lambda v:v
rp("if x.shade=='glass':cls[:]='glass'","if x.shade=='glass':cls[:]='glass'\n        if x.shade=='clear':cls[:]='glass_clear'\n        if x.shade=='leaf':cls[:]='leaf'")
rp("x.arrays()\n","x.arrays();v,n=[ROT(q) if WARP else q for q in(v,n)]\n")
rp("'lamp_paper':.6}","'lamp_paper':.6,'glass_clear':.08,'leaf':.85}");rp("mats.append(dict(name=q,","mats.append(dict(name=q,**(dict(alphaMode='BLEND',doubleSided=True) if q=='glass_clear' else dict(doubleSided=True) if q=='leaf' else {}),");rp("baseColorFactor=[1,1,1,1]","baseColorFactor=[1,1,1,.16 if q=='glass_clear' else 1]")
rp("def glb(name,ms,org=(0,0,0)):","FINE={}\ndef glb(name,ms,org=(0,0,0)):\n    global CELL;CELL=FINE.get(name,(1.1,.12))")
rp("        t=v.reshape(-1,3,3);f=np.einsum","        if x.shade in('trim','dots') and CELL and WARP:v,n,c,uv,kd=refine(ao.split2((v,n,c,uv,kd),*CELL))\n        t=v.reshape(-1,3,3);f=np.einsum")
rp("P=v[ix].astype('<f4');N=n[ix].astype('<f4');","P=v[ix].astype('<f4');N=n[ix].astype('<f4');c8[ix,3]=(ao.ao(P,N)*65535).astype('u2') if WARP and q not in('glass','glass_clear','leaf','lamp_paper') and 'tile' not in name and '瓦' not in name else 65535;L2=ao.lamps(P,N,LAMPS) if WARP else np.zeros((len(P),2),'<f4');L2[:,0]=np.clip(L2[:,0]+(0 if INROOM or not WARP or 'tile' in name or '瓦' in name else .62*ao.windows(P,N,WOUT)),0,1.5);")
JT=lambda k:np.where(np.isclose(k,.4321)|np.isclose(k,.2321),1.,np.where(np.isclose(k,.4331)|np.isclose(k,.2331),.8,0.))          # 缝的记号
rp("np.clip(c[s],0,1),u))","np.clip(c[s],0,1),u,JT(kd[s])))");rp("for i in range(4)]","for i in range(5)]");rp("v,n,c,u=G[q]","v,n,c,u,jt=G[q]");rp("(u*4000).round()]","(u*4000).round(),(jt*10).round()]");rp("np.zeros((len(P),2),'<f4');","np.zeros((len(P),2),'<f4');L2[:,1]=jt[ix]+(0 if not INROOM else np.where(jt[ix]>.5,1.-jt[ix],0)+.5*ao.windows(P,N,WINQ));")
rp("(U,'VEC2',5126,{})","(U,'VEC2',5126,{}),(L2,'VEC2',5126,{})");rp("COLOR_0=a[2]);","COLOR_0=a[2],TEXCOORD_1=a[4]);")
import ao
_ao0=ao.ao
def contact(P,N,R=.60):return ao._ao(ao._S,np.asarray(P,'f8'),np.asarray(N,'f8'),R,32)
FS=None;LDIR=None
def cast_(P,R=2.3):          # 家具在地上的柔影：光从有窗的那一边斜着进来
    P=np.asarray(P,'f8')
    if LDIR is None or not len(P):return np.zeros(len(P))
    n=14;i=np.arange(n)+.5;r=np.sqrt(i/n)*.11;t=i*2.399963;d=np.asarray(LDIR,float);u=np.cross(d,[0,1.,0]);u/=np.linalg.norm(u);w=np.cross(u,d);D=d+np.c_[r*np.cos(t)]*u+np.c_[r*np.sin(t)]*w;D/=np.linalg.norm(D,axis=1)[:,None]
    o=np.repeat((P+[0,.012,0])[:,None],n,1).reshape(-1,3);x=np.asarray(FS.run(o.astype('f4'),np.tile(D,(len(P),1)).astype('f4'),query='DISTANCE',dists=np.full(len(o),R,'f4'))).reshape(-1,n);return np.mean(np.clip(1.25-x/R,0,1)*(x<R-.001),1)
def ao2(P,N,*a):          # 脚下贴着地的暗：原来最暗只到 .42，桌椅像浮着；这里加一层近处的
    o=_ao0(P,N,*a);u=np.asarray(N)[:,1]>.9
    w=~u
    if w.any():q,m=np.asarray(P,'f8')[w],np.asarray(N,'f8')[w];cv=ao._run(ao._S,q+m*.006,m,.11)<.109;b_=(ao._run(ao._B,q+m*.01,-m,.03)<.029)&(not INROOM);o[w]=np.where(cv,np.maximum(o[w],.93),np.where(b_,1-(1-o[w])*.45,o[w]))          # 被线脚盖住的点不算暗，墙上才不会冒出一尖一尖的脏影
    if WALLK:x=o[w];o[w]=np.where(x<.06,.9,np.maximum(x,.70 if not INROOM else .64))          # 墙和天花：埋在别的东西里的点算亮，最暗也只到这里，屋角和线脚边不会有脏块
    if u.any():c=contact(np.asarray(P)[u],np.asarray(N)[u]);o[u]=np.minimum(o[u],(.20+.80*c**1.25) if INROOM else (.34+.66*c))*((1-.62*np.clip(cast_(np.asarray(P)[u]),0,1)) if INROOM else 1.)
    return o
ao.ao=ao2
def refine(A,lo=.075):          # 脚下的暗变化快的地方，地面自己切细
    if not(INROOM or FLOORK):return A
    cc_=contact;contact_=lambda P,N:cc_(P,N)*(1-.45*cast_(P)) if INROOM else cc_(P,N)
    for _ in range(3):
        v,n=A[0].reshape(-1,3,3),A[1].reshape(-1,3,3);e=np.linalg.norm(v[:,[1,2,0]]-v,axis=2).max(1);k=np.nonzero((n[:,:,1].min(1)>.9)&(e>lo))[0]
        if not len(k):break
        c=contact_(v[k].reshape(-1,3),n[k].reshape(-1,3)).reshape(-1,3);cc=contact_(v[k].mean(1),n[k].mean(1));g=np.maximum(c.max(1),cc)-np.minimum(c.min(1),cc);k=k[g>.07]
        if not len(k):break
        m=np.zeros(len(v),bool);m[k]=True;f=np.repeat(m,3);big=float(np.median(e[k]));p=ao.split([a[f] for a in A],max(lo,big*.5),.0);A=[np.concatenate([a[~f],q]) for a,q in zip(A,p)]
    return A
FLOORK=False
ao.SOFT=.55;WARP=True;exec(compile(g,'glb','exec'))
