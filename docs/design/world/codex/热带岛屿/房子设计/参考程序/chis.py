# 热带岛屿：照 isl/spec.json 画每一栋的外观。CFG=chis python3 town.py 热带岛屿 视角 大小 采样
exec(open('/tmp/t/c_热带岛屿.py').read())
import sys as _s,json as _j,os as _o
_s.path.insert(0,'/mnt/project-files/story/好走的地形/程序/')
import roadh as _r;_D='/tmp/h/isl/D2/';GRID=_r.Ground(_D,(6380,14440,7340,15440),png='/tmp/h/isl/h_full.png')
_old=house;SP=_j.load(open('/tmp/h/isl/spec.json'));VWN=_s.argv[2];_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(VWN);DONE=set()
MW={'#e9e0cd':'w0','#e8d5c2':'w1','#dfe0cb':'w2'};MR={'#a89d88':'ro','#978b76':'ro1','#b8aa8c':'ro2'};MS={'#c79a58':'v0','#d3ab6c':'v1','#b08a56':'v2','#a59676':'v3'}
CL={'#3f7f8f':'k0','#c56a45':'k1','#e2b254':'k2','#d9798a':'k3','#6f9a5a':'k4','#4d6f9a':'k5','#e9dcc0':'k6'};FC=['ham','cn0','cn1','cn2','cn3']
_PRE=PRE
def PRE(E):
    _PRE(E)
    for c,n in CL.items():E['mat'](n,c,var=.08)
    E['mat']('grass_','#8db458',var=.1)
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and CLR.get('keep') and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
def _clr(x,y,wide=6):
    if not CLR:return False
    c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(x-c[0])*dx+(y-c[1])*dy,abs((x-c[0])*dy-(y-c[1])*dx);return -9<p<n+1 and o<wide+max(p,0)*.45
for _n in('broad','coco'):
    def _w(fn):
        return lambda E,x,y,*a,**k:None if _clr(x,y) else fn(E,x,y,*a,**k)
    setattr(shu,_n,_w(getattr(shu,_n)))
_HE=HEDGE
def HEDGE(E,f,L_,z0,z1,ht):
    p=f(L_/2,0,0) if not isinstance(L_,(list,tuple)) else f(*L_[0][:2],0)
    if CLR and _clr(p[0],p[1],3):ht*=.45
    return _HE(E,f,L_,z0,z1,ht)
def bx3(f,m,q,z0,z1):f.box(m,q[0],-q[3],z0,q[2],-q[1],z1)
def roof_(f,S,k,rm,W=None):
    a,b,c,d=k['范围'];w,l=c-a,d-b;x,y=(a+c)/2,-(b+d)/2;g=lambda u,v,z=0:f(u+x,v+y,z)
    class Q:                       # 屋顶程序画在原点，搬到这一块的中间
        def __call__(s,u,v,z=0):return f(u+x,v+y,z)
        def quad(s,m,P):return f.quad(m,[(p[0]+x,p[1]+y,p[2]) for p in P])
        def box(s,m,u0,v0,z0,u1,v1,z1):return f.box(m,u0+x,v0+y,z0,u1+x,v1+y,z1)
        def cyl(s,m,A,B,*r):return f.cyl(m,(A[0]+x,A[1]+y,A[2]),(B[0]+x,B[1]+y,B[2]),*r)
        def __getattr__(s,n):return getattr(f,n)
    q=Q();S=dict(S,eave=k['檐']);fang.roof(q,S,rm,w,l,k['墙顶'],w>=l,'hip','po2')
    if '小屋顶' in k:
        m=min(w,l);kk=k['小屋顶']['宽'];ph=m*S['pitch'];WW=(w-m+kk,kk) if w>=l else (kk,l-m+kk);zz=k['墙顶']+ph-kk*S['pitch']+.42;q.box('dark',-WW[0]/2+.1,-WW[1]/2+.1,zz-.6,WW[0]/2-.1,WW[1]/2-.1,zz);fang.roof(q,dict(S,eave=.42,th=.1),rm,WW[0],WW[1],zz,WW[0]>=WW[1],'hip','po2')
