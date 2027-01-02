# 八款现代小灯、三款壁灯、一款落地灯的形状。近看有圆角和收边，far(True) 出远看版；用法见最后一行
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
_a=sys.argv;sys.argv=['x','.','.']
from 换色件进家具 import G,pal,hx,s2l,np,io,Image
sys.argv=_a
def part(P,N,I,c,ro=.55,lit=None,U=None):
    m={'名':'漆','色':s2l(hx(c)).tolist() if c else [1,1,1],'糙':ro,'透':False}
    if lit is not None: m={'名':'灯罩_发光','图':lit,'糙':.9,'亮图':1}
    return (np.array(P,float),np.array(N,float),np.zeros((len(P),2)) if U is None else np.array(U,float),np.array(I,int).reshape(-1,3),m)
def _tube(pts,r,c,seg=8,ro=.55):
    pts=np.array(pts,float);P=[];N=[];I=[]
    for i,p in enumerate(pts):
        t=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];t/=np.linalg.norm(t);u=np.cross(t,(1,0,0) if abs(t[0])<.9 else (0,0,1));u/=np.linalg.norm(u);w=np.cross(t,u)
        for j in range(seg): a=j/seg*2*np.pi;n=u*np.cos(a)+w*np.sin(a);P.append(p+n*r);N.append(n)
    for i in range(len(pts)-1):
        for j in range(seg): a,b=i*seg+j,i*seg+(j+1)%seg;I+=[(a,b,b+seg),(a,b+seg,a+seg)]
    for e,s in((0,-1),(len(pts)-1,1)):
        b=len(P);P.append(pts[e]);N.append((pts[e]-pts[e-s if e else 1]));
        for j in range(seg): I.append((b,e*seg+j,e*seg+(j+1)%seg)[::1 if s>0 else -1])
    N=np.array(N,float);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);return part(P,N,I,c,ro)
LV={'远':False}
def far(v): LV['远']=v
def q(a,b): return b if LV['远'] else a
def R(ax,d):
    a=np.radians(d);c,s=np.cos(a),np.sin(a);return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def fil(pts,n=4):
    "pts: [(r,y[,圆角])] 把角磨圆"
    n=q(max(2,round(n*.7)),1);o=[]
    for i,p in enumerate(pts):
        c=np.array(p[:2],float);rd=p[2] if len(p)>2 else 0
        if not rd or i in(0,len(pts)-1): o.append(c);continue
        a,b=(np.array(pts[k][:2],float)-c for k in(i-1,i+1));la,lb=np.linalg.norm(a),np.linalg.norm(b);rd=min(rd,la*.49,lb*.49);a*=rd/la;b*=rd/lb
        o+= [c] if LV['远'] else [c+a*(1-t)**2+b*t*t for t in np.linspace(0,1,n+1)]
    return o
def crv(K,n=14):
    "穿过这几点的顺滑曲线"
    n=q(round(n*.68),max(3,len(K)-2));K=np.array(K,float);K=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]]);o=[]
    for t in np.linspace(0,len(K)-3,n+1):
        i=min(int(t),len(K)-4);u=t-i;a,b,c,d=K[i:i+4];o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return [tuple(x) for x in o]
