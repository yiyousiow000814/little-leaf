# 一扇窗。坐标：x 往右（从街上看），y 往屋里，z 往上；原点=窗洞下边正中、墙面
import bpy,bmesh,sys,math,random,json
import numpy as np
from mathutils import Vector as V,Matrix as M
R=random.Random(17452)
OUT='/tmp/w/out/';import os;os.makedirs(OUT,exist_ok=True)
SIZE=int(os.environ.get('SIZE','4096'));SAMP=int(os.environ.get('SAMP','24'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def lin(h,k=1.):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return [((x/12.92) if x<.04045 else ((x+.055)/1.055)**2.4)*k for x in c]
GT=(0,0,0);STEP=.6
class Part:
    """收集顶点、面、颜色、木纹坐标(沿长度的在 x)、木纹强弱"""
    def __init__(s):s.v=[];s.f=[];s.c=[];s.g=[];s.k=[];s.u=[];s.isl=0
    def loft(s,rings,grings,closed,caps,col,kind):
        A=np.array(rings,float);GG=np.array(grings,float);RA=[A[0]];RG=[GG[0]]
        for i in range(1,len(A)):
            dl=np.linalg.norm(A[i].mean(0)-A[i-1].mean(0));q=max(1,int(dl/STEP+.35));ts=[t/q for t in range(1,q+1)]
            if dl>.20 and STEP<5:ts=sorted(set([.06/dl,1-.06/dl]+[t for t in ts if .10/dl<t<1-.10/dl]+[1.]))
            for t in ts:RA.append(A[i-1]+(A[i]-A[i-1])*t);RG.append(GG[i-1]+(GG[i]-GG[i-1])*t)
        A=np.array(RA);rings=A;grings=np.array(RG);n=A.shape[1];m=len(A);b=len(s.v)
        nn=n+1 if closed else n;idx=[k%n for k in range(nn)]
        mid=A[m//2];per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(mid[idx],axis=0),axis=1))]
        le=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A.mean(1),axis=0),axis=1))]
        F=[];U=[];o=s.isl*50.;s.isl+=1
        for i in range(m-1):
            for k in range(nn-1):
                F.append((i*n+k,i*n+idx[k+1],(i+1)*n+idx[k+1],(i+1)*n+k));U.append([(o+le[i],per[k]),(o+le[i],per[k+1]),(o+le[i+1],per[k+1]),(o+le[i+1],per[k])])
        if caps:
            for i in((0,m-1)):
                c=A[i].mean(0);e=A[i]-c;x=e[np.argmax((e**2).sum(1))];x=x/max(1e-9,np.linalg.norm(x));nr=np.cross(e[0],e[n//3 or 1]);nr=nr/max(1e-9,np.linalg.norm(nr));y=np.cross(nr,x);q=[(o+20+i,0)]
                r=list(range(n)) if i else list(range(n))[::-1];o2=s.isl*50.;s.isl+=1
                F.append(tuple(i*n+k for k in r));U.append([(o2+float(e[k]@x),float(e[k]@y)) for k in r])
        s.add([p for r in rings for p in r],F,col,[g for r in grings for g in r],kind,U)
    def add(s,verts,faces,col,grain,kind,U=None):
        if U is None:
            U=[]
            for f in faces:
                p=[np.array(verts[i],float) for i in f];x=p[1]-p[0];x=x/max(1e-9,np.linalg.norm(x));nr=np.cross(p[1]-p[0],p[-1]-p[0]);nr=nr/max(1e-9,np.linalg.norm(nr));y=np.cross(nr,x);o=s.isl*50.;s.isl+=1
                U.append([(o+float((q-p[0])@x),float((q-p[0])@y)) for q in p])
        s.u+=U
        b=len(s.v);s.v+=[(p[0]+GT[0],p[1]+GT[1],p[2]+GT[2]) for p in verts];s.g+=[tuple(p) for p in grain]
        s.f+=[tuple(b+i for i in f) for f in faces]
        s.c+=[(*col,1.)]*len(verts);s.k+=[kind]*len(verts)
    def obj(s,name):
        m=bpy.data.meshes.new(name);m.from_pydata(s.v,[],s.f);m.update()
        a=m.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(s.c,'f').ravel())
        a=m.attributes.new('grain','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.array(s.g,'f').ravel())
        a=m.attributes.new('kind','FLOAT','POINT');a.data.foreach_set('value',np.array(s.k,'f'))
        uv=m.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',np.array([c for f in s.u for q in f for c in q],'f'))
        o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);return o
pi=math.pi
H=Part()
def vary(col,a=.05):
    k=1+R.uniform(-a,a);w=R.uniform(-.018,.018);return (col[0]*k*(1+w),col[1]*k,col[2]*k*(1-w))
def box(size,at,rot=None,axis=0,col=(1,1,1),bev=.003,kind=1.,seg=2,va=.05,hold=None,tf=None):
    """倒了边的木条。size 局部尺寸，axis 木纹方向"""
    b=min(bev*1.35,min(size)*.42);ax=axis;q1,q2=(axis+1)%3,(axis+2)%3;L=size[ax]/2;off=[R.uniform(0,40) for _ in range(3)]
    def ring(x,k):
        a,c=size[q1]/2-k,size[q2]/2-k;r=max(b-k,.0006);pr=[]
        for (sa,sc_,t0) in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi)):
            for t in range(3):
                an=t0+t/2*pi/2;pr.append((sa*(a-r)+r*math.cos(an),sc_*(c-r)+r*math.sin(an)))
        P=[];G=[]
        for u,w in pr:
            q=V((0,0,0));q[ax]=x;q[q1]=u;q[q2]=w;p=(rot@q if rot else q)+V(at);P.append(tf@p if tf else p);G.append((x+off[0],u+off[1],w+off[2]))
        return P,G
    RR=[ring(x,k) for x,k in((-L,b),(-L+b*.3,b*.3),(-L+b,0),(L-b,0),(L-b*.3,b*.3),(L,b))]
    H.loft([r[0] for r in RR],[r[1] for r in RR],True,True,vary(col,va),kind)
