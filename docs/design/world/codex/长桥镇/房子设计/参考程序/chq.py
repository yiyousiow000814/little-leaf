# 长桥镇：照 spec.json 画每一栋的外观（放在 /tmp/t 旁边跑，CFG=/tmp/h/长桥镇/chq）
exec(open('/tmp/t/c_长桥镇.py').read())
from fang import B
import json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open('/tmp/h/长桥镇/spec.json'));VWN=_s.argv[2]
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);KIND[k_]=dict(sun=tuple(v_['sun']))
if VWN in KIND:A.update(KIND[VWN])
if VWN in CAMS:P['rel']=1
CLR=CAMS.get(VWN);DC={'#3f7f8c':'dr0','#c8553f':'dr1','#d9a441':'dr2','#3f8a78':'gr'}
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        hd=math.hypot(q['w'],q['d'])/2
        if -hd-2<p<n-5 and o<hd*.8+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
DONE=set()
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,Dp=s['宽'],s['深'];hw=W/2;NI=E['NIGHT'];f=E['Fr'](x,y,a,z0+.05);D_=E['dc'](x,y);near=D_<48;mid=D_<150;R=random.Random(s['编号']);L=X['层'];wm=L[0]['料'];T_=X['屋顶'];rm=T_['瓦'];H=T_['檐口'];r=T_['升高'];lit=lambda p:R.random()<p
    f.box('sto',-hw-.05,-Dp-.05,-4,hw+.05,.05,.95);f.box(wm,-hw,-Dp,.95,hw,0,H);gab=T_['脊']=='山墙朝街';o=.35
    if gab:
        for e in(-1,1):two(f,rm,[(e*(hw+o),-Dp-.3,H-o*r/hw+.1),(e*(hw+o),.75,H-o*r/hw+.1),(0,.75,H+r+.1),(0,-Dp-.3,H+r+.1)]);yy=0 if e>0 else -Dp;two(f,wm,[(-hw,yy,H),(hw,yy,H),(0,yy,H+r)])
        f.cyl(rm+'d',(0,-Dp-.3,H+r+.14),(0,.78,H+r+.14),.11,6);y_=.6;C=[(-hw-.1,y_,H+.02),(0,y_,H+r),(hw+.1,y_,H+.02)]
        for p,q in zip(C,C[1:]):f.cyl('gr',p,q,.12,4)
        f.cyl('gr',C[0],C[2],.12,4)
        if mid:
            for i in range(1,6):t=-1+i/3;zz=H+r*(1-abs(t));f.cyl('gr',(t*hw,y_,H),(t*hw,y_,zz),.065,4);i<5 and f.cyl('gr',(t*hw,y_,zz if i<3 else H),((t+1/3)*hw,y_,H if i<3 else H+r*(1-abs(t+1/3))),.055,4)
    else:
        two(f,rm,[(-hw-.25,-Dp-.35,H+.1),(hw+.25,-Dp-.35,H+.1),(hw+.25,.55,H+r+.1),(-hw-.25,.55,H+r+.1)]);f.box(wm,-hw,-.12,H,hw,0,H+r)
        for e in(-1,1):two(f,wm,[(e*hw,-Dp,H),(e*hw,0,H),(e*hw,0,H+r-.05)])
        f.box('cr',-hw-.27,.5,H+r-.18,hw+.27,.58,H+r+.14)
        if mid:
            n=max(2,round(W/1.7))
            for i in range(n+1):u=-hw+.15+(W-.3)*i/n;f.cyl('gr',(u,0,H+r-1.0),(u,.5,H+r-.12),.05,4)
    for q in X.get('天窗',[]):
        if L[-1]['层']==q['层'] and mid:
            a0,b0,a1,b1=q['范围'];zz=lambda u,v:H+.16+(r*(1-v/Dp) if not gab else r*(1-abs(u)/hw));two(f,'gls0',[(u,-v,zz(u,v)) for u,v in((a0,b0),(a1,b0),(a1,b1),(a0,b1))])
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];z=q['檐口'];rr=q['升高'];k=q['在'];f.box('sto',u0-.04,-v1-.04,-4,u1+.04,-v0+.04,.6);f.box(wm,u0,-v1,.6,u1,-v0,z);g=lambda u,v:z+.08+rr*{'E':(u1-u)/(u1-u0),'W':(u-u0)/(u1-u0),'N':(v1-v)/(v1-v0),'S':(v-v0)/(v1-v0)}[k];e=.2;two(f,rm,[(u,-v,g(u,v)) for u,v in((u0-e,v0-e),(u1+e,v0-e),(u1+e,v1+e),(u0-e,v1+e))])
    for c in X['烟囱']:f.box('sto',c['u']-.38,-c['v']-.38,H-.5,c['u']+.38,-c['v']+.38,c['顶']-.5);f.cyl('gr',(c['u'],-c['v'],c['顶']-.5),(c['u'],-c['v'],c['顶']),.15,8)
    if X.get('信号臂') and D_<420:q=X['信号臂'];qiao.arm(E,f,q['u'],-q['v'],q['底'],q['抬着'],q['杆高'],q['朝'],1.0 if near else 1.25)
    BB=[[-hw,0,hw,Dp]]+[b['范围'] for b in s['旁边的块']];ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))};Ps=ED['S'](BB[0])
    for w in X['窗']:
        Pp=ED[w['面']](BB[w.get('块',0)]);z=L[w['层']-1]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高']
        if not mid:B(f,Pp,'glsN' if NI and lit(.5) else 'gls0',t-ww/2,0,z,t+ww/2,.05,z+hh);continue
        if w['式'].startswith('店面'):
            B(f,Pp,'gr',t-ww/2-.09,0,.05,t+ww/2+.09,.06,z+hh+.12);B(f,Pp,'slp',t-ww/2,.04,.1,t+ww/2,.11,z-.08);B(f,Pp,'glsN' if NI else 'gls0',t-ww/2,.05,z,t+ww/2,.09,z+hh);n=max(2,round(ww/.8))
            for k in range(1,n):x_=t-ww/2+ww*k/n;B(f,Pp,'gr',x_-.025,.07,z,x_+.025,.12,z+hh)
            B(f,Pp,'gr',t-ww/2,.07,z+hh*.74,t+ww/2,.12,z+hh*.74+.05)
            if near:
                B(f,Pp,'wd1',t-ww/2-.02,.05,z-.08,t+ww/2+.02,.5,z);K=R.choice([['cl0','cl1','cr'],['tr0','tr1','tr2'],['pot','brs','cl1'],['noW','cl2','cr']])
                for u in range(int(ww/.42)):
                    x_=t-ww/2+.25+u*.42;c=R.choice(K);h_=R.uniform(.16,.36)
                    if lit(.75):f.cyl(c,(x_,.3,z),(x_,.3,z+h_),.12,9,R.choice([.12,.08,.14])) if c not in('tr0','tr1','tr2') else f.box(c,x_-.15,.18,z,x_+.15,.42,z+h_)
        elif w['式']=='廊上的落地门':
            B(f,Pp,'gr',t-ww/2-.09,0,z,t+ww/2+.09,.05,z+hh+.09);B(f,Pp,'glsN' if NI else 'gls0',t-ww/2,.04,z+.5,t+ww/2,.08,z+hh);B(f,Pp,'slp',t-ww/2,.04,z,t+ww/2,.09,z+.5);B(f,Pp,'gr',t-.03,.05,z,t+.03,.1,z+hh)
        else:qiao.window(f,Pp,t,z,ww,hh,NI,lit(.55),2 if ww>1.2 else 1)
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中'];q=d['宽']/2;h=d['高'];front=d['面']=='S' and not d.get('块');cm=DC.get(X['门颜色'],'gr') if front else 'slp'
        B(f,Pp,'gr',t-q-.12,0,0,t+q+.12,.05,h+.12 if not front else 2.65);B(f,Pp,cm,t-q,.04,0,t+q,.1,h)
        if '玻璃' in d['种']:B(f,Pp,'glsN' if NI else 'gls0',t-q+.13,.06,.85,t+q-.13,.12,h-.13)
        if front:
            B(f,Pp,'glsN' if NI else 'gls0',t-q,.04,2.22,t+q,.1,2.56);B(f,Pp,'brs',t+q-.14,.1,1.0,t+q-.1,.17,1.25);n=s['位置']['门前台阶']
            for j in range(n+1):B(f,Pp,'sto',t-.8,0,-.17*(j+1)-(.8 if j==n else 0),t+.8,.4+.3*j,-.17*j)
    if X.get('桥架廊'):
        q=X['桥架廊'];z=q['底'];u0,u1,o_=q['从'],q['到'],q['伸出'];f.box('slp',u0,0,z-.08,u1,o_,z+.06);truss(f,'gr',(u0+.05,o_,z+.05),(u1-.05,o_,z+.05),1.1,max(4,round(W/1.15)),.06)
        for u in(u0+.05,u1-.05):f.cyl('gr',(u,o_,z),(u,0,z-1.05),.07,4);f.cyl('gr',(u,0,z+1.15),(u,o_,z+1.15),.05,4)
        if near and q['花盆']:
            for i in range(3):u=-hw*.6+i*W*.28;f.ball(R.choice(['lfg','lfh','arm']),(u,o_-.25,z+.42),.24,.9,8);f.cyl('pot',(u,o_-.25,z+.06),(u,o_-.25,z+.3),.13,8,.18)
        if near and q['晾布']:f.box(R.choice(['cl0','cl1','cl2']),hw*.1,o_+.02,z+.45,hw*.1+.9,o_+.07,z+1.22)
    if X.get('雨棚'):q=X['雨棚'];canopy2(f,q,mid)
    if X.get('双头灯') and near:qiao.lampd(E,f,X['双头灯']['中'],0,2.35,True)
    if X.get('招牌') and near:sign(f,Ps,X['招牌'],X.get('雨棚'))
    if X.get('门口的行李') and near:
        q=X['门口的行李']
        for i in range(q['几只']):c=['tr0','tr1','tr2'][(i+s['编号'])%3];a_=q['中']+i*.62-.5;hh=.45+.25*R.random();f.box(c,a_-.26,.7,-.17*s['位置']['门前台阶']-.05,a_+.26,1.05,hh);[f.box('brs',a_+x_-.03,.69,.05,a_+x_+.03,1.06,hh+.01) for x_ in(-.14,.14)];f.cyl('woodd',(a_-.09,.87,hh+.07),(a_+.09,.87,hh+.07),.025,4)
