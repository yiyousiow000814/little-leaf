# 云端城市的街：地面用真的路高，陡街两边是台阶走道、斜走道和扶手（/tmp/r/jie2/yun.json）
_s0=open('/tmp/t/chyun.py').read()
_s0=_s0.replace("    for i in range(K):g.box('stp'","    if '贴' in s['外观']['门前']['怎么走']:side_(E,g,z0,'ed','stp',.02);K=0\n    for i in range(K):g.box('stp'")
exec(_s0);CLR=CLR if CLR and CLR['keep'] else None

def side_(E,g,z0,m0,m1,top):              # 贴着墙脚往低的一边下去的台阶
    H=E['H'];e=1 if H(*g(3,.6,0)[:2])<H(*g(-3,.6,0)[:2]) else -1;K=0;g.box(m0,-1.0,-.1,-3,1.0,1.2,-.02)
    while K<24 and -.02-(K+1)*.17>H(*g(e*(1+K*.3+.3),.6,0)[:2])-z0+.05:K+=1
    for i in range(K):a,b=sorted((e*(1+i*.3),e*(1+(i+1)*.3)));g.box(m1,a,.0,-.02-(i+1)*.17-2,b,1.2,-.02-(i+1)*.17)
    if K>2:
        q=[(e*(-1),1.17,-.02),(e*1,1.17,-.02),(e*(1+K*.3),1.17,-K*.17-.02)]
        for u,v,z in q:g.cyl('po',(u,v,z),(u,v,z+.95),.035,6)
        for a,b in zip(q,q[1:]):g.cyl('po',(a[0],a[1],a[2]+.92),(b[0],b[1],b[2]+.92),.025,6)
import sys as _y;_y.path[:0]=['/tmp/r/jie2','/mnt/project-files/story/好走的地形/程序']
_D='/tmp/n2/云端城市/';_a=_y.argv;_y.argv=['x',_D,'/tmp/r/out_yun/spec_型号.json','/tmp/r/jie2/yun.json'];import jie,men;_y.argv=_a;import roadh,os.path as _p
JW=men.W;_LV={}
def GROUND2(R,ox,oy):
    b=R['box'];f='/tmp/t/_yunG.npy';Q=(int(b[0])-300,int(b[1])-300,int(b[2])+300,int(b[3])+300)
    if _p.exists(f):Z=np.load(f)
    else:Z=roadh.Ground(_D,Q,_D+'整图高度.png').Z;np.save(f,Z)
    from scipy.ndimage import map_coordinates as m,gaussian_filter as gf
    if not getattr(GROUND2,'x',0):                       # 地图外面：把边上的高度抹平
        a,c,d,e=int(b[0])-Q[0],int(b[1])-Q[1],int(b[2])-Q[0],int(b[3])-Q[1];w=np.ones(Z.shape);w[c+4:e-4,a+4:d-4]=0;w=gf(w[::4,::4],8);z=gf(Z[::4,::4],16,mode='nearest');up=lambda v:m(v,np.mgrid[0:Z.shape[0],0:Z.shape[1]]/4,order=1,mode='nearest');k=np.clip(up(w)*2-1,0,1);Z=Z*(1-k)+up(z)*k
    for r in JW:                                         # 整条做台阶的巷子：先挖低，再放台阶和右边的斜道
        if r['宽']<2.5 or ('左' in r and not r.get('中间斜道')):continue
        t,h,at,g_=frame(r)
        for w in r.get('全宽',[])+r.get('左',[])+r.get('右',[]):
            for q in np.arange(min(w['从'],w['到']),max(w['从'],w['到']),.5):
                for o in np.arange(-r['宽']/2-r['人行道宽']+.3,r['宽']/2+r['人行道宽'],.5):
                    x,y=at(q,o);i,j=int(round(y+oy-Q[1])),int(round(x+ox-Q[0]))
                    if 0<=i<Z.shape[0] and 0<=j<Z.shape[1]:Z[i,j]=min(Z[i,j],h(q)-1.6)
    for r in [dict(路=i,宽=q['宽'],人行道宽=q['人行道宽']) for i,q in enumerate(jie.Q) if q['宽']>=6 and len(q['线形'])>1]:   # 大路盖回来
        t,h,at,g_=frame(r)
        for q in np.arange(0,t[-1],.5):
            if not g_[min(len(g_)-1,int(q))]:continue
            for o in np.arange(-r['宽']/2-r['人行道宽'],r['宽']/2+r['人行道宽']+.1,.5):
                x,y=at(q,o);i,j=int(round(y+oy-Q[1])),int(round(x+ox-Q[0]))
                if 0<=i<Z.shape[0] and 0<=j<Z.shape[1]and Z[i,j]<h(q)-.5:Z[i,j]=h(q)
    def g(x,y):r=m(Z,[np.asarray(y)+oy-Q[1],np.asarray(x)+ox-Q[0]],order=1,mode='nearest');return r
    return g
