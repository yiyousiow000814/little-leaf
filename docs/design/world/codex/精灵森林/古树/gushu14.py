from scipy.ndimage import distance_transform_edt,gaussian_filter,maximum_filter1d,minimum_filter1d
"""精灵古树定稿:一座树上的城:先长枝,再在每根枝上长自己的叶层。用法: gushu10.py <输出文件夹>。"""
import sys,time
sys.path.insert(0,'/tmp/c765/tools/town')
import numpy as np
from math import *
import bake_town as shared
from pathlib import Path
import topo,mesh,reg_land,reg_roads,elder_tree as E
from stream import Archive
from scipy.spatial import cKDTree
kind=4;OUT=5;out=Path(sys.argv[1])
D=Path('/tmp/map/docs/design/world/codex/精灵森林');shared.D=D;shared.M=D/'地图'
reg_land.setup(D,topo);reg_land.prepare(D,topo);reg_roads.prepare(D,topo)
import sylvan;sylvan.prepare()
g=np.random.default_rng(41+kind);C=np.array([2970.,3870.]);F=float(topo.z(*C))
def land(x,y):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));a,b,c,d=topo.bounds
    ins=(x>a)&(x<c)&(y>b)&(y<d);r=sylvan.outer(x.ravel(),y.ravel()).reshape(x.shape).copy()
    if ins.any():r[ins]=topo.ground(x[ins],y[ins])
    return r
# 木头
def tube(p,r,n,ph=0,color='94805f'):E._tube(np.asarray(p)+[C[0],C[1],0],r,n,ph,color)
def spline(P,n):
    from scipy.interpolate import PchipInterpolator,CubicSpline
    P=np.array(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.6)];return CubicSpline(s,P)(np.linspace(0,s[-1],n)),np.linspace(0,1,n)
def ground_root(a,R0,R1,n,bend):
    q=np.linspace(R1,R0,n);aa=a+bend*np.sin((q-R0)/(R1-R0)*3.1)*.5+bend*(q-R0)/(R1-R0)
    x,y=q*np.cos(aa),q*np.sin(aa);return np.column_stack([x,y,land(x+C[0],y+C[1])])
glow=mesh.Frame(key='ElderGlow')
def rw(n,st,sm=9):
    w=np.cumsum(g.normal(0,st,n));return np.convolve(np.pad(w,sm,mode='edge'),np.ones(2*sm+1)/(2*sm+1),'valid')

import shapely as sh,json
from scipy.ndimage import gaussian_filter1d
edge=sh.Polygon(np.array(json.load(open(D/'地图/古树.json'))['树冠的边'])-C);sh.prepare(edge)
# s=从东南方看过来的右边, t=朝向看的人, z=离地
S=np.array([.765,-.644]);T=np.array([.644,.765])
def W(p):
    p=np.asarray(p,float);return np.concatenate([p[...,:1]*S+p[...,1:2]*T,p[...,2:3]+F],-1)
# ---- 大枝:每根的粗细、长短、高低、方向都不同;整棵被海风推向右边
def axis(h):
    h=np.asarray(h,float);u=np.maximum(h,0)/600.;s=-30+150*u**1.7+26*np.sin(h/115.+.5);t=30*np.sin(h/170.)-10*u;return s[...,None]*S+t[...,None]*T
def base(h):return np.r_[axis(h)@S,axis(h)@T,h]
def limb(P,r,n=60,am=5.,col='8a7556',m=16):
    p,_=spline(P,n);L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum();w=np.stack([rw(n,am*L/1100,4) for _ in range(3)],1)
    w-=w[:1]*(1-np.linspace(0,1,n))[:,None]+w[-1:]*np.linspace(0,1,n)[:,None];p=p+w
    q=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r)*(1+.06*np.sin(np.arange(n)*.55+g.random()*6)+gaussian_filter1d(g.normal(0,.12,n),2))
    x_=np.linspace(0,1,n);q=q*(1.5*(1-x_)**.75+.2)*(.55+.45*np.clip(x_/.16,0,1));q[-3:]*=[.8,.55,.3];X=W(p);tube(X,q,m,g.random()*6,col);return X,q
LATER=[];NODE=[];g2=np.random.default_rng(77)
def taper(n,r0,r1,pw=.8):x=np.linspace(0,1,n);return (r1+(r0-r1)*(1-x)**pw)*(1+.45*np.exp(-x/.05))
def side(X,q,lv,num):
    # 侧枝比主枝细,根部接在主枝里,走远了变成细梢
    n=len(X)
    for j in np.sort(g2.uniform(.2,.9,num)):
        k=int(j*(n-1));d=X[min(k+2,n-1)]-X[max(k-2,0)];d/=np.linalg.norm(d)+1e-6;v=g2.normal(0,1,3);v-=d*(v@d);v/=np.linalg.norm(v)+1e-6;v[2]=abs(v[2])*.8+.12
        ln=min(q[k]*g2.uniform(6,11)+50,380);m=18;x=np.linspace(0,1,m)[:,None];e=X[k]+(d*.62+v*.75)*ln*x+np.array([0,0,1.])*ln*.22*x**2
        w=np.cumsum(g2.normal(0,ln*.012,(m,3)),0);e=e+w-w[:1];
        for _ in range(4):
            # 枝梢要藏在叶子里,不能戳到外面
            if min(local(e[-1],j_) for j_ in tree.query(e[-1],12)[1])<-.05 or e[-1,2]-F<700:break
            e=X[k]+(e-X[k])*.6
        else:continue
        rr=taper(m,q[k]*g2.uniform(.42,.62),max(1.2,q[k]*.05),.75);tube(e,rr,11 if lv==0 else 7,g2.random()*6,'857053');NODE.append(np.column_stack([e,rr])[3:])
        if lv<2 and q[k]>9:side(e,rr,lv+1,int(g2.integers(2,4)))
def big(P,r,**k):
    r=list(r);k.pop('col',None);X,q=limb(P,r,**k)
    NODE.append(np.column_stack([X,q]));LATER.append((X,q,int(5+len(X)/12)));return X
b=base
big([b(300),b(470),[175,-20,720],[215,-70,1010],[330,-110,1290],[300,-80,1560]],[120,112,84,60,42,20])
big([b(250),b(370),[-120,40,560],[-430,90,690],[-760,60,705],[-1010,130,660],[-1330,-40,590]],[84,86,72,56,42,30,14],n=80,am=7)
big([b(380),b(520),[10,90,760],[-190,140,900],[-240,60,1110],[-330,150,1250]],[66,64,54,44,32,16])
big([[165,-20,700],[330,-90,830],[640,-170,850],[900,-120,960],[1190,-230,930],[1470,-120,800]],[58,54,44,34,24,10],n=80,am=7)
big([b(330),b(450),[150,190,640],[90,470,790],[210,760,850],[150,1040,880]],[56,54,46,36,26,12])
big([[-150,130,880],[-330,330,960],[-560,560,960],[-700,760,1040]],[36,30,22,10])
big([b(260),b(380),[250,110,520],[470,330,600],[700,480,570],[960,760,640]],[56,56,46,36,28,12],am=7)
big([b(400),b(520),[40,-200,760],[-90,-520,880],[-60,-860,960],[-260,-1090,930]],[62,60,52,40,28,12])
big([[-80,-480,870],[-330,-640,820],[-690,-740,800],[-960,-800,760]],[38,32,22,10])
big([[215,-70,1000],[380,-330,1080],[640,-640,1090],[840,-930,1120]],[40,34,26,12])
# 断过的一根:断口粗,旁边又冲出两根新枝
big([b(300),b(420),[-60,150,540],[-190,290,600],[-270,350,625]],[44,48,42,37,33],n=36)
big([[-190,285,600],[-215,330,720],[-300,300,830],[-280,380,930]],[17,15,11,5],n=36);big([[-150,250,585],[-90,330,690],[-120,420,800]],[12,10,4],n=30)
# ---- 每根枝自己的叶层: s,t,高, 半径s,半径t, 半厚, 向外斜
PAD=[(330,-90,1570,500,470,270,0),(60,-330,1390,360,380,190,0),(-330,130,1270,430,400,200,-.05),(700,-120,1210,360,390,170,-.12),
 (-880,90,800,430,420,165,-.1),(-1290,-60,665,300,360,125,-.12),(1130,-240,1040,430,430,185,-.1),(1470,-130,860,230,330,115,-.1),
 (140,900,1010,430,400,150,0),(-680,740,1130,400,360,170,0),(900,690,780,430,400,150,-.1),(500,330,960,260,280,110,0),
 (-150,-930,1080,520,400,200,0),(-850,-790,890,470,420,170,0),(790,-900,1240,480,440,200,0),(-280,400,960,150,150,75,0)]
cl=[]  # 叶团: 中心, 半径, 压扁, 朝外方向, 拉长, 叶层号
def inside(p,r):
    q=sh.points(p[:,0],p[:,1]);return sh.contains(edge,q)&(sh.distance(edge.exterior,q)>r*.55)
def fill(k,s0,t0,z0,Rs,Rt,h,tilt,n,lo,hi,pw,sep):
    ph=g.uniform(0,tau,5);mine=[]
    a=g.uniform(0,tau,n);d=np.sqrt(g.random(n));rag=1+.16*np.sin(2*a+ph[0])+.13*np.sin(3*a+ph[1])+.1*np.sin(5*a+ph[2])
    s=s0+Rs*d*np.cos(a)*rag;t=t0+Rt*d*np.sin(a)*rag;r=lo+(hi-lo)*g.random(n)**pw
    hole=np.sin(s/115+ph[3])*np.sin(t/130+ph[4])+.5*np.sin((s-t)/83+ph[0])
    up=g.random(n)<.74;bump=.33*np.sin(s/150+ph[1])*np.cos(t/125+ph[2])
    z=z0+np.where(up,h*(1.25*np.sqrt(np.clip(1-d**2.4,0,1))-.35+bump),h*(-.35-.45*g.random(n)*(1-d)+.4*bump))-r*.4+tilt*np.hypot(s-s0*0,t)*0+tilt*Rs*d*np.cos(a)*np.sign(s0+1e-6)
    P=W(np.column_stack([s,t,z]));ok=(hole<.86)&inside(P,r)
    for i in np.flatnonzero(ok)[np.argsort(-r[ok]+g.uniform(0,.35*(hi-lo),ok.sum()))]:
        if any(np.linalg.norm((P[i]-m[0])*[1,1,1.5])<sep*(r[i]+m[1]) for m in mine):continue
        o=np.array([cos(a[i])*S[0]+sin(a[i])*T[0],cos(a[i])*S[1]+sin(a[i])*T[1]])
        mine.append((P[i],r[i],g.uniform(.5,.95),o,g.uniform(1.,1.6),k))
    cl.extend(mine)
for k,p in enumerate(PAD):fill(k,*p[:5],p[5]*1.16,p[6],1100,30,215,2.6,.6)
# 从天上看还露出地面的地方,从最近的枝再伸一片低的叶子去盖
def cover():
    xs=np.arange(-1450,1600,45.);X,Y=np.meshgrid(xs,xs);q=np.column_stack([X.ravel(),Y.ravel()]);p=sh.points(q);q=q[sh.contains(edge,p)&(sh.distance(edge.exterior,p)>70)]
    m=np.array([[*c[0][:2],c[1]*1.0] for c in cl]);d,_=0,0;bad=np.ones(len(q),bool)
    for i in range(0,len(q),500):bad[i:i+500]=((np.linalg.norm(q[i:i+500,None]-m[None,:,:2],axis=2)/m[None,:,2]).min(1)>1)
    return q[bad],len(q)
pc=np.array([W(p[:3]) for p in PAD]);extra=0
for it in range(400):
    q,n=cover()
    if len(q)<.006*n:break
    c=q[g.integers(len(q))];j=np.argmin(np.hypot(*(pc[:,:2]-c).T));z=pc[j,2]-F-g.uniform(60,260);z=max(z,520+.1*np.hypot(*c))
    fill(20+it,c@S,c@T,z,g.uniform(110,300),g.uniform(110,260),g.uniform(45,95),0,160,30,120,1.7,.6);extra+=1
print('clumps',len(cl),'extra',extra,'open',len(q)/n)

cc=np.array([c[0] for c in cl]);cr=np.array([c[1] for c in cl]);cs=np.array([c[2] for c in cl]);co=np.array([c[3] for c in cl]);ce=np.array([c[4] for c in cl])
tree=cKDTree(cc);unit,face=E._ball(2);E.canopy.clear();O3=np.array([C[0],C[1],0])
cols=np.array([[138,186,92],[152,192,90],[120,178,96],[164,196,90],[110,170,100]],float)
def local(p,i):
    d=p-cc[i];o=co[i];a=d[...,0]*o[0]+d[...,1]*o[1];b=-d[...,0]*o[1]+d[...,1]*o[0];z=d[...,2]+.22*a
    return np.sqrt((a/(cr[i]*ce[i]))**2+(b/cr[i])**2+(z/(cr[i]*cs[i]))**2)-1
def shape(u,i,k=1.):
    a=u[:,0]*cr[i]*ce[i]*k;b=u[:,1]*cr[i]*k;z=u[:,2]*cr[i]*cs[i]*k;z=np.where(z<0,z*.55,z)-.22*a;o=co[i];return cc[i]+np.column_stack([a*o[0]-b*o[1],a*o[1]+b*o[0],z])
top=cc[:,2].max()-F;nc=0
for i in range(len(cl)):
    r=cr[i];nb=[j for j in tree.query_ball_point(cc[i],r*1.6+185*1.6) if j!=i][:60]
    ax=g.normal(size=(7,3));ax*=np.array([2.2,2.9,4,5.5,7,9,11])[:,None]/np.linalg.norm(ax,axis=1)[:,None];ph=g.uniform(0,tau,7);wt=np.array([.13,.12,.1,.08,.06,.045,.04])
    sw=lambda u:1+np.sin(u@ax.T+ph)@wt
    def dep(p):return np.min([local(p,j) for j in nb],0) if nb else np.ones(len(p))
    col=cols[g.choice(5,p=[.4,.22,.2,.1,.08])]*.6+cols[0]*.4
    p=shape(unit*sw(unit)[:,None]*(1+g.normal(0,.03,(len(unit),1))),i,.78);d=dep(p);f=face[(d[face]>-.22).any(1)]
    lay=np.clip((cc[i,2]-F-560)/(top-560),0,1)
    def sky(p,n,d):
        # 上面有没有别的叶团压着
        return -.02+.17*lay+.34*(n[:,2]*.5+.5)+.27*np.clip((d+.14)/.5,0,1)-.13*np.tanh(((p[:,:2]@S)-250)/520)
    if len(f):
        n=E._smooth(p,face);E.canopy.append((p+O3,n,f,np.column_stack([np.tile(col*.85/255,(len(p),1)),np.clip(sky(p,n,d)-.13+g.normal(0,.07,len(p)),0,1)])))
    m=int(r*r*ce[i]*8.4/40);u=g.normal(size=(m,3));u/=np.linalg.norm(u,axis=1)[:,None];u=u[u[:,2]>-.8]
    k=g.uniform(.84,1.05,len(u))+.11*g.random(len(u))**5;q=shape(u*sw(u)[:,None],i);q=cc[i]+(q-cc[i])*k[:,None];d=dep(q);w=d>-.09;q,u,d=q[w],u[w],d[w];m=len(q)
    if not m:continue
    n=u*[1/ce[i],1,1/cs[i]];o=co[i];n=np.column_stack([n[:,0]*o[0]-n[:,1]*o[1],n[:,0]*o[1]+n[:,1]*o[0],n[:,2]]);n/=np.linalg.norm(n,axis=1)[:,None]
    al=n*[1,1,.2]*.7+g.normal(0,.6,(m,3))+[0,0,-.25];al/=np.linalg.norm(al,axis=1)[:,None];sd=np.cross(n+g.normal(0,.5,(m,3)),al);sd/=np.linalg.norm(sd,axis=1)[:,None]
    HC=np.array([4850-C[0],6150-C[1],400.]);see=((n*(HC-q+[0,0,F]))@np.ones(3))/np.linalg.norm(HC-q+[0,0,F],axis=1);w=(see>-.3)|(q[:,2]-F<760)
    q,u,d,n,al,sd=q[w],u[w],d[w],n[w],al[w],sd[w];m=len(q)
    if not m:continue
    sz=(4.6+.011*r)*g.uniform(.6,1.45,(m,1));j1=q+sd*sz*g.uniform(.3,1.1,(m,1));j2=q-sd*sz*g.uniform(.3,1.1,(m,1))+al*sz*g.uniform(-.8,.8,(m,1))
    v=np.stack([j1-al*sz*.8+sd*sz*.3,j1+al*sz,j1-al*sz*.3-sd*sz*.42,j2-al*sz*.8-sd*sz*.3,j2+al*sz,j2-al*sz*.3+sd*sz*.42],1)
    ln=n+g.normal(0,.24,(m,3));ln/=np.linalg.norm(ln,axis=1)[:,None];I=np.arange(m)[:,None]*6;sh_=np.clip(sky(q,ln,d)+g.normal(0,.05,m),0,1)
    E.canopy.append((v.reshape(-1,3)+O3,np.repeat(ln,6,0),np.concatenate([I+[0,1,2],I+[3,4,5]]),np.repeat(np.column_stack([col/255*g.uniform(.86,1.1,(m,1)),sh_]),6,0)));nc+=m
print('cards',nc)

# ==== 木头全部重来:树冠不变,前面试画的枝先拿掉
CROWN=(cc,cr,cs,cl);_CC,_CR,_CS,_CO,_CE=[np.array(v) for v in(cc,cr,cs,co,ce)];_CT=cKDTree(_CC);NEED=[False];_NU=len(unit)
def incr(p,lim=.04):
    # 这个点在不在叶团里面
    p=np.asarray(p,float);j=_CT.query_ball_point(p,360.)
    if not j:return False
    d=p-_CC[j];o=_CO[j];a=d[:,0]*o[:,0]+d[:,1]*o[:,1];b=-d[:,0]*o[:,1]+d[:,1]*o[:,0];z=d[:,2]+.22*a;z=np.where(z<0,z/.7,z);return bool((np.sqrt((a/(_CR[j]*_CE[j]))**2+(b/_CR[j])**2+(z/(_CR[j]*_CS[j]))**2)-1).min()<lim)
mesh.groups['ElderBark'].clear();NODE.clear();LATER.clear();g=np.random.default_rng(606)
rd=lambda f:json.load(open(D/'地图'/f))['features']
HOUSE=[]
for x in rd('房子.geojson'):
    c=np.array(x['geometry']['coordinates'][0]).mean(0)-C;HOUSE.append((x['properties'].get('id'),x['properties'].get('name'),c,x['properties'].get('floors',3),x['properties']['parts']))
ROAD=[(np.array(x['geometry']['coordinates'],float)-C,x['properties'].get('width',3.)) for x in rd('道路.geojson') if x['geometry']['type']=='LineString']
SPOT=[(x['properties']['name'],np.array(x['geometry']['coordinates'])-C) for x in rd('地标和店铺.geojson') if x['properties']['name']!='古树']
obs=[np.r_[h[2],15.] for h in HOUSE]+[np.r_[q,13.] for _,q in SPOT]
for l,w_ in ROAD:
    n=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];u=np.arange(0,n[-1],6.);obs+=[np.r_[np.interp(u_,n,l[:,0]),np.interp(u_,n,l[:,1]),w_/2+1.5] for u_ in u]
obs=np.array(obs);obs=obs[np.hypot(obs[:,0],obs[:,1])<620]
def patch(P,c,key='Props'):
    P=np.asarray(P);cc=np.array(mesh.rgb(c),float);E._strip(P+[C[0],C[1],0],cc,key)
def ringat(o,X,Y,r,z,n=14,s=1.):a=np.arange(n)*tau/n;return o+np.outer(np.cos(a)*r,X)+np.outer(np.sin(a)*r*s,Y)+[0,0,z]

def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def cyl(rho,ph,h):
    # ph:从东南方看过来,0 是右边,90 是正前面,180 是左边(度)
    a=np.radians(ph);c=axis(h);d=np.cos(a)[...,None]*S+np.sin(a)[...,None]*T;return np.concatenate([c+np.asarray(rho)[...,None]*d,(F+np.asarray(h))[...,None]],-1)
TUBE=[]  # 名字,中线,半径,级别
def smooth(p,k):return gaussian_filter1d(p,k,axis=0,mode='nearest')
def resamp(P,n):
    P=np.asarray(P,float);P,_=spline(P,max(n*2,60));L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.linspace(0,L[-1],n);return np.column_stack([np.interp(u,L,P[:,k]) for k in range(3)]),u
# ---- 六股主木:同一个方向旋上去,各自变成一根大枝
PRI={'C':(44,150,22,[1,14]),'B':(84,186,80,[2,0]),'H':(141,254,43,[4,3,5]),'D':(188,322,62,[6]),'G':(262,392,45,[10,9,8,7]),'E':(330,446,31,[13,11,12])}
LIMB={'B':([[-150,14,575],[-420,85,672],[-760,60,705],[-1010,130,660],[-1330,-40,590]],[70,50,35,21,4]),
 'C':([[-95,120,660],[-190,140,900],[-240,60,1110],[-330,150,1250]],[20,15,10,3]),
 'D':([[250,-80,640],[380,-100,790],[640,-170,850],[900,-120,960],[1190,-230,930],[1470,-120,800]],[56,46,35,24,14,3]),
 'G':([[290,160,560],[470,330,600],[700,480,585],[960,760,640]],[42,33,22,3]),
 'E':([[125,215,640],[90,470,790],[210,760,850],[150,1040,880]],[28,22,15,3]),
 'H':([[-15,-230,700],[-90,-520,880],[-60,-860,960],[-260,-1090,930]],[41,33,21,3])}
def phi(k,h):a,b=PRI[k][:2];return a+(b-a)*np.clip(np.asarray(h,float),0,480)/480.
A0={'B':106,'D':84,'G':60,'H':49,'E':37,'C':27};A1={'B':80,'D':62,'G':45,'H':43,'E':31,'C':22};RHO={'B':86,'D':98,'G':112,'H':128,'E':136,'C':150}
WOB={'B':(.05,95,0.),'D':(.07,80,1.),'G':(.09,70,2.3),'H':(.12,62,4.),'E':(.13,52,5.2),'C':(.16,46,.7)}
def aa(k,h):h=np.asarray(h,float);a,l,p=WOB[k];return (A0[k]+(A1[k]-A0[k])*np.clip((h-40)/420,0,1)**.8)*(1+a*np.sin(h/l+p))
def rho(k):return RHO[k]
R1={14:19,3:33,8:7,7:15,12:10};R2={0:8,5:30,9:12,11:21};RF={14:1.1,3:1.45,8:.7,7:.9,12:.7,0:.65,5:1.45,9:.8,11:1.05,1:.75,2:1.5,4:.95,6:1.35,10:1.1,13:.8}
old=json.load(open(D/'地图/古树.json'));HP=np.array([h[2] for h in HOUSE])
def pf(q):return np.hypot(*q.T),np.degrees(np.arctan2(q@T,q@S))
RD=np.concatenate([np.column_stack([np.interp(np.arange(0,n_[-1],2.),n_,l[:,0]),np.interp(np.arange(0,n_[-1],2.),n_,l[:,1])]) for l,_ in ROAD for n_ in [np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]]])
POOL=sh.Polygon([np.array(x['geometry']['coordinates'][0])-C for x in rd('地块.geojson') if x['properties'].get('name')=='萤光池'][0])
DIVE=[]
def wave(q,rad,h0,first):
    # 根上上下下:拱出来、钻进土里、再拱出来。碰到路的地方,要么高高拱过去,要么已经钻在土里
    n=len(q);L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];R=np.hypot(*q.T);near=np.linalg.norm(q[:,None]-RD[None],axis=2).min(1);x=np.flatnonzero(near<2.6)
    key={0.:h0};s_=0.;cr=[]
    for k in x:
        if not cr or L[k]-cr[-1][0]>22:cr.append([L[k],rad[k]])
    up=first;s_=g.uniform(30,46) if first else max(g.uniform(16,26),h0*2.)
    while s_<L[-1]-10:
        r_=float(np.interp(s_,L,rad));c=[w for w in cr if abs(w[0]-s_)<30]
        if c:
            s_=max(c[0][0],max(key)+14);r_=float(np.interp(s_,L,rad));big=r_>4.6;key[s_]=(r_+g.uniform(5.5,9)) if big else -(r_*1.12+.5);up=not big;cr=[w for w in cr if w[0]>s_+1]
        elif up:key[s_]=r_*g.uniform(.5,1.)+g.choice([0,g.uniform(1.5,5),g.uniform(5,13)],p=[.35,.4,.25])*min(1,r_/6);up=False
        else:key[s_]=-(r_*1.15+g.uniform(.4,1.6));up=True
        s_+=g.uniform(24,40)+r_*2.6
    key[L[-1]]=-(rad[-1]+2.5)
    from scipy.interpolate import PchipInterpolator
    k=np.array(sorted(key));z=PchipInterpolator(k,[key[a] for a in k])(L);dl=np.diff(L)*(.62 if not first else .9)
    for i in range(1,n):z[i]=max(z[i],z[i-1]-dl[i-1])
    for i in range(n-2,-1,-1):z[i]=max(z[i],z[i+1]-dl[i])
    return z,L
def ground(q):return land(q[:,0]+C[0],q[:,1]+C[1])
# ==== 树根重新长:沿着屋子和池子中间最宽的空走,根很粗、很长,一路慢慢变细,越远越往土里去
# 号:(方向, 树脚的半径, 长)
MAIN={14:(47,54,760),2:(71,37,560),3:(134,50,640),4:(152,30,470),6:(203,46,690),7:(236,43,600),10:(279,40,540),11:(316,48,680),13:(343,30,430),0:(88,20,360),5:(168,21,520),9:(261,17,300),8:(249,11,240),1:(36,13,330),12:(2,17,300)}
# 岔根:(从哪条, 从多远处分, 偏多少度, 粗是母根的几成, 长)
FORK={20:(14,.34,27,.6,380),21:(14,.55,-24,.7,250),22:(3,.3,-29,.62,330),23:(3,.52,25,.6,220),24:(6,.38,26,.68,340),25:(6,.36,-31,.42,240),26:(7,.46,-24,.6,260),27:(11,.33,-28,.58,330),28:(11,.58,25,.66,210),29:(2,.45,-25,.62,240),30:(10,.42,27,.55,250),31:(13,.5,24,.6,190),32:(4,.5,24,.6,190)}
# 每条根自己的样子:拱(在哪里拱起, 多宽, 离地多高) / 沉(钻进土里再出来) ;起伏大小
ARCH={14:[(.40,.085,17)],11:[(.33,.08,14)],6:[(.5,.075,12)],7:[(.62,.07,8)],3:[(.58,.06,9)],5:[(.35,.08,9)],1:[(.45,.09,7)],27:[(.4,.1,7)],24:[(.45,.1,7)]}
SINK={2:[(.55,.06)],10:[(.52,.07)],4:[(.6,.07)],13:[(.55,.07)],20:[(.55,.08)],14:[(.68,.05)],6:[(.75,.05)],0:[(.6,.08)],9:[(.62,.08)]}
UP={14:.16,2:.3,3:.1,4:.26,6:.2,7:.08,10:.24,11:.22,13:.14}
def shape(i,x,r,base):
    z=base.copy()
    for c,w,hh in ARCH.get(i,[]):b=np.exp(-((x-c)/w)**2);z=z*(1-b)+(r+hh)*b
    for c,w in SINK.get(i,[]):w=max(w,17./len(x));b=np.exp(-((x-c)/w)**2);z=z*(1-b)-1.12*r*b
    return z
_H=5.;_ax=np.arange(-1000,1001,_H);_X,_Y=np.meshgrid(_ax,_ax,indexing='ij');_Q=np.column_stack([_X.ravel(),_Y.ravel()]);_R,_A=pf(_Q);_D0=np.minimum(cKDTree(HP).query(_Q)[0]-7.5,sh.distance(sh.points(_Q),POOL)-3)
def _dir(a):b=np.radians(a);return np.array([np.cos(b)*S[0]+np.sin(b)*T[0],np.cos(b)*S[1]+np.sin(b)*T[1]])
_nb=[(i,j) for i in(-2,-1,0,1,2) for j in(-2,-1,0,1,2) if (i or j) and not(abs(i)==2 and abs(j)==2) and not(i%2==0 and j%2==0)]
def plan(p0,a_,r0,ln,wid,others):
    # 从 p0 往方向 a_ 走 ln 米,挑宽的地方走
    d=_D0.copy()
    for q,r in others:d=np.minimum(d,cKDTree(q).query(_Q)[0]-r-5)
    e=_Q-p0;f=e@_dir(a_);l=np.hypot(*e.T);m=(f>-12)&(l<ln*1.08)&(np.abs(e@_dir(a_+90))<25+l*np.sin(np.radians(wid)))&(d>3);x=np.clip(l/ln,0,1);need=r0*(1-x)**.8+4
    c=np.where(m,1+3*np.clip(need/np.maximum(d,1)-.8,0,6)**1.5,np.nan);idx=np.full(len(_Q),-1);k=np.flatnonzero(m);idx[k]=np.arange(len(k));n=len(_ax);r_=[];c_=[];v_=[]
    for i,j in _nb:
        ii,jj=k//n+i,k%n+j;g_=(ii>=0)&(ii<n)&(jj>=0)&(jj<n);t=idx[(ii*n+jj)[g_]];s=idx[k[g_]];h=t>=0;r_.append(s[h]);c_.append(t[h]);v_.append(np.hypot(i,j)*_H*(c[k[s[h]]]+c[k[t[h]]])/2)
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    G=coo_matrix((np.concatenate(v_),(np.concatenate(r_),np.concatenate(c_))),shape=(len(k),)*2).tocsr();s0=int(np.argmin(l[k]));ds,pr=dijkstra(G,indices=s0,return_predecessors=True);z=np.flatnonzero((l[k]>ln*.97)&np.isfinite(ds))
    if not len(z):z=np.array([np.argmax(np.where(np.isfinite(ds),l[k],-1))])
    t=int(z[np.argmin(ds[z]+.6*np.abs(_Q[k[z]]-p0)@np.abs(_dir(a_+90)))]);P=[]
    while t>=0:P.append(_Q[k[t]]);t=int(pr[t])
    P=np.array(P[::-1]);P[0]=p0;u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];uu=np.arange(0,u[-1],3.);P=np.column_stack([np.interp(uu,u,P[:,j]) for j in(0,1)]);P=smooth(P,14.);u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    cl=np.minimum(cKDTree(HP).query(P)[0]-7.5,sh.distance(sh.points(P),POOL)-3);x=u/u[-1];r=r0*(1-x)**.8*(1+.07*np.sin(u/37+a_))+1.2;r=np.minimum(r,np.maximum(cl,3.));r=np.minimum(gaussian_filter1d(r,7,mode='nearest'),np.maximum(cl,3.));return P,gaussian_filter1d(r,3,mode='nearest'),x
