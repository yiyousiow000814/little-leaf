# 一栋房子的正面：照设计数字做。用法：python3 facade.py 17452
exec(open('/tmp/k/head.py').read())
import numpy as np
hid=int(sys.argv[1]);h_=[x for x in json.load(open('/tmp/k/twelve.json')) if x['编号']==hid][0];E_=h_['外观'];ST=json.load(open('/tmp/k/style.json')).get(str(hid),{})
Wd=h_['宽'];HW=Wd/2;R.seed(hid);eave,ridge=E_['屋顶']['檐口'],E_['屋顶']['脊高']
def cl(k,d):return lin(ST.get(k) or d)
def up(c,k):return [x*k for x in c]
PAINT=cl('店面',E_['店面']['颜色']);PAINT2=up(PAINT,1.08);DOOR=up(cl('门',E_['门颜色']),1.15);TIM=cl('梁','85705a');TILE=cl('瓦',E_['屋顶']['瓦'].split('#')[1][:6]);PL=lin('d6ccb4');BRASS=lin('c79a4a');WALL=cl('墙',E_['墙颜色'][1:]);SHUT=up(cl('窗板',E_['窗板颜色'][1:]),1.2)
ZN=lin('8b9598');zt=2.86
S=[w for w in E_['窗'] if w['面']=='S'];SW=[w for w in S if w['层']==1];UW=[w for w in S if w['层']>1];DR=[d for d in E_['门'] if d['面']=='S'][0]
base={l['层']:l['底'] for l in E_['层']}
glass=[];dark=[]
def hor(prof,x0,x1,col,kind=.8,va=.02):extr([(y,z) for y,z in prof],x0,x1,(0,0,0),col,kind,va=va)
FACE=ST.get('面','木板');WS=ST.get('窗式','三扇')
def sheet(x0,x1,z0,z1,y,col,kind,step=.13,uv=None,amp=0.):
    """一整片，边上格子密一点，暗处才算得准"""
    def ax(a,b):
        n=max(1,round((b-a)/step));q=np.linspace(a,b,n+1).tolist();e=[a+.025,b-.025] if b-a>.09 else []
        return sorted(set(round(v,4) for v in q+e))
    X,Z=ax(x0,x1),ax(z0,z1);P=[(x,y+(amp and dis(x,z)),z) for x in X for z in Z];n=len(Z);F=[];U=[]
    for i in range(len(X)-1):
        for j in range(n-1):q=[i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1];F.append(q);U.append([(uv(P[k]) if uv else (P[k][0],P[k][2])) for k in q])
    H.add(P,F,col,[(0,0,0)]*len(P),kind,U)
def boards(x0,x1,z0,z1,y,col):
    # 木板的缝画在着色器里：kind = 1.3 + 板宽，v 从第一块板的边量起
    if x1-x0<.03:return
    n=max(1,round((x1-x0)/ST.get('板宽',.118)));w=(x1-x0)/n;o=R.uniform(0,30)
    sheet(x0,x1,z0,z1,y,vary(col,.02),1.3+w,uv=lambda p:(p[2]+o,p[0]-x0))
def panels(x0,x1,z0,z1,y,col):
    # 嵌板：四边木框，中间一块退进去、四边削薄的板
    if x1-x0<.03:return
    w,h=x1-x0,z1-z0
    if w<.24 or h<.24:box((w-.002,.03,h-.002),(x0+w/2,y+.012,z0+h/2),axis=0 if w>h else 2,col=col,bev=.004);return
    n=max(1,round(w/.62));pw=w/n;cuts=[z0,z1] if h<1.2 else [z0,z0+(z1-z0)*.36,z1];s=.075
    for i in range(n+1):
        x=x0+pw*i;a,b=(max(x0,x-s/2) if 0<i<n else (x0 if i==0 else x1-s)),(min(x1,x+s/2) if 0<i<n else (x0+s if i==0 else x1));box((b-a,.034,h),((a+b)/2,y+.006,z0+h/2),axis=2,col=col,bev=.004)
    for i in range(n):
        a,b=x0+pw*i+(s if i==0 else s/2),x0+pw*(i+1)-(s if i==n-1 else s/2)
        for k,z in enumerate(cuts):
            c=z+s/2 if k==0 else z-s/2 if k==len(cuts)-1 else z;box((b-a,.032,s),((a+b)/2,y+.007,c),axis=0,col=col,bev=.004)
        for k in range(len(cuts)-1):
            c0=cuts[k]+(s if k==0 else s/2);c1=cuts[k+1]-(s if k==len(cuts)-2 else s/2)
            sweep(b-a,c1-c0,[(0,y-.010),(.005,y-.013),(.012,y-.008),(.017,y+.004),(.020,y+.012),(.062,y+.002),(.066,y+.0)],((a+b)/2,0,c0),up(col,1.04),.8,va=.01)
            sheet(a+.066,b-.066,c0+.066,c1-.066,y+.0,vary(col,.03),1.,uv=lambda p,o=R.uniform(0,30):(p[2]+o,p[0]))
def fill(*a):
    if FACE=='灰泥':sheet(a[0],a[1],a[2],a[3]+.16,0.,WALL,.40,amp=1)
    elif FACE=='嵌板':panels(*a)
    else:boards(*a)
from mathutils import noise
def dis(x,z):
    q=V((x*.9+hid,3.1,z*1.1));return (noise.noise(q)*.6+noise.noise(q*2.7)*.3)*.004-.0035
def pilaster(x,w,z0,z1):
    box((w,.05,z1-z0-.25),(x,-.018,(z0+z1)/2+.02),axis=2,col=PAINT,bev=.006,va=.02)
    sweep(w-.07,z1-z0-.36,[(0,-.0435),(.0,-.0475),(.006,-.049),(.012,-.0475),(.016,-.0435)],(x,0,z0+.23),PAINT2,.8,va=.02)
    for zz,h,o in((z0+.055,.11,.014),(z0+.135,.03,.022),(z1-.05,.07,.012),(z1-.105,.022,.02)):box((w+2*o,.05+2*o,h),(x,-.018,zz),axis=0,col=PAINT,bev=.006,va=.02)
dx,dw,dh=DR['中'],DR['宽'],DR['高'];d0,d1=dx-dw/2-.09,dx+dw/2+.09
# 石脚
for a,b in((-HW,dx-dw/2-.055),(dx+dw/2+.055,HW-.04)):
    x=a;L=[]
    while x<b-.01:
        w=min(R.uniform(.42,.74),b-x);w=b-x if b-x-w<.28 else w;L.append((x,w));x+=w
    for x,w in L:box((w-.007,.085,.66),(x+w/2,-.008+R.uniform(-.003,.003),.0+R.uniform(-.0015,.0015)),axis=0,col=PL,bev=.011,kind=.18,va=.055)
    extr([(.03,.375),(-.045,.352),(-.054,.345),(-.054,.333),(.03,.333)],a,b,(0,0,0),PL,.18,va=.02)