def GROUND(im,b,f):                      # 图外面不是海，也是雪
    a=np.array(im);k=(np.abs(a.astype(int)-np.array([0x59,0xae,0xbd])).sum(-1)<12);a[k]=(0xa3,0xb5,0x7c);from PIL import Image;return Image.fromarray(a)
def zigs(E,r):
    ox,oy=P['org'];cyl=E['cyl'];w=.85
    for F in r['之字段']:
        for i,f in enumerate(F):
            A,M,B=[(p[0]-ox,p[1]-oy) for p in(f['下'],f['上'],f['平台到'])]
            if not E['ok'](*A,150):continue
            z0,z1=f['下'][2],f['上'][2];k=f['级数'];L=math.dist(A,M) or 1;dx,dy=(M[0]-A[0])/L,(M[1]-A[1])/L;at=lambda q,o:(A[0]+dx*q-dy*o,A[1]+dy*q+dx*o)
            for j in range(k):a,b=L*j/k,L*(j+1)/k;z=z0+(j+1)*.17+.1;slab(E,'tr',at,a,b,-w,w,z,z,z-1.6);None
            e=math.dist(A,B);slab(E,'tr',at,L,e+.9,-w,w,z1+.1,z1+.1,z1-2)
            for o in(-w+.05,w-.05):rail(E,at,[(L*v,z0+(z1-z0)*v+.1) for v in(0,.5,1)],o)
def frame(r):
    l,c,t,z,s,g=jie.runs(jie.Q[r['路']]);ox,oy=P['org'];X=np.interp(t,c,l[:,0])-ox;Y=np.interp(t,c,l[:,1])-oy
    k=np.ones(5)/5;sm=lambda a:np.convolve(np.r_[[a[0]]*2,a,[a[-1]]*2],k,'valid')
    dx,dy=np.gradient(sm(X)),np.gradient(sm(Y));n=np.hypot(dx,dy);dx/=n;dy/=n
    h=lambda q:float(np.interp(q,t,z))
    def at(q,o):x,y,a,b=[float(np.interp(q,t,v)) for v in(X,Y,dx,dy)];return x-b*o,y+a*o      # o 正的是右边（图上 y 往下）
    return t,h,at,g
_pre2=PRE
def PRE(E):
    ox,oy=P['org']
    for q in E['HS']:
        s=SP.get(str(q['id']))
        if s:q['z']=s['位置']['一楼地板海拔']-.5
    _pre2(E);m=E['mat'];NI=E['NIGHT']
    m('po','#6a5138',var=.12);m('po2','#8f7350',var=.1);m('wet','#d3c6aa','stone','#c6b89a',bw=1.1,rh=.7,mt=.02,mc='#a89b80',var=.1,rough=.9);m('grit','#cfc8b8',var=.12,rough=.95);m('tr','#c4bcab','stone','#b7ae9c',bw=.9,rh=.5,mt=.02,mc='#968d7c',var=.08);m('nose','#e6dcc4',var=.05)
def quad(E,m,a,b,c,d):                    # 只画一面：平的朝上
    u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)];n=u[0]*v[1]-u[1]*v[0];E['face'](m,[a,b,c,d] if n>=0 else [d,c,b,a])
def slab(E,m,at,q0,q1,o0,o1,z0,z1,b0):      # 走道的一块：上面、靠路的侧面、两头
    A,B,C_,D_=[at(*k) for k in((q0,o0),(q1,o0),(q1,o1),(q0,o1))];T=[(*A,z0),(*B,z1),(*C_,z1),(*D_,z0)];quad(E,m,*T)
    lo=lambda p,z:(p[0],p[1],z)
    for i in range(4):a,b=T[i],T[(i+1)%4];quad(E,'st',a,b,lo(b,b0),lo(a,b0))
def rail(E,at,L,o):                     # L=[(q,z)...]
    cyl=E['cyl'];prev=None
    for q,z in L:
        x,y=at(q,o);cyl('po',(x,y,z-.3),(x,y,z+1.02),.045,7);E['ball']('po2',(x,y,z+1.04),.065,.7,8)
        if prev:
            for h_,r_ in((.95,.032),(.55,.02)):cyl('po2',(prev[0],prev[1],prev[2]+h_),(x,y,z+h_),r_,6)
        prev=(x,y,z)
