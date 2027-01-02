# 车站的细模型，给画图用：python3 stmesh.py -> st.npz
import sys;sys.path.insert(0,'/tmp/t/kitst');sys.argv=['x','/tmp/g','/tmp/t']
S=open('/tmp/t/kitst/sakura.py').read().split('# --- light and shade')[0]
S=S.replace("L, w = rng.uniform(.016, .025), rng.uniform(.010, .015)","L = rng.uniform(.018, .029); w = L * rng.uniform(.62, .80)").replace("count < 5200","count < 9000").replace("PINK[rng.integers(4)]","PINK2[rng.integers(4)]").replace("PINK = [","PINK2 = [col('#ffd3de'),col('#ffb7ca'),col('#ffe6ec'),col('#ffc4d4')]\nPINK = [")
import parts,types
_src=open('/tmp/t/kitst/parts.py').read().replace('g, b, dp = .0035, .006, .010','g, b, dp = .0075, .007, .012').replace('k = vary(c, .055)','k = vary(c, .045) * (1 if rng.random() < .72 else rng.choice([.90, .94, 1.05]))').replace('k * .93, .4, o','k * .66, .4, o').replace('c * .62, .2, (0, 1, 0)','c * .60, .2, (0, 1, 0)')
_a='    for i, s in ((0, -1), (-1, 1)):  # half-round gutters under both eaves\n'
assert _a in _src
_src=_src.replace(_a,_a+'        m.strip([[outer(x)[i], outer(x)[i] + vec(s * .10, -.07)] for x in (a, b)], c * .95, 0., [N[i:i+1].repeat(2, 0) if i >= 0 else N[-1:].repeat(2, 0)] * 2)\n        m.strip([[outer(x)[i], inner(x)[i]] for x in (a, b)], c * .9, 0., [[vec(s * 1., 0)] * 2] * 2)\n')
exec(compile(_src,'parts','exec'),parts.__dict__)
parts.STONE,parts.STONE2=parts.col('#ddd3c4'),parts.col('#cdc3b4');parts.YELLOW=parts.col('#f8d264')
S=S.replace('def _x','')
_e="    return float(np.interp(x, E[:, 0], E[:, 1]))"
assert _e in S;S=S.replace(_e,"    return 46.50 - O[1]          # 2026-12-31 起整站放平：轨顶 45.40，月台边 46.50").replace('FLOOR - .03','FLOOR')
parts.POST,parts.RAIL,parts.BOARD,parts.DECK=parts.col('#b5835c'),parts.col('#cc9a6a'),parts.col('#ecc99c'),parts.col('#d6b083')
for f in(parts.paving,parts.coping,parts.masonry,parts.railing,parts.barrel,parts.brace,parts.post,parts.bench,parts.lantern,parts.signboard,parts.clock):
    if f.__defaults__:
        D=[]
        for d in f.__defaults__:
            if isinstance(d,np.ndarray) if 'np' in globals() else hasattr(d,'shape'):
                for old,new in((OLD) if 'OLD' in globals() else ()):pass
            D.append(d)
import numpy as np
OLD={'#cdc1ab':parts.STONE,'#b7a993':parts.STONE2,'#a87a58':parts.POST,'#b98a62':parts.RAIL,'#d9b894':parts.BOARD,'#c09a70':parts.DECK}
def re_(d):
    if isinstance(d,np.ndarray) and d.shape==(3,):
        for k,v in OLD.items():
            for s in(1,1.05):
                if np.allclose(d,parts.col(k)*s):return v*s
    return d
for n in dir(parts):
    f=getattr(parts,n)
    if callable(f) and getattr(f,'__defaults__',None):f.__defaults__=tuple(re_(d) for d in f.__defaults__)