box((dw+.12,.36,.17),(dx,.10,-.06),axis=0,col=PL,bev=.014,kind=.2)
FD=json.load(open('/tmp/k/floors.json'))[str(hid)];LOW=-FD['low'];DROP=-FD['door']
for kk in range(max(0,math.ceil((LOW-.30)/.42))): # 地面低，石脚下面再加几层
    for a,b in((-HW,dx-dw/2-.055),(dx+dw/2+.055,HW-.04)):
        x=a-.0
        while x<b-.01:
            w=min(R.uniform(.55,.85),b-x);w=b-x if b-x-w<.3 else w;box((w-.007,.10,.42),(x+w/2,-.012+R.uniform(-.003,.003),-.52-.42*kk),axis=0,col=PL,bev=.011,kind=.18,va=.055);x+=w
if DROP>.19: # 门前石阶，每级一样高
    nst=math.ceil(DROP/.175)-1
    for k in range(1,nst+1):
        ww=dw+.30+.36*k;box((ww,.32*k+.10,.5),(dx,-.03-.32*k/2,-DROP*k/(nst+1)-.25),axis=0,col=PL,bev=.016,kind=.2,va=.03)
if DROP>.60:
    for e in(-1,1):
        x=dx+e*(dw/2+.12);n_=nst+1;L_=.32*nst+.02;a=(x,-.10,.88);b=(x,-L_,.88-DROP*nst/n_+.0)
        tube([(x,-.03,.88),a,b,(x,-L_-.07,b[2]-.05),(x,-L_-.075,b[2]-.12),(x,-L_-.04,b[2]-.15)],.019,IRON,0.,12)
        for q in(.02,.5,.98):
            y=a[1]+(b[1]-a[1])*q;z=a[2]+(b[2]-a[2])*q;st_=min(nst,max(0,int((-y-.0)/.32)+1));zf=-DROP*st_/n_;tube([(x,y,zf-.02),(x,y,z)],.011,IRON,0.,10);tube([(x,y,zf),(x,y,zf+.018)],[.026,.022],IRON,0.,12)
        tube([(x,a[1],a[2]-.42),(x,b[1],b[2]-.42)],.008,IRON,0.,8)
# 木板、立柱：两头和门两边；窗边有位置才放
holes=[(d0+.005,d1-.005,-1,2.27)]+[(w['中']-w['宽']/2-.02,w['中']+w['宽']/2+.02,w['底']-.03,(2.56 if w['底']<.6 else w['底']+w['高']+.05)) for w in SW]
xs=sorted([-HW+.05,HW-.05]+[x for h in holes for x in h[:2]])
for a,b in zip(xs[:-1],xs[1:]):
    m=(a+b)/2;H0=[h for h in holes if h[0]<m<h[1]]
    if not H0:fill(a,b,.375,zt,-.010,PAINT)
    else:
        if H0[0][2]>0:fill(a,b,.375,H0[0][2],-.010,PAINT)
        fill(a,b,H0[0][3],zt,-.010,PAINT)
cand=[(-HW+.105,.19),(HW-.185,.17),(d0-.075,.16),(d1+.075,.16)]
for i,(x,w) in enumerate(cand if FACE!='灰泥' else []):
    if any(h[0]-.07<x+w/2 and h[1]+.07>x-w/2 for h in holes[1:]) or (i>1 and min(abs(x-cand[0][0]),abs(x-cand[1][0]))<.22):continue
    pilaster(x,w,.375,zt)
# 横楣
if FACE!='灰泥':
    hor([(.02,zt-.02),(-.045,zt-.02),(-.045,zt+.0),(-.034,zt+.006),(-.034,zt+.155),(.02,zt+.155)],-HW-.01,HW-.05,PAINT)
    q=[(.02,zt+.15),(-.036,zt+.15)]+[(-.036-.040*math.sin(t),zt+.15+.045*(1-math.cos(t))) for t in np.linspace(0,pi/2,6)][1:]+[(-.080,zt+.200)]+[(-.128,zt+.204)]+arc(-.128,zt+.216,.012,-pi/2,-pi,4)[1:]+[(-.140,zt+.252),(-.150,zt+.262),(-.150,zt+.274),(.02,zt+.312)]
    hor(q,-HW-.025,HW-.045,PAINT)
    hor([(.02,zt+.320),(-.156,zt+.280),(-.160,zt+.266),(-.155,zt+.266),(-.151,zt+.274),(.02,zt+.314)],-HW-.03,HW-.04,lin('8d9094'),.05)
else:
    LT=up(TIM,1.12);SS=lin('d8ccb4')
    if ST.get('木架'): # 楼上的木架一直落到石脚
        box((Wd-.04,.11,.19),(0,-.03,3.13),axis=0,col=LT,bev=.012,kind=1.1)
        for p in(-HW+.09,HW-.09,(d0-.11 if d0>0 else d1+.11)):box((.16,.08,2.66),(p,-.02,1.705),axis=2,col=LT,bev=.010,kind=1.1)
    elif h_['层数']>1:hor([(.02,3.0),(-.030,3.0),(-.040,3.012),(-.040,3.055),(-.052,3.066),(-.052,3.10),(.02,3.13)],-HW-.01,HW-.05,SS,.3)
    for (c,ww,zb_,zt_) in [(w['中'],w['宽']+.15,w['底']-.005,(2.59 if w['底']<.6 else w['底']+w['高']+.08)) for w in SW]+[(dx,dw+.16,.36,2.275)]:
        if ST.get('框')=='石': # 石框：两边长短石，上面一块过梁
            for e in(-1,1):
                z=zb_;k=0
                while z<zt_-.02:
                    h=min(.33,zt_-z);h=zt_-z if zt_-z-h<.12 else h;l=(.20,.13)[k%2];box((l,.06,h-.005),(c+e*(ww/2+l/2+.002),-.012,z+h/2),axis=2,col=SS,bev=.008,kind=.2,va=.05);z+=h;k+=1
            n=5 if ww>1.5 else 3;lw=(ww+.40)/n
            for i in range(n):box((lw-.005,.066,.22),(c-ww/2-.20+lw*(i+.5),-.014,zt_+.115),axis=0,col=SS,bev=.008,kind=.2,va=.05)
        else: # 一根木过梁
            box((ww+.36,.10,.17),(c,-.022,zt_+.09),axis=0,col=LT,bev=.014,kind=1.15)
# 橱窗
zz=2.02
def vbar(x,a,b,w=.05):
    q=[(-w/2,.075),(-w/2,.045)]+arc(-w/2+.012,.045,.012,pi,1.5*pi,3)[1:]+[(-w/2+.017,.026)]+arc(0,.030,.008,1.15*pi,1.85*pi,3)+[(w/2-.017,.026)]+arc(w/2-.012,.045,.012,1.5*pi,2*pi,3)[:-1]+[(w/2,.045),(w/2,.075)]
    if b>a:extr([(p[1],p[0]) for p in q],-(b-a)/2,(b-a)/2,(x,0,(a+b)/2),PAINT2,.8,rot=M(((0,0,-1),(0,1,0),(1,0,0))),va=.02)
    return q
