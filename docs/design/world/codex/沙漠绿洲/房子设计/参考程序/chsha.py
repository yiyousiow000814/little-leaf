# 沙漠绿洲：照 sha/spec.json 画每一栋的外观。CFG=chsha python3 town.py 沙漠绿洲 视角 大小 采样
exec(open('/tmp/t/c_沙漠绿洲.py').read())
import json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open('/tmp/h/sha/spec.json'));VWN=_s.argv[2]
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(VWN);DONE=set();SPI={str(i):k for k,s_ in SP.items() if s_.get('大房子') for i in s_['同一栋']};PDN={'#4f8c96':'pd0','#7a8f5a':'pd1','#9a4f36':'pd2','#6d4a2f':'pd3'}
MISS={p for k in SP.values() for p in k.get('并掉的',[])}
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and CLR.get('keep') and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    i=SPI.get(i,i);s=SP.get(i)
    if s is None or s['外观'].get('照旧'):return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
    if CLR and CLR.get('keep')==s.get('同一栋',[s['编号']]):      # 门边站一个人，看得出大小
        f=frm(E,s)[4];d=s['外观']['门'][0];b=f(d['中']+1.5,-d['在']+1.5,0);oas.folk(E,b[0],b[1],math.atan2(s['位置']['往右'][1],s['位置']['往右'][0])+.6,'rb2','cl1')
def sub(b,h):   # 长方形挖掉一个洞，剩下的几块
    return [q for q in([b[0],b[1],b[2],h[1]],[b[0],h[3],b[2],b[3]],[b[0],h[1],h[0],h[3]],[h[2],h[1],b[2],h[3]]) if q[2]-q[0]>.03 and q[3]-q[1]>.03]
def frm(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);return x-ox,y-oy,a,s['位置']['一楼地板海拔'],E['Fr'](x-ox,y-oy,a,s['位置']['一楼地板海拔'])
def face(E,f,a,z0,b,F):
    Fr=E['Fr']
    if F=='S':return Fr(*f(0,-b[1],0)[:2],a,z0),lambda t:t
    if F=='N':return Fr(*f(0,-b[3],0)[:2],a+math.pi,z0),lambda t:-t
    if F=='W':return Fr(*f(b[0],0,0)[:2],a+math.pi/2,z0),lambda t:-t
    return Fr(*f(b[2],0,0)[:2],a-math.pi/2,z0),lambda t:t
def dome(f,c,r,z,h,m,dr,nw,m2):
    f.cyl(m2,(c[0],-c[1],z-.3),(c[0],-c[1],z+dr),r+.1,40);f.cyl('ea6',(c[0],-c[1],z+dr-.12),(c[0],-c[1],z+dr),r+.2,40)
    oas.lathe(f,[(r*math.cos(t*math.pi/40),h*math.sin(t*math.pi/40)) for t in range(21)],(c[0],-c[1],z+dr),40,m)
    for k in range(nw):
        t=k*2*math.pi/nw+.2;p=lambda q:(c[0]+q*math.cos(t),-c[1]+q*math.sin(t),z+dr*.5);f.cyl('dk',p(r-.2),p(r+.13),min(.2,dr*.33),12)
    f.cyl('cop2',(c[0],-c[1],z+dr+h-.05),(c[0],-c[1],z+dr+h+.55),.05,8,.01);f.ball('cop2',(c[0],-c[1],z+dr+h+.18),.13,1,10)
