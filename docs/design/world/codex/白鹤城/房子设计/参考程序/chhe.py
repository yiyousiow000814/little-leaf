# 白鹤城：照 crane/spec.json 画每一栋的外观
exec(open('/tmp/t/c_白鹤城.py').read())
from fang import B
import json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open(_o.environ.get('SPD','/tmp/h/crane')+'/spec.json'));VWN=_s.argv[2];OUT='v_白鹤城'
CK={'#fbfaf4':'noW','#3f6fa8':'nor3','#39405a':'ink'}
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v'])
CLR=CAMS.get(VWN)
if CLR:A['sun']=tuple(CLR['sun'])
DONE=set()
_M=MATS
def MATS(E):_M(E);E['mat']('redo','#c98a7c',var=.02);E['mat']('tilen','#7f8db3','brick','#7583aa',bw=.3,rh=.3,mt=.045,mc='#5a6792',var=.04)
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
    f=E['Fr'](x,y,a,z0+.05);dd=E['dc'](x,y);near=dd<62;mid=dd<170;R=random.Random(s['编号']);L=X['层'];T_=X['屋顶'];tp=T_['檐口'];m=L[0]['料'];fr=T_['脊']!='跟街平行'
    ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))}
    bx=lambda m,u0,v0,z0,u1,v1,z1:f.box(m,min(u0,u1),min(-v0,-v1),z0,max(u0,u1),max(-v0,-v1),z1)
    lit=lambda p:'glsN' if NI and R.random()<p else 'gls0'
    bx('st',-W/2-.05,-.05,-6,W/2+.05,Dp+.05,.45);bx(m,-W/2,0,.45,W/2,Dp,tp-.3)
    g=E['Fr'](*f(0,-Dp/2,0)[:2],a,z0+.05);he.gable(E,g,m,T_['瓦'],W,Dp,tp,fr,T_['升高'],T_['出檐'],T_['山墙出檐'],6 if mid else 3)
    if T_.get('补过一排新瓦') and mid:
        A_=W/2+T_['出檐'];zz=lambda t:tp-.25+(T_['升高']+.25)*he.prof(t)+.24;v0=T_['补过一排新瓦']['从']*Dp;v1=v0+.9
        for i in range(8):
            p,q=i/8,(i+1)/8;f.quad('tilen',[(A_*(1-p),-v0,zz(p)),(A_*(1-q),-v0,zz(q)),(A_*(1-q),-v1,zz(q)),(A_*(1-p),-v1,zz(p))][::-1]);f.quad('tilen',[(A_*(1-p),-v0,zz(p)),(A_*(1-q),-v0,zz(q)),(A_*(1-q),-v1,zz(q)),(A_*(1-p),-v1,zz(p))])
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];z=q['檐口'];bx('st',u0-.03,v0-.03,-6,u1+.03,v1+.03,.3);bx(m,u0,v0,.3,u1,v1,z-.3);h=E['Fr'](*f((u0+u1)/2,-(v0+v1)/2,0)[:2],a,z0+.05);he.gable(E,h,m,T_['瓦'],u1-u0,v1-v0,z,q['脊']=='v',q['升高'],.4,.2,4 if mid else 2)
    for c in X['烟囱']:p=(c['u'],-c['v']);f.cyl('ink',(*p,tp-.2),(*p,c['顶']),.07,8);f.cyl('ink',(*p,c['顶']+.06),(*p,c['顶']+.16),.16,10,.03)
    BB=[[-W/2,0,W/2,Dp]]+[b['范围'] for b in s['旁边的块']];Ps=ED['S'](BB[0]);D0=X['门'][0]
    HD=X.get('高门')
    if not mid:
        if dd<950:
            for w in X['窗']:
                if w.get('块') or w['面']!='S':continue
                z=L[w['层']-1]['底']+w['底'];B(f,Ps,lit(.6),w['中']-w['宽']/2,0,z,w['中']+w['宽']/2,.05,z+w['高'])
            B(f,Ps,'ink',D0['中']-.6,0,.05,D0['中']+.6,.05,2.1)
            if HD:B(f,Ps,'red',-.55,0,HD['底'],.55,.06,HD['底']+2)
        return
    for fc in'WE':
        Pp=ED[fc](BB[0]);n=max(2,round(Dp/4));[B(f,Pp,'ink',.12+(Dp-.24)*k/n-.07,0,.45,.12+(Dp-.24)*k/n+.07,.05,tp-.3) for k in range(n+1)];B(f,Pp,'ink',0,0,tp-.38,Dp,.06,tp-.24)
    for e in(-1,1):B(f,Ps,'ink',e*(W/2-.11)-.1,0,0,e*(W/2-.11)+.1,.1,tp-(.0 if fr else .3))
    if len(L)>1:B(f,Ps,'ink',-W/2,0,L[1]['底']-.12,W/2,.06,L[1]['底']+.02)
    def lat(Pp,t,ww,z,hh,g,st=.19):
        B(f,Pp,g,t-ww/2,0,z,t+ww/2,.02,z+hh);n=max(3,round(ww/(st if near else .4)));[B(f,Pp,'ink',t-ww/2+ww*i/n-.02,0,z,t-ww/2+ww*i/n+.02,.07,z+hh) for i in range(n+1)]
        for z_ in(z-.05,z+hh-.01):B(f,Pp,'ink',t-ww/2-.05,0,z_,t+ww/2+.05,.1,z_+.06)
        near and B(f,Pp,'ink',t-ww/2,0,z+hh*.62,t+ww/2,.075,z+hh*.62+.035)
    for w in X['窗']:
        z=L[w['层']-1]['底']+w['底'];lat(ED[w['面']](BB[w.get('块',0)]),w['中'],w['宽'],z,w['高'],('glsN' if NI else 'gls0') if w['式'].startswith('店面') else lit(.55))
    q=X.get('山墙格窗')
    if q:lat(Ps,q['中'],q['宽'],q['底'],q['高'],lit(.5))
    q=X.get('小气窗')
    if q:lat(Ps,0,q['宽'],q['底'],q['高'],'dark')
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中'];r=d['宽']/2;h=d['高'];front=d['面']=='S' and not d.get('块')
        for e in(-1,1):B(f,Pp,'ink',t+e*(r+.05)-.05,0,0,t+e*(r+.05)+.05,.12,h+.1)
        B(f,Pp,'ink',t-r-.1,0,h,t+r+.1,.12,h+.11)
        if '敞开' in d['种']:B(f,Pp,'glsN' if NI else 'dark',t-r,0,.05,t+r,.025,h)
        else:B(f,Pp,'ink',t-r,0,.03,t+r,.085,.7);lat(Pp,t,2*r,.7,h-.7,lit(.6),.14)
        n=s['位置']['门前台阶'] if front else 0
        for j in range(n+1):B(f,Pp,'st',t-.8,0,-.17*(j+1)-(.8 if j==n else 0),t+.8,.4+.32*j,-.17*j)
    if HD:
        z=HD['底'];r=HD['宽']/2;h=HD['高'];K=HD['落脚台'];c='red' if K else 'redo'
        B(f,Ps,c,-r,0,z,r,.06,z+h);[B(f,Ps,'ink',e*(r+.05)-.05,0,z,e*(r+.05)+.05,.1,z+h) for e in(-1,1)];B(f,Ps,'ink',-r-.1,0,z+h,r+.1,.1,z+h+.1)
        if K:
            for e in(-1,1):B(f,Ps,'glsN' if NI else 'gls0',e*r/2-r/2+.06,.05,z+h-.55,e*r/2+r/2-.06,.075,z+h-.08);B(f,Ps,'ink',e*.0-.01,.05,z,.01,.075,z+h)
            w=K['宽']/2;B(f,Ps,'ink',-w,0,z-.16,w,1.25,z);[f.cyl('ink',(*Ps(e*w*.82,0),z-1.1),(*Ps(e*w*.82,1.1),z-.15),.06,5) for e in(-1,1)];f.cyl('ink',(*Ps(-w-.3,1.2),z+.07),(*Ps(w+.3,1.2),z+.07),.07,8);q=HD['风签'];p=Ps(q['中'],1.0);f.cyl('ink',(*p,z),(*p,z+q['高']),.012,4)
            if near:
                C=[(0,-.0),(.05,.08),(.06,.2),(.0,.34),(-.06,.2),(-.05,.08)];f.quad('crW',[(p[0]+.02+b,p[1]+a_,z+q['高']) for a_,b in C]);f.quad('crW',[(p[0]+.02+b,p[1]+a_,z+q['高']) for a_,b in C][::-1])
            if near and dd>14 and E['VW'] in('落脚夜','大街') and len(he.LAND)<1:he.LAND.append(1);p=Ps(-.75,.7);q=f(p[0],p[1],z+.03);he.WING(E,q[0],q[1],q[2],a+math.pi*.75,'noW',1.5)
        else:[B(f,Ps,'ink',-r-.12,.06,z+q_,r+.12,.1,z+q_+.13) for q_ in(.5,1.35)]
        q=HD['灯'];p=Ps(q['中'],q['离墙']);he.lampbox(E,f,p[0],p[1],q['底'],NI,False);B(f,Ps,'ink',q['中']-.02,0,q['底']+.47,q['中']+.02,.3,q['底']+.51)
    q=X.get('腰檐')
    if q:
        y=q['伸出'];Q=[(*Ps(q['左'],0),q['到墙']),(*Ps(q['右'],0),q['到墙']),(*Ps(q['右'],y),q['从']-.1),(*Ps(q['左'],y),q['从']-.1)];f.quad(q['瓦'],Q[::-1]);f.quad(q['瓦'],Q);f.quad('ink',[(a_,b,c-.07) for a_,b,c in Q]);f.quad('ink',[(a_,b,c-.07) for a_,b,c in Q][::-1]);B(f,Ps,'ink',q['左'],y-.04,q['从']-.2,q['右'],y+.02,q['从']-.06)
    q=X.get('布帘')
    if q:
        n=q['片'];w=D0['宽']/n;t=D0['中']-D0['宽']/2;[B(f,Ps,CK[q['颜色']],t+j*w+.015,.14,q['到低']+.03*(j%2),t+(j+1)*w-.015,.155,q['从高']) for j in range(n)];f.cyl('ink',(*Ps(t-.05,.15),q['从高']+.02),(*Ps(t+D0['宽']+.05,.15),q['从高']+.02),.02,6)
    q=X.get('方灯')
    if q:p=Ps(q['中'],q['离墙']);he.lampbox(E,f,p[0],p[1],q['底'],NI and q['亮'],near);B(f,Ps,'ink',q['中']-.02,0,q['底']+.47,q['中']+.02,.3,q['底']+.51)
    if near:
        for q in X.get('盆栽',[]):
            u,v=Ps(q['u'],-q['v']);p=f(u,v,0);z=E['H'](p[0],p[1]);h=E['Fr'](p[0],p[1],a,z);k=q['大小'];h.box('nor3' if q['u']>0 else 'st',-.24*k,-.18*k,-.05,.24*k,.18*k,.24*k);h.cyl('tkb',(0,0,.2*k),(.14*k,0,.55*k),.035*k,6);h.cyl('tkb',(.14*k,0,.55*k),(-.02,0,.95*k),.025*k,6);[h.ball('lfp',c_,r_*k,.42,9) for c_,r_ in(((.28*k,0,.58*k),.2),((-.16*k,.04,.72*k),.18),((0,0,1.0*k),.2))]