def canopy2(f,q,near):
    u0,u1,z,o=q['从'],q['到'],q['外边高'],q['伸出'];two(f,'rf0',[(u0,0,z+.35),(u1,0,z+.35),(u1,o,z),(u0,o,z)]);n=max(4,int((u1-u0)/.32));f.box('cr',u0,o-.03,z-.12,u1,o+.03,z+.05)
    if near:
        for i in range(n):a=u0+(u1-u0)*i/n;b=u0+(u1-u0)*(i+1)/n;two(f,'cr',[(a,o,z-.12),(b,o,z-.12),(b,o,z-.26),((a+b)/2,o,z-.42),(a,o,z-.26)])
    for u in q['铁架在']:
        f.cyl('gr',(u,0,z+.3),(u,o,z),.06,4);C=[(u,o*.8*math.sin(t),z-1.15+1.15*(1-math.cos(t))) for t in(0,.45,.9,1.3,1.57)]
        for a,b in zip(C,C[1:]):f.cyl('gr',a,b,.05,4)
def sign(f,Pp,q,can):
    t=q['中'];o1=.62;Z=q['铁杆高']-.42;f.cyl('gr',(*Pp(t,0),Z+.36),(*Pp(t,1.0),Z+.36),.02,6);[f.cyl('gr',(*Pp(t,e),Z+.36),(*Pp(t,e),Z+.2),.01,4) for e in(.45,.8)]
    a,b=Pp(t-.03,o1),Pp(t+.03,o1);f.cyl('cr',(*a,Z),(*b,Z),.28,24);a,b=Pp(t-.036,o1),Pp(t+.036,o1);bg=DC[q['颜色']];f.cyl(bg,(*a,Z),(*b,Z),.25,24);G='cr';n=q['样子']
    for e in(-1,1):
        pt=lambda y,z:(*Pp(t+e*.05,o1+y),Z+z);bx=lambda y0,z0,y1,z1,m=G:two(f,m,[pt(y0,z0),pt(y1,z0),pt(y1,z1),pt(y0,z1)]);L_=lambda y0,z0,y1,z1,r=.016,m=G:f.cyl(m,pt(y0,z0),pt(y1,z1),r,6);dk=lambda y,z,r,m=G:f.cyl(m,(*Pp(t+e*.045,o1+y),Z+z),(*Pp(t+e*.055,o1+y),Z+z),r,16)
        if n=='箱子':bx(-.15,-.12,.15,.07);L_(-.05,.07,-.05,.13);L_(.05,.07,.05,.13);L_(-.05,.13,.05,.13);[L_(k,-.12,k,.07,.012,bg) for k in(-.08,.08)]
        elif n=='汤碗和勺' or n=='研钵':two(f,G,[pt(-.14,.02),pt(.14,.02),pt(.08,-.12),pt(-.08,-.12)]);L_(.02,.02,.1,.16,.02)
        elif n=='便当盒':bx(-.15,-.09,.15,.09);bx(-.13,-.07,-.01,.07,bg);dk(.07,.02,.04,bg)
        elif n=='伞':two(f,G,[pt(-.16,.0),pt(.16,.0),pt(.08,.12),pt(-.08,.12)]);L_(0,.14,0,-.14,.014);L_(0,-.14,.06,-.14,.014)
        elif n=='铜壶':dk(0,-.03,.1);L_(.09,-.02,.17,.07,.02);L_(-.1,.04,-.16,.0);L_(-.16,0,-.1,-.07)
        elif n=='剪刀':L_(-.08,.15,.06,-.06);L_(.08,.15,-.06,-.06);dk(-.08,-.11,.05);dk(.08,-.11,.05)
        elif n=='苹果':dk(0,-.03,.11);L_(0,.07,.03,.15,.012)
        elif n=='钥匙':dk(-.1,0,.06);L_(-.05,0,.16,0);L_(.15,0,.15,-.07);L_(.1,0,.1,-.06)
        elif n=='麦穗结面包':[dk(.09*math.cos(k*math.pi/3),.09*math.sin(k*math.pi/3),.05) for k in range(6)]
        elif n=='鞋':two(f,G,[pt(-.15,-.1),pt(.15,-.1),pt(.14,-.03),pt(-.15,-.02)]);bx(-.15,-.02,-.05,.12)
        elif n=='月亮和枕头':dk(0,.05,.09);dk(.05,.08,.075,bg);bx(-.14,-.13,.14,-.06)
        elif n.startswith('卷起来'):[dk(-.09+k*.09,-.04+(k==1)*.1,.06) for k in range(3)]
        elif n=='绳结':[[L_(c+.075*math.cos(k),.075*math.sin(k),c+.075*math.cos(k+.7),.075*math.sin(k+.7),.018) for k in(0,.7,1.4,2.1,2.8,3.5,4.2,4.9,5.6)] for c in(-.05,.05)]
        else:two(f,G,[pt(-.13,.0),pt(.13,.0),pt(.09,-.13),pt(-.09,-.13)]);L_(-.13,0,-.05,.12);L_(.13,0,.05,.12);L_(-.05,.12,.05,.12)
_th=things
def things(E):
    if VWN in CAMS:gx.maptrees(E,200);return
    _th(E)