def furn_(E,f,s,R,far=False):     # 敞厅里看得到的家具，照位置放个大概的样子
    LOW=('桌','几','台','盘','床','架','柜','箱','凳')
    for r in s['里面'][0]['房间']:
        if r['类']=='bath':continue
        for t in r.get('地席',[]):bx3(f,CL[t['颜色'][0]],t['范围'],.0,.02);q=t['范围'];bx3(f,'ham',[q[0]+.14,q[1]+.14,q[2]-.14,q[3]-.14],.01,.03)
        for g in r['家具']:
            q=g['范围'];n=g['东西'];h=g['高'];x,y=(q[0]+q[2])/2,-(q[1]+q[3])/2;w,d=q[2]-q[0],q[3]-q[1];m=R.choice(['cn0','cn1','cn2','cn3','k3','k4'])
            if '床' in n and '吊' not in n:bx3(f,'fl',q,h-.12,h-.04);bx3(f,'k6',q,h-.04,h+.04);bx3(f,R.choice(['k0','k1','k2','k3','k4']),[q[0]+.05,q[1]+.1,q[2]-.05,q[3]-.5] if d>w else [q[0]+.5,q[1]+.05,q[2]-.05,q[3]-.05],h+.02,h+.09)
            elif n=='长吊床':
                A,B=((q[0]+.1,y,h),(q[2]-.1,y,h)) if w>d else ((x,-q[3]+.1,h),(x,-q[1]-.1,h));hammock(f,A,B,R)
                for p in(A,B):
                    for e in(-.4,.4):f.cyl('po',p,(p[0]+(0 if w>d else e),p[1]+(e if w>d else 0),0),.035,6)
            elif n in('藤椅圈','长矮桌','小矮桌','花串桌','贝壳分拣桌','海图矮桌','鼓圈','船板矮桌','风筝台','贝壳海图','听雨桌','刻勺桌'):
                r_=min(w,d)*.24;f.cyl('fl',(x,y,.3),(x,y,.38),r_*1.3,18)
                f.cyl('po2',(x,y,0),(x,y,.3),.1,8)
                for k in range(4):a=k*math.pi/2+.7;u,v=x+math.cos(a)*w*.4,y+math.sin(a)*d*.4;f.cyl(['k1','k0','k2','k3'][k],(u,v,0),(u,v,.1 if n!='藤椅圈' else .4),.22,14);n=='藤椅圈' and f.cyl('v1',(u+math.cos(a)*.2,v+math.sin(a)*.2,.4),(u+math.cos(a)*.24,v+math.sin(a)*.24,.8),.2,10)
                for k in range(3):f.ball(R.choice(['org','lem','cn0']),(x+R.uniform(-.15,.15),y+R.uniform(-.1,.1),.43),.06,1,8)
            elif n=='大叶盆栽':
                f.cyl('jarc',(x,y,0),(x,y,.34),.16,12,.2)
                for k in range(9):a=k*2.4;f.ball(R.choice(['rt0','rt1','rt2']),(x+.24*math.cos(a),y+.24*math.sin(a),.62+.09*(k%4)),.13,.6,7)
            elif '灶' in n:bx3(f,'w0',q,0,h);f.cyl('dark',(x,y,h),(x,y,h+.14),.17,14,.22)
            elif n=='独木舟骨架':bx3(f,'v2',[q[0]+.1,q[1]+.15,q[2]-.1,q[3]-.15],.35,.7)
            elif n=='长桌和长凳':table(E,f,q[0],q[2],y,0,R)
            elif '桨' in n or n in('冲浪板',):
                for k in range(3):u=q[0]+w*(k+.5)/3;v=y;f.box(['k2','k0','k3'][k],u-.1 if w>d else x-.02,(v-.02) if w>d else -q[3]+d*(k+.5)/3-.1,.05,u+.1 if w>d else x+.02,v+.02 if w>d else -q[3]+d*(k+.5)/3+.1,h)
            elif h>1.4:
                for e in(0,1):u,v=(q[0]+e*w,y) if w>d else (x,-q[1]-e*d);f.cyl('v0',(u,v,0),(u,v,h),.025,6)
                bx3(f,m,q if min(w,d)<.1 else [x-w*.42 if w>d else x-.03,-y-.03 if w>d else -y-d*.42,x+w*.42 if w>d else x+.03,-y+.03 if w>d else -y+d*.42],h-.8,h-.05)
            elif '缸' in n:jar(f,x,y,0,h*.85)
            else:
                for z in((.3,h) if h>.6 else (h,)):bx3(f,'fl',q,z-.05,z)
                for u in(q[0]+.05,q[2]-.05):
                    for v in(-q[1]-.05,-q[3]+.05):f.cyl('v0',(u,v,0),(u,v,h),.025,5)
                k=max(2,int(max(w,d)/.3))
                for j in range(k):t=(j+.5)/k;u,v=(q[0]+w*t,y) if w>d else (x,-q[3]+d*t);f.cyl(R.choice(['cn0','cn1','cn2','v1','jarc','k4']),(u,v,h),(u,v,h+R.uniform(.08,.2)),.07,9,.09)
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];x-=ox;y-=oy;rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);z0=s['位置']['一楼地板海拔'];f=E['Fr'](x,y,a,z0);X=s['外观'];near=E['nr'](x,y,62);det=E['nr'](x,y,140);NI=E['NIGHT'];R=random.Random(s['编号']);H=E['H'];L=X['层'][0]['范围组'];S=dict(fang.S0,**BASE)
    rm=MR[X['屋顶']['颜色']];wl=MW[X['墙']['颜色']];sc=MS[X['窗板颜色']];sp=MS[s['里面'][0]['隔墙料']]
    for k in X['屋顶']['块']:roof_(f,S,k,rm)
    pil=X['底座']['种']=='木桩'
    for q in L:
        w,d=q[2]-q[0],q[3]-q[1]
        if pil:
            bx3(f,'fl',[q[0]-.1,q[1]-.1,q[2]+.1,q[3]+.1],-.2,0)
            for i in range(int(w/2.4)+1):
                for j in range(int(d/2.4)+1):u,v=q[0]+.1+(w-.2)*i/int(w/2.4),-q[1]-.1-(d-.2)*j/int(d/2.4);f.cyl('po',(u,v,-6),(u,v,-.1),.12,7)
        else:bx3(f,'st',[q[0]-.12,q[1]-.12,q[2]+.12,q[3]+.12],-4,-.02);bx3(f,'fl',q,-.02,.004)
    if not det:
        for q in L:bx3(f,wl,[q[0]+.02,q[1]+.02,q[2]-.02,q[3]-.02],0,.85);bx3(f,'in',[q[0]+.06,q[1]+.06,q[2]-.06,q[3]-.06],.85,2.5)
        return
    opened=bool(s['里面'][0]['房间'][0].get('敞开'))
    for q in s['里面'][0]['隔墙']:
        u=q[2]-q[0]>=q[3]-q[1];c=(q[1]+q[3])/2 if u else (q[0]+q[2])/2;a0,a1=(q[0],q[2]) if u else (q[1],q[3]);cut=[(a0,a1)]
        for d in s['里面'][0]['内门']:
            if (d['向']=='u')==u and abs(d['在']-c)<.25:cut=[t for l,h in cut for t in((l,min(h,d['中']-d['宽']/2)),(max(l,d['中']+d['宽']/2),h)) if t[1]-t[0]>.03]
        h_=s['里面'][0]['花带']
        for l,h in cut:
            bx3(f,sp,[l,c-.03,h,c+.03] if u else [c-.03,l,c+.03,h],0,2.1);bx3(f,CL[h_['颜色'][0]],[l,c-.036,h,c+.036] if u else [c-.036,l,c+.036,h],h_['底'],h_['底']+h_['高']);bx3(f,'po2',[l,c-.05,h,c+.05] if u else [c-.05,l,c+.05,h],2.07,2.13)
    for d in s['里面'][0]['内门']:
        if d.get('布'):e=d['宽']*.36;l=d['中']-d['宽']/2;c=d['在'];bx3(f,CL[d['布']],[l,c-.03,l+e,c+.03] if d['向']=='u' else [c-.03,l,c+.03,l+e],.35,2.05)
    def PP(F,at):
        if F=='S':return lambda t,o:(t,-at+o)
        if F=='N':return lambda t,o:(t,-at-o)
        if F=='W':return lambda t,o:(at-o,-t)
        return lambda t,o:(at+o,-t)
    for q in L:                # 墙顶的木梁
        for r in([q[0],q[1],q[2],q[1]+.12],[q[0],q[3]-.12,q[2],q[3]],[q[0],q[1],q[0]+.12,q[3]],[q[2]-.12,q[1],q[2],q[3]]):bx3(f,'po',r,2.36,2.5)
    for g in X['格']:
        Pf=PP(g['面'],g['在']);l,h=g['从'],g['到'];k=g['种'];B=lambda m,t0,o0,z0,t1,o1,z1:fang.B(f,Pf,m,t0,o0,z0,t1,o1,z1)
        for t in(l,h):B('po',t-.07,-.07,-.1,t+.07,.07,2.5)
        if k=='敞开':continue
        if k=='货台':B('fl',l,-.4,.66,h,.45,.72);B(sc,l,-.04,0,h,.04,.66);near and goods(E,f,Pf,l,h,.72,R);screen(f,Pf,sc,l+.08,h-.08,.88,2.32,1.05);continue
        B(wl,l,-.06,-.02,h,.06,.82)
        if k=='高编墙':
            B(sc,l,-.02,.82,h,.02,1.78);B('po2',l,-.05,1.76,h,.05,1.81)
            for j in range(int((h-l)/.12)):B('v0',l+.05+j*.12,-.012,1.8,l+.075+j*.12,.012,2.36)
            continue
        if k=='编墙':B(sc,l,-.02,.82,h,.02,2.36);continue
        B('po2',l-.02,-.1,.82,h+.02,.1,.875)
        if NI and k=='窗板' and (l*7+h)%3<1.6:screen(f,Pf,sc,l+.08,h-.08,.88,2.32,.04)
        elif k=='窗板':screen(f,Pf,sc,l+.08,h-.08,.88,2.32,max(.04,math.radians(g['撑开'])))
    for d in X['门']:
        Pf=PP(d['面'],d['在']);t0,t1=d['中']-d['宽']/2,d['中']+d['宽']/2
        for t in(t0,t1):fang.B(f,Pf,'po',t-.07,-.07,-.1,t+.07,.07,2.5)
        if d['宽']<2.6:screen(f,Pf,sc,t0+.08,t1-.08,2.2,2.36,1.4) if False else None
        g=f(*Pf(d['中'],.7),0);drop=min(2.4,max(.02,z0-H(g[0],g[1])));n=0 if pil else math.ceil(drop/.2-.3)
        for j in range(n):fang.B(f,Pf,'st',t0-.1,0,-(j+1)*.2-1.5,t1+.1,.3+.32*j+.12,-j*.2-.06)
    furn_(E,f,s,R)
    for r in s['里面'][0]['房间']:
        q=r['范围'];x_,y_=(q[0]+q[2])/2,-(q[1]+q[3])/2;f.cyl(sc,(x_,y_,2.1),(x_,y_,2.32),.22,14,.06);NI and f.ball('lit',(x_,y_,2.12),.13,1,9)
        if E['nr'](x,y,45) and (NI or r['类'] in('hall','shop')):E['lamp'](f(x_,y_,2.0),50 if NI else 26,'#ffbe74',.16)
    if not near:return
    for u,v,k in X['雨水缸']:p=f(u,-v,0);g=E['Fr'](p[0],p[1],0,H(p[0],p[1]) if not pil else z0);jar(g,0,0,0,k)
    for u,v,h,k in X.get('门边的大叶子',[]):plant(E,f,u,-v,R)
    if X.get('晾的布') and not pil:
        q=X['晾的布'];oas.line(E,f(q['从'][0],.85,2.2),f(q['到'][0],.85,2.2),R,4)
SKIP=SKIP
