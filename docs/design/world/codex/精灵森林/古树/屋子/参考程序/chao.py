# 古树表面近景：凹处的边就是屋子的边。树皮是一张起伏的面，屋子的前墙、门、窗跟着凹处的轮廓走
import os
os.environ.setdefault('CAMS','/tmp/t/cams_ao.json')
exec(open('/tmp/t/chxin.py').read().split('def things(E):')[0].replace("/tmp/t/xin.json","/tmp/t/ao.json").replace("for i in range(a+3,b-2,9):p=W(","for i in (range(a+3,b-2,9) if not s.get('编底') else ()):p=W("))
from shapely.geometry import Polygon,LineString,Point,box
from shapely import contains_xy,distance,points
from scipy.ndimage import gaussian_filter
_m9=MATS
def MATS(E):
    _m9(E);m=E['mat']
    for h in HO['屋']+HO['枝上的屋']:[m('nw'+c[1:],c,var=.04) for c in h['墙']];[m('nl'+c[1:],c,var=.03) for c in h['叶']]
    for i,c in enumerate(['#8c7657','#7f694c','#9a8463','#63503b','#756047','#a89270']):m('bb%d'%i,c,var=.035)
    m('drk','#3b2f26',var=.02);m('dkw2','#5d4632',var=.03);m('nlc9b45a','#c9b45a',var=.03);[m('dim%d'%i,c,var=.02) for i,c in enumerate(('#8a8a5c','#6f7d5c','#a89a62'))];[m('gloG%d'%i,c,em=e) for i,(c,e) in enumerate((('#ffe9b4',1.),('#ffd483',1.),('#e6e69a',1.),('#f9c56f',1.)))];m('mo0','#6f9a4a',var=.05);m('mo1','#86ad55',var=.05);m('mo2','#557f42',var=.05)
sm=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
SX=HO['股']
def base(x,z):
    y=np.full(np.shape(x),14.);s=np.zeros(np.shape(x));K=np.zeros(np.shape(x))
    for k,(c,r,d,sl) in enumerate(SX):
        cc=c+sl*(z-8)+1.9*np.sin(z*.11+k*1.9)+.5*np.sin(z*.31+k);rr=r*(1+.09*np.sin(z*.15+k*2.3)+.00022*np.maximum(6-z,0)**3);u=(x-cc)/rr;yy=np.where(abs(u)<1,d-rr*np.sqrt(np.maximum(1-u*u,0))*.72,14.);b=yy<y;y=np.where(b,yy,y);s=np.where(b,x-cc,s);K=np.where(b,k,K)
    return y,s,K

def smooth_out(P,n=10):
    return np.array(curve([(x,0,z) for x,z in P]+[(P[0][0],0,P[0][1])],n))[:-1][:,[0,2]]
def seam(k,z):            # 第 k 股和第 k+1 股中间最深的地方
    x=np.arange(SX[k][0]-6+SX[k][3]*(z-8),SX[k+1][0]+6+SX[k+1][3]*(z-8),.1);y,_,K=base(x,np.full(len(x),float(z)));i=np.where((K[:-1]==k)&(K[1:]==k+1))[0];return x[i[0]] if len(i) else x[np.argmax(y)]
def valley(X,Z,Y,lw):     # 只往里凹：离边越近越慢慢弯进去，没有凸出来的边
    for h in HO['屋']+HO['凹']:
        pt=points(X,Z);d=distance(pt,h['O'].exterior);d=np.where(contains_xy(h['O'],X,Z),d,-d);h['d']=d;ro=h.get('缓',1.5)*np.clip(1+.35*lw+.3*np.sin(X*.6+Z*.5+h['号']),.45,1.8);Y=Y+h['深']*sm((d+ro)/(ro+h.get('收',1.5)))
    return Y
def prep():
    for h in HO['凹']:h['O']=Polygon(smooth_out(h['边'],8)).buffer(0)
    for h in HO['屋']:
        fz=h['z']
        if h['类']=='缝':L=[[seam(h['股'],z)-l,z] for z,l,r in h['宽窄']]+[[seam(h['股'],z)+r,z] for z,l,r in h['宽窄'][::-1]]
        else:L=h['边']
        h['O']=Polygon(smooth_out(L,8)).buffer(0)
    import contourpy
    x0,x1,z0,z1=HO['范围'];xs=np.arange(x0,x1,.15);zs=np.arange(z0,z1,.15);X,Z=np.meshgrid(xs,zs);y,_,_=base(X,Z);y=gaussian_filter(y,1.4);R=np.random.default_rng(4);lw=gaussian_filter(R.normal(size=X.shape),(21,6));lw/=lw.std();Y=valley(X,Z,y,lw*0)
    for h in HO['屋']:
        o=np.array(h['O'].exterior.coords);yy,_,_=base(o[:,0],o[:,1]);h['yh']=float(np.percentile(yy,30));h['yw']=h['yh']+h['墙退'];fz=h['z'];C=contourpy.contour_generator(xs,zs,Y).lines(h['yw']);q=[Polygon(c) for c in C if len(c)>8 and np.allclose(c[0],c[-1])];c=h['O'].centroid;q=[p.buffer(0) for p in q if p.buffer(1).contains(c)]
        B=(q[0] if q else h['O']).intersection(box(-99,fz,99,h.get('顶',99))).intersection(h['O'].buffer(1.2));B=max(getattr(B,'geoms',[B]),key=lambda g:g.area);h['P']=B.buffer(-.1).buffer(.1);print('屋',h['号'],[round(v,1) for v in h['P'].bounds],'面',round(h['yh'],1),'墙',round(h['yw'],1),len(q))
