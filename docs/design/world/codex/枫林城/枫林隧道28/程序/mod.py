"""把 lay.py 定下的位置做成模型。python3 mod.py → out/*.glb、重复件.bin、灯.json"""
from lay import *
from mk import *
import mk,math,os
from shapely.geometry import LineString as LS,MultiPolygon
from shapely.ops import substring
OUT='/tmp/tn/out/';os.makedirs(OUT,exist_ok=True)
ST=['#d0c7b4','#c9bfab','#d8d0bd','#c3b9a5','#cdc3af'];CP='#ddd5c4';LIN='#a39c8d';RIB='#b0a898';BAL='#b9ad9c';CON='#b9b4a8';WOOD='#7a5a42';RS='#4f4b4c';RT='#b9bcc0';EARTH='#b3a78f';PATHC='#cdb894';IRON='#8c4a3c';POLE='#5f7568';WIRE='#3d3b3a';DARK='#4a4744'
RI=2.6;SPR=3.8;VO=.62;TH=.9;G0=-.62
K={};INST=[];LAMPS=[];up=np.array([0,1.,0])
def col3(V,F):K.setdefault('v',[]).append(np.asarray(V,float)[np.asarray(F,int)].reshape(-1,3))
def quad(a,b,c,d):col3([a,b,c,d],[(0,1,2),(0,2,3),(0,2,1),(0,3,2)])
# ================= 洞口
def arch(c,r,z0,zs,n=40):t=np.linspace(0,np.pi,n);return Polygon(np.r_[[(c+r,z0)],np.c_[c+r*np.cos(t),zs+r*np.sin(t)],[(c-r,z0)]])
for p in(W,E):
    nm='洞口_'+p.nm;n3=D3(p.o);u3=np.cross(up,n3);fr=Fr(W3(p.c,0),u3);zb=p.rail-BED-.55;a,b=p.a,p.b;reg=B2(-b,zb,-a,COP-.24)     # 平面里的横坐标 = -s
    jr=np.random.default_rng(5)
    for s,rail in p.cs:
        c=-s;zs=rail+SPR;z0=rail+G0-.3;n=17;cut_=[]
        for i in range(n):          # 拱石
            key=i==n//2;t0,t1=np.pi*i/n,np.pi*(i+1)/n;R1=RI+(VO+.17 if key else VO);e=.006/RI;T=np.linspace(t0+e,t1-e,4)
            q=np.r_[np.c_[c+RI*np.cos(T),zs+RI*np.sin(T)],np.c_[c+R1*np.cos(T[::-1]),zs+R1*np.sin(T[::-1])]];block(nm,'石',q,fr,.13 if key else .07+jr.uniform(-.004,.004),TH,.018,tone(CP,.03,jr),back=True);cut_.append(Polygon(np.r_[np.c_[c+.0*T,zs+0*T][:1],np.c_[c+(R1+.008)*np.cos(np.linspace(t0,t1,6)),zs+(R1+.008)*np.sin(np.linspace(t0,t1,6))]]))
        T=np.linspace(0,np.pi,41);q=np.r_[[(c+RI+.012,z0)],np.c_[c+(RI+.012)*np.cos(T),zs+(RI+.012)*np.sin(T)],[(c-RI-.012,z0)]];m=len(q);V=np.r_[fr.p(q,-.02),fr.p(q,-TH+.01)];F=[(i,i+1,i+1+m) for i in range(m-1)]+[(i,i+1+m,i+m) for i in range(m-1)];add(nm,'石',V,F+[f[::-1] for f in F],np.r_[q,q],hexs('#a39a8a'))
        # 拱石背后和洞身接头的地方盖一圈石圈，接缝看不见
        rq=lambda o:np.r_[[(c+RI-o,zs-SPR-.05)],np.c_[c+(RI-o)*np.cos(T),zs+(RI-o)*np.sin(T)],[(c-RI+o,zs-SPR-.05)]];LV=[(.16,-.01),(.14,.06),(-.28,.06),(-.30,-.01)];V=np.concatenate([fr.p(rq(o),-TH+d) for d,o in LV]);mm=len(rq(0));F=[]
        for j in range(3):
            for i in range(mm-1):a_=j*mm+i;F+=[(a_,a_+mm+1,a_+1),(a_,a_+mm,a_+mm+1)]
        add(nm,'石',V,F+[f[::-1] for f in F],np.array([(j*.3,i*.3) for j in range(4) for i in range(mm)]),hexs(RIB))
        for sd in(-1,1):
            z=z0;k=0;hh=(zs-z0)/round((zs-z0)/.46)
            while z<zs-.02:
                l=.66 if k%2 else .46;x0,x1=sorted((c+sd*RI,c+sd*(RI+l)));block(nm,'石',sh.get_coordinates(B2(x0,z+.006,x1,z+hh-.006).exterior)[:-1],fr,.07+jr.uniform(-.004,.004),TH,.018,tone(CP,.03,jr),back=True);cut_.append(B2(x0-.008*(sd<0),z-.001,x1+.008*(sd>0),z+hh+.001));z+=hh;k+=1
        reg=reg.difference(sh.union_all([arch(c,RI+.02,zb-1,zs)]+cut_).buffer(.003))
    ashlar(nm,'石',reg,fr,ST,rh=.46,ln=(.62,1.2),depth=.06,rg=jr)
    # 墙身背面
    full=B2(-b,zb,-a,COP-.24).difference(sh.union_all([arch(-s,RI+.004,zb-1,r_+SPR) for s,r_ in p.cs]))
    for g in sh.get_parts(full):
        for q in sh.get_parts(sh.constrained_delaunay_triangles(g)):
            t=sh.get_coordinates(q)[:3];t=t if (t[1,0]-t[0,0])*(t[2,1]-t[0,1])-(t[1,1]-t[0,1])*(t[2,0]-t[0,0])>0 else t[::-1];add(nm,'石',fr.p(t,-.03),[(0,1,2)],t,hexs('#a39a8a'));add(nm,'石',fr.p(t,-TH),[(0,2,1)],t,hexs('#a39a8a'));col3(fr.p(t,0.),[(0,1,2),(0,2,1)]);col3(fr.p(t,-TH),[(0,1,2),(0,2,1)])
    # 压顶
    x=a+.43;e=b-.43
    while x<e-.01:
        l=min(jr.uniform(.95,1.35),e-x);l=e-x if e-x-l<.5 else l;bx(nm,'石',W3(p.xy(x+l/2,-.36),COP-.12),D3(p.r),up,(l/2-.005,.12,.47),tone(CP,.03,jr),.022);x+=l
    c0=[W3(p.xy(a,t),COP) for t in(.1,-.85)]+[W3(p.xy(b,t),COP) for t in(-.85,.1)];quad(*c0)
    # 两头的墩子
    for x in(a,b):
        z=zb;k=0;H_=COP+.52
        while z<H_-.02:
            h=.46;h=H_-z if H_-z-h<.25 else h
            if k%2:bx(nm,'石',W3(p.xy(x,-.22),z+h/2),D3(p.r),up,(.43,h/2-.005,.47),tone(ST[int(jr.integers(5))],.035,jr),.02)
            else:
                for q in(-1,1):bx(nm,'石',W3(p.xy(x+q*.216,-.22),z+h/2),D3(p.r),up,(.211,h/2-.005,.47),tone(ST[int(jr.integers(5))],.035,jr),.02)
            z+=h;k+=1
        bx(nm,'石',W3(p.xy(x,-.22),H_+.07),D3(p.r),up,(.52,.07,.56),tone(CP,.02,jr),.025);bx(nm,'石',W3(p.xy(x,-.22),H_+.19),D3(p.r),up,(.39,.05,.43),tone(CP,.02,jr),.03)
        for q in(.43,-.43):quad(W3(p.xy(x+q,.25),zb),W3(p.xy(x+q,-.7),zb),W3(p.xy(x+q,-.7),H_),W3(p.xy(x+q,.25),H_))
        quad(W3(p.xy(x-.43,.25),zb),W3(p.xy(x+.43,.25),zb),W3(p.xy(x+.43,.25),H_),W3(p.xy(x-.43,.25),H_))