def big(E,s):
    x,y,a,z0,f=frm(E,s);X=s['外观'];NI=E['NIGHT'];near=E['nr'](x,y,75);i=s['编号'];R=random.Random(i);random.seed(i);m=X['墙']['料'];L=X['层'];BT=.02;pd=PDN.get(X['门颜色'],'pd3')
    roof=[q['范围'] for F_ in s['里面'] for q in F_['房间'] if q['类']=='roof'];bx=lambda mm,q,z_0,z1,**k:f.box(mm,q[0],-q[3],z_0,q[2],-q[1],z1,**k)
    for n,l in enumerate(L):
        for k,b in enumerate(l['范围组']):
            open_=n==0 and roof and any(q[0]<b[2]-.3 and q[2]>b[0]+.3 and q[1]<b[3]-.3 and q[3]>b[1]+.3 for q in roof)
            oas.mass(f,b[0],-b[3],b[2],-b[1],-3 if n==0 else l['底']-.6,l['墙顶']+.01*k,m,BT,.35,i*7+n*5+k,**(dict(top=False) if open_ else dict(par=.35 if n else .5)))
            if open_:
                bx(m,[b[0]+.3,b[1]+.3,b[2]-.3,b[3]-.3],l['高']-.3,l['高'])
                for q in([b[0]+.22,b[1]+.22,b[2]-.22,b[1]+.27],[b[0]+.22,b[3]-.27,b[2]-.22,b[3]-.22],[b[0]+.22,b[1]+.22,b[0]+.27,b[3]-.22],[b[2]-.27,b[1]+.22,b[2]-.22,b[3]-.22]):bx(m,q,l['高']-.1,l['墙顶']+.03)
    for d in X['圆顶']:dome(f,d['中'],d['半径'],max(d['底'],0),d['高'],{'蓝釉砖':'blt','铜皮':'cop2'}.get(d['料'],'ea6'),d.get('鼓高',.4),d.get('小窗',0),m)
    def host(w,l):
        th=w['墙厚']/2;best=None
        for b in l['范围组']:
            at={'S':b[1]+th,'N':b[3]-th,'W':b[0]+th,'E':b[2]-th}[w['面']];lo,hi=(b[0],b[2]) if w['面'] in'SN' else (b[1],b[3]);e=abs(at-w['在'])+max(0,lo-w['中'],w['中']-hi)
            if best is None or e<best[0]:best=(e,b)
        return best[1]
    VV=lambda z,l:-BT*(z+3 if l['层']==1 else z-l['底']+.6)
    for w in X['窗']:
        l=L[w['层']-1];b=host(w,l);g,T=face(E,f,a,z0,b,w['面']);z=w['底']+l['底'];t=T(w['中']);v=VV(z,l)+.02
        if '格' in w['式'] and '没有' not in w['式']:oas.lattice(g,t,z,w['宽'],w['高'],v+.02,1)
        else:
            oas.opening(g,t,z,w['宽'],w['高'],v,m,arch=True,pt=False,**({'door':'lit'} if '灯窗' in w['式'] and NI else {}))
            if w['式']=='店面开口':
                g.box('pw',t-w['宽']/2-.15,v,z-.08,t+w['宽']/2+.15,v+.32,z)
                for e in(-1,1):
                    for k in(0,1):g.box(pd,t+e*(w['宽']/2+.3+k*.3)-.14,v+.1,z,t+e*(w['宽']/2+.3+k*.3)+.14,v+.17+.03*k,z+w['高']-.05)
                near and oas.goods(E,g,t,v+.25,w['宽'],R,s['名字'])
    for k,d in enumerate(X['门']):
        l=L[d['层']-1];b=host(d,l);g,T=face(E,f,a,z0,b,d['面']);oas.opening(g,T(d['中']),0,d['宽'],d['高'],VV(0,l)+.03,m,arch=d['拱'],door='dk' if '拱洞' in d['种'] or '白天' in d['种'] else pd if k==0 or d['宽']>2 else 'pd3')
    if not near:return
    for n,l in enumerate(L):
        for b in l['范围组']:
            for F in 'SNWE':
                g,T=face(E,f,a,z0,b,F);lo,hi=sorted((T(b[0]),T(b[2])) if F in'SN' else (T(b[1]),T(b[3])));k=max(2,int((hi-lo)/.62));zz=l['墙顶']-(1.1 if n==0 else .75)
                if len(l['范围组'])<4 or F in'SE':
                    for j in range(k):
                        u=lo+.45+(hi-lo-.9)*j/(k-1);c=f if 0 else g;pu,pv=g(u,.3,0)[:2];q=(pu,pv);LX=[(L_[0],L_[1],L_[2],L_[3]) for L_ in l['范围组'] if L_ is not b]
                        dx,dy=pu-x,pv-y;ca,sa=math.cos(a),math.sin(a);uu,vv=dx*ca+dy*sa,dx*sa-dy*ca
                        if any(r[0]<uu<r[2] and r[1]<vv<r[3] for r in LX):continue
                        g.cyl('pole',(u,-.4,zz),(u,VV(zz,l)+R.uniform(.16,.36),zz),.055,6)
    for F_ in s['里面']:
        for m_ in F_['房间']:
            if m_['类'] in('roof','lamp','court'):stuff(E,f,a,m_,L[F_['层']-1]['底'],R,NI)
    if X.get('门灯') or NI:
        d=X['门'][0];b=host(d,L[0]);g,T=face(E,f,a,z0,b,d['面']);t=T(d['中'])+d['宽']/2+.5;g.cyl('pole',(t,-.2,2.5),(t,.28,2.5),.018,5);g.cyl('lit' if NI else 'sp3',(t,.26,2.18),(t,.26,2.36),.08,8);g.cyl('cop2',(t,.26,2.36),(t,.26,2.46),.1,8,.02)
