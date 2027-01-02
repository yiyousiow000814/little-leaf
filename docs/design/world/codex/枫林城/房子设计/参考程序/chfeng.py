# 枫林城：照 feng/spec.json 画每一栋的外观
exec(open('/tmp/t/c_枫林城.py').read())
from fang import B
import fang,json as _j,sys as _s,os as _o
_old=HOUSE;HP_=_o.environ.get('SPD','/tmp/h/feng');SP=_j.load(open(HP_+'/spec.json'));VWN=_s.argv[2];OUT='v_枫林城'
SHN={'#e2603f':'nor0','#c93f45':'nor1','#f0a23c':'nor2','#3f6fa8':'nor3','#5d8f63':'nor4'}
THN={'#d8432f':'th0','#ea6a35':'th1','#f2963a':'th2','#f6c04a':'th3','#c9b84c':'th4','#8d4a3c':'th5'}
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v'])
CLR=CAMS.get(VWN)
if CLR:A['sun']=tuple(CLR['sun'])
DONE=set()
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and CLR.get('keep') and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -25<p<n-4 and o<8+max(p,0)*.8:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if q['id'] in feng.DRY and q['main']:feng.drying(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,Dp=s['宽'],s['深'];NI=E['NIGHT']
    f=E['Fr'](x,y,a,z0+.05);dd=E['dc'](x,y);near=dd<62;mid=dd<150;R=random.Random(s['编号']);L=X['层'];T_=X['屋顶'];tp=T_['檐口'];rise=T_['升高'];tl=T_['瓦'];m=L[0]['料'];f._wm=m
    ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))}
    bx=lambda m,u0,v0,z0,u1,v1,z1:f.box(m,min(u0,u1),min(-v0,-v1),z0,max(u0,u1),max(-v0,-v1),z1)
    lit=lambda p:'glsN' if NI and R.random()<p else 'gls0'
    bx('st',-W/2-.04,-.04,-6,W/2+.04,Dp+.04,.28);bx(m,-W/2,0,.28,W/2,Dp,tp)
    ru=T_['脊']=='跟街平行';g=E['Fr'](*f(0,-Dp/2,0)[:2],a,z0+.05);g._wm=m;feng.roof(g,tl,W,Dp,tp,ru,rise/(Dp if ru else W),T_['出檐'],T_['山墙出檐'],dd<260)
    if X.get('天光脊'):
        q=X['天光脊'];cu,cv=q['中'];feng.light(g,ru,q['半长'],tp+rise+.16-.25,NI and q['晚上亮'],mid,random.Random(5),q['半宽']/.95,(cu if ru else Dp/2-cv))
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];z=q['檐口'];bx('st',u0-.03,v0-.03,-6,u1+.03,v1+.03,.28);bx(m,u0,v0,.28,u1,v1,z);w,d=u1-u0,v1-v0;h=E['Fr'](*f((u0+u1)/2,-(v0+v1)/2,0)[:2],a,z0+.05);h._wm=m;r_=q['脊']=='u';feng.roof(h,tl,w,d,z,r_,q['升高']/(d if r_ else w),.35,.25,mid)
    for c in X['烟囱']:
        p=(c['u'],-c['v']);f.cyl('ink',(*p,tp-.2),(*p,c['顶']),.08,8);f.cyl('ink',(*p,c['顶']+.06),(*p,c['顶']+.16),.16,10,.03)
    # 墙上的木柱、横木、下半截木板
    for fc in'WE':
        if s['左边贴着同一栋' if fc=='W' else '右边贴着同一栋'] or not mid:continue
        Pp=ED[fc]([-W/2,0,W/2,Dp]);n=max(2,round(Dp/3))
        for k in range(n+1):t=.1+(Dp-.2)*k/n;B(f,Pp,'woodd',-0+t-.07,0,.28,t+.07,.05,tp)
        B(f,Pp,'woodd',0,0,2.8,Dp,.05,2.95);B(f,Pp,'brown',0,0,.28,Dp,.035,1.42 if 0 else .72);B(f,Pp,'woodd',0,0,.72,Dp,.055,.8)
    BB=[[-W/2,0,W/2,Dp]]+[b['范围'] for b in s['旁边的块']];Ps=ED['S'](BB[0])
    if not mid:
        if dd<950:
            for w in X['窗']:
                if w.get('块') or w['面']!='S':continue
                z=L[w['层']-1]['底']+w['底'];B(f,Ps,lit(.6),w['中']-w['宽']/2,0,z,w['中']+w['宽']/2,.05,z+w['高'])
            B(f,Ps,'woodd',s['外观']['门'][0]['中']-.6,0,.05,s['外观']['门'][0]['中']+.6,.05,2.1)
        aw(f,Ps,X,W,tl,False);return
    for e in(-1,1):B(f,Ps,'woodd',e*(W/2-.08)-.08,0,.28,e*(W/2-.08)+.08,.06,tp)
    if len(L)>1:B(f,Ps,'woodd',-W/2,0,L[1]['底']-.14,W/2,.06,L[1]['底']+.04)
    for w in X['窗']:
        k=w.get('块',0);b=BB[k];i=w['层']-1;Pp=ED[w['面']](b);z=L[i]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高'];fr=w['面']=='S' and not k
        if w['式']=='店面木格大窗':
            B(f,Pp,lit(.8),t-ww/2,0,z,t+ww/2,.03,z+hh);n=max(2,round(ww/.45))
            for j in range(n+1):u=t-ww/2+ww*j/n;B(f,Pp,'woodd',u-.03,.02,z-.03,u+.03,.1,z+hh+.03)
            for zz in(z-.05,z+hh*.7,z+hh):B(f,Pp,'woodd',t-ww/2-.05,.02,zz-.03,t+ww/2+.05,.11,zz+.05)
            B(f,Pp,'wood',t-ww/2,0,.3,t+ww/2,.05,z-.05);continue
        feng.slat(f,Pp,t-ww/2,t+ww/2,z,z+hh,(w.get('格') or .2) if near and fr else .3,back=lit(.5))
        if fr and near:B(f,Pp,'paper' if not NI else 'glsN',t-ww/2,.031,z,t+ww/2,.036,z+hh*.5)
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中'];r=d['宽']/2;h=d['高'];z=0;front=d['面']=='S' and not d.get('块')
        for e in(-1,1):B(f,Pp,'woodd',t+e*(r+.05)-.06,0,0,t+e*(r+.05)+.06,.13,h+.12)
        B(f,Pp,'woodd',t-r-.1,0,h,t+r+.1,.13,h+.14)
        if front and X.get('布帘'):
            c=SHN[X['布帘']['颜色']];B(f,Pp,'glsN' if NI else 'dark',t-r,0,.05,t+r,.025,h);n=X['布帘']['片'];w=2*r/n
            for j in range(n):B(f,Pp,c,t-r+j*w+.015,.13,X['布帘']['到低']+(.05 if j%2 else 0),t-r+(j+1)*w-.015,.15,X['布帘']['从高']);
            q0,q1=Pp(t-r-.05,.14),Pp(t+r+.05,.14);f.cyl('wood',(*q0,X['布帘']['从高']+.02),(*q1,X['布帘']['从高']+.02),.02,6)
        else:
            B(f,Pp,'wood',t-r,0,.05,t+r,.05,.85);feng.slat(f,Pp,t-r+.05,t+r-.05,.9,h-.06,.2 if near else .4,m='wood',back=lit(.5))
        n=s['位置']['门前台阶'] if front else 0
        for j in range(n+1):B(f,Pp,'st',t-.8,0,-.17*(j+1)-(.8 if j==n else 0),t+.8,.4+.32*j,-.17*j)
    aw(f,Ps,X,W,tl,near)
    q=X.get('晾线廊')
    if q:
        b0=q['底'];o=q['伸出'];B(f,Ps,'woodd',q['从'],0,b0,q['到'],o,b0+.1)
        for t in(q['从']+.05,(q['从']+q['到'])/2,q['到']-.05):B(f,Ps,'woodd',t-.045,o-.1,b0,t+.045,o,tp-.05)
        for z in(b0+.45,b0+.85):B(f,Ps,'woodd',q['从'],o-.08,z,q['到'],o-.02,z+.07)
        zz=min(tp-.18,b0+2.3);B(f,Ps,'woodd',q['从'],.44,zz,q['到'],.51,zz+.06);n=int((q['到']-q['从']-.2)/q['间隔'])
        for i in range(n):
            if R.random()<.12:continue
            t=q['从']+.2+i*q['间隔'];p=Ps(t,.47);f.cyl(THN[q['线色'][i*6//n]],(*p,zz),(*p,zz-R.uniform(*q['线长'])),.085,7,.11)
    q=X.get('纸灯')
    if q:
        p=Ps(q['中'],q['离墙']);f.cyl('gloW' if NI else 'paper',(*p,q['底']),(*p,q['底']+q['高']),.17,14);f.cyl('woodd',(*p,q['底']+q['高']),(*p,2.62),.015,5)
        for v in(q['底']-.02,q['底']+q['高']-.02):f.cyl('woodd',(*p,v),(*p,v+.04),.18,14)
        if NI and near:E['lamp'](f(*Ps(q['中'],1.0),2.0),46,'#ffb35c',.3)
    if near:
        for q in X.get('盆栽',[]):p=f(*Ps(q['u'],-q['v']),0);E['pot'](p[0],p[1],E['H'](p[0],p[1]),q['大小'],R.choice(['geo','lem','hyd']))
    q=X.get('朝水的木廊')
    if q:
        Pn=ED['N'](BB[0]);p=f(*Pn(0,9),0);zw=E['WZ'](p[0],p[1])-z0;B(f,Pn,'woodd',-W/2,0,-.12,W/2,q['深'],.06)
        for t in(-W/2+.2,0,W/2-.2):c=Pn(t,q['深']-.1);f.cyl('woodd',(*c,zw-1.5),(*c,2.5),.09,7)
        for z in(.5,.95):f.cyl('woodd',(*Pn(-W/2+.1,q['深']-.08),z),(*Pn(W/2-.1,q['深']-.08),z),.05,6)
        A_=[(*Pn(-W/2-.1,0),3.05 if 1 else 0),(*Pn(W/2+.1,0),3.05),(*Pn(W/2+.1,1.75),2.5),(*Pn(-W/2-.1,1.75),2.5)];f.quad('tile1',A_);f.quad('tile1',A_[::-1])
        for j,c in enumerate(q['晾布']):
            n=len(q['晾布']);t=-W/2+W*(j+.5)/n;zt=min(tp-.1,5.0)
            if j==0:
                f.cyl('woodd',(*Pn(-W/2+.2,2.1),zt),(*Pn(W/2-.2,2.1),zt),.05,6);[f.cyl('woodd',(*Pn(e*W*.4,0),zt-.3),(*Pn(e*W*.4,2.2),zt),.05,6) for e in(-1,1)]
            for k in range(6):
                za,zb=zt-(zt-1.1)*k/6,zt-(zt-1.1)*(k+1)/6;oo=lambda u:2.1+.14*math.sin(u*4+j)*u;Q=[(*Pn(t-.42,oo(k/6)),za),(*Pn(t+.42,oo(k/6)),za),(*Pn(t+.42,oo((k+1)/6)),zb),(*Pn(t-.42,oo((k+1)/6)),zb)];f.quad(SHN[c],Q);f.quad(SHN[c],Q[::-1])
        if q['石阶']:
            for i in range(7):bx('st',-W*.15+i*.34,Dp+1.55,zw-.5,-W*.15+i*.34+.36,Dp+2.6,-.1+(zw+.35)*i/6)
def aw(f,Pp,X,W,tl,near):
    q=X['腰檐'];h,l,o=q['高'],q['低边'],q['伸出'];A_=[(*Pp(-W/2-.12,-.02),h),(*Pp(W/2+.12,-.02),h),(*Pp(W/2+.12,o),l),(*Pp(-W/2-.12,o),l)];f.quad(tl,A_);f.quad(tl,A_[::-1]);Q=[(u,v,z-.1) for u,v,z in A_];f.quad('woodd',Q);f.quad('woodd',Q[::-1]);B(f,Pp,'tilee',-W/2-.12,o-.04,l-.12,W/2+.12,o+.02,l+.05)
    for t in(-W*.4,0,W*.4):f.cyl('woodd',(*Pp(t,0),l-.5),(*Pp(t,o*.8),l+.0),.045,5)
    if near:
        n=int(W/.32)
        for i in range(n+1):t=-W/2+W*i/n;f.cyl('tilee',(*Pp(t,0),h+.02),(*Pp(t,o),l+.02),.05,5)