exec(compile(S,'sakura','exec'))
CREAM=col('#f8edda');TR=col('#d3a676');F0=FLOOR
def panel(m,a,b,out,h0,h1,c,kind,holes=(),t=0.):          # 一面墙，holes=(s0,s1,h0,h1)
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);d=(b-a)/L;o=np.array(out,float)
    P=lambda s,h,q=0.:(a[0]+d[0]*s+o[0]*(q+t),h,a[1]+d[1]*s+o[1]*(q+t))
    ss=sorted({0,L,*[v for q in holes for v in q[:2]]});hh=sorted({h0,h1,*[min(max(v,h0),h1) for q in holes for v in q[2:]]})
    for s0,s1 in zip(ss,ss[1:]):
        for u,v in zip(hh,hh[1:]):
            if v-u<1e-6 or any(q[0]<=s0+1e-6 and s1<=q[1]+1e-6 and q[2]<=u+1e-6 and v<=q[3]+1e-6 for q in holes):continue
            m.quad([P(s0,u),P(s1,u),P(s1,v),P(s0,v)],c,kind,(o[0],0,o[1]),grain=(d[0],0,d[1]))
    return P,(d[0],0,d[1])
def window(m,g,P,d,o,q,cols=3,rows=2,shelf=True):
    s0,s1,h0,h1=q;ax=(np.array(d),np.array([0,1.,0]),np.array([o[0],0,o[1]]))
    g.quad([P(s0,h0,-.14),P(s1,h0,-.14),P(s1,h1,-.14),P(s0,h1,-.14)],col('#8fa8bc'),0.,(o[0],0,o[1]))
    n3=np.array([o[0],0,o[1]])
    for s in(s0,s1):m.quad([P(s,h0,0),P(s,h1,0),P(s,h1,-.15),P(s,h0,-.15)],TR,1.,np.array(d)*(1 if s==s0 else -1))
    B=lambda sa,ha,sb,hb,w,k,q_:m.beam(P(sa,ha,q_),P(sb,hb,q_),w,k,vary(TR,.03),1.,.008,up=n3)
    e=.05
    for s in(s0,s1):B(s,h0-e,s,h1+e,.11,.10,.02)
    B(s0-.1,h1+e,s1+.1,h1+e,.13,.12,.03);B(s0-.12,h0-.03,s1+.12,h0-.03,.08,.24,.07)
    for i in range(1,cols):s=s0+(s1-s0)*i/cols;B(s,h0,s,h1,.05,.06,-.08)
    for i in range(1,rows):h=h0+(h1-h0)*i/rows;B(s0,h,s1,h,.045,.05,-.08)
def side(a,b,out,top,wins,doors=()):
    m,g=mesh('hall'),mesh('hall_glass','glass');H=[(*w[:2],F0+w[2],F0+w[3]) for w in wins]+[(*w[:2],F0-.3,F0+w[2]) for w in doors]
    low=lambda *q:0
    P,d=panel(m,a,b,out,F0-1.2,F0+.42,STONE2*.98,.2,[h for h in H],.05);panel(m,a,b,out,F0+.42,F0+1.18,BOARD*.93,1.3+.14,H,.02)
    P,d=panel(m,a,b,out,F0+1.18,F0+top,CREAM,0.,H);L=np.linalg.norm(np.array(b)-a);n3=np.array([out[0],0,out[1]])
    def bar(h,w,k):
        cuts=sorted([(q[0],q[1]) for q in H if q[2]<F0+h<q[3]]);s=0
        for x0,x1 in cuts+[(L,L)]:
            if x0-s>.05:m.beam(P(s,F0+h,.04),P(x0,F0+h,.04),w,k,vary(TR,.02),1.,.01,up=n3)
            s=x1
    bar(.45,.10,.12);bar(1.2,.11,.10);bar(top-.08,.16,.10)
    k=max(2,round(L/2.6))
    for i in range(k+1):
        s=np.clip(L*i/k,.08,L-.08)
        if any(q[0]-.15<s<q[1]+.15 for q in H):continue
        m.beam(P(s,F0+.42,.04),P(s,F0+top,.04),.16,.12,vary(POST,.03),1.,.012,up=n3)
    for q in H[:len(wins)]:window(m,g,P,d,out,q,3 if q[1]-q[0]>1.2 else 2)
    for q in H[len(wins):]:
        s0,s1,_,h=q
        for s in(s0,s1):m.beam(P(s,F0-.1,.03),P(s,h+.06,.03),.17,.20,vary(POST,.02),1.,.012,up=n3)
        m.beam(P(s0-.15,h+.08,.04),P(s1+.15,h+.08,.04),.2,.22,vary(POST,.02),1.,.012,up=n3)