def sweep(w,h,prof,at,col,kind=1.,sides=(0,1,2,3),va=.03,tf=None,closed=False):
    """把断面绕着长方形走一圈，四角斜接。prof: (往里收, y)"""
    C=[(-w/2,0,1,1),(w/2,0,-1,1),(w/2,h,-1,-1),(-w/2,h,1,-1)]
    for s in sides:
        a,b=C[s],C[(s+1)%4];off=(R.uniform(0,40),R.uniform(0,40),R.uniform(0,40));P=[];G=[]
        L=w if s%2==0 else h
        for e,c in enumerate((a,b)):
            for (i,y) in prof:
                p=V((c[0]+c[2]*i,y,c[1]+c[3]*i))+V(at);P.append(tf@p if tf else p);G.append((e*L+off[0],i+off[1],y+off[2]))
        n=len(prof);H.loft([P[:n],P[n:]],[G[:n],G[n:]],True,True,vary(col,va),kind)
def extr(prof,x0,x1,at,col,kind=1.,va=.05,rot=None,tf=None):
    """断面 (y,z) 沿 x 拉长，两头封口"""
    n=len(prof);off=(R.uniform(0,40),R.uniform(0,40),R.uniform(0,40));P=[];G=[]
    e=.0025;cx=sum(p[0] for p in prof)/n;cz=sum(p[1] for p in prof)/n
    for x,k in((x0,.86),(x0+e,1),(x1-e,1),(x1,.86)):
        for y,z in prof:
            q=V((x,cx+(y-cx)*k,cz+(z-cz)*k)) if k<1 and len(prof)<14 else V((x,y,z))
            p=(rot@q if rot else q)+V(at);P.append(tf@p if tf else p);G.append((x+off[0],y+off[1],z+off[2]))
    H.loft([P[r*n:r*n+n] for r in range(4)],[G[r*n:r*n+n] for r in range(4)],True,True,vary(col,va),kind)