prep()
def surf(xs,zs):
    X,Z=np.meshgrid(xs,zs);y,s,K=base(X,Z);y=gaussian_filter(y,1.8);R=np.random.default_rng(4)
    lw=gaussian_filter(R.normal(size=X.shape),(26,7));lw/=lw.std();lw2=gaussian_filter(R.normal(size=X.shape),(50,2.2));lw2/=lw2.std()
    for h in HO['屋']:
        if h['类']!='洞':continue
        P=h['O'];d=distance(points(X,Z),P.exterior);d=np.where(contains_xy(P,X,Z),d,-d);bx=P.bounds;hw=(bx[2]-bx[0])*.42;c=P.centroid;ax=c.x+.12*(Z-c.y);vt=np.clip(1-np.maximum(np.maximum(Z-bx[3],bx[1]-Z),0)/7,0,1);s=s-np.sign(X-ax)*hw*np.exp(-np.clip(-d,0,None)/(hw*.9+1))*vt*np.tanh(abs(X-ax)/1.2)
    f=1-abs(np.sin(s*1.05+.7*lw+K*1.7+.10*Z));g=1-abs(np.sin(s*3.1+1.3*lw+K));gr=.62*f**2.2+.26*g**2.5+.12*lw2
    Y=valley(X,Z,y+gr*.6,lw);mn=np.full(X.shape,99.)
    for h in HO['屋']:gr=np.where(h['d']>-.6,gr*.6+.12,gr)
    return X,Z,Y,gr,lw,mn
def bark_wall(E):
    from scipy.ndimage import zoom
    from PIL import Image
    face=E['face'];st=.12;x0,x1,z0,z1=HO['范围'];xs=np.arange(x0,x1,st);zs=np.arange(z0,z1,st);X,Z,Y,gr,lw,mn=surf(xs,zs);R=np.random.default_rng(1);E['Y']=lambda x,z:float(Y[int(np.clip((z-z0)/st,0,len(zs)-1)),int(np.clip((x-x0)/st,0,len(xs)-1))])
    # 树皮的颜色画成一张图：沟深、背浅，顺着木头的细丝，朝上的地方长苔
    k=5;up=lambda A:zoom(A,k,order=1);G=up(gr);nz=up(gaussian_filter(np.gradient(Y,axis=0)/st,1.2));h_,w_=G.shape;nx=up(gaussian_filter(np.gradient(Y,axis=1)/st,1));fb=gaussian_filter(R.normal(size=(h_,w_)),(34,1.3));fb/=fb.std();fb2=gaussian_filter(R.normal(size=(h_,w_)),(70,4));fb2/=fb2.std();ms=gaussian_filter(R.normal(size=(h_,w_)),(26,20));ms/=ms.std();ml=gaussian_filter(R.normal(size=(h_,w_)),(3,3.5));ml/=ml.std();mm=up(mn)
    H=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float);t=np.clip(G+.05*fb+.07*fb2,0,1.1);ramp=[(-.1,'#b39a75'),(.10,'#a68c68'),(.13,'#97805d'),(.36,'#8e7655'),(.41,'#7b6448'),(.62,'#725c42'),(.68,'#58463a'),(1.2,'#47382f')]
    C=np.stack([np.interp(t,[a for a,_ in ramp],[H(c)[q] for _,c in ramp]) for q in range(3)],-1);C*=(1+.035*fb+.03*up(lw))[...,None]
    inn=np.zeros(X.shape);hole=np.zeros(X.shape)
    VD=np.full(X.shape,-9.)
    for h in HO['屋']+HO['凹']:VD=np.maximum(VD,np.where(Z<h['z']+.5,h['d'],-9))
    I=up(hole);C=C*(1-sm((I-.02)/.2)[...,None])+H('#4a3a2e')*sm((I-.02)/.2)[...,None]
    q=nz+.42*ms+.16*ml+.35*(mm<1.7)*sm((1.7-mm)/1.);mk=sm((q-.80)/.10)*(I<.05)*(1-sm((up(VD)+1.6)/.5));mc=np.stack([np.interp(ml+.9*ms,[-1.2,-1,.4,.6,1.8,2],[H(c)[e] for c in('#5d8a45','#5d8a45','#78a34f','#78a34f','#97b95c','#97b95c')]) for e in range(3)],-1);C=C*(1-mk[...,None])+mc*mk[...,None]
    Image.fromarray(np.clip(C,0,255).astype('uint8')[::-1]).save('/tmp/t/_aopi.png',compress_level=1);E['mat']('barkimg','#8a7454','img',c2='/tmp/t/_aopi.png',rough=.9)
    a,b=X.shape;uv=lambda i,j:(j/(b-1),i/(a-1));P=[[(X[i,j],Y[i,j],Z0+Z[i,j]) for j in range(b)] for i in range(a)];dead=np.zeros(X.shape,bool)
    for i in range(a-1):
        for j in range(b-1):
            if dead[i,j] or Y[i,j]>13.6 and Y[i,j+1]>13.6:continue
            face('barkimg',[P[i][j],P[i][j+1],P[i+1][j+1],P[i+1][j]],[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)],True)
def vtube(E,m,P,r,n=6):tube(E,m,P,r,n)