def sash(x,w,a,b,tf=None):
    sweep(w,b-a,[(-.002,.060),(-.002,.042),(.004,.040)]+arc(.014,.049,.009,-pi/2,0,3)+[(.024,.060)],(x,0,a),PAINT2,.8,va=.02,tf=tf)
    if tf is None:glass.append((x-w/2+.012,x+w/2-.012,a+.012,b-.012,.056,R.uniform(-.012,.012),R.uniform(-.009,.009),1))
OP=ST.get('窗打开');BAR=lin('5b5e60') if ST.get('细条')=='铁' else up(PAINT2,1.06)
for sw in SW:
    c,W1,H1=sw['中'],sw['宽'],sw['高'];ZB=sw['底'];ZT=ZB+1.96 if abs(ZB-.55)<.01 else ZB+H1;ZD=ZB-.55;Hh=ZT-ZB;WS=(ST.get('各窗') or [ST.get('窗式','三扇')]*9)[SW.index(sw)];n=3 if W1>=1.9 else 2;pw=W1/n;zz=2.02 if WS in('三扇',) else 9.
    sweep(W1+.15,(H1 if ZD==0 else Hh-.01)+.085,[(-.004,.01),(-.004,-.040)]+arc(.010,-.040,.014,pi,1.5*pi,3)+[(.040,-.054)]+arc(.040,-.044,.010,-pi/2,0,3)+[(.052,-.036),(.066,-.030),(.072,-.022),(.075,.02),(.075,.38)],(c,0,ZB-.005),PAINT2,.8,sides=(1,2,3))
    s=[(.40,.560),(-.075,.545)]+arc(-.085,.532,.013,pi/2,pi,4)[1:]+arc(-.085,.520,.013,pi,1.5*pi,4)+[(-.060,.505),(-.050,.490),(-.038,.480),(.40,.480)]
    extr(s,c-W1/2-.10,c+W1/2+.10,(0,0,ZD),PAINT2,.8,va=.0)
    if WS=='三扇':
        for i in range(1,n):qq=vbar(c-W1/2+pw*i,zz if OP else .55,2.51)
        extr([(p[1]-.002,p[0]) for p in qq],-W1/2,W1/2,(c,0,zz),PAINT2,.8,va=.02)
        for i in range(n):
            x=c-W1/2+pw*(i+.5);sash(x,pw-.05,zz+.025,2.50)
            if not OP:sash(x,pw-.05,.555,zz-.025)
        if OP: # 下半扇往里掀起来，用两条链子挂在天花
            tf=M.Translation((0,.075,zz-.03))@M.Rotation(math.radians(80),4,'X')@M.Translation((0,0,-zz+.03))
            for i in range(n):sash(c-W1/2+pw*(i+.5),pw-.03,.60,zz-.04,tf=tf)
    elif WS=='整片': # 两大片玻璃，框很细，上面不分格
        vbar(c,ZB,ZT,.045)
        for e in(-1,1):sash(c+e*W1/4,W1/2-.045,ZB+.005,ZT-.01)
    elif WS=='细格': # 一格一格的小玻璃，细条
        nx,nz=ST.get('格',(6,5));tk=.011 if ST.get('细条')=='铁' else .015
        sweep(W1,Hh-.005,[(-.002,.075),(-.002,.040),(.004,.036),(.030,.036),(.036,.044),(.036,.075)],(c,0,ZB),BAR,0. if ST.get('细条')=='铁' else .8,va=.0)
        for i in range(1,nx):
            x=c-W1/2+W1*i/nx;k=1.9 if ST.get('粗') and i%ST['粗']==0 else 1.;box((tk*2*k,.034,Hh-.06),(x,.056,ZB+Hh/2),axis=2,col=BAR,bev=.004,kind=0. if ST.get('细条')=='铁' else .8,va=.0)
        for j in range(1,nz):box((W1-.05,.030,tk*2),(c,.057,ZB+(Hh-.005)*j/nz),axis=0,col=BAR,bev=.004,kind=0. if ST.get('细条')=='铁' else .8,va=.0)
        for i in range(nx):
            for j in range(nz):glass.append((c-W1/2+W1*i/nx+.012,c-W1/2+W1*(i+1)/nx-.012,ZB+(Hh-.005)*j/nz+.012,ZB+(Hh-.005)*(j+1)/nz-.012,.062,R.uniform(-.012,.012),R.uniform(-.009,.009),1))
    elif WS=='敞开': # 没有玻璃：四折的木门板收在两边
        for e in(-1,1):
            for k in range(3):
                x=c+e*(W1/2-.022-.044*k);yy=-.13
                for a_,b_ in((-.135,.05),(.135,.05)):box((.034,b_,1.93),(x,yy+a_,1.53),axis=2,col=DOOR,bev=.004)
                for z in(.60,1.18,2.46):box((.034,.225,.075),(x,yy,z),axis=1,col=DOOR,bev=.004)
                box((.016,.225,1.85),(x,yy,1.53),axis=2,col=up(DOOR,1.05),bev=.002)
                for z in(.80,2.25):tube([(x+e*.022,yy+(.16 if k%2 else -.16),z-.045),(x+e*.022,yy+(.16 if k%2 else -.16),z+.045)],.008,IRON,0.,8)
    elif WS=='翻板': # 整块木窗板往上翻，用两根铁撑撑住，当雨棚
        hh=1.02;an=math.radians(ST.get('翻开',72));tf=M.Translation((c,-.060,2.535))@M.Rotation(-an,4,'X')
        nb=round((W1+.10)/.17);bw=(W1+.10)/nb
        for i in range(nb):box((bw-.003,.026,hh),(-(W1+.10)/2+bw*(i+.5),0,-hh/2),axis=2,col=SHUT,bev=.005,tf=tf,va=.05)
        for z in(-.16,-hh+.16):box((W1-.02,.030,.10),(0,.027,z),axis=0,col=SHUT,bev=.006,tf=tf)
        for e in(-1,1):
            box((.045,.006,.42),(e*(W1/2-.16),-.016,-.21),col=IRON,bev=.002,kind=0.,tf=tf);q=tf@V((e*(W1/2-.06),.045,-hh+.18));tube([(c+e*(W1/2-.03),-.045,1.72),tuple(q)],.0085,IRON,0.,8);dome((c+e*(W1/2-.03),-.045,1.72),.018,(0,-1,0),IRON)
    dark.append((c-W1/2-.05,c+W1/2+.05,ZB-.10,ZT+.09))
