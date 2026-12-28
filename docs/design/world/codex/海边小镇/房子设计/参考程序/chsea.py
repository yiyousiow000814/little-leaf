# 海边小镇：照 sea/spec.json 画每一栋的外观
exec(open('/tmp/t/c_海边小镇.py').read())
from fang import B
import json as _j,sys as _s,os as _o
_old=globals().get('HOUSE',house);SP=_j.load(open('/tmp/h/sea/spec.json'));VWN=_s.argv[2]
SHN={c:n for n,c in D};SHN['#8a6a4b']='wdb'
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(VWN)
_M=MATS
def MATS(E):
    _M(E);m=E['mat'];NI=E['NIGHT']
    m('wdb','#8a6a4b',var=.14);m('wdk','#6b4f38',var=.14);m('ir','#3a3d3c',var=.05);m('gold','#d9b25c',rough=.4,var=.08);m('gl','#5b6d72' if not NI else '#ffb85c',rough=.2,var=0,**(dict(em=.34) if NI else {}));m('gld','#475459' if not NI else '#1d262e',rough=.25,var=0);m('bgv','#c2527a',var=.2)
    m('potc','#b0683c',var=.12);m('canw','#efe6d2',var=.06)
def win(f,Pp,t,z,w,h,near,shut=None):
    B(f,Pp,'w9',t-w/2-.08,0,z-.02,t+w/2+.08,.03,z+h+.08);B(f,Pp,'gl' if random.random()<.45 else 'gld',t-w/2,.0,z,t+w/2,.045,z+h);B(f,Pp,'st2',t-w/2-.14,0,z-.1,t+w/2+.14,.12,z-.01)
    if near:
        B(f,Pp,'w9',t-.035,.0,z,t+.035,.07,z+h)
        for k in(.34,.67):B(f,Pp,'w9',t-w/2,.0,z+h*k-.025,t+w/2,.07,z+h*k+.025)
    if shut:
        for e in(-1,1):
            c=t+e*(w/2+.06+w*.25);B(f,Pp,shut,c-w*.25,.03,z-.03,c+w*.25,.075,z+h+.04)
            if near:
                for k in range(int(h/.09)):B(f,Pp,'dark',c-w*.25+.06,.074,z+.06+k*.09,c+w*.25-.06,.077,z+.075+k*.09)
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
DONE=set()
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,Dp=s['宽'],s['深'];NI=E['NIGHT']
    f=E['Fr'](x,y,a,z0+.05);f.fc=E['face'];near=E['nr'](x,y,48);det=E['nr'](x,y,130);R=random.Random(s['编号']);random.seed(s['编号']);L=X['层'];tp=X['屋顶']['檐口'];rise=X['屋顶']['升高']
    ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))}
    bx=lambda m,u0,v0,z0,u1,v1,z1:f.box(m,min(u0,u1),min(-v0,-v1),z0,max(u0,u1),max(-v0,-v1),z1)
    m=L[0]['料'];bx('st2',-W/2-.05,-.05,-6,W/2+.05,Dp+.05,.3);bx(m,-W/2,0,.3,W/2,Dp,tp)
    T_=X['屋顶'];g=E['Fr'](*f(0,-Dp/2,0)[:2],a,z0+.05);g.fc=E['face'];ru=T_['脊']=='跟街平行';Rf=dict(fang.S0,**BASE);Rf.update(pitch=rise/(Dp if ru else W),eave=.38,rake=.06,th=.12);fang.roof(g,Rf,T_['瓦'],W,Dp,tp,ru,'gable',m)
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];z=q['檐口'];bx('st2',u0-.04,v0-.04,-6,u1+.04,v1+.04,.3);bx(m,u0,v0,.3,u1,v1,z);w,d=u1-u0,v1-v0;g=E['Fr'](*f((u0+u1)/2,-(v0+v1)/2,0)[:2],a,z0+.05);g.fc=E['face'];r_=q['脊']=='u';Rf.update(pitch=q['升高']/(d if r_ else w),eave=.25,rake=.06);fang.roof(g,Rf,T_['瓦'],w,d,z,r_,'gable',m)
    for c in X['烟囱']:bx(m,c['u']-.25,c['v']-.25,tp-.2,c['u']+.25,c['v']+.25,c['顶']-.25);[bx(m,c['u']+e*.2-.05,c['v']-.25,c['顶']-.25,c['u']+e*.2+.05,c['v']+.25,c['顶']) for e in(-1,1)];bx('ro1',c['u']-.33,c['v']-.33,c['顶'],c['u']+.33,c['v']+.33,c['顶']+.07)
    if not det:return
    BB=[[-W/2,0,W/2,Dp]]+[b['范围'] for b in s['旁边的块']];sc=SHN[X['窗板颜色']];Ps=ED['S'](BB[0])
    for w in X['窗']:
        k=w.get('块',0);b=BB[k];i=w['层']-1;Pp=ED[w['面']](b);z=L[i]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高']
        if w['式']=='店面宽窗':
            B(f,Pp,sc,t-ww/2-.09,0,.0,t+ww/2+.09,.07,z+hh+.1);B(f,Pp,'gl',t-ww/2,.05,z,t+ww/2,.085,z+hh);n=max(2,round(ww/.7))
            for u in range(1,n):B(f,Pp,sc,t-ww/2+u*ww/n-.025,.06,z,t-ww/2+u*ww/n+.025,.11,z+hh)
            B(f,Pp,sc,t-ww/2,.06,z+hh-.5,t+ww/2,.11,z+hh-.45);B(f,Pp,'w9',t-ww/2-.12,.05,z-.09,t+ww/2+.12,.2,z-.01);continue
        win(f,Pp,t,z,ww,hh,near,SHN.get(w['窗板']) if w.get('窗板') else None)
        if w.get('阳台'):
            q=w['阳台'];h_=q['宽']/2;B(f,Pp,'w9',t-h_,0,z-.14,t+h_,q['伸出'],z-.02)
            for e in(-1,1):B(f,Pp,'w9',t+e*(h_-.2)-.06,0,z-.34,t+e*(h_-.2)+.06,.45,z-.14)
            for j in range(int(q['宽']/.13)+1):p=Pp(t-h_+.03+j*(q['宽']-.06)/int(q['宽']/.13),q['伸出']-.04);f.cyl('ir',(*p,z-.02),(*p,z+1),.009,4)
            for e in(-1,1):
                for j in range(1,6):p=Pp(t+e*(h_-.03),j*(q['伸出']-.04)/6);f.cyl('ir',(*p,z-.02),(*p,z+1),.009,4)
                f.cyl('ir',(*Pp(t+e*(h_-.03),0),z+1),(*Pp(t+e*(h_-.03),q['伸出']-.04),z+1),.018,5)
            f.cyl('ir',(*Pp(t-h_+.03,q['伸出']-.04),z+1),(*Pp(t+h_-.03,q['伸出']-.04),z+1),.02,5)
            if q['花盆']:p=Pp(t+h_-.28,.5);E['pot'](*f(*p,z),.75,'geo')
        if w.get('花盆') and near:
            B(f,Pp,'potc',t-ww/2,.06,z-.05,t+ww/2,.25,z+.12)
            for _ in range(14):u_,v_=Pp(t+R.uniform(-.5,.5)*ww,.16+R.uniform(-.08,.12));oas.leafs('rt1',f(u_,v_,z+.17+R.uniform(-.03,.12)),.11,R);R.random()<.5 and f.ball(R.choice(['geo','geo','w9']),(u_,v_,z+.26+R.uniform(-.04,.08)),.045,.8,6)
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中'];r=d['宽']/2;h=d['高'];front=d['面']=='S' and not d.get('块');cm=SHN[X['门颜色']] if front or '楼上' in d['种'] else 'wdb'
        B(f,Pp,'w9',t-r-.1,0,0,t+r+.1,.04,h+.1);B(f,Pp,cm,t-r,.0,0,t+r,.07,h)
        if near:
            if '玻璃' in d['种']:B(f,Pp,'gl',t-r+.14,.06,.9,t+r-.14,.08,h-.14)
            else:[B(f,Pp,'dark',t-r+k*2*r/5-.006,.068,.05,t-r+k*2*r/5+.006,.073,h-.05) for k in range(1,5)]
            B(f,Pp,'gold',t+r-.13,.07,1.0,t+r-.07,.12,1.1)
        if front:
            n=s['位置']['门前台阶']
            for j in range(n+1):B(f,Pp,'st2',t-.75,0,-.17*(j+1)-(.8 if j==n else 0),t+.75,.35+.3*j,-.17*j)
    for q in X.get('晾衣绳',[]):
        z=L[q['层']-1]['底']+q['高']
        for e in('从','到'):f.cyl('ir',(*Ps(q[e],0),z-.05),(*Ps(q[e],.5),z),.016,5)
        oas.line(E,f(*Ps(q['从'],.5),z),f(*Ps(q['到'],.5),z),R,max(3,int(W*.65)))
    if X.get('布棚'):
        q=X['布棚'];n=max(2,round((q['到']-q['从'])/q['宽条']));cc=[SHN[q['颜色'][0]],'canw']
        for u in range(n):
            a0,a1=q['从']+(q['到']-q['从'])*u/n,q['从']+(q['到']-q['从'])*(u+1)/n;A=lambda t,o,z:f(*Ps(t,o),z);Q=[A(a0,.02,q['高']),A(a1,.02,q['高']),A(a1,q['伸出'],q['低边']),A(a0,q['伸出'],q['低边'])];E['face'](cc[u%2],Q);E['face'](cc[u%2],Q[::-1]);Q=[A(a0,q['伸出'],q['低边']),A(a1,q['伸出'],q['低边']),A(a1,q['伸出'],q['低边']-.2),A(a0,q['伸出'],q['低边']-.2)];E['face'](cc[u%2],Q);E['face'](cc[u%2],Q[::-1])
        for t in(q['从']+.05,q['到']-.05):f.cyl('ir',(*Ps(t,0),q['低边']-.15),(*Ps(t,q['伸出']),q['低边']),.014,5)
    for q in X.get('咬掉的灰泥',[]):B(f,Ps,'stain',q['从'],0,.3,q['从']+q['宽'],.008,.3+q['高'])
    if X.get('门灯') and near:
        t=X['门灯']['中'];p0,p1=Ps(t,0),Ps(t,.3);f.cyl('ir',(*p0,2.5),(*p1,2.55),.014,5);f.cyl('ir',(*p1,2.36),(*p1,2.42),.13,12,.02);f.ball('lit' if NI else 'w9',(*p1,2.3),.075,1,10)
    if X.get('招牌'):sign(f,Ps,X['招牌'])
    if X.get('藤') and near:
        q=X['藤']
        for _ in range(int((q['到']-q['从'])*q['高']*34)):
            h=q['高']*R.random()**.8;t=R.gauss((q['从']+q['到'])/2,(.14+.3*h/q['高'])*(q['到']-q['从']));u,v=Ps(t,R.uniform(.02,.2));oas.leafs(R.choice(['rt1','bgv','bgv']),f(u,v,h),R.uniform(.1,.17),R)