HP0=HP;_sp=[np.asarray(p_,float)[:2] for n_,p_ in SPOT if np.hypot(*np.asarray(p_,float)[:2])>140];HP1=np.vstack([HP]+[p_+np.array([[0,0],[8,0],[-8,0],[0,8],[0,-8]]) for p_ in _sp])
_DA=_D0;_DB=np.minimum(cKDTree(HP1).query(_Q)[0]-7.5,sh.distance(sh.points(_Q),POOL)-3)
def pick(i):
    global HP,_D0
    b=i in(2,6,7,11,24,25,26,27,28,29);HP=HP1 if b else HP0;_D0=_DB if b else _DA
ROOT={};_oth=[]
for i,(a_,r0,ln) in MAIN.items():
    pick(i)
    P,r,x=plan(_dir(a_)*150.,a_,r0,ln,15,_oth if r0>25 else []);u=x*ln;r=r*(1+.09*np.sin(u/(23+i%5*4)+i)+.06*np.sin(u/11+2*i));zz=shape(i,x,r,r*(.5-1.65*x**1.5)+UP.get(i,.2)*r*np.sin(u/(33+i%4*9)+i*1.7)*np.sin(pi*x));ROOT[i]=(np.column_stack([P,ground(P)+zz]),r,zz);_oth+=[(P[::4][k:k+1],r[::4][k]) for k in range(0,len(P[::4]),6)];print('大根',i,'长',round(ln),'到树心',round(float(np.hypot(*P[-1]))),'粗',r[[0,len(r)//5,2*len(r)//5,3*len(r)//5,4*len(r)//5]].round(),flush=True)
PAR={};SIDE=[]
# ---- 一笔到底:树干上的股顺着自己斜的方向离开树干,慢慢放平,流进地上的根。没有急弯,没有接缝
def onT(k,i,kind,h):
    # 在树干上的那一段
    h=np.asarray(h,float)
    if kind==0:return cyl(rho(k)+0*h,phi(k,h)+1.5*WOB[k][0]*40*np.sin(h/(WOB[k][1]*1.3)+WOB[k][2]),h),aa(k,h)
    if kind==2:
        x=ease((h-315)/140.);ro=(193+(i%4)*2+4*np.sin(h/60+i))*(1-x)+(rho(k)-14)*x;return cyl(ro,phi(k,h)+(7 if i%2 else -6)*(1-x),h),R2[i]*(1-.72*ease((h-180)/290.))*(1+.1*np.sin(h/37+i))
    return cyl(rho(k)+16-40*ease((h-130)/110.),phi(k,h)+(9,-10,4)[i%3],h),R1[i]*(1-.5*ease((h-130)/110.))
def sweep(i,k,kind):
    pick(i)
    p,rad,z=ROOT[i];Rp=np.hypot(*p[:,:2].T);Lp=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))];best=None;rg=np.random.default_rng(100+i);J=np.flatnonzero((Rp>(215 if Lp[-1]<200 else 260))&(Rp<440)&(Lp<.72*Lp[-1]))
    if not len(J):J=np.array([int(len(p)*.5)])
    x=np.linspace(0,1,70)[:,None];H=(2*x**3-3*x*x+1,x**3-2*x*x+x,-2*x**3+3*x*x,x**3-x*x)
    for q in range(2600):
        hd=rg.uniform(70,250);j=int(rg.choice(J));A,ra=onT(k,i,kind,np.array([hd,hd-3.]));tA=A[1]-A[0];tA/=np.linalg.norm(tA);B=p[j];tB=p[min(j+3,len(p)-1)]-p[j];tB[2]=-.03*np.hypot(*tB[:2]);tB/=np.linalg.norm(tB);c=np.linalg.norm(B-A[0]);m0,m1=rg.uniform(.45,1.7,2)*c;Q=H[0]*A[0]+H[1]*tA*m0+H[2]*B+H[3]*tB*m1
        d=np.gradient(Q,axis=0);sp=np.linalg.norm(d,axis=1);d/=sp[:,None];kp=np.linalg.norm(np.gradient(d,axis=0),axis=1)/sp;Ls=np.r_[0,np.cumsum((sp[1:]+sp[:-1])/2)];u=Ls/Ls[-1];r=rad[j]+(ra[0]-rad[j])*(1-u)**1.55;g_=ground(Q[:,:2]);lo=Q[:,2]-r*.8-g_
        c_=230*np.sort(kp)[-6:].mean()+.0006*Ls[-1];c_+=3*np.clip(-(Q[:,2]-g_-.12*r)/6,0,3).mean();c_+=.9*np.clip(np.diff(Q[:,2]),0,9).sum()
        dh=np.linalg.norm(Q[:,None,:2]-HP[None],axis=2)-r[:,None]*.95-6;c_+=.12*np.where(lo<9,np.clip(-dh.min(1),0,20),0).sum()/3
        for a_ in range(0,70,6):
            if lo[a_]<5:c_+=.03*max(0,r[a_]*.8+2-POOL.distance(sh.Point(*Q[a_,:2])))
        if best is None or c_<best[0]:best=(c_,hd,j,Q,r,1/max(kp.max(),1e-6),Ls[-1])
    c_,hd,j,Q,r,rb,Ln=best;print('流进根',i,k,'从高',round(hd),'到离树心',round(float(Rp[j])),'长',round(Ln),'最急处弯半径',round(rb),'分',round(c_,2))
    h=np.arange(hd,482 if kind!=1 else 240,4.)[1:];T1,r1=onT(k,i,kind,h)
    dh=np.linalg.norm(Q[:,None,:2]-HP[None],axis=2).min(1);lo=Q[:,2]-ground(Q[:,:2])-r*.8;r=np.where(lo<9,np.minimum(r,np.maximum(3.,(dh-6)/.95)),r);r=gaussian_filter1d(r,3,mode='nearest')
    P=np.vstack([p[:j:-1],Q[::-1],T1]);Rr=np.r_[rad[:j:-1],r[::-1],r1*np.ones(len(h))];lj=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];uu=np.arange(0,lj[-1],4.);P=np.column_stack([np.interp(uu,lj,P[:,c]) for c in range(3)]);Rr=np.interp(uu,lj,Rr);w0=P[0].copy();P=smooth(P,5.);P[0]=w0
    a=np.vstack([Q,p[j+1:]]);ROOT[i]=(a,np.r_[r,rad[j+1:]],a[:,2]-ground(a[:,:2]));return P,gaussian_filter1d(Rr,5,mode='nearest')
for k,(pg,pt_,a_,rs) in PRI.items():
    for j,i in enumerate(rs):
        out_=i in(11,9,0,5);P,Rr=sweep(i,k,0 if j==0 else 2 if out_ else 1);q=P
        if j==0:
            X,xr=LIMB[k];X=W(np.array(X,float));e,u=resamp(np.vstack([q[-14:-1:4],q[-1:],X]),150);st=np.argmin(np.linalg.norm(e-q[-1],axis=1));kx=[int(np.argmin(np.linalg.norm(e-x_,axis=1))) for x_ in X];rl=np.interp(np.arange(len(e)),[st]+kx,[a_]+xr);P=np.vstack([P,e[st+1:]]);Rr=np.r_[Rr,rl[st+1:]];NODE.append(np.column_stack([e,rl])[st:])
        k_=3.
        if j==0:P0_=P.copy();c_=ease((np.arange(len(P))-(len(q)-26))/12.)*ease(((len(q)+34)-np.arange(len(P)))/14.);P=P*(1-c_[:,None])+smooth(P,9.)*c_[:,None]
        P=smooth(P,k_);Rr=gaussian_filter1d(Rr,3);TUBE.append(((k if j==0 else 'o' if out_ else 'r')+str(i),P,Rr,0 if j==0 else 1))
for i,(j,f,da,k_,ln) in FORK.items():
    pick(i)
    Pj,rj,zj=ROOT[j];Rj_=np.hypot(*Pj[:,:2].T);m=int(np.argmax(Rj_>150+f*(Rj_[-1]-150)));_oth=[v for v in _oth];d=Pj[min(m+4,len(Pj)-1),:2]-Pj[m-4,:2];a0=np.degrees(np.arctan2(d@T[:2],d@S[:2]));o=[(q,r) for q,r in _oth if np.hypot(*(q[0]-Pj[m,:2]))>70];P,r,x=plan(Pj[m,:2].copy(),a0+da,rj[m]*k_*1.05,ln,24,o);r=np.minimum(r,rj[m]*k_*1.05);z0=zj[m]-.12*rj[m];zz=z0*np.exp(-x*6)+(1-np.exp(-x*6))*shape(i,x,r,r*(.3-1.5*x**1.4)+.25*r*np.sin(x*9+i)*(1-x));lp=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];lj=np.r_[0,np.cumsum(np.hypot(*np.diff(Pj[m:,:2],axis=0).T))];Ls_=min(5.2*rj[m],.55*lp[-1],.8*lj[-1]);e_=ease(lp/Ls_);par=np.column_stack([np.interp(lp,lj,Pj[m:,c]) for c in(0,1)]);zp_=np.interp(lp,lj,zj[m:]-.12*rj[m:]);rq=np.interp(lp,lj,rj[m:])
    P=par*(1-e_[:,None])+P*e_[:,None];zz=zp_*(1-e_)+zz*e_;r=.84*rq*(1-e_)+r*e_;r=np.minimum(r,np.maximum(np.linalg.norm(P[:,None]-HP[None],axis=2).min(1)-7,2.5))
    a0_=m
    while a0_>3 and np.hypot(*(Pj[a0_,:2]-Pj[m,:2]))<1.3*rj[m]:a0_-=1
    y=np.linspace(0,1,m-a0_)[:,None];Pp=Pj[a0_:m].copy();Pp[:,2]-=.12*rj[a0_:m];rp=(.5+.5*y[:,0])*r[0];P3=np.vstack([Pp,np.column_stack([P,ground(P)+zz])]);r3=np.r_[rp,r];P3=smooth(P3,4.);r3=gaussian_filter1d(r3,3,mode='nearest');ROOT[i]=(P3,r3,P3[:,2]-ground(P3[:,:2]));r=r3;P=P3[:,:2];PAR[i]=j;_oth+=[(P[::4][k:k+1],r[::4][k]) for k in range(0,len(P[::4]),6)];print('岔根',i,'从',j,'粗',r[[0,len(r)//2]].round())

# 从大根侧面钻出来的小根,粗细长短都不一样,弯着进土里
_g=np.random.default_rng(8)
for i,(P,r,z) in list(ROOT.items()):
    L_=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];s_=_g.uniform(90,150)
    while s_<.8*L_[-1]:
        k=int(np.searchsorted(L_,s_))
        if not -.35*r[k]<z[k]<.9*r[k] or np.hypot(*P[k,:2])<190:s_+=9;continue
        sg=_g.choice([-1,1]);d=P[min(k+3,len(P)-1),:2]-P[k-3,:2];d/=np.hypot(*d);n=np.array([-d[1],d[0]])*sg;rr=min(max(r[k]*_g.choice([.12,.17,.24,.34],p=[.35,.3,.22,.13]),1.1),9);ln=rr*_g.uniform(9,17)+12+.75*r[k];t=np.linspace(0,1,34);b=_g.uniform(.5,1.1);w_=_g.uniform(-.5,.5)
        a=b*(1-.55*t)+w_*np.sin(t*4);D=np.cos(a)[:,None]*d+np.sin(a)[:,None]*n;q=P[k,:2]+n*r[k]*.25+np.r_[[[0,0]],np.cumsum(D[1:]*ln/33,axis=0)];R_=rr*(1-t)**.8+.25;z0=z[k]+r[k]*_g.uniform(-.25,.3);zz=np.maximum(z0*np.exp(-t*ln/max(r[k]*.75,4)),0)+R_*(.35-1.7*t**1.3)+.35*R_*np.sin(t*9+k)*(1-t)
        if HP.size and np.linalg.norm(q[:,None]-HP[None],axis=2).min()>rr+6.5 and POOL.distance(sh.Point(*q[-1]))>4:SIDE.append((np.column_stack([q,ground(q)+zz]),R_))
        s_+=_g.uniform(22,85)
print('小根',len(SIDE))
for i,j in PAR.items():TUBE.append(('r'+str(i),ROOT[i][0].copy(),ROOT[i][1].copy(),1))
for q_,r_ in SIDE:TUBE.append(('s',q_,r_,2))
HP=HP0
# 中间一根,往上变成最高的那枝
h=np.linspace(-15,560,90);cp=np.column_stack([axis(h),F+h]);cr_=54+54*ease((h-28)/80.)-32*ease((h-400)/160.);X=W(np.array([[172,-20,720],[215,-70,1010],[330,-110,1290],[300,-80,1560]],float));e,u=resamp(np.vstack([cp[-12::5],X]),110);st=np.argmin(np.linalg.norm(e-cp[-1],axis=1));kx=[int(np.argmin(np.linalg.norm(e-x_,axis=1))) for x_ in X]
P=np.vstack([cp,e[st+1:]]);Rr=np.r_[cr_,np.interp(np.arange(len(e)),[st]+kx,[cr_[-1],62,46,26,4])[st+1:]];TUBE.append(('A',smooth(P,3),gaussian_filter1d(Rr,3),0));NODE.append(np.column_stack([P,Rr])[95:])
# 大枝再分的几根,都从母枝里出来
def fork(k,j,pts,r1):
    T_=[t for t in TUBE if t[0].startswith(k)][0];X=W(np.array(pts,float));a=np.argmin(np.linalg.norm(T_[1]-W(np.array([j],float))[0],axis=1));d=T_[1][a]-T_[1][a-6];e,u=resamp(np.vstack([T_[1][a-6],T_[1][a]+d*.4,X]),70);r_=np.interp(np.linspace(0,1,70),np.linspace(0,1,len(r1)+1),[T_[2][a]*.72]+r1);TUBE.append((k+'x',e,r_,1));NODE.append(np.column_stack([e,r_])[10:])
fork('C',[-190,140,900],[[-330,330,960],[-560,560,960],[-700,760,1040]],[26,17,3]);fork('H',[-90,-520,880],[[-330,-640,820],[-690,-740,800],[-960,-800,760]],[27,17,3]);fork('A',[215,-70,1010],[[380,-330,1080],[640,-640,1090],[840,-930,1120]],[29,18,3]);fork('E',[90,470,790],[[330,640,760],[560,760,790],[820,860,800]],[20,12,3])
# 次一级:躺在两股主木中间的沟里,跟着同一个方向走,两头都收进去
for k,k2,h0,h1,a_ in(('C','B',180,470,7),('B','H',150,470,15),('E','C',105,432,32),('H','D',210,440,9),('D','G',120,455,26),('G','E',150,400,12)):
    h=np.linspace(h0,h1,90);x=np.linspace(0,1,90);d=(phi(k2,h)-phi(k,h))%360;ph=phi(k,h)+d*(A0[k]/(A0[k]+A0[k2]))+3*np.sin(x*5);TUBE.append((k+k2,cyl(48+96*np.sin(pi*x)**.5,ph,h),a_*(.1+.9*np.sin(pi*np.clip(x,0,1))**.8),1))
SMALL=[]
for l in old['小树根']:
    a=np.array(l,float);q=a[:,:2]-C;w=a[:,2]/2
    if np.hypot(*q[0])<134 or len(q)<5:continue
    n=len(q)*4;u=np.linspace(0,len(q)-1,n);q=smooth(np.column_stack([np.interp(u,np.arange(len(q)),q[:,k]) for k in(0,1)]),2);w=np.interp(u,np.arange(len(w)),w)*1.15;b=min(((np.linalg.norm(P[:,:2]-q[0],axis=1)-Rr).min(),j) for j,(P,Rr,z) in ROOT.items())
    if b[0]>12:continue
    b=b[1];P,Rr,z=ROOT[b];k=np.argmin(np.linalg.norm(P[:,:2]-q[0],axis=1))
    x_=np.linalg.norm(q-q[0],axis=1);q=q+(P[k,:2]-q[0])*np.exp(-(x_/14)**2)[:,None]
    w=np.minimum(w,np.maximum(.5,np.linalg.norm(q[:,None]-HP[None],axis=2).min(1)-6.8));w=np.minimum(w,Rr[k]*.62)
    if len(q)<8:continue
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];x_=L/L[-1];z0=min(z[k],1.);zz=z0*np.exp(-L/10)+(1-np.exp(-L/10))*(-.05*w-1.1*w*x_**1.2+.13*w*np.sin(L/11+q[0,0]));TUBE.append(('s',smooth(np.column_stack([q,ground(q)+zz]),2),w,2));SMALL.append((q,w,zz))
print('tubes',len(TUBE))
bt=[(n,P,R_) for n,P,R_,_ in TUBE if n!='s']
for kk,(n,P,R_,lv) in enumerate(TUBE):
    if n!='s':
        e=P[0];z=e[2]-ground(P[:1,:2])[0]+R_[0]
        if z>0 and np.hypot(*e[:2])>130:print('尖露出来',n,z)
        continue
    # 起点放回母根的中间
    dd=[(np.linalg.norm(Q-P[0],axis=1)-r_).min() for _,Q,r_ in bt];j=int(np.argmin(dd));Q,r_=bt[j][1:];a=int(np.argmin(np.linalg.norm(Q-P[0],axis=1)));x_=np.linalg.norm(P-P[0],axis=1);P+=(Q[a]-P[0])*np.exp(-(x_/22)**2)[:,None];R_[:]=np.minimum(R_,max(r_[a]*.65,.6))
    st=np.abs(np.diff(P[:,2]))/np.maximum(np.hypot(*np.diff(P[:,:2],axis=0).T),.1);z=P[-1,2]-ground(P[-1:,:2])[0]+R_[-1]
    if st.max()>.9 or z>0 or dd[j]>3:print('小根',kk,'陡',round(float(st.max()),2),'尾',round(float(z),1),'头离',round(float(dd[j]),1),(P[0,:2]+C).round(),(P[-1,:2]+C).round())
# 母根已经离地的地方,不再从半空拉小根下来
_s=[t for t in TUBE if t[0]=='s'];_k=[t[1][0,2]-ground(t[1][:1,:2])[0]<13 for t in _s];print('去掉半空的小根',len(_k)-sum(_k),'/',len(_k));SMALL=[a for a,k in zip(SMALL,_k) if k];_d={id(t) for t,k in zip(_s,_k) if not k}|{id(t) for t in _s if np.abs(np.diff(t[1][:,2])/np.maximum(np.hypot(*np.diff(t[1][:,:2],axis=0).T),.1)).max()>1.3};TUBE[:]=[t for t in TUBE if id(t) not in _d]
a_=[t for t in TUBE if t[0]=='A'][0];tt=np.linspace(0,tau,24)
_ring=[np.column_stack([a_[1][0,0]+r_*np.cos(tt),a_[1][0,1]+r_*np.sin(tt)]) for r_ in(0,54,75)];print('主干底',a_[1][:3].round(),'地面',[ (float(ground(q).min().round(1)),float(ground(q).max().round(1))) for q in _ring])
# ---- 每个方向、每个高度,木头最外面到哪里
NT,NH=360,160;ENV=np.zeros((NT,NH))
for nm,p,r_,lv in TUBE:
    if nm[0]=='o':continue
    h=p[:,2]-F;m=(h>-5)&(h<630)&(r_>2);k=np.flatnonzero(m)
    if len(k)<2:continue
    u=np.linspace(k[0],k[-1],len(k)*4);q=np.column_stack([np.interp(u,np.arange(len(p)),p[:,j]) for j in range(3)]);rr=np.interp(u,np.arange(len(p)),r_);h=q[:,2]-F;d=q[:,:2]-axis(h);R=np.hypot(*d.T);A_=np.degrees(np.arctan2(d@T,d@S))
    H_=np.arange(NH)*4.
    for a,R_,h_,w_ in zip(A_,R,h,rr):
        J=np.flatnonzero(np.abs(H_-h_)<w_);
        if R_>330 or not len(J):continue
        rs=np.sqrt(w_**2-(H_[J]-h_)**2);da=np.arange(-90,91,1.)
        # 圆在这个方向上最远到哪里
        c=R_*np.cos(np.radians(da));sn=R_*np.sin(np.radians(da));v=np.where(rs[:,None]>np.abs(sn),c+np.sqrt(np.maximum(0,rs[:,None]**2-sn**2)),0);I=(int(round(a))+da.astype(int))%NT;ix=np.ix_(I,J);ENV[ix]=np.maximum(ENV[ix],v.T)
def env(ph,h):
    i=np.asarray(ph)%360;j=np.clip(np.asarray(h)/4.,0,NH-1.01);a=i.astype(int);b=j.astype(int);fa,fb=i-a,j-b;E0=lambda x,y:ENV[x%360,np.minimum(y,NH-1)];return (E0(a,b)*(1-fa)+E0(a+1,b)*fa)*(1-fb)+(E0(a,b+1)*(1-fa)+E0(a+1,b+1)*fa)*fb
ENV2=np.zeros((360,160))
GRID=[]
def nz(sh_,sg):
    a=gaussian_filter(g.normal(size=sh_),sg,mode=('nearest','wrap'));return a/(a.std()+1e-9)
def bark(nm,p,rad,lv):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];hi=nm!='b' and nm!='s';ds=3.4 if hi else 2.6;u=np.linspace(0,L[-1],max(int(L[-1]/ds),8));p=np.column_stack([np.interp(u,L,p[:,k]) for k in range(3)]);rad=np.interp(u,L,rad);p=gaussian_filter1d(p,1.5,axis=0,mode='nearest')
    n=int(np.clip(tau*np.percentile(rad,92)/(2.3 if hi else 1.2),14,150));m=len(u);d=np.gradient(p,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-3);A=np.cross(d[0],[0,0,1.]) if abs(d[0,2])<.9 else np.array([1.,0,0]);As=[]
    for v in d:A=A-v*(A@v);A=A/np.linalg.norm(A);As.append(A)
    A=np.array(As);B=np.cross(d,A);t=np.arange(n)*tau/n;x=u[:,None];big_=np.percentile(rad,92)
    # 几条筋:各自宽窄不同,慢慢拧,中间夹成深沟,有的并在一起,有的分开
    nl=int(np.clip(round(3+big_/8),3,12));ws_=np.exp(g.normal(0,.75,nl));ws_=np.maximum(ws_/ws_.sum(),.03);ws_=ws_/ws_.sum()*tau;cs0=np.cumsum(ws_)-ws_/2;hs_=np.clip(.62+.5*np.sqrt(ws_/ws_.max())+g.normal(0,.09,nl),.5,1.12);c=np.sort(g.random(nl)*tau);sec=np.full((m,n),0.);
    W0=tau/nl;best=np.full((m,n),-9.);
    for j in range(nl):
        W0=ws_[j];cj=cs0[j]+.0021*x*(45/max(big_,12))**.4+.22*np.sin(x/g.uniform(70,130)+g.random()*6)*min(1,W0/.6);wj=W0*g.uniform(.6,.85)*(1+.25*np.sin(x/g.uniform(60,120)+j));dj=(t-cj+pi)%tau-pi;hj=hs_[j]*(1+.18*np.sin(x/g.uniform(50,100)+j*2));best=np.maximum(best,hj*(1-(np.abs(dj)/wj)**1.7))
    f0=nz((m,n),(24,max(.8,n/95)));sec=np.clip(best+.16*np.clip(f0,-1.6,1.6)*(big_>14),-.4,1.15);amp=(.29 if hi else .2)*(1 if nm[0]=='o' or lv else .8)
    # 树皮的裂纹,顺着木头拉长
    f1=nz((m,n),(17 if hi else 11,max(.9,n/60)));f2=nz((m,n),(30,n/16));crack=np.exp(-(f1/.33)**2);R=rad[:,None]*(1-amp*.62+amp*sec+.05*np.clip(f2,-2,2))
    R+=np.minimum(rad[:,None]*.065,2.3)*(np.clip(f1,-1.6,1.6)*.6-crack*.9)
    dark=np.zeros((m,n))
    for q in range(int(L[-1]/(70 if hi else 45)*g.uniform(.6,1.2))):
        # 节疤:鼓起一圈,中间凹
        a=g.random()*tau;l=g.uniform(.06,.94)*L[-1];rk=np.interp(l,u,rad);w=np.clip(rk*g.uniform(.16,.32),.7,9);dd=np.hypot((x-l)/(w*1.5),((t-a+pi)%tau-pi)*rk/w);R+=w*(.62*np.exp(-(dd/1.0)**2)-.85*np.exp(-(dd/.42)**2));dark+=.8*np.exp(-(dd/.42)**2)
    R=np.maximum(R,rad[:,None]*.45);G_=p[:,None]+R[:,:,None]*(np.cos(t)[None,:,None]*A[:,None]+np.sin(t)[None,:,None]*B[:,None])
    if nm[0] not in 'sb' and nm not in('oL','of') and nm[-1]!='x':
        gz=p[:,2]-ground(p[:,:2]);hf=np.hypot(d[:,0],d[:,1]);pr=np.hypot(p[:,0],p[:,1]);f=1+(np.clip((gz+4)/np.maximum(rad,.5),1,3.2)-1)*ease((95-(p[:,2]-F))/60)*ease((pr-108)/40)*ease(hf/.6)
        dz=G_[:,:,2]-p[:,None,2];G_[:,:,2]=p[:,None,2]+np.where(dz<0,dz*f[:,None],dz)
        # 根背走了很久,磨平了
        W2=np.clip(rad*.5,1.3,4.2)*.5+.7;zt=p[:,2]+.86*rad;lat=np.hypot(G_[:,:,0]-p[:,None,0],G_[:,:,1]-p[:,None,1]);fl=(dz>0)&(lat<W2[:,None])&(hf>.75)[:,None]&(pr>120)[:,None];G_[:,:,2]=np.where(fl,zt[:,None],G_[:,:,2])
    if nm[0] not in 'sbo' :
        q_=G_.reshape(-1,3);hh=q_[:,2]-F;qq=q_[:,:2]-axis(hh);r2=np.hypot(*qq.T);aa=np.degrees(np.arctan2(qq@T,qq@S))%360;mm=(hh>-2)&(hh<636)&(r2<330);np.maximum.at(ENV2,(aa[mm].astype(int)%360,np.round(np.maximum(hh[mm],0)/4).astype(int).clip(0,159)),r2[mm])
    du=np.gradient(G_,axis=0);dv=np.roll(G_,-1,1)-np.roll(G_,1,1);N_=np.cross(dv,du);N_/=np.maximum(np.linalg.norm(N_,axis=2)[:,:,None],1e-6);o_=G_-p[:,None];N_*=np.sign((N_*o_).sum(2))[:,:,None]
    h=G_[:,:,2]-F;q=G_[:,:,:2]-axis(h);rr=np.hypot(q[...,0],q[...,1]);an=np.degrees(np.arctan2(q@T,q@S));ao=np.where((h>0)&(h<600)&(rr<260),np.clip(1-(env(an,np.clip(h,0,630))-rr-2)/34,.3,1),1.);fd=ease((h-45)/60.)*ease((250-rr)/50.);ao=1-(1-ao)*fd;warm=ease((62-h)/50.)*ease((118-rr)/22.)*(h>-5)
    c0=np.array(mesh.rgb('4d3726'),float);c1=np.array(mesh.rgb('93704a'),float);c2=np.array(mesh.rgb('c9a873'),float)
    k=np.clip(.5+.42*(sec-.45)+.13*f2+.1*f1-.3*crack-dark,0,1);col=np.where(k[:,:,None]<.5,c0+(c1-c0)*(k/.5)[:,:,None],c1+(c2-c1)*((k-.5)/.5)[:,:,None])*(.55+.45*ao[:,:,None])*(1-.25*(1-ao[:,:,None]))
    ms=ease((N_[:,:,2]-.3+.16*f2)/.5)*ease((f2+.5)/1.4)*(.8 if hi else .8)*np.where(h>420,.45,1);mc=np.array(mesh.rgb('6b7f45'),float)*(1+.16*np.clip(f1,-1.5,1.5))[:,:,None];col=col+(mc-col)*np.clip(ms,0,.92)[:,:,None]
    col=col*(1-.8*warm[:,:,None])+np.array([255,196,104.])*.8*warm[:,:,None]*(.6+.4*k[:,:,None]);col=np.stack([gaussian_filter(col[:,:,q_],(2.2,.55),mode=('nearest','wrap')) for q_ in range(3)],2);GRID.append((G_,np.clip(col,0,255)))
# 小一点的木头:从主木上分出来,跨过街的外面,再长回树干里;街就从它们里面穿过去
def loop(ph,h0,h1,out_,r0):
    x=np.linspace(0,1,60);h=h0+(h1-h0)*x;ph_=ph+.3*(h-h0)+3*np.sin(x*5+ph);w=gaussian_filter1d(env(ph_,h),4,mode='nearest');b=np.sin(pi*np.clip(x,0,1))**1.25;R_=(w-r0*1.5-42)*(1-b)+np.maximum(w+r0*.5,out_+4*np.sin(x*7+ph))*b;TUBE.append(('oL',cyl(R_,ph_,h),r0*(1-.68*x)*(.4+.6*ease(x/.22)),1))
for a in((33,275,460,190,6),(163,165,325,205,19),(300,120,330,190,9),(215,300,470,190,4.5),(20,110,250,200,5),(345,250,450,185,3.6)):loop(*a)
# 绕在外面的大股,一路分出小股回到树干
for nm,p,r_,lv in list(TUBE):
    if nm[0]!='o' or nm=='oL':continue
    h=p[:,2]-F
    for h0,sg,ln in((118,1,170),(255,1,130)):
        a=int(np.argmin(np.abs(h-h0)+1e3*(np.hypot(*p[:,:2].T)>235)));x=np.linspace(0,1,44);q0_=p[a];d0=p[a]-p[a-4];d0/=np.linalg.norm(d0);c=q0_[:2]-axis(np.array(h[a]));f_=np.degrees(np.arctan2(c@T,c@S));hh=h[a]+ln*x*(.85 if sg>0 else 1.1);ph_=f_+sg*13*ease(x*1.3)+(.2 if sg>0 else .42)*(hh-h[a]);R0_=np.hypot(*c);w=gaussian_filter1d(env(ph_,hh),4,mode='nearest');t_=ease(x/.95);P_=cyl(R0_*(1-t_)+(w-3)*t_,ph_,hh);e=ease(x/.22)[:,None];P_=(q0_+d0*(ln*1.1*x)[:,None])*(1-e)+P_*e;TUBE.append(('of',P_,r_[a]*.62*(1-.8*x)+.5,1))
# ==== 地图上的小路和新的树根:浅的地方让树根钻进土里,深的地方在树根底下留一条能走的空(活的树根拱过去,木头是完整的)
PASS=[]
def _road():
    from scipy.ndimage import label
    out=[]
    for a,wd_ in ROAD:
        a=np.asarray(a)[:,:2]
        if np.hypot(*a.T).min()>950:continue
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))];u=np.arange(0,L[-1]+.01,1.);q=np.column_stack([np.interp(u,L,a[:,k]) for k in(0,1)]);out.append((q,float(wd_)))
    return out