# 门
sweep(dw+.16,dh+.075,[(-.004,.01),(-.004,-.040)]+arc(.010,-.040,.014,pi,1.5*pi,3)+[(.045,-.054)]+arc(.045,-.044,.010,-pi/2,0,3)+[(.062,-.030),(.074,-.022),(.080,.0),(.080,.38)],(dx,0,.025),PAINT2,.8,sides=(1,2,3))
yd=.085;zb=.04;xw=dw-.012;hs=-1 if (SW[0]['中']>dx) else 1;OA=ST.get('门开',0)
TD=M.Translation((dx+hs*xw/2,yd+.02,0))@M.Rotation(math.radians(-hs*OA),4,'Z')@M.Translation((-dx-hs*xw/2,-yd-.02,0)) if OA else None
N0=len(H.v)
for e in(-1,1):box((.105,.045,dh-.05),(dx+e*(xw/2-.0525),yd,zb+(dh-.05)/2),axis=2,col=DOOR,bev=.005,tf=TD)
for z,h in((zb+.10,.20),(zb+.90,.13),(dh-.07,.115)):box((xw-.208,.043,h),(dx,yd,z),axis=0,col=DOOR,bev=.004,tf=TD)
box((.09,.042,.62),(dx,yd,zb+.52),axis=2,col=DOOR,bev=.004,tf=TD)
for e in(-1,1):
    w=(xw-.21-.09)/2;x=dx+e*(.045+w/2);box((w-.002,.016,.636),(x,yd+.004,zb+.517),axis=2,col=DOOR,bev=.002,tf=TD);box((w-.07,.024,.56),(x,yd-.004,zb+.517),axis=2,col=DOOR,bev=.010,tf=TD)
    sweep(w,.636,[(0,yd-.021),(.006,yd-.024),(.012,yd-.018),(.018,yd-.006)],(x,0,zb+.20),DOOR,.8,tf=TD)
gw,gz0,gz1=xw-.21,zb+.965,dh-.127
sweep(gw,gz1-gz0,[(0,yd-.021),(.006,yd-.026),(.014,yd-.020),(.022,yd-.004)],(dx,0,gz0),DOOR,.8,tf=TD)
dg=(dx-gw/2+.012,dx+gw/2-.012,gz0+.012,gz1-.012,yd-.002,.006,.003,1)
dark.append((d0,d1,0,2.25))
x=dx-hs*(xw/2-.052);tube([(x,yd-.024,1.0),(x,yd-.060,1.02),(x,yd-.066,1.06),(x,yd-.066,1.20),(x,yd-.060,1.24),(x,yd-.024,1.26)],[.008,.009,.0105,.0105,.009,.008],BRASS,0.,12,tf=TD)
for z in(1.0,1.26):dome((x,yd-.0225,z),.019,(0,-1,0),BRASS,h=.35,tf=TD)
box((xw-.03,.003,.13),(dx,yd-.024,zb+.085),col=BRASS,bev=.001,kind=0.,tf=TD)
N1=len(H.v)
# 屋檐
GAB=E_['屋顶']['脊']=='山墙朝街'
if E_.get('木架'):
    WD=TIM;tops=[base[k] for k in base if k>1]+[eave]
    for l in E_['层'][1:]:
        z0=l['底']+(.0 if l['层']>2 else .06);z1=l['底']+l['高']
        if l['层']>2:box((Wd-.04,.10,.17),(0,-.025,l['底']),axis=0,col=WD,bev=.012,kind=1.1)
        cx=sorted(w['中'] for w in UW if w['层']==l['层']);px=[-HW+.09,HW-.09]+[(a+b)/2 for a,b in zip(cx[:-1],cx[1:])]
        for p in px:box((.16,.08,z1-z0-.12),(p,-.02,(z0+z1)/2),axis=2,col=WD,bev=.010,kind=1.1)
if GAB:
    box((Wd+.04,.16,.185),(0,-.055,eave-.125),axis=0,col=TIM,bev=.014,kind=1.2)
    for e in(-1,1):
        z=eave-6.19
        n=[(.02,5.975),(-.125,5.975),(-.125,5.93)]+[(-.125+.075*(1-math.cos(t)),5.93-.095*math.sin(t)) for t in np.linspace(0,pi/2,7)][1:]+[(-.045,5.80),(-.036,5.76),(-.012,5.70),(.02,5.69)]
        extr([(a,b+z) for a,b in n],-.075,.075,(e*(HW-.12),0,0),TIM,1.,va=.03)
        th=math.atan2(ridge-eave,HW);c,s=math.cos(th),math.sin(th);tf=M(((c*e,0,s*e,0),(0,1,0,0),(-s,0,c,ridge),(0,0,0,1)));Ls=HW/c+.24
        box((Ls,.034,.205),(Ls/2,-.135,-.105),axis=0,col=TIM,bev=.006,tf=tf,kind=1.1);box((Ls,.022,.045),(Ls/2,-.160,-.030),axis=0,col=TIM,bev=.007,tf=tf);box((Ls,.02,.022),(Ls/2,-.156,-.190),axis=0,col=TIM,bev=.006,tf=tf);box((Ls,.14,.03),(Ls/2,-.065,-.022),axis=0,col=TIM,bev=.004,tf=tf)
        for d in(.33*Ls,.66*Ls):box((.13,.20,.16),(d,-.075,-.255),axis=1,col=TIM,bev=.012,tf=tf)
        nt=round(Ls/.30);st=Ls/nt
        for i in range(nt):
            x=i*st;Rr=[]
            for xx,lift in((x-.03,.012),(x+st*.55,.026),(x+st+.030,.043)):
                r=[(xx+(-.055*(abs(t)**2.2) if xx>x+st else 0),-.145+.10*t,lift+.034*(1-t*t)) for t in np.linspace(-1,1,7)];r+=[(p[0],p[1],p[2]-.014) for p in r[::-1]];Rr.append([tf@V(p) for p in r])
            H.loft(Rr,[[(0,0,0)]*14]*3,True,True,vary(TILE,.10),.22)
else: # 屋檐朝街：椽子头、檐板、水槽、第一排瓦
    box((Wd,.12,.20),(0,-.04,eave-.30),axis=0,col=TIM,bev=.012,kind=1.1);sl=(ridge-eave)/(h_['深']/2);n=round(Wd/.62)
    rot=M.Rotation(math.atan(sl),3,'X')
    for i in range(n+1):box((.085,.52,.12),(-HW+.06+(Wd-.12)*i/n,-.16,eave-.155),rot=rot,axis=1,col=TIM,bev=.010)
    box((Wd+.1,.03,.16),(0,-.375,eave-.20),axis=0,col=TIM,bev=.006)
    nt=round((Wd+.2)/.20);w=(Wd+.2)/nt
    for i in range(nt):
        x=-HW-.1+w*(i+.5);Rr=[]
        for y in(-.44,-.20,.10):
            r=[(x+w*.5*t,y,eave-.10+(y+.35)*sl+.03*(1-t*t)) for t in np.linspace(-1,1,7)];Rr.append([V(p) for p in r+[(a,b,c-.016) for a,b,c in r[::-1]]])
        H.loft(Rr,[[(0,0,0)]*14]*3,True,True,vary(TILE,.10),.22)
    a=[(-.45+.066*math.cos(t),eave-.19+.066*math.sin(t)) for t in np.linspace(pi,2*pi,11)];b=[(-.45+.060*math.cos(t),eave-.19+.060*math.sin(t)) for t in np.linspace(2*pi,pi,11)]
    H.loft([[V((x,*p)) for p in a+b] for x in(-HW-.12,HW+.12)],[[(0,0,0)]*22]*2,True,True,ZN,.1)