def street(E,r,near=95):
    t,h,at,g=frame(r);ok=E['ok'];half=r['宽']/2;fw=r['人行道宽'];big='左' in r;mid=r.get('中间斜道');ou=half+fw;half=.6 if mid else half;rp=0 if mid else 1.2
    if not any(ok(*at(q,0),near) for q in t[::8]):return
    dirt=[q for q,g_ in zip(t,g)]
    for q in t[:-1]:                    # 车道：雪化掉了，湿湿的石板；没有台阶的地方走道是一条斜的
        if not ok(*at(q,0),near) :continue
        q1=q+1
        if big:
            if mid and not any(min(w['从'],w['到'])-.5<=q<=max(w['从'],w['到']) for w in r['左']+r['右']):continue
            quad(E,'grit' if mid else 'wet',*[(*at(a,o),h(a)+.05) for a,o in((q,-half),(q1,-half),(q1,half),(q,half))])
            for sd,nm in((-1,'左'),(1,'右')):
                for a,b in(() if mid else ((half,half+1.2),(half+1.2,half+fw))):
                    slab(E,'grit',at,q,q1,sd*a,sd*b,h(q)+.12,h(q1)+.12,h(q)-.6)
    for sd,nm in((-1,'左'),(1,'右')) if big else((0,'全宽'),):
        for w in r[nm]:
            K0=.12 if big and not mid else .05;u=w['往'];F=w['段'];o0,o1=(sd*(half+rp),sd*ou) if big else(-half-fw,half+fw-1.0);K=[]
            for i,f in enumerate(F):
                q0=f[0]
                if ok(*at(q0,0),near):
                    for j in range(f[3]):
                        a=q0+u*j*.3;z=f[2]+.17*(j+1)+K0;b0=h(a)-(.8 if big else 2.4);slab(E,'tr',at,a,a+u*.3,o0,o1,z,z,b0)
                        A,B=at(a,o0),at(a,o1);A2,B2=at(a+u*.05,o0),at(a+u*.05,o1);quad(E,'nose',(*A,z+.006),(*B,z+.006),(*B2,z+.006),(*A2,z+.006))
                    top=f[2]+.17*f[3]+K0;e=F[i+1][0] if i+1<len(F) else w['到']
                    if abs(e-f[1])>.3:slab(E,'tr',at,f[1],e,o0,o1,top,top,h(f[1])-(.8 if big else 2.4))
                    K.append((q0+u*.05,f[2]+K0));K.append((f[1],top));
                    if (e-f[1])*u>2.6:K.append((e-u*1.0,top))
                    else:K.append((e-u*.9,top)) if (e-f[1])*u>1.9 else None
                    K.append(None)
            if not big:
                for q in np.arange(min(w['从'],w['到']),max(w['从'],w['到']),1.):
                    if ok(*at(q,0),near):e=min(q+1,max(w['从'],w['到']));slab(E,'grit',at,q,e,o1,o1+1.0,h(q)+.05,h(e)+.05,h(q)-2)
            ro=o0+sd*.06 if big else o1-.06;cur=[]
            for k in K:
                if k is None:rail(E,at,cur,ro);cur=[]
                else:cur.append(k)
def LVL(E):
    H=E['H'];fr=[(r,frame(r)) for r in JW if r['人行道宽']>0 or r['宽']>=3]
    PT=[(r,f,np.array([f[2](q,0) for q in f[0]])) for r,f in fr]
    def H2(x,y):
        z=H(x,y)
        for r,(t,h,at,g),pt in PT:
            d=np.hypot(pt[:,0]-x,pt[:,1]-y);i=int(d.argmin());half=r['宽']/2;fw=r['人行道宽']
            if d[i]>half+fw:continue
            q=float(t[i]);sd=1 if math.dist(at(q,1),(x,y))<math.dist(at(q,-1),(x,y)) else -1
            if '左' in r:
                mid=r.get('中间斜道')
                if d[i]<(.6 if mid else half):return h(q)+.05
                if mid or d[i]>half+1.2:
                    for w in r['左' if sd<0 else '右']:
                        if min(w['从'],w['到'])<=q<=max(w['从'],w['到']):return men.level(w,q,h)+(.05 if mid else .12)
                if mid:return z
                return h(q)+.12
            for w in r['全宽']:
                if min(w['从'],w['到'])<=q<=max(w['从'],w['到']):return h(q)+.05 if sd>0 and d[i]>half+fw-1 else men.level(w,q,h)+.05
        return z
    return H2
_th2=things
def things(E):
    H0=E['H'];H2=LVL(E);E['H']=H2;W0=dict(E['W'])
    for r in JW:
        if '左' in r and r['名字'] in E['W']:E['W'][r['名字']]=r['宽']+2*r['人行道宽']+.3      # 雪堆在走道外面
        elif r['名字'] in E['W']:E['W'][r['名字']]=r['宽']+2*r['人行道宽']+.3
    for r in JW:
        if r['宽']>=3:street(E,r)
        zigs(E,r)
    fo=E['folk'];E['folk']=lambda *a:None;_th2(E);E['folk']=fo;E['W'].update(W0)
    k=E['VW'].replace('夜','');v=CAMS.get(k)
    for n,q,o,c,h in (v or {}).get('人',[]):
        r=JW[[i for i,r in enumerate(JW) if r['路']==n][0]];t,hh,at,g=frame(r);x,y=at(q,o);E['person'](x,y,H2(x,y),random.uniform(-.6,.6)+(0),c,ear=random.randint(1,3),skin=random.choice(['sk1','sk2','sk3','sk4']),h=h)
