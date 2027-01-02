# 大造型：管子、贝壳、章鱼、大鱼、大船头、大罐
import math,random
from tk import *
def tube(m,P,R,n=14,sm=True,cap=True,alt=None):
    P=[Vector(p) for p in P];k=len(P);R=R if hasattr(R,'__len__') else [R]*k;T=[(P[min(i+1,k-1)]-P[max(i-1,0)]).normalized() for i in range(k)];u=T[0].orthogonal().normalized();rings=[]
    for i in range(k):
        u=(u-T[i]*u.dot(T[i])).normalized();w=T[i].cross(u);rings.append([P[i]+(u*math.cos(6.2832*j/n)+w*math.sin(6.2832*j/n))*R[i] for j in range(n)])
    for i in range(k-1):
        mm=m if not alt or i%2==0 else alt
        for j in range(n):face(mm,[rings[i][j],rings[i][(j+1)%n],rings[i+1][(j+1)%n],rings[i+1][j]],None,sm)
    if cap:face(m,rings[-1]);face(m,rings[0][::-1])
    return rings
def spline(C,k=8):
    C=[Vector(c) for c in C];C=[C[0]*2-C[1]]+C+[C[-1]*2-C[-2]];O=[]
    for i in range(1,len(C)-2):
        a,b,c,d=C[i-1:i+3]
        for j in range(k):t=j/k;O.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    O.append(C[-2]);return O
def scallop(f,u,v,z,r,m1='shA',m2='shB',ribs=11,spread=1.32,depth=.42,back=True):
    # 立着的扇贝，鼓的一面朝 +v
    N=ribs*4;K=12;g=[]
    for i in range(N+1):
        a=-spread+2*spread*i/N;w=math.cos(i/4*2*math.pi-math.pi)*.5+.5;row=[]
        for j in range(K+1):
            t=j/K;rr=r*(t**.85)*(1+.045*w*t)*(1-.06*abs(a/spread)**4);dv=r*depth*math.sin(math.pi*min(1,t*.86+.06))*(math.cos(a*.8))+(.05*r*w*t);row.append(f(u+rr*math.sin(a),v+dv,z+rr*math.cos(a)))
        g.append(row)
    for i in range(N):
        m=m1 if (i//2)%2==0 else m2
        for j in range(K):
            q=[g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]];q=q if j else [q[0],q[2],q[3]];face(m,q,None,True);back and face('shC',q[::-1],None,True)
    for e in(-1,1):face(m2,[f(u+e*r*.05,v+.1,z-.02*r),f(u+e*r*.34,v+.1,z-.04*r),f(u+e*r*.26,v+.12,z+.16*r),f(u+e*r*.05,v+.14,z+.2*r)][::(1 if e<0 else -1)]);face(m2,[f(u+e*r*.05,v+.05,z-.02*r),f(u+e*r*.34,v+.05,z-.04*r),f(u+e*r*.26,v+.05,z+.16*r),f(u+e*r*.05,v+.05,z+.2*r)][::(-1 if e<0 else 1)])
def shellmats():
    mat('shA','#f3b7a0',var=.04,rough=.5);mat('shB','#fbeadb',var=.03,rough=.5);mat('shC','#f8d9cb',var=.03,rough=.4)
def conch(f,u,v,z,s,m1='shB',m2='shA'):
    # 螺：一圈一圈的塔
    P=[];R=[]
    for i in range(110):
        t=i/109;a=t*6.2832*4.6;q=(1-t)**1.25;P.append(f(u+math.cos(a)*q*1.35*s,v+math.sin(a)*q*1.35*s,z+(.9+t*4.3-.2*q)*s));R.append((.06+1.12*(1-t)**1.2)*s)
    tube(m1,P,R,16);
    for i in range(0,95,4):
        t=i/109;a=t*6.2832*4.6;q=(1-t)**1.25;ball(m2,f(u+math.cos(a)*(q*1.35+1.05*(1-t)**1.2)*s,v+math.sin(a)*(q*1.35+1.05*(1-t)**1.2)*s,z+(1.05+t*4.35+.15*(1-t))*s),(.05+.24*(1-t))*s,1,8)
def eye(f,u,v,z,r,look=(0,.0)):
    f.ball('white',(u,v,z),r,1,18);f.ball('black',(u+look[0]*r,v+r*.52,z+look[1]*r),r*.62,1,16);f.ball('white',(u+look[0]*r+r*.2,v+r*1.0,z+look[1]*r+r*.25),r*.17,1,8)