# 招牌
sg=E_['招牌'];xs_,zs=sg['中'],3.62;SG=cl('牌','7a5236')
box((.045,.010,.30),(xs_,-.012,zs-.05),col=IRON,bev=.004,kind=0.)
for z in(zs+.065,zs-.165):dome((xs_,-.017,z),.011,(0,-1,0),IRON)
tube([(xs_,-.01,zs),(xs_,-.80,zs)],.0105,IRON,0.,12);dome((xs_,-.80,zs),.019,(0,-1,0),IRON,h=1.)
tube([(xs_,-.02-.36*t,zs-.17+.155*math.sin(t*pi/2)) for t in np.linspace(0,1,12)],.0075,IRON,0.,10)
tube([(xs_,-.38+(.052-.0050*i)*math.cos(i*.62)-.05,zs-.055+(.052-.0050*i)*math.sin(i*.62)) for i in range(10)],[.006]*9+[.004],IRON,0.,8)
yc=-.465;cz=zs-.36
for e in(-1,1):
    y=yc+e*.21;tube([(xs_+.014*math.cos(t),y,zs-.006+.017*math.sin(t)) for t in np.linspace(0,2*pi,13)],.0035,IRON,0.,6,cap=False)
    tube([(xs_,y+.010*math.cos(t),zs-.045+.030*math.sin(t)) for t in np.linspace(0,2*pi,13)],.0035,IRON,0.,6,cap=False);tube([(xs_,y,cz+.235),(xs_,y,cz+.275)],.0045,IRON,0.,8)