def poly(g):return [q for q in (getattr(g,'geoms',None) or [g]) if q.geom_type=='Polygon' and q.area>2e-3]
def thatch(E,V,x0,x1,zb,zf,dp,cols,R,sag=.25,post=0):     # 斜的叶瓦顶：后面高前面低，一片压一片，下面看得到枝条
    S=lambda x,t,o=0:V(x,zb+(zf-zb)*t+sag*(t*t-t)-.18*math.sin(math.pi*(x-x0)/(x1-x0))+o,dp*t+.0)
    for x in np.arange(x0+.2,x1,.75):x+=R.uniform(-.1,.1);tube(E,'bk1',[S(x,0,-.12),S(x,.5,-.12),S(x+.05,1.06,-.14)],[.06,.05,.04],5)
    n=max(3,int(dp/.42))
    tube(E,'bk0',[S(x,.93,-.2) for x in np.linspace(x0-.1,x1+.1,7)],.07,5)
    for i in range(12):a,b=x0+(x1-x0)*i/12,x0+(x1-x0)*(i+1)/12;two(E,'bk1',[S(a,0,-.06),S(b,0,-.06),S(b,.98,-.06),S(a,.98,-.06)])
    for r in range(n,-1,-1):
        x=x0-.25+R.uniform(0,.3)
        while x<x1+.1:
            w=R.uniform(.38,.62);t0=(r-.55)/n;t1=min(1.12,(r+.75+R.uniform(-.1,.25))/n);c=cols[R.randrange(3)] if R.random()<.9 else 'nlc9b45a';u=x+w/2+R.uniform(-.05,.05);o=.03+.035*(n-r)*.4+R.uniform(0,.03);k=.06
            m0,m1,m2=S(u,max(t0,0),o+k),S(u,(max(t0,0)+t1)/2,o+k),S(u,t1,o-.02)
            for e in(-1,1):two(E,c if e<0 else c,[m0,S(u+e*w*.55,max(t0,0),o),S(u+e*w*.62,(max(t0,0)+t1)/2,o-.02),m1]);two(E,c,[m1,S(u+e*w*.62,(max(t0,0)+t1)/2,o-.02),m2])
            x+=w*.82
def simple_door(E,V,x,fz,w,ht,R,op=0):     # 一扇木片拼的门，两根直枝做门柱，上面横一根
    n=5;bw=w/n
    for i in range(n):a=x-w/2+i*bw;two(E,'dkw' if i%2 else 'dkw2',[V(a+.01,fz+.04,.05),V(a+bw-.01,fz+.04,.05),V(a+bw-.01,fz+ht,.05),V(a+.01,fz+ht,.05)])
    for z in(.35,ht-.4):tube(E,'bk1',[V(x-w/2+.05,fz+z,.09),V(x+w/2-.05,fz+z+R.uniform(-.05,.05),.09)],.045,5)
    q=[(x-.17,fz+1.35),(x+.19,fz+1.33),(x+.17,fz+1.74),(x-.18,fz+1.72)];two(E,'gloW',[V(*p,.075) for p in q]);tube(E,'bk1',[V(*p,.085) for p in q+q[:1]],.025,4);E['ball']('wv0',V(x+w*.36,fz+1.0,.12),.05,1,6)