def arc(r,a0,a1,n,y): return [(max(0,r*np.cos(t)),y+r*np.sin(t)) for t in np.radians(np.linspace(a0,a1,q(n,max(4,n//3))+1))]
def L(pr,c,seg=36,at=(0,0,0),lit=None,ro=.5,M=None,sharp=38,v=None,wave=None,rep=1):
    "转出来的一件。wave=(深,几条,'褶'或'瓣')；rep=贴图绕几次"
    pr=np.array([p[:2] for p in pr],float);keep=[0]+[i for i in range(1,len(pr)) if np.linalg.norm(pr[i]-pr[i-1])>1e-5];pr=pr[keep];seg=q(round(seg*.82),8 if seg<20 else 12)
    if LV['远']: wave=None
    if wave: seg=wave[1]*(4 if wave[2]=='褶' else 6)
    t=np.arange(seg+1)/seg*2*np.pi;d=np.diff(pr,axis=0);nn=np.stack([d[:,1],-d[:,0]],1);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9);y0,y1=pr[:,1].min(),pr[:,1].max();rm=pr[:,0].max();cs=np.cos(np.radians(60 if LV['远'] else sharp))
    if wave:
        A,n,sh=wave;k=np.cos(n*t) if sh=='褶' else 2*np.abs(np.cos(n*t/2))-1;dk=-n*np.sin(n*t) if sh=='褶' else -n*np.sin(n*t/2)*np.sign(np.cos(n*t/2))
    def vn(i,s):
        o=i-1 if s==0 else i+1
        if 0<=o<len(nn) and nn[i]@nn[o]>cs:
            z=nn[i]+nn[o];return z/np.linalg.norm(z)
        return nn[i]
    P=[];N=[];U=[];I=[];b=0;er=np.stack([np.sin(t),0*t,np.cos(t)],1);et=np.stack([np.cos(t),0*t,-np.sin(t)],1)
    for i in range(len(d)):
        for s in(0,1):
            r,y=pr[i+s];n_=vn(i,s);w=np.clip((r/rm-.55)/.3,0,1) if wave else 0;kk=1+(wave[0]*w*k if wave else 0*t);P.append(er*(r*kk)[:,None]+[0,y,0]);m=n_[0]*er+[0,n_[1],0]
            if wave: m=n_[0]*(er-(wave[0]*w*dk/kk)[:,None]*et)+[0,n_[1],0]
            N.append(m/np.linalg.norm(m,axis=1,keepdims=True));U.append(np.stack([t/(2*np.pi)*rep,np.full(seg+1,1-((y-y0)/(y1-y0+1e-9)) if v is None else v)],1))
        j=np.arange(seg);e=b+seg+1
        if pr[i][0]>1e-6: I.append(np.stack([b+j,b+j+1,e+j+1],1))
        if pr[i+1][0]>1e-6: I.append(np.stack([b+j,e+j+1,e+j],1))
        b+=2*(seg+1)
    P=np.concatenate(P);N=np.concatenate(N)
    if M is not None: P=P@M.T;N=N@M.T
    U=np.concatenate(U)
    if lit is None: U=U*0
    return weld(part(P+np.array(at),N,np.concatenate(I),c,ro,lit,U))
def ring(r,y,a,c,seg=36,at=(0,0,0),M=None,ro=.4,fl=1.):
    "一圈圆边"
    n=q(6,4);return L([(r+a*np.cos(t),y+a*fl*np.sin(t)) for t in np.linspace(-np.pi,np.pi,n+1)+(np.pi/4 if LV['远'] else 0)],c,seg,at,None,ro,M,80)
def ball(r,at,c,seg=16,M=None,ro=.4): return L(arc(r,-90,90,8,0),c,seg,at,None,ro,M,80)
def disc(r,h,c,at,M,seg=20,e=.002,ro=.45): return L(fil([(0,-h/2),(r,-h/2,e),(r,h/2,e),(0,h/2)],3),c,seg,at,None,ro,M)
def tube(pts,r,c,seg=12,ro=.45): return _tube(pts,r,c,q(seg,5),ro)
def bend(K,n=16): return bez(K,q(n,5))
def bez(K,n):
    K=[np.array(k,float) for k in K];o=[]
    for t in np.linspace(0,1,n+1):
        Z=K
        while len(Z)>1: Z=[Z[i]*(1-t)+Z[i+1]*t for i in range(len(Z)-1)]
        o.append(Z[0])
    return o
def weld(p):
    P,N,U,I,m=p;_,a,b=np.unique(np.round(np.c_[P*1e5,N*200,U*2000]),axis=0,return_index=True,return_inverse=True);b=b.ravel();return P[a],N[a],U[a],b[I],m
def glow(c,top=.80,mid=1.,bot=.90,warm='#ffe2b0',pos=.45,tex=None):
    "灯罩的图：上下暗一点、中间透亮，没有一个亮点。tex：麻布、褶、瓣、藤"
    n=96;y=np.linspace(0,1,n);k=np.where(y<pos,top+(mid-top)*np.sin(y/pos*np.pi/2),bot+(mid-bot)*np.cos((y-pos)/(1-pos)*np.pi/2));c0=hx(c);w=hx(warm);f=np.clip((k-.72)/.28,0,1)[:,None]*.55;A=((c0[None]*(1-f)+w[None]*f)*k[:,None])[:,None];W=32 if tex else 4;A=np.repeat(A,W,1);x=(np.arange(W)+.5)/W
    if tex=='麻布': g=np.random.default_rng(3);A*=(1-.05*np.repeat(g.random((1,W,1)),n,0)-.045*np.repeat(g.random((n,1,1)),W,1))
    if tex=='褶': A*=(.875+.125*np.cos(2*np.pi*x))[None,:,None]
    if tex=='瓣': A*=(.74+.26*np.abs(np.cos(np.pi*x))**.6)[None,:,None]
    if tex=='藤':
        for r_ in range(16):
            a,b=r_*6,r_*6+6;h=np.cos((np.arange(6)-2.5)/6*np.pi)[:,None];s=.5+.5*np.cos(2*np.pi*x+np.pi*(r_%2));e=.66+.34*(h*(.45+.55*s[None]));A[a:b]*=e[:,:,None];A[a:b]=A[a:b]*(.72+.28*np.array([1,.90,.72]))
    b=io.BytesIO();Image.fromarray((np.clip(A,0,1)*255).round().astype('u1')).save(b,'PNG',optimize=True);return b.getvalue()
BR='#c9a35f'   # 黄铜
def 布罩(a,s,b='#8c6444',r0=.084,r1=.064,y0=.142,y1=.266,base=True):      # 车圆的木座、细杆、麻布罩，上下滚边，罩里看得到衬里
    o=[]
    if base: o=[L(fil([(0,0),(.050,0,.002),(.052,.010,.006),(.030,.0185,.008),(.011,.024,.006),(.0085,.040)]),b,40),L(crv([(.0085,.040),(.0075,.060),(.0068,.090),(.0068,.128)],8),b,16),ring(.0078,.041,.0028,BR,20),L(fil([(.0068,.126),(.011,.128,.002),(.011,.150,.002),(0,.150)]),BR,16),ball(.0042,(.0145,.137,0),BR,10)]
    H=y1-y0;return o+[L([(r0,y0),(r0*.5+r1*.5,(y0+y1)/2),(r1,y1)],None,44,lit=glow(s,.84,1,.90,tex='麻布'),rep=6),L([(r1-.002,y1),(r1-.001,y1-H*.09),(0,y1-H*.09)],None,44,lit=glow(s,1,1,1),v=.55,sharp=20),L([(0,y0+H*.10),(r0-.004,y0+H*.10),(r0-.0015,y0)],None,44,lit=glow(s,1,1,1),v=.5,sharp=20),ring(r0-.0005,y0+.001,.0028,a,44,fl=1.5),ring(r1-.0005,y1-.001,.0024,a,44,fl=1.5)]
def 玻璃球(a,s,b=BR):      # 圆润的矮座、黄铜圈、磨砂玻璃球，前面一颗旋钮
    return [L(fil([(0,0),(.050,0,.003),(.0545,.010,.010),(.050,.038,.008),(.041,.046,.004),(.030,.046)],5),a,40),ring(.0405,.0485,.0040,b,40),L(arc(.072,-56,90,24,.110),None,40,lit=glow(s,.90,1,.84,pos=.6),sharp=80,ro=.3),L(fil([(0,0),(.0065,0),(.0065,.006,.002),(0,.006)]),b,16,(0,.022,.0505),M=R('x',82))]
def 可调台灯(a,s,b='#3a3c40'):      # 圆座、平行双杆、夹紧的关节、喇叭形灯头和里面的灯泡
    X=R('z',90);hd=R('x',-24);h=np.array([0,.262,.120]);J1=np.array([0,.030,-.012]);J2=np.array([0,.186,-.040]);J3=h+hd@[0,.036,0];o=[L(fil([(0,0),(.052,0,.003),(.054,.008,.006),(.044,.015,.006),(.014,.0175,.004),(.0085,.030,.002),(0,.030)]),a,44)]
    if LV['远']: o+=[tube([(0,.014,-.012),J2],.0062,a),tube([J2,J3],.0055,a)]
    else:
        for e in(-.0062,.0062): o+=[tube([J1+[e,0,0],J2+[e,0,0]],.0029,a,10),tube([J2+[e*.55,0,0],J3+[e*.55,0,0]],.0027,a,10)]
        for p,r in((J1,.0095),(J2,.0115),(J3,.0085)): o+=[disc(r,.021,b,p,X),disc(r*.72,.006,BR,p+[.0125,0,0],X,16,.0015)]
        m=(J1*.55+J2*.45);n=(J1*.25+J2*.75);o+=[tube([m+[0,0,0],n],.0036,'#b9bcc0',8)]
    o+=[L(fil([(.0545,-.030),(.0535,-.024,.010),(.040,.006,.020),(.022,.020,.008),(.0175,.024,.004),(.0165,.038,.003),(.012,.0415,.002),(0,.0415)],6),a,40,h,M=hd),ring(.0543,-.030,.0017,a,40,h,hd)]
    o+=[L([(0,-.018),(.030,-.0185),(.046,-.022),(.0535,-.030)][::1] if LV['远'] else crv([(0,.008),(.020,.006),(.037,-.004),(.0505,-.022),(.0535,-.030)],10),None,36,h,glow(s,1,1,.95),M=hd@R('x',0),v=.55,sharp=80)]
    o[-1]=flip(o[-1]) 
    if not LV['远']: o+=[L(arc(.0165,-90,60,10,-.006),None,24,h,glow('#fff8e6',1,1,1),M=hd,v=.5,sharp=80),ring(.0172,.0305,.0011,b,28,h,hd)]
    return o
def flip(p): P,N,U,I,m=p;return P,N*flipn(P,N),U,I if flipn(P,N)>0 else I[:,::-1],m
def flipn(P,N): return -1 if N[:,1].mean()>0 else 1
def 蘑菇(a,s,b='#efe6d4'):      # 一条弧线的圆头灯罩，罩口往里卷，座像小喇叭
    return [L(fil([(0,0),(.0495,0,.003),(.0515,.005)])+crv([(.0515,.006),(.040,.022),(.029,.052),(.024,.092),(.0235,.126)],14)+[(.0228,.138)],a,40,sharp=60),ring(.0240,.1275,.0030,BR,32),L([(.022,.136)]+crv([(.060,.1325),(.076,.131),(.0835,.1395),(.0815,.158),(.070,.182),(.048,.203),(.022,.2145),(0,.217)],24),None,44,lit=glow(s,.88,1,.88,pos=.55),sharp=80,ro=.6)]
def 褶纸(a,s,b='#8c6444'):      # 二十四道褶的纸罩，上下各压一条纸边，木座
    return [L(fil([(0,0),(.048,0,.003),(.0505,.010,.006),(.046,.021,.006),(.012,.024,.005),(.0095,.058)]),b,40),L(crv([(.050,.055),(.062,.066),(.069,.092),(.0705,.122),(.068,.158),(.061,.186),(.050,.199)],14),None,44,lit=glow(s,.84,1,.86,tex='褶'),sharp=80,wave=(.042,24,'褶'),rep=24),L([(.010,.052),(.050,.0545)],None,40,lit=glow(s,1,1,1),v=.3),L([(.050,.1985),(.012,.2035)],None,40,lit=glow(s,1,1,1),v=.3),ring(.0505,.0545,.0024,b,40),ring(.0505,.1985,.0024,b,40),L(fil([(.0100,.2030),(.0105,.2055,.001),(.0065,.2085,.002),(.0045,.212,.002),(0,.212)]),b,16)]
def 彩玻璃(a,s,b='#b88a55'):      # 一瓣一瓣的玻璃罩，黄铜座、滚边和小圆顶
    return [L(fil([(0,0),(.0515,0,.003),(.053,.007,.004),(.048,.0125,.003),(.050,.019,.003),(.044,.022)]),b,40),ring(.0485,.0225,.0030,b,40),L(crv([(.046,.023),(.054,.036),(.0585,.064),(.0592,.100),(.0565,.136),(.049,.164),(.034,.184),(.012,.195)],18),None,40,lit=glow(s,.80,1,.82,warm='#fff0c8',tex='瓣'),sharp=80,ro=.22,wave=(.032,14,'瓣'),rep=14),L(fil([(.0185,.1915),(.0175,.1955,.002),(.008,.1985,.003),(.0045,.2015,.002),(.0045,.2025)]),b,24),ball(.0052,(0,.2065,0),b,14)]
def 藤罩(a,s,b='#b98d5a'):      # 编出来的藤罩，滚边，圆鼓的陶座
    return [L(fil([(0,0),(.038,0,.002),(.040,.004)])+crv([(.040,.005),(.0515,.022),(.0535,.042),(.045,.066),(.027,.085),(.015,.094),(.0125,.100)],18),a,40,sharp=60,ro=.38),ring(.0128,.101,.0026,a,24,ro=.38),L([(.0058,.100),(.0058,.150)],BR,14),L(crv([(.0835,.139),(.0825,.160),(.076,.184),(.062,.210),(.042,.231),(.020,.2425)],18),None,44,lit=glow(s,.82,1,.88,tex='藤'),rep=22,sharp=80,ro=.8),L([(0,.150),(.079,.147),(.0825,.140)],None,40,lit=glow(s,1,1,1),v=.5,sharp=20),ring(.0832,.1390,.0034,b,44),ring(.0198,.2432,.0026,b,28),L(fil([(.0185,.2425),(.012,.2475,.004),(0,.2485)]),b,24)]
def 随身灯(a,s,b='#efe6d4'):      # 充电的饭桌小灯：圆饼座、细杆、乳白灯芯、浅碟一样的罩
    return [L(fil([(0,0),(.042,0,.002),(.0452,.004,.003),(.0452,.012,.005),(.038,.0195,.007),(.012,.022,.004),(.0072,.032)]),a,40),ring(.0453,.0045,.0012,BR,40),L([(.0066,.030),(.0062,.160)],a,16),L(fil([(0,.0205),(.0055,.0205),(.0055,.0235,.0015),(0,.0235)]),BR,14,(0,0,.027)),L(fil([(0,.156),(.030,.156,.010),(.0355,.172,.006),(.0355,.198)],5),None,36,lit=glow(s,.95,1,.95),sharp=60,ro=.5),L([(.030,.1965),(.0648,.1925)][::-1],None,40,lit=glow(s,.8,.8,.8),v=.3) if 0 else ring(.0352,.1955,.0016,a,36),L(crv([(.0655,.1935),(.0625,.2000),(.050,.2095),(.030,.2175),(.012,.2205),(0,.221)],12),a,44,sharp=80),under(L([(0,.1990),(.0655,.1935)],a,40)),ring(.0655,.1935,.0016,a,44),L(fil([(.0045,.220),(.0045,.2225,.001),(0,.2245)]),BR,12)]
def under(p):
    P,N,U,I,m=p;s=-1 if N[:,1].mean()>0 else 1;return P,N*s,U,(I[:,::-1] if s<0 else I),m
def plate(w,h,d,r,c,at=(0,0,0),e=.003,ro=.55):
    "圆角板，背贴 z=0，前面的边磨圆"
    n=q(6,2);K=[(x*(w/2-r)+r*np.cos(t),y*(h/2-r)+r*np.sin(t)) for x,y,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)) for t in np.radians(a0+np.linspace(0,90,n+1))];K=np.array(K);m=len(K);NO=np.array([(np.cos(t),np.sin(t)) for a0 in(0,90,180,270) for t in np.radians(a0+np.linspace(0,90,n+1))]);P=[];N=[];I=[]
    Z=[(0,0,0),(0,d-e,0)]+[(e*(1-np.cos(u)),d-e+e*np.sin(u),u) for u in np.linspace(0,np.pi/2,q(4,2))[1:]]
    for ins,z,u in Z: P.append(np.c_[K-NO*ins,np.full(m,z)]);N.append(np.c_[NO*np.cos(u),np.full(m,np.sin(u))])
    for i in range(len(Z)-1):
        for j in range(m): a_,b_=i*m+j,i*m+(j+1)%m;I+=[(a_,b_,b_+m),(a_,b_+m,a_+m)]
    o=len(Z)*m;P.append([[0,0,d]]);N.append([[0,0,1]]);I+=[(o,o-m+j,o-m+(j+1)%m) for j in range(m)];return part(np.concatenate(P)+np.array(at),np.concatenate(N),I,c,ro)
F=R('x',90)   # 转轴朝前
def mv(ps,d): return [(P+np.array(d),N,U,I,m) for P,N,U,I,m in ps]
def 壁_山屋(a='#4f7d62',s='#f7e2ba',b='#a8794f'):   # 雪山村庄：圆木托、黄铜弯臂、麻布罩，跟床头的布罩灯一套
    z=.112;return [L(fil([(0,0),(.048,0),(.052,.012,.006),(.040,.018,.005),(0,.018)]),b,40,(0,.090,0),M=F),disc(.016,.008,BR,(0,.090,.021),F,24),tube(bend([(0,.090,.02),(0,.072,.075),(0,.040,z),(0,.098,z)]),.0052,BR),L(fil([(0,.096),(.010,.096,.003),(.020,.108,.003),(.020,.113,.002),(.010,.114),(.010,.140),(0,.140)]),b,24,(0,0,z)),ball(.0070,(0,.0655,z-.004),BR,14)]+mv(布罩(a,s,b,.084,.056,.128,.272,False),(0,0,z))
def 壁_笠(a='#a65a48',s='#fbeed6',b='#3f4a50'):   # 雪笠村：弯颈吊一顶搪瓷小笠帽，底下乳白小圆灯
    z=.108;return [L(fil([(0,0),(.036,0),(.039,.009,.004),(.028,.015,.005),(0,.015)]),b,36,(0,.235,0),M=F),tube(bend([(0,.235,.012),(0,.262,.030),(0,.368,.050),(0,.372,z),(0,.325,z),(0,.300,z)],20),.0050,b),L(fil([(.0055,.322),(.012,.320,.002),(.0125,.300,.002),(.0105,.292)]),b,24,(0,0,z)),L(crv([(.0905,.2225),(.078,.2335),(.056,.2530),(.034,.2735),(.018,.2900),(.0095,.2965)],14),a,48,(0,0,z),sharp=80,ro=.28),under(L([(0,.258),(.030,.257),(.0905,.2215)],'#f3ead8',44,(0,0,z),sharp=80,ro=.35)),ring(.0905,.2222,.0022,b,48,(0,0,z)),L(fil([(.0190,.262),(.0190,.243,.001),(.0165,.241)][::-1]),BR,24,(0,0,z)),L(arc(.0350,-90,58,18,.2135),None,32,(0,0,z),glow(s,.95,1,.90,pos=.4),sharp=80,ro=.3)]
def 壁_雾(a='#7d6a55',s='#eef1ee',b='#8c6f52'):   # 雾泉乡：窄木板、两只黄铜托、一支长圆的雾面玻璃
    z=.072;r=.040;cap=arc(r,-90,0,8,.095)[:-1]+[(r,.095),(r,.20),(r,.305)]+arc(r,0,90,8,.305)[1:]
    return [plate(.088,.372,.016,.030,b,(0,.200,0)),L(cap,None,36,(0,0,z),glow(s,.80,1,.80,pos=.5,warm='#ffe9c4'),sharp=80,ro=.35)]+[x for y in(.120,.280) for x in(ring(r+.0008,y,.0030,BR,36,(0,0,z),fl=1.6),disc(.0065,.030,BR,(0,y,.022),F,14),disc(.0135,.006,BR,(0,y,.018),F,20))]
def 落地灯(a='#4f7d62',s='#f7e2ba',b='#a8794f'):   # 雪山村庄：三只木脚、黄铜托、大布罩
    o=[]
    for k in range(3):
        t=np.radians(90+120*k);e=np.array([np.cos(t),0,np.sin(t)]);p0=e*.172+[0,.006,0];p1=e*.020+[0,1.075,0];u=(p1-p0)/np.linalg.norm(p1-p0);M=np.stack([np.cross(u,np.cross([0,1,0],u))/np.linalg.norm(np.cross([0,1,0],u)),u,np.cross([0,1,0],u)/-np.linalg.norm(np.cross([0,1,0],u))],1)
        if np.linalg.det(M)<0: M[:,0]*=-1
        H=np.linalg.norm(p1-p0);o.append(L(fil([(0,0),(.0085,0,.002),(.0135,H*.55,.05),(.0125,H,.002),(0,H)]),b,16,p0,M=M));o.append(ball(.0100,p0+[0,.004,0],'#5a4a3c',12))
    o+=[L(fil([(0,1.045),(.030,1.045,.004),(.034,1.060,.004),(.034,1.082,.004),(.012,1.092,.004),(.009,1.110)]),BR,32),L([(.008,1.105),(.008,1.26)],BR,16),ring(.105,.52,.0050,BR,40)]
    return o+布罩(a,s,b,.165,.122,1.165,1.470,False)

def 灯(n,*a):
    "远看：细圈、小旋钮不要，只留大块"
    ps=globals()[n](*a)
    if LV['远']: ps=[p for p in ps if np.ptp(p[0],0).max()>.0262 and not(np.ptp(p[0],0).min()<.0085 and np.ptp(p[0],0).max()<.25 and len(p[3])>=90)]
    A=[p for p in ps if p[4]['名']=='灯罩_发光'];B=[p for p in ps if p[4]['名']!='灯罩_发光'];A.sort(key=lambda p:-np.ptp(p[0],0).prod())      # 发光的合成一块，衬里用主罩那张图最亮的地方
    if len(A)>1:
        o=0;P=[];N=[];U=[];I=[]
        for i,(p,n_,u,f,m) in enumerate(A): P.append(p);N.append(n_);U.append(u if i==0 else np.tile([1/64,.48],(len(p),1)));I.append(np.asarray(f)+o);o+=len(p)
        A=[(np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(I),A[0][4])]
    return A+B
# g=G('家具.glb');g.add(pal(灯('布罩','#5f9490','#f6e3bd')),'现代小灯',(x,高,z));g.save('家具.glb')