zb,zf=-8.5,-18.5
B_=lambda c:(c-.75,c+.75,.9,2.45)
S_=lambda c:(c-.3,c+.3,1.5,2.3)
side((-13,zb),(-4,zb),(0,1),3.2,[S_(1.95),B_(6.45)]);side((4,zb),(13,zb),(0,1),3.2,[B_(2.55),S_(7.05)])
side((-13,zf),(-4,zf),(0,-1),3.2,[S_(1.95),B_(6.45)]);side((4,zf),(13,zf),(0,-1),3.2,[B_(2.55),B_(7.05)])
side((13,zf),(13,zb),(1,0),3.2,[B_(2.73),S_(6.25),S_(8.45)]);side((-13,zf),(-13,zb),(-1,0),3.2,[S_(2.73),S_(7.28)])
side((-4,-7),(4,-7),(0,1),4.2,[],[(2.4,5.6,2.7)]);side((-4,-20),(4,-20),(0,-1),4.2,[],[(2.4,5.6,2.7)])
for x,o in((-4,(-1,0)),(4,(1,0))):side((x,-8.5),(x,-7),o,4.2,[]);side((x,-20),(x,-18.5),o,4.2,[])
def gable(z0,z1,rise,h,at,o,ax):       # 圆顶底下的墙
    m=mesh('hall');z,y,_=arch(z0,z1,rise,20);
    for i in range(20):
        P=[(z[i],h),(z[i+1],h),(z[i+1],h+y[i+1]+.02),(z[i],h+y[i]+.02)]
        m.quad([(at,b,a) if ax=='x' else (a,b,at) for a,b in P],CREAM,0.,(o,0,0) if ax=='x' else (0,0,o))
    c=(z0+z1)/2;r=(z1-z0)*.17;g=mesh('hall_glass','glass');Q=[(c+r*math.cos(t),h+.45+r*math.sin(t)) for t in np.linspace(0,PI,15)];V=lambda a,b,q:(at+o*q,b,a) if ax=='x' else (a,b,at+o*q)
    for i in range(14):g.quad([V(c,h+.45,.03),V(*Q[i],.03),V(*Q[i+1],.03),V(c,h+.45,.03)],col('#8fa8bc'),0.,(o,0,0) if ax=='x' else (0,0,o))
    m.tube([V(a,b,.05) for a,b in Q],.055,TR,1.,8);m.tube([V(c-r-.1,h+.43,.05),V(c+r+.1,h+.43,.05)],.06,TR,1.,8)
    for t in(PI*.25,PI*.5,PI*.75):m.tube([V(c,h+.45,.05),V(c+r*math.cos(t),h+.45+r*math.sin(t),.05)],.028,TR,1.,6)
for x in(-13,13):gable(zf,zb,3.5,F0+3.2,x,1 if x>0 else -1,'x')
for z in(-20,-7):gable(-4,4,3.0,F0+4.2,z,1 if z>-10 else -1,'z')
mesh('hallfloor').quad([(-13,F0,zf),(-13,F0,zb),(13,F0,zb),(13,F0,zf)],STONE,.4,(0,1,0));mesh('hallfloor').quad([(-4,F0,-20),(-4,F0,-7),(4,F0,-7),(4,F0,-20)],STONE,.4,(0,1,0))
c=mesh('hallroof');barrel(c,-13,13,zf,zb,lambda x:F0+3.2,3.5,lap=.55,ends=.75,seam=.62);barrel(c,-20,-7,-4,4,lambda x:F0+4.2,3.0,lap=.5,ends=.7,seam=.62,along='z')
# 铁轨：道砟、枕木、轨
def ry(x):return 45.40-O[1]
m=mesh('track');X0,X1=-69.,76.
xs=np.linspace(X0,X1,38)
B=col('#c9bbaa')
prof=[(-2.9,-1.0),(-1.75,-.24),(1.75,-.24),(2.9,-1.0)]
PF=[(-2.9,-1.0)]+[(z,-.24) for z in np.linspace(-1.75,1.75,15)]+[(2.9,-1.0)];XB=np.linspace(X0,X1,round((X1-X0)/.25)+1)
for a,b in zip(XB,XB[1:]):          # 道砟的底：小格深浅不一，远看就是碎石
    for (p,h),(q,j) in zip(PF,PF[1:]):m.quad([(a,ry(a)+h,p),(a,ry(a)+j,q),(b,ry(b)+j,q),(b,ry(b)+h,p)],vary(B,.09)*.80,.2,unit((0,q-p,-(j-h))))