def front(E,h):           # 精灵自己搭的前墙：先立柱子、横梁，中间再编、再装窗和门；两头插进树皮里
    sd=h['号'];R=random.Random(sd*13);P=h['P'];yw=h['yw'];fz=h['z'];bo='bk%d'%(sd%2);wc=['nw'+c[1:] for c in h['墙']];cols=['nl'+c[1:] for c in h['叶']];V=lambda x,z,o=0:(x,yw-o,Z0+z);BP=P.buffer(.7);x0,z0,x1,z1=BP.bounds
    zz=fz;L=h['层'];h['口']=[]
    for f,F in enumerate(L):
        H=F['高'];top=zz+H if f<len(L)-1 else z1+.3;row=P.intersection(box(-99,zz,99,min(top,z1)));a,_,b,_=row.bounds;w=np.array(F.get('宽',[1]*len(F['格'])),float);X=a+(b-a)*np.r_[0,np.cumsum(w)/w.sum()];ph=min(top,z1)-zz
        for i,kd in enumerate(F['格']):
            pa,pb=X[i]-(.7 if i==0 else 0),X[i+1]+(.7 if i==len(F['格'])-1 else 0);C=box(pa,zz-.1,pb,top).intersection(BP);op=None;cx=(X[i]+X[i+1])/2;wd=X[i+1]-X[i]-.16
            if kd in'窗小宽':
                lo,hi={'窗':(.85,2.15),'小':(1.15,1.95),'宽':(.6,2.2)}[kd];hw=min(wd/2,{'窗':.75,'小':.42,'宽':2}[kd]);j=lambda:R.uniform(-.05,.05);q=[(cx-hw+j(),zz+lo+j()),(cx+hw+j(),zz+lo+j()),(cx+hw+j(),zz+hi+j()),(cx-hw+j(),zz+hi+j())]
                op=Polygon(q).intersection(P.buffer(-.12));op=op if op.geom_type=='Polygon' and op.area>.15 else None
            if kd=='门':dw=min(1.15,wd);h['口'].append(cx);op=box(cx-dw/2,zz-.2,cx+dw/2,zz+2.2)
            if kd=='开':op=box(X[i]+.05,zz-.2,X[i+1]-.05,zz+2.35).intersection(P)
            S=C.difference(op) if op is not None else C;x_,z_,X_,Z_=S.bounds
            if kd=='开':pass
            m=F.get('料','编')
            if m=='编':
                for r in range(int((Z_-z_)/.2)+1):          # 细枝一根根横着编过去，压一根挑一根
                    zc=z_+r*.2
                    for c in range(int((X_-x_)/.42)+2):
                        q=box(x_+(c-.5)*.42,zc,x_+(c+.5)*.42,zc+.2).intersection(S);o=.05*((r+c)%2)
                        for g in poly(q):two(E,wc[(r+c)%2 if R.random()<.85 else 0],[V(*p,o) for p in list(g.exterior.coords)[:-1]])
            else:
                x=x_
                while x<X_:
                    w_=R.uniform(.18,.38);q=box(x,z_,x+w_-.015,Z_).intersection(S);o=.05*R.random()
                    for g in poly(q):two(E,wc[R.random()<.4],[V(*p,o) for p in list(g.exterior.coords)[:-1]])
                    x+=w_
            if kd in'窗小宽' and op is not None:
                bx=op.bounds;n=max(1,round((bx[2]-bx[0])/.5));lit=R.random()<F.get('亮',.5);two(E,'gloG%d'%(sd%4) if lit else 'dim%d'%(sd%3),[V(*p,-.02) for p in list(op.exterior.coords)[:-1]]);tube(E,bo,[V(*p,.07) for p in op.exterior.coords],.055,5)
                for k in range(1,n):x=bx[0]+(bx[2]-bx[0])*k/n;tube(E,'bk1',[V(x+R.uniform(-.03,.03),bx[1],.03),V(x+R.uniform(-.04,.04),bx[3],.03)],.026,4)
                z=bx[1]+(bx[3]-bx[1])*R.uniform(.55,.7);tube(E,'bk1',[V(bx[0],z,.03),V(bx[2],z+R.uniform(-.04,.04),.03)],.024,4)
                if kd!='小' and R.random()<.75:         # 窗台上的一排小盆草
                    two(E,'wv1',[V(bx[0]-.1,bx[1]-.06,.05),V(bx[2]+.1,bx[1]-.06,.05),V(bx[2]+.1,bx[1]-.06,.36),V(bx[0]-.1,bx[1]-.06,.36)]);[jing.fern(E,*V(u,bx[1]-.05,.22),R.uniform(.22,.38),int(u*9),True) for u in np.arange(bx[0],bx[2],.42) if R.random()<.8]
                if R.random()<.5 and not kd=='宽':       # 往旁边开着的木窗板
                    e=R.choice((-1,1));xx=bx[0]-.04 if e<0 else bx[2]+.04;two(E,'dkw',[V(xx,bx[1],.1),V(xx+e*.36,bx[1],.42),V(xx+e*.36,bx[3],.42),V(xx,bx[3],.1)])
            if kd=='门':
                simple_door(E,V,cx,zz,dw-.1,2.1,R);tube(E,bo,[V(cx-dw/2-.25,zz+2.22,.1),V(cx,zz+2.26,.12),V(cx+dw/2+.3,zz+2.2,.1)],[.10,.09,.07],6)
                [tube(E,bo,[V(cx+e*dw/2,zz-.1,.09),V(cx+e*dw/2+R.uniform(-.04,.04),zz+1.2,.1),V(cx+e*dw/2,zz+2.3,.09)],[.1,.085,.075],6) for e in(-1,1)]
                if F.get('门檐',1):thatch(E,V,cx-dw/2-.45,cx+dw/2+.45,zz+2.95,zz+2.42,1.0,cols,R,.12);[tube(E,'bk1',[V(cx+e*(dw/2+.3),zz+1.9,.08),V(cx+e*(dw/2+.32),zz+2.4,.85)],.04,5) for e in(-1,1)]
            if kd=='开':                   # 店：柜台后面看得到架子
                A,B=X[i]+.1,X[i+1]-.1;two(E,'drk',[V(A-.3,zz,-.35),V(B+.3,zz,-.35),V(B+.3,zz+2.6,-.35),V(A-.3,zz+2.6,-.35)]);two(E,'gloG3',[V(A,zz+2.0,-.33),V(B,zz+2.0,-.33),V(B,zz+2.3,-.33),V(A,zz+2.3,-.33)])
                for z in(1.05,1.6):
                    two(E,'wv0',[V(A,zz+z,-.3),V(B,zz+z,-.3),V(B,zz+z,.0),V(A,zz+z,.0)])
                    for k,x in enumerate(np.arange(A+.2,B,.34)):good(E,h['货'][k%len(h['货'])],V(x,zz+z+.02,-.1),R,k)
                two(E,'wv1',[V(A,zz+.92,.1),V(B,zz+.92,.1),V(B,zz+.92,.62),V(A,zz+.92,.62)]);u=A
                while u<B-.05:w_=min(R.uniform(.2,.34),B-u);two(E,wc[R.random()<.5],[V(u,zz,.56),V(u+w_-.02,zz,.56),V(u+w_-.02,zz+.9,.56),V(u,zz+.9,.56)]);u+=w_
                tube(E,bo,[V(A-.1,zz+.95,.62),V(B+.1,zz+.93,.62)],.06,5)
                for k,x in enumerate(np.arange(A+.25,B,.42)):good(E,h['货'][(k//2+1)%len(h['货'])],V(x,zz+.94,.36),R,k+9)
        for x in X[1:-1]:        # 柱子
            g=LineString([(x,zz-.2),(x,top+.1)]).intersection(BP)
            if g.length>.4:g=max(getattr(g,'geoms',[g]),key=lambda q:q.length);za,zb=g.bounds[1],g.bounds[3];j=R.uniform(-.09,.09);tube(E,bo,[V(x,za,.08),V(x+j,(za+zb)/2,.1),V(x+R.uniform(-.05,.05),zb,.08)],[.13,.115,.095],7,.05,sd)
        if f:g=LineString([(-99,zz),(99,zz)]).intersection(BP);g=max(getattr(g,'geoms',[g]),key=lambda q:q.length);tube(E,bo,[V(g.bounds[0]-.3,zz-.03,.1),V((g.bounds[0]+g.bounds[2])/2,zz+.04,.12),V(g.bounds[2]+.3,zz,.1)],[.15,.14,.12],7,.05,sd)
        if F.get('檐'):q=F['檐'];thatch(E,V,X[q[0]]-.3,X[q[1]]+.3,zz+q[2]+q[4],zz+q[2],q[3],cols,R);[tube(E,'bk1',[V(x,zz+q[2]-.9,.08),V(x,zz+q[2]-.05,q[3]*.8)],.055,5) for x in (X[q[0]],X[q[1]])]
        zz=top
    if h.get('顶'):       # 缝往上还很高：屋子到这里为止，盖一片斜的叶顶，两头塞进树缝
        r=P.intersection(box(-99,h['顶']-.6,99,99)).bounds;thatch(E,V,r[0]-.9,r[2]+.9,h['顶']+1.5,h['顶']-.25,1.9,cols,R,.3)
    for x,z in h['灯']:p=V(x,z,.9);tube(E,'bk1',[V(x,z+.1,.05),V(x,z+.45,.55),p],.03,4);fruit(E,p,.3,.11)
    # 门前的木台：斜撑从树皮里撑出来
    D=h['台'];a,b,dp=D['从'],D['到'],D['深'];fy=lambda x:h['yh']-dp*(1-.55*abs((x-(a+b)/2)/((b-a)/2))**3)*(1+.07*math.sin(x*1.7+sd));x=a
    while x<b:w=R.uniform(.18,.34);y=fy(x+w/2)-R.uniform(-.09,.12);T=[(x,yw+.1,Z0+fz),(x+w-.02,yw+.1,Z0+fz),(x+w-.02,y,Z0+fz),(x,y+R.uniform(-.04,.04),Z0+fz)];lo=[(p,q,r-.1) for p,q,r in T];two(E,'wv%d'%(R.random()<.4),T);two(E,'bk1',lo);two(E,'bk1',[T[2],T[3],lo[3],lo[2]]);x+=w
    tube(E,'bk1',[(x,fy(x)+.3,Z0+fz-.18) for x in np.linspace(a,b,12)],.10,6)
    for x in np.arange(a+.6,b,R.uniform(1.8,2.3)):y=E['Y'](x,fz-2.4);tube(E,'bk0',[(x,fy(x)+.3,Z0+fz-.2),(x+R.uniform(-.1,.1),(fy(x)+y)/2,Z0+fz-1.4),(x+R.uniform(-.2,.2),y+.3,Z0+fz-2.5)],[.09,.1,.11],6)
    x=a+.05;pr=None
    while x<=b+.01:
        if not any(p<x<q for p,q in D.get('口',[])):
            y=fy(x)+.1;l=R.uniform(-.07,.07);tp=(x+l,y,Z0+fz+R.uniform(1.0,1.12));tube(E,'bk1',[(x,y,Z0+fz-.2),(x+l*.3,y,Z0+fz+.5),tp],[.06,.05,.042],5)
            if pr:[tube(E,'bk1' if z else 'vn',[tuple(np.array(pr)-[0,0,z]),tuple(np.array(tp)-[0,0,z+R.uniform(-.06,.06)])],.035,5) for z in(.06,.55)]
            pr=tp
        else:pr=None
        x+=R.uniform(1.0,1.5)
    for k,(x,t) in enumerate(h.get('摆',[])):c=V(x,fz,.5);T=V(x,fz+.4,.5);E['cyl']('wv%d'%(k%2),c,T,.25,10);[good(E,t,(x+.12*math.cos(j*1.3),T[1]+.12*math.sin(j*1.3),T[2]),R,k+j) for j in range(5)]
    for x,z in h.get('洗',[]):         # 晾着的布
        w=2.4;tube(E,'vn',[(x,fy(x)+.2,Z0+z),(x+w/2,fy(x)+.2,Z0+z-.12),(x+w,fy(x)+.2,Z0+z)],.02,4);[two(E,c,[(x+a_,fy(x)+.2,Z0+z-.07),(x+a_+.5,fy(x)+.2,Z0+z-.09),(x+a_+.48,fy(x)+.14,Z0+z-.75),(x+a_+.03,fy(x)+.12,Z0+z-.72)]) for a_,c in((.25,'paper'),(.95,'th3'),(1.6,'nor3'))]
def btube(E,w,k,moss=.72):          # 一根粗根或枝：皮的纹路顺着它走，朝上长苔
    from PIL import Image
    from scipy.interpolate import CubicSpline
    w=np.array(w,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w[:,:3],axis=0),axis=1))];q=CubicSpline(L,w)(np.arange(0,L[-1],.3));m=len(q);n=72;D=np.gradient(q[:,:3],axis=0);D/=np.linalg.norm(D,axis=1)[:,None];R=np.random.default_rng(k+9);a=np.arange(n)*math.tau/n;A=np.array([1.,0,0]) if abs(D[0,0])<.8 else np.array([0,0,1.])
    N=gaussian_filter(R.normal(size=(m,n)),(16,1.6),mode=('nearest','wrap'));N/=N.std();N2=gaussian_filter(R.normal(size=(m,n)),(10,5),mode=('nearest','wrap'));N2/=N2.std();RG=[];U=np.zeros((m,n))
    for i in range(m):
        A=A-D[i]*(A@D[i]);A/=np.linalg.norm(A);B=np.cross(D[i],A);r=max(q[i,3],.1)*(1-.045*np.maximum(N[i],-.6)+.03*N2[i]);v=np.cos(a)[:,None]*A+np.sin(a)[:,None]*B;U[i]=v[:,2];p=q[i,:3]+r[:,None]*v;RG.append([(x-E['OX'],y-E['OY'],z) for x,y,z in p])
    kk=10;up=lambda A_:np.kron(A_,np.ones((kk,kk)));bl=lambda A_:gaussian_filter(up(A_),(kk*.5,kk*.5),mode=('nearest','wrap'));G=bl(N);UU=bl(U);M2=bl(N2);h_,w_=G.shape;fb=gaussian_filter(R.normal(size=(h_,w_)),(22,1.5),mode=('nearest','wrap'));fb/=fb.std();ml=gaussian_filter(R.normal(size=(h_,w_)),(4,4),mode='wrap');ml/=ml.std();H=lambda c:np.array([int(c[i:i+2],16) for i in(1,3,5)],float)
    t=G*.5+.08*fb;C=np.stack([np.interp(t,[-1,-.35,-.28,.35,.45,1.2],[H(c)[e] for c in('#b39a75','#a28863','#917a58','#846d4e','#6b553f','#4d3d31')]) for e in range(3)],-1)*(1+.03*fb)[...,None];mk=sm((UU+.30*M2+.10*ml-moss)/.10);mc=np.stack([np.interp(ml+M2,[-1.2,-1,.5,.7,1.9,2.1],[H(c)[e] for c in('#5d8a45','#5d8a45','#78a34f','#78a34f','#97b95c','#97b95c')]) for e in range(3)],-1);C=C*(1-mk[...,None])+mc*mk[...,None]
    f=f'/tmp/t/_ogen{k}.png';Image.fromarray(np.clip(C,0,255).astype('uint8')[::-1]).save(f,compress_level=1);E['mat'](f'gen{k}','#8a7454','img',c2=f,rough=.9)
    for i in range(m-1):
        for j in range(n):l=(j+1)%n;E['face'](f'gen{k}',[RG[i][j],RG[i][l],RG[i+1][l],RG[i+1][j]],[(j/n,i/(m-1)),((j+1)/n,i/(m-1)),((j+1)/n,(i+1)/(m-1)),(j/n,(i+1)/(m-1))],True)
    rr=random.Random(k)
    for i in range(3,m-2,3):
        j=int(np.argmax([p[2] for p in RG[i]]));p=RG[i][(j+rr.randint(-6,6))%n]
        if k<100 and rr.random()<.45 and q[i,3]>.5:jing.fern(E,p[0],p[1],p[2]-.05,rr.uniform(.4,.9),i+k*50,True)