box((.030,.60,.48),(xs_,yc,cz),axis=1,col=SG,bev=.006,kind=1.1)
T=np.linspace(0,2*pi,33)[:-1]
def el(a,b,cx=0,cy=0,rot=0):return [(cx+a*math.cos(t)*math.cos(rot)-b*math.sin(t)*math.sin(rot),cy+a*math.cos(t)*math.sin(rot)+b*math.sin(t)*math.cos(rot)) for t in T]
def motif(name):
    """每个图案几块浅浮雕：(轮廓, 高, 颜色)。画在 0.6 x 0.48 的木牌正中"""
    LF=lin('6f8f45');W_=lin('efe6d2')
    if name=='梨':return [([(math.sin(t)*.098*(1-.36*max(0,math.cos(t))**.8),-.035+math.cos(t)*.150*(1 if math.cos(t)>0 else .66)) for t in T],.013,lin('dba93c')),(el(.045,.019,.062,.140,.2),.007,LF)],[((0,.105),(.006,.135),(.018,.160))]
    if name=='一枝花':return [(el(.040,.052,.085*math.cos(a),.075+.085*math.sin(a)*.9,a),.010+.001*i,lin('d98a7a')) for i,a in enumerate(np.linspace(.3,.3+2*pi,7)[:-1])]+[(el(.034,.034,0,.075),.017,lin('e2b24e')),(el(.060,.022,.060,-.085,.6),.008,LF),(el(.052,.020,-.055,-.115,2.5),.008,LF)],[((0,0),(.006,-.08),(-.004,-.19))]
    if name=='研钵':return [([(-.135,.045),(.135,.045),(.125,.0),(.095,-.075),(.055,-.115),(-.055,-.115),(-.095,-.075),(-.125,.0)],.014,W_),([(-.150,.045),(.150,.045),(.150,.072),(-.150,.072)],.018,W_),([(-.075,-.115),(.075,-.115),(.085,-.145),(-.085,-.145)],.016,W_)],[((.02,.07),(.075,.135),(.115,.180)),((.075,.135),(.115,.180),(.119,.184))]
    if name=='线团':return [(el(.115,.115,0,-.02),.018,lin('c98a5e'))]+[(el(.112-.0*i,.014,0,-.02,a),.020+.002*i,lin('dba57c')) for i,a in enumerate((.5,.9,1.3,-.5,-.95))],[((-.05,-.13),(-.12,-.165),(-.19,-.15),(-.22,-.17))]
    if name=='蒸笼':
        bx=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)];w1=lin('d9b478');w2=lin('b98a55');return [(bx(-.135,.135,-.15,-.075),.014,w1),(bx(-.142,.142,-.085,-.068),.018,w2),(bx(-.135,.135,-.068,.005),.014,w1),(bx(-.142,.142,-.004,.013),.018,w2),([(-.135,.013),(.135,.013),(.115,.045),(.06,.062),(-.06,.062),(-.115,.045)],.016,w1),(el(.018,.012,0,.070),.018,w2)],[((-.05,.10),(-.065,.125),(-.045,.15),(-.06,.18)),((.045,.10),(.03,.125),(.05,.15),(.035,.18))]
    if name=='茶壶':
        TP=lin('7d8a78');return [(el(.118,.092,-.005,-.045),.018,TP),([(.09,-.05),(.115,-.055),(.165,.035),(.180,.075),(.158,.075),(.135,.035),(.095,.005)],.013,TP),([(-.055,.040),(.045,.040),(.030,.068),(-.040,.068)],.014,up(TP,1.12)),(el(.014,.014,-.005,.078),.018,up(TP,1.12)),([(-.065,-.128),(.055,-.128),(.050,-.146),(-.060,-.146)],.014,up(TP,.9))],[tuple((-.105-.062*math.sin(t),-.040-.058*math.cos(t)*-1) for t in np.linspace(.15,pi-.15,9)),((-.03,.10),(-.045,.125),(-.025,.15),(-.04,.18))]
    if name=='麦穗结面包':
        CR=lin('c98a45');return [(el(.050,.030,.105*math.cos(a),-.025+.080*math.sin(a),a+pi/2+.45),.016+.002*(i%2),up(CR,(1.,1.18)[i%2])) for i,a in enumerate(np.linspace(0,2*pi,13)[:-1])]+[(el(.017,.040,.11,.125,-.35),.012,lin('d9b45c')),(el(.015,.036,.075,.140,.05),.012,lin('d9b45c')),(el(.015,.034,.145,.10,-.8),.012,lin('d9b45c'))],[]
    if name=='齿轮':
        IR=lin('8d9294');p=[]
        for i in range(12):
            for d,q in((-.30,.84),(-.18,1.),(.18,1.),(.30,.84)):a=2*pi*(i+d)/12;p.append((-.02+.142*q*math.cos(a),-.015+.142*q*math.sin(a)))
        return [(p,.012,IR),(el(.088,.088,-.02,-.015),.017,up(IR,1.15)),(el(.034,.034,-.02,-.015),.021,lin('c79a4a')),(el(.050,.050,.135,.105),.013,lin('c79a4a')),(el(.018,.018,.135,.105),.019,IR)],[]
    if name=='衬衫':
        C1=lin('efe6d2');return [([(-.075,-.165),(.075,-.165),(.082,.02),(.135,-.045),(.178,-.005),(.095,.115),(.040,.140),(0,.112),(-.040,.140),(-.095,.115),(-.178,-.005),(-.135,-.045),(-.082,.02)],.013,C1),([(-.046,.142),(-.008,.112),(-.030,.072),(-.062,.118)],.020,up(C1,.9)),([(.046,.142),(.008,.112),(.030,.072),(.062,.118)],.020,up(C1,.9))]+[(el(.007,.007,0,z),.019,lin('8a5238')) for z in(.04,-.01,-.06,-.11)],[]
    bx=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)];HN=lin('d9b478');RD=lin('c56a4c');SV=lin('a9b0b1');GD=lin('dba93c')
    if name=='果酱瓶':return [([(-.095,-.15),(.095,-.15),(.115,-.125),(.115,.045),(.085,.075),(-.085,.075),(-.115,.045),(-.115,-.125)],.015,RD),(bx(-.095,.095,.080,.125),.018,HN),(el(.062,.055,0,-.040),.019,W_),(el(.030,.034,0,-.045),.023,up(RD,1.1))],[]
    if name=='杯子蛋糕':return [([(-.075,-.16),(.075,-.16),(.110,-.02),(-.110,-.02)],.013,HN),(el(.135,.050,0,.005),.018,W_),(el(.100,.045,0,.055),.021,W_),(el(.058,.038,0,.100),.024,W_),(el(.026,.026,0,.145),.026,RD)],[((-.045,-.15),(-.062,-.04)),((0,-.15),(0,-.04)),((.045,-.15),(.062,-.04))]
    if name=='汤碗和勺':return [([(-.155,.0),(.115,.0),(.105,-.065),(.060,-.120),(-.100,-.120),(-.145,-.065)],.016,W_),(bx(-.070,.030,-.145,-.115),.014,W_),(el(.133,.022,-.020,.004),.018,GD),(el(.030,.045,.150,-.075,.0),.014,SV),(bx(.142,.158,-.04,.150),.012,SV)],[((-.075,.05),(-.09,.08),(-.065,.11),(-.08,.145)),((.02,.05),(.005,.08),(.03,.11),(.015,.145))]
    if name=='铅笔':
        c_,s_=math.cos(.9),math.sin(.9);t_=lambda P:[(x*c_-y*s_,x*s_+y*c_) for x,y in P];return [(t_(bx(-.105,.110,-.030,.030)),.016,GD),(t_(bx(-.140,-.105,-.031,.031)),.018,SV),(t_(bx(-.170,-.140,-.029,.029)),.016,lin('d98a7a')),(t_([(.110,-.030),(.175,0),(.110,.030)]),.014,HN),(t_([(.152,-.011),(.178,0),(.152,.011)]),.018,lin('4a4038'))],[]
    if name=='篮子':return [([(-.130,.0),(.130,.0),(.100,-.140),(-.100,-.140)],.015,HN),(bx(-.142,.142,-.008,.020),.020,lin('b98a55'))]+[(bx(-.118+.009*i,.118-.009*i,-.045-.035*i,-.035-.035*i),.019,lin('b98a55')) for i in range(3)],[tuple((.115*math.cos(t),.02+.135*math.sin(t)) for t in np.linspace(0,pi,13))]
    if name=='蜡烛':return [(bx(-.032,.032,-.10,.060),.016,W_),(el(.100,.026,0,-.120),.014,GD),(el(.016,.036,0,.125),.014,lin('e8963a')),(el(.008,.018,0,.115),.018,lin('f6e08a')),(el(.022,.022,.105,-.105),.012,GD)],[((0,.058),(0,.090))]
    if name in('剪刀','剪刀和梳子'):
        d_=-.035 if name!='剪刀' else 0;q=[(el(.036,.044,d_+e*.052,-.110,e*.25),.014,lin('8a5238')) for e in(-1,1)]+[(el(.020,.027,d_+e*.052,-.110,e*.25),.0165,SG) for e in(-1,1)]+[([(d_+e*.030,-.070),(d_+e*.044,-.076),(d_-e*.052,.150),(d_-e*.070,.130)],.013+.003*(e>0),SV) for e in(-1,1)]+[(el(.010,.010,d_,-.005),.020,GD)]
        if name!='剪刀':q+=[(bx(.110,.135,-.15,.15),.014,HN)]+[(bx(.135,.170,-.146+.027*i,-.133+.027*i),.012,HN) for i in range(11)]
        return q,[]
    if name=='饭团':return [([(0,.135),(.045,.120),(.140,-.060),(.140,-.105),(.110,-.130),(-.110,-.130),(-.140,-.105),(-.140,-.060),(-.045,.120)],.016,W_),(bx(-.055,.055,-.130,-.030),.020,lin('4c5a48'))],[]
    if name=='糖果':return [(el(.075,.068),.018,RD)]+[(el(.014,.070,-.028+.028*2*i,0,.35),.021,W_) for i in range(2)]+[([(e*.070,.012),(e*.165,.075),(e*.150,0),(e*.165,-.075),(e*.070,-.012)],.013,up(RD,1.12)) for e in(-1,1)],[]
    if name=='相机':return [(bx(-.150,.150,-.105,.070),.015,lin('6b5a4a')),(bx(-.050,.050,.070,.112),.014,lin('6b5a4a')),(bx(-.150,.150,.030,.070),.019,SV),(el(.070,.070,0,-.022),.022,SV),(el(.052,.052,0,-.022),.026,lin('4a5a68')),(el(.018,.018,-.018,-.002),.029,lin('c9dbe2')),(el(.014,.014,.112,.050),.024,GD)],[]
    if name=='打开的书':return [([(e*.004,-.100),(e*.080,-.080),(e*.170,-.100),(e*.170,.090),(e*.080,.110),(e*.004,.090)],.013+.002*(e>0),W_) for e in(-1,1)]+[([(e*.0,-.118),(e*.180,-.118),(e*.180,-.104),(e*.0,-.104)],.011,lin('8a5238')) for e in(-1,1)],[]
    if name=='台灯':return [([(-.060,.150),(.030,.150),(.105,.020),(-.135,.020)],.017,GD),(bx(-.022,-.008,-.120,.020),.012,lin('6a6e72')),(el(.085,.022,-.015,-.130),.016,lin('6a6e72')),(el(.030,.014,-.015,.008),.014,lin('f6e8b0'))],[((.050,.02),(.050,-.045))]
    return [],[]