# ================= 翼墙
for i,w in enumerate(WG):
    nm='翼墙_%s_%d'%(w['por'].nm,i%2+1);n3=D3(w['n']);u3=np.cross(up,n3);sg=1 if u3@D3(w['u'])>0 else -1;fr=Fr(W3(w['o'],0),u3);L=w['L'];T=np.linspace(0,L,20);zt=lambda t:w['z0']-.10+(w['z1']-w['z0'])*np.asarray(t)/L;gb=np.array([float(frt(*(w['o']+w['u']*t+w['n']*.1))) for t in T])-.55;w['gb']=gb
    q=np.r_[np.c_[sg*T,gb],[(sg*L,float(zt(L))),(0,float(zt(0)))]];jr=np.random.default_rng(40+i);ashlar(nm,'石',Polygon(q).buffer(0),fr,ST,rh=.46,ln=(.62,1.2),depth=.06,rg=jr,z0=gb.min())
    n=8;dv=D3(w['u'])*L+up*(w['z1']-w['z0']);LL=np.linalg.norm(dv);dv/=LL;nrm=np.cross(D3(w['n']),dv);nrm*=np.sign(nrm[1]);A0=W3(w['o'],float(zt(0))+.06)
    for k in range(n):
        f0,f1=k/n,(k+1)/n;c=A0+dv*LL*(f0+f1)/2-D3(w['n'])*.16;bx(nm,'石',c,dv,nrm,(LL/n/2-.005,.10,.33),tone(CP,.03,jr),.022)
    # 墙脚收在一块方石墩里
    t=w['tip'];g_=float(frt(*t));z=g_-1.5;H_=w['z1']+.28;k=0
    while z<H_-.02:h=min(.46,H_-z);h=H_-z if H_-z-h<.2 else h;bx(nm,'石',W3(t-w['n']*.14,z+h/2),D3(w['u']),up,(.36,h/2-.005,.40),tone(ST[int(jr.integers(5))],.03,jr),.02);z+=h
    bx(nm,'石',W3(t-w['n']*.14,H_+.06),D3(w['u']),up,(.43,.06,.47),tone(CP,.02,jr),.03)
    a_,b_=w['o'],t;quad(W3(a_,gb[0]),W3(b_,gb[-1]),W3(b_,w['z1']+.1),W3(a_,w['z0']+.1))
    bk=-w['n']*.5;V=[W3(a_+bk,gb[0]),W3(b_+bk,gb[-1]),W3(b_+bk,w['z1']-.05),W3(a_+bk,w['z0']-.05)];add(nm,'石',V,[(0,1,2),(0,2,3),(0,2,1),(0,3,2)],None,hexs('#a39a8a'))