def ledge(E,L,k):           # 贴着树皮的木台：里面跟着树皮和屋子的墙，外面弯弯的，宽窄不一
    W=np.array(L['线'],float);xs=np.arange(W[0,0],W[-1,0],.27);zt=np.interp(xs,W[:,0],W[:,1]);w=np.interp(xs,W[:,0],W[:,2]);zt=gf(zt,2)
    def inner(x,z):
        for h in HO['屋']:
            P=h['P'].bounds
            if P[0]+.1<x<P[2]-.1 and abs(h['z']-z)<.25:return h['yw']+.1,h['yh']-.7
        y=min(E['Y'](x,z+.1),E['Y'](x,z+.8));return y+.25,y
    I=[inner(x,z) for x,z in zip(xs,zt)];iy=np.array([i[0] for i in I]);rf=gf(np.minimum.accumulate(np.array([i[1] for i in I])[::1])*0+np.array([i[1] for i in I]),6);oy=rf-w-.18*np.sin(xs*.8+k)-.1*np.sin(xs*2.1);n=len(xs)
    for i in range(n-1):
        d=.022*((i*5)%3);T=[(xs[i],iy[i],Z0+zt[i]),(xs[i+1]-.02,iy[i],Z0+zt[i]),(xs[i+1]-.02,oy[i]-d,Z0+zt[i]),(xs[i],oy[i]-d,Z0+zt[i])];lo=[(a,b,c-.12) for a,b,c in T];two(E,'wv%d'%((i*7)%5<2),T);two(E,'bk1',lo);two(E,'bk1',[T[2],T[3],lo[3],lo[2]])
    tube(E,'bk1',[(x,y+.05,Z0+z-.1) for x,y,z in zip(xs,oy,zt)],[.12+.03*math.sin(i*.4) for i in range(n)],7)
    R=random.Random(k);j=0;pr=None
    while j<n:
        x,y,z=xs[j],oy[j]+.07,Z0+zt[j];hh=1.08+R.uniform(-.04,.05);tube(E,'bk1',[(x,y,z-.1),(x+R.uniform(-.06,.06),y,z+.5),(x+R.uniform(-.05,.05),y,z+hh)],[.06,.045,.04],5)
        if pr is not None:
            for h_,r_ in((1.06,.05),(.55,.026)):tube(E,'vn',[(xs[i],oy[i]+.07,Z0+zt[i]+h_-.05*math.sin(math.pi*(i-pr)/(j-pr))) for i in range(pr,j+1)],r_,5)
            if R.random()<.22:m_=(pr+j)//2;[petal(E,'lv%d'%(q%3),(xs[m_]+.12*q,oy[m_]+.05,Z0+zt[m_]+1.02),R.uniform(-2.4,-.6),0,0,.3,-.25,.14,.2,3) for q in range(-2,3)]
        pr=j;j+=R.choice((4,5,5,6))
    for x in np.arange(xs[0]+2,xs[-1],2.6):
        i=int((x-xs[0])/.27);x=xs[i]+R.uniform(-.3,.3);tube(E,'bb1',curve([(x,oy[i]+.3,Z0+zt[i]-.12),(x+.15,(oy[i]+iy[i])/2,Z0+zt[i]-1.1),(x-.1,iy[i]+.6,Z0+zt[i]-2.6)],4),[.11+.022*q for q in range(9)],7,.06,x)
    for x in L['灯']:i=int((x-xs[0])/.27);p=(xs[i],oy[i]+.07,Z0+zt[i]);Q=curve([(*p[:2],p[2]+.9),(p[0]+.05,p[1],p[2]+1.7),(p[0]+.3,p[1]+.05,p[2]+2.15),(p[0]+.6,p[1]+.1,p[2]+2.0)],3);tube(E,'bk1',Q,[.06-.004*q for q in range(len(Q))],5);fruit(E,tuple(Q[-1]),.15,.15)
    L['f']=lambda x:(lambda i:(oy[i],iy[i],zt[i]))(int(np.clip((x-xs[0])/.27,0,n-1)))
