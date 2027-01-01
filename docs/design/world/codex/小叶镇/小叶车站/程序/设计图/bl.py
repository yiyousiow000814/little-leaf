# 大造型的共用工具：地毯面、环、齿轮、星、月、叶子
from big import *
from hb_big import at
E0={}
def ds(f,m,Q,sm=False):q=[f(*p) for p in Q];face(m,q,None,sm)
def surf(f,g,N,M,col,two=False,sm=True):
    # g(i,j)->(u,v,z)，col(i,j)->材料
    P=[[f(*g(i,j)) for j in range(M+1)] for i in range(N+1)]
    for i in range(N):
        for j in range(M):
            m=col(i,j)
            if not m:continue
            q=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]];face(m,q,None,sm);two and face(m,q[::-1],None,sm)
def ring(f,m,c,r,rr,n=36,a0=0,a1=6.2832,axis='v',alt=None):
    u,v,z=c;pt=lambda a:(u+r*math.cos(a),v,z+r*math.sin(a)) if axis=='v' else ((u,v+r*math.cos(a),z+r*math.sin(a)) if axis=='u' else (u+r*math.cos(a),v+r*math.sin(a),z))
    tube(m,[f(*pt(a0+(a1-a0)*i/n)) for i in range(n+1)],rr,12,alt=alt)
def ell(f,m,c,r,n=18,k=12,col=None):
    # 椭球 r=(ru,rv,rz)
    surf(f,lambda i,j:(c[0]+r[0]*math.sin(math.pi*j/k)*math.cos(6.2832*i/n),c[1]+r[1]*math.sin(math.pi*j/k)*math.sin(6.2832*i/n),c[2]-r[2]*math.cos(math.pi*j/k)),n,k,col or (lambda i,j:m),two=False)
def lathe(f,prof,c=(0,0,0),n=28,col='pot',ax='z',two=False):
    # prof: [(半径,高)]
    def g(i,j):
        a=6.2832*i/n;r,h=prof[j];return (c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+h) if ax=='z' else ((c[0]-r*math.cos(a),c[1]+h,c[2]+r*math.sin(a)) if ax=='v' else (c[0]+h,c[1]+r*math.cos(a),c[2]+r*math.sin(a)))
    surf(f,g,n,len(prof)-1,(lambda i,j:col) if isinstance(col,str) else col,two=two)
def rprof(P,k=5):return [(max(0.001,p[0]),p[1]) for p in spline([(a,b,0) for a,b in P],k)]
def gear(f,m,c,r,t=.5,teeth=14,hub='brs',spokes=6):
    u,v,z=c;n=teeth*4
    pr=[(r*(1.12 if (i%4) in(1,2) else .95)) for i in range(n)];ri=r*.72
    for i in range(n):
        a,b=6.2832*i/n,6.2832*(i+1)/n;R0,R1=pr[i],pr[(i+1)%n];o=lambda R,A,vv:(u+R*math.cos(A),vv,z+R*math.sin(A))
        for vv,s in((v+t/2,1),(v-t/2,-1)):q=[f(*o(ri,a,vv)),f(*o(R0,a,vv)),f(*o(R1,b,vv)),f(*o(ri,b,vv))];face(m,q[::-1] if s>0 else q)
        ds(f,m,[o(R0,a,v-t/2),o(R1,b,v-t/2),o(R1,b,v+t/2),o(R0,a,v+t/2)]);ds(f,m,[o(ri,a,v-t/2),o(ri,b,v-t/2),o(ri,b,v+t/2),o(ri,a,v+t/2)])
    for i in range(spokes):a=6.2832*i/spokes;f.cyl(m,(u+r*.12*math.cos(a),v,z+r*.12*math.sin(a)),(u+r*.76*math.cos(a),v,z+r*.76*math.sin(a)),r*.075,8)
    f.cyl(hub,(u,v-t*.7,z),(u,v+t*.7,z),r*.2,18)
def crescent(f,m,c,r,t=.5,open_=0,thin=.62,m2=None):
    # 立着的弯月，厚 t
    u,v,z=c;n=30;A=[-2.35+4.7*i/n for i in range(n+1)];d=r*thin
    def e(a):
        x,y=-r*math.cos(a),r*math.sin(a);k=math.cos(a*.665);w=max(.02,r*thin*k);return (x,y),(-(r-w)*math.cos(a),(r-w)*math.sin(a))
    ro=lambda p:(u+p[0]*math.cos(open_)-p[1]*math.sin(open_),z+p[0]*math.sin(open_)+p[1]*math.cos(open_))
    for a,b in zip(A,A[1:]):
        (o0,i0),(o1,i1)=e(a),e(b);o0,i0,o1,i1=map(ro,(o0,i0,o1,i1));P=lambda p,vv:(p[0],vv,p[1])
        ds(f,m,[P(o0,v+t/2),P(o1,v+t/2),P(i1,v+t/2),P(i0,v+t/2)],True);ds(f,m,[P(o0,v-t/2),P(o1,v-t/2),P(i1,v-t/2),P(i0,v-t/2)],True);ds(f,m2 or m,[P(o0,v-t/2),P(o1,v-t/2),P(o1,v+t/2),P(o0,v+t/2)],True);ds(f,m2 or m,[P(i0,v-t/2),P(i1,v-t/2),P(i1,v+t/2),P(i0,v+t/2)],True)
def rug(i,j,N,M,pal):
    # 织毯花样：边、齿、菱形
    a,b,c,d=pal;e=min(i,j,N-1-i,M-1-j)
    if e==0:return a
    if e==1:return b if (i+j)%2 else c
    if e==2:return a
    x=(i%12)-5.5;y=j-(M-1)/2;k=int(abs(x)+abs(y));return [d,c,b,a,d,a,c,b][k%8] if k<7 else a
def star(f,m,c,r,t=.2,n=8,k=.55,m2=None):
    u,v,z=c;p=[(u+(r if i%2==0 else r*k)*math.cos(math.pi*i/n+math.pi/2),z+(r if i%2==0 else r*k)*math.sin(math.pi*i/n+math.pi/2)) for i in range(2*n)]
    for i in range(2*n):
        a,b=p[i],p[(i+1)%(2*n)];mm=m if i%2 else (m2 or m)
        for s in(-1,1):ds(f,mm,[(u,v+s*t,z),(a[0],v,a[1]),(b[0],v,b[1])])
def arch(f,m,w,h,rr,v=0,z0=-.5,n=24,alt=None,flat=1):
    # 跨街的拱：直柱加半圆
    P=[(-w,v,z0)]+[(-w,v,z0+(h-w*flat-z0)*i/6) for i in range(1,6)]+[(-w*math.cos(math.pi*i/n),v,h-w*flat+w*flat*math.sin(math.pi*i/n)) for i in range(n+1)]+[(w,v,z0+(h-w*flat-z0)*i/6) for i in range(5,-1,-1)];tube(m,[f(*p) for p in P],rr,14,alt=alt)
def near(E,n,t,r=170):p=E['SL'][n].interpolate(t,normalized=True);return E['ok'](p.x,p.y,r)
def sp(E,n,t,r,**k):
    q=spot(E,n,t,r,**k);print('位置',n,r,q and [round(v,3) for v in q[1:]],q and (round(q[0].x,1),round(q[0].y,1)));return q and q[0]
def wall_(E,f,u,h,r=1.3):f.box('wall',u-r,-r,-2,u+r,r,h)
# ---------- 方向图用的重点建筑 ----------
def windtower(E,f,u,v,z,h,m,s=1.15):
    f.box(m,u-s,v-s,z,u+s,v+s,z+h);f.box('tileb',u-s-.06,v-s-.06,z+h*.42,u+s+.06,v+s+.06,z+h*.42+.35)
    for k in range(4):
        a=k*math.pi/2;c,q=math.cos(a),math.sin(a);R=lambda p,o:(u+p*c-o*q,v+p*q+o*c)
        for j in(-1,0,1):
            P=[(*R(j*.62*s-.2*s,s+.03),z+h*.55),(*R(j*.62*s+.2*s,s+.03),z+h*.55),(*R(j*.62*s+.2*s,s+.03),z+h*.9),(*R(j*.62*s-.2*s,s+.03),z+h*.9)];ds(f,'inn' if E['NIGHT'] else 'dkin',P)
            for zz in(.3,.72):f.cyl('woodd',(*R(j*.62*s,s-.1),z+h*zz),(*R(j*.62*s,s+.45),z+h*zz),.06,5)
    f.box(m,u-s-.12,v-s-.12,z+h,u+s+.12,v+s+.12,z+h+.22)
