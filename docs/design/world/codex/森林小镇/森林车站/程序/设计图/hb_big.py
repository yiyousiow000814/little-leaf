from big import *
def octopus(E,n,t):
    # 旧渔网和浮球编的大章鱼，坐在巷子上面
    Fr,H,SL=E['Fr'],E['H'],E['SL'];from streets import nm
    x,y,tx,ty=nm(SL[n],t);a=math.atan2(ty,tx)+math.pi/2;z=H(x,y);f=Fr(x,y,a,z);mat('oc1','#e2694f',var=.08);mat('oc2','#f2a47f',var=.05)
    # 头
    hb=8.2;N=22;K=16
    pt=lambda i,j:(lambda th,ph:(2.55*math.sin(th)*math.cos(ph)*(1-.12*math.cos(th)),2.35*math.sin(th)*math.sin(ph)-.5*math.cos(th)**2*(1 if th<1.57 else 0),hb+3.1*math.cos(th)))(math.pi*i/K,6.2832*j/N)
    for i in range(K):
        for j in range(N):f.quad('oc1' ,[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)][:4]) if 0 else face('oc1',[f(*pt(i,j)),f(*pt(i+1,j)),f(*pt(i+1,j+1)),f(*pt(i,j+1))],None,True)
    g=lambda i,j:tuple(c*1.012+(0 if k<2 else -hb*.012) for k,c in enumerate(pt(i,j)))
    for i in range(2,K-1):
        for j in range(N):cyl('rope',f(*g(i,j)),f(*g(i+1,j+1)),.035,4,cap=False);cyl('rope',f(*g(i,j+1)),f(*g(i+1,j)),.035,4,cap=False)
    for e in(-1,1):eye(f,e*1.05,2.0,hb-.2,.62,(-e*.15,.05))
    tube('black',[f(-.55+k*.11,2.33+.05*math.sin(k*.3),hb-1.25-.28*math.sin(math.pi*k/10)) for k in range(11)],.06,6)
    # 八只脚：有的站在地上，有的搭在巷子上提着浮球
    W=E['W'][n]/2
    LEG=[[(1.4,1.2,6.7),(3.6,2.6,7.0),(W+2.0,4.2,4.4),(W+1.7,5.2,1.4),(W+2.3,6.6,.35),(W+1.4,7.8,.7)],[(1.6,-.6,6.6),(4.0,-1.4,7.2),(W+2.4,-3.4,4.2),(W+1.7,-4.4,1.2),(W+2.6,-6,.35),(W+1.6,-7,.8)],[(1.0,1.9,6.5),(1.9,4.4,6.9),(2.5,7.4,5.8),(1.6,9.8,6.6),(2.8,11.2,7.6)],[(.9,-1.9,6.5),(2.2,-4.6,7.1),(1.8,-7.6,5.9),(3,-9.6,6.7),(2.2,-11,7.7)]]
    for k,Lg in enumerate(LEG):
        for e in(-1,1):
            C=[(e*u,v+(e*.6 if k>1 else 0),zz+(.4*e if k>1 else 0)) for u,v,zz in Lg];P=spline(C,9);m=len(P);R_=[.62*(1-i/(m-1))**.8+.13 for i in range(m)];tube('oc1',[f(*p) for p in P],R_,14)
            for i in range(3,m-2,3):p=P[i];ball('oc2',f(p[0],p[1],p[2]-R_[i]*.72),R_[i]*.45,.8,9)
            for i in range(2,m,4):
                p=P[i];Q=[f(p[0]+R_[i]*1.05*math.cos(b),p[1]+R_[i]*.2*math.cos(b),p[2]+R_[i]*1.05*math.sin(b)) for b in[j*.6283 for j in range(11)]];tube('rope',Q,.03,5,cap=False)
            if k>1:
                for i,dz in((14,1.0),(22,.7),(32,1.1)):
                    if i<m:p=P[i];q=f(p[0],p[1],p[2]-R_[i]);r=.32+.08*(i%3);cyl('rope',q,(q[0],q[1],q[2]-dz),.02,5);ball('fl%d'%((i+k+e)%5),(q[0],q[1],q[2]-dz-r),r,1,16);E['NIGHT'] and E['lamp']((q[0],q[1],q[2]-dz-r-.6),45,'#ffd9a0',.3)