def rootpath(E,P,k,hw=.75,rail=1):     # 根背上踩出来的路：斜的地方嵌一根根横枝，只有靠外一边有藤
    Q=np.array(curve([(x,y,z) for x,y,z in P],14));sg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];u=np.arange(0,sg[-1],.34);Q=np.column_stack([np.interp(u,sg,Q[:,i]) for i in range(3)]);D=np.gradient(Q[:,:2],axis=0);D/=np.linalg.norm(D,axis=1)[:,None];N=np.column_stack([-D[:,1],D[:,0]]);N=np.where((N[:,1]>0)[:,None],-N,N);R=random.Random(k)
    for i in range(len(Q)-1):
        sl=(Q[i+1,2]-Q[i,2])/.34;w=hw*R.uniform(.85,1.1);z=Z0+max(Q[i,2],Q[i+1,2]);a,b=Q[i],Q[i+1];tw=R.uniform(-.05,.05);V=lambda p,o,h,q:(p[0]+N[q,0]*o+D[q,0]*tw*(1 if o>0 else -1),p[1]+N[q,1]*o+D[q,1]*tw*(1 if o>0 else -1),h);h=z if abs(sl)>.15 else Z0+(a[2]+b[2])/2+R.uniform(-.015,.015)
        T=[V(a,-w,h,i),V(a,w,h,i),V(b,w,h,i),V(b,-w,h,i)];T=[tuple(np.array(p)*.96+np.mean(T,axis=0)*.04) for p in T];lo=[(x,y,q-.14) for x,y,q in T];two(E,'wv%d'%(R.random()<.4),T);two(E,'bk1',lo);[two(E,'bk1',[T[q],T[(q+1)%4],lo[(q+1)%4],lo[q]]) for q in range(4)]
    if rail:
        j=0;pr=None
        while j<len(Q):
            p=Q[j];x,y,z=p[0]+N[j,0]*(hw+.02),p[1]+N[j,1]*(hw+.02),Z0+p[2];l=R.uniform(-.12,.12);tp=(x+l,y+.02,z+R.uniform(.95,1.12));tube(E,'bk1',[(x,y,z-.25),(x+l*.2,y,z+.5),tp],[.07,.05,.04],5)
            if pr:m=[(pr[q]+tp[q])/2 for q in range(3)];m[2]-=.10;tube(E,'vn',curve([pr,m,tp],3),.045,5);R.random()<.5 and [petal(E,'lv%d'%(q%3),(m[0]+.1*q,m[1],m[2]),R.uniform(-2.6,-.5),0,0,.28,-.24,.13,.2,3) for q in range(-1,2)]
            pr=tp;j+=R.choice((4,5,6))