def _cross(q,z):
    tp=np.zeros(len(q));who=np.full(len(q),-1)
    for t,(n,P,r,l) in enumerate(TUBE):
        m=P[:,2]-F<150
        if not m.any():continue
        Pt=P[m];rt=np.asarray(r)[m];d,k=cKDTree(Pt[:,:2]).query(q);h=np.sqrt(np.maximum(rt[k]**2*1.1-d**2,0));top=Pt[k,2]+h-z;bot=Pt[k,2]-h-z;hit=(d<rt[k]*1.05)&(top>-.25)&(bot<5.);w_=hit&(top>tp);tp[w_]=top[w_];who[w_]=t;tp[hit]=np.maximum(tp[hit],.01)
    return tp,who
RQ=_road();_nl=0
for it in range(4):
    ch=0
    for q,wd_ in RQ:
        z=ground(q);tp,who=_cross(q,z);k=np.flatnonzero(tp>0)
        if not len(k):continue
        for g_ in np.split(k,np.flatnonzero(np.diff(k)>6)+1):
            if tp[g_].max()>8:continue
            for t in set(who[g_][who[g_]>=0]):
                n,P,r,l=TUBE[t];c=q[g_].mean(0);d=np.hypot(*(P[:,:2]-c).T);r=np.asarray(r);P=P.copy();P[:,2]-=(tp[g_].max()+.9)*np.exp(-(np.maximum(d-len(g_)*.5,0)/(24+3*tp[g_].max()))**2)*(P[:,2]-F<150);TUBE[t]=(n,P,r,l);ch+=1
    _nl+=ch
    if not ch:break
for q,wd_ in RQ:
    z=ground(q);tp,who=_cross(q,z);k=np.flatnonzero(tp>0)
    if not len(k):continue
    for g_ in np.split(k,np.flatnonzero(np.diff(k)>9)+1):
        if tp[g_].max()<=1.2:continue
        a,b=max(g_[0]-3,0),min(g_[-1]+3,len(q)-1)
        if b-a<3:continue
        p=q[a:b+1];p=np.column_stack([gaussian_filter1d(p[:,0],2.,mode='nearest'),gaussian_filter1d(p[:,1],2.,mode='nearest')]);PASS.append(np.column_stack([p,ground(p)]));print('根下的路',(p[0]+C).round(),(p[-1]+C).round(),'长',b-a,'根高',round(float(tp[g_].max()),1))
print('压低的树根次数',_nl,'根下的路',len(PASS))
for n_,p_ in SPOT:
    p_=np.asarray(p_,float)[None,:2];t_,_=_cross(p_,ground(p_))
    if t_[0]>.3:print('设施被树根压到',n_,(p_[0]+C).round(),round(float(t_[0]),1))
for nm,p,r_,lv in TUBE:bark(nm,p,r_,lv if nm!='s' else 2)
# ==== 从真的树皮上量出来的外面(树皮有沟,比圆管凹)
E2=ENV2.copy()
for r_ in range(6):E2=np.where(E2<=0,maximum_filter1d(maximum_filter1d(E2,3,axis=0,mode='wrap'),3,axis=1),E2)
def env(ph,h):
    i=np.asarray(ph,float)%360;j=np.clip(np.asarray(h,float)/4.,0,158.9);a=i.astype(int);b=j.astype(int);fa,fb=i-a,j-b;E0=lambda x,y:E2[x%360,np.minimum(y,159)];return (E0(a,b)*(1-fa)+E0(a+1,b)*fa)*(1-fb)+(E0(a,b+1)*(1-fa)+E0(a+1,b+1)*fa)*fb
def lamp(q,r=.6,c='ffc968'):glow.ball(q[0]+C[0],q[1]+C[1],q[2],r,c,1,1.1,6)
# ---- 树自己长出来的开口:门、窗、长长的树缝。顺着木头的方向斜
OPEN=[]
def almond(o,ax,up,out,w,hh,c='ffc866',rim=.16,deep=1.):
    # 中间亮,四周是卷起来的树皮
    t=np.linspace(0,tau,19)[:-1];pr=np.abs(np.sin(t))**.25;px=np.sign(np.cos(t))*np.abs(np.cos(t))**1.15*w*.5*(1+.12*np.sin(t*2+w));py=np.sin(t)*hh*.5;ring=o+np.outer(px,ax)+np.outer(py,up);m=o+up*hh*.03;c1=mesh.rgb(c);c2=mesh.rgb('e39a4c')
    for i in range(18):
        a,b=ring[i],ring[(i+1)%18];ma,mb=m+(a-m)*.62,m+(b-m)*.62;f=mesh.groups['ElderGlow'];f+=[(m+O3,ma+O3,mb+O3,c1),(ma+O3,a+O3,b+O3,c2),(ma+O3,b+O3,mb+O3,c2)];f+=[(m+O3,mb+O3,ma+O3,c1),(ma+O3,b+O3,a+O3,c2),(ma+O3,mb+O3,b+O3,c2)]
    rr=rim*min(w,hh*.5)+.12;lp=np.vstack([ring,ring[:2]]);lp=lp+(lp-o)*.06+out*rr*.35;tube(lp,rr*(1+.35*np.sin(np.linspace(0,9,20)+w)),5,0,'6f5437')
def opening(ph,h,w,hh,c='ffcf7d',kind='窗',lean=.30,rim=.16):
    a=np.array([ph]);r=float(np.max(env(a+np.array([-.5,0,.5]),h+np.array([-1.,0,1.]))))+.45;o=cyl(np.array([r]),a,np.array([h]))[0];up=cyl(np.array([float(env(ph+lean*3,h+3))+.45]),a+lean*3,np.array([h+3.]))[0]-o;b=np.radians(ph);out=np.r_[np.cos(b)*S+np.sin(b)*T,0];up=up-out*np.clip(up@out,-1.2,1.2)*0-out*(up@out)*.6;up/=np.linalg.norm(up);ax=np.cross(up,out);ax/=np.linalg.norm(ax);almond(o,ax,up,out,w,hh,c,rim);OPEN.append([kind,*(o+O3).round(1).tolist(),round(w,1),round(hh,1)]);return o,out
# 长的树缝:里面的灯从木头中间透出来
def seam(ph,h0,h1,w):
    x=np.linspace(0,1,22);h=h0+(h1-h0)*x;f=ph+.31*(h-h0)+1.1*np.sin(x*6+ph);r=np.max([env(f+d,h) for d in(-1.2,-.6,0,.6,1.2)],0)+1.;p=cyl(r,f,h);hw=w*.5*np.sin(pi*x)**.7*(1+.4*np.sin(x*17+ph));b=np.radians(f);tn=np.stack([np.r_[-np.sin(q)*S+np.cos(q)*T,0] for q in b])
    for k_,c in((1.,'e2964a'),(.5,'ffcc6e')):Z=np.stack([p-tn*(hw*k_)[:,None],p+tn*(hw*k_)[:,None]],1)+O3+np.array([0,0,.0]);Z[:,:]+=np.stack([np.r_[np.cos(q)*S+np.sin(q)*T,0] for q in b])[:,None]*(.12*(1-k_));E._strip(Z,np.array(mesh.rgb(c),float),'ElderGlow',False);E._strip(Z[::-1],np.array(mesh.rgb(c),float),'ElderGlow',False)
    for sg in(-1,1):tube(p+tn*(hw+.25)[:,None]*sg,.28*w**.5+.35*np.sin(pi*x),5,0,'6b5136')
    OPEN.append(['树缝',*(p[11]+O3).round(1).tolist(),round(w,1),round(h1-h0,1)])
from types import SimpleNamespace
_tb0=tube
def tube(p,r,n,ph=0,color='94805f'):p=np.asarray(p,float);_tb0(p,np.broadcast_to(np.asarray(r,float),(len(p),)),n,ph,color)
def sheet_(Z,col,key):
    c=np.array(mesh.rgb(col),float) if isinstance(col,str) else col;c=np.broadcast_to(c,(Z.shape[0]-1,)+(Z.shape[1],3)) if np.ndim(c)<3 else c;E._strip(Z+O3,np.array(c),key,False);key!='ElderBark' and E._strip(Z[::-1]+O3,np.array(c)[::-1],key,False)
# ---- 能走的路:平地、最多 8% 的斜坡、台阶(每级最高 0.17,踏面 0.30,最多 12 级一个平台)
RIS,TRD=.17,.30;PATHS=[];BAD=[]
def mono(u,z,order,segs,tag):
    n0=len(BAD);s0=len(segs);mono_(u,z,order,segs,tag)
    if len(BAD)>n0:
        L=float(u[-1]-u[0]);N=int(np.ceil(abs(z[-1]-z[0])/RIS-1e-6));nf=int(np.ceil(N/12));fl=(L-TRD*N)/(nf+1)
        if nf and fl*(nf+1)>=1.2*max(nf-1,0)+1.2:
            del BAD[n0:];del segs[s0:];e=float(np.clip((L-TRD*N-1.22*(nf-1))/2,.2,.8)) if nf>1 else fl;m=(L-TRD*N-2*e)/max(nf-1,1);p=float(u[0]);c=float(z[0]);rs=(float(z[-1])-c)/N;k=0
            for i in range(nf):
                a=e if i==0 else m;segs.append([p,p+a,c,c,0]);p+=a;n=N//nf+(i<N%nf);segs.append([p,p+TRD*n,c,c+rs*n,n]);p+=TRD*n;c+=rs*n
            segs.append([p,float(u[-1]),c,c,0])
def mono_(u,z,order,segs,tag):
    sg=1. if z[-1]>=z[0] else -1.;y=np.minimum(np.maximum.accumulate(sg*(z-z[0])),sg*(z[-1]-z[0]));R=float(y[-1]);uE=float(u[-1]);pos=float(u[0]);cur=0.;Z0=float(z[0])
    def add(a,b,p,q,n):
        if b-a>1e-6 or n:segs.append([a,b,Z0+sg*p,Z0+sg*q,n])
    while pos<uE-1e-6:
        rem=R-cur
        if rem<1e-3:add(pos,uE,cur,R,0);return
        q=pos+4. if uE-pos>6 else uE;yq=R if q==uE else max(cur,float(np.interp(q,u,y)))
        if yq-cur<=.08*(q-pos):add(pos,q,cur,yq,0);pos=q;cur=yq;continue
        N=int(np.ceil(rem/RIS-1e-6));rs=rem/N;ch=None
        for n in order:
            if n>N:continue
            uq=float(u[min(np.searchsorted(y,cur+n*rs-1e-6),len(u)-1)])
            if n==N and uE-uq<2.5:uq=uE
            if n<N and uq>=uE-.3:continue
            if uq-pos>=TRD*n+1.2-1e-6:ch=(n,uq);break
        if ch is None:
            n=min(N,12);uq=pos+TRD*n+1.2
            if uq>uE+1e-6 or (n==N and uE-uq<2.5):
                if uE-pos<TRD*n+.6 or n<N:BAD.append((tag,round(rem,2),round(uE-pos,2)));
                if n<N or uE-pos<TRD*n:segs.append([pos,uE,Z0+sg*cur,Z0+sg*R,N]);return
                uq=uE
            ch=(n,uq)
        n,uq=ch
        if 0<N-n<3 and N<=12 and uE-pos>=TRD*N+1.2 and uE-uq<4:n,uq=N,uE
        f=pos+(uq-pos-TRD*n)/2;add(pos,f,cur,cur,0);add(f,f+TRD*n,cur,cur+n*rs,n);cur+=n*rs;add(f+TRD*n,uq,cur,cur,0);pos=uq
def prof(u,z,order=tuple(range(12,2,-1))+(2,1),tag='',hy=.5):
    u=np.asarray(u,float);z=np.asarray(z,float);K=[0];lo=hi=0;dr=0
    for i in range(1,len(z)):
        if z[i]>z[hi]:hi=i
        if z[i]<z[lo]:lo=i
        if dr>=0 and z[hi]-z[i]>hy and hi>K[-1]:K.append(hi);dr=-1;lo=i;hi=i
        elif dr<=0 and z[i]-z[lo]>hy and lo>K[-1]:K.append(lo);dr=1;hi=i;lo=i
        elif dr==0 and abs(z[i]-z[0])>hy:dr=1 if z[i]>z[0] else -1
    K.append(len(z)-1);K=sorted(set(K));S_=[]
    for a,b in zip(K[:-1],K[1:]):mono(u[a:b+1],z[a:b+1],order,S_,tag)
    O_=[]
    for s in S_:
        if O_ and not s[4] and not O_[-1][4] and abs(s[2]-s[3])+abs(O_[-1][2]-O_[-1][3])<1e-6:O_[-1][1]=s[1]
        else:O_.append(list(s))
    return O_
def zc(u,segs):k=np.array([[segs[0][0],segs[0][2]]]+[[s[1],s[3]] for s in segs]);return np.interp(u,k[:,0],k[:,1])
def flat_(u,segs):
    m=np.zeros(len(u),bool)
    for a,b,p,q,n in segs:
        if not n:m|=(u>=a+.3)&(u<=b-.3)
    return m
def maj(u,z,s=.345):
    z=np.array(z,float);d=np.diff(u)*s
    for i in range(1,len(z)):z[i]=max(z[i],z[i-1]-d[i-1])
    for i in range(len(z)-2,-1,-1):z[i]=max(z[i],z[i+1]-d[i])
    return z
def walkmesh(u,I,O,segs,ca,cb,skirt=.9,both=False,dk='6b5238'):
    us=[];zs=[];cs=[];ca,cb,dk=[np.array(mesh.rgb(c),float) for c in(ca,cb,dk)]
    for a,b,p,q,n in segs:
        if not n:
            k=max(int((b-a)/1.3),1);x=np.linspace(0,1,k+1)
            for i in range(k+1):us.append(a+(b-a)*x[i]);zs.append(p+(q-p)*x[i]);cs.append(ca)
        else:
            t=(b-a)/n;h=(q-p)/n
            for j in range(n):us+=[a+t*j,a+t*(j+1)];zs+=[p+h*(j+1)]*2;cs+=[cb if j%2 else ca,dk]
    us=np.array(us);zs=np.array(zs);J=lambda X:np.column_stack([np.interp(us,u,X[:,0]),np.interp(us,u,X[:,1]),zs]);A=J(I);B=J(O);c=np.array(cs)[:-1,None].repeat(2,1);sheet_(np.stack([A,B],1),c,'Props')
    for X in((A,B) if both else (B,)):sheet_(np.stack([X,X-[0,0,skirt]],1),'7a5f40','Props')
def rec(nm,w,u,P,segs,kind):PATHS.append(dict(nm=nm,w=float(w),u=np.asarray(u,float),P=np.asarray(P,float),segs=segs,kind=kind))
UPS=(8,9,7,10,6,11,5,12,4,3,2,1);LOWS=(3,4,5,6,7,8,9,10,11,12,2,1)
def strip(P,w,nm,kind,order=LOWS,rail=2,lampd=14,fix=True,skirt=.9,drop=True,lift=False):
    # 沿一条线铺路。P 是中线(表面高度);返回踩得到的中线
    P=np.asarray(P,float);u0=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];u=np.linspace(0,u0[-1],max(int(u0[-1]/.6),4)+1);Q=np.column_stack([np.interp(u,u0,P[:,k]) for k in range(3)])
    if lift:
        d=gaussian_filter1d(np.gradient(Q[:,:2],axis=0),2,axis=0,mode='nearest');d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];o_=np.column_stack([-d[:,1],d[:,0],0*u])*(float(np.mean(w))/2);Q[:,2]=gaussian_filter1d(maximum_filter1d(np.max([barktop(Q+o_*k) for k in(-1,0,1)],0),5),1.5,mode='nearest')+.1
    if fix:Q[:,2]=maj(u,Q[:,2])
    segs=prof(u,Q[:,2],order,nm);z=zc(u,segs);d=gaussian_filter1d(np.gradient(Q[:,:2],axis=0),2,axis=0,mode='nearest');d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];nn=np.column_stack([-d[:,1],d[:,0]]);W=np.broadcast_to(np.asarray(w,float) if np.ndim(w)==0 else np.interp(u,np.linspace(0,u[-1],len(w)),w),(len(u),));walkmesh(u,Q[:,:2]-nn*W[:,None]/2,Q[:,:2]+nn*W[:,None]/2,segs,'cdb283','a98c5e',skirt,True);Q[:,2]=z;N3=np.column_stack([nn,0*u]);m=np.arange(0,len(u),2)
    if rail:
        for sg in(-1,1)[:rail]:
            if len(m)>2:tube((Q+N3*sg*(W/2+.08)[:,None]+[0,0,1.1])[m],.1,4,0,'6f8f4a')
            for k in range(1,len(u)-1,5):tube(Q[k]+N3[k]*sg*(W[k]/2+.05)+np.array([[0,0,-.1],[0,0,1.1]]),.06,4,0,'7a5c3b')
    if lampd:
        for j,k in enumerate(range(5,len(u)-3,int(lampd/.6))):lamp(Q[k]+N3[k]*(W[k]/2+.1)*(1 if j%2 else -1)+[0,0,1.8],.42)
    rec(nm,W.min(),u,Q,segs,kind);return Q,N3,W,u
WOODP=None
def woodpts():
    global WOODP
    L_=[]
    for nm,p,r_,lv in TUBE:
        if nm=='s':continue
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];x=np.linspace(0,s[-1],max(int(s[-1]/5),2));
        c=np.column_stack([np.interp(x,s,p[:,k]) for k in range(3)]);R_=np.interp(x,s,r_);f=np.ones(len(x))
        if nm[0] not in 'sb' and nm not in('oL','of') and nm[-1]!='x' and len(x)>2:
            d=np.gradient(c,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-6);gz=c[:,2]-ground(c[:,:2]);f=1+(np.clip((gz+4)/np.maximum(R_,.5),1,3.2)-1)*ease((95-(c[:,2]-F))/60)*ease((np.hypot(*c[:,:2].T)-108)/40)*ease(np.hypot(d[:,0],d[:,1])/.6)
        L_.append(np.column_stack([c,R_,f]))
    WOODP=np.vstack(L_)
def inwood(P,k=.93):
    # 点到木头的距离,里面是负的
    P=np.atleast_2d(P);c=P.mean(0);R=np.linalg.norm(P-c,axis=1).max();W=WOODP[np.linalg.norm(WOODP[:,:3]-c,axis=1)-WOODP[:,3]*WOODP[:,4]<R+12]
    if not len(W):return np.full(len(P),12.)
    out=np.empty(len(P))
    for i in range(0,len(P),400):v=P[i:i+400,None]-W[None,:,:3];v[:,:,2]=np.where(v[:,:,2]<0,v[:,:,2]/W[None,:,4],v[:,:,2]);out[i:i+400]=(np.linalg.norm(v,axis=2)-k*W[None,:,3]).min(1)
    return out
QC=[];QI=[];QN=[]
for gi,(G_,c_) in enumerate(GRID):
    a_=np.roll(G_,-1,1);q=(G_[:-1]+G_[1:]+a_[:-1]+a_[1:])/4;QC.append(q.reshape(-1,3));m_,n_=q.shape[:2];QI.append(np.column_stack([np.full(m_*n_,gi),np.repeat(np.arange(m_),n_),np.tile(np.arange(n_),m_)]));v_=np.cross(a_[:-1]-G_[:-1],G_[1:]-G_[:-1])+np.cross(a_[1:]-G_[1:],a_[1:]-a_[:-1]);v_/=np.maximum(np.linalg.norm(v_,axis=2)[:,:,None],1e-9);o_=q-q.mean(1)[:,None];v_*=np.sign((v_*o_).sum(2))[:,:,None];QN.append(v_.reshape(-1,3))
QC=np.concatenate(QC);QI=np.concatenate(QI);QN=np.concatenate(QN);KQ=cKDTree(QC)
def inbark(P,far=9.):
    P=np.atleast_2d(P);d,i=KQ.query(P);v=((P-QC[i])*QN[i]).sum(1);return np.where(d>far,np.where(v<0,-1,1)*d if 0 else d,v)
def barktop(P,up=.9,cap=9.):
    # 往上抬,直到露在树皮外面
    P=np.array(P,float);z0=P[:,2].copy();on=np.ones(len(P),bool)
    for _ in range(int(cap/.3)):
        k=np.flatnonzero(on);on[k]=inbark(P[k]+[0,0,up])<up-.25
        if not on.any():break
        P[on,2]+=.3
    P[on,2]=z0[on];return P[:,2]
def pushout(P,w,it=5):
    # 往旁边推,直到露在树皮外面;两头不动
    P=np.array(P,float);n=len(P);e=np.minimum(1,np.minimum(np.arange(n),n-1-np.arange(n))/5.)
    for _ in range(it):
        q=np.vstack([P+[0,0,1.1],P+[0,0,2.]]);d,i=KQ.query(q);v=((q-QC[i])*QN[i]).sum(1);v=np.where(d>9,d,v).reshape(2,-1);j=v.argmin(0);N_=QN[i].reshape(2,-1,3)[j,np.arange(n)];h=N_[:,:2];l=np.hypot(*h.T);m=np.clip(w/2+.4-v.min(0),0,3.)
        if (m*e).max()<.06:break
        s_=(h/np.maximum(l,.35)[:,None])*(m*e)[:,None];P[:,:2]+=np.column_stack([gaussian_filter1d(s_[:,k],1.5,mode='nearest') for k in(0,1)])*1.2
    return P
ROOMS=[];LAST={};WHY={};MIND=[None]
def no(k):WHY[k]=WHY.get(k,0)+1;return False
def solid(o,tn,out,B,fw,far=10.):
    # 墙后面有多深是整块木头,又没有别的屋
    h=B[:,1].max();U=[];V=[]
    for v in(.6,min(2.2,h*.5),h*.62):
        i=np.flatnonzero(np.diff(np.sign(B[:,1]-v)));x=[float(np.interp(0,sorted((B[j,1]-v,B[j+1,1]-v)),(B[j,0],B[j+1,0]) if B[j,1]<B[j+1,1] else (B[j+1,0],B[j,0]))) for j in i]
        if len(x)>1:
            for t in(.12,.5,.88):U.append(min(x)+(max(x)-min(x))*t);V.append(v)
    U=np.array(U);V=np.array(V);D=np.arange(1.,far+.01,.5);P=(o+tn*U[:,None]+np.array([0,0,1.])*V[:,None])[:,None]+out*(fw-D)[None,:,None];bad=(inwood(P.reshape(-1,3))>-.4).reshape(len(U),-1)
    for o2,t2,u2,w2,h2,f2,d2 in ROOMS:
        if np.linalg.norm(o2-o)>45:continue
        q=P-o2;x=q@t2;y=q@u2;bad|=(np.abs(x)<w2/2+.6)&(y<f2+.6)&(y>f2-d2-.6)&(q[:,:,2]>-1.)&(q[:,:,2]<h2+1)
    b=bad.any(0);return float(D[np.argmax(b)]-.5) if b.any() else far
def wat(B,v):
    i=np.flatnonzero(np.diff(np.sign(B[:,1]-v-1e-4)));x=[float(np.interp(0,sorted((B[j,1]-v,B[j+1,1]-v)),(B[j,0],B[j+1,0]) if B[j,1]<B[j+1,1] else (B[j+1,0],B[j,0]))) for j in i];return max(x)-min(x) if len(x)>1 else 0.
def fitB(B,h,cat,fl,slim):
    two=fl>1 and h>=6.2;nd=lambda t:9.1 if cat=='公共' else 6.1 if cat=='店' or t else 5.1
    for t in((1,0) if two else (0,)):
        n=4.1 if slim and cat=='住家' else nd(t);mw=min(wat(B,v) for v in(.02,.7,1.4,2.1));k=max(1.,n/max(mw,.1));B2=B*[k,1.]
        if k<1.45 and (not t or wat(B2,5.)>=3.05):return B2,1+t
    return None,1
def linkto(a,b,w,nm,kind,draw=True,sm=.36):
    # 两点之间一小段路
    ln=np.hypot(*(b-a)[:2]);n=max(int(ln/.6),3)+1;x=np.linspace(0,1,n)[:,None]
    if abs(b[2]-a[2])>sm*ln:return False
    if draw:strip(a+(b-a)*x,w,nm,kind,rail=0,lampd=0,fix=False)
    return True