def stuff(E,f,a,m_,z,R,NI):
    bx=lambda mm,q,z_0,z1:f.box(mm,q[0],-q[3],z_0,q[2],-q[1],z1)
    for k,q in enumerate(m_['家具']):
        r=q['范围'];n=q['东西'];cu,cv=(r[0]+r[2])/2,-(r[1]+r[3])/2
        if n=='屋顶床':bx('pole',r,z+.3,z+.36);bx('cl%d'%(2+k%2),[r[0]+.04,r[1]+.04,r[2]-.04,r[3]-.04],z+.36,z+.46)
        elif n=='靠垫毯':bx(['cl2','cl3','sp1'][k%3],r,z,z+.03);[f.ball(['cl0','sp1','cl3'][j],(cu+(j-1)*.4,cv+.3,z+.14),.18,.6,8) for j in range(3)]
        elif n=='大灯':
            f.cyl('cop2',(cu,cv,z),(cu,cv,z+.7),.12,12);f.cyl('lit',(cu,cv,z+.72),(cu,cv,z+1.5),.4,20);f.cyl('cop2',(cu,cv,z+1.5),(cu,cv,z+1.85),.5,20,.1)
            if NI:E['lamp'](f(cu,cv,z+1.1),900,'#ffb860',.4)
        elif n=='大花盆':oas.jar(f,cu,cv,z,.62,'pot');oas.shrub(E,*f(cu,cv,z+.1),.5,R)
        elif n=='大水瓮架':[oas.jar(f,cu+(j-1)*.45,cv,z+.2,.8,'pot') for j in range(3)];bx('ea2',r,z,z+.25)
        elif n=='望远镜':[f.cyl('pole',(cu+.3*math.cos(t),cv+.3*math.sin(t),z),(cu,cv,z+1.1),.02,5) for t in(0,2.1,4.2)];f.cyl('cop2',(cu-.3,cv,z+1.0),(cu+.35,cv,z+1.35),.05,8)
        elif n=='晾绳':[f.cyl('pole',(u,cv,z),(u,cv,z+1.8),.035,5) for u in(r[0],r[2])];oas.line(E,f(r[0],cv,z+1.75),f(r[2],cv,z+1.75),R,4)
        else:bx('pw',r,z,z+min(q['高'],1.0)*.8)