def tube(path,rad,col,kind=0.,n=10,tf=None,flat=1.,cap=True):
    P=[];G=[];path=[V(p) for p in path];up=None
    for i,p in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized()
        if up is None:up=t.orthogonal().normalized()
        up=(up-t*up.dot(t)).normalized();sd=t.cross(up);r=rad[i] if isinstance(rad,(list,tuple)) else rad
        for k in range(n):
            a=2*math.pi*k/n;q=p+(up*math.cos(a)+sd*math.sin(a)*flat)*r;P.append(tf@q if tf else q);G.append((i*.02,k*.01,0))
    m=len(path);H.loft([P[r*n:r*n+n] for r in range(m)],[G[r*n:r*n+n] for r in range(m)],True,cap,vary(col,.03),kind)
def dome(at,r,nrm,col,tf=None,h=.55):
    n=V(nrm).normalized();a=n.orthogonal().normalized();b=n.cross(a);P=[];F=[]
    for i in range(4):
        t=i/3*math.pi/2;
        for k in range(12):
            q=V(at)+(a*math.cos(k*math.pi/6)+b*math.sin(k*math.pi/6))*r*math.cos(t)+n*r*h*math.sin(t);P.append(tf@q if tf else q)
    H.loft([P[r*12:r*12+12] for r in range(4)],[[(0,0,0)]*12]*4,True,False,vary(col,.03),0.)