mot,line=motif(ST.get('图案',sg['样子']))
for e in(-1,1):
    rot=M.Rotation(e*pi/2,4,'Z');tf=M.Translation((xs_+e*.015,yc,cz-.24))@rot
    sweep(.61,.49,[(0,.002),(0,-.010),(.006,-.014),(.022,-.014),(.028,-.010),(.032,.001)],(0,0,-.005),SG,.9,tf=tf)
    for pts,h,col in mot:
        p=[];                                                       # 轮廓加密，圆一点
        for i,a in enumerate(pts):
            b=pts[(i+1)%len(pts)];k=max(1,int(math.dist(a,b)/.03));p+=[(a[0]+(b[0]-a[0])*t/k,a[1]+(b[1]-a[1])*t/k) for t in range(k)]
        p=np.array(p);c0=p.mean(0);o=STEP;STEP=9.
        H.loft([[tf@V((c0[0]+(q[0]-c0[0])*kk,-.0005-d,c0[1]+(q[1]-c0[1])*kk+.24)) for q in p] for kk,d in((1.,0),(.93,h*.55),(.80,h*.9),(.5,h),(.12,h*1.02))],[[(0,0,0)]*len(p)]*5,True,True,col,.1);STEP=o
    for l in line:tube([tf@V((a,-.010,b+.24)) for a,b in l],.0075,lin('5d3e29') if sg['样子']!='一枝花' else lin('6f8f45'),0.,8)
# 布棚的铁件
aw=(dict(从=ST['棚位'][0],到=ST['棚位'][1]) if ST.get('棚位') else E_.get('布棚')) if not ST.get('没棚') else None
if aw:
    xa,xb=aw['从'],aw['到'];out=ST.get('棚伸出',1.4);low=2.95-.52*out/1.4
    tube([(xa,-.10,2.965),(xb,-.10,2.965)],.040,lin('e9e0cd'),.1,16)
    for e in(xa+.02,xb-.02):box((.030,.13,.12),(e,-.065,2.965),col=IRON,bev=.012,kind=0.)
    tube([(xa+.01,-out,low),(xb-.01,-out,low)],.0165,lin('e9e0cd'),0.,12)
    for x,e in((xa+.12,1),(xb-.12,-1)):
        box((.05,.016,.14),(x,-.030,2.50),col=IRON,bev=.004,kind=0.)
        k=out/1.4;el_=(x+e*(.20+.35*(1-k)),-.74*k,2.50);tube([(x,-.04,2.50),el_],[.013,.011],IRON,0.,10);tube([el_,(x+e*.02,-out+.015,low+.015)],[.011,.010],IRON,0.,10)
        tube([(el_[0],el_[1],el_[2]-.022),(el_[0],el_[1],el_[2]+.022)],.019,IRON,0.,12);dome((el_[0],el_[1],el_[2]+.022),.019,(0,0,1),IRON,h=.4)
if ST.get('雨披'): # 窗和门上面一条小瓦檐：两行瓦，四根木撑
    xa_,xb_=-HW+.05,HW-.12;sl=math.radians(27);tf=M.Translation((0,-.02,2.985))@M.Rotation(sl,4,'X');Lh=.62
    box((xb_-xa_,Lh,.024),((xa_+xb_)/2,-Lh/2,-.012),axis=0,col=TIM,bev=.004,tf=tf);box((xb_-xa_+.02,.03,.10),((xa_+xb_)/2,-Lh-.005,-.03),axis=0,col=TIM,bev=.006,tf=tf)
    for k in range(5):
        x=xa_+.10+(xb_-xa_-.20)*k/4;box((.065,Lh,.07),(x,-Lh/2,-.058),axis=1,col=TIM,bev=.008,tf=tf);tube([(x,-.03,2.44),(x,-.18,2.55),(x,-.42,2.72)],.022,TIM,1.,8)
    nt=round((xb_-xa_)/.20);w_=(xb_-xa_)/nt
    for r_ in range(3):
        for i in range(nt+(r_%2)):
            x=xa_+w_*(i+(0 if r_%2 else .5));hw_=w_*.49
            if r_%2 and i in(0,nt):hw_*=.5;x+=hw_ if i==0 else -hw_
            y0_=-.03-.205*r_;Rr=[]
            for y,lift in((y0_-.255,.034),(y0_-.10,.024),(y0_,.012)):
                p=[(x+hw_*t,y+(-.022*(1-t*t) if y<y0_-.2 else 0),lift+.007*(1-t*t)) for t in np.linspace(-1,1,5)];Rr.append([tf@V(q) for q in p+[(a_,b_,c_-.013) for a_,b_,c_ in p[::-1]]])
            H.loft(Rr,[[(0,0,0)]*10]*3,True,True,vary(TILE,.10),.22)
# 雨水管：右边接缝；最左一栋左边也有水槽
px,py=HW+.025,-.105;hz=eave-6.19
for (w0,w1,a,b) in((.30,.32,6.02,5.98),(.30,.27,5.98,5.90),(.27,.13,5.90,5.72),(.115,.105,5.72,5.60)):
    H.loft([[V((px+sx*w/2,py+sy*w*.32,z+hz)) for sx,sy in((-1,-1),(-.8,-1.12),(.8,-1.12),(1,-1),(1,1),(-1,1))] for w,z in((w0,a),(w1,b))],[[(0,0,0)]*6]*2,True,True,ZN,.1)
tube([(px,py,5.64+hz),(px,py,.02)],.041,ZN,.08,16);tube([(px,py,.36),(px,py,-LOW-.1)],.050,IRON,0.,16)
for z in [q for q in(5.45+hz,3.72,1.95,.38) if q<=5.45+hz]:tube([(px,py,z-.016),(px,py,z+.016)],.0475,ZN if z>.5 else IRON,0.,16);box((.018,.11,.03),(px,py+.05,z),col=IRON,bev=.003,kind=0.);dome((px+.048,py-.01,z),.009,(1,0,0),IRON)
for z in [q for q in(4.55,2.80) if q<5.3+hz]:tube([(px,py,z-.05),(px,py,z+.05)],.0455,ZN,0.,16)
# 门灯
if E_.get('门灯'):
    x=E_['门灯']['中']+(.17 if SW[0]['中']>dx else -.17)*(abs(E_['门灯']['中']-xs_)<.1);yl,zl=-.20,2.24
    box((.035,.008,.17),(x,-.040,zl+.20),col=IRON,bev=.003,kind=0.)
    tube([(x,-.04,zl+.17),(x,-.10,zl+.25),(x,-.17,zl+.262),(x,yl,zl+.235),(x,yl,zl+.20)],.0072,IRON,0.,10)
    for r0,r1,a,b in((.018,.105,.205,.130),(.105,.108,.130,.118),(.060,.052,-.110,-.128),(.02,.012,-.128,-.155)):
        H.loft([[V((x+r*math.cos(t+pi/6),yl+r*math.sin(t+pi/6),zl+z)) for t in np.linspace(0,2*pi,7)[:-1]] for r,z in((r0,a),(r1,b))],[[(0,0,0)]*6]*2,True,True,IRON,0.)
    for t in np.linspace(0,2*pi,7)[:-1]:tube([(x+.088*math.cos(t+pi/6),yl+.088*math.sin(t+pi/6),zl+.12),(x+.058*math.cos(t+pi/6),yl+.058*math.sin(t+pi/6),zl-.112)],.0050,IRON,0.,6)