for i in range(int((X1-X0)/.62)):
    x=X0+i*.62;m.box((.25,.16,2.5),(x+rng.uniform(-.012,.012),ry(x)-.235,rng.uniform(-.015,.015)),vary(col('#a58a72'),.07),1.,.018,None,2,('-y',))
    if -70<x<70:
        for z in(-.7825,.7825):m.box((.17,.022,.30),(x,ry(x)-.146,z),IRON*.95,0.,.004);[m.box((.045,.045,.045),(x+e*.055,ry(x)-.125,z+s*.105),IRON*.8,0.,.008) for e in(-1,1) for s in(-1,1)]
for z in(-.7525,.7525):
    P=[(-.07,-.14),(-.07,-.125),(-.012,-.105),(-.012,-.045),(-.036,-.035),(-.036,-.006),(-.026,0),(.026,0),(.036,-.006),(.036,-.035),(.012,-.045),(.012,-.105),(.07,-.125),(.07,-.14)]
    for a,b in zip(xs,xs[1:]):
        for (p,h),(q,j) in zip(P,P[1:]):
            top=h>-.04 and j>-.04;m.quad([(a,ry(a)+h,z+p),(a,ry(a)+j,z+q),(b,ry(b)+j,z+q),(b,ry(b)+h,z+p)],col('#dfe3ea') if h==0 and j==0 else col('#a9a4a8') if top else col('#8a7468'),0.,unit((0,q-p,-(j-h))))
n=62000
for i in range(n):
    x=rng.uniform(-68,70) if 0 else rng.uniform(X0+.05,X1-.05);z=rng.uniform(-1.88,1.88);r=rng.uniform(.022,.048)
    if abs((x-X0)/.62-round((x-X0)/.62))*.62<.14 and abs(z)<1.24:continue
    if abs(abs(z)-.7525)<.09:continue
    m=mesh('stones%d'%min(8,1+int((x-X0)/(X1-X0)*8)))
    y=ry(x)-.225+rng.uniform(-.005,.03)-max(0,abs(z)-1.7)*.4;k=vary(B,.10)*rng.uniform(.86,1.07);a=rng.uniform(0,6.3);T=[(x+r*math.cos(a+t)*rng.uniform(.75,1.2),y+r*rng.uniform(-.1,.3),z+r*math.sin(a+t)*rng.uniform(.75,1.2)) for t in(0,1.6,3.1,4.7)];p=(x+rng.uniform(-.3,.3)*r,y+r*rng.uniform(.6,.95),z+rng.uniform(-.3,.3)*r)
    for j in range(4):
        q=np.array([p,T[(j+1)%4],T[j]]);N=np.cross(q[1]-q[0],q[2]-q[0]);N=unit(N*(1 if N[1]>0 else -1));m.tri(q,N,k,np.zeros((3,2)),0.)
out={}
for x in M.values():
    v,n_,c_,uv,kd=x.arrays();t=v.reshape(-1,3,3);f=np.einsum('ij,ij->i',np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),n_.reshape(-1,3,3).mean(1))<0;o=np.arange(len(v)).reshape(-1,3);o[f]=o[f][:,[0,2,1]];o=o.ravel()
    for k,a in(('v',v),('n',n_),('c',np.clip(c_,0,1)),('u',uv),('k',kd)):out[f'{x.name}|{x.shade}|{k}']=a[o].astype('f4')
np.savez('/tmp/t/st.npz',**out);json.dump({'glow':GLOW,'signs':SIGNS,'clocks':CLOCKS},open('/tmp/t/st.json','w'))
print(len(out)//5,sum(len(out[k]) for k in out if k.endswith('|v'))//3)