def arc(cx,cy,r,a0,a1,n):return [(cx+r*math.cos(a0+(a1-a0)*i/n),cy+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
WHITE=lin('f1ebdd');SHUT=lin('77664a');SHUT=[c*1.35 for c in SHUT];IRON=lin('4b4a50');BOX=lin('937856');STONE=lin('d9cdb4');BAND=lin('f3ecda')
W,HH=1.0,1.45;pi=math.pi
def window(flowers,seed,W=1.0,shutters=True):
    R.seed(seed)
    # 墙洞口：一圈抹得更细的灰泥边，高出墙面 9 毫米，转角是手抹的圆角，再往里 10 厘米才是窗
    p=[(-.105,.004)]+arc(-.099,-.003,.006,pi,1.5*pi,3)+arc(-.024,.015,.024,-pi/2,0,7)+[(0,.06),(0,.12),(0,.168)]
    sweep(W,HH,p,(0,0,0),BAND,.25,va=.0)
    # 窗台石：上面往外斜，前沿圆，底下一道滴水槽，两头各伸进墙里 6 厘米
    s=[(.13,.012),(-.055,-.004)]+arc(-.062,-.016,.012,pi/2,pi,4)[1:]+[(-.074,-.052)]+arc(-.066,-.052,.008,pi,1.5*pi,3)[1:]+[(-.056,-.06),(-.052,-.052),(-.044,-.052),(-.04,-.06),(.13,-.06)]
    extr(s,-W/2-.075,W/2+.075,(0,0,0),STONE,.3,va=.0)
    # 固定框
    y0=.10
    fr=[(-.004,y0+.075),(-.004,y0+.002),(.0,y0)]+[(.040,y0)]+arc(.040,y0+.006,.006,-pi/2,0,3)+[(.046,y0+.018),(.058,y0+.018),(.058,y0+.07)]
    sweep(W,HH-.012,fr,(0,0,.012),WHITE,.55)
    # 中梃和横档：带圆线
    def bar(L,w,at,vert):
        q=[(-w/2,y0+.018),(-w/2,y0+.008)]+arc(-w/2+.012,y0+.008,.010,pi,1.5*pi,4)[1:]+[(-w/2+.018,y0-.006)]+arc(0,y0-.002,.0095,1.15*pi,1.85*pi,5)+[(w/2-.018,y0-.006)]+arc(w/2-.012,y0+.008,.010,1.5*pi,2*pi,4)[:-1]+[(w/2,y0+.008),(w/2,y0+.018),(w/2,y0+.06),(-w/2,y0+.06)]
        if vert:rot=M(((0,1*0,-1),(0,1,0),(1,0,0)))
        else:rot=M.Identity(3)
        extr([(a[1],a[0]) for a in q],-L/2,L/2,at,WHITE,.55,rot=rot,va=.02)
    tz=.985
    bar(HH-.09,.056,(0,0,(HH)/2+.006),True);bar(W-.08,.056,(0,-.0015,tz),False)
    # 四扇小窗，各有自己的框、压线和玻璃
    gl=[]
    for sx in(-1,1):
        for (z0,z1,low) in((.060,tz-.024,1),(tz+.024,HH-.052,0)):
            w=W/2-.082;h=z1-z0-.004;cx=sx*(.0235+w/2+.0015);ys=y0+.013
            pr=[(.0,ys+.045),(.0,ys+.004)]+arc(.004,ys+.004,.004,pi,1.5*pi,2)+[(.026,ys)]+arc(.026,ys+.009,.009,-pi/2,0,4)+[(.036,ys+.011),(.0365,ys+.015),(.043,ys+.022)]
            sweep(w,h,pr,(cx,0,z0+.002),WHITE,.55)
            gl.append((cx,ys+.021,z0+.002,w-.08,h-.08,R.uniform(-.006,.006),R.uniform(-.006,.006)))
            if low: # 下扇的小铰链
                for z in(.16,h-.16):
                    x=cx+sx*(w/2+.004);tube([(x,ys-.004,z0+z-.026),(x,ys-.004,z0+z+.026)],.0055,WHITE,0.,8);
                    for e in(-1,1):dome((x,ys-.004,z0+z+e*.026),.0062,(0,0,e),WHITE)
    # 两扇百叶
    for sx in((-1,1) if shutters else ()):
        ang=R.uniform(3.,4.2) if sx<0 else R.uniform(5.2,7.)
        px,py=sx*(W/2+.016),-.046
        if os.environ.get('SHUT0'):ang=179.5
        tf=M.Translation((px,py,.010))@M.Rotation(math.radians(-ang*sx),4,'Z')@M.Diagonal((sx,1,1,1))
        w,h,t=W/2+.001,HH+.012,.044;yc=-.004;x0=.012
        stile=.066;top=.078;mid=.072;bot=.115;zm=h*.424
        flip=lambda *a,**k:box(*a,**k,tf=tf)
        for xx in(x0+stile/2,x0+w-stile/2):flip((stile,t,h),(xx,yc,h/2),axis=2,col=SHUT,bev=.0045,seg=3)
        iw=w-2*stile
        for z,hh in((h-top/2,top),(zm,mid),(bot/2,bot)):flip((iw+.001,t-.003,hh-.0012),(x0+w/2,yc,z),axis=0,col=SHUT,bev=.0035,seg=2)
        # 木片：真的一片一片，斜着插进两边的框里
        el=[(.0235*math.cos(a)*(1 if abs(math.cos(a))<.8 else 1),.0058*math.sin(a)*(1.15 if math.cos(a)>0 else 1)) for a in np.linspace(0,2*pi,13)[:-1]]
        for a,b in((bot,zm-mid/2),(zm+mid/2,h-top)):
            n=round((b-a)/.0405);st=(b-a)/n
            for i in range(n):
                A=math.radians(42+R.uniform(-1.3,1.3));rot=M.Rotation(-A,3,'X')
                extr(el,-iw/2-.004,iw/2+.004,(x0+w/2,yc,a+st*(i+.5)),SHUT,1.,va=.075,rot=rot,tf=tf)
        # 铁件：长条钉在上下横档上，卷成圈套在墙上的销子
        yf=yc-t/2
        for z in(h-top/2,bot/2+.008):
            o=[(-.004,.0125),(.05,.015),(.20,.0105),(.262,.0095),(.272,.0155),(.287,.0155),(.302,0)]
            out=[(x,zz) for x,zz in o]+[(x,-zz) for x,zz in o[-2::-1]]
            n=len(out);P=[];
            for yy,k in((yf+.002,1),(yf-.0028,1),(yf-.0042,.86)):
                for x,zz in out:P.append(tf@V((x if k==1 else .13+(x-.13)*.99,yy,z+zz*k)))
            H.loft([P[r*n:r*n+n] for r in range(3)],[[(0,0,0)]*n]*3,True,True,vary(IRON,.03),0.)
            for x in(.045,.12,.205):dome((x,yf-.004,z),.0072,(0,-1,0),IRON,tf=tf)
            tube([(0,0,z-.0145),(0,0,z+.0145)],[.0125,.0125],IRON,0.,16,tf=tf)           # 圈
            tube([(0,yf,z),(0,0-.006,z)],.004,IRON,0.,8,tf=tf)
            tube([(0,0,z-.034),(0,0,z+.028)],.0062,IRON,0.,10,tf=tf);dome((0,0,z+.028),.0085,(0,0,1),IRON,tf=tf,h=.9)
            tube([(0,0,z-.026),(0,.02,z-.03),(0,.06,z-.03)],[.0075,.0075,.0075],IRON,0.,10,tf=tf)      # 弯进墙里
            c=tf@V((0,0,z-.03));dome((c.x+sx*.0,-.0095,c.z),.019,(0,-1,0),IRON,h=.22)
        # 挡子：从墙里出来的小铁杆，前面一片转上去压住百叶
        c=tf@V((x0+w*.80,yc,-.018));yo=(tf@V((x0+w*.8,yf,0))).y-.010
        tube([(c.x,.02,c.z-.012),(c.x,yo,c.z-.012)],.0052,IRON,0.,10);dome((c.x,-.001,c.z-.012),.016,(0,-1,0),IRON,h=.25)
        pp=[(c.x,yo,c.z-.045),(c.x,yo-.002,c.z-.03),(c.x,yo,c.z-.012),(c.x+.002,yo-.001,c.z+.02),(c.x+.001,yo-.004,c.z+.045)]
        tube(pp,[.004,.0125,.0075,.011,.003],IRON,0.,12,flat=.36);dome((c.x,yo-.003,c.z-.012),.0065,(0,-1,0),IRON)
    if flowers:
        zt,zb=-.030,-.215;yb,yf=-.092,-.292;L=W+.06
        for (z,hh) in((zb+.048,.094),(zb+.139,.086)):   # 前后各两块板
            for y in(yf+.011,yb-.011):box((L-.036,.02,hh),(0,y,z),axis=0,col=BOX,bev=.003)
        for e in(-1,1):
            box((.021,abs(yf-yb)+.004,.186),(e*(L/2-.0105),(yf+yb)/2,zb+.093),axis=1,col=BOX,bev=.0035)
            for z in(zb+.03,zb+.07,zb+.115,zb+.155):dome((e*(L/2-.032),yf+.0015,z),.0038,(0,-1,0),IRON,h=.4)
        box((L-.04,abs(yf-yb)-.03,.018),(0,(yf+yb)/2,zb+.012),axis=0,col=BOX)
        box((L+.030,.040,.016),(0,yf+.007,zt+.009),axis=0,col=BOX,bev=.005,seg=3);box((L+.0,.032,.016),(0,yb-.010,zt+.009),axis=0,col=BOX,bev=.004)
        for e in(-1,1):box((.034,abs(yf-yb)-.034,.0155),(e*(L/2-.004),(yf+yb)/2,zt+.009),axis=1,col=BOX,bev=.004)
        box((L-.05,abs(yf-yb)-.05,.02),(0,(yf+yb)/2,zt-.024),axis=0,col=lin('4a3529'),bev=.004,kind=.2) # 土
        for e in(-1,1): # 铁架：直条贴墙，两颗螺钉，横臂托住箱底，前面翘起挡住，弯撑接回墙上
            x=e*.355
            box((.030,.007,.33),(x,-.0035,zb-.075),col=IRON,bev=.002,kind=0.)
            for z in(zb+.06,zb-.205):dome((x,-.007,z),.0085,(0,-1,0),IRON,h=.45)
            box((.026,.305,.007),(x,-.1545,zb-.0045),col=IRON,bev=.002,kind=0.)
            box((.026,.007,.050),(x,yf-.0125,zb+.018),col=IRON,bev=.002,kind=0.)
            pts=[]
            for i in range(17):
                a=i/16*pi/2;pts.append((x,-.012-.225*(1-math.cos(a)),zb-.215+.202*math.sin(a)))
            tube(pts,.0065,IRON,0.,10)
    return gl