# ================= 洞身
def seg(L,x0,x1,step):
    g=LS(L[:,:2]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(L[:,:2],axis=0).T))];a=np.interp(x0,L[:,0],s);b=np.interp(x1,L[:,0],s);n=max(2,int(round((b-a)/step)));t=np.linspace(a,b,n+1);return np.c_[np.interp(t,s,L[:,0]),np.interp(t,s,L[:,1]),np.interp(t,s,L[:,2])],t-a
def frame(L,i):d=L[min(i+1,len(L)-1),:2]-L[max(i-1,0),:2];d/=np.hypot(*d);return d,np.array([-d[1],d[0]])
def cutplane(L,x):return x
x1E=tR-TH*bis[0]
BORE=[('下行线_洞身',S,W.c[0]+TH*.985,E.c[0]+E.r[0]*0+ (pe[0]-E.c[0]) -TH*.998,1),('环线_洞身',R,24986.,tR-TH*.998,-1)]
GL=[]
for nm,L0,xa,xb,side in BORE:          # side：水沟在哪边（+1 南，-1 北），另一边是走道
    WI=RI+.022;L,s=seg(L0,xa-(.45 if nm[0]=='下' else 0),xb+.45,.4);n=len(L);th=np.linspace(0,np.pi,21);prof=np.r_[[(WI,G0),(WI,-.02),(WI,2.08)],[(WI,2.4),(WI,2.7),(WI,3.0),(WI,3.35)],np.c_[WI*np.cos(th),SPR+WI*np.sin(th)],[(-WI,3.35),(-WI,3.0),(-WI,2.7),(-WI,2.4),(-WI,2.08),(-WI,-.02),(-WI,G0)]];m=len(prof)
    ni=[]
    if s[-1]>40 and nm[0]=='下':c=int(28/.4);ni=[(c,-side)]
    d=np.gradient(L[:,:2],axis=0);d/=np.hypot(*d.T)[:,None];r=np.c_[-d[:,1],d[:,0]];q=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]
    V=np.array([W3(L[i,:2]+r[i]*a,L[i,2]+h) for i in range(n) for a,h in prof]);U=np.array([(s[i],q[j]) for i in range(n) for j in range(m)]);F=[];hole=[]
    for i in range(n-1):
        for j in range(m-1):
            if any(c<=i<c+4 and j==(1 if sd>0 else m-3) for c,sd in ni):hole.append((i,j));continue
            a=i*m+j;F+=[(a,a+m+1,a+1),(a,a+m,a+m+1)]
    nn=np.cross(V[F[0][1]]-V[F[0][0]],V[F[0][2]]-V[F[0][0]]);F=np.array(F);F=F if nn@D3(-r[0])>0 else F[:,::-1];add(nm,'洞壁',V,F,U/2.4,hexs(LIN),smooth=True);col3(V,np.r_[F,F[:,::-1]])
    for c,sd in ni:                    # 避车洞
        i0_,i1_=c,c+4;pa,pb=L[i0_],L[i1_];ra,rb=r[i0_]*sd,r[i1_]*sd
        P=lambda e,o,h:W3((pa if e==0 else pb)[:2]+(ra if e==0 else rb)*(RI+o),(pa if e==0 else pb)[2]+h)
        for Q in([P(0,.8,-.02),P(1,.8,-.02),P(1,.8,2.08),P(0,.8,2.08)],[P(0,0,-.02),P(0,.8,-.02),P(0,.8,2.08),P(0,0,2.08)],[P(1,.8,-.02),P(1,0,-.02),P(1,0,2.08),P(1,.8,2.08)],[P(0,.8,2.08),P(1,.8,2.08),P(1,0,2.08),P(0,0,2.08)],[P(0,0,-.02),P(1,0,-.02),P(1,.8,-.02),P(0,.8,-.02)]):
            ce=(pa+pb)/2;cen=W3(ce[:2]+(ra)*(RI+.35),ce[2]+1);nn=np.cross(Q[1]-Q[0],Q[2]-Q[0]);Fq=[(0,1,2),(0,2,3)] if nn@(cen-Q[0])>0 else [(0,2,1),(0,3,2)];add(nm,'洞壁',Q,Fq,np.array([(0,0),(1.6,0),(1.6,2.1),(0,2.1)])/2.4,hexs(LIN)*.96);quad(*Q)
        dd=D3(d[c+2]);cc=(pa+pb)/2;rr_=D3(ra)
        for e in(-1,1):
            z=-.02
            for k in range(5):bx(nm,'石',W3(cc[:2],cc[2]+z+.21)+rr_*(RI-.02)+dd*e*(.8+.13+.05*(k%2)),dd,up,(.13+.05*(k%2),.205,.06),tone(RIB,.04),.015);z+=.42
        bx(nm,'石',W3(cc[:2],cc[2]+2.08+.15)+rr_*(RI-.02),dd,up,(1.14,.15,.07),tone(RIB,.03),.015)
    # 石圈
    k=2.
    while k<s[-1]-1:
        if not any(abs(k-(c+2)*.4)<1.3 for c,_ in ni):
            LL_,_=seg(L0,np.interp(k-.21,s,L[:,0]),np.interp(k+.21,s,L[:,0]),.42);th2=np.linspace(0,np.pi,19);pr=lambda o:np.r_[[(RI-o,-.05)],np.c_[(RI-o)*np.cos(th2),SPR+(RI-o)*np.sin(th2)],[(-RI+o,-.05)]];a,b=LL_[0],LL_[-1];dd=b[:2]-a[:2];dd/=np.hypot(*dd);rr_=np.array([-dd[1],dd[0]])
            Q=[np.array([W3(z_[:2]+rr_*x_,z_[2]+h_) for x_,h_ in pr(o)]) for z_,o in((a,-.01),(a+np.r_[dd*.02,0],.075),(b-np.r_[dd*.02,0],.075),(b,-.01))];mm=len(Q[0]);V=np.concatenate(Q);F=[]
            for j in range(3):
                for i in range(mm-1):a_=j*mm+i;F+=[(a_,a_+mm+1,a_+1),(a_,a_+mm,a_+mm+1)]
            F=np.array(F);h=3*(mm-1);nn=np.cross(V[F[h//1][1]]-V[F[h][0]],V[F[h][2]]-V[F[h][0]]);ctr=W3((a[:2]+b[:2])/2,a[2]+SPR-1);F=F if nn@(ctr-V[F[h][0]])>0 else F[:,::-1];U=np.array([(j*.3,i*.3) for j in range(4) for i in range(mm)]);add(nm,'石',V,F,U,tone(RIB,.02))
        k+=4.
    # 地面、走道、水沟盖板
    LF_,_=seg(L0,xa-(TH+.35 if nm[0]=='下' else 0),xb+TH+.35,.5);sweep(nm,'混凝土',LF_,[(-RI,G0+.045),(RI,G0+.045)],hexs('#9d968a'),uv=(2,2));col3(mk.OB[(nm,'混凝土')][-1][0],np.arange(len(mk.OB[(nm,'混凝土')][-1][0])).reshape(-1,3))
    L1,s1=seg(L0,xa-TH*1.0,xb+TH*1.0,1.);jr=np.random.default_rng(9)
    for i in range(len(L1)-1):
        a,b=L1[i],L1[i+1];c=(a+b)/2;dd,rr_=frame(L1,i);h=np.hypot(*(b-a)[:2])/2-.006
        for e,w0,w1,zt_,t_ in((side,2.02,2.56,-.34,.08),(-side,1.98,2.585,-.02,.09)):
            bx(nm,'混凝土',W3(c[:2]+rr_*e*(w0+w1)/2,c[2]+zt_-t_/2),D3(dd,(b-a)[2]/np.hypot(*(b-a)[:2])),up,(h,t_/2,(w1-w0)/2),tone(CON,.03,jr),.012)
            bx(nm,'混凝土',W3(c[:2]+rr_*e*(w0+.06),c[2]+(zt_-t_+G0)/2),D3(dd,(b-a)[2]/np.hypot(*(b-a)[:2])),up,(h+.006,(zt_-t_-G0)/2,.06),tone('#a8a297',.02,jr),.005)
            if e==side:bx(nm,'铁',W3(c[:2]+rr_*e*(w0+w1)/2,c[2]+zt_+.001),D3(dd),up,(.10,.003,.02),hexs(WIRE),0)
    for i,sg_ in((0,-1),(len(L1)-1,1)):          # 走道和水沟盖板的两头封住
        dd,rr_=frame(L1,i);e=-side;bx(nm,'混凝土',W3(L1[i,:2]+rr_*e*2.283+dd*sg_*.0,L1[i,2]+(G0-.02)/2-.012),D3(dd),up,(.09,(-.02-G0)/2+.012,.315),tone('#aaa498',.02,jr),.015)
    A_,_=seg(L0,xa-TH,xb+TH,1.)
    for e,w0,zt_ in((-side,1.98,-.02),(side,2.02,-.34)):
        for i in range(len(A_)-1):dd,rr_=frame(A_,i);o=rr_*e;quad(W3(A_[i,:2]+o*w0,A_[i,2]+zt_),W3(A_[i+1,:2]+o*w0,A_[i+1,2]+zt_),W3(A_[i+1,:2]+o*RI,A_[i+1,2]+zt_),W3(A_[i,:2]+o*RI,A_[i,2]+zt_))
    # 电缆：挂在走道那边的墙上
    for kk,(h,rd) in enumerate(((2.42,.030),(2.60,.022),(2.74,.022))):
        P=[]
        for i in range(0,n,2):
            t=(s[i]%4.)/4;P.append(W3(L[i,:2]-r[i]*side*(RI-.10-.012*kk),L[i,2]+h-.05*(4*t*(1-t))))
        tube(nm,'铁',P,rd,hexs(WIRE)*(1+.25*kk),6)
    for k in np.arange(0.,s[-1],4.):i=int(round(k/.4));bx(nm,'铁',W3(L[i,:2]-r[i]*side*(RI-.07),L[i,2]+2.58),D3(d[i]),up,(.025,.22,.08),hexs(DARK),.006)
    for i,sg in((0,1),(((n-1)//2)*2,-1)):bx(nm,'铁',W3(L[i,:2]-r[i]*side*(RI-.09)+d[i][:2]*sg*(.06 if i or nm[0]=='环' else .0),L[i,2]+2.58),D3(d[i]),up,(.15,.25,.10),hexs(DARK),.012)          # 电缆两头的接线盒
    # 灯
    k=5. if nm[0]=='下' else 7.;e=side
    while k<s[-1]-2:
        i=int(round(k/.4));rr_=D3(r[i]*e);dd=D3(d[i]);c=W3(L[i,:2],L[i,2]+2.95)+rr_*(RI-.02)
        bx(nm,'铁',c,dd,up,(.09,.17,.02),hexs(DARK),.008);bar(nm,'铁',c+up*.10,c-rr_*.20+up*.10,.035,.035,hexs(DARK),.006);g=c-rr_*.20-up*.04
        tube(nm,'铁',[g+up*.10,g+up*.13,g+up*.155,g+up*.17],[.085,.085,.05,.02],hexs(DARK),12);tube(nm,'灯罩',[g-up*.13,g-up*.115,g+up*.085,g+up*.10],[.045,.062,.062,.055],hexs('#ffe0ac'),12);tube(nm,'铁',[g-up*.15,g-up*.13],[.05,.07],hexs(DARK),12)
        for a_ in np.linspace(0,2*np.pi,4,endpoint=False):o=(dd*np.cos(a_)+rr_*np.sin(a_))*.072;tube(nm,'铁',[g+o+up*.11,g+o-up*.14],.006,hexs(DARK),5)
        LAMPS.append(dict(线=nm,在洞里多远=round(float(k),1),位置=[round(float(v),3) for v in g+np.array([OX,0,OZ])],朝=[round(float(-v),3) for v in rr_]));k+=10.;e=-e
    # 接触线的吊架
    for k in np.arange(4.,s[-1]-1,12.):
        i=int(round(k/.4));c=W3(L[i,:2],L[i,2]);tube(nm,'铁',[c+up*(SPR+RI),c+up*6.02],.03,hexs(POLE),8);tube(nm,'瓷',[c+up*6.02,c+up*5.98,c+up*5.94,c+up*5.90,c+up*5.86,c+up*5.82],[.035,.07,.04,.07,.04,.03],hexs('#e7e2d6'),10,);rr_=D3(r[i]);tube(nm,'铁',[c+up*5.82,c+up*5.55+rr_*.05,c+up*5.13],.014,hexs(POLE),6)
    # 只投影子的外壳
    pr=np.r_[[(RI+.4,G0-.2)],np.c_[(RI+.4)*np.cos(th[::4]),SPR+(RI+.4)*np.sin(th[::4])],[(-RI-.4,G0-.2)]];L2,_=seg(L0,xa-.3,xb+.3,2.);V=sweep('挡光壳','影',L2,pr,(0,0,0));V=sweep('挡光壳','影',L2,pr,(0,0,0),flip=True)
    GL.append((nm,L0,xa,xb,side))
# ================= 轨道
TR_=[('下行线',S),('环线',R),('岔线',A)]
PX=dict(下行线=(PX0-1,25100.),环线=(24986.,PX1+1),岔线=(PX0-1,24989.))
def off(P,T):        # P 点到轨道 T 的横向偏移、最近点
    d=((P[:,None]-T[None,:,:2])**2).sum(2);i=d.argmin(1);i=np.clip(i,1,len(T)-2);t=T[i+1,:2]-T[i-1,:2];t/=np.hypot(*t.T)[:,None];v=P-T[i,:2];return v[:,0]*-t[:,1]+v[:,1]*t[:,0],np.abs((v*t).sum(1))<.6,i
inb=lambda nm,x:(nm=='下行线' and W.c[0]-.9<x<pe[0]+.9) or (nm=='环线' and x<tR+.9)
jr=np.random.default_rng(3)
OTH=dict(下行线=[R,A],环线=[S],岔线=[S]);PRIM=dict(下行线=[False,True],环线=[True],岔线=[False])       # 跟哪条并，自己是不是主线
for nm,T in TR_:
    L,s=seg(T,*PX[nm],.5);o3='轨道_'+nm
    if nm=='岔线':pass
    # 道砟：断面按两边砌出来，外面边上散一点
    k=np.ones(len(L),bool)
    sweep(o3,'道砟',L,[(-1.9,-.60),(-1.62,-.34),(-1.42,-.235),(0,-.215),(1.42,-.235),(1.62,-.34),(1.9,-.60)],hexs(BAL),uv=(1.6,1.6),smooth=True)
    for Tr in((-.72),(.72)):
        d=np.gradient(L[:,:2],axis=0);d/=np.hypot(*d.T)[:,None];r=np.c_[-d[:,1],d[:,0]];Lf,sf=seg(T,*PX[nm],.1);df=np.gradient(Lf[:,:2],axis=0);df/=np.hypot(*df.T)[:,None];rf=np.c_[-df[:,1],df[:,0]];P=Lf[:,:2]+rf*Tr;keep=np.ones(len(Lf),bool)
        for O,pm in zip(OTH[nm],PRIM[nm]):
            f,near,_=off(P,O);g=np.abs(f)-.72;bad=near&(g>-.115)&(g<.045)
            if pm:                     # 主线：只在辙叉的地方断开
                e=np.diff(np.r_[0,bad.astype(int),0]);
                for a,b in zip(np.where(e>0)[0],np.where(e<0)[0]):
                    if (b-a)*.1>2.2:bad[a:b]=False
                bad&=(g<-.03)
            keep&=~bad
        e=np.diff(np.r_[0,keep.astype(int),0])
        for a,b in zip(np.where(e>0)[0],np.where(e<0)[0]):
            if b-a<3:continue
            ix=np.unique(np.r_[np.arange(a,b,8),b-1]);q=np.c_[P[ix],Lf[ix,2]];hp=[(-.036,-.012),(-.036,-.045),(-.010,-.06),(-.010,-.145),(-.07,-.158),(-.07,-.17),(.07,-.17),(.07,-.158),(.010,-.145),(.010,-.06),(.036,-.045),(.036,-.012)]
            dq=np.gradient(q[:,:2],axis=0) if len(q)>1 else None
            sweep(o3,'钢轨',q,hp[::-1],hexs(RS));sweep(o3,'轨面',q,[(-.036,-.012),(-.024,0.),(.024,0),(.036,-.012)],hexs(RT))
            for z_,i_ in((ix[0],0),(ix[-1],-1)):
                c=W3(P[z_],Lf[z_,2]);rr_=D3(rf[z_]);V=[c+rr_*x_+up*h_ for x_,h_ in((-.036,-.045),(.036,-.045),(.036,-.012),(.024,0),(-.024,0),(-.036,-.012),(-.01,-.16),(.01,-.16))];add(o3,'钢轨',V,[(0,1,2),(0,2,3),(0,3,4),(0,4,5),(6,7,1),(6,1,0),(2,1,0),(3,2,0),(4,3,0),(5,4,0),(1,7,6),(0,1,6)],None,hexs(RS))
    # 枕木
    k=.3
    while k<s[-1]:
        x=np.interp(k,s,L[:,0]);c=np.array([x,np.interp(k,s,L[:,1]),np.interp(k,s,L[:,2])]);i=min(int(k/.5),len(L)-1);dd,rr_=frame(L,i);lo,hi=-1.3,1.3;skip=False
        for O,pm in zip(OTH[nm],PRIM[nm]):
            f,near,_=off(c[None,:2],O);f=-f[0]
            if near[0] and abs(f)<2.72:
                if pm:lo,hi=min(lo,f-1.3),max(hi,f+1.3)
                else:skip=True
        if not skip:
            inn=inb(nm,x);cc=W3(c[:2]+rr_*(lo+hi)/2,c[2]-.17-.105)+(0 if inn else D3(rr_)*jr.normal(0,.012));a_=0 if inn else jr.normal(0,.006);dv=rr_*np.cos(a_)+dd*np.sin(a_);bx(o3,'混凝土' if inn else '枕木',cc,D3(dv),up,((hi-lo)/2,.105,.125),tone(CON if inn else WOOD,.03 if inn else .07,jr),.014)
            for O_,f0 in [(None,0.)]:
                for q in(-.72,.72):
                    b_=W3(c[:2]+rr_*q,c[2]-.166);bx(o3,'钢轨',b_,D3(rr_),up,(.16,.006,.085),hexs(RS)*.95,.003)
                    for e in(-1,1):bx(o3,'钢轨',b_+D3(rr_)*e*.095+up*.014,D3(rr_),up,(.035,.012,.03),hexs(RS)*1.1,.004)
        k+=.75
    # 道砟上面的小石子（重复件）
    area=(s[-1])*3.7
    for _ in range(int(area*11)):
        k=jr.uniform(0,s[-1]);x=jr.uniform(-1.95,1.95);a_=abs(x);h=-.225 if a_<1.42 else np.interp(a_,[1.42,1.62,1.95],[-.235,-.34,-.60]);i=min(int(k/.5),len(L)-1);_,rr_=frame(L,i);p=np.array([np.interp(k,s,L[:,0]),np.interp(k,s,L[:,1])])+rr_*x
        if nm!='下行线' and abs(off(p[None],S)[0][0])<1.4 and off(p[None],S)[1][0]:continue
        INST.append((0,p[0]-OX,np.interp(k,s,L[:,2])+h+.005,p[1]-OZ,jr.uniform(0,6.28),jr.uniform(.030,.062),jr.uniform(.55,.9),*tone(BAL,.09,jr)))
# ================= 扳道器
q_,dq=at(S,24984.);c=W3(q_[:2]-np.array([-dq[1],dq[0]])*2.55,q_[2]-BED);bx('扳道器','铁',c+up*.10,D3(dq),up,(.72,.10,.36),hexs(CON),.02);bx('扳道器','铁',c+up*.42,D3(dq),up,(.60,.22,.27),hexs('#d2b04a'),.03);bx('扳道器','铁',c+up*.66,D3(dq),up,(.63,.02,.30),hexs('#b8963a'),.01)
for h in(-.15,.15):tube('扳道器','铁',[c+up*.25+D3(dq)*h,c+up*.2+D3(dq)*h+D3([-dq[1],dq[0]])*1.75],.016,hexs(DARK),6)
exec(open('/tmp/tn/mk/mod2.py').read())
