# 樱花小镇：照 ying/spec.json 画每一栋的外观
exec(open('/tmp/t/c_樱花小镇.py').read())
from fang import B
import json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open(_o.environ.get('SPD','/tmp/h/ying')+'/spec.json'));VWN=_s.argv[2];OUT='v_樱花小镇'
CK={'#f3b7c6':'pk1','#ffd3de':'pk0','#fbf4e8':'pl2','#fffbf4':'pl2','#5a86b8':'nor3','#7aa868':'nor4','#f6cc6a':'th3'}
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
    if i in DONE:return
    DONE.add(i);draw(E,s)
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,Dp=s['宽'],s['深'];NI=E['NIGHT']
    f=E['Fr'](x,y,a,z0+.05);dd=E['dc'](x,y);near=dd<62;mid=dd<170;R=random.Random(s['编号']);L=X['层'];T_=X['屋顶'];tp=T_['檐口'];m=L[0]['料']
    ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))}
    bx=lambda m,u0,v0,z0,u1,v1,z1:f.box(m,min(u0,u1),min(-v0,-v1),z0,max(u0,u1),max(-v0,-v1),z1)
    lit=lambda p:'glsN' if NI and R.random()<p else 'gls0'
    bx('st',-W/2-.05,-.05,-6,W/2+.05,Dp+.05,.3);fr=T_['脊']!='跟街平行';bx(m,-W/2,0,.3,W/2,Dp,tp-.28);bx(m,*((-W/2,.03,tp-.28,W/2,Dp-.03,tp) if fr else (-W/2+.03,0,tp-.28,W/2-.03,Dp,tp)))
    g=E['Fr'](*f(0,-Dp/2,0)[:2],a,z0+.05);sak.pillow(E,g,T_['瓦'],W,Dp,tp,fr,T_['升高'],T_['出檐'],T_['山墙出檐'],near,mid,m,s['编号'])
    q=T_.get('补过一片新铜皮')
    if q and mid:
        A_,L_=(W/2,Dp/2) if fr else (Dp/2,W/2);e=1 if q['哪一面']=='右' else -1;r_=T_['升高'];zz=lambda s_,v:tp-.18+(r_+.18)*((1-min(1,abs(s_))**1.75)**.93)*(1-.2*abs(v)**3)+.03;v0=q['从'];v1=v0+q['宽']/L_;M=(lambda s_,l,h:(s_,l,h)) if fr else (lambda s_,l,h:(l,s_,h));S_=[e*(.1+.85*i/8) for i in range(9)]
        for p,t in zip(S_,S_[1:]):sak.two(g,'cuN',[M(p*(A_+.55),v0*L_,zz(p,v0)),M(t*(A_+.55),v0*L_,zz(t,v0)),M(t*(A_+.55),v1*L_,zz(t,v1)),M(p*(A_+.55),v1*L_,zz(p,v1))])
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];z=q['檐口'];bx('st',u0-.03,v0-.03,-6,u1+.03,v1+.03,.3);bx(m,u0,v0,.3,u1,v1,z);w,d=u1-u0,v1-v0;h=E['Fr'](*f((u0+u1)/2,-(v0+v1)/2,0)[:2],a,z0+.05);sak.pillow(E,h,T_['瓦'],w,d,z,q['脊']=='v',q['升高'],.3,.25,False,mid and dd<100,m,s['编号'])
    for c in X['烟囱']:
        p=(c['u'],-c['v']);f.cyl('cuN',(*p,tp-.2),(*p,c['顶']),.07,8);f.cyl('cuN',(*p,c['顶']+.06),(*p,c['顶']+.16),.16,10,.03)
    BB=[[-W/2,0,W/2,Dp]]+[b['范围'] for b in s['旁边的块']];Ps=ED['S'](BB[0]);D0=X['门'][0]
    if not mid:
        if dd<950:
            for w in X['窗']:
                if w.get('块') or w['面']!='S':continue
                z=L[w['层']-1]['底']+w['底'];B(f,Ps,lit(.6),w['中']-w['宽']/2,0,z,w['中']+w['宽']/2,.05,z+w['高'])
            B(f,Ps,'wood',D0['中']-.6,0,.05,D0['中']+.6,.05,2.1)
        return
    for fc in'WE':          # 两边：下半截浅木板，几根细柱
        if s['左边贴着同一栋' if fc=='W' else '右边贴着同一栋']:continue
        Pp=ED[fc](BB[0]);B(f,Pp,'wood',0,0,.3,Dp,.045,.85);n=max(2,round(Dp/3.2));[B(f,Pp,'woodd',.1+(Dp-.2)*k/n-.05,0,.3,.1+(Dp-.2)*k/n+.05,.06,tp) for k in range(n+1)]
    for e in(-1,1):B(f,Ps,'woodd',e*(W/2-.08)-.08,0,0,e*(W/2-.08)+.08,.08,tp)
    if len(L)>1:B(f,Ps,'woodd',-W/2,0,L[1]['底']-.2,W/2,.07,L[1]['底']-.06)
    for w in X['窗']:
        k=w.get('块',0);Pp=ED[w['面']](BB[k]);z=L[w['层']-1]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高']
        if w['式']=='整排推开的木窗':
            B(f,Pp,'glsN' if NI else 'dark',t-ww/2,0,z,t+ww/2,.03,z+hh);n=max(2,round(ww/.8))
            for i in range(n+1):u=t-ww/2+ww*i/n;B(f,Pp,'wood',u-.04,0,z-.04,u+.04,.1,z+hh+.05)
            for z_ in(z-.05,z+hh):B(f,Pp,'wood',t-ww/2-.05,0,z_-.03,t+ww/2+.05,.11,z_+.05)
            B(f,Pp,'wood',t-ww/2,0,.3,t+ww/2,.05,z-.05);q=w.get('台面')
            if q:
                B(f,Pp,'woodl',t-ww/2-.05,0,q['高']-.07,t+ww/2+.05,q['伸出'],q['高']);[B(f,Pp,'woodd',t+e*(ww/2-.1)-.03,q['伸出']-.1,0,t+e*(ww/2-.1)+.03,q['伸出']-.04,q['高']-.07) for e in(-1,1)]
                if near:
                    for i in range(max(1,int((ww-.2)/.45))):u=t-ww/2+.3+i*.45;c=R.choice(['pk1','pk2','th4','th3','pl2','mat','pk0']);B(f,Pp,c,u-.12,.18,q['高'],u+.12,.42,q['高']+R.uniform(.07,.22))
            continue
        B(f,Pp,lit(.55),t-ww/2,0,z,t+ww/2,.03,z+hh);e=.05;n=max(2,round(ww/.65)) if w['宽']>.8 else 1
        for u in(t-ww/2,t+ww/2):B(f,Pp,'wood',u-e,0,z-e,u+e,.09,z+hh+e)
        for z_ in(z,z+hh):B(f,Pp,'wood',t-ww/2-e,0,z_-e,t+ww/2+e,.09,z_+e)
        if near:[B(f,Pp,'wood',t-ww/2+ww*i/n-.02,0,z,t-ww/2+ww*i/n+.02,.06,z+hh) for i in range(1,n)];hh>.9 and B(f,Pp,'wood',t-ww/2,0,z+hh*.68,t+ww/2,.06,z+hh*.68+.04)
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中'];r=d['宽']/2;h=d['高'];front=d['面']=='S' and not d.get('块')
        for e in(-1,1):B(f,Pp,'woodd',t+e*(r+.05)-.05,0,0,t+e*(r+.05)+.05,.12,h+.1)
        B(f,Pp,'woodd',t-r-.1,0,h,t+r+.1,.12,h+.11)
        if '敞开' in d['种']:B(f,Pp,'glsN' if NI else 'dark',t-r,0,.05,t+r,.025,h)
        else:
            B(f,Pp,'wood',t-r,0,.03,t+r,.05,1.0);B(f,Pp,lit(.6),t-r,0,1.0,t+r,.04,h);[B(f,Pp,'wood',u-.03,0,1.0,u+.03,.07,h) for u in((t-r+.03,t,t+r-.03) if front else (t-r+.03,t+r-.03))];front and B(f,Pp,'wood',t-r,0,1.55,t+r,.065,1.59)
        n=s['位置']['门前台阶'] if front else 0
        for j in range(n+1):B(f,Pp,'st',t-.8,0,-.17*(j+1)-(.8 if j==n else 0),t+.8,.4+.32*j,-.17*j)
    q=X.get('布帘')
    if q:
        n=q['片'];w=D0['宽']/n;t=D0['中']-D0['宽']/2;[B(f,Ps,CK[q['颜色']],t+j*w+.015,.14,q['到低']+.03*(j%2),t+(j+1)*w-.015,.155,q['从高']) for j in range(n)];f.cyl('wood',(*Ps(t-.05,.15),q['从高']+.02),(*Ps(t+D0['宽']+.05,.15),q['从高']+.02),.02,6)
    q=X.get('楼上窗台')
    if q:
        B(f,Ps,'woodl',q['从'],0,q['底'],q['到'],q['伸出'],q['底']+q['厚']);n=max(1,round((q['到']-q['从'])/1.6));[f.cyl('woodd',(*Ps(q['从']+.15+(q['到']-q['从']-.3)*i/n,.0),q['底']-.32),(*Ps(q['从']+.15+(q['到']-q['从']-.3)*i/n,q['伸出']-.06),q['底']),.03,5) for i in range(n+1)]
        c=X.get('晒着的东西')
        if c:zt=q['底']+q['厚'];B(f,Ps,CK.get(c['颜色'],'pk0'),c['中']-c['宽']/2,.05,zt,c['中']+c['宽']/2,q['伸出']+.04,zt+.035);B(f,Ps,CK.get(c['颜色'],'pk0'),c['中']-c['宽']/2,q['伸出'],zt-c['长'],c['中']+c['宽']/2,q['伸出']+.04,zt)
    q=X.get('半圆窗')
    if q:
        z=q['底'];r=q['半径'];C=[(r*math.cos(t),z+r*math.sin(t)) for t in[math.pi*i/12 for i in range(13)]];y=.05;f.quad(lit(.5),[(a_,y,b_) for a_,b_ in C[::-1]]);[f.cyl('wood',(p[0],y+.03,p[1]),(s_[0],y+.03,s_[1]),.045,5) for p,s_ in zip(C,C[1:]+C[:1])];f.cyl('wood',(0,y+.03,z),(0,y+.03,z+r),.03,4)
    q=X.get('圆纸灯')
    if q:
        u,v=Ps(q['中'],q['离墙']);r=q['直径']/2;f.ball('gloW' if NI and q['亮'] else 'paper',(u,v,q['中高']),r,1.0,12);f.cyl('wood',(u,v,q['中高']+r),(u,v,q['中高']+r+.22),.012,4);f.cyl('wood',(u,v-q['离墙'],q['中高']+r+.22),(u,v+.05,q['中高']+r+.22),.02,5)
        if NI and near and q['亮']:E['lamp'](f(u,v+.35,q['中高']-.1),42,'#ffc89a',.3)
    q=X.get('石盆')
    if q:
        u,v=Ps(q['中'],q['离墙']);r=q['直径']/2;b0=q['底'];h=q['高']+b0;f.cyl('cuD',(u,v-.47,tp-.15),(u,v-.47,b0+1.35),.04,6);e_=1 if u>0 else -1;f.cyl('cuD',(u,v-.47,tp-.15),(e_*(W/2+.3),v-.47,tp-.02),.04,6);f.cyl('cuD',(u,v-.47,b0+1.35),(u,v-.05,b0+.95),.04,6);f.cyl('st',(u,v,b0-.3),(u,v,h),r*.88,14,r);f.cyl('wtr',(u,v,h-.03),(u,v,h+.004),r*.85,14)
        if near:
            r_=random.Random(int(u*99));[f.quad(r_.choice(PK_),[(x_-.035,y_,h+.012),(x_,y_-.03,h+.012),(x_+.035,y_,h+.012),(x_,y_+.03,h+.012)]) for x_,y_ in[(u+math.cos(k)*q_,v+math.sin(k)*q_) for k,q_ in[(r_.uniform(0,6.3),r*.8*r_.random()**.5) for _ in range(26)]]]
            if q['竹篮']:f.cyl('woodl',(u+r+.18,v+.12,b0-.05),(u+r+.18,v+.12,b0+.2),.13,12,.17);f.ball('pk1',(u+r+.18,v+.12,b0+.19),.15,.4,10)
    if near:
        for q in X.get('盆栽',[]):p=f(*Ps(q['u'],-q['v']),0);E['pot'](p[0],p[1],E['H'](p[0],p[1]),q['大小'],R.choice(['geo','hyd','hyd']))
PK_=['pk0','pk1','pk2']