def draw(E,s):
    if s.get('大房子'):return big(E,s)
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,Dp=s['宽'],s['深'];NI=E['NIGHT'];Fr=E['Fr'];ds=oas.ds
    f=Fr(x,y,a,z0);near=E['nr'](x,y,55);det=E['ok'](x,y,150);i=s['编号'];R=random.Random(i);random.seed(i);m=X['墙']['料'];L=X['层'];H1=L[0]['高'];top=L[0]['墙顶'];BT=.02
    M=lambda q,z_0,z1,sd,**k:oas.mass(f,q[0],-q[3],q[2],-q[1],z_0,z1,m,BT,.3,i*7+sd,**k)
    bx=lambda mm,q,z_0,z1,**k:f.box(mm,q[0],-q[3],z_0,q[2],-q[1],z1,**k)
    hole=X['院子天井']['范围'];box_=[-W/2,0,W/2,Dp];M(box_,-3,top,0,top=False)
    ins=[-W/2+.3,.3,W/2-.3,Dp-.3]
    for q in sub(ins,hole):bx(m,q,H1-.3,H1)
    I=[-W/2+.22,.22,W/2-.22,Dp-.22]    # 矮墙朝里的一面
    for u0,v0,u1,v1 in((I[0],I[1],I[2],I[1]+.05),(I[0],I[3]-.05,I[2],I[3]),(I[0],I[1],I[0]+.05,I[3]),(I[2]-.05,I[1],I[2],I[3])):bx(m,[u0,v0,u1,v1],H1-.1,top+.04)
    t=X['院子天井']['边墙厚'];h=hole;eh=X['院子天井']['边墙高']
    for q in([h[0]-t,h[1]-t,h[2]+t,h[1]],[h[0]-t,h[3],h[2]+t,h[3]+t],[h[0]-t,h[1],h[0],h[3]],[h[2],h[1],h[2]+t,h[3]]):bx(m,q,0,H1+eh)
    bx('basec',[h[0]-1,h[1]-1,h[2]+1,h[3]+1],-.1,.02)
    c=X['院子天井'].get('遮阳布')
    if c and det:
        cw=(h[2]-h[0])*.55;u0=h[0] if c['边']=='左' else h[2]-cw
        for k in range(6):bx('cl2' if k%2 else 'cl0',[u0+k*cw/6,h[1]-.05,u0+(k+1)*cw/6,h[3]+.05],H1+.02,H1+.04)
    if near:
        for m_ in s['里面'][0]['房间']:
            if m_['类']=='court':
                for g in m_['家具']:
                    if g['东西']=='石榴树':r=g['范围'];p=f((r[0]+r[2])/2,-(r[1]+r[3])/2,0);oas.shrub(E,p[0],p[1],p[2]+.3,1.25,R,'pomr')
    for k,b in enumerate(s['旁边的块']):r=b['范围'];M(r,-3,b['墙顶'],20+k,par=.25)
    zt=top
    if len(L)>1:
        for k,q in enumerate(L[1]['范围组']):M(q,H1-.6,L[1]['墙顶'],3+k,par=.35);zt=L[1]['墙顶']
        q=L[1]['楼梯间'];M(q,H1-.6,L[1]['楼梯间顶'],9,par=.12)
    def face(b,F):
        if F=='S':return Fr(*f(0,-b[1],0)[:2],a,z0),lambda t:t
        if F=='N':return Fr(*f(0,-b[3],0)[:2],a+math.pi,z0),lambda t:-t
        if F=='W':return Fr(*f(b[0],0,0)[:2],a+math.pi/2,z0),lambda t:-t
        return Fr(*f(b[2],0,0)[:2],a-math.pi/2,z0),lambda t:t
    BB=[box_]+[b['范围'] for b in s['旁边的块']];UO=L[1]['范围组'] if len(L)>1 else []
    def host(w):
        th=w['墙厚']/2;best=None
        for b in(UO if w['层']==2 else BB):
            at={'S':b[1]+th,'N':b[3]-th,'W':b[0]+th,'E':b[2]-th}[w['面']];lo,hi=(b[0],b[2]) if w['面'] in'SN' else (b[1],b[3]);e=abs(at-w['在'])+max(0,lo-w['中'],w['中']-hi)
            if best is None or e<best[0]:best=(e,b)
        return best[1]
    if not det:
        return
    pd=PDN[X['门颜色']];VV=lambda z,l=1:-BT*(z+3 if l==1 else z-H1+.6)
    for w in X['窗']:
        l=w['层'];b=host(w);g,T=face(b,w['面']);z=w['底']+(H1 if l==2 else 0);t=T(w['中']);v=VV(z,l)+.02
        if w['式']=='店面开口':
            oas.opening(g,t,z,w['宽'],w['高'],v,m,arch=w['拱'],pt=False)
            for e in(-1,1):
                for k in(0,1):g.box(pd,t+e*(w['宽']/2+.3+k*.3)-.14,v+.1,z,t+e*(w['宽']/2+.3+k*.3)+.14,v+.17+.03*k,z+w['高']-.05)
            g.box('pw',t-w['宽']/2-.15,v,z-.08,t+w['宽']/2+.15,v+.32,z)
            if near and R.random()<(.8 if X.get('门前拱廊') else .35):oas.goods(E,g,t,v+.25,w['宽'],R,s['名字'])
            elif near:
                k=R.randrange(3)
                for j in range(int(w['宽']/.42)):
                    u=t-w['宽']/2+.25+j*.42
                    if k==0:oas.basket(g,u,v+.1,z,.17,oas.SPC[(j+R.randrange(5))%5],.18)
                    elif k==1:oas.jar(g,u,v+.12,z,R.uniform(.3,.5),R.choice(['pot','basec','cl1']))
                    else:g.box(['cl3','cl2','cl1','cl0'][j%4],u-.16,v+.02,z,u+.16,v+.28,z+.09*(1+j%3))
        else:oas.lattice(g,t,z,w['宽'],w['高'],v+.02,1)
    for d in X['门']:
        b=host(d);g,T=face(b,d['面']);t=T(d['中']);v=VV(0)+.03;front=d['面']=='S' and d['层']==1 and d is X['门'][0];shop='店门' in d['种']
        oas.opening(g,t,0,d['宽'],d['高'],v,('ea6' if d.get('泥框颜色')=='#e4d3b2' else m) if front else m,arch=d['拱'],door='dk' if shop else pd if front else 'pd3')
        if front:
            if shop:[g.box(pd,t+e*(d['宽']/2+.36)-.2,v+.05,.05,t+e*(d['宽']/2+.36)+.2,v+.14,2.1) for e in(-1,1)] if near and False else 0
            n=s['位置']['门前台阶']
            for j in range(n+1):g.box('ston2',t-.8,-.1,-.17*(j+1)-(1 if j==n else 0),t+.8,.35+.3*j,-.17*j+.02)
    if not near:return
    g,T=face(box_,'S')
    if '木梁头' in X['墙头']:
        n=int(W/.62);zz=top-1.1
        for j in range(n):u=-W/2+.5+(W-1.0)*j/max(1,n-1);g.cyl('pole',(u,-.4,zz),(u,VV(zz)+R.uniform(.18,.4),zz),.055,6)
        for q in UO:
            if abs(q[1])<.05:
                w_=q[2]-q[0];n=int(w_/.62);zz=L[1]['墙顶']-.7
                for j in range(n):u=q[0]+.4+(w_-.8)*j/max(1,n-1);g.cyl('pole',(u,-.4,zz),(u,VV(zz,2)+R.uniform(.15,.38),zz),.055,6)
    elif '三角' in X['墙头']:
        zz=top-.62;n=int(W/.42)
        for j in(0,1):
            for k in range(n):u=-W/2+.5+(W-1)*(k+.5*(j%2))/n;ds(g,'dk2',[(u+.1,VV(zz)+.06,zz-j*.3),(u-.1,VV(zz)+.06,zz-j*.3),(u,VV(zz)+.06,zz+.19-j*.3)])
    if X.get('门灯'):
        t=X['门灯']['中'];zz=X['门灯']['高'];g.cyl('pole',(t,-.2,zz+.32),(t,.28,zz+.32),.018,5);g.cyl('cop2',(t,.26,zz+.16),(t,.26,zz+.26),.1,8,.02);g.cyl('lit' if NI else 'sp3',(t,.26,zz),(t,.26,zz+.16),.075,8);g.cyl('cop2',(t,.26,zz-.02),(t,.26,zz),.09,8)
        if NI:E['lamp'](g(t,.5,zz),40,'#ffb060',.12)
    if X.get('门边水罐'):q=X['门边水罐'];oas.jar(g,q['中'],.42,oas.zg(E,g,q['中'],.42),q['高']*.95,'pot' if q['颜色']=='#b5613c' else 'basec')
    if X.get('门外土凳'):q=X['门外土凳'];oas.mass(g,q['从'],-.15,q['到'],q['深'],-1,q['高'],m,0,.1,i,top=True,par=0)
    if X.get('门前拱廊'):
        q=X['门前拱廊'];zf=lambda u,v:E['H'](*g(u,v,0)[:2])-g.z;oas.arcade(g,-W/2+.1,W/2-.1,VV(1.5)-.1,q['深'],3.35,q['拱'],m,i,near,R,zf)
    if X.get('门前草棚'):
        q=X['门前草棚'];o=q['伸出']
        for u in(q['从'],q['到']):g.cyl('pole',(u,o-.1,oas.zg(E,g,u,o)-.2),(u,o-.1,q['低边']),.05,6)
        n=int((q['到']-q['从'])/.2)
        for k in range(n):u=q['从']+(q['到']-q['从'])*(k+.5)/n;Q=[(u-.08,-.1,q['高']),(u+.08,-.1,q['高']),(u+.08,o+R.uniform(-.1,.2),q['低边']),(u-.08,o+.05,q['低边'])];ds(g,'mat1' if k%2 else 'mat2',Q);ds(g,'mat2',Q[::-1])
    if X.get('风塔'):q=X['风塔'];oas.windt(f,q['中'][0],-q['中'][1],q['底'],q['高'],m,i)
    if len(L)>1:      # 屋顶平台上的东西
        for m_ in s['里面'][1]['房间']:
            if m_['类']!='roof':continue
            for k,q in enumerate(m_['家具']):
                r=q['范围'];n=q['东西'];cu,cv=(r[0]+r[2])/2,-(r[1]+r[3])/2;w_,d_=r[2]-r[0],r[3]-r[1];z=H1
                if n=='屋顶床':bx('pole',r,z+.3,z+.36);bx('cl%d'%(2+k%2),[r[0]+.04,r[1]+.04,r[2]-.04,r[3]-.04],z+.36,z+.46);[f.cyl('pole',(u,-v,z),(u,-v,z+.45),.04,5) for u in(r[0]+.05,r[2]-.05) for v in(r[1]+.05,r[3]-.05)]
                elif n=='靠垫毯':bx(['cl2','cl3','sp1'][k%3],r,z,z+.03);[f.ball(['cl0','sp1','cl3'][j],(cu+(j-1)*.4,cv+.3,z+.14),.18,.6,8) for j in range(3)]
                elif n=='晾绳':
                    A,B=((r[0],cv),(r[2],cv)) if w_>d_ else ((cu,-r[1]),(cu,-r[3]));[f.cyl('pole',(*p,z),(*p,z+1.8),.035,5) for p in(A,B)];oas.line(E,f(*A,z+1.75),f(*B,z+1.75),R,4)
                elif n in('大花盆','水缸'):oas.jar(f,cu,cv,z,.62,'pot');oas.shrub(E,*f(cu,cv,z+.1),.5,R) if n=='大花盆' and R.random()<.5 else 0
                elif n in('晒枣匾','花瓣匾'):bx('mat1',r,z+.3,z+.35);[f.ball('dat' if n=='晒枣匾' else 'cl2',(cu+R.uniform(-.45,.45)*w_,cv+R.uniform(-.45,.45)*d_,z+.37),.05,.7,5) for _ in range(24)]
                else:bx('pw',r,z,z+min(q['高'],1.2)*.8)