def shellgate(E,n,t,face_=1):
    # 贝壳街的门：两片大扇贝合成的门，上面一只寄居蟹
    from streets import nm
    x,y,tx,ty=nm(E['SL'][n],t);f=E['Fr'](x,y,math.atan2(ty,tx)+(math.pi/2 if face_<0 else -math.pi/2),E['H'](x,y));w=E['W'][n]/2+1.7
    for e in(-1,1):
        f.box('wall',e*w-1.1,-1.1,-1,e*w+1.1,1.1,1.0);tube('shB',spline([f(e*w,0,.9),f(e*(w+.15),0,3.4),f(e*(w-.7),0,5.8),f(e*(w-2.4),0,7.3)],6),[.75-.012*i for i in range(19)],16,alt='shA')
        for k in range(4):conchs=(e*(w-.9+.6*k),1.0,1.0);ball(['shA','shB','canvy','hyd2'][k],f(*conchs),.3,.75,9)
        scallop(f,e*(w+.9),.8,.9,1.7)
    scallop(f,0,-.6,6.2,4.6,ribs=13,spread=1.45);tube('shB',[f(-w+.8+(2*w-1.6)*i/20,.1,6.9+.75*math.sin(math.pi*i/20)) for i in range(21)],.5,14,alt='shA')
    f.ball('white',(0,1.0,7.5),.85,1,22);
def bigfish(E,n,rng):
    from streets import nm
    L=E['SL'][n];rng=(.26,.95);C=[('canvr','canv'),('boat2','canvy'),('canvy','boat3'),('teal','canv'),('boat3','canv'),('canvb','boat4')];rnd=random.Random(4);k=0;t=rng[0]*L.length
    while t<rng[1]*L.length:
        x,y,tx,ty=nm(L,t);z=E['H'](x,y);o=[-1.6,1.9,0,-2.2,1.2][k%5];s=[2.6,1.7,2.1,1.35,1.9][k%5];h=[7.4,6.4,8.2,6.0,7.2][k%5]
        if E['ok'](x,y,170):
            p=(x-ty*o,y+tx*o,z+h);a,b=C[k%6];fish(E,p,math.atan2(ty,tx)+[.5,-.45,.1,-.7,.6][k%5],s,a,b,tilt=.06)
            w=E['W'][n]/2+1.4;A=(x-ty*w,y+tx*w,z+9.6);B=(x+ty*w,y-tx*w,z+9.6)
            for q in(A,B):cyl('woodd',(q[0],q[1],z-1),(q[0],q[1],z+9.8),.13,8,.08)
            E['rope']('rope',A,B,.35,.03,10)
            for u in(-.5,.5):cyl('rope',(p[0]+tx*u*s,p[1]+ty*u*s,p[2]+.5*s),(p[0]+tx*u*s*.2,p[1]+ty*u*s*.2,z+9.3),.015,4)
        t+=7.5;k+=1
def at(E,n,t,flip=False):
    from streets import nm
    L=E['SL'][n];t=t*L.length if t<=1 else t;x,y,tx,ty=nm(L,t);return E['Fr'](x,y,math.atan2(ty,tx)-math.pi/2+(math.pi if flip else 0),E['H'](x,y)),L
def shipgate(E,n,t,flip):
    # 帆布巷口：旧船的船头架在巷口上，从船底下走进去，后面是桅杆和满帆
    f,L=at(E,n,t,flip);w=E['W'][n]/2+1.9
    f2=E['Fr'](*f(0,-4,0)[:2],f.a,f.z+4.0);prow(E,f2,.92)
    for e in(-1,1):
        for v in(-3.6,.2):f.cyl('woodd',(e*w,v,-1),(e*w*.72,v,4.9),.26,9,.2)
        f.cyl('woodd',(e*w*.95,-3.6,1.2),(e*w*.8,.2,3.6),.14,7)
    f.cyl('wood',(0,-2.6,7),(0,-2.6,19),.26,12,.14);f.cyl('wood',(-4.4,-2.6,16.2),(4.4,-2.6,16.2),.13,8);f.cyl('wood',(-5,-2.6,9.6),(5,-2.6,9.6),.15,8)
    N=10
    for i in range(N):
        for j in range(8):
            g=lambda i,j:((-4.3-.6*(1-j/8)+(8.6+1.2*(1-j/8))*i/N),-2.4+1.5*math.sin(math.pi*i/N)*math.sin(math.pi*min(1,.15+j/9)),9.8+6.2*j/8);m='canvrL' if i in(2,3,6,7) else 'canvL';Q=[g(i,j),g(i+1,j),g(i+1,j+1),g(i,j+1)];face(m,[f(*q) for q in Q],None,True);face(m,[f(*(q[0],q[1]-.03,q[2])) for q in Q][::-1],None,True)
    for e in(-1,1):f.cyl('rope',(0,-2.6,18.6),(e*2.2,3.6,8.8),.035,5);f.cyl('rope',(e*4.4,-2.6,16.2),(e*2.2,-3.6,8.8),.03,5)
    f.quad('red',[(0,-2.6,18.9),(0,-2.6,17.9),(1.9,-2.3,18.3)]);f.quad('red',[(0,-2.6,18.9),(1.9,-2.3,18.3),(0,-2.6,17.9)])
    for e in(-1,1):f.cyl('iron',(e*2.05,1.5,7.4),(e*2.2,1.5,4.6),.05,6);E['lantern'](f(e*2.2,1.7,3.9),1.4,'brs') if 'lantern' in E else f.ball('lit',(e*2.2,1.6,4.4),.3,1.2,12)