def yard(E,L,k):          # 门前自己的一小块：短木片铺的，边上不齐，托着的是树皮台
    x0,x1,z,dp,hs=L['从'],L['到'],L['z'],L['深'],L['屋'];h=next(h for h in HO['屋'] if h['号']==hs);R=random.Random(k*7+1);x=x0;pr=None;iy=h['yw']+.1;fy=lambda x:h['yh']-.7-dp*max(.12,1-abs((x-(x0+x1)/2)/((x1-x0)/2+.3))**L.get('圆',2.6))*(1+.10*math.sin(x*1.9+k))
    while x<x1:
        w=R.uniform(.2,.36);y=fy(x+w/2)-R.uniform(-.08,.12);T=[(x,iy,Z0+z),(x+w-.02,iy,Z0+z),(x+w-.02,y,Z0+z),(x,y+R.uniform(-.05,.05),Z0+z)];lo=[(a,b,c-.11) for a,b,c in T];two(E,'wv%d'%(R.random()<.4),T);two(E,'bk1',lo);two(E,'bk1',[T[2],T[3],lo[3],lo[2]]);x+=w
    x=x0+.1
    while x<x1:
        if not any(a<x<b for a,b in L.get('口',[])):
            y=fy(x)+.08;l=R.uniform(-.1,.1);tp=(x+l,y,Z0+z+R.uniform(.92,1.1));tube(E,'bk1',[(x,y,Z0+z-.15),(x+l*.3,y,Z0+z+.5),tp],[.065,.05,.04],5)
            if pr:m=[(pr[q]+tp[q])/2 for q in range(3)];m[2]-=.09;tube(E,'vn',curve([pr,m,tp],3),.045,5);R.random()<.5 and [petal(E,'lv%d'%(q%3),(m[0]+.12*q,m[1],m[2]),R.uniform(-2.6,-.5),0,0,.3,-.24,.14,.2,3) for q in range(-1,2)]
            pr=tp
        else:pr=None
        x+=R.uniform(1.0,1.6)
def ladder(E,x,y,z0,z1,k):
    R=random.Random(k);n=int((z1-z0)/.3)
    for e in(-.32,.32):tube(E,'vn',[(x+e+.05*math.sin(i*.7+e),y+.04*math.sin(i*.9),Z0+z0+(z1+1.0-z0)*i/12) for i in range(13)],.05,5)
    for i in range(1,n+1):z=Z0+z0+i*.3;tube(E,'bk1',[(x-.4,y,z+R.uniform(-.02,.02)),(x+.4,y,z+R.uniform(-.02,.02))],.04,5)