# 楼上的窗
KEEP=GT;win=[]
for i,w in enumerate(UW):
    z=base[w['层']]+w['底'];GT=(w['中'],0,z)
    for g in window(bool(w.get('花箱')),hid*10+i,W=w['宽'],shutters=bool(w.get('窗板'))):
        cx,y,gz,gw_,gh,a,b=g;glass.append((w['中']+cx-gw_/2-.004,w['中']+cx+gw_/2+.004,z+gz+.036,z+gz+.044+gh,y,a*3,b*3,0))
    win.append(dict(中=w['中'],底=z,宽=w['宽'],花箱=bool(w.get('花箱'))))
GT=(0,0,0)
# 灰泥墙
z0=3.0;gx=sorted(set(np.round(np.linspace(-HW+.001,HW-.001,round(Wd/.14)),4).tolist()+[round(w['中']+s*(w['宽']/2+.04),4) for w in UW for s in(-1,1)]))
gz=sorted(set(np.round(np.linspace(z0,ridge if GAB else eave,round((ridge-z0)/.14)),4).tolist()+[round(base[w['层']]+w['底']+k,4) for w in UW for k in(-.04,1.49)]))
I={};P=[];F=[];U=[]
for i,x in enumerate(gx):
    for j,z in enumerate(gz):I[i,j]=len(P);P.append((x,dis(x,z),z))
for i in range(len(gx)-1):
    for j in range(len(gz)-1):
        cx=(gx[i]+gx[i+1])/2;c=(gz[j]+gz[j+1])/2
        if any(abs(cx-w['中'])<w['宽']/2+.03 and -.04<c-base[w['层']]-w['底']<1.49 for w in UW):continue
        if GAB and gz[j+1]>ridge-(ridge-eave)/HW*max(abs(gx[i]),abs(gx[i+1]))+.10 and c>eave:continue
        f=[I[i,j],I[i+1,j],I[i+1,j+1],I[i,j+1]];F.append(f);U.append([(P[k][0],P[k][2]) for k in f])
H.add(P,F,WALL,[(0,0,0)]*len(P),.40,U)
o=H.obj('h');bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40));m=o.modifiers.new('w','WEIGHTED_NORMAL');m.keep_sharp=True;bpy.ops.object.modifier_apply(modifier='w')
# 暗处：算到顶点上
def blk(vs):
    m=bpy.data.meshes.new('b');m.from_pydata(vs,[],[(0,1,2,3)]);q=bpy.data.objects.new('b',m);sc.collection.objects.link(q)
blk([(-9,-9,-DROP-.03),(9,-9,-DROP-.03),(9,.1,-DROP-.03),(-9,.1,-DROP-.03)])
for a,b,c,d in dark:blk([(a,.9,c),(b,.9,c),(b,.9,d),(a,.9,d)])
if aw:blk([(xa,-.1,2.99),(xb,-.1,2.99),(xb,-out,low+.02),(xa,-out,low+.02)])
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24;me=o.data
mt=bpy.data.materials.new('a');mt.use_nodes=True;t=mt.node_tree;t.nodes.clear()
a1=t.nodes.new('ShaderNodeAmbientOcclusion');a1.inputs['Distance'].default_value=.09;a2=t.nodes.new('ShaderNodeAmbientOcclusion');a2.inputs['Distance'].default_value=.6
cb=t.nodes.new('ShaderNodeCombineColor');em=t.nodes.new('ShaderNodeEmission');ou=t.nodes.new('ShaderNodeOutputMaterial')
t.links.new(a1.outputs['AO'],cb.inputs[0]);t.links.new(a2.outputs['AO'],cb.inputs[1]);t.links.new(cb.outputs[0],em.inputs[0]);t.links.new(em.outputs[0],ou.inputs[0]);me.materials.append(mt)
ca=me.color_attributes.new('ao','FLOAT_COLOR','CORNER');me.color_attributes.active_color=ca
bpy.ops.object.bake(type='EMIT',target='VERTEX_COLORS')
me.calc_loop_triangles();n=len(me.loop_triangles)*3;li=np.empty(n,'i');me.loop_triangles.foreach_get('loops',li);vi=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vi)
def at(a,k,sz):q=np.empty(sz*k,'f');a.foreach_get(('vector' if k==3 else 'color') if k>1 else 'value',q);return q.reshape(-1,k)
co=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);no=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)
ao=at(me.color_attributes['ao'].data,4,len(me.loops));col=at(me.color_attributes['Col'].data,4,len(co));kd=at(me.attributes['kind'].data,1,len(co));uv=np.empty(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
isl=np.floor(uv[:,0]/50);uv=uv.copy();uv[:,0]=uv[:,0]-isl*50+isl*.377%2;lk=np.empty(len(me.polygons)*1,'i');kl=np.array([d.value for d in me.attributes['kind'].data]);uv[:,1]+=np.where(kl[vi]>1.28,0,isl*.1618%.5)
Z=dict(v=co[vi[li]],n=no[li],uv=uv[li],c=np.c_[col[vi[li]][:,:3],ao[li][:,1]],u2=np.c_[kd[vi[li]][:,0],ao[li][:,0]])
q=(vi[li]>=N0)&(vi[li]<N1);assert (q.reshape(-1,3).all(1)==q.reshape(-1,3).any(1)).all()
hx,hy=dx+hs*xw/2,yd+.02;t_=math.radians(hs*OA);R_=np.array([[math.cos(t_),-math.sin(t_),0],[math.sin(t_),math.cos(t_),0],[0,0,1]])
np.savez(f'/tmp/k/out/f{hid}.npz',**{k:a[~q] for k,a in Z.items()})
D_={k:a[q] for k,a in Z.items()};D_['v']=(D_['v']-[hx,hy,0])@R_.T;D_['n']=D_['n']@R_.T;np.savez(f'/tmp/k/out/door{hid}.npz',**D_)
json.dump(dict(x=round(hx,4),深=round(hy,4),宽=round(xw,4),高=round(dh,3),朝=-hs,开=OA,玻璃=[dg[0]-hx,dg[1]-hx,dg[2],dg[3],dg[4]-hy]),open(f'/tmp/k/out/door{hid}.json','w'),ensure_ascii=False)
json.dump(dict(glass=glass,dark=dark,win=win,awn=[xa,xb,out,low] if aw else None),open(f'/tmp/k/out/f{hid}.json','w'),ensure_ascii=False)
print(hid,'三角',n//3)