def fish(E,p,ang,s,m1,m2,tilt=0,wire=True,mm='white'):
    # 布做的大鱼，长约 2.6*s
    x,y,z=p;f=Fr(x,y,ang,z);S=[(-1.3,.05),(-1.18,.32),(-.85,.55),(-.4,.66),(.1,.62),(.6,.45),(1.0,.26),(1.3,.13)];K=16
    ring=lambda u,r:[f(u*s,r*.62*s*math.cos(6.2832*j/K),(r*math.sin(6.2832*j/K)+tilt*u)*s) for j in range(K)]
    U=spline([(u,r,0) for u,r in S],4);g=[ring(q[0],max(.03,q[1])) for q in U]
    for i in range(len(g)-1):
        m=m1 if (i//3)%2==0 else m2
        if i<5:m=mm
        for j in range(K):face(m,[g[i][j],g[i+1][j],g[i+1][(j+1)%K],g[i][(j+1)%K]][::-1],None,True)
    t=lambda a,b:(a*s,.02,(b+tilt*a)*s)
    for Q in([t(1.2,.1),t(2.05,.75),t(1.75,0)],[t(1.2,-.1),t(1.75,0),t(2.05,-.75)],[t(-.3,.6),t(.35,1.05),t(.6,.42)],[t(-.1,-.6),t(.4,-.95),t(.5,-.45)]):
        f.quad(m1,Q);f.quad(m1,Q[::-1])
    for e in(-1,1):
        f.ball('white',(-.92*s,e*.29*s,(.14-tilt*.92)*s),.15*s,1,12);f.ball('black',(-.96*s,e*.38*s,(.15-tilt*.92)*s),.09*s,1,10)
        Q=[(-.35*s,e*.38*s,(-.1)*s),(.2*s,e*.85*s,-.35*s),(.25*s,e*.42*s,-.18*s)];f.quad(m2,Q);f.quad(m2,Q[::-1])
def prow(E,f,s,hull='hullb',band='boat3',deck='wood',ln=1.0):
    # 真的船头：从 v=0 往 +v 伸出，尖在 v=9s
    ST=[(0,2.5,0),(3*ln,2.45,.05),(5.5*ln,1.95,.35),(7.6*ln,1.0,.9),(9*ln,.06,1.5)];L=spline([(a,b,c) for a,b,c in ST],5);H0=4.6
    prof=lambda w,k:w*(math.sin(min(1,k)*math.pi/2)**.62)
    rows=[]
    for q in L:
        v,w,r=q[0],max(.03,q[1]),q[2];rows.append([(w,v,r,k/6) for k in range(7)])
    for e in(-1,1):
        for a,b in zip(rows,rows[1:]):
            for k in range(6):
                pt=lambda o,kk:(e*prof(o[0],kk/6)*s,(o[1]*(1 if kk==6 else 1)-(1-kk/6)*o[2]*1.6)*s,((H0+o[2])*kk/6)*s);Q=[pt(a[k],k),pt(b[k],k),pt(b[k+1],k+1),pt(a[k+1],k+1)];m=hull if k<4 else ('white' if k==4 else band);f.quad(m,Q if e<0 else Q[::-1]);f.quad(m,Q[::-1] if e<0 else Q)
    top=[(prof(q[1],1),q[0],q[2]) for q in L]
    for a,b in zip(top,top[1:]):f.quad(deck,[(-a[0]*s,a[1]*s,(H0-.4+a[2])*s),(a[0]*s,a[1]*s,(H0-.4+a[2])*s),(b[0]*s,b[1]*s,(H0-.4+b[2])*s),(-b[0]*s,b[1]*s,(H0-.4+b[2])*s)])
    for e in(-1,1):tube('wood',[f(e*(a[0]+.05)*s,a[1]*s,(H0+a[2]+.06)*s) for a in top],.1*s,8)
    f.cyl('wood',(0,6.5*s,(H0+.9)*s),(0,13*s,(H0+3.2)*s),.17*s,10,.08*s)
_oc=None
def spot(E,n,t0,r,off=None,rng=(.03,.97),face_street=True):
    # 在街边找一块真的空着的地方放大造型：不碰房子，不压路
    global _oc
    from streets import nm
    from shapely.geometry import Point,Polygon,box
    from shapely import affinity
    from shapely.strtree import STRtree
    if _oc is None:
        G=[affinity.translate(affinity.rotate(box(-q['w']/2,-q['d']/2,q['w']/2,q['d']/2),q['a'],origin=(0,0),use_radians=True),q['x'],q['y']) for q in E['HS']];_oc=(G,STRtree(G))
    G,T=_oc;L=E['SL'][n];W=E['W'];best=None
    for i in range(int(L.length*rng[0]),int(L.length*rng[1]),1):
        x,y,tx,ty=nm(L,i)
        for e in(-1,1):
            for o in([off] if off else [W[n]/2+r+k*.5 for k in range(0,7)]):
                px,py=x-ty*o*e,y+tx*o*e;c=Point(px,py)
                d=min((G[j].distance(c) for j in T.query(c.buffer(r+1))),default=9)
                if d<r:continue
                if any(k!=n and L2.distance(c)<W[k]/2+r*.8 for k,L2 in E['SL'].items()):continue
                s=abs(i-t0*L.length)+o*.8
                if best is None or s<best[0]:best=(s,i,e,px,py,tx,ty)
    if not best:return None
    _,i,e,px,py,tx,ty=best;a=math.atan2(ty,tx)+(math.pi if e>0 else 0);return Fr(px,py,a,E['H'](px,py)),i/L.length,e