woodpts()
# ---- 树根就是回家的路:根背磨平的走道,越靠近家灯越多
WALK={};tb={n[1:]:(P,R_) for n,P,R_,lv in TUBE if n!='s' and n[1:].isdigit()}
tone=[np.array(mesh.rgb(c),float) for c in('cdb283','b99a68','8f734c')]
def ribbon(P,w,steps=True,key='Props'):
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];u=np.arange(0,L[-1],.75);Q=np.column_stack([np.interp(u,L,P[:,k]) for k in range(3)]);w_=np.interp(u,L,w)*(1+.06*np.sin(u/5));d=gaussian_filter1d(np.gradient(Q[:,:2],axis=0),2,axis=0,mode='nearest');d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];nn=np.column_stack([-d[:,1],d[:,0],0*u]);sl=np.abs(gaussian_filter1d(np.gradient(Q[:,2]),3))/.75
    col=np.where(((np.arange(len(u))%2==0)&(sl>.13))[:,None],tone[2],np.where((np.arange(len(u))//7%3==0)[:,None],tone[1],tone[0]));Z=np.stack([Q-nn*w_[:,None]/2,Q+nn*w_[:,None]/2],1)+O3;cc=col[:-1,None].repeat(2,1);E._strip(Z,cc,key,False);E._strip(Z[::-1],cc[::-1],key,False);return Q,nn,w_,u
def bench(q,nn,sg):
    # 歇脚处:根背上鼓出来的一小块,有弯木凳和一串灯
    o=q+nn*sg*3.2;X=np.array([1.,0,0]);Y=np.array([0,1.,0]);patch([ringat(o,X,Y,2.6,-2.4,12),ringat(o,X,Y,3.1,-.2,12),ringat(o,X,Y,2.9,.12,12),ringat(o,X,Y,.1,.16,12)],'a98a5c');a=np.linspace(-1.1,1.1,7);b0=np.arctan2(nn[1]*sg,nn[0]*sg);tube(np.array([o+[2.1*np.cos(b0+t),2.1*np.sin(b0+t),.55] for t in a]),[.3]*7,6,0,'7a5c3b')
    for t in(-.9,0,.9):lamp(o+[2.7*np.cos(b0+t),2.7*np.sin(b0+t),2.3],.6)
for i in ROOT:
    if i in PAR:continue
    P,R_=tb[str(i)];hf=np.gradient(P[:,2])/np.maximum(np.hypot(*np.gradient(P[:,:2],axis=0).T),.01);R0=np.hypot(*P[:,:2].T);k=np.flatnonzero((R0<330)&(hf>.42));k1=int(k[0]) if len(k) else int(np.argmin(R0[:len(R0)//2]));p=P[:k1+1][::-1].copy();r_=R_[:k1+1][::-1];p[:,2]=np.maximum(p[:,2]+.86*r_+.16,ground(p[:,:2])+.3);p[:,2]=gaussian_filter1d(p[:,2],1.5,mode='nearest');d_=p[-1,:2]-p[-4,:2];d_/=np.hypot(*d_);t_=np.arange(1.,13.,1.5)[:,None];e_=p[-1,:2]+d_*t_;zz_=p[-1,2]+(ground(e_)+.1-p[-1,2])*np.clip(t_[:,0]/9.,0,1);p=np.vstack([p,np.column_stack([e_,zz_])]);r_=np.r_[r_,np.full(len(t_),r_[-1])];t9=p[:,2].copy()
    
    for q9 in range(14):t9=t9+np.clip(.25-inwood(np.column_stack([p[:,:2],t9+1.]),.98),0,5)
    t9=t9+0.
    j9=t9-p[:,2];j9=np.where(j9>25.5,0,j9);p[:,2]+=np.where(j9>.5,1,0)*0+gaussian_filter1d(maximum_filter1d(j9,5),3.,mode='nearest');b_=np.flatnonzero(inwood(p+np.array([0,0,1.]))<-(.14*r_+5.));b_=b_[b_<.6*len(p)];cu_=int(b_[-1])+3 if len(b_) else 0;p=p[cu_:];r_=r_[cu_:];print('根',i,'被别的木头压住,从外面一点开始',cu_)
    Q,nn,w_,u=strip(p,np.clip(r_*.5,1.5,6.5),'树根的路%d'%i,'树根',rail=0,lampd=0,skirt=1.2,lift=True);WALK[i]=Q
    m=np.flatnonzero(inwood(np.vstack([Q+nn*(w_/2+1.)[:,None],Q-nn*(w_/2+1.)[:,None]])-[0,0,1.2]).reshape(2,-1).max(0)>.3);RL=m[(Q[:,2]-ground(Q[:,:2]))[m]>1.6]
    if len(RL)>6:
        for s2 in(-1,1):tube((Q+nn*(w_/2+.1)[:,None]*s2)[RL[0]:RL[-1]:2]+[0,0,1.1],.12,5,0,'6f8f4a')
    sg=1 if i%2 else -1
    a=3.;j_=0
    while a<u[-1]-2:
        j=int(np.searchsorted(u,a));s2=1 if j_%2 else -1;q=Q[j]+nn[j]*s2*(w_[j]/2+.5);lamp(q+[0,0,1.9],.62-.2*a/u[-1]);tube(np.array([q-[0,0,.4],q+[0,0,1.],q+[0,0,1.7]-nn[j]*s2*.25]),[.13,.1,.06],5,0,'6b5136');a+=8+30*(a/u[-1])**1.2;j_+=1
    for a in np.arange(g.uniform(55,80),u[-1]*.7,g.uniform(105,150)):bench(Q[int(np.searchsorted(u,a))],nn[int(np.searchsorted(u,a))],-sg)
    # 走到树干:木头分开,成一个大门
    d=Q[0]-Q[6];d[2]=0;d/=np.linalg.norm(d);ax=np.array([-d[1],d[0],0]);hh=float(np.clip(r_[0]*.75,12,21));
    for s2 in(-1,1):lamp(Q[2]+ax*s2*(hh*.36+1)+[0,0,3.2],1.05)
    print('根',i,'路长',round(float(u[-1])),'门高',round(float(Q[0,2]-F)),'坡最大','台阶',sum(k[4] for k in PATHS[-1]['segs']),'平均',round(float((Q[0,2]-Q[-1,2])/u[-1]*100),1))
# 根两边的土慢慢隆起来,接缝看不出来
rp=np.concatenate([np.column_stack([P[::1,:2],P[:,2]-ground(P[:,:2])+R_,R_]) for n,P,R_,lv in TUBE if n!='s' and n[1:].isdigit() for P,R_ in [(P[m_],R_[m_]) for m_ in [(np.hypot(*P[:,:2].T)>118)&(P[:,2]-F<48)]] if len(P)]+[np.column_stack([q,zz+w,w]) for q,w,zz in SMALL])
KT=cKDTree(rp[:,:2])
def roottop(xy,flat=False):
    d,ix=KT.query(xy,14);r=rp[ix,3];ex=rp[ix,2]-r;return np.max(np.where(d<r*1.02,ex+np.sqrt(np.maximum(0,r*r-d*d))*.92,-9),1)
def surfz(k):return land(k[:,0]+C[0],k[:,1]+C[1])+np.maximum(.45,(lambda t:np.where(t>2.2,0,t))(roottop(k))+.35)
ra=np.r_[np.arange(92,300,2.6),np.arange(300,610,4.)];pa=np.radians(np.arange(0,360.01,.5));XY=(np.cos(pa)[None,:,None]*S+np.sin(pa)[None,:,None]*T)*ra[:,None,None];q=XY.reshape(-1,2);d,ix=KT.query(q,12);ex=np.clip(rp[ix,2],0,9);bp=np.max(.42*np.minimum(ex,.55*rp[ix,3]+1)*np.exp(-(d/(1.45*rp[ix,3]+1.8))**2),1)
dh=np.linalg.norm(q[:,None]-HP[None],axis=2).min(1);bp*=ease((dh-5.5)/5);pp=np.array([POOL.exterior.distance(sh.Point(a)) if not POOL.contains(sh.Point(a)) else 0 for a in q[(np.hypot(*q.T)<260)]]);f=np.ones(len(q));f[np.hypot(*q.T)<260]=ease((pp-1.5)/7);bp*=f
bp=gaussian_filter(bp.reshape(XY.shape[:2]),(.8,.8),mode=('nearest','wrap'));zg=ground(q).reshape(bp.shape)+bp-.12;G3=np.concatenate([XY,zg[:,:,None]],2)+O3;fc=mesh.groups['Props'];ca,cb,cs_2=[np.array(mesh.rgb(c),float) for c in('7fa45c','749a54','857a52')];nn_=nz(bp.shape,(2,3));t_=np.clip((bp-2.1)/2.6+.2*nn_,0,.6)
for a in range(bp.shape[0]-1):
    for b in np.flatnonzero(np.maximum.reduce([bp[a,:-1],bp[a,1:],bp[a+1,:-1],bp[a+1,1:]])>.2):
        c=tuple((ca+(cs_2-ca)*t_[a,b]+(cb-ca)*(.5+.3*nn_[a,b]))*(1));v=G3[a,b],G3[a+1,b],G3[a+1,b+1],G3[a,b+1];fc+=[(v[0],v[1],v[2],c),(v[0],v[2],v[3],c),(v[0],v[2],v[1],c),(v[0],v[3],v[2],c)]
# 地上的小路:跟根同方向的并到根上,别的接到最近的根
wk=np.concatenate([w[::4] for w in WALK.values()]);wd=np.concatenate([np.gradient(w[:,:2],axis=0)[::4] for w in WALK.values()]);wd/=np.maximum(np.hypot(*wd.T),1e-6)[:,None];KW=cKDTree(wk[:,:2]);nr=[];cut_=0;tot=0
def link(p):
    d,j=KW.query(p)
    if 4<d<75:e=wk[j,:2];x=np.linspace(0,1,9)[:,None];nm=np.array([-(e-p)[1],(e-p)[0]]);nr.append((p+(e-p)*x+nm*.12*np.sin(pi*x),2.2))
for l,w_ in ROAD:
    n_=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];u=np.arange(0,n_[-1]+4,5.);q=np.column_stack([np.interp(u,n_,l[:,0]),np.interp(u,n_,l[:,1])]);d=np.gradient(q,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];D_,J=KW.query(q);kp=~((D_<34)&(np.abs((wd[J]*d).sum(1))>.72)|(np.hypot(*q.T)<128));kp=gaussian_filter1d(kp.astype(float),2)>.5;tot+=len(q);cut_+=int((~kp).sum());b=np.flatnonzero(np.diff(np.r_[0,kp.astype(int),0]))
    for a,c in zip(b[::2],b[1::2]):
        if c-a<4:continue
        nr.append((q[a:c],w_))
        if a>0:link(q[a])
        if c<len(q):link(q[c-1])
print('地上小路并到根上',cut_,'/',tot);allr=np.concatenate([r[0] for r in nr]+[wk[:,:2]]);KA=cKDTree(allr)
for h_ in HOUSE:
    d,j=KA.query(h_[2])
    if d>9:e=allr[j];v=(e-h_[2])/d;p=h_[2]+v*6.5;x=np.linspace(0,1,9)[:,None];nm=np.array([-(e-p)[1],(e-p)[0]]);nr.append((p+(e-p)*x+nm*.14*np.sin(pi*x),2.))
ROAD=nr
# ==== 第十次:木头不挖。屋子刚好填进树表面的凹处,路走在树的表面
from types import SimpleNamespace
from collections import Counter
from scipy.ndimage import map_coordinates
QIANG_={};DECKS=[];SPOT=[];CLIMB=[];LIFT=[]
def deckpt(D,k,off):return cyl(np.array([D.RI[k]+off]),np.array([D.PH[k]]),np.array([D.HH[k]]))[0]
OSTR=[(p,r_) for nm,p,r_,lv in TUBE if nm[0]=='o']
def tri(key,v,c,two=True):
    f=mesh.groups[key];c=mesh.rgb(c) if isinstance(c,str) else c
    for i in range(1,len(v)-1):
        f.append((v[0]+O3,v[i]+O3,v[i+1]+O3,c))
        if two:f.append((v[0]+O3,v[i+1]+O3,v[i]+O3,c))
def sheet_(Z,col,key):
    # Z: (m,n,3) 两面都看得到
    c=np.array(mesh.rgb(col),float) if isinstance(col,str) else col;c=np.broadcast_to(c,(Z.shape[0]-1,)+(Z.shape[1],3)) if np.ndim(c)<3 else c;E._strip(Z+O3,np.array(c),key,False);key!='ElderBark' and E._strip(Z[::-1]+O3,np.array(c)[::-1],key,False)
def deck(name,wp,bays,w0=3.6,sm=9):
    wp=np.array(wp,float);PH=np.arange(wp[0,0],wp[-1,0]+.2,.4);n=len(PH);HH=np.interp(PH,wp[:,0],wp[:,1]);x=(PH-PH[0])/(PH[-1]-PH[0]);B=np.zeros(n)
    for c,a,s_ in bays:B=np.maximum(B,a*np.exp(-np.abs((PH-c)/s_)**2.6))
    WW=(w0+B)*np.minimum(1,ease(np.minimum(x,1-x)/.07)*.3+.7)*(1+.08*np.sin(PH*.9)+.06*np.sin(PH*1.7));e_=np.max([env(PH,HH+k) for k in(-1,2,5,8)],0);RI=np.maximum(gaussian_filter1d(e_,sm,mode='nearest'),gaussian_filter1d(maximum_filter1d(e_,9),5,mode='nearest')-4)
    for p,r_ in OSTR:
        h=p[:,2]-F;c=p[:,:2]-axis(h);a=np.degrees(np.arctan2(c@T,c@S))%360;hr=np.hypot(*c.T)-r_-2
        for k in range(n):
            z=(np.abs(h-HH[k])<11)&(np.abs((a-PH[k]+180)%360-180)<np.degrees(r_/190)+2)&(hr>RI[k])
            if z.any():WW[k]=min(WW[k],max(2.,hr[z].min()-RI[k]))
    WW=np.minimum(WW,gaussian_filter1d(minimum_filter1d(WW,7),3)+1.);RO=RI+WW;cen=cyl(RI+np.minimum(WW*.5,2.),PH,HH);uu_=np.r_[0,np.cumsum(np.hypot(*np.diff(cen[:,:2],axis=0).T))];SG=prof(uu_,HH,tag='台 '+name);HH=zc(uu_,SG);FL=flat_(uu_,SG);cen[:,2]=HH+F;rec(name,WW.min(),uu_,cen,SG,'台');PATHS[-1]['off']=(WW-np.minimum(WW*.5,2.));PATHS[-1]['P'][:,2]=HH+F;PATHS[-1]['out']=cyl(RO-.4,PH,HH);D=SimpleNamespace(FLAT=FL,name=name,PH=PH,HH=HH,WW=WW,RI=RI,RO=RO,n=n,LO=np.zeros(n),HI=WW-.7);DECKS.append(D)
    Bn=np.clip((WW-4)/20,0,1.2);dp=2.2+27*Bn**1.1*(1+.2*np.sin(np.radians(PH)*13));walkmesh(uu_,cyl(np.maximum(RI-14,20),PH,HH)[:,:2],cyl(RO,PH,HH)[:,:2],[[a,b,p+F,q+F,n_] for a,b,p,q,n_ in SG],'bda06b','a08a58',1.)
    PATHS[-1]['segs']=[[a,b,p+F,q+F,n_] for a,b,p,q,n_ in SG]
    v=np.linspace(0,1,13);G_=[];Q=[]
    for x_ in v:
        z=-dp*x_**1.5-(.7*(x_>0));wl=gaussian_filter1d(env(PH-.31*dp*x_,HH+z),2,mode='nearest')-4;rb=np.abs(np.sin(np.radians(PH)*37+1.5*np.sin(np.radians(PH)*9)));r_=RO*(1-x_)+wl*x_-(RO-wl)*.42*np.sin(pi*x_)*(1-.25*Bn)+np.sin(pi*x_)**.7*(1.7*Bn+.2)*(rb**.7*2-1.1);G_.append(cyl(np.maximum(r_,30),PH-.31*dp*x_,HH+z-.25));Q.append(rb**.6)
    G_=np.stack(G_,1);q=np.stack(Q,1);c0=np.array(mesh.rgb('5d452f'),float);c1=np.array(mesh.rgb('a08052'),float);col=c0+(c1-c0)*(q*(.95-.4*v))[:,:,None];ms=np.exp(-(v/.2)**2)*(.6+.4*np.sin(np.radians(PH)*17+2)[:,None]);col=col+(np.array(mesh.rgb('6b8545'),float)-col)*np.clip(ms,0,.85)[:,:,None];E._strip(G_+O3,col[:-1],'ElderBark',False);pass
    tube(cyl(RO-.2,PH,HH+1.1),(.13+.03*np.sin(PH)),5,0,'6f8f4a')
    for k in range(1,n,2):tube(cyl(np.full(2,RO[k]-.2),np.full(2,PH[k]),HH[k]+np.array([-.1,1.1])),.06,4,0,'7a5c3b')
    k=2
    while k<n-2:
        lamp(cyl(np.array([RO[k]-.6]),np.array([PH[k]]),np.array([HH[k]+2.1]))[0],.55)
        if g.random()<.75:kk=min(n-1,k+int(g.integers(1,8)));y=np.linspace(0,1,8);ln=g.uniform(3,17);tube(cyl(np.full(8,RO[kk]+.4),PH[kk]+.25*np.sin(y*5+kk),HH[kk]-.4-ln*y),.5*(1-y)**.7+.1,5,0,'6d9a4c')
        k+=int(g.uniform(7,17))
    sl=np.diff(HH)/np.maximum(np.hypot(*np.diff(cyl(RI+2,PH,HH)[:,:2],axis=0).T),.01);print(name,'长',round(float(np.hypot(*np.diff(cyl(RI+2,PH,HH)[:,:2],axis=0).T).sum())),'高',HH[[0,-1]].round(),'坡',round(float(np.abs(sl).max()*100)),'%','宽',WW.max().round())
    return D

WALLS=['cfb078','c2a067','b8935c','c7a56e','a67c4c','cba377','a9a266'];WOOD=['8a6a45','7d5e3d','957347'];LEAF=['7cb25a','6aa658','8fbf62','5f9c5c','86a65a'];AWN=['e0a058','d98a5c','e8c878','b9cf7a','cf7f6a','8fb7a8']
def blob(w,h,kind):
    # 凹处的轮廓:底是平的地板,上面跟着木头歪着长,没有两个一样
    t=np.linspace(0,pi,41);a=g.normal(0,1,5);e=dict(洞=.8,缝=1.25,疤下=.62,夹角=1.5)[kind];lean=dict(洞=g.uniform(-.25,.5),缝=g.uniform(.1,.55),疤下=g.uniform(-.1,.2),夹角=g.choice([-.5,.55]))[kind]
    c,s=np.cos(t),np.sin(t);u=np.sign(c)*np.abs(c)**.8*w/2;v=np.abs(s)**e*h;k=1+.07*a[0]*np.sin(3*t+a[1])+.05*a[2]*np.sin(5*t+a[3])+.03*np.sin(9*t+a[4]);u=u*k+lean*v;v=v*(.55+.45*k)
    if kind=='疤下':v*=1+.22*c*np.sign(a[0])
    return np.column_stack([u,v]),lean
CARVE=[]
def quad(ix):
    gi,a,b=QI[ix];G_=GRID[gi][0];n_=G_.shape[1];return G_[a,b],G_[a+1,b],G_[a,(b+1)%n_],G_[a+1,(b+1)%n_]
def bil(Q4,x,y):return (Q4[0]*((1-x)*(1-y))[...,None]+Q4[1]*(x*(1-y))[...,None]+Q4[2]*((1-x)*y)[...,None]+Q4[3]*(x*y)[...,None])
def sdist(P,B):
    # 到轮廓的距离,里面是负的;还有最近的那个点
    A=B;D=np.roll(B,-1,0)-B;L2=np.maximum((D**2).sum(1),1e-9);t=np.clip(((P[:,None]-A[None])*D[None]).sum(2)/L2[None],0,1);N=A[None]+t[:,:,None]*D[None];d=np.linalg.norm(P[:,None]-N,axis=2);k=d.argmin(1);r=np.arange(len(P));y=P[:,1][:,None];y0=A[:,1][None];y1=(A+D)[:,1][None];x0=A[:,0][None];cr=((y0>y)!=(y1>y))&(P[:,0][:,None]<x0+D[:,0][None]*(y-y0)/np.where(np.abs(y1-y0)<1e-9,1e-9,y1-y0));ins=cr.sum(1)%2==1;return np.where(ins,-1,1)*d[r,k],N[r,k]
XY5=np.meshgrid(np.linspace(0,1,6),np.linspace(0,1,6),indexing='ij')
def niche(o,tn,out,w,h,fl,kind,cat,shelf=0.,cov=None,mind=None):
    # 不长出任何边:往树皮里面凹进去,墙在里面。洞口的深浅跟着真的树皮
    B,lean=blob(w,h,kind) if cov is None else (cov[0],cov[1])
    if cov is None:
        B,fl=fitB(B,h,cat,fl,kind=='缝' and g.random()<.45)
        if B is None:no('不够宽');return None
        w=float(np.ptp(B[:,0]))
    LAST.clear();LAST.update(fl=fl,w=w)
    n=len(B);cen=np.array([B[:,0].mean(),h*.42]);nr=B-np.array([B[:,0].mean(),h*.42]);nr/=np.linalg.norm(nr,axis=1)[:,None];t=np.linspace(0,1,n);up=np.clip(B[:,1]/(h*.6),0,1);Z_=np.array([0,0,1.])
    if cov is not None:
        fw=0.;ws=np.full(n,.9);md=1.
        surf=lambda u,v,off,flat=True:o+tn*np.asarray(u,float)[:,None]+Z_*np.asarray(v,float)[:,None]+out*np.asarray(off,float)[:,None]
        fr=.6;uu=np.linspace(B[-1,0],B[0,0],7);q=np.ones(n);lip=1.
        return front(B,lean,n,cen,surf,fr,ws,fw,md,up,t,q,lip,w,h,fl,kind,cat,shelf)
    ix=KQ.query_ball_point(o+Z_*h*.5,max(w,h)*.5+8);P=np.concatenate([bil([v[None,None] for v in quad(k)],*XY5).reshape(-1,3) for k in ix])-o if ix else np.zeros((0,3));u,v,d=P@tn,P[:,2],P@out;m=(d<2.5)&(d>-16)&(np.abs(u)<w+4)&(v>-3)&(v<h+4);u,v,d=u[m],v[m],d[m]
    if len(u)<60:return None
    M=np.full((60,60),-99.);np.maximum.at(M,(((u+30)/1.).astype(int).clip(0,59),((v+10)/1.).astype(int).clip(0,59)),d);ii=distance_transform_edt(M<-50,return_indices=True)[1];M=gaussian_filter(M[ii[0],ii[1]],.6);at=lambda q:map_coordinates(M,[q[:,0]+29.5,q[:,1]+9.5],order=1,mode='nearest');ws=gaussian_filter1d(np.minimum(at(B+nr*.4),at(B-nr*.3)),1.2,mode='nearest');md=float(np.median(ws))
    if ws.min()<md-3.6 or ws.max()>md+4.5:return None
    fw=float(ws.min())-1.25
    if md-fw>4.6:return None
    need=7.5 if cat=='公共' else 6.5 if cat=='店' or fl>1 else 5.5;dep=solid(o,tn,out,B,fw)
    if mind==4. and md<-2.2:no('离门阶太远');return None
    mind=mind or MIND[0]
    if dep<(need if mind is None else mind):no('深不够');return None
    LAST.update(dep=dep);ROOMS.append((o,tn,out,w,h,fw,min(dep,need)))
    ws=ws-.75;PB=np.vstack([B,B[:1]])[:-1];CARVE.append((o,tn,out,PB,fw,float(ws.max())+3.))
    c0,c1=np.array(mesh.rgb('3a291b'),float),np.array(mesh.rgb('7a5b3a'),float);k_=np.linspace(0,1,5);Z=np.stack([o+tn*B[:,:1]+Z_*B[:,1:]+out*((ws+.12)*(1-x_)+fw*x_)[:,None] for x_ in k_],1);cc=(c1+(c0-c1)*k_[None,:,None])*(.92+.12*np.sin(t*41+w))[:,None,None];E._strip(Z+O3,cc[:-1],'ElderBark',False)
    def surf(u,v,off,flat=True):
        u,v,off=[np.asarray(x,float) for x in(u,v,off)];return o+tn*u[:,None]+Z_*v[:,None]+out*(fw+off)[:,None]
    wb=float(np.mean(at(np.column_stack([np.linspace(-w*.4,w*.4,5),np.zeros(5)]))));fr=max(wb-fw,.6);uu=np.linspace(B[-1,0],B[0,0],7);sheet_(np.stack([surf(uu,0*uu+.02,0*uu-.1),surf(uu,0*uu+.02,0*uu+fr)],1),'a98a5c','Props');q=np.ones(n);lip=1.
    return front(B,lean,n,cen,surf,fr,ws,fw,md,up,t,q,lip,w,h,fl,kind,cat,shelf)
def front(B,lean,n,cen,surf,fr,ws,fw,md,up,t,q,lip,w,h,fl,kind,cat,shelf):
    # 墙:填满这个轮廓
    LAST['surf']=surf;LAST['fr']=fr;LAST['shelf']=shelf
    wall=g.choice(WALLS,p=[.24,.22,.2,.14,.08,.07,.05]);w2=np.array(mesh.rgb(wall),float);S1=lambda u,v,o:surf(np.atleast_1d(np.asarray(u,float)),np.atleast_1d(np.asarray(v,float)),np.full(np.size(u),float(o)),True)
    c=S1(cen[0],cen[1],.12)[0];R1=S1(B[:,0],B[:,1],.12)
    for i in range(n-1):tri('Props',[c,R1[i],R1[i+1]],tuple(w2*(1+.05*np.sin(i*2.3+w))))
    tri('Props',[c,R1[-1],R1[0]],tuple(w2))
    def half(v):
        # 在高 v 的地方,墙从哪到哪
        i=np.flatnonzero(np.diff(np.sign(B[:,1]-v)));z=[np.interp(v,sorted((B[j,1],B[j+1,1])),(B[j,0],B[j+1,0]) if B[j,1]<B[j+1,1] else (B[j+1,0],B[j,0])) for j in i];return (min(z),max(z)) if len(z)>1 else (0,0)
    wd=g.choice(WOOD)
    for j in range(int(np.clip(round(w/2.6),2,5))):
        # 竖着的木条,是弯的树枝
        k=(j+g.uniform(.3,.7))/np.clip(round(w/2.6),2,5);V=np.linspace(0,h,9);U=[]
        for v in V:a,b=half(max(v,.05));U.append((a+(b-a)*k if b-a>1. else None))
        z=[(u_,v) for u_,v in zip(U,V) if u_ is not None]
        if len(z)>2:z=np.array(z);tube(S1(z[:,0]+.12*np.sin(z[:,1]*1.7+j),z[:,1],.2),.11+.03*np.sin(np.arange(len(z))),5,0,wd)
    for f_ in range(1,fl):
        z_=2.95*f_;a,b=half(z_);uu=np.linspace(a,b,8);tube(S1(uu,z_+.15*np.sin(uu),.25),np.full(8,.2),5,0,wd)
    # 门:跟着边歪一点;窗:每一扇都不同
    a,b=half(1.9);sg=g.choice([-1,1]);ud=(a+b)/2+sg*(b-a)*g.uniform(.12,.27);D_=np.array([[-.62,.03],[-.66,1.5],[-.4,2.12],[.12,2.3],[.52,2.],[.62,1.4],[.6,.03]])*[1,1.];D_[:,0]+=D_[:,1]*lean*.3+ud;tri('Props',list(S1(D_[:,0],D_[:,1],.3)),g.choice(['6f4f34','5f6b46','7b4e38']));tube(S1(D_[:,0],D_[:,1],.34),np.full(7,.11),5,0,wd)
    WN=[(ud,1.2,1.2)];nw=int(np.clip(w*h/17+g.uniform(-.4,1.),1,4))+(1 if cat!='住家' else 0);u0,u1=B[:,0].min(),B[:,0].max();done=0
    for _ in range(90):
        if done>=nw:break
        v=g.uniform(1.2,max(1.4,h*.86));a,b=half(v)
        if b-a<1.5:continue
        s_=(g.uniform(1.15,1.7)*min(1,w/7) if done==0 and _<40 else g.choice([.45,.65,.9],p=[.35,.4,.25]))*(1.25 if cat!='住家' and v<2.6 else 1);u=g.uniform(a+s_*.9+.25,b-s_*.9-.25) if b-a>2*s_+.9 else (a+b)/2
        if b-a<2*s_+.3:s_=(b-a)*.32
        if any(np.hypot((u-x_)*1.,(v-y_)*.9)<s_+r_+.3 for x_,y_,r_ in WN) or abs(v-2.95)<s_*.6 and fl>1:continue
        k=11;an=np.arange(k)*tau/k;st=g.uniform(.7,1.9);z_=1+.12*np.sin(2*an+w*7+done)+.08*np.sin(3*an+h*5);pg=np.column_stack([u+np.cos(an)*s_*z_/st**.4,v+np.sin(an)*s_*z_*st**.5]);pg[:,0]+=(pg[:,1]-v)*lean;tri('ElderGlow',list(S1(pg[:,0],pg[:,1],.3)),g.choice(['ffd77e','ffcf6e','ffe08c','ffc864']));pp=np.vstack([pg,pg[:1]]);tube(S1(pp[:,0],pp[:,1],.33),np.full(k+1,.09),4,0,wd);WN.append((u,v,s_));done+=1
    if shelf:
        # 门前长出来的一片木台
        uu=np.linspace(-w*.58,w*.58,11);x=uu/(w*.58);dp=shelf*(1-np.abs(x)**2.4)*(1+.16*np.sin(uu+w))+.05;dp=dp+fr;top=np.stack([surf(uu,0*uu,0*uu+fr-1.5),surf(uu,0*uu,0*uu+fr),surf(uu,0*uu,dp-.5),surf(uu,0*uu,dp)],1);sheet_(top,'b99c68','Props');un=np.stack([surf(uu,0*uu,dp,True),surf(uu,0*uu-.35,dp+.1,True),surf(uu*.8,0*uu-1.7,fr+(dp-fr)*.55),surf(uu*.5,0*uu-3.6,0*uu+fr-1.2)],1);sheet_(un,'7a5f40','ElderBark');tube(surf(uu[1:-1],0*uu[1:-1]+1.,dp[1:-1]-.15,True),np.full(9,.12),5,0,'6f8f4a')
        for i in range(1,10,2):tube(surf(np.full(2,uu[i]),np.array([0.,1.]),np.full(2,dp[i]-.15),True),[.09,.08],4,0,wd)
    if cat!='住家':
        # 叶子遮棚和摆出来的东西
        ua=ud-sg*min(2.3,w*.24);x=np.linspace(-1,1,7);W=min(2.2,w*.2);aw=np.stack([surf(ua+x*W,np.full(7,2.75),np.full(7,.3),True),surf(ua+x*W*1.1,2.5-.12*np.abs(x),np.full(7,1.2),True),surf(ua+x*W*1.05,2.05-.3*np.abs(x),1.95-.35*x*x,True)],1);sheet_(aw,g.choice(AWN if cat=='店' else LEAF),'Props')
        for x_ in(-.6,.1,.7):
            o=surf(np.array([ua+x_*W]),np.array([.0]),np.array([1.3]),True)[0];X=np.array([1.,0,0]);Y=np.array([0,1.,0]);patch([ringat(o,X,Y,.55,0,8),ringat(o,X,Y,.66,.7,8),ringat(o,X,Y,.05,.95,8)],g.choice(['b98a52','c76f4a','d9b24f','7fa05a']))
    # 屋檐垂下来的一排叶子
    for i in range(3,n-3):
        if up[i]<.45 or g.random()<.18:continue
        ln=g.uniform(.45,1.);v_=np.array([[B[i,0]-.34,B[i,1]+.1],[B[i,0]+.34,B[i,1]+.1],[B[i,0]+.08,B[i,1]-ln]]);tri('Props',list(surf(v_[:,0],v_[:,1],np.full(3,ws[i]-fw-.15)+[0,0,.2])),g.choice(LEAF))
    LAST['wall']=(float(fw),float(fr))
    LAST['door']=surf(np.array([ud]),np.array([0.]),np.array([fr+(.9 if shelf else .8)]),True)[0]
    lamp(surf(np.array([ud+sg*1.0]),np.array([2.1]),np.array([.5]),True)[0],.3)
    if g.random()<.6:
        # 从屋檐垂下来的藤
        for _ in range(int(g.integers(1,4))):i=int(g.integers(5,n-5));y=np.linspace(0,1,6);ln=min(B[i,1]*.55,g.uniform(1,3.2));tube(surf(B[i,0]+.2*np.sin(y*4),B[i,1]+.3-ln*y,np.full(6,ws[i]-fw+.1)),.13*(1-y)+.05,4,0,'6d9a4c')
    return B,ud,round(md-fw,1)
def tsurf(ph,h0,w,h):
    # 树干上的一处:先量平这一小块树皮
    r0=float(np.max(env(ph+np.linspace(-1,1,9)[:,None]*w*.42/2.9,h0+np.linspace(.06,.85,7)[None]*h)))+.2;a0=np.radians(ph);out=np.r_[np.cos(a0)*S+np.sin(a0)*T,0];tn=np.r_[-np.sin(a0)*S+np.cos(a0)*T,0];o=cyl(np.array([r0]),np.array([ph]),np.array([h0]))[0];o1=cyl(np.array([float(env(ph,h0+h))]),np.array([ph]),np.array([h0+h]))[0]
    def surf(u,v,off,flat):
        u,v,off=[np.asarray(x,float) for x in(u,v,off)]
        if flat:return o+tn*u[:,None]+np.array([0,0,1.])*v[:,None]+out*off[:,None]
        f=ph+np.degrees(u/r0);return cyl(np.max([env(f+d,h0+v) for d in(-.5,0,.5)],0)+off,f,h0+v)
    return surf,r0,o,out
def spread_(ph,h,w,hh):e=env(ph+np.linspace(-1,1,9)[:,None]*w*.5/2.9,h+np.linspace(0,1,6)[None]*hh);return float(np.ptp(e)),float(e.mean())
def free(ph,h,w,hh,gap=1.6):
    for a,b,w2,h2 in SPOT:
        du=abs((a+.31*(h-b)-ph+180)%360-180)*2.9
        if du<(w+w2)/2+gap and h<b+h2+gap+1.2 and h+hh+gap+1.2>b:return False
    return True
def clearO(o,r):return not any((np.linalg.norm(p_-o,axis=1)-r_).min()<r for p_,r_ in OSTR)
# 找一个水能干净落下的地方:不碰木头,不碰路,洞口附近的树皮要平顺,落点在池子里
VW=8.6;_zp=float(ground(np.array([[POOL.centroid.x,POOL.centroid.y]]))[0])
def _wpath(f,hh,v=VW):
    hl=hh-7.2;r0=float(np.max([env(f+a_,hl+b_) for a_ in(-1,0,1) for b_ in(-2,0,2)]))+1.2;t=np.sqrt((F+hl-_zp-.7)/4.9)*np.linspace(0,1,60)**.75;z=hl-4.9*t*t;return r0+v*t,z
def _wscore(f0,hh):
    bad=0.
    for df in(-3.,-1.5,0,1.5,3.):
        r,z=_wpath(f0+df,hh);P=cyl(r,np.full(60,f0+df),z);bad+=np.clip(1.6-inwood(P)[6:],0,3).sum()
        for D in DECKS:
            dp=np.abs((D.PH[None]-(f0+df)+180)%360-180)<1.5;dz=(D.HH[None]-z[:,None]<3)&(D.HH[None]-z[:,None]>-5);m_=dp&dz&(D.RO[None]+1.8>r[:,None]);bad+=3*m_.any(1).sum()
        if not POOL.buffer(-6).contains(sh.Point(*P[-1,:2])):bad+=25
    E_=np.array([[float(env(f0+a_,hh+b_)) for a_ in range(-5,6)] for b_ in range(-9,11,3)]);hd=min([abs(float(D.HH[k])-hh) for D in DECKS for k in np.flatnonzero(np.abs((D.PH-f0+180)%360-180)<6)] or [99]);bad+=1.2*np.abs(np.diff(E_,axis=1)).max()+.5*np.ptp(E_)+(40 if hd<13 else 0);return bad
_b=min((_wscore(f_,h_),f_,h_) for f_ in np.arange(96.,122.,1.5) for h_ in range(140,200,6));WF,WH=float(_b[1]),float(_b[2]);print('瀑布出口',_b)
_r,_z=_wpath(WF,WH);HOME=[];BODY=[(np.r_[p_[k_,:2],p_[k_,2]+1.],3.2) for p_ in PASS for k_ in range(0,len(p_),6)]+[(cyl(_r[k_:k_+1],np.array([WF]),_z[k_:k_+1])[0],9.) for k_ in range(0,60,3)]+[(cyl(np.array([float(env(WF,WH))-4]),np.array([WF]),np.array([WH]))[0],14.)]
def reg(nm,cat,grp,on,o,f,w,h,fl,kind,B=None,dp=None):
    if 'dep' in LAST:QIANG_[len(HOME)+1]=dict(fw=round(LAST['wall'][0],3),fr=round(LAST['wall'][1],3))
    HOME.append({**({'树冠里':True} if '大枝' in on and incr(o+np.array([0,0,3.])) else {}),'门前的点':(LAST['door']+O3).round(2).tolist(),**({'最多往里':round(LAST['dep'],1)} if 'dep' in LAST else {}),**LAST.get('more',{}),'轮廓':B.round(2).tolist(),'地板海拔':round(float(o[2]+O3[2]),2),'墙离洞口':dp,'编号':len(HOME)+1,'类':cat,'名字':nm,'群':grp,'在':on,'凹处':kind,'地板中心':(o+O3).round(2).tolist(),'宽':round(float(LAST.get('w',w)),1),'高':round(float(h),1),'层数':int(LAST.get('fl',fl)),'门朝':round(float(atan2(f[1],f[0])%tau),3)})
def dims(cat,sz=0):
    if sz:return (g.uniform(10,12.5),g.uniform(5.6,7),1,'疤下') if sz==1 else (g.uniform(9.5,12),g.uniform(8,9.8),2,'洞')
    k=g.choice(['洞','缝','疤下','夹角'],p=[.42,.24,.2,.14]);return dict(洞=(g.uniform(5.4,10.5),g.uniform(3.8,9)),缝=(g.uniform(4.3,6.4),g.uniform(6.6,13)),疤下=(g.uniform(8.,13),g.uniform(3.5,4.8)),夹角=(g.uniform(5.8,11),g.uniform(4.6,9.5)))[k]+(0,k)
def trunk(grp,ph,h,cat,nm,sz,shelf,gap=9.,D_=None):
    w,hh,fl,kd=D_ or dims(cat,sz);fl=fl or (2 if hh>6.1 else 1);sp,mn=spread_(ph,h,w,hh)
    if sp>(8.5 if sz else 5.) or not free(ph,h,w,hh,gap):return False
    _,r0,o,out=tsurf(ph,h,w,hh);tn=np.array([-out[1],out[0],0.])*np.sign(np.array([-out[1],out[0]])@(-np.sin(np.radians(ph))*S+np.cos(np.radians(ph))*T))
    if not clearO(o+out*2+[0,0,hh*.5],max(w,hh)*.5+1.5):return False
    for D in DECKS:
        d=np.abs(D.PH-ph)*2.9<w*.5+1;z=D.HH[d]
        if len(z) and ((z>h+.4)&(z<h+hh+2.5)).any():return False
        if shelf and len(z) and ((z<=h+.4)&(z>h-3.)).any():return False
        d=np.abs(D.PH-ph)*2.9<max(w*.3,2.)
        if not shelf and d.any() and (np.abs(D.HH[d]-h)<1.5).any() and np.abs(D.HH[d]-h).max()>.02:return no('门前不平')
        if not shelf and d.any() and (np.abs(D.HH[d]-h)<.05).all() and np.abs(D.RI[d]-float(env(ph,h+1.))).min()>7:return no('离路太远')
    X=None
    if shelf:
        X=homelink(ph,h,w)
        if X is None or np.hypot(*(X.cen[-1]-o)[:2])>5.5:return no('路')
    if 1:
        for p_ in CLIMB:
            if (np.linalg.norm(p_-(o+out*1.5+[0,0,hh*.45]),axis=1)<max(w,hh)*.5+.6).any():return False
    Bq=niche(o,tn,out,w,hh,fl,kd,cat,shelf)
    if Bq is None:return False
    w=LAST['w'];SPOT.append((ph,h,w,hh));BODY.append((o,w*.6));reg(nm,cat,grp,'树干表面',o,out,w,hh,fl,kd,Bq[0],Bq[2])
    if X is not None:drawroute(X,'到%d'%len(HOME),'家路')
    joinup(np.array(HOME[-1]['门前的点'])-O3,None,1.8,9.,('台','家路'),'门前')
    return True
# ---- 路:沿着树皮走。平一点的一段段台子,中间用浅台阶接起来,有岔路,有走不通的
DK={}
for nm,wp,bays,w0 in(
 ('二段',[(50,103),(64,94),(80,84)],[(70,4,3)],3.),
 ('木湾',[(12,104),(30,106),(47,105)],[(24,15,8),(39,9,5)],3.8),('木湾中',[(24,131),(36,134),(52,139)],[(33,11,6),(51,2.8,3)],3.),('木湾上',[(12,158),(20,159),(31,163)],[(21,9,5)],2.6),
 ('过水',[(66,118),(84,124),(101,127),(112,133)],[(77,8,5)],3.4),('西段',[(112,133),(128,148),(146,157),(164,172)],[(131,7,5),(153,3,3)],3.2),
 ('避风弯',[(118,232),(134,220),(148,208),(164,196)],[(147,13,6)],3.2),('中段',[(60,268),(74,262),(88,252),(100,246)],[(66,8,5)],3.),('死路',[(66,300),(74,309),(81,311)],[(79,4,2)],2.2),
 ('静处',[(84,346),(93,351),(108,358)],[(95,10,6)],2.8),('高处',[(108,398),(122,404),(136,396)],[(128,8,5)],2.8),('向阳',[(128,436),(141,441),(152,452),(170,461)],[(144,14,8),(163,7,4)],3.4),('最高',[(98,489),(109,492)],[(103,7,4)],2.6),
 ('背面路',[(182,176),(204,170),(226,168)],[(207,4,4)],2.8),('背面低',[(234,66),(258,70),(284,75)],[(262,6,6)],3.),('背风',[(226,168),(243,176),(262,181)],[(243,12,7)],3.4),('背面上',[(262,181),(282,200),(300,214),(318,222)],[(286,5,4)],2.8),('东面',[(326,236),(342,244),(357,250)],[(338,10,5)],3.),('背面高',[(292,330),(307,342),(322,346)],[(309,9,5)],3.)):DK[nm]=deck(nm,wp,bays,w0)
CQ=[]
def route(pts,w,sm=.375,tail=.6):
    P=[list(map(float,p)) for p in pts];a0,h0=P[0];a1,h1=P[-1];R=abs(h1-h0);sg0=np.sign(a1-a0) or 1.
    for it in range(80):
        A=[p[0] for p in P];ph=[];lg=[]
        for i in range(len(A)-1):n=max(int(abs(A[i+1]-A[i])*2.9/.8),3);x=np.linspace(0,1,n,endpoint=i==len(A)-2);ph.append(A[i]+(A[i+1]-A[i])*x);lg.append(np.full(n,i))
        ph=np.concatenate(ph);lg=np.concatenate(lg)
        if it==0:hh=np.interp(np.r_[0,np.cumsum(np.abs(np.diff(ph)))],np.r_[0,np.cumsum(np.abs(np.diff(A)))],np.linspace(h0,h1,len(A))) if len(A)>1 else np.full(len(ph),h0)
        else:hh=np.interp(np.linspace(0,1,len(ph)),np.linspace(0,1,len(hh)),hh)
        for _ in range(3):
            e=np.max([env(ph+d,hh+k) for d in(-.7,0,.7) for k in(-1,1,3)],0);r=np.maximum(gaussian_filter1d(e,5,mode='nearest'),gaussian_filter1d(maximum_filter1d(e,7),4,mode='nearest')-1)+.2
            for _2 in range(6):
                q=cyl(r+w/2,ph,hh);d=np.minimum(inbark(q+[0,0,1.1]),inbark(q+[0,0,2.]));p_=np.clip(w/2+.35-d,0,6)
                if p_.max()<.05:break
                r=r+gaussian_filter1d(maximum_filter1d(p_,5),1.5,mode='nearest')
            cen=cyl(r+w/2,ph,hh);u=np.r_[0,np.cumsum(np.maximum(np.hypot(*np.diff(cen[:,:2],axis=0).T),1e-3))]
            T_=[i for i in range(1,len(A)-1) if (A[i]-A[i-1])*(A[i+1]-A[i])<0];ut=[float(u[np.argmax(lg==i)]) for i in T_]
            fl_=[(0,.6)]+[(t-1.4,t+1.4) for t in ut]+[(u[-1]-tail,u[-1])];k=[(0,0.)];c=0.
            for (p0,p1),(q0,q1) in zip(fl_[:-1],fl_[1:]):k.append((p1,c));c+=max(q0-p1,.01);k.append((q0,c))
            k.append((u[-1],c));k=np.array(k);hh=h0+(h1-h0)*np.interp(u,k[:,0],k[:,1])/c
        if R<=sm*c-.3 or R<.05:break
        if len(P)==2:P.insert(1,[a1+sg0*1.2,0])
        else:
            i=1+it%(len(P)-2);P[i][0]+=(np.sign(P[i][0]-P[i-1][0]) or sg0)*1.1
    else:return None
    segs=prof(u,hh,UPS,'上树 %s'%(pts[0],));z=zc(u,segs);ex=np.zeros(len(u));lane=np.zeros(len(u));up=1 if h1>=h0 else -1
    for t in ut:
        d=u-t;low=(d<0) if up>0 else (d>=0);e=(w+.15)*(1-ease((np.abs(d)-3)/7.));e=np.where(np.abs(d)<10,e,0);lane=np.maximum(lane,np.where(low,e,0));ex=np.maximum(ex,np.where(low,e,np.where(np.abs(d)<1.4,w+.15,0)))
    s1=np.sign(A[-1]-A[-2])
    if h1>h0+3 and w>1.8:
        for D in DECKS:
            for k,sd in((0,1),(-1,-1)):
                if abs((D.PH[k]-a1+180)%360-180)<3 and abs(D.HH[k]-h1)<3 and s1!=sd:
                    q=D.WW[:13] if k==0 else D.WW[-13:];off=float(min(q.max(),6.))+.3;d=u[-1]-u;e=off*(1-ease((d-8)/8.));lane=np.maximum(lane,e);ex=np.maximum(ex,e)
    return SimpleNamespace(ph=ph,h=z,u=u,r=r,ro=r+w+ex,segs=segs,cen=cyl(r+w/2+lane,ph,z),w=w,ut=ut,R=R,ends=(tuple(pts[0]),tuple(pts[-1])))
def clash(X,skip=5.):
    m=(X.u>skip)&(X.u<X.u[-1]-3);p,z=X.ph,X.h
    for a,b,w2,h2 in SPOT:
        if (m&(np.abs((a+.31*(z-b)-p+180)%360-180)*2.9<w2/2+1.)&(z>b-3.)&(z<b+h2+.8)).any():return True
    C_=X.cen[m]
    if len(C_)<2:return False
    for Y in PATHS:
        if Y['kind'] not in('主路','家路','台'):continue
        Q=Y['P'];
        if np.abs(Q-C_.mean(0)).min(0).max()>60:continue
        k=cKDTree(Q[:,:2]);d,i=k.query(C_[:,:2]);dz=np.abs(Q[i,2]-C_[:,2])
        if ((d<(X.w+Y['w'])/2+.4)&(dz<2.9)).any():return True
    if (inbark(X.cen[2:-6]+[0,0,1.2])<.25).any():return True
    return not all(clearO(q+[0,0,1.2],1.6) for q in C_[::3])
def gapto(p):
    b=1e9
    for Y in PATHS:
        if Y['kind'] in('台','主路'):
            q=Y['P'];m=np.abs(q[:,2]-p[2])<.12
            if m.any():b=min(b,float(np.hypot(*(q[m][:,:2]-p[:2]).T).min()))
    return b
JF=[]
def joinup(p,skip,w=2.,lim=21.,ks=('台','主路'),kd='接头'):
    # 两段路的头差几步的地方,补一块平的
    b=(1e9,None)
    for Y in PATHS:
        if Y['kind'] not in ks or Y is skip:continue
        q=Y['P'];m=np.abs(q[:,2]-p[2])<.12
        if m.any():d=np.hypot(*(q[m][:,:2]-p[:2]).T);k=int(np.argmin(d));b=min(b,(float(d[k]),tuple(q[m][k])))
    if b[1] is None or b[0]>lim:print('头接不上',p.round(1),b[0]);JF.append(np.array(p));return
    if b[0]>.6:
        a=np.array(p);q=np.array(b[1]);v=q-a;v[2]=0;v/=np.linalg.norm(v);n=max(int(b[0]/.6),2)+1;P=np.linspace(a-v*.8,q+v*.8,n+2);P[:,2]=np.linspace(a[2],q[2],n+2);strip(P,w,kd,kd,rail=0,lampd=0,fix=False)
def drawroute(X,nm,kind):
    ri=cyl(X.r-2.5,X.ph,X.h);ro=cyl(X.ro,X.ph,X.h);SF=[[a,b,p+F,q+F,n_] for a,b,p,q,n_ in X.segs];walkmesh(X.u,ri[:,:2],ro[:,:2],SF,'b99a68','937650',.7);n=len(X.u);sheet_(np.stack([cyl(X.ro,X.ph,X.h-.45),cyl(X.ro-.1,X.ph,X.h-.8),cyl(X.r+X.w*.4,X.ph,X.h-1.7),cyl(np.minimum(env(X.ph,X.h-3)-1,X.r),X.ph,X.h-3.4)],1),'6f5538','ElderBark');tube(cyl(X.ro-.1,X.ph,X.h+1.1)[::2],.11,5,0,'6f8f4a')
    for k in range(5,n-3,int(g.integers(12,20))):lamp(cyl(np.array([X.ro[k]-.15]),X.ph[k:k+1],X.h[k:k+1]+1.9)[0],.42)
    for k in range(2,n-1,4):tube(cyl(np.full(2,X.ro[k]-.1),np.full(2,X.ph[k]),X.h[k]+np.array([-.1,1.1])),.06,4,0,'7a5c3b')
    CLIMB.append(X.cen);CQ.append(np.column_stack([X.ph,X.h,flat_(X.u,X.segs)]));rec(nm,X.w,X.u,X.cen,SF,kind);Y_=PATHS[-1];joinup(X.cen[0],Y_,min(X.w,2.));kind=='主路' and joinup(X.cen[-1],Y_)
def climb(pts,w=2.2,say=True,nm='主路',kind='主路'):
    X=route(pts,w)
    if X is None:print('台阶排不下',pts);return
    cl_=clash(X);drawroute(X,nm,kind);
    if say:print('台阶',pts[0],pts[-1],'高',round(X.R),'长',round(float(X.u[-1])),'撞' if cl_ else '')
    return X
def WPTS():return np.vstack([np.column_stack([D.PH,D.HH,D.FLAT]) for D in DECKS]+CQ[:NC])
def homelink(ph,h,wd,tries=14):
    # 找一条走得到这间屋的小路:从主路的平台出发
    W=WPTS();W=W[W[:,2]>.5];du=((W[:,0]-ph+180)%360-180)*2.9;dh=W[:,1]-h;d=np.hypot(du,dh);tl=wd*.5+.8;m=(np.abs(du)>tl+1.5)&(np.abs(du)<66)&(np.abs(dh)<=.36*(np.abs(du)-tl)-.3);k=np.flatnonzero(m);k=k[np.argsort(d[k])]
    n=0;seen=[]
    for j in k:
        if any(abs(du[j]-a)<4 and abs(dh[j]-b)<4 for a,b in seen):continue
        seen.append((du[j],dh[j]));n+=1
        if n>tries:return None
        X=route([(ph+du[j]/2.9,W[j,1]),(ph,h)],1.5,tail=tl)
        if X is not None and gapto(X.cen[0])<8 and not clash(X):return X
    return None
NC=10**6
for p in([(50,103),(47,105)],[(12,104),(2,118),(24,131)],[(52,139),(66,118)],[(52,139),(31,163)],[(164,172),(176,184),(164,196)],[(164,172),(182,176)],[(118,232),(100,246)],[(60,268),(49,284),(66,300)],[(81,311),(98,329),(84,346)],[(108,358),(125,379),(108,398)],[(136,396),(149,417),(128,436)],[(128,436),(112,457),(124,473),(109,491)],[(98,489),(86,507),(100,524),(114,540)],[(284,75),(300,88),(246,125),(292,155),(262,181)],[(318,222),(326,236)],[(357,250),(369,265),(352,280),(367,296),(350,312),(362,326),(322,346)]):climb(p)
# 每条大根的路走到树脚,自己接到最近的一段主路
# ---- 自动找路:在离树皮不远的地方,一步最多升三分之一,不急转弯,不穿过木头和别的路
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def voxroute(box,src,dst,nm,w=2.,band=(2.1,6.),kinds=('主路','台','树根','枝路','侧路','家路','木桥'),near=9.,kind='主路',maxd=900,steep=1):
    x0,x1,y0,y1,z0,z1=box;H=3.;nx,ny,nz=int((x1-x0)/H)+1,int((y1-y0)/H)+1,int(z1-z0)+1;D_=np.full((nx,ny,nz),50.,'f4');DE=D_.copy();gx=x0+H*np.arange(nx);gy=y0+H*np.arange(ny);gz=z0+np.arange(nz)
    pad=band[1]+2.
    for cx,cy,cz,r,f in WOODP:
        if not(x0-r-pad<cx<x1+r+pad and y0-r-pad<cy<y1+r+pad and z0-r*f-pad<cz<z1+r+pad):continue
        i0,i1=np.searchsorted(gx,[cx-r-pad,cx+r+pad]);j0,j1=np.searchsorted(gy,[cy-r-pad,cy+r+pad]);k0,k1=np.searchsorted(gz,[cz-(r+pad)*f,cz+r+pad])
        if i0>=i1 or j0>=j1 or k0>=k1:continue
        dz=gz[k0:k1]-cz;dz=np.where(dz<0,dz/f,dz);d=np.sqrt(((gx[i0:i1]-cx)**2)[:,None,None]+((gy[j0:j1]-cy)**2)[None,:,None]+(dz**2)[None,None,:]).astype('f4')-.97*r;b=D_[i0:i1,j0:j1,k0:k1];np.minimum(b,d,out=b);b=DE[i0:i1,j0:j1,k0:k1];np.minimum(b,d+.1*r,out=b)
    up=np.minimum(np.roll(D_,-1,2),np.roll(D_,-2,2));ok=(D_>band[0])&(up>1.2);nearw=D_<band[1]
    G2=np.stack(np.meshgrid(gx,gy,indexing='ij'),-1);gr=ground(G2.reshape(-1,2)).reshape(nx,ny);ok&=gz[None,None,:]>gr[:,:,None]+.0;nearw|=gz[None,None,:]<gr[:,:,None]+1.6
    S_=np.array([p for p,_ in src]);ends=np.vstack([S_]+[np.asarray(d)[None] for d in dst.values()]);KE=cKDTree(ends)
    # 别的路和台子要让开
    ok0=ok;ok=np.ones(ok0.shape,bool)&(gz[None,None,:]>gr[:,:,None])
    for Y in PATHS:
        if Y['kind'] not in kinds:continue
        q=Y['P'];q=q[(q[:,0]>x0-5)&(q[:,0]<x1+5)&(q[:,1]>y0-5)&(q[:,1]<y1+5)&(q[:,2]>z0-6)&(q[:,2]<z1+6)]
        if not len(q):continue
        q=q[KE.query(q)[0]>near] if Y['kind']!='台' else q;rad=(6. if Y['kind']=='台' else Y['w']/2+w/2+.7)
        for p in q[::2]:
            i0,i1=np.searchsorted(gx,[p[0]-rad,p[0]+rad]);j0,j1=np.searchsorted(gy,[p[1]-rad,p[1]+rad]);k0,k1=np.searchsorted(gz,[p[2]-(4.6 if Y['kind']=='台' else 3.3),p[2]+(2.9 if Y['kind']!='台' else 2.9)]);ok[i0:i1,j0:j1,k0:k1]=False
    for b,bw in BODY:
        i0,i1=np.searchsorted(gx,[b[0]-bw-2,b[0]+bw+2]);j0,j1=np.searchsorted(gy,[b[1]-bw-2,b[1]+bw+2]);k0,k1=np.searchsorted(gz,[b[2]-4,b[2]+bw*1.6+3])
        if i0<i1 and j0<j1:ok[i0:i1,j0:j1,k0:k1]=False
    FR=ok;ok=ok0&ok;F_=ok&nearw
    def bk(M,v0):
        c=np.argwhere(M);P=np.column_stack([gx[c[:,0]],gy[c[:,1]],gz[c[:,2]]]);a=np.minimum(inbark(P+[0,0,1.]),inbark(P+[0,0,2.]));d,i=KQ.query(P);k=(a<v0)|((QN[i,2]<-.55)&(P[:,2]>ground(P[:,:2])+4.)&(d<band[1]+3));M[tuple(c[k].T)]=False;return M
    F_=bk(F_,.7)
    # 起点和终点附近放宽一点
    def cells(p,R=4.5,out=None):
        i0,i1=np.searchsorted(gx,[p[0]-R,p[0]+R]);j0,j1=np.searchsorted(gy,[p[1]-R,p[1]+R]);k=int(np.clip(round(p[2]-z0),0,nz-1));r_=[(i,j,min(k+q_,nz-1)) for q_ in(0,1) for i in range(i0,i1) for j in range(j0,j1) if np.hypot(gx[i]-p[0],gy[j]-p[1])<R and DE[i,j,k]>-1.2 and (out is None or (np.array([gx[i],gy[j]])-p[:2])@out[:2]>.3)];return r_
    for p in ends:
        i0,i1=np.searchsorted(gx,[p[0]-15,p[0]+15]);j0,j1=np.searchsorted(gy,[p[1]-15,p[1]+15]);k0,k1=np.searchsorted(gz,[p[2]-7,p[2]+7]);k1=min(k1,nz-3);b=DE[i0:i1,j0:j1,k0:k1];F_[i0:i1,j0:j1,k0:k1]|=(b>.1)&(DE[i0:i1,j0:j1,k0+2:k1+2]>1.)&FR[i0:i1,j0:j1,k0:k1]&(b<9)
    sc_=[];tc={}
    for p,o in src:
        for c in cells(p,5.,o):F_[c]=True;sc_.append((c,p))
    for k,p in dst.items():
        tc[k]=cells(np.asarray(p))
        for c in tc[k]:F_[c]=True
    idx=np.full(F_.shape,-1,np.int32);C_=np.argwhere(F_);idx[tuple(C_.T)]=np.arange(len(C_));n=len(C_);MV=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)];Rr=[];Cc=[];Vv=[]
    for d2,(a,b) in enumerate(MV):
        for dz in(-1,0,1):
            t=C_+[a,b,dz];m=(t[:,0]>=0)&(t[:,0]<nx)&(t[:,1]>=0)&(t[:,1]<ny)&(t[:,2]>=0)&(t[:,2]<nz);f=np.flatnonzero(m);j=idx[tuple(t[f].T)];f=f[j>=0];j=j[j>=0];ln=H*np.hypot(a,b)
            for tr in(-1,0,1):Rr.append(f*8+(d2+tr)%8);Cc.append(j*8+d2);Vv.append(np.full(len(f),ln+(1.2 if tr else 0)+.4*abs(dz),'f4'))
    A=coo_matrix((np.concatenate(Vv),(np.concatenate(Rr),np.concatenate(Cc))),shape=(n*8,n*8)).tocsr();so={}
    for c,p in sc_:
        for d in range(8):so[int(idx[c])*8+d]=p
    if not so:print('找路 没有起点',nm);return list(dst)
    ds,pr,_=dijkstra(A,indices=list(so),min_only=True,return_predecessors=True);par={};miss=[];endp={}
    pos=lambda c:np.array([gx[C_[c][0]],gy[C_[c][1]],gz[C_[c][2]]])
    kids={};roots={}
    for k,p in sorted(dst.items(),key=lambda t:min([ds[int(idx[c])*8+d] for c in tc[t[0]] for d in range(8)] or [1e9])):
        b=min([(ds[int(idx[c])*8+d],int(idx[c])*8+d) for c in tc[k] for d in range(8)] or [(np.inf,0)])
        if not b[0]<maxd:miss.append(k);continue
        s_=b[1];endp[k]=s_//8;L_=[]
        while s_>=0 and s_ not in so:
            q=int(pr[s_]);L_.append((s_//8,q//8));s_=q
        # 已经有路的格子就并进去
        for a,q in L_:
            if a in par:break
            par[a]=q
        roots[s_//8]=so.get(s_,None)
    for a,q in par.items():kids.setdefault(q,[]).append(a)
    jn={c for c,v in kids.items() if len(v)>1}|set(endp.values())|{q for q in kids if q not in par};E_=[]
    for a in list(jn):
        if a not in par:continue
        L_=[a];q=par[a]
        while q not in jn:L_.append(q);q=par[q]
        L_.append(q);E_.append(L_)
    out=[]
    for L_ in E_:
        P=np.array([pos(c) for c in L_[::-1]]);h=[]
        if L_[-1] in roots and roots[L_[-1]] is not None:P=np.vstack([roots[L_[-1]],P])
        for k,c in endp.items():
            if c==L_[0]:P=np.vstack([P,np.asarray(dst[k])]);break
        u0=np.r_[0,np.cumsum(np.maximum(np.hypot(*np.diff(P[:,:2],axis=0).T),1e-3))];u=np.linspace(0,u0[-1],max(int(u0[-1]),4)+1);Q=np.column_stack([np.interp(u,u0,P[:,j]) for j in range(3)]);a,b=Q[0].copy(),Q[-1].copy();e=np.minimum(1,np.minimum(u,u[-1]-u)/6.)[:,None];Q=Q*(1-e)+np.column_stack([gaussian_filter1d(Q[:,j],3.2,mode='nearest') for j in range(3)])*e;Q[0]=a;Q[-1]=b;Q=pushout(Q,w)
        uu=np.r_[0,np.cumsum(np.hypot(*np.diff(Q[:,:2],axis=0).T))];z=maj(uu,Q[:,2],.36);
        if abs(z[0]-a[2])<.02 and abs(z[-1]-b[2])<.02:Q[:,2]=z
        X=strip(Q,w,nm,kind,UPS,lampd=15,fix=False)[0];strut(X);CLIMB.append(X[::2]);out.append(X)
    for k in miss:print('  不通',k,'起步的格子',len(tc[k]),'周围',round(float(DE[tuple(np.array(tc[k]).T)].max()),1) if tc[k] else '')
    print('找路',nm,'格子',n,'段',len(E_),'总长',round(sum(float(np.hypot(*np.diff(q[:,:2],axis=0).T).sum()) for q in out)),'到不了',miss);return miss
def strut(Q,st=17):
    # 路下面的弯木撑,从树皮长出来
    for j in range(6,len(Q)-3,st):
        v=Q[j]-[0,0,1.8]-WOODP[:,:3];d=np.linalg.norm(v,axis=1)-WOODP[:,3];i=int(np.argmin(d))
        if d[i]>16 or d[i]<.5:continue
        e=Q[j]-[0,0,1.8]-v[i]/np.linalg.norm(v[i])*(d[i]+WOODP[i,3]*.12+1.)-np.array([0,0,min(d[i]*.6,4.)]);tube(np.array([Q[j]-[0,0,.35],(Q[j]*.45+e*.55)-[0,0,.3],e]),[.24,.34,.55],5,0,'6b5136')
NC=len(CQ)
def decksrc(names,st=6):
    r=[]
    for n_ in names:
        D=DK[n_]
        for k in range(2,D.n-2,st):
            if D.FLAT[k] and D.FLAT[k-1:k+2].all():p=cyl(np.array([D.RO[k]-.5]),D.PH[k:k+1],D.HH[k:k+1])[0];c=p[:2]-axis(np.array(D.HH[k]));r.append((p,np.r_[c/np.hypot(*c),0]))
    return r
for j_,p_ in enumerate(list(JF)):
    if p_[2]-F>530:continue
    _s=[(q_,o_) for q_,o_ in decksrc(list(DK),3) if np.hypot(*(q_-p_)[:2])<75 and abs(q_[2]-p_[2])<16]
    if _s:print('补断开的头',p_.round(),len(_s),voxroute((p_[0]-90,p_[0]+90,p_[1]-90,p_[1]+90,p_[2]-24,p_[2]+24),_s,{'头%d'%j_:p_},'补路',2.,(1.8,9.)))
def lian():
    Y_=[Y for Y in PATHS if Y['kind'] in('台','主路','接头')];X=[];I=[]
    for i,Y in enumerate(Y_):
        u=np.r_[0,np.cumsum(np.hypot(*np.diff(Y['P'][:,:2],axis=0).T))];n=max(int(u[-1]),2);v=np.linspace(0,u[-1],n);X.append(np.column_stack([np.interp(v,u,Y['P'][:,k]) for k in range(3)]));I.append(np.full(n,i))
    I=np.concatenate(I);X=np.vstack(X);W_=np.array([Y['w'] for Y in Y_]);par=list(range(len(Y_)))
    def fd(a):
        while par[a]!=a:a=par[a]
        return a
    for a,b in cKDTree(X[:,:2]).query_pairs(7.):
        i,j=I[a],I[b]
        if i!=j and abs(X[a,2]-X[b,2])<.24 and np.hypot(*(X[a,:2]-X[b,:2]))<(W_[i]+W_[j])/2+.3:par[fd(i)]=fd(j)
    lab=np.array([fd(i) for i in range(len(Y_))]);sd=[DK[n] for n in('二段','木湾','背面低')];ok_=set()
    for D in sd:p=cyl(D.RO[D.n//2:D.n//2+1]-1,D.PH[D.n//2:D.n//2+1],D.HH[D.n//2:D.n//2+1])[0];ok_.add(lab[I[np.argmin(np.linalg.norm(X-p,axis=1))]])
    return Y_,X,I,lab,ok_
for it_ in range(8):
    Y_,X_,I_,lab_,ok_=lian();g1=np.isin(lab_[I_],list(ok_));print('主路断开的块',len(set(lab_)-ok_),[ (Y['nm'],Y['P'][0].round().tolist()) for Y,l_ in zip(Y_,lab_) if l_ not in ok_ and Y['kind']=='台'])
    if g1.all():break
    d_,k_=cKDTree(X_[g1]).query(X_[~g1]);
    if len(d_)==0:break
    S0=X_[g1];U0=X_[~g1];od=np.argsort(d_);done=False;used=[]
    for q_ in od:
        if d_[q_]>60:break
        p_=U0[q_]
        if any(np.linalg.norm(p_-v)<9 for v in used):continue
        used.append(p_);s_=S0[(np.hypot(*(S0-p_)[:,:2].T)<60)&(np.abs(S0[:,2]-p_[2])<15)][::4]
        if len(s_) and not voxroute((p_[0]-85,p_[0]+85,p_[1]-85,p_[1]+85,p_[2]-22,p_[2]+22),[(v,None) for v in s_],{'接%d'%it_:p_},'补路',2.,(1.6,9.)):done=True;print('补上',p_.round());break
        if len(used)>9:break
    if not done:break
_m=voxroute((-330,330,-330,330,F-8,F+112),decksrc(['二段','木湾','背面低']),{i:Q[0] for i,Q in WALK.items()},'树根到主路')
for _k in(14,30,50,75,105,140):
    if _m:print('再试',_m,_k);_m=voxroute((-330,330,-330,330,F-8,F+112),decksrc(['二段','木湾','背面低']),{i:WALK[i][_k] for i in _m if len(WALK[i])>_k+20},'树根到主路')
def _land(skip):
    r=[]
    for Y in PATHS:
        if Y['kind']!='树根' and Y['nm']!='树根到主路' or any(Y['nm']=='树根的路%d'%j for j in skip):continue
        for a_,b_,z0_,z1_,n_ in Y['segs']:
            if not n_ and b_-a_>=1.15 and abs(z1_-z0_)<.03:
                p=np.array([np.interp((a_+b_)/2,Y['u'],Y['P'][:,c]) for c in range(3)]);p[2]=z0_
                if not r or np.linalg.norm(r[-1][0]-p)>7:r.append((p,None))
    return r
for _k in(0,14,30,50,75,105):
    if _m:_m=voxroute((-330,330,-330,330,F-8,F+150),decksrc([d for d in DK if DK[d].HH.max()<150])+_land(_m),{i:WALK[i][_k] for i in _m if len(WALK[i])>_k+20},'树根到主路',2.,(1.8,9.));print('从旁边的根再试',_k,_m)
print('没接上的根',_m)
def cover(ph,h,cat,nm,grp,fl):
    # 两股主木中间天生的一大片凹陷:一间屋子把整片凹陷盖住,轮廓就是凹陷自己的边
    a0=np.radians(ph);out=np.r_[np.cos(a0)*S+np.sin(a0)*T,0];tn=np.r_[-np.sin(a0)*S+np.cos(a0)*T,0];o0=cyl(np.array([0.]),np.array([ph]),np.array([h]))[0];H_=3.1*fl+3.;V=np.linspace(0,H_,19)
    def wid(fw):
        E_=[]
        for v in V:
            u=np.linspace(-26,26,105);P=o0+tn*u[:,None]+out*fw+np.array([0,0,v]);r=P[:,:2]-axis(np.full(105,h+v));an=np.degrees(np.arctan2(r@T,r@S));fr_=np.hypot(*r.T)>env(an,h+v);c=int(np.argmin(np.abs(u-(E_[-1][0]+E_[-1][1])/2 if E_ else np.abs(u))));
            if not fr_[c]:
                k=np.flatnonzero(fr_)
                if not len(k):break
                c=k[np.argmin(np.abs(k-c))]
            a=c
            while a>0 and fr_[a-1]:a-=1
            b=c
            while b<104 and fr_[b+1]:b+=1
            E_.append((u[a],u[b],v))
        return np.array(E_)
    for fw in np.arange(float(env(ph,h))+45,60,-1.):
        e=wid(fw)
        if len(e)==19 and np.ptp(e[:,:2],axis=1).max()<17.5 and np.ptp(e[0,:2])>9 and fw>float(env(ph,h))+1:break
    else:return
    x=e[:,2]/H_;pk=np.clip((x-.62)/.38,0,1);md_=(e[:,0]+e[:,1])/2;l=e[:,0]-.7;r=e[:,1]+.7;l=l+(md_-l)*pk**2.2;r=r+(md_-r)*pk**2.2;B=np.vstack([np.column_stack([r,e[:,2]]),np.column_stack([l,e[:,2]])[::-1]]);w=float((r-l).max());o=o0+out*fw;fl=1+sum(wat(B,3.1*i)>=3.5 and wat(B,3.1*i+2)>=2.5 and 3.1*i+2.4<H_ for i in range(1,fl))
    dep=solid(o,tn,out,B,0.)
    print('凹陷',round(ph),round(h),'深',dep,'宽',[round(wat(B,v),1) for v in(.02,1.,2.1)])
    if dep<4 or min(wat(B,v) for v in(.02,1.,2.1))<9:return
    Bq=niche(o,tn,out,w,H_,fl,'整片凹陷',cat,3.4,(B,.0));LAST['dep']=dep;ROOMS.append((o,tn,out,w,H_,0.,min(dep,7.5)));SPOT.append((ph,h,w,H_));BODY.append((o,w*.6))
    # 上面用一片斜斜的叶子屋顶接到两边的木头
    m=e[:,2]>H_*.55;q_=np.linspace(0,1,9);tp=[];
    for k in np.flatnonzero(m):tp.append(o+tn*(l[k]+(r[k]-l[k])*q_)[:,None]+np.array([0,0,1.])*(e[k,2]+.25)+out*(1.9*(1-pk[k])+.1+.35*np.sin(q_*9+k))[:,None])
    sheet_(np.stack(tp),'7cb25a','Props');reg(nm,cat,grp,'两股木头中间',o,out,w,H_,fl,'整片凹陷',B,1.);print('整片凹陷',nm,'宽',round(w,1),'高',H_,'半径',fw)
def covw(ph,h):
    a0=np.radians(ph);out=np.r_[np.cos(a0)*S+np.sin(a0)*T,0];tn=np.r_[-np.sin(a0)*S+np.cos(a0)*T,0];u=np.linspace(-12,12,49);e0=float(env(ph,h));W=[]
    for v in(0,5,10,15):
        o_=cyl(np.array([0.]),np.array([ph]),np.array([h+v]))[0];e_=env(ph+np.degrees(u/e0),h+v);W.append(e_-e_[24])
    return np.array(W)
cc_=[]
for dn in DK:
    for k in range(4,DK[dn].n-4,3):
        a=float(DK[dn].PH[k]);W=covw(a,float(DK[dn].HH[k])+.2);L_=W[:,14:19].mean();R__=W[:,30:35].mean();cc_.append((min(L_,R__)-.4*abs(L_-R__)-.3*np.ptp(W[:,24]),dn,k))
DONE_=0
for fl_ in(4,3,2):
    if DONE_:break
    for sc_,dn,k in sorted(cc_,reverse=True):
        n0=len(HOME);DK[dn].FLAT[max(k-1,0):k+2].all() and cover(float(DK[dn].PH[k]),float(DK[dn].HH[k]),'公共','木作屋','木湾' if '湾' in dn and '避' not in dn else dn,fl_)
        if len(HOME)>n0:joinup(np.array(HOME[-1]['门前的点'])-O3,None,1.8,12.,('台',),'门前')
        if len(HOME)>n0:print('盖在',dn,round(float(DK[dn].PH[k])));DONE_=1;break
# ---- 屋子填进凹处。每一群有自己的原因;群和群中间让树皮空着
Sx=lambda *a:[(n,'店',z) for n,z in a];Ux=lambda *a:[(n,'公共',z) for n,z in a]
def along(dn,items,homes_,up_=.35,grp=None):
    D=DK[dn];grp=grp or dn;L=items+[('','住家',0)]*homes_;ok=0
    # 店和公共屋子先挑宽的地方
    for nm,cat,sz in L:
        done=False
        for q in range(1100 if nm else 260):
            MIND[0]=None if q<500 else 4.5
            k=int(g.integers(4,D.n-4)) if cat=='住家' or q>120 else int(g.choice(np.argsort(-D.WW)[:max(8,D.n//2)]))
            lv=0 if (cat!='住家' and q<350) or g.random()>up_+q/600 else g.uniform(7.5,15) if g.random()<.72 else -g.uniform(9,15);ph=float(D.PH[k]);h=float(D.HH[k])+lv
            if not lv and not D.FLAT[k]:continue
            if lv:ph+=.31*lv+g.uniform(-2,2)
            if lv<0 and h<40:continue
            if trunk(grp,ph,h,cat,nm,sz,g.uniform(2.2,3.6) if lv else 0.):done=True;break
        if done:
            ok+=1
        elif nm:
            for q in range(7000):
                MIND[0]=None if q<1000 else 4.5;D2=DECKS[int(g.integers(len(DECKS)))];k=int(g.integers(4,D2.n-4));lv=0 if q%2 else g.uniform(7,14)
                if trunk(D2.name,float(D2.PH[k])+.31*lv,float(D2.HH[k])+lv,cat,nm,sz,3. if lv else 0.,5.):print('换地方',nm,D2.name);break
            else:print('放不下',dn,nm)
    MIND[0]=None;print(dn,ok,'/',len(L),dict(WHY));WHY.clear()
along('木湾',Sx(('弯枝家具铺',1),('鞋铺',2),('旧物铺',2)),0,.45);along('木湾中',Sx(('绳篮铺',2),),0,.5,'木湾');along('二段',Ux(('编绳屋',1)),0,.5,'木湾')
along('过水',Ux(('洗晒屋',1),('澡屋',1))+Sx(('小苗铺',1),('香皂铺',0)),0,.5,'水边')
along('避风弯',Ux(('过夜屋',2)),0,.5);along('中段',Ux(('歇脚屋',1)),0,.5)
along('静处',Ux(('小芽屋',1),('棋屋',2),('听心屋',1),('画墙屋',2)),0,.6);along('向阳',Sx(('剪发铺',0))+Ux(('果子灯房',1)),0,.5)
# 住家:一间一间散在整棵树上,各家自己接一小段路;中间留大片光的树皮
def region(f,h):
    if h<100:return '树脚' if f<200 else '背面低处'
    if f>205:return '背面' if f<310 else '东面'
    return ('木湾' if f<58 else '水边' if f<118 else '西段') if h<185 else ('中段' if f<112 else '避风弯') if h<310 else '静处' if h<415 else '向阳'
def scatter(m):
    ok=0
    for a_ in range(m):
        WP=WPTS();near=g.random()<.07;best=[]
        for q in range(1700):
            f=g.uniform(0,360);h=g.uniform(52,505);dm=dims('住家')
            du=(WP[:,0]-f+180)%360-180;du=du*2.9;dh=WP[:,1]-h;d=np.hypot(du,dh);d=np.where((np.abs(dh)<=.34*np.abs(du)-2)&(WP[:,2]>.5)&(np.abs(du)<64),d,999.);k=int(np.argmin(d))
            if not(dm[0]*.5+3<d[k]<64):continue
            if not free(f,h,dm[0],dm[1],3. if near else 16.):continue
            sp,mn=spread_(f,h,dm[0],dm[1])
            if sp>5:continue
            if (np.abs(dh)<2.6).any() and np.abs(du[np.abs(dh)<2.6]).min()<dm[0]*.5+1.5:continue
            wide=float(np.mean(env(f+np.array([-9,-6,6,9]),np.full(4,h+3.))));cs=min([np.hypot(((a+.31*(h-b)-f+180)%360-180)*2.9,h-b) for a,b,*_ in SPOT]+[60]);sc_=(.8*cs/60 if not near else -.8*abs(cs-19)/30)+.5*np.clip((wide-mn)/6,-1,1.5)-.25*d[k]/48+g.random()*.25;best.append((sc_,f,h,dm,WP[k]))
            if len(best)>44:break
        for sc_,f,h,dm,wp in sorted(best,key=lambda b:-b[0]):
            if trunk(region(f,h),f,h,'住家','',0,g.uniform(1.8,3.8),3. if near else 13.,dm):
                ok+=1;break
        else:
            pass
    print('散开的住家',ok)
scatter(86)
# ---- 根和地的夹角:屋子靠着大树根。根湾是大家聚会的地方
RAD={int(n[1:]):(P,R_) for n,P,R_,lv in TUBE if n!='s' and n[1:].isdigit()}
def rootspot(i,s_,sg,cat,nm,sz,grp):
    Q=WALK[i];j=int(np.clip(s_,8,len(Q)-9));P,R_=RAD[i];m=np.argmin(np.hypot(P[:,0]-Q[j,0],P[:,1]-Q[j,1]));rr=float(R_[m]);d=Q[j+6]-Q[j-6];d=np.r_[d[:2]/np.hypot(*d[:2]),0];nn=np.array([-d[1],d[0],0])*sg;w,h,fl,kd=dims(cat,sz);top=float(Q[j,2]);o0=P[m]+nn*rr*.95;gd=float(max(ground((o0+nn*k)[None,:2])[0] for k in(1,3,5)))+.45;h=min(h,(top-gd)*.95+1.2)
    if h<3.4 or rr<5:return no('根太细')
    fl=2 if h>6.1 else 1;kd='夹角' if g.random()<.4 and not sz else '疤下' if h<w*.55 else '洞';dz=np.clip((gd+h*.5-float(P[m,2]))/rr,-.95,.95);o=np.r_[P[m,:2]+nn[:2]*rr*1.06,gd]
    if any(np.linalg.norm(o-q_)<w*.6+w2+(5 if grp=='根湾' else 9) for q_,w2 in BODY) or np.linalg.norm(o[:2]-HP,axis=1).min()<15 or POOL.distance(sh.Point(*(o+nn*3)[:2]))<4 or any(k!=i and np.linalg.norm(Q2[:,:2]-(o+nn*3.5)[:2],axis=1).min()<5.5 for k,Q2 in WALK.items()):return no('太挤')
    ok_=None
    for s_ in(5.8,7.,8.5,10.5,13.,16.):
        for t_ in(0.,3.,-3.,6.,-6.):
            q_=o+nn*s_+d*t_;q_=np.r_[q_[:2],float(ground(q_[None,:2])[0])+.03]
            s1_=o+nn*3.6+d*t_*.3;lh=float(np.hypot(*(q_-s1_)[:2]))
            if abs(gd-q_[2])<=.38*(lh-1.) and inwood(q_+[0,0,1.5])[0]>.5:ok_=q_;break
        if ok_ is not None:break
    if ok_ is None:return no('地面接不上')
    Bq=niche(o,d,nn,w,h,fl,kd,cat,0.,None,4.)
    if Bq is None:return False
    w=LAST['w'];rec('门前%d'%(len(HOME)+1),w*.95,[0,3.],np.array([o+nn*1.,o+nn*4.]),[[0,3.,gd,gd,0]],'门前');linkto(o+nn*3.6+d*float((ok_-o)[:2]@d[:2])*.3,ok_,1.8,'门阶%d'%(len(HOME)+1),'门阶',sm=.6)
    fs=lambda u,v,f:o+d*u[:,None]+np.array([0,0,1.])*v[:,None]+nn*f[:,None]
    uu=np.linspace(-w*.6,w*.6,9);dp=(4.2 if cat=='住家' else 5.)*(1-np.abs(uu/(w*.6))**2.6)+.2;sheet_(np.stack([fs(uu,0*uu,-1.4+0*uu),fs(uu,0*uu,dp*.6),fs(uu,0*uu,dp),fs(uu,0*uu-1.4,dp+.3)],1),'b59a68','Props');BODY.append((o,w*.6));reg(nm,cat,grp,'大树根旁边',o,nn,w,h,fl,kd,Bq[0],Bq[2]);return True
TB=np.concatenate([np.column_stack([P[:,:2],R_*(P[:,2]-R_-ground(P[:,:2])<26)]) for n,P,R_,lv in TUBE if n!='s' and n[1:].isdigit()]);TB=TB[TB[:,2]>0];cand=[];TH={}
for i,Q in WALK.items():
    P,R_=RAD[i];r_=R_[cKDTree(P[:,:2]).query(Q[:,:2])[1]];k_=(r_>8.5)&(Q[:,2]-ground(Q[:,:2])>7);TH[i]=Q[k_,:2] if k_.any() else np.full((1,2),9e3)
for a in range(0,360,3):
    for r_ in range(150,340,6):
        b_=cyl(np.array([float(r_)]),np.array([float(a)]),np.array([0.]))[0][:2];d1=(np.hypot(*(TB[:,:2]-b_).T)-TB[:,2]).min();d2=np.hypot(*(HP-b_).T).min()-7;d3=POOL.distance(sh.Point(*b_));m_=min(d1,d2,d3);kk_=sorted((np.hypot(*(q_-b_).T)).min() for q_ in TH.values());cand.append((min(m_,17)-.35*max(kk_[1]-34,0)-.2*max(kk_[0]-26,0)-.01*r_,a,r_,m_))
bb=max(cand);print('根湾 方向',bb[1],'离树心',bb[2],'空地半径',round(bb[3]));bay=cyl(np.array([float(bb[2])]),np.array([float(bb[1])]),np.array([0.]))[0][:2]
BR_=[i for i,Q in WALK.items() if np.hypot(*(Q[:,:2]-bay).T).min()<130];print('根湾旁的根',BR_)
for nm,cat,sz in Sx(('橡果面包铺',2),)+Ux(('大桌屋',2),('跳舞屋',1),('玩具屋',2))+Sx(('热汤小馆',1),('菜铺',1),('果汁铺',0),('糖铺',0),('果干坚果铺',0)):
    WHY.clear()
    for q in range(2600):
        i=int(g.choice(BR_));j=int(g.integers(8,len(WALK[i])-10)) if len(TH[i])<2 else int(np.argmin(np.hypot(*(WALK[i][:,:2]-TH[i][g.integers(len(TH[i]))]).T)));Q=WALK[i]
        if j>len(Q)-10:continue
        d=Q[j+4]-Q[j-4];n2=np.array([-d[1],d[0]]);sg=1 if n2@(bay-Q[j,:2])>0 else -1
        if np.hypot(*(TH[i]-Q[j,:2]).T).min()<3 and np.hypot(*(Q[j,:2]-bay))<45+q*.05 and rootspot(i,j,sg,cat,nm,sz,'根湾'):break
    else:
        for q in range(48000):
            D2=DK[str(g.choice(['二段','背面低','木湾','过水','背面路']))] if q<7000 else DECKS[int(g.integers(len(DECKS)))];k=int(g.integers(4,D2.n-4));lv=0 if q%3==0 else g.uniform(7,14)*g.choice([-1,1],p=[.35,.65]);MIND[0]=None if q<1500 else 4.5
            if trunk(D2.name,float(D2.PH[k])+.31*lv,float(D2.HH[k])+lv,cat,nm,max(sz-int(q>21000),0),3. if lv else 0.,5.):print('换地方',nm,D2.name,q);break
        else:print('根湾放不下',nm,dict(WHY))
        MIND[0]=None
# 根湾的地:踩平的土和露出来的细根,中间一张跟着树根弯的长桌
aa=np.linspace(0,tau,41);rr_=17*(1+.2*np.sin(aa*2+.6)+.09*np.sin(aa*5));kk=np.linspace(0,1,7);Z=np.stack([np.column_stack([bay+np.column_stack([np.cos(aa),np.sin(aa)])*(rr_*k)[:,None],0*aa]) for k in kk],1);Z[:,:,2]=ground(Z[:,:,:2].reshape(-1,2)).reshape(Z.shape[:2])+.55-.75*kk[None]**8;sheet_(Z,'b89b68','Props')
z0=float(ground(bay[None])[0])+.6;b3=np.r_[bay,z0];x=np.linspace(-1.3,1.6,16)
for r_,z,w_,c in((9.,.95,.75,'a07a4c'),(7.2,.5,.42,'8a6a45'),(10.8,.5,.42,'8a6a45')):sheet_(np.stack([b3+np.column_stack([np.cos(x)*(r_-w_)-5,np.sin(x)*(r_-w_),0*x+z]),b3+np.column_stack([np.cos(x)*(r_+w_)-5,np.sin(x)*(r_+w_),0*x+z])],1),c,'Props')
for t in x[1::3]:tube(np.array([b3+[np.cos(t)*9-5,np.sin(t)*9,0],b3+[np.cos(t)*9-5,np.sin(t)*9,.9]]),[.5,.3],6,0,'7a5c3b')
for t in np.arange(9)*tau/9+.2:
    p=b3+[np.cos(t)*15,np.sin(t)*14,0];tube(np.array([p,p+[0,0,2.2],p+[-np.cos(t)*1.2,-np.sin(t)*1.2,3.6]]),[.22,.15,.08],5,0,'6b5136');lamp(p+[-np.cos(t)*1.3,-np.sin(t)*1.3,3.2],.6)
# 别的树根旁边也有人家,越近树干越多
for i,m in((14,2),(2,2),(3,3),(4,3),(0,2),(5,3),(7,3),(12,2),(11,2),(13,2),(10,2),(1,1)):
    c_=0
    for q in range(260):
        if c_>=m:break
        c_+=bool(rootspot(i,int(g.integers(14,min(len(WALK[i])-12,300))),g.choice([-1,1]),'住家','',0,'树根旁边'))
# ---- 大枝:屋子填进枝侧面的凹处;枝背是路和小院子
def shell(o,X,Y,rings,col,rough,key='Props',n=14):
    a=np.arange(n)*tau/n;k=1+rough*np.sin(2*a+o[0])+rough*.7*np.sin(3*a+o[1]);patch([o+np.outer(np.cos(a)*k*rx,X)+np.outer(np.sin(a)*k*ry,Y)+np.array([sx,sy,0])[0]*np.outer(np.ones(n),X)+np.array([0,0,z])+np.outer(np.sin(a*2+z)*.12*rx,[0,0,1]) for rx,ry,z,sx,sy in rings],col,key)
def pane_(o,dr,w,z0,z1,c,key):
    tn=np.array([-dr[1],dr[0],0]);a=np.arange(9)*tau/9;tri(key,list(o+np.outer(np.cos(a)*w,tn)+np.outer((z0+z1)/2+np.sin(a)*(z1-z0)/2,[0,0,1])),c)

# ---- 大枝上的路。枝陡的地方来回折着上去;到枝侧面和枝下面的屋,沿着枝的侧面慢慢绕下去
LG={};LP={};ZE={};CL={};JP=[None];K_='B'
def LQ(k,l):
    a=LG[k];return np.stack([np.interp(l,a[:,0],a[:,j]) for j in range(1,7)],-1) # x,y,zc,rho,nx,ny
TOPG={}
def topgrid(k):
    # 枝背真正的高度:几股木头叠在一起时,走在最上面那一股上
    ls=np.arange(0,LG[k][-1,0],3.);t=np.linspace(-.6,.6,25);q=LQ(k,ls);Y=q[:,3:4]*t;X=q[:,None,:2]+q[:,None,4:6]*Y[:,:,None];Z0=q[:,2:3]+np.sqrt(q[:,3:4]**2-Y**2);Z=Z0.copy();W=WOODP
    for i in range(len(ls)):
        w=W[np.hypot(W[:,0]-q[i,0],W[:,1]-q[i,1])<W[:,3]+q[i,3]];d2=((X[i,:,None]-w[None,:,:2])**2).sum(2);r2=(.95*w[:,3])**2;hh=np.sqrt(np.maximum(r2-d2,0));T_=w[None,:,2]+hh;B_=w[None,:,2]-hh
        for _ in range(12):
            m=(d2<r2)&(B_<Z[i][:,None]+.3)&(T_>Z[i][:,None]+.02);n=np.where(m,T_,-1e9).max(1);u_=n>Z[i]
            if not u_.any():break
            Z[i][u_]=n[u_]
    ex=(Z-Z0).max(1);Z=np.stack([barktop(np.column_stack([X[i],Z[i]-1.]),.9,12.) for i in range(len(ls))]);TOPG[k]=(ls,t,gaussian_filter(Z,(1.2,1.)),ex)
def topz(k,l,y):
    ls,t,Z,_=TOPG[k];r=np.interp(l,LG[k][:,0],LG[k][:,4]);return float(map_coordinates(Z,[[l/3.],[np.clip((y/r+.6)/.05,0,24)]],order=1,mode='nearest')[0])
def zig(k,start,wd=2.4):
    a=LG[k];Lm=a[-1,0]*.8;l,y,dr=float(start),0.,1;P_=[];top=lambda l,y:topz(k,l,y);z=top(l,y);ze=start;P_.append((l,y,z));n=0
    while l<Lm and n<9000:
        n+=1;hit=None
        for al in range(0,104,4):
            dl=cos(np.radians(al))*.8;dy=dr*sin(np.radians(al))*.8 if al else -float(np.clip(y*.05,-.3,.3));z1=top(l+dl,y+dy)
            if abs(z1-z)<=.35*.8:hit=(al,dl,dy,z1);break
        if hit is None or (hit[0]>8 and abs(y+hit[2])>.3*LQ(k,l)[3] and (y*dr>0)):dr=-dr;ze=l;continue
        l+=hit[1];y+=hit[2];z=hit[3];P_.append((l,y,z));
    q=np.array(P_);g_=LQ(k,q[:,0]);xy=g_[:,:2]+g_[:,4:6]*q[:,1:2];xy=np.column_stack([gaussian_filter1d(xy[:,j],1.6,mode='nearest') for j in(0,1)]);S_=strip(np.column_stack([xy,q[:,2]+.25]),wd,'枝路'+k,'枝路',UPS if ze>start+30 else LOWS,lampd=30,lift=True);u0=np.linspace(0,1,len(q));Q=S_[0];u1=np.linspace(0,1,len(Q))
    d2,i2=cKDTree(xy).query(Q[:,:2]);LP[k]=np.column_stack([q[i2,0],q[i2,1],Q]);tz=np.array([top(v,0) for v in a[:,0]]);sl_=(tz[15:]-tz[:-15])/30.;st_=np.flatnonzero((sl_>.42)&(a[:-15,0]<Lm*.6));ze=float(a[st_[-1],0]+20) if len(st_) else 0.;ZE[k]=ze;print('枝路',k,'折着上到',round(ze),'到',round(l),'长',round(float(np.hypot(*np.diff(Q[:,:2],axis=0).T).sum())),'抬高最多',round(float((Q[:,2]-q[i2,2]).max()),1))
for k in 'BG':
    P,Rr=[(t[1],t[2]) for t in TUBE if t[0]==k+str(PRI[k][3][0])][0];b=int(np.argmax((P[:,2]-F>(440 if k=='G' else 520))&(np.hypot(P[:,0],P[:,1])>(190 if k=='G' else 110))));P,Rr=P[b:],Rr[b:];l=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];u=np.arange(0,l[-1],2.);a=np.column_stack([u]+[gaussian_filter1d(np.interp(u,l,v),2,mode='nearest') for v in(P[:,0],P[:,1],P[:,2],Rr*.95)]);d=np.gradient(a[:,1:3],axis=0);d/=np.hypot(*d.T)[:,None];LG[k]=np.column_stack([a,-d[:,1],d[:,0]])
    topgrid(k);ls,t_,Z,ex=TOPG[k];w_=np.flatnonzero((ex>30)&(ls<330));st=float(ls[w_[-1]]+6) if len(w_) else 0.;print('枝',k,'从',st,'高',(Z[::12,12]-F).round()[:26],'别的木头高出',ex[::12].round(1)[:26])
    zig(k,st);CL[k]=[ZE[k]+30,ZE[k]+175,ZE[k]+330]
SP=[0,0.,Counter()]
def sidepath(*a,**k):
    t=time.time();r=sidepath_(*a,**k);SP[0]+=1;SP[1]+=time.time()-t;SP[2]['ok' if r is not None else 'none']+=1
    if SP[0]%25==0:print('侧路次数',SP,flush=True)
    return r
def sidepath_(k,sg,l1,z1,way=0,gap=1.5,skipchk=False):
    # 从枝背的路,沿着侧面,走到 (l1, 侧面, z1)
    for D_ in list(range(12,120,9))+list(range(120,420,18)):
        for s_ in((way,) if way else (1,-1)):
            l0=l1-s_*D_
            if not ZE[k]+4<l0<LG[k][-1,0]*.74:SP[2]['c1']+=1;continue
            j=int(np.argmin(np.abs(LP[k][:,0]-l0)));y0=LP[k][j,1]*sg;z0=LP[k][j,4]
            if z0<z1:SP[2]['c2']+=1;continue
            n=max(int(D_/.7),20);t=np.linspace(0,1,n);l=l0+(l1-l0)*t;q=LQ(k,l);z=z0+(z1-z0)*t
            for _ in range(3):
                e=np.clip(z-q[:,2],0,q[:,3]);y=np.sqrt(np.maximum(q[:,3]**2-e**2,0))+gap*np.minimum(1,t*n/12);y=np.maximum(np.maximum.accumulate(y),y0);y=y0+(y-y0)*np.minimum(1,t*n/10);y=np.maximum(gaussian_filter1d(y,2.5,mode='nearest'),0);xy=q[:,:2]+q[:,4:6]*(sg*y)[:,None];u=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];z=z0+(z1-z0)*np.clip((u-1)/(u[-1]-2),0,1)
            if abs(z1-z0)>.355*(1.2*u[-1]-2):SP[2]['c3']+=1;continue
            X=np.column_stack([xy,z])
            if BODY and min(np.linalg.norm(X-b,axis=1).min()-w for b,w in BODY)<1.5:SP[2]['c4']+=1;continue
            e_=np.minimum(1,(n-1-np.arange(n))/5.)
            for _3 in range(3):
                for _ in range(14):
                    X=np.column_stack([q[:,:2]+q[:,4:6]*(sg*y)[:,None],z]);df=1.3-np.minimum(inbark(X+[0,0,1.1]),inbark(X+[0,0,2.]));m=(df>0)&(e_>=1);m[:3]=False
                    if not m.any():break
                    y=np.where(m,y+np.clip(df,.35,6),y)
                ii=np.arange(n);yc=(y[None,:]-.55*np.abs(ii[:,None]-ii[None,:])).max(1);y=np.where(e_>=1,np.maximum(gaussian_filter1d(yc,1.5,mode='nearest'),y),np.maximum(y,yc-(1-e_)*9));X=np.column_stack([q[:,:2]+q[:,4:6]*(sg*y)[:,None],z]);u=np.r_[0,np.cumsum(np.hypot(*np.diff(X[:,:2],axis=0).T))];z=z0+(z1-z0)*np.clip((u-1)/(u[-1]-2),0,1);X[:,2]=z
            y[:16]=np.minimum(y[:16],y0+.85*np.arange(16));X=np.column_stack([q[:,:2]+q[:,4:6]*(sg*y)[:,None],z]);bt=barktop(X[:26],cap=5.);X[:26,2]=np.maximum(X[:26,2],bt);X[:,2]=np.maximum.accumulate(X[::-1,2])[::-1]
            X[0]=LP[k][j,2:5];uu=np.r_[0,np.cumsum(np.hypot(*np.diff(X[:,:2],axis=0).T))];X[:,2]=np.minimum(X[:,2],z0+np.clip((uu-1.2)*.3,0,.6))
            if abs(z1-z0)>.355*(u[-1]-2):SP[2]['c5']+=1;continue
            if (inbark(X[3:-5]+[0,0,1.2])<.1).sum()>1 or np.hypot(*np.diff(X[:,:2],axis=0).T).max()>6:SP[2]['bur' if (inbark(X[3:-5]+[0,0,1.2])<.1).sum()>1 else 'jump']+=1;continue
            if BODY and min(np.linalg.norm(X-b,axis=1).min()-w for b,w in BODY)<2.6:SP[2]['c7']+=1;continue
            bad=False
            for Y in PATHS:
                if Y['kind'] not in('侧路','家路','木桥') or np.abs(Y['P']-X.mean(0)).min(0).max()>150:continue
                d,i=cKDTree(Y['P'][:,:2]).query(X[4:,:2])
                if ((d<2.6)&(np.abs(Y['P'][i,2]-X[4:,2])<2.8)).any():bad=True;break
            o_=cKDTree(LP[k][:,2:4]);d,i=o_.query(X[14:,:2])
            if bad or ((d<2.3)&(np.abs(LP[k][i,4]-X[14:,2])<2.8)).any():SP[2]['c8']+=1;continue
            return X
    return None
def drawside(X,nm,k):
    Q,N3,W,u=strip(X,1.7,nm,'侧路',UPS,rail=2,lampd=16,fix=False)
    for j in range(8,len(Q)-2,16):
        a=LG[k];i=int(np.argmin(np.hypot(*(a[:,1:3]-Q[j,:2]).T)));c=a[i,1:4];v=Q[j]-c;yy=np.hypot(*v[:2]);w_=v/np.linalg.norm(v);e=c+np.r_[v[:2]/max(yy,.1)*a[i,4]*.9,(-.2 if v[2]<a[i,4]*.5 else .3)*a[i,4]];tube(np.array([Q[j]-[0,0,.5],(Q[j]+e)/2-[0,0,.8],e]),[.22,.3,.5],5,0,'6b5136')
def bridge(a,b,w=1.6,nm='木桥'):
    ln=np.hypot(*(b-a)[:2]);n=max(int(ln/.6),8);x=np.linspace(0,1,n);d=(b-a)[:2]/max(ln,.1);nn=np.array([-d[1],d[0],0]);sl=abs(b[2]-a[2])/ln;sag=max(0,.012 if sl<.03 else 0);P=a+(b-a)*x[:,None]+nn*(np.sin(pi*x)*g.uniform(-.04,.04)*ln)[:,None]-np.array([0,0,1.])*(4*x*(1-x)*sag*ln)[:,None]
    Q,N3,W,u=strip(P,w,nm,'木桥',LOWS,rail=2,lampd=13,fix=False,skirt=.16)
    for s_ in(-1,1):tube((Q+N3*s_*w*.5-[0,0,.2])[::3],.13,4,0,'6b5136')
    BR.append(Q);return Q
def clearline(a,b,m=1.6,skip=3.,own=(),k=1.):
    kr=k
    ln=np.linalg.norm(b-a);n=max(int(ln/1.5),4);x=np.linspace(0,1,n);P=a+(b-a)*x[:,None]+[0,0,1.];k=(x*ln>skip)&((1-x)*ln>skip)
    if not k.any():return True
    if inwood(P[k],kr).min()<m:return False
    return all(np.linalg.norm(P[k]-q,axis=1).min()>w+1.5 for q,w in BODY if not any(np.linalg.norm(q-o)<1 for o in own))
def rim(H,q):
    v=q-H[2];n2=np.array([-H[5][1],H[5][0],0]);u=np.array([v@H[5]/H[3],v@n2/H[4]]);u/=max(np.hypot(*u),1e-6);return H[2]+H[5]*u[0]*H[3]*1.5+n2*u[1]*H[4]*1.55
STAIR={}
def hangjoin(H,k):
    # 先接旁边吊着的屋;附近没有,就从枝背绕一条路下来
    c=[]
    for H2 in HANG:
        if H2[0]!=H[0]:continue
        a,b=rim(H2,H[2]),rim(H,H2[2]);ln=np.hypot(*(b-a)[:2])
        if 9<ln<95 and abs(b[2]-a[2])<.28*(ln-4):c.append((ln,a,b,H2))
    for ln,a,b,H2 in sorted(c,key=lambda t:t[0])[:4]:
        if clearline(a,b,own=(H[2],H2[2])) and not any(crossb(a,b,q) for q in BR):JP[0]=b;return lambda:bridge(a,b)
    if len(STAIR.get(k,[]))>=(5 if NEED[0] else 3) or any(abs(H[1]-q)<110 for q in STAIR.get(k,[])):return None
    for sg in(1,-1):
        for l1 in(H[1]-18,H[1]+18,H[1]):
            X=sidepath(k,sg,l1,H[2][2]+2.)
            if X is None:continue
            e=X[-1];b=rim(H,e);ln=np.hypot(*(b-e)[:2])
            if ln>7 and 2.<.28*(ln-4) and clearline(e,b,own=(H[2],)):
                JP[0]=b
                def go():STAIR.setdefault(k,[]).append(H[1]);drawside(X,'绕到枝%s下面'%k,k);bridge(PATHS[-1]['P'][-1],b)
                return go
    return None
def crossb(a,b,q):
    n=max(int(np.linalg.norm(b-a)/2),3);P=(a+(b-a)*np.linspace(0,1,n)[:,None])[1:-1];d,i=cKDTree(q[:,:2]).query(P[:,:2]);m=np.minimum(np.linalg.norm(P-a,axis=1),np.linalg.norm(P-b,axis=1))>5;return bool(((d<2.4)&(np.abs(q[i,2]-P[:,2])<2.8)&m).any())
BR=[]
# 主路的最高处接到大枝:在木头碰不到的地方找最短的木桥
def overwood(P):
    # 一条线碰到木头的地方,抬到木头上面
    P=np.array(P,float);c=P.mean(0);R=np.hypot(*(P[:,:2]-c[:2]).T).max();W=WOODP[np.hypot(WOODP[:,0]-c[0],WOODP[:,1]-c[1])<WOODP[:,3]+R+3];d2=((P[:,None,:2]-W[None,:,:2])**2).sum(2);r2=(.95*W[:,3])**2;hh=np.sqrt(np.maximum(r2-d2,0));T_=W[None,:,2]+hh;B_=W[None,:,2]-hh;z=P[:,2].copy()
    for _ in range(20):
        m=(d2<r2)&(B_<z[:,None]+.3)&(T_+.2>z[:,None]+.01);n=np.where(m,T_+.2,-1e9).max(1);u_=n>z
        if not u_.any():break
        z[u_]=n[u_]
    P[:,2]=z;return P
def joinlimb(k,src,lim=190):
    A=[]
    for Y in PATHS:
        if Y['kind'] in src or Y['nm'] in src:
            f=flat_(Y['u'],Y['segs']);A+=[Y['P'][i]+0. for i in np.flatnonzero(f)[::3]]
    A=np.array(A);A=A[A[:,2]-F>380];q=LP[k];q=q[q[:,0]<ZE[k]+160][::3];B=q[:,2:5];d=np.linalg.norm(A[:,None,:2]-B[None,:,:2],axis=2);dz=np.abs(A[:,None,2]-B[None,:,2]);sc=np.where((dz<.3*d)&(d<lim),d+1.2*dz,1e9)
    for t in np.argsort(sc.ravel())[:90000:11]:
        i,j=np.unravel_index(t,sc.shape)
        if sc[i,j]>1e8:break
        a,b=A[i],B[j];ln=d[i,j]
        if ln<60:
            n=max(int(ln/.8),6);x=np.linspace(0,1,n);P=overwood(a+(b-a)*x[:,None]);P[0]=a;P[-1]=b;P[1:-1,2]=gaussian_filter1d(P[1:-1,2],1.5,mode='nearest');u=x*ln;z=maj(u,P[:,2],.36)
            if abs(z[0]-a[2])<.05 and abs(z[-1]-b[2])<.05 and (z-P[:,2]).max()<12:P[:,2]=z;strip(P,2.,'接到大枝'+k,'木桥',LOWS,lampd=12,fix=False);BR.append(PATHS[-1]['P']);print('大枝',k,'沿着木头接上 长',round(float(ln)),'高低差',round(float(dz[i,j])));return True
            continue
        if clearline(a,b,.35,5.,k=.95) and not any(crossb(a,b,Y['P']) for Y in PATHS if Y['kind'] in('主路','枝路')):bridge(a,b,2.,'接到大枝'+k);print('大枝',k,'接上了 桥长',round(float(d[i,j])),'高低差',round(float(dz[i,j])));return True
    t=int(np.argmin(sc));i,j=np.unravel_index(t,sc.shape);a,b=A[i],B[j];0 and print('试',(a-[0,0,F]).round(),(b-[0,0,F]).round(),inwood(a+(b-a)*np.linspace(0,1,12)[:,None]+[0,0,1.],.95).round(1));print('大枝',k,'接不上',float(sc.min()));return False
HANG=[]
QIANG_=globals().get('QIANG_',{});CLC={'B':[700,800,900,990],'G':[700,790]}
def onlimb(p,p2,rr,d,nn,sl,grp,cat='住家',nm='',kd=None,l_=0.):
    kd=kd or (g.choice(['枝背上','枝下面'],p=[.3,.7]) if rr>9 else '枝下面');L_=g.uniform(7,13);W_=g.uniform(5.2,7);LAST.clear();h=g.uniform(3.2,8);sd=g.choice([-1,1]);up=np.array([0,0,1.]);wall=g.choice(WALLS);lf=g.choice(LEAF+['8a6a45','6f7f45'])
    if kd=='枝背上':
        if l_<ZE[K_]+6:return False
        y=g.choice([-1,1])*g.uniform(W_*.5+3.6,max(W_*.5+4,.42*rr));y0=float(np.interp(l_,LP[K_][:,0],LP[K_][:,1]))
        if abs(y)>.5*rr:return False
        sd=-np.sign(y);o=np.r_[p[:2]+nn[:2]*y,p[2]+np.sqrt(rr*rr-y*y)+.3];c_=np.array([o+d*L_*.42*i_+nn*W_*.42*j_ for i_ in(-1,0,1) for j_ in(-1,0,1)]);zt_=barktop(c_-[0,0,3.],.6,12.);o[2]=zt_.max()+.1
        if np.ptp(zt_)>4.5:return False
        if NEED[0] and not incr(o+np.array([0,0,3.])) or any(np.linalg.norm(o-q_)<L_*.6+w2+13 for q_,w2 in BODY):return False
        j=int(np.argmin(np.hypot(*(LP[K_][:,2:4]-(o+nn*sd*(W_*.5+2.4))[:2]).T)));e=LP[K_][j,2:5];f_=e-o;s2=1 if f_[:2]@nn[:2]*sd>0 else -1
        if s2<0:return False
        a_=o+nn*sd*(W_*.52+1.6);b_=e.copy()
        if not linkto(a_,b_,1.6,'','',False,.34):return False
        if (inbark(a_+(b_-a_)*np.linspace(0,1,24)[2:-2,None]+[0,0,1.2])<.15).any():return False
        rec('门前%d'%(len(HOME)+1),2,[0,2.],np.array([a_-nn*sd*.6,a_+nn*sd*.4]),[[0,2.,a_[2],a_[2],0]],'门前');linkto(a_,b_,1.6,'到%d'%(len(HOME)+1),'家路');u_=np.linspace(-1.6,1.6,5);sheet_(np.stack([a_-nn*sd*1.4+np.outer(u_,d),a_+nn*sd*.5+np.outer(u_,d)],1),'a98a5c','Props');LAST['door']=a_;LAST['more']={'最大宽':round(L_*1.05,1),'最大深':round(W_*1.05,1)}
        # 顺着枝长的一间:一头高一头低,屋顶歪到一边
        shell(o,d,nn,[(L_*.52,W_*.55,-5.,0,0),(L_*.56,W_*.6,-1.6,0,0),(L_*.55,W_*.58,.1,0,0),(.1,.1,.1,0,0)],'8a7458',.05);shell(o,d,nn,[(L_*.46,W_*.46,0,0,0),(L_*.5,W_*.5,h*.4,0,0),(L_*.46,W_*.45,h*.72,.3*sd,0)],wall,.07);shell(o,d,nn,[(L_*.62,W_*.68,h*.62,.2*sd,0),(L_*.5,W_*.52,h*.86,.7*sd,0),(L_*.3,W_*.26,h*1.12,L_*.14*sd,0),(.15,.1,h*1.3,L_*.26*sd,0)],lf,.09)
        f=nn*sd;fr=o+f*W_*.52
    else:
        # 挂在枝下面:像一颗编起来的长种子
        L_=g.uniform(6.5,9.2)*(1.25 if cat!='住家' else 1);W_=max(L_*g.uniform(.7,1.),4.6);h=g.uniform(4.6,10);y=g.uniform(-.95,.95)*rr;o=np.r_[p[:2]+nn[:2]*y,p[2]-np.sqrt(rr*rr-y*y)-g.uniform(7,26)-h]
        if NEED[0] and not incr(o+np.array([0,0,3.])) or any(np.linalg.norm(o-q_)<L_*.6+w2+13 for q_,w2 in BODY):return False
        t0=p[2]-np.sqrt(rr*rr-y*y);f=nn*sd;H=(grp,l_,o,L_*.5,W_*.5,d,f,np.r_[p[:2],p[2]+rr*.93])
        J=hangjoin(H,K_)
        if J is None:return False
        shell(o,d,nn,[(.2,.2,-h*.28,0,0),(L_*.36,W_*.36,-h*.12,0,0),(L_*.5,W_*.5,.15,0,0),(L_*.53,W_*.53,h*.38,0,0),(L_*.4,W_*.4,h*.72,.2*sd,0)],wall,.06);shell(o,d,nn,[(L_*.62,W_*.62,h*.6,0,0),(L_*.45,W_*.45,h*.84,.2*sd,0),(.25,.25,h*1.12,0,0)],lf,.08)
        for a in(0,2.1,4.2):tube(np.array([o+[np.cos(a)*L_*.36,np.sin(a)*W_*.36,h*.75],o+[np.cos(a)*.5,np.sin(a)*.5,h*1.15],np.r_[o[:2]+[np.cos(a)*2,np.sin(a)*2],t0+.8]]),[.22,.17,.34],5,0,'6b5136')
        fr=o+f*W_*.55;HANG.append(H);t_=np.linspace(0,tau,25);C_=o+np.outer(np.cos(t_)*L_*.66,d)+np.outer(np.sin(t_)*W_*.68,nn);rec('门前%d'%(len(HOME)+1),1.4,np.r_[0,np.cumsum(np.hypot(*np.diff(C_[:,:2],axis=0).T))],C_,[[0,1,o[2],o[2],0]],'门前');J();LAST['door']=fr+f*.9;LAST['more']={'最大宽':round(L_*1.06,1),'最大深':round(W_*1.06,1),'桥接到':(JP[0]+O3).round(2).tolist()}
        shell(o,d,nn,[(L_*.78,W_*.8,-.35,0,0),(L_*.8,W_*.84,.0,0,0),(.1,.1,.0,0,0)],'a98a5c',.06);t_=np.linspace(0,tau,17);tube(o+np.outer(np.cos(t_)*L_*.78,d)+np.outer(np.sin(t_)*W_*.82,nn)+[0,0,1.1],.1,4,0,'6f8f4a')
        if cat=='店':ax=np.linspace(-1,1,7);sheet_(np.stack([fr+np.outer(ax*L_*.42,d)+f*k_+np.array([0,0,z_]) for k_,z_ in((-.1,3.),(.9,2.75),(1.7,2.2))],1),g.choice(AWN),'Props')
    pane_(fr-d*1.3,f,.62,.05,2.25,'6f4f34','Props');pane_(fr+d*L_*.14,f,g.uniform(.7,1.1),1.,2.9,'ffd77e','ElderGlow');pane_(o+d*L_*.51,d,.7,1.1,2.6,'ffcf6e','ElderGlow');lamp(fr+f*1.2-d*2.3+[0,0,2.],.4);BODY.append((o,L_*.6));reg(nm,cat,grp,'大枝',o,f,L_,h,2 if h>6.8 else 1,kd,np.array([[-L_/2,0],[L_/2,0],[L_*.4,h*.7],[0,h],[-L_*.4,h*.7]]));return True
def limbspot(P,Rr,L,l_,sg,cat,nm,sz,grp):
    global K_
    K_=grp[-1]
    p=np.array([np.interp(l_,L,P[:,j]) for j in range(3)]);p2=np.array([np.interp(l_+4,L,P[:,j]) for j in range(3)]);rr=float(np.interp(l_,L,Rr))*.93;d=p2-p;sl=d[2]/max(np.hypot(*d[:2]),.1);d=np.r_[d[:2]/max(np.hypot(*d[:2]),1e-6),0];nn=np.array([-d[1],d[0],0])*sg;w,h,fl,kd=dims(cat,sz);h=min(h,rr*.95)
    if h<3.4 or rr<7 or abs(sl)>1.1:return False
    if cat=='住家' and g.random()<.62:
        kd=str(g.choice(['枝背上','枝下面'],p=[.35,.65]));kd='枝背上' if len(HANG)>=(12 if NEED[0] else 40) else kd
        if kd=='枝下面':l_=float(np.clip(g.choice(CLC[K_] if NEED[0] else CL[K_])+g.normal(0,38),12,L[-1]*.8));p=np.array([np.interp(l_,L,P[:,j]) for j in range(3)]);p2=np.array([np.interp(l_+4,L,P[:,j]) for j in range(3)]);rr=float(np.interp(l_,L,Rr))*.93;d=p2-p;sl=d[2]/max(np.hypot(*d[:2]),.1);d=np.r_[d[:2]/max(np.hypot(*d[:2]),1e-6),0];nn=np.array([-d[1],d[0],0])*sg
        return onlimb(p,p2,rr,d,nn,sl,grp,kd=kd,l_=l_)
    if l_<ZE[K_]*.6:return False
    fl=2 if h>6.1 else 1;v0=rr*g.uniform(.0,.4);o=np.r_[p[:2],p[2]+v0]+nn*rr*1.05
    if NEED[0] and not incr(o+np.array([0,0,3.])) or any(np.linalg.norm(o-q_)<w*.6+w2+13 for q_,w2 in BODY):return False
    X=None
    for s_ in((1,-1) if g.random()<.5 else (-1,1)):
        X=sidepath(K_,sg,l_-s_*(w*.5+1.6),o[2],s_)
        if X is not None:break
    if X is None:return False
    Bq=niche(o,d,nn,w,h,fl,kd,cat,g.uniform(2.6,3.4),None,4.5)
    if Bq is None:return False
    w=LAST['w'];dr_=LAST['door'];X=np.vstack([X,dr_[None]]);drawside(X,'到%d'%(len(HOME)+1),K_)
    BODY.append((o,w*.6));reg(nm,cat,grp,'大枝表面',o,nn,w,h,fl,kd,Bq[0],Bq[2]);return True
_p=[Y for Y in PATHS if Y['nm']=='主路' and abs(Y['P'][-1,2]-F-540)<2][0]['P'][-1];_m=voxroute((-290,300,-240,300,F+530,F+640),[(_p,None)],{k:LP[k][0,2:5] for k in 'BG'},'接到大枝',2.,(2.1,15.))
for _k in(12,25,40,60,85,110):
    if _m:print('再试',_m,_k);_m=voxroute((-290,300,-240,300,F+500,F+650),[(_p,None)],{k:LP[k][_k,2:5] for k in _m},'接到大枝',2.,(2.1,20.))
print('大枝没接上',_m)
HS={'B':['鸟食铺','斗篷铺'],'G':['颜料铺']}
want=143-sum(h['类']=='住家' for h in HOME);LM=[]
for k,cs2,pub in(('B',((.26,.3),(.46,.3),(.6,.15)),(('鸟信屋',1),('看云屋',2))),('G',((.25,.3),(.46,.3),(.62,.1)),(('守夜屋',2),))):
    a=LG[k];q=LQ(k,a[:,0]);P=np.column_stack([a[:,1:3],a[:,3]]);Rr=a[:,4]/.95;LM.append((k,P,Rr,a[:,0],cs2,pub))
for k,P,Rr,L,cs2,pub in LM:
    for pb in pub or ():
        for q in range(900):
            if limbspot(P,Rr,L,np.clip(cs2[-1][0]+g.normal(0,.05)*(1+q/90),.05,.72)*L[-1],g.choice([-1,1]),'公共',pb[0],pb[1],'大枝'+k):break
        else:HS[k].append(pb[0])
    for nm in HS[k]:
        ct='店' if '铺' in nm else '公共'
        K_=k
        for q in range(900):
            l_=float(np.clip(g.choice(CL[k])+g.normal(0,35),12,L[-1]*.7));p=np.array([np.interp(l_,L,P[:,j]) for j in range(3)]);p2=np.array([np.interp(l_+4,L,P[:,j]) for j in range(3)]);d=p2-p;sl=d[2]/max(np.hypot(*d[:2]),.1);d=np.r_[d[:2]/max(np.hypot(*d[:2]),1e-6),0];nn=np.array([-d[1],d[0],0])
            if onlimb(p,p2,float(np.interp(l_,L,Rr))*.93,d,nn,sl,'大枝'+k,ct,nm,'枝下面' if q<700 else '枝背上',l_):break
        else:print('枝上放不下',nm)
wt=[(m,c,f) for m in LM for c,f in m[4]];pw=np.array([f for *_,f in wt]);pw/=pw.sum()
for _ in range(want):
    NEED[0]=_<30
    for q in range(900):
        (k,P,Rr,L,_c,_p),c,f=wt[g.choice(len(wt),p=pw)]
        if NEED[0]:
            k,P,Rr,L,_c,_p=LM[0 if g.random()<.8 else 1]
            if limbspot(P,Rr,L,g.uniform(.42,.8)*L[-1],g.choice([-1,1]),'住家','',0,'大枝'+k):break
            if q<700:continue
            NEED[0]=False
        if limbspot(P,Rr,L,np.clip(c+g.normal(0,.075)*(1+q/90),.04,.72)*L[-1],g.choice([-1,1]),'住家','',0,'大枝'+k):break
    else:print('枝上住家放不下');break
NEED[0]=False;print('树冠里',sum(bool(h.get('树冠里')) for h in HOME),'吊着',len(HANG))
# 小树和草丛,长在台子和屋檐上的土里
def bush(o,r,tree):
    X=np.array([1.,0,0]);Y=np.array([0,1.,0]);z=0
    if tree:z=r*g.uniform(1.3,2);tube(np.array([o-[0,0,.5],o+[.15*r,.1*r,z*.5],o+[0,0,z+.2]]),[.18*r,.13*r,.09*r],6,0,'6b5136')
    for j in range(3 if tree else 2):
        c=o+[g.uniform(-.7,.7)*r,g.uniform(-.7,.7)*r,z+g.uniform(0,.5)*r];k=r*g.uniform(.6,.95);patch([ringat(c,X,Y,k*.5,-.35*k,8),ringat(c,X,Y,k,.05*k,8),ringat(c,X,Y,k*.75,.5*k,8),ringat(c,X,Y,.05,.8*k,8)],g.choice(['5f9c4c','6aa658','7cb25a','4f8a4a']))
for D in DECKS:
    for k in range(3,D.n-3,2):
        if D.WW[k]>4.6 and g.random()<.34:
            o=deckpt(D,k,D.WW[k]-1.2);
            if all(np.linalg.norm(o-q_)>w2+1.5 for q_,w2 in BODY):bush(o,g.uniform(.8,2.),g.random()<.5)
        elif g.random()<.12:bush(deckpt(D,k,D.WW[k]+.1)-[0,0,.6],g.uniform(.5,.9),False)
# 吊着的屋子之间有木桥;每一串有一头用梯桥接到枝背的路
print('木桥',len(BR),'长',[round(float(np.linalg.norm(b[-1]-b[0]))) for b in BR],'吊着',len(HANG))
# 藤篮:老人和货物不用爬
for a,h0,h1 in((20,42,104),(52,104,139),(154,150,208),(66,120,262),(96,262,351),(118,360,402),(146,404,441),(104,440,490),(243,30,176)):
    r=float(np.max(env(np.full(30,a)+np.linspace(-.5,.5,30),np.linspace(h0,h1,30))))+5.5;tube(cyl(np.full(6,r),np.full(6,float(a)),np.linspace(h0,h1+6,6)),.1,4,0,'8a7a4a');z=h0+(h1-h0)*g.uniform(.2,.8);o=cyl(np.array([r]),np.array([float(a)]),np.array([z]))[0];X=np.array([1.,0,0]);Y=np.array([0,1.,0]);patch([ringat(o,X,Y,.9,0,10),ringat(o,X,Y,1.25,1.1,10),ringat(o,X,Y,1.05,1.15,10)],'b58c52');lamp(o+[0,0,2.2],.35);LIFT.append([a,h0,h1]);tube(cyl(np.array([r+.3,r-6.5]),np.full(2,float(a)),np.array([h1+6.,h1+4])),[.35,.7],6,0,'7a5f40')
print('太陡排不下',len(BAD),BAD[:12]);print('屋',Counter(h['类'] for h in HOME),Counter(h['在'] for h in HOME),Counter(h['凹处'] for h in HOME),Counter(h['群'] for h in HOME),len(HOME))
for Y in PATHS:
    if Y['kind'] in('木桥','门前','台'):continue
    q=Y['P'];db=inbark(q+[0,0,1.2]);gd=q[:,2]-ground(q[:,:2]);k_=(db<-.1);f_=(db>8)&(gd>2.5)
    if k_.sum()*.6>1.5 or f_.sum()*.6>5:print('检查',Y['nm'],Y['kind'],'长',round(float(Y['u'][-1])),'埋',round(k_.sum()*.6,1),round(float(db.min()),1),'悬空',round(f_.sum()*.6,1),round(float(db.max())),(q[np.argmax(f_ if f_.any() else k_)]-[0,0,F]).round())
print('缺',[n for n in '橡果面包铺 热汤小馆 果汁铺 糖铺 菜铺 果干坚果铺 鞋铺 斗篷铺 剪发铺 香皂铺 弯枝家具铺 绳篮铺 颜料铺 小苗铺 鸟食铺 旧物铺 听心屋 歇脚屋 小芽屋 果子灯房 洗晒屋 编绳屋 跳舞屋 鸟信屋 澡屋 看云屋 大桌屋 过夜屋 木作屋 画墙屋 玩具屋 棋屋 守夜屋'.split() if n not in {h['名字'] for h in HOME}])

# ---- 把树皮真的挖进去一点:洞口附近的面切细,边往里收,里面的面拿掉
# ==== 树里的瀑布:水从树干上一个往里凹的大洞里涌出来,先贴着树皮流一段,到树股最鼓的地方整片掉下去,落进树脚的水池
if 'WF' not in globals():WF,WH=106.,158.
_o=cyl(np.array([float(env(WF,WH))]),np.array([WF]),np.array([WH]))[0];_out=np.r_[_o[:2]-axis(np.array(WH)).reshape(-1)[:2],0.];_out/=np.linalg.norm(_out);_tn=np.array([-_out[1],_out[0],0.])
if (cyl(np.array([150.]),np.array([WF+5]),np.array([WH]))[0]-cyl(np.array([150.]),np.array([WF]),np.array([WH]))[0])@_tn<0:_tn=-_tn
_a=np.linspace(0,tau,41)[:-1];_B=np.column_stack([14.5*np.cos(_a)*(1+.13*np.sin(2*_a+.6)+.07*np.sin(5*_a)),9.5*np.sin(_a)*(1+.16*np.cos(3*_a+1))+3.5*np.cos(_a)+1.5])
CARVE.append((_o,_tn,_out,_B,-26.,24.))
def hole():
    f_=WF+np.degrees(_B[:,0]/float(env(WF,WH)));h_=WH+_B[:,1];R0=cyl(env(f_,h_)+.6,f_,h_);rows=[R0]
    c=_o+np.array([0,0,1.5])
    for k,(dp,sc) in enumerate(((2.5,1.0),(6,.93),(12,.8),(20,.62),(30,.38),(36,.05))):
        q=c+_tn*(_B[:,:1]*sc)+np.array([0,0,1.])*((_B[:,1:]-1.5)*sc)-_out*dp;w=min(1,dp/8.);rows.append((R0-_out*dp)*(1-w)+q*w)
    cs=['8a6a45','6d5236','4d3b2a','33291f','241e19','1b1714'];n=len(_B)
    for a,b,c_ in zip(rows[:-1],rows[1:],cs):
        cc=mesh.rgb(c_);a,b=a+O3,b+O3
        for i in range(n):
            j=(i+1)%n;v=[a[i],a[j],b[j],b[i]]
            for t in((0,1,2),(0,2,3),(0,2,1),(0,3,2)):mesh.groups['Props'].append((v[t[0]],v[t[1]],v[t[2]],cc))
hole()
# ==== 树根底下能走的空:洞口往里凹,里面有光
_PS=np.array([(3.0,-.9),(3.05,1.6),(2.5,3.4),(1.2,4.6),(-.5,4.9),(-2.1,3.9),(-2.95,2.),(-3.0,-.9)])
def _pd(p):d=np.gradient(p[:,:2],axis=0);d=np.column_stack([gaussian_filter1d(d[:,0],2,mode='nearest'),gaussian_filter1d(d[:,1],2,mode='nearest')]);return d/np.maximum(np.hypot(*d.T),1e-6)[:,None]
PASSI=[]
for pi_,p in enumerate(PASS):
    d=_pd(p);inn=inwood(np.column_stack([p[:,:2],p[:,2]+2.2]),.97)<.6
    for k in range(0,len(p),5):
        out_=np.r_[d[k],0.];tn_=np.array([-d[k][1],d[k][0],0.]);CARVE.append((np.r_[p[k,:2],p[k,2]],tn_,out_,_PS*(1+.03*np.sin(k+np.arange(8)*2.))[:,None],-3.4,3.4))
    u=np.linspace(0,1,15);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(_PS,axis=0).T))]/np.hypot(*np.diff(_PS,axis=0).T).sum();S_=np.column_stack([np.interp(u,L_,_PS[:,j]) for j in(0,1)])
    G_=[]
    for k in range(len(p)):
        s_=S_*(1.02+.035*np.sin(k*.55+np.arange(15)*1.1)+.03*np.sin(k*.21+pi_))[:,None];tn_=np.array([-d[k][1],d[k][0],0.]);G_.append(p[k]+tn_*s_[:,:1]+np.array([0,0,1.])*s_[:,1:])
    G_=np.array(G_);iw=inwood(((G_[:-1,:-1]+G_[1:,1:])/2).reshape(-1,3),.96).reshape(len(p)-1,14)<-.15;cs2=[mesh.rgb(c) for c in('6b5136','75593b','5d472f','66703a')]
    for k in range(len(p)-1):
        for j in range(14):
            if not iw[k,j]:continue
            w9=.5+.28*np.sin(j*1.9+.05*k)+.2*np.sin(j*.8+k*.13);v=[(G_[a_]+O3) for a_ in((k,j),(k,j+1),(k+1,j+1),(k+1,j))];cc=tuple(np.array(mesh.rgb('5a4530'))*(1-w9)+np.array(mesh.rgb('8a6c48'))*w9)
            for t in((0,1,2),(0,2,3),(0,2,1),(0,3,2)):mesh.groups['Props'].append((v[t[0]],v[t[1]],v[t[2]],cc))
    for n_,k in enumerate(range(4,len(p)-3,11)):
        if inn[k]:sg=1 if n_%2 else -1;lamp(np.r_[p[k,:2]+np.array([-d[k][1],d[k][0]])*2.55*sg,p[k,2]+2.5],.5)
    PASSI.append(dict(中线=(p+[C[0],C[1],0]).round(2).tolist(),宽=5.4,高=4.6))
def emitbark():
    aff={}
    for ci,(o,tn,out,B,fw,wm) in enumerate(CARVE):
        c=o+np.array([0,0,B[:,1].max()*.5]);ix=np.array(KQ.query_ball_point(c,max(np.ptp(B[:,0]),np.ptp(B[:,1]))*.5+10),int)
        for k in ix:
            P=bil([v[None,None] for v in quad(k)],*XY5).reshape(-1,3)-o;d=P@out
            if d.max()<fw-.3 or d.min()>wm:continue
            if sdist(np.column_stack([P@tn,P[:,2]]),B)[0].min()<1.5:aff.setdefault(int(k),[]).append(ci)
    K=7;x,y=np.meshgrid(np.linspace(0,1,K+1),np.linspace(0,1,K+1),indexing='ij');f=mesh.groups['ElderBark'];off=0;cnt=0
    for gi,(G_,c_) in enumerate(GRID):
        m_,n_=G_.shape[0]-1,G_.shape[1];mine=[k for k in aff if off<=k<off+m_*n_]
        if not mine:E._strip(G_+O3,c_[:-1]);off+=m_*n_;continue
        q=np.roll(G_,-1,1);skip=set(mine)
        a_,b_,c2,d_=[(v+O3).reshape(-1,3).tolist() for v in(G_[:-1],q[:-1],q[1:],G_[1:])];cl=c_[:-1].reshape(-1,3).tolist()
        for k in range(m_*n_):
            if off+k not in skip:f.append((a_[k],b_[k],c2[k],cl[k]));f.append((a_[k],c2[k],d_[k],cl[k]))
        for k in mine:
            ia,ib=divmod(k-off,n_);P=bil([v[None,None] for v in quad(k)],x,y).reshape(-1,3);C4=[c_[min(ia+i_,m_-1),(ib+j_)%n_].astype(float) for i_,j_ in((0,0),(1,0),(0,1),(1,1))];col=np.broadcast_to(C4[0],(len(P),3)).copy();sn=np.full(len(P),9.);kill=np.zeros((K,K),bool)
            for ci in aff[k]:
                o,tn,out,B,fw,wm=CARVE[ci];r=P-o;uv=np.column_stack([r@tn,r[:,2]]);d=r@out;sd,nq=sdist(uv,B);on=(d>fw-.3)&(d<wm)
                Pm=P.reshape(K+1,K+1,3);cm=(Pm[:-1,:-1]+Pm[1:,:-1]+Pm[:-1,1:]+Pm[1:,1:]).reshape(-1,3)/4-o;sc=sdist(np.column_stack([cm@tn,cm[:,2]]),B)[0];dc=cm@out;kill|=((sc<0)&(dc>fw-.3)&(dc<wm)).reshape(K,K)
                sp=on&(np.abs(sd)<.3);P[sp]+=tn*(nq-uv)[sp][:,:1]+np.array([0,0,1.])*(nq-uv)[sp][:,1:];s2=np.where(sp,0,np.maximum(sd,0));bv=.75*np.clip(1-s2/1.4,0,1)**2*np.clip(uv[:,1]/1.2+.4,0,1)*on;P-=out*bv[:,None];sn=np.minimum(sn,np.where(on,s2,9.))
            col*=(1-.42*np.clip(1-sn/1.3,0,1)**1.5)[:,None];P=(P+O3).reshape(K+1,K+1,3);col=col.reshape(K+1,K+1,3)
            for i in range(K):
                for j in range(K):
                    if kill[i,j]:continue
                    c=tuple(((col[i,j]+col[i+1,j+1])/2).tolist());v=[P[p_].tolist() for p_ in((i,j),(i,j+1),(i+1,j+1),(i+1,j))];f.append((v[0],v[1],v[2],c));f.append((v[0],v[2],v[3],c));cnt+=2
        off+=m_*n_
    print('凹处',len(CARVE),'切细的面',cnt)
emitbark()
for h_ in range(0,300,20):print('量',h_,[int(env(a,h_)) for a in range(70,146,5)],'芯',int(np.hypot(*(axis(float(h_))))))
print('池',POOL.centroid.coords[0],[(int(r),int(a)%360) for r,a in zip(*pf(np.array(POOL.exterior.coords)[::4]))])
# ---- 水:树杈上的露水,沿着两股主木中间的沟流下来,从下街落进萤光池
h=np.arange(498,112,-3.);ph=phi('B',h)+((phi('H',h)-phi('B',h))%360)*.5;R_=env(ph,h)+.8;R_=gaussian_filter1d(R_,2)
def water(q,w,c):
    q=np.asarray(q,float);d=np.gradient(q,axis=0);o=q.copy();o[:,2]=0;o[:,:2]-=axis(q[:,2]-F);nn=np.cross(d,o);nn/=np.maximum(np.linalg.norm(nn,axis=1)[:,None],1e-6);w=np.broadcast_to(np.asarray(w,float),len(q))[:,None];Z=np.stack([q-nn*w,q+nn*w],1)+O3;cc=np.array(mesh.rgb(c),float);E._strip(Z,cc,'Props',False);E._strip(Z[::-1],cc,'Props',False)
pc=POOL.centroid
def fall(f0,h0,h1,w,c,f1,spread=0):
    hh=np.arange(h0,h1,-1.6);x=np.linspace(0,1,len(hh));f=f0+(f1-f0)*x**1.1+.8*np.sin(hh/26+f0*3);r=env(f,hh)*.93+.5
    r=gaussian_filter1d(r,4.5,mode='nearest');r=np.maximum(r,np.maximum.accumulate(r)-2.2*np.arange(len(r))*.0-1.5);
    if spread:r=np.minimum(r,r[0]+4+.42*(h0-hh))
    water(cyl(r+.9,f,hh),w*(.25+.75*ease(x/.3))*(1+.22*np.sin(hh/9+f0*5)),c)
    return cyl(r+.9,f,hh)[-1]
# 上面:一条主水,几条细的,时分时合
fm=lambda q:float(phi('B',q)+((phi('H',q)-phi('B',q))%360)*.5)
for d_,w_ in((0,1.5),(1.6,.6),(-1.8,.8),(3.1,.35)):fall(fm(498)+d_,498,360,w_,'b4e2e2',fm(360)+d_*1.6)
# 下面:从街边的木缝里出来,散成很多股,贴着树根流进池子
cs_=['e9f8f5','cfeeec','b4e0e4','9ad0da','f6fcfa'];ld=[];gw=np.random.default_rng(31)
zp=float(land(*(np.array([pc.x,pc.y])+C)))
VW=8.6
def spout(f0,f1,w,k,dv):
    # 从洞里冲出来,往外飞一段再落下去;绕树的路从水后面走过去
    hl=WH-7.2+.35*np.sin(k*1.9);r0=float(np.max([env(f1+a_,hl+b_) for a_ in(-1,0,1) for b_ in(-2,0,2)]))+1.2;e=cyl(np.array([r0]),np.array([f1]),np.array([hl]))[0];n=e[:2]-axis(np.array(hl)).reshape(-1)[:2];n/=np.hypot(*n);H_=e[2]-zp-.7;T_=np.sqrt(H_/4.9);t=T_*np.linspace(0,1,42)**.75;v=VW+dv
    p=np.column_stack([e[0]+n[0]*v*t,e[1]+n[1]*v*t,e[2]-4.9*t*t]);I_=np.array([e-_out*d_+np.array([0,0,.5+.02*d_]) for d_ in(22,14,8,3)]);q=np.vstack([I_,p]);x=np.linspace(0,1,len(q));ww=w*(.7+.65*ease((x-.2)/.8))*(1+.16*np.sin(x*23+k*1.7));water(q,ww,cs_[int(gw.choice(5,p=[.27,.27,.22,.12,.12]))]);return p[-1]
# 三股:一股很宽,一股窄,一股细;每股都由很多条叠在一起
for fc,sp,n_,hw in((WF-.6,2.4,58,.8),(WF+2.9,.4,12,.7),(WF+3.9,.15,4,.5)):
    for j in range(n_):
        d=(gw.uniform(-1,1) if gw.random()<.35 else float(gw.choice([-.78,-.1,.55]))+gw.normal(0,.13))*sp;f1=fc+d;e=spout(f1,f1,hw*float(gw.choice([.35,.7,1.2,1.9],p=[.3,.35,.25,.1])),j,gw.uniform(-.9,1.7));ld.append(e)
ld=[e for e in ld if POOL.contains(sh.Point(e[0],e[1]))]
# 水落下去的地方:白色的水花和一圈圈水纹
for e in ld[::2]:
    for q in range(2):
        c_=e[:2]+gw.normal(0,3.2,2);r_=gw.uniform(1.2,3.6);a=np.linspace(0,tau,11);v=[np.r_[c_+r_*(1+.2*np.sin(3*b+q))*np.array([cos(b),sin(b)*.8]),zp+.6+.05*q]+O3 for b in a];o=np.r_[c_,zp+.65+.05*q]+O3;cc=mesh.rgb('f6fcfa' if q else 'd9f2ef');mesh.groups['Props']+=[(o,v[i],v[i+1],cc) for i in range(10)]
    a_=gw.uniform(0,tau);dv=np.array([cos(a_),sin(a_)]);hu=gw.uniform(2,8);u=np.linspace(0,1,7);b_=np.column_stack([e[0]+dv[0]*hu*.8*u,e[1]+dv[1]*hu*.8*u,zp+.5+hu*4*u*(1-u)*.7]);water(b_,.35+.3*np.sin(pi*u),'f0faf8')
m_=np.mean([e[:2] for e in ld],0)
for k in range(9):
    r0=8+k*4.4;a=np.linspace(0,tau,61);q=np.column_stack([m_[0]+r0*1.25*np.cos(a),m_[1]+r0*np.sin(a),0*a+zp+.55]);
    for s_ in range(0,60,6):
        if gw.random()<.35+.05*k:continue
        qq=q[s_:s_+6]
        if not POOL.buffer(-1).contains(sh.LineString(qq[:,:2])):continue
        o_=q[s_:s_+6].copy();dd=(qq[:,:2]-m_)/np.hypot(*(qq[:,:2]-m_).T)[:,None];oo=qq.copy();oo[:,:2]+=dd*.45;E._strip(np.stack([qq,oo],1)+O3,np.array(mesh.rgb('dff4f2'),float),'Props',False);E._strip(np.stack([oo,qq],1)+O3,np.array(mesh.rgb('dff4f2'),float),'Props',False)
print('水落进池子',len(ld),'池面',zp-F)
# ---- 接到大叶团的枝,每一根都从大枝出来、到叶子里去
# ==== 树冠里的路:挖出能走的空,路边补小叶子,有些地方留一层叶子或藤要拨开
GATES=[]
def leafy():
    r2=np.random.default_rng(77);O_=O3;pts=[];wid=[];runs=[]
    for Y in PATHS:
        if Y['kind'] in('台','树根','门阶'):continue
        P=np.asarray(Y['P'],float);k=np.linspace(0,len(P)-1,max(int(Y['u'][-1]/1.5),2)).astype(int)
        if P[:,2].max()-F<520:continue
        q=P[k];m=np.array([incr(p+[0,0,1.5],.12) for p in q]);pts.append(q[m]);wid+= [Y['w']]*int(m.sum());runs.append((Y,k,m))
    pts=np.vstack(pts);wid=np.array(wid);Tp=cKDTree(pts*[1,1,.5]);HB=[(np.array(h['地板中心'])-O_,max(h['宽'],h.get('最大深',0),6)*.62,h['高']) for h in HOME if h.get('树冠里')]
    n0=n1=dr=0
    for i,(v,n,f,c) in enumerate(E.canopy):
        w=v-O_;core=len(v)==_NU
        if core:
            if not len(f):continue
            d=Tp.query(w*[1,1,.5])[0].min();hb=min([np.linalg.norm(w-o-[0,0,3],axis=1).min()-r for o,r,_ in HB] or [99])
            ins=any(True for p in pts[::6] if np.linalg.norm(p-w.mean(0))<np.ptp(w,axis=0).min()*.5) if d<60 else False
            if d<14 or hb<12 or ins:E.canopy[i]=(v[:0],n[:0],f[:0],c[:0]);dr+=1
            continue
        if not len(f):continue
        m=w[f].mean(1);j=Tp.query(m*[1,1,.5])[1];e=m-pts[j];lat=np.hypot(e[:,0],e[:,1]);bad=(lat<wid[j]/2+3.6)&(e[:,2]>-1.5)&(e[:,2]<6.5)
        for o,r,h in HB:e=m-o;bad|=(np.hypot(e[:,0],e[:,1])<r+3.6)&(e[:,2]>-3)&(e[:,2]<h+4.5)
        n1+=len(f);n0+=int(bad.sum())
        if bad.any():
            E.canopy[i]=(v,n,f[~bad],c)
    def leaves(q,sz,al=None):
        m=len(q);al=r2.normal(0,.5,(m,3))+[0,0,-.7] if al is None else al;al/=np.linalg.norm(al,axis=1)[:,None];sd=np.cross(al,r2.normal(size=(m,3)));sd/=np.linalg.norm(sd,axis=1)[:,None];sz=np.asarray(sz).reshape(-1,1);nn=np.cross(al,sd);nn*=np.sign(nn[:,2:]+1e-6)
        v=np.stack([q-al*sz*.8,q+sd*sz*.36,q+al*sz,q-sd*sz*.36],1);I=np.arange(m)[:,None]*4;col=np.array([[138,186,92],[152,192,90],[112,170,88],[164,196,90]],float)[r2.integers(0,4,m)]/255*r2.uniform(.85,1.1,(m,1))
        E.canopy.append((v.reshape(-1,3)+O_,np.repeat(nn,4,0),np.concatenate([I+[0,1,2],I+[0,2,3]]),np.repeat(np.column_stack([col,r2.uniform(.42,.8,m)]),4,0)))
    allq=np.vstack([np.asarray(Y['P'],float)[::2] for Y,_,_ in runs]);Ta=cKDTree(allq*[1,1,.6]);S_=[]
    for Y,k,m in runs:
        q=np.asarray(Y['P'],float)[k]
        if len(q)<4 or not m.any():continue
        d=np.gradient(q,axis=0);d/=np.maximum(np.hypot(*d[:,:2].T),1e-6)[:,None]
        for a in np.flatnonzero(m):
            for sg in(-1,1):
                if r2.random()<.45:continue # 有些地方敞开,看得到外面
                c=q[a]+np.r_[-d[a,1],d[a,0],0]*sg*(Y['w']/2+r2.uniform(1.6,4.5))+[0,0,r2.uniform(-1.2,4.)];z=r2.normal(0,[.8,.8,.7],(int(r2.integers(8,20)),3))+c;S_.append(z)
    if S_:
        q=np.vstack(S_);dd=Ta.query(q*[1,1,.6])[0];q=q[dd>1.75]
        for o,r,h in HB:q=q[~((np.hypot(*(q-o)[:,:2].T)<r+1.4)&(q[:,2]>o[2]-2)&(q[:,2]<o[2]+h+1.5))]
        leaves(q,r2.uniform(.35,.8,len(q)));print('路边小叶',len(q))
    doors=np.array([np.array(h['门前的点'])-O_ for h in HOME])
    def flat(Y,u):
        for a_,b_,z0,z1,n_ in Y['segs']:
            if a_<=u<=b_:return not n_ and abs(z1-z0)<.12 and u-a_>.35 and b_-u>.35
        return False
    def addg(Y,j,kind,q,H=2.6):
        P=np.asarray(Y['P'],float);p=P[j]
        if any(np.linalg.norm(np.array(v[:3])-O_-p)<20 for v in GATES) or np.linalg.norm(doors-p,axis=1).min()<6:return False
        a,b=P[max(j-2,0)],P[min(j+2,len(P)-1)];t=(b-a)[:2];t=t/np.hypot(*t);s_=np.r_[-t[1],t[0],0];w=float(Y['w'])
        if kind=='叶':
            m=330;x=r2.uniform(-.5,.5,m)*(w+1.6);z=r2.uniform(0,1,m)**.8*H+.25;leaves(p+np.outer(x,s_)+np.outer(r2.normal(0,.22,m),np.r_[t,0])+np.outer(z,[0,0,1]),r2.uniform(.28,.55,m),np.column_stack([r2.normal(0,.3,(m,2)),-np.ones(m)]))
            for x in(-.5,.5):c=p+s_*x*(w+1.8);tube(np.array([c+[0,0,-.4],c+[0,0,1.6],c*.5+(p+[0,0,H*2.])*.5+[0,0,.5]]),[.11,.09,.04],5,0,'6b5136')
        else:
            top=q
            for x in np.linspace(-.5,.5,15)+r2.normal(0,.02,15):
                b=p+s_*x*(w+1.4)+np.r_[t,0]*r2.normal(0,.2);lo=p[2]+r2.uniform(.25,1.3);u=np.linspace(0,1,9);tube(np.column_stack([b[0]+.12*np.sin(u*7+x*9),b[1]+.12*np.cos(u*6+x*5),top+(lo-top)*u]),.055*(1-u*.5),4,0,'6f7a4e');n_=int((min(top,p[2]+5)-lo)*7);zz=r2.uniform(lo,min(top,p[2]+5),max(n_,2));leaves(np.column_stack([np.full(len(zz),b[0]),np.full(len(zz),b[1]),zz])+r2.normal(0,.08,(len(zz),3)),r2.uniform(.12,.24,len(zz)))
        GATES.append([*(p+O_).round(2).tolist(),round(float(np.arctan2(t[1],t[0])),3),round(w,2),H,kind]);return True
    # 叶门:走进叶团的地方先放,里面隔一段不一样的距离再放
    for Y,k,m in sorted(runs,key=lambda t:-t[2].sum()):
        u=np.asarray(Y['u'],float);nxt=-1.
        for a in range(1,len(k)-1):
            if not m[a]:nxt=-1.;continue
            if nxt<0:nxt=u[k[a]]+(3 if r2.random()<.55 else 70)
            if u[k[a]]>=nxt and flat(Y,u[k[a]]) and addg(Y,k[a],'叶',None):nxt=u[k[a]]+r2.uniform(95,240)
    # 藤门:头顶有大枝、藤能垂下来的地方
    for Y,k,m in runs:
        u=np.asarray(Y['u'],float);nxt=r2.uniform(15,60)
        for a in range(2,len(k)-2):
            if u[k[a]]<nxt or not flat(Y,u[k[a]]):continue
            p=np.asarray(Y['P'],float)[k[a]];e=np.hypot(*(WOODP[:,:2]-p[:2]).T);b=WOODP[:,2]-np.sqrt(np.maximum(WOODP[:,3]**2-e**2,0));z=b[(e<WOODP[:,3]*.92)&(b>p[2]+3.2)]
            if len(z) and z.min()<p[2]+24 and sum(v[6]=='藤' for v in GATES)<16 and addg(Y,k[a],'藤',float(z.min())+.8):nxt=u[k[a]]+r2.uniform(90,170)
    print('拿掉叶子',n0,'/',n1,'叶团芯',dr,'叶门',Counter(v[6] for v in GATES),'树冠里的路',round(sum(1.5*t[2].sum() for t in runs)),'屋',len(HB))
if PATHS:leafy()

cc,cr,cs,cl=CROWN;N=np.concatenate(NODE);N=N[(N[:,2]-F>610)&(N[:,3]<60)]
for i in np.argsort(-cr):
    if cr[i]<92:continue
    l=cc[i]-[0,0,cr[i]*cs[i]*.1];d=l-N[:,:3];j=int((np.linalg.norm(d,axis=1)+1.6*np.maximum(0,-d[:,2])+90*(N[:,3]<4)).argmin());a=N[j];ln=np.linalg.norm(l-a[:3])
    if ln<45:continue
    n_=max(8,int(ln/26));u=np.linspace(0,1,n_)[:,None];m=a[:3]*.45+l*.55+[0,0,-.1*ln];p=(1-u)**2*a[:3]+2*u*(1-u)*m+u*u*l;r0=min(a[3]*.6,5+.03*ln+.04*cr[i]);r_=1.2+(r0-1.2)*(1-u[:,0])**.85;tube(p,r_,8,g.random()*6,'857053');N=np.vstack([N,np.column_stack([p,r_])[3:]])
# 几丛细气根
for k,ph_ in(('B',.62),('B',.7),('D',.66),('E',.7),('D',.75)):
    P,Rr=[(t[1],t[2]) for t in TUBE if t[0]==k+str(PRI[k][3][0])][0];a=P[int(ph_*len(P))]
    for j in range(5):x=np.linspace(0,1,12);b=a+np.r_[g.normal(0,16,2),0];tube(np.column_stack([b[0]+6*np.sin(x*4+j),b[1]+5*np.cos(x*3),b[2]-g.uniform(60,190)*x]),1.5*(1-x)**.8+.2,5,j,'6f7a4e')
# ---- 地图上原有的 30 间树屋、小路和设施,位置不动
def mapHouse(pt,fl,parts,big_):
    x,y=pt;z=float(land(x+C[0],y+C[1]));r=5.6*(1.25 if big_ else 1);X=np.array([1.,0,0]);Y=np.array([0,1.,0]);H=4.2*fl
    bark=g.choice(['8a7458','6f5c4a','9a8464']);o=np.array([x,y,z]);n=12;le=g.uniform(-1.5,1.5,2)
    pr=[(1.75,-.5),(1.2,1.6),(1.,H*.45),(1.02,H*.78),(1.18,H)];patch([ringat(o+np.r_[le*(q/H),0],X,Y,r*k*(1+.05*np.sin(i)),q,n) for i,(k,q) in enumerate(pr)],bark)
    q=o+np.r_[le,H];patch([ringat(q,X,Y,r*1.3,0,n),ringat(q,X,Y,r*1.36,.5,n),ringat(q,X,Y,r*1.12,3.4,n)],'c9ac74')
    patch([ringat(q,X,Y,r*1.75,2.6,n),ringat(q,X,Y,r*1.35,5.,n),ringat(q,X,Y,r*.7,7.6,n),ringat(q,X,Y,.2,9.6,n)],g.choice(['7cb25a','5f9c5c','a4c766']))
    for k in range(int(g.integers(5,9))):
        a=g.random()*tau;h=g.uniform(1.5,H-1.5) if k>1 else g.uniform(.4,2.4)+H;R=r*(1.22 if k<2 else 1.16);c=o+[R*cos(a),R*sin(a),h];glow.ball(c[0]+C[0],c[1]+C[1],c[2],.95,'ffd98a',1,1.2,6)
    for pp in parts[1:4]:
        c=np.array([pp['x']-C[0],pp['y']-C[1],z+g.uniform(3.5,H)]);w=max(2.2,pp['w']*.42);patch([ringat(c,X,Y,.5,-w*1.1,9),ringat(c,X,Y,w,0,9),ringat(c,X,Y,w*.95,w*.8,9)],'c9ac74');patch([ringat(c,X,Y,w*1.35,w*.6,9),ringat(c,X,Y,w*.8,w*1.5,9),ringat(c,X,Y,.15,w*2.2,9)],'7cb25a')
for id_,nm,pt,fl,pa in HOUSE:mapHouse(pt,fl,pa,nm in('听叶学堂','叶书阁'))
for l,w_ in ROAD:
    n=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))];u=np.arange(0,n[-1]+4,5.);q=np.column_stack([np.interp(u,n,l[:,0]),np.interp(u,n,l[:,1])]);d=np.gradient(q,axis=0);d/=np.maximum(np.hypot(*d.T),1e-6)[:,None];nn=np.column_stack([-d[:,1],d[:,0]])*max(1.6,w_*.5)
    A,B=[np.column_stack([k,surfz(k)]) for k in (q-nn,q+nn)]
    for i in range(len(q)-1):
        v=[z_+O3 for z_ in(A[i],B[i],B[i+1],A[i+1])];c=mesh.rgb('b0a878');mesh.groups['Props']+=[(v[0],v[1],v[2],c),(v[0],v[2],v[3],c),(v[0],v[2],v[1],c),(v[0],v[3],v[2],c)]
        if i%5==0:e=(A if i%2 else B)[i];glow.ball(e[0]+C[0],e[1]+C[1],e[2]+1.8,.6,'a4ffe4',1,1.1,5)
# 远处的林子当比例尺
u=g.uniform(-5200,5200,(330000,2));q=np.hypot(*u.T);u=u[(q>400)&(q<5200)];x,y=(u+C).T
z=land(x,y);w=np.sin(x/310+y/420)+np.sin(x/170-y/240)+.6*np.sin(x/90+y/71)
k=(z>4)&(np.hypot(x-3270,y-4400)>260)&(w>.05+g.normal(0,.35,len(x)))&(g.random(len(x))<.62);x,y,z=x[k],y[k],z[k]
r=g.uniform(3.2,6.6,len(x))
near=(np.hypot(x-4850,y-6150)<900)|(np.hypot(x-C[0],y-C[1])<560)
for m,lv in((near,1),(~near,0)):
    b0,f0=E._ball(lv);X,Y,Z,R=x[m],y[m],z[m],r[m];nv=len(b0);wob=1+g.normal(0,.09,(len(X),nv,1))
    P=np.stack([X,Y,Z+R*.75],1)[:,None]+b0*wob*np.stack([R,R,R*1.02],1)[:,None];N=np.broadcast_to(b0*.6+[0,0,.4],P.shape)
    FF=(f0[None]+np.arange(len(X))[:,None,None]*nv).reshape(-1,3)
    cc=np.repeat(np.array([92,146,92])*g.uniform(.72,1.08,(len(X),1)),nv,0)/255.
    E.canopy.append((P.reshape(-1,3),N.reshape(-1,3),FF,np.column_stack([cc,.2+.42*np.tile(b0[:,2]*.5+.5,len(X))])))
print('forest',len(x),'crown tris',sum(len(c[2]) for c in E.canopy))
wood=np.array([[t[0],t[1],t[2],[c/255. for c in t[3]]] for t in mesh.groups['ElderBark']],'f4')
lt=[np.concatenate([p[f],np.concatenate([n[f].mean(1),c[f].mean(1)],1)[:,None][:,:,:3],c[f].mean(1)[:,None,:3],np.repeat(c[f][:,:,3].mean(1)[:,None,None],3,2)],1) for p,n,f,c in E.canopy[:-2]]
np.savez('/tmp/tree10.npz',wood=wood,leaf=np.concatenate(lt).astype('f4'))
a=Archive(out,'fixtures');a.drain();E.canopy_layer(a)
e_=cyl(np.array([655.]),np.array([84.]),np.array([0.]))[0]
views={'HeroMorn':[[4850,float(land(4850,6150))+330,6150],[2970,840,3850]],'FootMorn':[[e_[0]+C[0],float(land(e_[0]+C[0],e_[1]+C[1]))+92,e_[1]+C[1]],[2985,F+205,3870]]}
e2=cyl(np.array([470.]),np.array([62.]),np.array([0.]))[0];t2=cyl(np.array([60.]),np.array([80.]),np.array([0.]))[0];views['RootMorn']=[[e2[0]+C[0],float(land(*(e2[:2]+C)))+40,e2[1]+C[1]],[t2[0]+C[0],F+72,t2[1]+C[1]]]
for nm_,Yn,off,up_ in(('GateMorn','接到大枝',110,50),('GateBMorn','枝路G',130,50)):
    Y=[y for y in PATHS if y['nm']==Yn][-1]['P'];m_=Y[len(Y)*2//3];o_=m_[:2]/np.hypot(*m_[:2]);e_=m_+np.r_[o_*off,up_*.0+20];views[nm_]=[[float(e_[0]+C[0]),float(e_[2]),float(e_[1]+C[1])],[float(m_[0]+C[0]),float(m_[2]),float(m_[1]+C[1])]]
vf=views['FootMorn'];views['FootNight']=vf;views['RootNight']=views['RootMorn'];views['FootDusk']=vf;P_=lambda r,f,h:[float(v) for v in (lambda q:(q[0]+C[0],q[2],q[1]+C[1]))(cyl(np.array([float(r)]),np.array([float(f)]),np.array([float(h)]))[0])];HV='B';views['NearMorn']=[P_(272,34,150),P_(150,30,124)];views['CloseMorn']=[P_(205,36,121),P_(150,27,114)];hz=[H for H in HANG if H[0]=='大枝'+HV];c_=np.mean([H[2] for H in hz[:4]],0);f_=hz[0][6];e_2=[c_+f_*s*92+[0,0,-30] for s in(1,-1)];e_2=max(e_2,key=lambda q:q[:2]@T-.0*q[2]);views['HangMorn']=[[float(e_2[0]+C[0]),float(e_2[2]),float(e_2[1]+C[1])],[float(c_[0]+C[0]),float(c_[2]+4),float(c_[1]+C[1])]];views['HangNight']=views['HangMorn'];views['MidNight']=[P_(262,100,262),P_(150,103,236)];views['CloseNight']=views['CloseMorn'];views['BayMorn']=[P_(256,49,34),P_(192,60,9)];views['CloseB']=[P_(212,147,223),P_(165,148,214)];views['CloseBMorn']=views.pop('CloseB');views['BayNight']=views['BayMorn'];views['MidMorn']=[P_(262,100,262),P_(150,103,236)];w_=WALK[0];a_=w_[int(len(w_)*.62)];b_=w_[int(len(w_)*.18)];views['PathMorn']=[[a_[0]+C[0],float(a_[2])+4.4,a_[1]+C[1]],[b_[0]+C[0],float(b_[2])+18,b_[1]+C[1]]];b3_=np.r_[bay,F];d_=bay/np.hypot(*bay);e_3=bay+d_*46;views['BayMorn']=[[float(e_3[0]+C[0]),float(ground(e_3[None])[0])+15,float(e_3[1]+C[1])],[float(bay[0]+C[0]),float(ground(bay[None])[0])+6,float(bay[1]+C[1])]];views['BayNight']=views['BayMorn'];views['PathNight']=views['PathMorn']
if len(sys.argv)>2:views={k:v for k,v in views.items() if k in sys.argv[2].split(',')}
(Path(__file__).parent/'墙的位置.json').write_text(json.dumps(QIANG_,ensure_ascii=False,indent=0));(Path(__file__).parent/'位置.json').write_text(json.dumps({'中心':[*C,F],'根下的路':PASSI,'瀑布':dict(洞口中心=(_o+O3).round(2).tolist(),洞口宽=29,洞口高=19,水落点=[(e_+O3).round(2).tolist() for e_ in ld[::6]],池面海拔=round(zp,2)),'大树根':{n:dict(中线=[[round(float(v),1) for v in (*(p_[:2]+C[:2]),p_[2],r1)] for p_,r1 in list(zip(P_,np.asarray(r_)))[::4] if p_[2]-F<200]) for n,P_,r_,l_ in TUBE if n[0]!='s'},'台和路':[{'名字':d.name,'里边':(cyl(d.RI,d.PH,d.HH)+O3)[::4].round(1).tolist(),'外边':(cyl(d.RO,d.PH,d.HH)+O3)[::4].round(1).tolist()} for d in DECKS],'根背上的路':{str(k):(v+O3)[::3].round(1).tolist() for k,v in WALK.items()},'开口':OPEN,'屋':HOME,'藤篮':LIFT,'叶门':GATES,'木桥':[(q+O3)[::3].round(1).tolist() for q in BR],'走法':[{'名':Y['nm'],'类':Y['kind'],'宽':round(Y['w'],2),**({'外边':(Y['out']+O3).round(2).tolist()} if 'out' in Y else {}),'中线':np.column_stack([Y['u'],Y['P']+O3]).round(2).tolist(),'段':[[round(float(a),2),round(float(b),2),round(float(p),3),round(float(q),3),int(n)] for a,b,p,q,n in Y['segs']]} for Y in PATHS],'台阶':[(q+O3)[::3].round(1).tolist() for q in CLIMB],'木头':[{'名':nm,'点':np.column_stack([p+O3,r])[::5].round(1).tolist()} for nm,p,r,lv in TUBE]},ensure_ascii=False))
(out/'views.json').write_text(json.dumps(views))
import elf_pool;elf_pool.build();a.drain();a.close({'elder':{}})