def tidedial(E,n,t,flip):
    r=spot(E,n,t,2.6);print('潮钟',r and r[1:])
    # 潮汐巷：看潮水的大圆钟，海水在玻璃圆盘里升降
    f=E['Fr'](r[0].x,r[0].y,at(E,n,t,flip)[0].a+(.35 if r[2]*(1 if flip else -1)>0 else -.35)*0,r[0].z);u0=0;mat('gl','#7fcbd8',rough=.1,var=0,em=.1);mat('gl2','#2f86a8',rough=.1,var=0)
    f.box('wall',u0-1.6,-1.2,-1,u0+1.6,1.2,1.1)
    for e in(-1,1):f.cyl('white',(u0+e*1.1,0,1),(u0+e*.8,0,5.6),.2,10)
    zc=7.4;f.cyl('boat2',(u0,-.55,zc),(u0,.55,zc),2.7,40);f.cyl('brs',(u0,.5,zc),(u0,.62,zc),2.55,40);f.cyl('gl',(u0,.55,zc),(u0,.68,zc),2.3,40)
    P=[(u0+2.28*math.cos(a),.72,zc+2.28*math.sin(a)) for a in[math.pi+.18+i*(math.pi-.36)/24 for i in range(25)]];W=[(u0+2.24*(1-2*i/16),.72,zc-.42+.14*math.sin(i*1.5)) for i in range(17)];f.quad('gl2',(P+W)[::-1])
    for i in range(12):a=i*math.pi/6;f.ball('white' if i%3 else 'red',(u0+2.0*math.cos(a),.78,zc+2.0*math.sin(a)),.13 if i%3 else .2,1,8)
    f.cyl('woodd',(u0,.85,zc),(u0+1.2,.85,zc+.95),.07,6);f.ball('org',(u0-.2,.95,zc-.3),.42,.9,14);f.cyl('white',(u0-.2,.95,zc-.42),(u0-.2,.95,zc-.24),.44,14);boat_=E['boat'];p=f(u0,0,zc+2.65);boat_(p[0],p[1],p[2],f.a,.62,'boat1','boat3',mast=1)
def saltjar(E,n,t,flip):
    r=spot(E,n,t,3.4);print('盐罐',r and r[1:])
    # 盐罐巷：倒下来的大盐罐，白盐流成滑梯
    f=r[0];u0=-1.2;mat('salt','#f7f5ef',var=.02);mat('jar','#c9693f',var=.08);mat('jarb','#efe3cc',var=.04)
    P=[(u0+1.2,-4.2+q*1.0,2.0+q*.12) for q in[0,.35,1.1,2.2,3.4,4.5,5.3,5.8,6.2]];R=[.2,1.0,1.65,2.05,2.05,1.7,1.15,1.05,1.35];S=spline(P,5);Rs=[r[0] for r in spline([(r,0,0) for r in R],5)];tube('jar',[f(*p) for p in S],Rs,28)
    for i in(9,12,24,27):tube('jarb',[f(*S[i]),f(*S[i+1])],[Rs[i]+.03,Rs[i+1]+.03],28)
    e=S[-1];f.cyl('inn' if E['NIGHT'] else 'woodd',(e[0],e[1]+.02,e[2]),(e[0],e[1]+.05,e[2]),1.15,24)
    for i in range(12):t_=i/11;f.ball('salt',(e[0],e[1]-.3+t_*3.0,max(.0,(e[2]-.5)*(1-t_)**1.4)),.75+1.0*t_*(1.2-t_*.6),.55,18)