def sign(f,Pp,q):
    t=q['中'];o1=.6;P3=lambda o,z:(*Pp(t,o),z);H=q['铁杆高'];Z=H-.42;f.cyl('ir',P3(0,H),P3(.98,H),.02,6);f.cyl('ir',P3(0,H-.38),P3(.5,H-.02),.014,5)
    for e in(.42,.78):f.cyl('ir',P3(e,H),P3(e,Z+.2),.008,4)
    a_=Pp(t-.03,o1);b_=Pp(t+.03,o1);f.cyl('w9',(*a_,Z),(*b_,Z),.28,24);a_=Pp(t-.036,o1);b_=Pp(t+.036,o1);bg=SHN[q['颜色']];f.cyl(bg,(*a_,Z),(*b_,Z),.25,24)
    n=q['样子'];G='b5' if bg in('b3','b4') else 'w9';pt=lambda y,z,e:(*Pp(t+e*.05,o1+y),Z+z)
    for e in(-1,1):
        D_=lambda y,z,r,m=G:f.cyl(m,pt(y,z,e*.6),pt(y,z,e),r,18)
        L_=lambda y0,z0,y1,z1,r=.016,m=G:f.cyl(m,pt(y0,z0,e),pt(y1,z1,e),r,6)
        def PG(Q,m=G):
            V_=[f(*pt(y,z,e)) for y,z in Q];f.fc(m,V_);f.fc(m,V_[::-1])
        arc=lambda cy,cz,r,a0,a1,w=.018,k=10:[L_(cy+r*math.cos(a0+(a1-a0)*i/k),cz+r*math.sin(a0+(a1-a0)*i/k),cy+r*math.cos(a0+(a1-a0)*(i+1)/k),cz+r*math.sin(a0+(a1-a0)*(i+1)/k),w) for i in range(k)]
        if n=='铜壶':D_(0,-.03,.1);PG([(-.06,.06),(.06,.06),(.03,.11),(-.03,.11)]);L_(.09,-.02,.17,.07,.02);L_(-.1,.04,-.16,.0);L_(-.16,0,-.1,-.07)
        elif n in('汤碗和勺','研钵'):PG([(-.13,.02),(.13,.02),(.08,-.12),(-.08,-.12)]);L_(.02,.02,.1,.16,.02)
        elif n=='剪刀':L_(-.08,.15,.06,-.06);L_(.08,.15,-.06,-.06);D_(-.08,-.11,.05);D_(.08,-.11,.05)
        elif n=='麦穗结面包':[D_(.09*math.cos(k*math.pi/3),.09*math.sin(k*math.pi/3),.05) for k in range(6)]
        elif n=='一枝花':L_(0,-.17,0,.02);[D_(.07*math.cos(k*1.257),.07+.07*math.sin(k*1.257),.043) for k in range(5)];L_(0,-.1,.08,-.04)
        elif n=='钥匙':D_(-.1,0,.06);L_(-.05,0,.16,0);L_(.15,0,.15,-.07);L_(.1,0,.1,-.06)
        elif n=='鱼':PG([(-.15,0),(-.09,.055),(-.01,.07),(.09,0),(-.01,-.07),(-.09,-.055)]);PG([(.07,0),(.16,.07),(.16,-.07)])
        elif n=='泳圈':arc(0,0,.13,0,6.283,.034,18);[D_(.13*math.cos(k*1.571+.78),.13*math.sin(k*1.571+.78),.045,'b2' if bg!='b2' else 'b5') for k in range(4)]
        elif n=='鱼钩':L_(.05,.15,.05,-.04,.018);arc(-.02,-.04,.07,0,-math.pi,.018);L_(-.09,-.04,-.045,-.0,.016);arc(.05,.17,.025,0,6.28,.01,8)
        elif n=='贝壳':
            PG([(0,-.13)]+[(.16*math.cos(.35+k*2.44/8),-.03+.16*math.sin(.35+k*2.44/8)) for k in range(9)]);[L_(0,-.12,.15*math.cos(.5+k*2.14/4),-.03+.15*math.sin(.5+k*2.14/4),.007,bg) for k in range(5)];PG([(-.05,-.15),(.05,-.15),(.03,-.1),(-.03,-.1)])
        elif n=='蛋筒冰淇淋':PG([(-.07,.0),(.07,.0),(0,-.18)],'b3' if bg!='b3' else 'b2');D_(0,.05,.08)
        elif n=='绳结':arc(-.05,0,.075,0,6.283,.02,14);arc(.05,0,.075,0,6.283,.02,14);L_(-.05,-.075,-.16,-.11,.02);L_(.05,-.075,.16,-.11,.02)
        elif n=='水波':[[arc(-.12+k*.08,z,.04,0 if k%2 else math.pi,math.pi if k%2 else 0,.014,6) for k in range(4)] for z in(.07,-.01,-.09)]
        elif n=='齿轮':arc(0,0,.1,0,6.283,.03,16);[L_(.11*math.cos(k*.785),.11*math.sin(k*.785),.16*math.cos(k*.785),.16*math.sin(k*.785),.022) for k in range(8)]
        elif n=='漆罐':PG([(-.09,-.14),(.09,-.14),(.09,.05),(-.09,.05)]);arc(0,.05,.09,0,math.pi,.01);PG([(-.09,.05),(.02,.05),(-.0,-.05),(-.05,.0),(-.07,-.03)],'b3' if bg!='b3' else 'b2')
        elif n=='灯':PG([(-.07,-.12),(.07,-.12),(.1,.08),(-.1,.08)]);L_(-.1,.08,0,.16);L_(.1,.08,0,.16)
        else:PG([(-.13,.0),(.13,.0),(.09,-.13),(-.09,-.13)]);arc(0,0,.13,0,math.pi,.014)
def PRE(E):
    import shu
    MATS(E);oas.mats(E);shu.mats(E,('#4f7038','#668a48','#83a35c','#456433'))