def things(E):
    _t4(E);bark_wall(E)
    for h in HO['屋']:front(E,h)
    [btube(E,w,i) for i,w in enumerate(POS['绕着的木头'])];[build(E,s) for s in HO['枝上的屋']]
    [rootpath(E,p['线'],k,p.get('半宽',.75)) for k,p in enumerate(HO['根路'])];[ladder(E,*q,k) for k,q in enumerate(HO['藤梯'])]
    [bridge(E,a,b,k) for k,(a,b) in enumerate(HO['木桥'])]
    for i,b in enumerate(HO['叶丛']):bush(E,*b,i,.9)
    for i,(x,z,s_) in enumerate(HO['蕨']):jing.fern(E,x,E['Y'](x,z)-.05,Z0+z,s_,i,True)
    R=random.Random(9)
    for i,(x,z,s_) in enumerate(HO['菇']):
        for k in range(4):a,b=x+R.uniform(-.7,.7),z+R.uniform(-.8,.8);y=E['Y'](a,b);q=s_*R.uniform(.5,1.1);[E['face'](m_,L_,None) for m_,L_ in (('mst',[(a+q*math.cos(t),y-q*.8*math.sin(t),Z0+b) for t in np.linspace(0,math.pi,9)][::e]) for e in(1,-1))];E['ball']('cap',(a,y,Z0+b+.02),q,.32,12)
    for x,y,z,f in HO['灯']:fruit(E,(x,y,Z0+z),f,.14)
    for x,y,z,f,c in HO['人']:E['person'](x,y,Z0+z,f,c,ear=1,skin='sk1')

def door(E,f,n,bo,cols,lamp=1):
    V=lambda x,z,o=0:f(x,o+.08,z);R=random.Random(5);simple_door(E,V,0,0,1.05,2.05,R);[tube(E,bo,[V(e*.58,-.05,.1),V(e*.6,2.2,.1)],.085,6) for e in(-1,1)];tube(E,bo,[V(-.8,2.16,.12),V(.85,2.2,.12)],.085,6)
def window(E,f,n,wd,h0,ht,arch,bo,cols):
    if wd>2:return shop(E,f,wd,cols,bo)
    V=lambda x,z,o=0:f(x,o+.09,z);w=wd/2;q=[(-w,h0),(w,h0+.03),(w-.03,h0+ht),(-w+.02,h0+ht-.03)];two(E,'gloG0' if (h0*7+wd*5)%2<1.2 else 'dim2',[V(*p) for p in q]);tube(E,bo,[V(*p,.04) for p in q+q[:1]],.055,5);tube(E,'bk1',[V(0,h0,.03),V(.02,h0+ht,.03)],.025,4);tube(E,'bk1',[V(-w,h0+ht*.6,.03),V(w,h0+ht*.58,.03)],.025,4)
def shop(E,f,wd,cols,bo):       # 吊着的店：往外开的一面，柜台、架子、叶子檐
    V=lambda x,z,o=0:f(x,o+.08,z);R=random.Random(3);A,B=-wd/2,wd/2;L=['jar','nut','bread','cloth','veg'];two(E,'drk',[V(A,.0),V(B,.0),V(B,2.15),V(A,2.15)]);two(E,'gloG3',[V(A,1.95,.02),V(B,1.95,.02),V(B,2.15,.02),V(A,2.15,.02)])
    for z in(1.05,1.55):two(E,'wv0',[V(A,z,.02),V(B,z,.02),V(B,z,.26),V(A,z,.26)]);[good(E,L[(k+int(z*2))%5],V(x,z+.02,.14),R,k) for k,x in enumerate(np.arange(A+.2,B,.33))]
    two(E,'wv1',[V(A,.9,.25),V(B,.9,.25),V(B,.9,.72),V(A,.9,.72)]);[two(E,'wv%d'%(k%3==0),[V(x,0,.68),V(x+.27,0,.68),V(x+.27,.9,.68),V(x,.9,.68)]) for k,x in enumerate(np.arange(A,B-.1,.285))]
    [good(E,L[k%5],V(x,.92,.5),R,k+7) for k,x in enumerate(np.arange(A+.25,B,.45))];[tube(E,bo,[V(x,0,.1),V(x,2.25,.1)],.08,6) for x in(A,B)];tube(E,bo,[V(A-.2,2.2,.1),V(B+.2,2.2,.1)],.085,6)
def bridge(E,a,b,k):            # 木桥：两根粗藤，上面一块一块木片，中间垂下去一点
    R=random.Random(k);a,b=np.array(a,float),np.array(b,float);L=math.dist(a[:2],b[:2]);d=(b-a)[:2]/L;n=np.array([-d[1],d[0]]);sg=min(L*.05,1.2);S=lambda t,o=0,h=0:(a[0]+(b[0]-a[0])*t+n[0]*o,a[1]+(b[1]-a[1])*t+n[1]*o,Z0+a[2]+(b[2]-a[2])*t-sg*4*t*(1-t)+h);m=int(L/.3)
    for i in range(m):
        t,u=i/m,(i+.9)/m;w=.62*R.uniform(.92,1.08);T=[S(t,-w),S(t,w),S(u,w),S(u,-w)];lo=[(x,y,z-.07) for x,y,z in T];two(E,'wv%d'%(R.random()<.4),T);two(E,'bk1',lo);[two(E,'bk1',[T[q],T[(q+1)%4],lo[(q+1)%4],lo[q]]) for q in range(4)]
    for e in(-.6,.6):
        tube(E,'vn',[S(t,e,-.1) for t in np.linspace(0,1,13)],.055,5);hr=lambda t:1.05+.12*(2*t-1)**2;tube(E,'vn',[S(t,e*1.1,hr(t)) for t in np.linspace(0,1,13)],.045,5);q=max(3,int(L/1.1))
        for i in range(q+1):t=i/q;tube(E,'bk1' if i in(0,q) else 'vn',[S(t,e,-.1),S(t,e*1.1,hr(t)+(.12 if i in(0,q) else 0))],.07 if i in(0,q) else .022,4)
        for i in range(int(L*.7)):t=R.random();x,y,z=S(t,e*1.1,hr(t));petal(E,'lv%d'%(i%3),(x,y,z),R.uniform(-2.8,2.8),0,0,.26,-.22,.12,.2,3)