def floor(E,x,y,r0,r1,k,N=64,M=10,pal=('tileb','pvA','pvB','pvC')):
    # 贴着地面的圆形铺地，八角星花样
    mat('pvA','#f0e4c6',var=.05);mat('pvB','#c0733f',var=.08);mat('pvC','#dcc08a',var=.05);H=E['H'];g=lambda i,j:(lambda r,a:(x+r*math.cos(a),y+r*math.sin(a),H(x+r*math.cos(a),y+r*math.sin(a))+.05))(r0+(r1-r0)*j/M,6.2832*i/N)
    for i in range(N):
        for j in range(M):
            d=abs((i%8)-3.5);v=j/M*4.4;m=pal[0] if j in(M-1,) else (pal[2] if abs(v-d)<.55 else (pal[0] if v<d else pal[1+2*((i//8)%2)]));q=[g(i,j),g(i,j+1),g(i+1,j+1),g(i+1,j)];face(m,q)
def camelbig(E,n,t,flip=False,f=None,w=None):
    # 驼队路：八米高的大骆驼横跨街，人和车从肚子下面走
    f,L=(f,0) if f else at(E,n,t,flip);w=w or E['W'][n]/2+1.6;mat('cam','#d3a05f',var=.1);mat('cam2','#b98247',var=.08)
    # 身体沿 u 方向
    B=spline([(-w-1.0,0,6.6),(-w*.6,0,7.0),(-w*.2,0,7.15),(w*.25,0,7.1),(w*.7,0,6.9),(w+1.0,0,6.5)],5);R=[.9+1.15*math.sin(math.pi*(i+2)/(len(B)+3))**.6 for i in range(len(B))];tube('cam',[f(*p) for p in B],R,20)
    for u in(-w*.45,w*.42):lathe(f,rprof([(1.75,0),(1.6,.9),(1.05,1.9),(.35,2.5),(0,2.6)],4),(u,0,7.9),20,'cam2')
    for e in(-1,1):
        for v in(-1,1):S=spline([(e*w,v*.95,6.6),(e*(w+.15),v*1.15,4.4),(e*(w-.02),v*1.15,2.6),(e*(w+.05),v*1.15,.5),(e*(w+.05),v*1.15,-.6)],5);tube('cam',[f(*p) for p in S],[.72,.66,.6,.54,.48,.44,.4,.38,.42,.44,.38,.34,.32,.3,.32,.38,.46,.5,.5,.5,.5][:len(S)],12);f.ball('cam2',(e*(w+.05),v*1.15,.25),.62,.6,14)
    N=spline([(w+.6,0,6.9),(w+2.4,0,6.4),(w+3.7,0,7.4),(w+4.2,0,9.4),(w+4.5,0,10.6)],6);tube('cam',[f(*p) for p in N],[1.15-.022*i for i in range(len(N))],16)
    tube('cam',[f(*p) for p in spline([(w+3.8,0,11.0),(w+4.8,0,11.2),(w+6.0,0,10.75),(w+6.9,0,10.4)],5)],[.55,.8,.92,.95,.92,.86,.8,.74,.7,.68,.68,.7,.7,.66,.58,.4],16)
    for e in(-1,1):
        f.ball('white',(w+5.2,e*.75,11.45),.3,1,12);f.ball('black',(w+5.28,e*.92,11.42),.2,1,10);tube('black',[f(w+5.2+.3*math.cos(a),e*.98,11.55+.3*math.sin(a)) for a in[.3+.35*k for k in range(8)]],.05,5);f.ball('cam2',(w+4.0,e*.75,11.7),.32,1.3,10);tube('black',[f(w+6.2+.09*k,e*(.72-.012*k*k),10.35+.02*k*(k-3)) for k in range(8)],.045,5)
    # 毯子和行李
    pals=[('red','canvy','boat2','canv'),('boat2','canv','org','canvy')];V=26
    if getattr(f,'plain',0):pals=[f.plain,f.plain]
    for uu,ww,pl in((0,1.55,pals[0]),(-w*.86,1.0,pals[1]),(w*.86,1.0,pals[1])):
        def g(i,j):a=-2.0+4.0*i/V;r=2.3+.0*a;z=6.95;c=math.cos(a);return (uu-ww+2*ww*j/14,r*math.sin(a) if abs(a)<1.57 else math.copysign(r,a),z+r*c if abs(a)<1.57 else z-(abs(a)-1.57)*r*1.3)
        surf(f,g,V,14,lambda i,j,pl=pl:rug(i,j,V,14,pl))
        for e in(-1,1):
            for k in range(7):p=g(0 if e<0 else V,k*14/6);f.cyl('canvy',p,(p[0],p[1],p[2]-.5),.05,6,.09)
    for e in(-1,1):f.cyl('wood',(-1.7,e*2.75,6.3),(1.7,e*2.75,6.3),.72,16);[f.cyl('red' if not getattr(f,'plain',0) else 'pole',(u,e*2.75,6.3),(u+.18,e*2.75,6.3),.76,16) for u in(-1.2,1.0)]
    if not getattr(f,'plain',0):
        tube('red',[f(w+3.95+.98*math.cos(a)*.95,1.02*math.sin(a),8.9+.25*math.cos(a)) for a in[k*.3491 for k in range(19)]],.16,8);f.ball('brs',(w+4.95,0,8.75),.42,1.2,14)
def flying(E,n,ts):
    # 地毯市集：大地毯飞在巷子上，遮太阳
    PL=[('red','canvy','boat2','canv'),('boat2','canv','org','canvy'),('dkr','canv','lem','teal'),('teal','canvy','red','canv')]
    for k,t in enumerate(ts):
        f,L=at(E,n,t);w=E['W'][n]/2+1.5;l=4.6;N,M_=48,25;h=5.4+.7*(k%2);tw=[.12,-.1,.07,-.13][k%4]
        g=lambda i,j:((-w-.3+2*(w+.3)*j/M_),-l+2*l*i/N,h+.42*math.sin(i*.27+k)+.16*math.sin(j*.35+k*2)+tw*(j/M_-.5)*w*2+(.9*max(0,(i/N-.86)/.14)**2))
        surf(f,g,N,M_,lambda i,j,k=k:rug(i,j,N,M_,PL[k%4]))
        for i in(0,N):
            for j in range(0,M_+1,2):p=g(i,j);f.cyl('canvy',p,(p[0],p[1]+(-.1 if i==0 else .1),p[2]-.55),.035,5,.08)
        for i in(3,N-3):
            for j in(0,M_):p=g(i,j);e=-1 if j==0 else 1;f.cyl('rope',p,(e*(w+.5),p[1],p[2]+.7),.03,5);f.cyl('woodd',(e*(w+.5),p[1],-1),(e*(w+.5),p[1],p[2]+.9),.1,7,.07);f.ball('brs',(e*(w+.5),p[1],p[2]+1),.16,1,8)
        if E['NIGHT']:E['lamp'](f(0,0,3.4),260,'#ffbf7a',.6)
def oasis(E):
    mat('dkin','#5a4636',var=0);mat('tileb','#2f7fa3','brick','#3f93b5',bw=.5,rh=.5,mt=.03,mc='#d9e8ea',rough=.3);mat('wat','#3fb5bf',rough=.05,var=0)
    for q in E['HS']:   # 风塔：每几家一座，把风引进屋里
        if q['main'] and q['role'] in('home','shop') and q['r']<.42 and q['name']!='蓝顶集会堂' and min(q['w'],q['d'])>4.5 and E['ok'](q['x'],q['y'],170):
            f=E['Fr'](q['x'],q['y'],q['a'],q['z']);h=(3.4 if q['role']=='shop' else 2.9)+(q['fl']-1)*2.75;windtower(E,f,-q['w']*.24,-q['d']*.2,h,3.6+2.2*q['r2'],E['wm2'](['#e3c48e','#f0e2c2','#dcbd8c'][int(q['r']*100)%3],'adobe'))
    # 双月井：两弯蓝砖新月抱着一口水
    x,y=132,-112;f=E['Fr'](x,y,math.pi/2-.02,E['H'](x,y));floor(E,x,y,7.2,17,'#');f.cyl('basec',(0,0,-1),(0,0,.35),7.2,48);f.cyl('tileb',(0,0,.35),(0,0,.75),6.6,48,6.4);f.cyl('wat',(0,0,.6),(0,0,.78),5.9,48)
    for e,r,a in((-1,4.4,0),(1,3.5,math.pi)):
        crescent(f,'tileb',(e*1.5-.3,e*1.0,.7+r),r,.9,a+(.3 if e<0 else -.3),.44,m2='brs')
    star(f,'brs',(0,.0,5.0),1.0,.25,8,.5,'canvy');[f.cyl('brs',(0,0,5.9),(0,0,8.6),.03,4)]
    for k in (0,1,3,4,5,7):a=k*math.pi/4;p=(10.4 if k in(0,4) else 9.6,0);p=(p[0]*math.cos(a),p[0]*math.sin(a));p=(1*p[0],1*p[1]) if 1 else (9.6*math.cos(a),9.6*math.sin(a));f.cyl('basec',(*p,-.5),(*p,.5),1.0,18);E['tr_palm'](*f(*p,.3),1.35)
def turtle(E,q):   # 海风食堂：大海龟壳的屋顶
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']+.05);w,d=q['w']/2+2.2,q['d']/2+2.2;mat('ts1','#8fae4c',var=.06);mat('ts2','#c2b85a',var=.06);mat('ts3','#f0e3b4',var=.03);mat('sk','#d9b96a',var=.06)
    f.box('deck',-w,-d,-.5,w,d,.25);N,K=36,12;import colorsys
    cs=[(0,.0)]+[(.52,k*1.0472) for k in range(6)]+[(.95,.26+k*.5236) for k in range(12)];C=[(r*math.cos(a),r*math.sin(a)) for r,a in cs]
    def col(i,j):
        a=6.2832*(i+.5)/144;r=(j+.5)/40;p=(r*math.cos(a),r*math.sin(a));D=sorted((math.hypot(p[0]-c[0],p[1]-c[1]),k) for k,c in enumerate(C));return 'ts3' if D[1][0]-D[0][0]<.075 else ('ts1' if D[0][1]%2 else 'ts2')
    surf(f,lambda i,j:(w*1.12*(j/40)*math.cos(6.2832*i/144),d*1.12*(j/40)*math.sin(6.2832*i/144),3.0+5.2*(1-(j/40)**2.3)**.75),144,40,col)
    tube('sk',[f(w*1.13*math.cos(6.2832*i/48),d*1.13*math.sin(6.2832*i/48),2.95) for i in range(49)],.32,10)
    for i in range(14):a=6.2832*i/14;f.cyl('wood',(w*.98*math.cos(a),d*.98*math.sin(a),-.4),(w*.98*math.cos(a),d*.98*math.sin(a),3.3),.16,8)
    for v in(-d*.45,0,d*.45):f.box('wood',-w*.55,v-.45,.95,w*.55,v+.45,1.05);[f.box('wood',-w*.55,v+e*.8-.18,.6,w*.55,v+e*.8+.18,.68) for e in(-1,1)];[f.cyl(['teal','boat4','boat3','leaf1'][k%4],(-w*.45+k*w*.15,v,1.05),(-w*.45+k*w*.15,v,1.15),.12,10,.18) for k in range(7)]
    # 头做成门廊，脚是四个小棚
    D=d*1.12;mat('tsk','#9fb06a',var=.05);mat('tsd','#6f8a48',var=.06);tube('tsk',[f(*p) for p in spline([(0,D-.6,3.45),(0,D+.8,3.6),(0,D+1.8,3.8)],5)],[1.2-.02*i for i in range(11)],16)
    hf=lambda i,j:(lambda t,p:((1.62-.62*max(0,math.cos(t))**1.4)*math.sin(t)*math.cos(p),D+2.7+2.35*math.cos(t),3.95-.22*max(0,math.cos(t))+(1.2 if math.sin(p)>0 else .95)*math.sin(t)*math.sin(p)))(math.pi*j/22,6.2832*i/36)   # 尖一点、扁一点的海龟头
    def hc(i,j):
        t,p=math.pi*(j+.5)/22,6.2832*(i+.5)/36
        if t<.42:return 'ts3'
        if math.sin(p)<.05:return 'ts3' if math.sin(p)<-.35 else 'tsk'
        return 'tsk' if (j%5==0 or (i+(j//5)*2)%4==0) else 'tsd'
    surf(f,hf,36,22,hc)
    f.cyl('ts3',(0,D+4.75,3.85),(0,D+5.2,3.3),.42,12,.04)
    for e in(-1,1):
        tube('trunk',[f(*p) for p in spline([(0,D+5.02,3.5),(e*.6,D+4.6,3.42),(e*1.16,D+3.7,3.5),(e*1.38,D+2.9,3.85)],5)],.05,6)
        ell(f,'ts3',(e*1.2,D+3.35,4.2),(.34,.55,.5),18,12);ell(f,'black',(e*1.36,D+3.42,4.2),(.24,.38,.38),16,12);f.ball('white',(e*1.55,D+3.6,4.36),.09,1,8);ell(f,'tsd',(e*1.24,D+3.35,4.6),(.38,.56,.16),16,8)
        f.cyl('wood',(e*1.1,D+2.4,-.4),(e*1.1,D+2.4,3.2),.15,8)
    for a in(.72,2.42,3.86,5.56):
        c,s=math.cos(a),math.sin(a);g=lambda i,j:((w*1.02+i*.62)*c-(j-3)/3*1.5*s*math.sin(math.pi*(i+1.2)/9)-.25*i*i*.12*s*(1 if c*s>0 else -1),(d*1.02+i*.62)*s+(j-3)/3*1.5*c*math.sin(math.pi*(i+1.2)/9),3.05-.16*i+.35*math.sin(math.pi*j/6));surf(f,g,7,6,lambda i,j:'tsk' if (i+j)%3==0 else 'tsd');p=g(5,3);f.cyl('wood',(p[0],p[1],-.6),(p[0],p[1],p[2]),.11,7)
def isle(E):
    E['mat']('ts1','#7f9a4a',var=.1)
    # 棕榈叶编的大风车
    f=sp(E,'椰子巷',.05,2.4) or None
    x,y=78,8;f=E['Fr'](x,y,1.9,E['H'](x,y));
    for e in(-1,1):f.cyl('wood',(e*1.7,-.6,-1),(0,-.3,8.6),.2,9)
    f.cyl('woodd',(0,-.9,8.6),(0,1.2,8.6),.28,12)
    for k in range(8):
        a=k*math.pi/4+.2;c,s=math.cos(a),math.sin(a);L=5.6;g=lambda i,j:(L*i/10*c-(j-2)*.55*math.sin(math.pi*min(1,(i+.6)/10.6))**.7*s,1.0+.22*(j-2)+.02*i,8.6+L*i/10*s+(j-2)*.55*math.sin(math.pi*min(1,(i+.6)/10.6))**.7*c);surf(f,g,10,4,lambda i,j,k=k:(['leaf1','canvy','leaf3','org'][k%4] if (i+j)%2 else ['leaf2','lem','leaf1','boat4'][k%4]))
    f.ball('boat3',(0,1.3,8.6),.6,.9,16)
def dragonkiln(E,q):  # 龙窑：真的一条龙，窑口就是嘴
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w']/2,q['d']/2;m=E['wm2']('#a9553f','brick');mat('dgr','#d08a5c',var=.08);mat('dg','#3f7f8f',rough=.35,var=.1);mat('dg2','#d9a93c',rough=.4,var=.1);mat('fire','#ff9a3f',em=2.2 if not E['NIGHT'] else 9);N=16;g0=lambda i,j:(-w-.2+(2*w+.4)*i/8,d*math.cos(math.pi*j/N),3.7*math.sin(math.pi*j/N)-.5*(j in(0,N)))
    surf(f,g0,8,N,lambda i,j:'dg' if (i+j)%2==0 and 3<j<12 else ('dgr' if j in(2,13) else m));ds(f,m,[(-w-.2,d*math.cos(math.pi*j/N),3.7*math.sin(math.pi*j/N)-.02) for j in range(N+1)]);ds(f,m,[(w+.2,d*math.cos(math.pi*j/N),3.7*math.sin(math.pi*j/N)-.02) for j in range(N+1)])
    for i in range(5):u=-w+w*2*i/4.4;ds(f,'dg2',[(u-.7,0,3.6),(u+.7,0,3.6),(u+.1,0,5.0)]);f.box('dg2',u-.6,-.12,3.4,u+.6,.12,3.9)
    if q['id'] in(2137,):  # 头在最前面一节
        u=w;ell(f,m,(u+.7,0,2.75),(2.3,2.2,2.15),26,18);ell(f,m,(u+2.7,0,3.15),(2.0,1.3,.85),26,14);ell(f,'dgr',(u+2.3,0,.55),(2.15,1.2,.5),24,12)   # 头、上颚、下颚
        f.cyl('fire',(u+1.6,0,1.75),(u+2.95,0,1.72),.95,22,.8);ring(f,'dg2',(u+2.95,0,1.72),.9,.12,24,axis='u')
        ell(f,'dg',(u+2.6,0,3.72),(1.7,.5,.4),20,10)
        for e in(-1,1):
            f.ball(m,(u+4.15,e*.55,3.6),.42,.8,14);f.ball('black',(u+4.5,e*.6,3.66),.15,1,8)
            f.ball('dg2',(u+1.95,e*1.4,3.75),.5,1,18);f.ball('black',(u+2.25,e*1.6,3.75),.27,1.25,12);ell(f,'dg',(u+1.85,e*1.35,4.12),(.85,.5,.3),18,10)   # 眼睛和眉
            for k in range(3):v=e*(1.02-.12*k);p=(u+2.6+k*.75,v,2.65);f.cyl('white',p,(p[0],p[1],2.1),.17,8,.02)
            for k in range(2):p=(u+3.1+k*.7,e*.85,.85);f.cyl('white',p,(p[0],p[1],1.4),.15,8,.02)
            tube('dg2',[f(*p) for p in spline([(u+.8,e*.9,4.5),(u+.1,e*1.4,5.6),(u-1.1,e*1.7,6.3),(u-2.2,e*1.5,7.3)],5)],[.34-.018*i for i in range(16)],10);tube('dg2',[f(*p) for p in spline([(u-.4,e*1.55,5.9),(u-.1,e*2.0,6.7),(u-.5,e*2.2,7.4)],5)],[.2-.012*i for i in range(11)],8)
            for k in range(4):   # 鬃毛
                an=.35+k*.5;p=(u-.3,e*2.0*math.sin(an),2.75+2.0*math.cos(an));ds(f,'dg' if k%2 else 'dg2',[(p[0]+.7,p[1]*.95,p[2]),(p[0]-.6,p[1]*1.0,p[2]+.5),(p[0]-1.6,p[1]*1.55,2.75+(p[2]-2.75)*1.45),(p[0]-.5,p[1],p[2]-.6)])
            tube('dg',[f(*p) for p in spline([(u+4.2,e*.85,3.2),(u+4.4,e*1.9,3.5),(u+3.6,e*2.9,2.8),(u+3.9,e*3.6,3.4)],5)],[.13-.006*i for i in range(16)],8)
        if E['NIGHT']:E['lamp'](f(u+6,0,1.6),900,'#ff9a50',.6)
    if q['id']==2133:tube('dg',[f(*p) for p in spline([(-w,0,1.2),(-w-3,1,1.0),(-w-5.5,-.4,1.8),(-w-6.5,-1.4,3.6),(-w-5.2,-1.6,5)],6)],[1.2-.043*i for i in range(25)],14)
def redrock(E):
    f=E['Fr'];H=E['H'];x,y=-90,-108;g=f(x,y,2.4,H(x,y));mat('cream','#ecdcb8',var=.08);mat('gz','#3f7f8f',rough=.3,var=.05);mat('gold','#e0a92f',rough=.25,metal=.7,var=0)
    # 补好的大碗：斜靠着，裂缝是金线，里面是种花的小园子
    pr=rprof([(1.2,0),(2.4,.35),(3.7,1.5),(4.4,3.2),(4.55,4.0)],4);lathe(g,pr,n=56,col=lambda i,j:'cream' if j<12 else 'gz',two=True)
    for k in range(6):
        a=k*1.05+.3;P=[];[P.append((a+.13*math.sin(j*2.1+k),r+.05,h)) for j,(r,h) in enumerate(pr)];tube('gold',[g(r*math.cos(t),r*math.sin(t),h) for t,r,h in P],.09,6)
    ring(g,'gold',(0,0,4.0),4.56,.12,48,axis='z');g.cyl('leaf2',(0,0,3.2),(0,0,3.5),4.3,30)
    for k in range(9):a=k*.7;E['bush'](*g(2.9*math.cos(a),2.9*math.sin(a),3.4),1.0,'leaf1',['geo','lem','hyd'][k%3])
    E['tr_round'](*g(0,0,3.3),1.15)
    if E['NIGHT']:[E['lamp'](g(6.5*math.cos(a),6.5*math.sin(a),1.2),160,'#ffc88a',.3) for a in(-.4,1.2,2.8)];E['lamp'](g(0,0,6.6),120,'#ffd9a0',.3)
def isle2(E):
    # 晚风坪：棕榈叶编的大风车，四周吊床
    if E['ok'](-80,158,170):
        x,y=-84,160;f=E['Fr'](x,y,0,E['H'](x,y));mat('lf1','#8fbf4f',var=.06);mat('lf2','#e8c95a',var=.05);mat('lf3','#e58a4a',var=.05);mat('lf4','#5f9f58',var=.06);mat('shw','#f3e7cc',var=.04)
        for a in range(4):b=a*math.pi/2+.785;tube('wood',[f(*p) for p in spline([(3.3*math.cos(b),3.3*math.sin(b),-.5),(2.1*math.cos(b),2.1*math.sin(b),5),(1.0*math.cos(b),1.0*math.sin(b),10.5)],4)],.28,10)
        for z,r in((3.5,2.55),(6.8,1.75)):ring(f,'rope',(0,0,z),r,.13,24,axis='z')
        lathe(f,[(1.9,10.2),(1.6,11.4),(.9,12.6),(0,13.4)],n=20,col='thatch');f.cyl('woodd',(0,.2,11.2),(0,2.5,11.2),.3,12)
        for k in range(8):
            a=k*math.pi/4+.2;c,s=math.cos(a),math.sin(a);L=7.2;wf=lambda i:.95*math.sin(math.pi*min(1,(i+.5)/12.5))**.65
            g=lambda i,j:((.5+L*i/12)*c-(j-3)/1.5*wf(i)*s*.72,2.4+.16*(j-3)*.9+.025*i,11.2+(.5+L*i/12)*s+(j-3)/1.5*wf(i)*c*.72);surf(f,g,12,6,lambda i,j,k=k:[('lf1','lf4'),('lf2','lf3')][k%2][(i+j)%2]);tube('wood',[f(*g(0,3)),f(*g(12,3))],[.13,.05],8)
        f.ball('boat3',(0,2.75,11.2),.75,.9,18)
        for k in range(3):  # 地上三圈贝壳砂
            floor_ring(E,x,y,7.5+k*4,.55,'shw' if k%2==0 else 'org')
        for k in range(6):
            b=k*1.047+.5;p=f(9.6*math.cos(b),9.6*math.sin(b),0);h=E['Fr'](p[0],p[1],b+math.pi/2,E['H'](p[0],p[1]));m=['boat3','teal','boat4'][k%3]
            for u in(-2,2):h.cyl('wood',(u,0,-.3),(u*1.12,0,2.0),.12,8)
            g=lambda i,j:(-2.05+4.1*i/14,(j-3)/3*.75*math.sin(math.pi*i/14),1.75-1.05*math.sin(math.pi*i/14)+.12*abs(j-3)/3);surf(h,g,14,6,lambda i,j,m=m:m if (i//2)%2 else 'canv')
    # 藤编巷：一条藤编的长廊
    if near(E,'藤编巷',.33,130):
        L=E['SL']['藤编巷'];t0=.20*L.length;ln=44;w=E['W']['藤编巷']/2+1.0;from streets import nm
        def g(s,b):
            x,y,tx,ty=nm(L,t0+s);z=E['H'](x,y);u=w*math.cos(b);return (x-ty*u,y+tx*u,z+2.6+3.4*math.sin(b))
        mat('rt','#d9ae6a',var=.1);mat('rt2','#b9824a',var=.1);n=int(ln/4.4)
        for i in range(n+1):
            s=i*4.4;tube('rt2',[(*g(s,0)[:2],g(s,0)[2]-3.4)]+[g(s,math.pi*k/14) for k in range(15)]+[(*g(s,math.pi)[:2],g(s,math.pi)[2]-3.4)],.15,9)
        K=13
        for d in(-1,1):
            for k in range(-K,int(ln/4.4*1.6)+K):
                P=[]
                for q in range(25):
                    b=math.pi*q/24;s=k*2.2+d*(q/24)*11
                    if 0<=s<=n*4.4:P.append(g(s,b))
                    elif P:break
                if len(P)>2:tube('rt',P,.055,5,cap=False)
        for k in(0,4,8,12,16,20,24):tube('rt2',[g(s,math.pi*k/24) for s in np.arange(0,n*4.4+.1,1.1)],.075,6)
        for i in range(n):
            s=i*4.4+2.2;p=g(s,math.pi/2);k=i%3;cyl('rope',p,(p[0],p[1],p[2]-.9),.02,5);zz=p[2]-1.5
            if k==0:ball('wv',(p[0],p[1],zz),.62,.85,16);[cyl('rt2',(p[0],p[1],zz-.3+j*.3),(p[0],p[1],zz-.26+j*.3),[.5,.63,.5][j],18) for j in range(3)]
            elif k==1:cyl('wv2',(p[0],p[1],zz-.5),(p[0],p[1],zz+.5),.7,18,.22)
            else:cyl('wv',(p[0],p[1],zz-.5),(p[0],p[1],zz),.25,18,.62);cyl('wv',(p[0],p[1],zz),(p[0],p[1],zz+.5),.62,18,.22)
            if E['NIGHT']:E['lamp']((p[0],p[1],zz-.9),240,'#ffcf8a',.5)
def floor_ring(E,x,y,r,w,m,N=72):
    H=E['H'];q=lambda a,rr:(x+rr*math.cos(a),y+rr*math.sin(a),H(x+rr*math.cos(a),y+rr*math.sin(a))+.05)
    for i in range(N):a,b=6.2832*i/N,6.2832*(i+1)/N;face(m,[q(a,r-w/2),q(a,r+w/2),q(b,r+w/2),q(b,r-w/2)])
def outrigger(E,x,y,a,s=1.5):
    # 水上屋码头：一条很大的边架独木舟，两面蟹爪帆
    f=E['Fr'](x,y,a,.0);mat('hu','#c8604a',var=.06);mat('sl1','#efdcae',var=.05,em=.12);mat('sl2','#d9743f',var=.05,em=.1)
    P=spline([(-8,0,2.2),(-6,0,1.0),(-3,0,.55),(0,0,.5),(3,0,.55),(6,0,1.0),(8,0,2.4)],5);tube('hu',[f(p[0]*s,0,p[2]*s*.8) for p in P],[(.12+.62*math.sin(math.pi*(i+.6)/(len(P)+.2))**.5)*s*.75 for i in range(len(P))],14);tube('canv',[f(p[0]*s,0,p[2]*s*.8+.42*s) for p in P[3:-3]],.2*s,8)
    O=spline([(-5,3.6,.75),(-3,3.6,.25),(0,3.6,.2),(3,3.6,.25),(5,3.6,.8)],4);tube('teal',[f(p[0]*s,p[1]*s,p[2]*s) for p in O],.27*s,10)
    for u in(-2.2,2.2):tube('wood',[f(*(c*s for c in p)) for p in spline([(u,-.6,1.2),(u,1.6,1.5),(u,3.6,.4)],5)],.1*s,8)
    f.box('deck',-2.4*s,-.8*s,1.0*s,2.4*s,2.0*s,1.12*s)
    for u0,h,m in((-1.6,9.2,'sl2'),(2.6,8.2,'sl1')):
        f.cyl('wood',(u0*s,0,.6*s),(u0*s,0,h*.62*s),.11*s,9)
        A=spline([(u0-1.2,0,1.6),(u0-1.5,0,4.6),(u0-3.0,0,h)],8);B_=spline([(u0-1.2,0,1.6),(u0+1.6,0,3.6),(u0+3.4,0,h*.86)],8);N=len(A)-1
        g=lambda i,j:((A[i][0]*(1-j/10)+B_[i][0]*j/10)*s,-(.9*math.sin(math.pi*j/10)*i/N)*s,(A[i][2]*(1-j/10)+B_[i][2]*j/10-1.7*math.sin(math.pi*j/10)*(i/N)**2)*s);surf(f,g,N,10,lambda i,j:m if (i//3)%2 else 'canvy')
        for Q in(A,B_):tube('wood',[f(p[0]*s,0,p[2]*s) for p in Q],.09*s,8)
def plate(f,u,v,z,r,k,face_=1):
    # 画盘：六种简单图案
    A,B_,C_=[('gz','cream','lem'),('cream','terra','gz'),('terra2','cream','gz2'),('lem','gz','cream'),('cream','gz2','terra'),('gz2','lem','cream')][k%6];s=face_;d=lambda m,rr,o,uu=0,zz=0:f.cyl(m,(u+uu,v+s*o,z+zz),(u+uu,v+s*(o+.05),z+zz),rr,20)
    f.cyl(A,(u,v-.05,z),(u,v+.05,z),r,24)
    for s in(-1,1):
        d(B_,r*.78,.05)
        if k%3==0:[d(A,r*.17,.1,r*.45*math.cos(q*1.047),r*.45*math.sin(q*1.047)) for q in range(6)];d(C_,r*.24,.1)
        elif k%3==1:d(A,r*.56,.1);d(C_,r*.32,.15)
        else:ds(f,C_,[(u-r*.55,v+s*.12,z),(u+r*.2,v+s*.12,z+r*.32),(u+r*.55,v+s*.12,z),(u+r*.2,v+s*.12,z-r*.32)]);ds(f,C_,[(u-r*.4,v+s*.12,z),(u-r*.68,v+s*.12,z+r*.24),(u-r*.68,v+s*.12,z-r*.24)]);d(A,r*.07,.13,r*.3,r*.06)
def potgate(E,n,t):
    f,L=at(E,n,t);w=E['W'][n]/2+1.9;J=['terra','cream','gz','terra2','cream','dk'];rr=random.Random(3)
    for e in(-1,1):
        z=-.6;S=[1.55,1.4,1.5,1.2,1.25,.95]
        for k,s in enumerate(S):
            m=J[(k+(e>0)*2)%6];h=s*1.3;pr=rprof([(s*.5,0),(s*.98,h*.35),(s*.92,h*.62),(s*.42,h*.9),(s*.56,h)],4);lathe(f,pr,(e*w+rr.uniform(-.12,.12),rr.uniform(-.12,.12),z),28,m)
            if k%2==0:f.cyl(J[(k+3)%6],(e*w,0,z+h*.42),(e*w,0,z+h*.5),s*1.0,28)
            z+=h*.93
        E['bush'](*f(e*w,0,z+.2),.8,'leaf1','geo');top=z
    for row,(zz,sg) in enumerate(((top-.6,1.1),(top-2.2,.9))):
        N=11 if row==0 else 10;P=[(-w+2*w*i/60,0,zz-sg*4*(i/60)*(1-i/60)) for i in range(61)];tube('rope',[f(*p) for p in P],.05,6)
        for i in range(1,N):
            q=P[int(60*i/N)];r=[.62,.48,.56][(i+row)%3];f.cyl('rope',q,(q[0],0,q[2]-.25),.02,4);plate(f,q[0],0,q[2]-.22-r,r,i+row*2)
# ---------- 旧城区 ----------
def ocm():
    mat('lime','#cfc6b4','stone','#bfb5a2',bw=1.1,rh=.45,mt=.02,mc='#a59c8a');mat('lime2','#e0d8c6',var=.05);mat('verd','#5f9c86',rough=.55,var=.12);mat('gb','#c9983f',rough=.35,metal=.6,var=0);mat('gb2','#8f6a3a',rough=.4,metal=.5,var=0);mat('face','#f4ecd8',var=.02,em=.05);mat('ink','#2f3a44',var=0)
def clocktower(E,q):
    if not q['main']:return
    ocm();N=E['NIGHT'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']);f.box('lime',-7.5,-7.5,-3,7.5,7.5,5.5);f.box('lime2',-7.8,-7.8,5.5,7.8,7.8,6.1)
    for e in range(4):
        g=E['Fr'](q['x'],q['y'],q['a']+e*math.pi/2,q['z']);P=[(2.0*math.cos(math.pi*k/12),7.55,2.6+2.0*math.sin(math.pi*k/12)) for k in range(13)];ds(g,'inn' if N else 'ink',[(2,7.55,0)]+P+[(-2,7.55,0)]);[g.cyl('lime2',a,b,.28,8) for a,b in zip(P,P[1:])]
    c=5.2;f.box('lime',-c,-c,6.1,c,c,12.5);f.box('lime2',-c-.35,-c-.35,12.5,c+.35,c+.35,13.1)
    for a in(-1,1):   # 中段打开，看得到齿轮
        for b in(-1,1):f.box('lime',a*4.6-.75,b*4.6-.75,13.1,a*4.6+.75,b*4.6+.75,23)
    f.box('lime2',-c-.4,-c-.4,23,c+.4,c+.4,23.7);f.cyl('gb2',(0,0,13),(0,0,23),.3,12)
    for e in range(4):
        g=E['Fr'](q['x'],q['y'],q['a']+e*math.pi/2,q['z'])
        gear(g,'gb',(-1.15,4.3,17.6),2.75,.5,18,'gb2');gear(g,'gb2',(2.35,3.9,20.6),1.55,.45,11,'gb');gear(g,'verd',(2.3,4.5,15.2),1.35,.4,10,'gb');gear(g,'gb2',(-2.9,3.7,21.2),1.2,.4,9,'gb')
        if N:E['lamp'](g(0,2,18),500,'#ffc070',1)
    f.box('lime',-c,-c,23.7,c,c,31.5);f.box('lime2',-c-.4,-c-.4,31.5,c+.4,c+.4,32.2)
    for e in range(4):
        g=E['Fr'](q['x'],q['y'],q['a']+e*math.pi/2,q['z']);v=c+.05;g.cyl('gb',(0,v,27.6),(0,v+.35,27.6),3.7,44);g.cyl('face' if not N else 'lit',(0,v+.3,27.6),(0,v+.42,27.6),3.3,44)
        for k in range(12):a=k*math.pi/6;r=.3 if k%3==0 else .16;g.cyl('ink',(2.75*math.cos(a),v+.4,27.6+2.75*math.sin(a)),(2.75*math.cos(a),v+.5,27.6+2.75*math.sin(a)),r,12)
        g.cyl('ink',(0,v+.55,27.6),(1.25,v+.55,28.9),.13,8);g.cyl('ink',(0,v+.6,27.6),(-.8,v+.6,29.9),.09,8);g.ball('gb',(0,v+.6,27.6),.3,1,12)
        P=[(1.3*math.cos(math.pi*k/12),4.25,34.6+1.3*math.sin(math.pi*k/12)) for k in range(13)];ds(g,'ink' if not N else 'inn',[(1.3,4.25,32.6)]+P+[(-1.3,4.25,32.6)])
        gable=[(-4.4,4.2,36.4),(4.4,4.2,36.4),(0,4.2,40)];ds(g,'verd',gable)
    f.box('lime',-4.2,-4.2,32.2,4.2,4.2,36.4);lathe(f,[(5.6,36.4),(4.5,37.6),(3.2,40.2),(2.2,44),(1.0,48.5),(.12,52)],n=8,col='verd');f.cyl('gb',(0,0,51.5),(0,0,54.5),.1,8);f.ball('gb',(0,0,53),.5,1,14);crescent(f,'gb',(0,0,55.6),1.0,.16,.9,.45)
    for a in(-1,1):
        for b in(-1,1):lathe(f,[(.95,32.2),(.95,34.6),(1.15,34.7),(.1,37.4)],(a*4.9,b*4.9,0),10,'verd')
def bookgate(E,n,t):
    ocm();f,L=at(E,n,t);w=E['W'][n]/2+1.75;C_=['#a8483a','#3f6f86','#d2a54a','#5f8a6a','#6a4a6a','#c8774a'];[mat('bk%d'%i,c,var=.06) for i,c in enumerate(C_)];mat('pg','#f3ead2','brick','#e6dabd',bw=9,rh=.07,mt=.008,mc='#cbbd9c');rr=random.Random(5)
    for e in(-1,1):
        z=-.3
        for k in range(8):
            h=rr.uniform(.6,.9);g=E['Fr'](*f(e*w,rr.uniform(-.12,.12),0)[:2],f.a+rr.uniform(-.1,.1),f.z);a,b=.92,2.1-rr.uniform(0,.3);m='bk%d'%((k*2+(e>0)*3+k//3)%6);g.box('pg',-a+.1,-b+.12,z+.09,a-.1,b-.12,z+h-.09);g.box(m,-a,-b,z,a,b,z+.09);g.box(m,-a,-b,z+h-.09,a,b,z+h);g.box(m,(-a if e>0 else a-.12),-b,z,(-a+.12 if e>0 else a),b,z+h)
            [g.box('gb',(-a-.02 if e>0 else a-.14),v-.06,z,(-a+.14 if e>0 else a+.02),v+.06,z+h) for v in(-b*.6,b*.6)];z+=h
        top=z
    # 翻开的大书做屋顶
    W_=w+1.15
    for e in(-1,1):
        cur=lambda s:top+.35+1.35*math.sin(math.pi*min(1,s*.98))**.8*(1-s*.35)+.55*s
        surf(f,lambda i,j:(e*W_*i/16,-2.6+5.2*j,cur(i/16)),16,1,lambda i,j:'pg');surf(f,lambda i,j:(e*W_*1.04*i/16,-2.8+5.6*j,top+.05+.62*(i/16)+.08*math.sin(i)),16,1,lambda i,j:'bk0')
        for v in(-2.6,2.6):ds(f,'pg',[(e*W_*i/16,v,cur(i/16)) for i in range(17)]+[(e*W_*i/16,v,top+.1+.62*i/16) for i in range(16,-1,-1)])
        ds(f,'pg',[(e*W_,-2.6,cur(1)),(e*W_,2.6,cur(1)),(e*W_,2.6,top+.7),(e*W_,-2.6,top+.7)])
    tube('red',[f(*p) for p in spline([(.5,2.6,top+.5),(.55,3.0,top+.2),(.5,3.1,top-1.2),(.8,3.15,top-2.4)],5)],.14,8);f.ball('gb',(.8,3.15,top-2.6),.28,1.2,10);return top
def barrel(E,n,t):
    ocm();f,L=at(E,n,t);mat('st1','#a8703f',var=.08);mat('st2','#8f5c33',var=.08);mat('hoop','#3a3f42',rough=.4,var=.05);N=40;l=4.6;cz=2.55
    R=lambda v:3.35+.62*math.cos(v/l*1.25);surf(f,lambda i,j:(R(-l+2*l*j/14)*math.cos(6.2832*i/N),-l+2*l*j/14,cz+R(-l+2*l*j/14)*math.sin(6.2832*i/N)),N,14,lambda i,j:'st1' if i%2 else 'st2',sm=False)
    for s in(-1,1):
        for i in range(N):a,b=6.2832*i/N,6.2832*(i+1)/N;r=R(l);ds(f,'st1' if i%2 else 'st2',[(r*math.cos(a),s*l,cz+r*math.sin(a)),(r*math.cos(b),s*l,cz+r*math.sin(b)),((r-.34)*math.cos(b),s*l,cz+(r-.34)*math.sin(b)),((r-.34)*math.cos(a),s*l,cz+(r-.34)*math.sin(a))])
        surf(f,lambda i,j:((R(l)-.34)*math.cos(6.2832*i/N),s*(l-j*4.6),cz+((R(l)-.34)*math.sin(6.2832*i/N))),N,1,lambda i,j:'st2' if i%2 else 'st1')
    for v in(-4.2,-2.6,2.6,4.2):
        surf(f,lambda i,j:((R(v)+.07)*math.cos(6.2832*i/N),v-.22+.44*j,cz+(R(v)+.07)*math.sin(6.2832*i/N)),N,1,lambda i,j:'hoop')
    f.cyl('gb',(0,-l+1.2,cz+3.8),(0,-l+1.2,cz+4.7),.4,14);f.cyl('st2',(0,0,cz+3.9),(0,0,cz+4.5),.55,14)
    for v in(-2.6,0,2.6):f.cyl('hoop',(0,v,cz+3.5),(0,v,cz+2.4),.03,5);f.ball('lit',(0,v,cz+2.2),.28,1.1,12);E['NIGHT'] and E['lamp'](f(0,v,cz+1.6),130,'#ffc070',.3)
    for e in(-1,1):   # 两边种葡萄
        E['bush'](*f(e*3.5,-l-.5,.1),1.0,'leaf1','hyd');E['bush'](*f(e*3.5,l+.5,.1),1.0,'leaf1','hyd')
def bottle(E,n,t):
    f=sp(E,n,t,3.0,rng=(.35,.95))
    if not f:return None
    ocm();mat('glas','#a9d6d2',rough=.05,var=0,alpha=.22);mat('sea2','#2f86a8',rough=.15,var=0);mat('cork','#c79a63',var=.15)
    z0=3.4;pr=rprof([(.0,-5.6),(1.9,-5.55),(2.35,-5.0),(2.4,-2),(2.4,1.6),(2.1,2.9),(1.1,4.0),(.85,5.2),(.85,6.2)],5);rot=lambda i,j:(pr[j][1],pr[j][0]*math.cos(6.2832*i/30),z0+pr[j][0]*math.sin(6.2832*i/30))
    surf(f,rot,30,len(pr)-1,lambda i,j:'glas');ring(f,'glas',(6.1,0,z0),.95,.16,24,axis='u');f.cyl('cork',(5.9,0,z0),(7.3,0,z0),.78,20)
    surf(f,lambda i,j:(-5.1+7.2*i/24,-1.75+3.5*j/8,z0-1.2+.14*math.sin(i*.9+j*.5)),24,8,lambda i,j:'sea2')
    b=f(-1.4,0,0);E['boat'](b[0],b[1],f.z+z0-1.25,f.a+math.pi,.98 if 0 else .86,'boat3','white',mast=0);g=lambda u,v,z:(u-1.4,v,z+z0-1.25)
    for u,h in((-1.2,3.0),(.2,3.4),(1.4,2.7)):
        f.cyl('woodd',g(u,0,.3),g(u,0,h),.05,6)
        for k in range(2):
            z1=.95+k*1.0;w=(.95-.2*k)*(h/3.2);Q=[g(u+.25*math.sin(math.pi*s/6),-w+2*w*s/6,z1) for s in range(7)]+[g(u+.1*math.sin(math.pi*s/6),(-w+2*w*s/6)*.85,z1+.85) for s in range(6,-1,-1)];ds(f,'canv',Q)
        ds(f,'red',[g(u,0,h),g(u,0,h-.25),g(u+.5,0,h-.12)])
    for u in(-3.6,2.0):
        f.box('woodd',u-.3,-2.6,-.6,u+.3,2.6,.7);[f.quad('wood',[(u-.3,e*2.5,.7),(u+.3,e*2.5,.7),(u+.3,e*1.6,1.9),(u-.3,e*1.6,1.9)][::e]) for e in(-1,1)];[tube('wood',[f(u,2.55*math.cos(a),z0+2.55*math.sin(a)) for a in[math.pi*(1.12+.76*k/12) for k in range(13)]],.2,8)]
    f.box('lime',-6,-3,-1.5,7.4,3,.12)
    if E['NIGHT']:E['lamp'](f(-1.4,0,z0+1.4),200,'#ffd9a0',.4)
    return f
def sundial(E,x,y):
    ocm();H=E['H'];z=max(H(x+7*math.cos(a),y+7*math.sin(a)) for a in range(6));f=E['Fr'](x,y,0,z);mat('lav','#8f78c0',var=.12);mat('lav2','#a78fd0',var=.1);mat('sd1','#e6dcc4',var=.04);mat('sd2','#c98f62',var=.06)
    f.cyl('lime',(0,0,-3),(0,0,.35),6.6,48)
    for k in range(24):
        a,b=math.pi*k/12,math.pi*(k+1)/12;f.quad('sd1' if k%2 else 'sd2',[(6.1*math.cos(q),6.1*math.sin(q),.38) for q in(a,b)]+[(3.2*math.cos(q),3.2*math.sin(q),.38) for q in(b,a)])
    f.cyl('sd1',(0,0,.35),(0,0,.4),3.0,36);star(f,'gb',(0,0,.0),.01) if 0 else None
    for k in range(12):a=math.pi*k/6;f.ball('gb' if k%3==0 else 'ink',(5.6*math.cos(a),5.6*math.sin(a),.42),.32 if k%3==0 else .2,.5,12)
    for s in(-.16,.16):f.quad('verd',[(s,-3.6,.4),(s,3.2,.4),(s,-3.6,6.6)][::(1 if s>0 else -1)])
    f.quad('gb',[(-.16,-3.6,6.6),(.16,-3.6,6.6),(.16,3.2,.4),(-.16,3.2,.4)]);f.quad('verd',[(-.16,-3.6,.4),(.16,-3.6,.4),(.16,-3.6,6.6),(-.16,-3.6,6.6)][::-1]);f.ball('gb',(0,-3.6,6.9),.42,1,16)
    for r in(8.4,10.0,11.6,13.2):
        for k in range(int(r*6.2832/.42)):
            a=k*.42/r
            if abs(math.sin(2*a))<.17:continue
            for w_ in(-.28,.0,.28):
                q=r+w_+.1*math.sin(k*2.3+w_*9);p=(x+q*math.cos(a),y+q*math.sin(a));h=H(*p);t_=.62+.16*((k*7+int(w_*10))%3);E['cyl']('leaf3',(p[0],p[1],h),(p[0],p[1],h+t_*.55),.17,5,.1,False);E['cyl'](['lav','lav2','lav'][(k+int(r))%3],(p[0],p[1],h+t_*.5),(p[0]+.05,p[1],h+t_*1.25),.13,6,.03)
# ---------- 森林小镇 ----------
def wdm():
    mat('bark','#7a5a40','brick','#6a4d36',bw=.35,rh=2.6,mt=.05,mc='#513a28');mat('ring1','#e0b97e',var=.05);mat('ring2','#c9975a',var=.05);mat('moss','#7f9f4a',var=.12);mat('hon','#ffc02e',rough=.15,var=0,em=.12);mat('skep','#dcb164','brick','#cc9c4e',bw=9,rh=.34,mt=.05,mc='#a87c38');mat('oak','#d3a066',var=.08);mat('oak2','#a87643',var=.08);mat('steel','#c4ccd0',rough=.3,metal=.5,var=0);mat('fol','#7fae4e',var=.1);mat('fol2','#93bd5c',var=.1);mat('fol3','#5f9445',var=.1)
def endgrain(f,u,v,z,r,s=1,n=9):
    f.cyl('bark',(u,v-.02*s,z),(u,v,z),r,40)
    for i in range(n):q=r*(.93-.93*i/n);f.cyl('ring1' if i%2==0 else 'ring2',(u,v,z),(u,v+s*(.02+.012*i),z),q,36)
def bigtree(E,x,y):
    # 年轮广场：住着人的大树
    wdm();N=E['NIGHT'];f=E['Fr'](x,y,0,E['H'](x,y));K=40
    def rad(a,h):return (3.7+2.6*math.exp(-h/1.7)*(.75+.45*math.cos(a*7+.6))+.18*math.cos(a*11))*(1-.028*h)
    surf(f,lambda i,j:(rad(6.2832*i/K,j*.9)*math.cos(6.2832*i/K),rad(6.2832*i/K,j*.9)*math.sin(6.2832*i/K),j*.9-.5),K,17,lambda i,j:'bark')
    B=[(0,7.5,2.6,17.5),(1.15,8.4,-.3,15.5),(2.2,7.2,1.2,17),(3.2,8.8,0,16),(4.2,7.4,1.8,18),(5.3,8.0,-.2,15.6)];rr=random.Random(8)
    for a,l,dz,zz in B:
        tube('bark',[f(*p) for p in spline([(1.2*math.cos(a),1.2*math.sin(a),11),(3.2*math.cos(a),3.2*math.sin(a),14.2),(l*math.cos(a),l*math.sin(a),zz)],5)],[1.5-.1*i for i in range(11)],12)
        for k in range(5):b=a+rr.uniform(-.45,.45);q=l+rr.uniform(-2.5,2.3);ball(['fol','fol2','fol3'][k%3],f(q*math.cos(b),q*math.sin(b),zz+rr.uniform(-.3,3.2)),rr.uniform(2.3,3.5),.8,16)
    for k in range(9):b=k*.7;q=rr.uniform(0,4.5);ball(['fol','fol2','fol3'][k%3],f(q*math.cos(b),q*math.sin(b),19.5+rr.uniform(-.5,2.6)),rr.uniform(2.8,3.9),.8,16)
    # 门、窗、旋转楼梯、阳台
    for a,z,s in((math.pi*.5,0,1.35),(math.pi*1.5,0,1.2)):
        g=E['Fr'](x,y,a-math.pi/2,f.z);v=rad(a,1.2)+.1;P=[(s*math.cos(math.pi*k/12),v,1.7+s*math.sin(math.pi*k/12)) for k in range(13)];g.box('oak2',-s,v-1.5,0,s,v,1.7);ds(g,'boat3',[(s,v+.02,0)]+[(p[0],v+.02,p[2]) for p in P]+[(-s,v+.02,0)]);[g.cyl('oak',(p[0],v,p[2]),(q[0],v,q[2]),.16,7) for p,q in zip([(s,0,0)]+P+[(-s,0,0)],P+[(-s,0,0)])];g.ball('brs',(s*.6,v+.1,1.2),.1,1,8)
    for k,(a,z) in enumerate(((.9,4.4),(2.0,5.6),(3.5,4.2),(5.0,5.2),(.2,8.0),(1.6,9.2),(2.9,8.4),(4.3,9.0),(5.6,8.0))):
        g=E['Fr'](x,y,a-math.pi/2,f.z);v=rad(a,z)+.02;g.cyl('oak',(0,v-.6,z),(0,v+.14,z),.78,20);g.cyl('glass',(0,v,z),(0,v+.18,z),.6,20);g.box('oak',-.05,v+.1,z-.6,.05,v+.24,z+.6);g.box('oak',-.6,v+.1,z-.05,.6,v+.24,z+.05)
    for i in range(46):
        a=1.9+i*.135;z=.15+i*.235;r0=rad(a,z);g=E['Fr'](x,y,a-math.pi/2,f.z);g.box('oak',-.42,r0-.3,z,.42,r0+1.25,z+.13)
        if i%3==0:g.cyl('oak2',(0,r0+1.2,z),(0,r0+1.2,z+1.0),.05,6)
    tube('oak2',[f((rad(1.9+i*.135,.15+i*.235)+1.2)*math.cos(1.9+i*.135),(rad(1.9+i*.135,.15+i*.235)+1.2)*math.sin(1.9+i*.135),1.15+i*.235) for i in range(46)],.06,6)
    f.cyl('oak',(0,0,10.9),(0,0,11.15),5.1,36)
    for k in range(20):a=k*math.pi/10;f.cyl('oak2',(4.95*math.cos(a),4.95*math.sin(a),11.1),(4.95*math.cos(a),4.95*math.sin(a),12),.06,6)
    ring(f,'oak2',(0,0,12.0),4.95,.07,40,axis='z')
    for k in range(12):
        a=k*.5236+.2;r=5.6+1.6*(k%3);z=13.2-(k%4)*.6;f.cyl('rope',(r*math.cos(a),r*math.sin(a),17),(r*math.cos(a),r*math.sin(a),z),.02,4);f.ball('lit',(r*math.cos(a),r*math.sin(a),z-.25),.3,1.15,12)
    if N:[E['lamp'](f(7.5*math.cos(a),7.5*math.sin(a),7),420,'#ffc880',.6) for a in(.6,2.7,4.8)]
    for k in range(8):floor_ring(E,x,y,8.2+k*1.35,.5+.16*(k%2),'ring2' if k%2 else 'ring1')
def sawmill(E,q):
    # 水力锯木厂：木墙、草顶，山墙是大锯片，溪边大水车
    wdm();E['hs'](dict(q,name=None,id=None,role='ware',roof='#7a5b42'))
    if not q['main']:return
    f=E['Fr'](q['x'],q['y'],q['a'],q['z']);w,d=q['w']/2,q['d']/2
    print('锯木厂',q['x'],q['y'],q['a'],q['w'],q['d'],q['ru'],q['fl'])
def sawgate(E,x,y,a):
    # 大锯片切进一根大原木，做成厂门
    wdm();f=E['Fr'](x,y,a,E['H'](x,y))
    for e in(-1,1):
        f.cyl('bark',(e*6.2,0,-1),(e*6.2,0,7.2),1.05,20);f.cyl('ring1',(e*6.2,0,7.2),(e*6.2,0,7.26),.98,20)
    f.cyl('bark',(-8.6,0,8.4),(8.6,0,8.4),1.75,28)
    for e in(-1,1):
        for i in range(8):q=1.6*(1-i/8);f.cyl('ring1' if i%2==0 else 'ring2',(e*8.6,0,8.4),(e*(8.62+.012*i),0,8.4),q,30)
    gear(f,'steel',(0,0,10.6),4.1,.2,22,'boat3',6);f.cyl('steel',(0,-.08,10.6),(0,.08,10.6),3.3,44);f.cyl('boat3',(0,-.3,10.6),(0,.3,10.6),.9,24);f.cyl('brs',(0,-.36,10.6),(0,.36,10.6),.35,16)
    rr=random.Random(2)
    for k in range(34):b=rr.uniform(0,6.28);r=rr.uniform(0,1.9);f.ball('ring1',(r*math.cos(b),r*.6*math.sin(b)+1.0,.05),rr.uniform(.12,.3),.5,6)
def planearch(E,n,t):
    # 木匠街：大刨子横在街上，刨花卷下来
    wdm();f,L=at(E,n,t);w=E['W'][n]/2+1.6
    for e in(-1,1):f.box('oak2',e*w-.55,-.9,-1,e*w+.55,.9,5.2);f.box('oak',e*w-.75,-1.1,4.7,e*w+.75,1.1,5.2)
    f.box('oak',-w-1.9,-1.05,5.2,w+1.9,1.05,7.4);f.box('oak2',-w-1.95,-1.1,5.2,w+1.95,1.1,5.5)
    tube('oak2',[f(*p) for p in spline([(-w-.7,0,7.3),(-w-1.1,0,8.7),(-w-.2,0,9.7),(-w+.9,0,9.3),(-w+.7,0,8.2),(-w+.2,0,7.3)],5)],.36,12)
    f.quad('steel',[(-.2,-.8,7.0),(.0,-.8,7.0),(1.9,-.8,10.2),(1.7,-.8,10.2)][::-1]);f.box('oak2',.4,-.85,7.4,1.5,.85,8.3)
    for a0,b0 in(((-.2,-.8),(.0,.8)),):
        ds(f,'steel',[(-.2,-.8,7),(-.2,.8,7),(1.75,.8,10.3),(1.75,-.8,10.3)]);ds(f,'steel',[(.05,-.8,7),(.05,.8,7),(1.95,.8,10.2),(1.95,-.8,10.2)]);ds(f,'steel',[(-.2,.8,7),(.05,.8,7),(1.95,.8,10.2),(1.75,.8,10.3)]);ds(f,'steel',[(-.2,-.8,7),(.05,-.8,7),(1.95,-.8,10.2),(1.75,-.8,10.3)])
    f.ball('brs',(1.1,.95,8.6),.3,1,12);f.ball('brs',(1.1,-.95,8.6),.3,1,12)
    # 刨花：一条一条卷起来
    for k,(u0,v0,s,dr) in enumerate(((-.4,0,1.15,-1),(-w+1.4,.7,.75,1),(w-1.3,-.6,.8,-1),(.9,.9,.6,1))):
        g=lambda i,j:(lambda th,r:(u0+dr*(r*math.cos(th)-1.35*s)+.0*i,v0+(j-.5)*(1.5*s),(7.7 if k==0 else 5.2)-(.0 if k==0 else 0)-(0 if k==0 else i*.045*s)+r*math.sin(th)))(i*.33,(1.35-.02*i)*s*(1.25 if k==0 else .75));surf(f,g,46,1,lambda i,j:'ring1' if (i//4)%2 else 'canv')
def hive(E,x,y):
    # 蜂房园：可以爬进去的大草蜂巢，地上六角花圃
    wdm();H=E['H'];f=E['Fr'](x,y,math.pi*.0,H(x,y));R=[3.5,3.95,4.1,3.95,3.55,2.95,2.2,1.3,.5]
    for i,r in enumerate(R):ring(f,'skep',(0,0,.45+i*.82),r-.45,.56,36,axis='z')
    lathe(f,[(3.4,0),(3.7,1.8),(3.6,3.4),(3.0,4.8),(1.9,6.2),(.2,7.3)],n=30,col='skep')
    for a in(math.pi/2,math.pi*1.1,-.6):
        g=E['Fr'](x,y,a-math.pi/2,f.z);g.cyl('trunk',(0,3.1,1.25),(0,4.42,1.25),1.3,24);g.cyl('inn',(0,4.3,1.25),(0,4.46,1.25),1.05,24);ring(g,'oak',(0,4.45,1.25),1.2,.2,28)
    surf(f,lambda i,j:(lambda a,r:(r*math.cos(a),r*math.sin(a),7.75-(r/2.6)**2*1.3-(.9*max(0,math.sin(a*4))**2*(j/8)**2)))(6.2832*i/40,2.7*j/8),40,8,lambda i,j:'hon')
    for k in range(6):   # 蜜蜂
        a=k*1.05+.3;r=5.4+.7*(k%2);b=E['Fr'](*f(r*math.cos(a),r*math.sin(a),0)[:2],a+1.8,f.z);z=3.6+1.5*(k%3);b.cyl('iron',(0,0,-.5),(0,0,z),.035,5)
        for j in range(5):b.cyl('hon' if j%2==0 else 'black',(-.6+j*.24,0,z),(-.36+j*.24,0,z),[.26,.4,.44,.4,.28][j],14,[.38,.44,.42,.3,.12][j])
        b.ball('hon',(-.72,0,z),.3,1,12);[b.ball('black',(-.86,e*.16,z+.08),.08,1,8) for e in(-1,1)];[ds(b,'canv',[(0,e*.1,z+.38),(-.35,e*.9,z+.95),(.15,e*1.1,z+.9),(.35,e*.35,z+.4)]) for e in(-1,1)]
    for q in range(-3,4):
        for r_ in range(-3,4):
            u=3.1*(q+r_/2);v=2.7*r_;d=math.hypot(u,v)
            if d<5.6 or d>10.5:continue
            c=(x+u,y+v);z=H(*c);cyl('oak',(c[0],c[1],z-.6),(c[0],c[1],z+.35),1.45,6);cyl('leaf2',(c[0],c[1],z+.3),(c[0],c[1],z+.37),1.25,6)
            for j in range(7):a=j*.9;ball(['lem','hyd','geo','white'][(q+r_)%4],(c[0]+.8*math.cos(a)*(j>0),c[1]+.8*math.sin(a)*(j>0),z+.55),.24,1,7)
def shavings(E,n,t0,cnt=6,step=4.6):
    # 木匠街：一条一条大刨花从街的一边卷到另一边
    wdm();mat('sh1','#f0cf96',var=.04);mat('sh2','#dfb273',var=.04);mat('sh3','#f7e3ba',var=.03);L=E['SL'][n]
    for k in range(cnt):
        f,_=at(E,n,t0*L.length+(k-(cnt-1)/2)*step);w=E['W'][n]/2+1.35;d=1 if k%2 else -1;hh=[6.6,5.7,7.3][k%3];wd=.75;P=[]
        for i in range(30):th=math.pi*(1.5+2.6)-i*.29 if 0 else -math.pi*3.2+i*.335;r=.30+.026*i;P.append((-w-.05+r*math.cos(th+math.pi)*-1,1.05+r*math.sin(th)))
        A=[(-w+.02*0,1.2)]
        arc=[(-w*math.cos(math.pi*j/24),1.0+(hh-1.0)*math.sin(math.pi*j/24)**.85) for j in range(25)]
        def curl(c,s):return [(c[0]+s*(1.0-.02*i-.012*i)*(1-math.cos(i*.32)) ,c[1]-(1.0-.022*i)*math.sin(i*.32)*1.0) for i in range(30)]
        path=curl(arc[0],-1)[::-1]+arc[1:-1]+curl(arc[-1],1)
        n_=len(path);sl=lambda i:d*2.0*(max(0,min(1,(i-29)/24))-.5)
        surf(f,lambda i,j:(path[i][0],sl(i)+(j-1)*wd,max(.05,path[i][1])+.05*(j==1)),n_-1,2,lambda i,j:['sh1','sh2','sh3'][(i//3+k)%3])
        for e in(-1,1):f.cyl('oak2',(e*w,-d*e*-1.0*0+sl(29 if e<0 else 53),-.6),(e*w,sl(29 if e<0 else 53),1.5),.16,8)
import sys;NIGHT=any(a.endswith('夜') for a in sys.argv)
# ---------- 云端城市 ----------
def cdm():
    mat('por','#f5f6fc',rough=.25,var=.015);mat('por2','#dfe2f2',rough=.3,var=.02);mat('gld','#dcb96c',rough=.25,metal=.65,var=0);mat('prl','#9cc4d4',rough=.2,var=.04);mat('lil','#c9bfe6',rough=.3,var=.03);mat('puff','#ffffff',var=0,em=.18 if not NIGHT else .05);mat('star','#ffe9a8',var=0,em=.6 if not NIGHT else 6)
def puffs(f,P):
    for u,v,z,r in P:f.ball('puff',(u,v,z),r,.72,18)
def chimetower(E,q):
    if not q['main']:return
    cdm();N=E['NIGHT'];f=E['Fr'](q['x'],q['y'],0,q['z']);lathe(f,rprof([(6.4,-1),(5.6,1.2),(4.1,5),(3.2,10),(2.7,18),(2.5,27),(2.3,36),(1.6,40)],6),n=44,col='por')
    for z,R,n,l,r in((16,7.6,18,6.4,.26),(26,6.2,14,5.0,.22),(35,4.6,10,3.4,.18)):
        surf(f,lambda i,j:(lambda a,q_:(q_*math.cos(a),q_*math.sin(a),z+.9*(q_/R)**2+.35*math.sin(a*n/2)**2*(q_/R)**3))(6.2832*i/72,2.0+(R-2.0)*j/8),72,8,lambda i,j:'prl' if (i//4)%2 else 'por');surf(f,lambda i,j:(lambda a,q_:(q_*math.cos(a),q_*math.sin(a),z-.16+.9*(q_/R)**2+.35*math.sin(a*n/2)**2*(q_/R)**3))(6.2832*i/72,2.0+(R-2.0)*j/8),72,8,lambda i,j:'por2')
        for k in range(n):
            a=6.2832*k/n;p=((R-.55)*math.cos(a),(R-.55)*math.sin(a));L=l*(.62+.38*math.sin(k*1.9)**2);f.cyl('gld',(*p,z+.7),(*p,z-.4),.03,5);f.cyl(['gld','por2','prl'][k%3],(*p,z-.4-L),(*p,z-.4),r,14);f.cyl('gld',(*p,z-.55),(*p,z-.35),r*1.25,14)
            if k%3==0:f.cyl('gld',(*p,z-.4-L),(*p,z-1.3-L),.02,4);ds(f,'lil',[(p[0]-.3,p[1],z-1.3-L),(p[0]+.3,p[1],z-1.3-L),(p[0],p[1],z-2.3-L)])
        ring(f,'gld',(0,0,z+.05),2.75,.18,40,axis='z');N and E['lamp'](f(0,-R-1,z-3),500,'#ffe2b0',.8)
    lathe(f,[(2.6,39.6),(2.9,40.2),(2.3,42),(.9,44.4),(.1,48)],n=36,col='lil');f.cyl('gld',(0,0,47.5),(0,0,50.5),.09,8);star(f,'star',(0,0,51.4),1.1,.25,5,.45)
    for e in range(4):
        a=e*math.pi/2+math.pi/4;g=E['Fr'](q['x'],q['y'],a-math.pi/2,q['z']);P=[(1.1*math.cos(math.pi*k/12),0,2.0+1.1*math.sin(math.pi*k/12)) for k in range(13)];ds(g,'inn' if N else 'lil',[(1.1,5.55,0)]+[(p[0],5.75-.32*p[2],p[2]) for p in P]+[(-1.1,5.55,0)]);tube('gld',[g(1.1,5.6,0)]+[g(p[0],5.8-.32*p[2],p[2]) for p in P]+[g(-1.1,5.6,0)],.16,8)
        for z in(9,13,21,24,31):g.cyl('gld',(0,2.2,z),(0,3.35-(z-9)*.035,z),.62,18);g.cyl('glass',(0,2.2,z),(0,3.42-(z-9)*.035,z),.48,18)
    if N:[E['lamp'](f(10*math.cos(a),10*math.sin(a),h_),e_,'#dfe0ff',1.2) for a in(.8,2.4,3.9,5.5) for h_,e_ in((3,900),(21,1300))]
    rr=random.Random(4)   # 云朵长椅
    for k in range(7):
        a=.5+k*.9;r=14.5;c=(r*math.cos(a),r*math.sin(a));h=E['H'](q['x']+c[0],q['y']+c[1])-q['z'];puffs(f,[(c[0]+rr.uniform(-1.6,1.6),c[1]+rr.uniform(-.8,.8),h+rr.uniform(.2,.7),rr.uniform(.8,1.25)) for _ in range(6)])
def armill(E,q):
    # 星象学院：圆鼓楼上托着一个会转的星球仪
    if not q['main']:return
    cdm();N=E['NIGHT'];f=E['Fr'](q['x'],q['y'],q['a'],q['z']);r=min(q['w'],q['d'])/2;f.cyl('por2',(0,0,-3),(0,0,.5),r+.3,44);f.cyl('por',(0,0,.5),(0,0,8.2),r,44);f.cyl('gld',(0,0,8.0),(0,0,8.35),r+.25,44);lathe(f,[(r+.1,8.3),(r*.86,9.3),(r*.5,10.3),(1.2,10.9),(.8,12)],n=40,col='prl')
    for k in range(12):
        g=E['Fr'](q['x'],q['y'],q['a']+k*math.pi/6,q['z'])
        for z0 in((1.0,4.8) if k else (4.8,)):
            P=[(.62*math.cos(math.pi*j/10),r+.04,z0+1.5+.62*math.sin(math.pi*j/10)) for j in range(11)];ds(g,'glass',[(.62,r+.04,z0)]+P+[(-.62,r+.04,z0)]);tube('gld',[g(p[0],p[1],p[2]) for p in [(.62,r+.04,z0)]+P+[(-.62,r+.04,z0),(.62,r+.04,z0)]],.08,6)
    f.box('gld',-1.1,r-.2,0,1.1,r+.15,3);f.box('lil',-.95,r-.1,0,.95,r+.22,2.8)
    z=17.6;R=5.6;f.cyl('gld',(0,0,11),(0,0,z-R),.5,14,.3)
    def circ_(R_,tl,az,rr_,m):
        P=[]
        for i in range(61):
            a=6.2832*i/60;u,v,w=R_*math.cos(a),R_*math.sin(a),0;v,w=v*math.cos(tl)-w*math.sin(tl),v*math.sin(tl)+w*math.cos(tl);P.append((u*math.cos(az)-v*math.sin(az),u*math.sin(az)+v*math.cos(az),z+w))
        tube(m,[f(*p) for p in P],rr_,8);return P
    circ_(R,math.pi/2,0,.2,'gld');circ_(R,math.pi/2,math.pi/2,.2,'gld');circ_(R*1.04,.0,0,.28,'por');E_=circ_(R*.97,.41,.5,.34,'lil');circ_(R*.8,1.0,1.2,.14,'gld');circ_(R*.62,-.5,2.0,.13,'gld')
    for i in range(0,60,5):f.ball('star',E_[i],.3,1,10)
    f.ball('star',(0,0,z),1.35,1,26);[f.ball(m,(a,b,z+c),s,1,18) for m,a,b,c,s in(('prl',3.0,1.0,1.2,.62),('lil',-2.4,-2.4,-.8,.5),('gld',-1.0,3.2,-1.6,.42))];f.cyl('gld',(-R*.42,0,z-R*1.02),(R*.42,0,z+R*1.02),.09,8)
    if N:E['lamp'](f(0,0,z+2.4),500,'#ffe6b0',.8)
def kites(E,n):
    # 纸鸢阶：几只很大的纸鸢飞在台阶上面
    cdm();L=E['SL'][n];T=[('k1','#ef7f6a'),('k2','#f7c65a'),('k3','#5fb0c8'),('k4','#f7f3ea'),('k5','#b79ada')];[mat(a,b,var=.02,em=.12) for a,b in T]
    from streets import nm
    def K(t,o,h,s,k,yaw):
        x,y,tx,ty=nm(L,t*L.length);px,py=x-ty*o,y+tx*o;z=E['H'](px,py);f=E['Fr'](px,py,math.atan2(ty,tx)-math.pi/2+yaw,z+h);c=[T[(k+i)%5][0] for i in range(3)]
        W=lambda a:(a*s*3.4,.9*a*a*s*.6,(.95-1.5*abs(a)+1.35*a*a)*s*1.0)
        for e in(-1,1):
            surf(f,lambda i,j:(lambda a:(e*a*3.4*s,-.55*a*a*s,(1.15+.55*math.sin(a*2.6)-j/6*(1.75-1.05*a+.35*math.cos(a*9)))*s))(i/16),16,6,lambda i,j:c[2] if j in(0,5) else (c[0] if (i//3)%2==0 else c[1]))
            surf(f,lambda i,j:(e*(.12+.75*i/8)*s*(.5+j/4),.05,(-.4-2.6*i/8)*s+.25*s*(j/4)),8,4,lambda i,j:c[1] if i%3 else c[0])
            f.ball('k4',(e*1.55*s,-.32*s,.78*s),.34*s,1,14);f.ball('ink2',(e*1.55*s,-.42*s+.0,.78*s),.18*s,1,10);f.ball('ink2',(e*1.55*s,-.18*s,.78*s),.18*s,1,10)
        f.ball(c[2],(0,0,1.0*s),.62*s,.95,18)
        for e in(-1,1):f.ball('k4',(e*.27*s,.5*s,1.12*s),.15*s,1,10);f.ball('ink2',(e*.27*s,.62*s,1.12*s),.08*s,1,8)
        for e in(-1,1):tube(c[0],[f(e*(.6+.05*i)*s+.25*math.sin(i*.8),.08*i,(-3.0-.25*i)*s) for i in range(14)],.05*s,5)
        q=f(0,0,0);g=(x+ty*o*.2,y-tx*o*.2);cyl('rope',q,(x-ty*o*.55+tx*7,y+tx*o*.55+ty*7,E['H'](x,y)+1),.025,4)
    mat('ink2','#39404f',var=0)
    for a in((.62,-3.5,16,1.75,0,.15),(.76,5.5,17,1.35,2,-.2),(.88,-5,15,1.2,1,.1),(.5,8.5,18.5,1.0,3,-.35)):K(*a)
def sunrise(E,n,t):
    # 日出阶：五层圆拱，从粉到金，像太阳升起来
    cdm();C_=['#f2a7a0','#f5bd8f','#f8d486','#fbe8a9','#ffffff'];[mat('sr%d'%i,c,rough=.3,var=0,em=.1 if not NIGHT else .5) for i,c in enumerate(C_)]
    for k in range(5):
        f,L=at(E,n,t*E['SL'][n].length+k*2.4);w=E['W'][n]/2+3.45-.5*k;arch(f,'sr%d'%k,w,w+.7,.42,z0=-1.5)
        if k==0:
            puffs(f,[(e*(w+a),b,c,r) for e in(-1,1) for a,b,c,r in((.2,.3,.3,1.4),(.9,.2,.2,1.0),(-.6,-.6,.0,.9),(.4,-.9,1.1,.8),(1.3,-.4,0,.7))])
        if k==4:
            for i in range(9):a=math.pi*(i+.5)/9;f.cyl('gld',((w+.6)*math.cos(a),0,.7+(w+.6)*math.sin(a)),((w+1.3)*math.cos(a),0,.7+(w+1.3)*math.sin(a)),.09,6)
# ---------- 雪山村庄 ----------
def snm():
    mat('snw','#f6f9fc',var=.015);mat('grn','#3f7a62','brick','#4a8a70',bw=.9,rh=.9,mt=.05,mc='#dfe6d8',rough=.25);mat('red2','#b8453a',var=.05);mat('coc','#6b4128',rough=.3,var=.04);mat('cop','#c07a48',rough=.3,metal=.55,var=.04);mat('fire2','#ffab4a',var=0,em=2.6 if not NIGHT else 9);mat('mug','#d2573f',rough=.3,var=.03);mat('mar','#fff6ee',var=.01);mat('stm','#ffffff',var=0,em=.12,alpha=.55);mat('ski','#3f7fa8',rough=.3,var=.03);mat('ski2','#e0a63a',rough=.3,var=.03);mat('irn2','#3b4247',rough=.4,metal=.4,var=0)
def steam(f,u,v,z,s=1,n=7):
    for i in range(n):f.ball('stm',(u+.5*s*math.sin(i*1.1),v+.25*s*math.cos(i*1.7),z+i*.95*s),(.45+.17*i)*s,.95,16)
def stoveinn(E,q):
    # 炉边旅馆：整间旅馆像一个大瓷砖火炉
    snm();N=E['NIGHT'];f=E['Fr'](q['x'],q['y'],q['a'],q['z'])
    if not q['main']:
        E['hs'](dict(q,name=None,id=None));return
    w,d=q['w']/2,q['d']/2
    for u in(-w+1,w-1):
        for v in(-d+1,d-1):f.cyl('cop',(u,v,-3),(u,v,1.0),.8,14,1.0)
    f.box('wall',-w+.4,-d+.4,-3,w-.4,d-.4,.9);f.box('cop',-w-.3,-d-.3,.9,w+.3,d+.3,1.4);f.box('grn',-w,-d,1.4,w,d,9.2);f.box('cop',-w-.35,-d-.35,9.2,w+.35,d+.35,9.75)
    w2,d2=w*.82,d*.82;f.box('grn',-w2,-d2,9.75,w2,d2,13.4);f.box('cop',-w2-.3,-d2-.3,13.4,w2+.3,d2+.3,13.85)
    surf(f,lambda i,j:(lambda a,b:(w2*.98*math.copysign(abs(math.cos(a))**.6,math.cos(a))*math.cos(b),d2*.98*math.copysign(abs(math.sin(a))**.6,math.sin(a))*math.cos(b),13.85+3.4*math.sin(b)))(6.2832*i/48,math.pi/2*j/8),48,8,lambda i,j:'snw' if j>1 else 'grn')
    f.cyl('irn2',(-w2*.45,-d2*.3,16),(-w2*.45,-d2*.3,22),.95,20);f.cyl('cop',(-w2*.45,-d2*.3,18.4),(-w2*.45,-d2*.3,18.9),1.15,20);lathe(f,[(1.7,22),(1.6,22.4),(.1,23.4)],(-w2*.45,-d2*.3,0),20,'irn2');steam(f,-w2*.45,-d2*.3,24.2,1.3,8)
    # 炉门就是大门
    P=[(3.1*math.cos(math.pi*k/16),d+.06,3.4+2.7*math.sin(math.pi*k/16)) for k in range(17)];ds(f,'fire2',[(3.1,d+.06,1.4)]+P+[(-3.1,d+.06,1.4)]);tube('irn2',[f(3.1,d+.1,.9)]+[f(*p) for p in P]+[f(-3.1,d+.1,.9)],.42,12)
    for u in(-2.1,-1.05,1.05,2.1):f.cyl('irn2',(u,d+.18,1.4),(u,d+.18,3.4+2.6*math.sqrt(max(0,1-(u/3.1)**2))),.09,7)
    f.box('oak3',-.95,d+.1,1.0,.95,d+.35,3.9);f.ball('brs',(.6,d+.42,2.4),.12,1,8);f.box('wall',-2,d,-2,2,d+2.2,.95);f.box('wall',-2.4,d+2.2,-2,2.4,d+3.1,.5)
    for i in range(1,3):
        for u in(-w*.72,w*.72):
            z=2.6+(i-1)*3.4;f.box('cop',u-.85,d,z-.15,u+.85,d+.12,z+1.85);f.box('glass',u-.68,d+.05,z,u+.68,d+.17,z+1.7);f.box('cop',u-.05,d+.1,z,u+.05,d+.22,z+1.7);f.box('snw',u-.9,d,z-.3,u+.9,d+.4,z-.14)
    for u in(-w2*.6,0,w2*.6):f.cyl('cop',(u,d2,11.6),(u,d2+.14,11.6),1.0,22);f.cyl('glass',(u,d2,11.6),(u,d2+.2,11.6),.8,22);f.box('cop',u-.05,d2+.1,10.8,u+.05,d2+.26,12.4)
    for e in(-1,1):
        for v in(-d*.55,0,d*.55):
            for z in(2.6,6.0):f.box('glass',min(e*w,e*(w+.12)),v-.7,z,max(e*w,e*(w+.12)),v+.7,z+1.7)
    for a,b,c,e_ in((-w-.35,-d-.35,w+.35,-d2),(-w-.35,d2,w+.35,d+.35),(-w-.35,-d2,-w2,d2),(w2,-d2,w+.35,d2)):f.box('snw',a,b,9.75,c,e_,10.05)
    if N:E['lamp'](f(0,d+4,2.6),1500,'#ff9d4a',1.2)
def bigmug(E,x,y,a):
    snm();f=E['Fr'](x,y,a,E['H'](x,y));f.cyl('oak3',(0,0,-1),(0,0,.35),3.1,32);lathe(f,rprof([(1.7,.35),(2.2,.5),(2.4,1.6),(2.45,4.2),(2.55,5.0)],5),n=44,col=lambda i,j:'mug' if j<8 or j>15 else ('snw' if (i//2)%2 else 'mug'));lathe(f,[(2.55,5.0),(2.32,5.0),(2.28,4.5),(.01,4.5)],n=44,col=lambda i,j:'mug' if j<2 else 'coc')
    tube('mug',[f(*p) for p in spline([(2.3,0,4.2),(3.7,0,4.4),(4.1,0,3.0),(3.5,0,1.6),(2.35,0,1.4)],6)],.33,12)
    for u,v,a in((-.9,.5,.3),(.5,.9,1),(.3,-.8,.6),(-.5,-.9,1.8),(1.3,-.1,.2)):g=E['Fr'](*f(u,v,0)[:2],a,f.z);g.box('mar',-.45,-.4,4.35,.45,.4,5.05)
    for k,(u,v) in enumerate(((1.4,1.0),)):f.cyl('red2',(u,v,4.4),(u+.9,v+.5,7.4),.17,10);[f.cyl('snw',(u+.9*s,v+.5*s,4.4+3*s),(u+.9*(s+.07),v+.5*(s+.07),4.4+3*(s+.07)),.185,10) for s in(.1,.25,.4,.55,.7,.85)]
    steam(f,-.3,0,5.8,.8,8)
    if E['NIGHT']:[E['lamp'](f(4*math.cos(a),4*math.sin(a),2.2),180,'#ffb877',.4) for a in(1.0,2.2)]
def snowman(E,x,y,a):
    snm();f=E['Fr'](x,y,a,E['H'](x,y));f.ball('snw',(0,0,2.4),3.0,.92,36);f.ball('snw',(0,0,6.3),2.25,.95,32);f.ball('snw',(0,0,9.4),1.65,.98,30)
    for e in(-1,1):f.ball('black',(e*.55,1.45,9.8),.2,1,12);f.ball('red2',(e*.95,1.25,9.2),.24,.7,10);tube('trunk',[f(*p) for p in spline([(e*2.0,0,6.9),(e*3.3,.5,7.4),(e*4.3,1.2,8.6 if e>0 else 6.6)],5)],[.2-.012*i for i in range(11)],8)
    f.cyl('org',(0,1.5,9.45),(0,3.2,9.3),.27,12,.03);tube('black',[f(-.6+.12*k,1.52-.02*abs(k-5),8.95-.25*math.sin(math.pi*k/10)) for k in range(11)],.06,6);[f.ball('coc',(0,2.12+.06*k,7.1-k*.75),.22,1,12) for k in range(3)]
    ring(f,'red2',(0,0,8.1),1.62,.42,36,axis='z');surf(f,lambda i,j:(.9+.8*j/3+.1*math.sin(i),1.75+.35*math.sin(i*.5)+.03*i,8.1-i*.42),9,3,lambda i,j:'red2' if (i//2)%2 else 'mar',two=True)
    f.cyl('grn2',(0,0,10.6),(0,0,10.85),1.9,30);f.cyl('grn2',(0,0,10.8),(0,0,12.5),1.25,30,1.15);f.cyl('red2',(0,0,10.85),(0,0,11.25),1.28,30)
    p=f(4.3,1.2,8.6);cyl('irn2',p,(p[0],p[1],p[2]-1.0),.03,5);q=(p[0],p[1],p[2]-1.9);cyl('irn2',(q[0],q[1],q[2]-.05),q,.5,14);cyl('lit',q,(q[0],q[1],q[2]+.75),.4,14);cyl('irn2',(q[0],q[1],q[2]+.75),(q[0],q[1],q[2]+1.1),.55,14,.06)
    if E['NIGHT']:E['lamp']((q[0],q[1],q[2]-.6),900,'#ffc27a',.6)
def skigate(E,n,t):
    snm();f,L=at(E,n,t);w=E['W'][n]/2+1.7
    for k,(e,m,m2) in enumerate(((-1,'ski','snw'),(1,'ski2','red2'))):
        c=spline([(e*w,-.5),(e*w*.55,5.0),(-e*w*.0,10.0),(-e*w*.42,14.2),(-e*w*.42-e*.2,15.6),(-e*w*.2,16.6)],6);o=.35*(1 if e>0 else -1);N_=len(c)-1
        def g(i,j):
            a,b=c[max(0,i-1)],c[min(N_,i+1)];l=math.hypot(b[0]-a[0],b[1]-a[1]);nx,nz=-(b[1]-a[1])/l,(b[0]-a[0])/l;wd=.62*(1 if i<N_-3 else (N_-i)/3*.95+.05);s=[-1,-.33,.33,1,1,.33,-.33,-1,-1][j]*wd;return (c[i][0]+nx*s,o+(.12 if j<4 or j==8 else -.12),c[i][1]+nz*s)
        surf(f,g,N_,8,lambda i,j:m2 if (j in(1,5) or i in(10,11,16,17)) else m,sm=False)
        f.box('irn2',e*w*.52-.6,o-.3,4.6,e*w*.52+.6,o+.45,5.4)
    for e in(-1,1):f.ball('snw',(e*w,0,-.1),1.5,.6,16);f.ball('snw',(e*(w+1.2),.5,-.1),1.0,.6,14)
    for e in(-1,1):   # 雪杖
        f.cyl('irn2',(e*(w+.6),-.8,-.3),(e*(w*.2),-.8,10.8),.09,8);ring(f,'red2',(e*(w+.45),-.8,.9),.5,.07,18,axis='z')
    [f.ball('lit',(u,.6,9.4-.22*(9-u*u)*.3),.16,1.1,8) for u in(-2,-1,0,1,2)]