def upturned(E,n,t,flip):
    # 船木巷：旧船翻过来当屋顶的小棚，跨过巷子
    f,L=at(E,n,t,flip);w=E['W'][n]/2+1.1;ln=6.5;hh=3.7;N=16;K=12
    g=lambda i,j:(lambda v,k:(w*1.12*math.cos(math.pi*j/K)*k,v,hh+(3.5*math.sin(math.pi*j/K)**.75)*(.55+.45*k)+(1-k)*.9))(-ln+2*ln*i/N,max(.03,1-abs(-1+2*i/N)**3.2))
    for i in range(N):
        for j in range(K):Q=[f(*g(i,j)),f(*g(i+1,j)),f(*g(i+1,j+1)),f(*g(i,j+1))];face('hullb' if j not in(0,K-1) else 'white',Q[::-1],None,True);face('wood',Q,None,True)
    tube('boat3',[f(*(g(i,K//2)[0],g(i,K//2)[1],g(i,K//2)[2]+.08)) for i in range(N+1)],.13,8)
    for e in(-1,1):
        for v in(-3.8,0,3.8):f.cyl('woodd',(e*w*1.03,v,-1),(e*w*1.03,v,hh+.2),.17,8)
        f.box('wood',min(e*(w-.2),e*(w-.9)),-3.4,.4,max(e*(w-.2),e*(w-.9)),3.4,.5)
    for v in(-3,0,3):f.cyl('iron',(0,v,hh+2.3),(0,v,hh+.6),.02,5);f.ball('lit',(0,v,hh+.45),.26,1.1,12)
def biglantern(E,n,t,flip):
    r=spot(E,n,t,2.2);print('灯',r and r[1:]);f=r[0];u0=0;mat('lamp0','#ffd98a',var=0,em=.5 if not E['NIGHT'] else 3.2)
    f.cyl('wall',(u0,0,-1),(u0,0,.7),2.0,24);c='boat3';f.cyl('brs',(u0,0,.7),(u0,0,1.3),1.5,24,1.35);f.cyl('lamp0',(u0,0,1.3),(u0,0,4.6),1.08,24)
    for i in range(8):a=i*math.pi/4;f.cyl('brs',(u0+1.25*math.cos(a),1.25*math.sin(a),1.2),(u0+1.25*math.cos(a),1.25*math.sin(a),4.7),.07,6)
    for z in(2.3,3.5):f.cyl('brs',(u0,0,z),(u0,0,z+.1),1.32,24)
    f.cyl(c,(u0,0,4.6),(u0,0,5.0),1.5,24);f.cyl(c,(u0,0,5),(u0,0,6.3),1.35,24,.5);f.cyl('brs',(u0,0,6.3),(u0,0,6.7),.5,16);tube('brs',[f(u0+.95*math.cos(a),0,6.9+.95*math.sin(a)) for a in[-.3+i*(math.pi+.6)/14 for i in range(15)]],.1,8)
    if E['NIGHT']:[E['lamp'](f(u0+3*math.cos(a),3*math.sin(a),3),260,'#ffc070',.5) for a in(2.2,3.6,5)]
def wreck(E,x,y,a):
    # 沉船公园：半埋在沙里的旧船，绳网、滑梯、潮水坑
    H=E['H'];z=H(x,y);f=E['Fr'](x,y,a,z-1.0);prow(E,f,1.05,'wood','boat3');mat('pw','#6fcfd8',rough=.06,var=0)
    g=E['Fr'](x,y,a+math.pi,z-1.0)
    for k in range(5):  # 露出来的肋骨
        v=1.5+k*2.0;h=5.4-k*.75;[tube('woodd',spline([g(e*.6,v,.2),g(e*2.5,v,1.6),g(e*2.7,v,h*.75),g(e*2.2,v,h)],4),[.2-.01*i for i in range(13)],8) for e in(-1,1)]
    tube('woodd',[g(0,v,.7) for v in(0,3,6,9,11)],.28,8)
    f.cyl('wood',(0,2,4),(1.4,1,15.5),.27,10,.13);f.cyl('wood',(-2.6,1.4,12.2),(5.2,1.2,12.6),.12,8)
    for i in range(6):
        u0,u1=-2.4+i*1.2,-1.2+i*1.2;q=[(u0,1.3,12.1),(u1,1.3,12.2),(u1*.9+.2,2.2+.3*(i%2),7.4+(i%3)*.5),(u0*.9+.2,2.2+.3*((i+1)%2),7.2+((i+1)%3)*.5)];m='canvL' if i%2 else 'canvbL';f.quad(m,q);f.quad(m,q[::-1])
    for i in range(9):f.cyl('rope',(2.6,1+i*.55,5),(5.2,1+i*.55,1),.035,5)
    for j in range(8):t=j/7;f.cyl('rope',(2.6+2.6*t,1,5-4*t),(2.6+2.6*t,5.4,5-4*t),.035,5)
    P=[(-2.5,3.2,5),(-3.6,3.2,4.6),(-5.4,3.4,2.4),(-7.2,3.6,1.25)];S=spline(P,5)
    for p,q in zip(S,S[1:]):f.quad('boat4',[(p[0],p[1]-.5,p[2]),(q[0],q[1]-.5,q[2]),(q[0],q[1]+.5,q[2]),(p[0],p[1]+.5,p[2])][::-1]);f.quad('boat4',[(p[0],p[1]-.5,p[2]),(q[0],q[1]-.5,q[2]),(q[0],q[1]+.5,q[2]),(p[0],p[1]+.5,p[2])]);[f.cyl('boat3',(p[0],p[1]+e*.5,p[2]+.15),(q[0],q[1]+e*.5,q[2]+.15),.07,6) for e in(-1,1)]
