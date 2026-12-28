# 旧城区：照 spec.json 画每一栋的外观（底子是 cjc.py）
exec(open('/tmp/t/cjc.py').read())
_old=HOUSE
import json as _j,sys as _s,os as _o
SP=_j.load(open('/tmp/h/spec.json'));DONE=set();VWN=_s.argv[2]
SHN={'#4f6f62':'sh0','#7a4238':'sh1','#3f5668':'sh2','#8a7048':'sh3','#5f6a4a':'sh4','#6b5240':'sh5','#7a5d42':'wd2','#5a4433':'wdk'}
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(VWN)
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
    for g in s.get('同一栋') or []:
        if str(g) not in DONE:DONE.add(str(g));draw(E,SP[str(g)])
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,D=s['宽'],s['深'];NI=E['NIGHT']
    f=E['Fr'](x,y,a,z0+.05);f.fc=E['face'];near=E['nr'](x,y,48);det=E['nr'](x,y,130);R=random.Random(s['编号']);random.seed(s['编号'])
    J=X['层'][-1]['前墙伸出'];L=X['层'];tp=X['屋顶']['檐口'];rise=X['屋顶']['升高']
    ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))}
    bx=lambda m,u0,v0,z0,u1,v1,z1:f.box(m,min(u0,u1),min(-v0,-v1),z0,max(u0,u1),max(-v0,-v1),z1)
    bx('g1',-W/2-.06,-.06,-6,W/2+.06,D+.06,.3)
    dz=E['H'](*f(0,.6,0)[:2])
    for i,l in enumerate(L):
        b=[-W/2,-l['前墙伸出'],W/2,D];z,h,m=l['底'],l['高'],l['料'];fr=m=='fr';bx('p0' if fr else m,b[0],b[1],z,b[2],b[3],z+h)
        if i and l['前墙伸出'] and i==1:
            bx('wdk' if fr else 'tr2',-W/2,b[1]-.02,z-.16,W/2,.1,z+.02)
            if det:
                n=int(W/.9)
                for u in range(n+1):t=-W/2+.12+u*(W-.24)/max(1,n);bx('wdk' if fr else 'tr2',t-.08,b[1]+.04,z-.42,t+.08,0,z-.14)
        elif i and m!=L[i-1]['料']:bx('tr2',b[0]-.04,b[1]-.05,z-.07,b[2]+.04,b[3]+.05,z+.07)
        if fr and det:
            for sd,t0,t1 in(('S',-W/2,W/2),('N',-W/2,W/2),('W',0,D),('E',0,D)):
                Pp=ED[sd](b);n=max(2,round((t1-t0)/1.15))
                for u in range(n+1):t=t0+.07+(t1-t0-.14)*u/n;B(f,Pp,'wdk',t-.07,-.01,z,t+.07,.035,z+h)
                for zz in(z+.07,z+.85,z+h-.1):B(f,Pp,'wdk',t0,-.01,zz-.06,t1,.04,zz+.07)
    k_=X['屋顶'].get('檐下多出的墙',0);top_=L[-1]
    if k_:bx('p0' if top_['料']=='fr' else top_['料'],-W/2,-top_['前墙伸出'],tp-k_,W/2,D,tp)
    Rf=dict(fang.S0,**BASE);T_=X['屋顶'];top='p0' if L[-1]['料']=='fr' else L[-1]['料'];g_=s.get('同一栋');first=not g_ or g_[0]==s['编号']
    if first:
        w_=W;uc=0
        if g_:
            us=[]
            for k in g_:
                t=SP[str(k)];px,py=t['位置']['门面正中'][0]-ox-x,t['位置']['门面正中'][1]-oy-y;c=px*rx+py*ry;us+=[c-t['宽']/2,c+t['宽']/2]
            w_=max(us)-min(us);uc=(max(us)+min(us))/2
        dd=D+J;g=E['Fr'](*f(uc,-(D-J)/2,0)[:2],a,z0+.05);g.fc=E['face'];ru=T_['脊']=='跟街平行';Rf.update(pitch=rise/(dd if ru else w_),eave=.32,rake=.12,th=.14);fang.roof(g,Rf,T_['瓦'],w_,dd,tp,ru,'gable',top)
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];z=q['檐口'];bx(q['料'],u0,v0,0 if 0 else -4,u1,v1,min(z,3.3));z>3.3 and bx(L[min(1,len(L)-1)]['料'] if L[min(1,len(L)-1)]['料']!='fr' else 'p0',u0,v0,3.3,u1,v1,z)
        w,d=u1-u0,v1-v0;g=E['Fr'](*f((u0+u1)/2,-(v0+v1)/2,0)[:2],a,z0+.05);g.fc=E['face'];ru=q['脊']=='u';Rf.update(pitch=q['升高']/(d if ru else w),eave=.25,rake=.1);fang.roof(g,Rf,T_['瓦'],w,d,z,ru,'gable',q['料'])
    if not det:
        for c in X['烟囱'][:1]:bx(c['料'],c['u']-.4,c['v']-.32,tp-.2,c['u']+.4,c['v']+.32,c['顶'])
        return
    for c in X['烟囱']:
        bx(c['料'],c['u']-.4,c['v']-.32,tp-.2,c['u']+.4,c['v']+.32,c['顶']);[f.cyl('ro2',(c['u']+e*.2,-c['v'],c['顶']),(c['u']+e*.2,-c['v'],c['顶']+.35),.12,8,.1) for e in(-1,1)]
    BB=[[-W/2,0,W/2,D]]+[b['范围'] for b in s['旁边的块']];sc=SHN.get(X['窗板颜色'],'sh0')
    for w in X['窗']:
        k=w.get('块',0);b=list(BB[k]);i=w['层']-1
        if not k:b[1]=-L[i]['前墙伸出']
        Pp=ED[w['面']](b);z=L[i]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高']
        if w['式']=='店面石拱窗':
            r=ww/2;FAN(f,Pp,'tr',t,.0,r+.18,2.95,.05);FAN(f,Pp,'gl',t,.55,r,2.2,.08);B(f,Pp,sc,t-r,.05,.0,t+r,.12,.62)
            for e in(-.34,.34):B(f,Pp,sc,t+e*r-.03,.07,.6,t+e*r+.03,.12,2.65)
            B(f,Pp,sc,t-r,.07,1.95,t+r,.12,2.03);continue
        if w['式']=='堵起来的旧窗':B(f,Pp,'tr2',t-ww/2-.1,0,z-.1,t+ww/2+.1,.03,z+hh+.1);B(f,Pp,w['料'],t-ww/2,.0,z,t+ww/2,.045,z+hh);continue
        win(f,Pp,t,z,ww,hh,near,SHN.get(w['窗板']) if w.get('窗板') else None)
        if w.get('花盆') and near:
            B(f,Pp,'wd2',t-ww/2,.08,z-.13,t+ww/2,.3,z+.05)
            for _ in range(16):u_,v_=Pp(t+R.uniform(-.5,.5)*ww,.2+R.uniform(-.1,.12));oas.leafs('rt1',f(u_,v_,z+.1+R.uniform(-.05,.12)),.12,R);R.random()<.5 and f.ball(R.choice(['geo','geo','white']),(u_,v_,z+.19+R.uniform(-.04,.1)),.05,.8,6)
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中']
        if d['面']=='S' and not d.get('块'):
            r=.62;FAN(f,Pp,'tr',t,0,r+.2,2.55,.06);FAN(f,Pp,SHN.get(X['门颜色'],'wd2'),t,0,r,2.35,.09);n=s['位置']['门前台阶'];B(f,Pp,'ir',t+.35,.09,1.0,t+.42,.14,1.12)
            for j in range(n+1):B(f,Pp,'tr2',t-1,0,-.17*(j+1)-(.8 if j==n else 0),t+1,.35+.3*j,-.17*j)
        else:B(f,Pp,'tr',t-.55,0,0,t+.55,.05,d['高']+.14);B(f,Pp,'wd2',t-.45,.02,0,t+.45,.07,d['高'])
    for d in X['老虎窗']:
        dd=D+J;k=rise/(dd/2);y1=-(d['离前墙']-J);z0_=d['底'];yb=y1-1.5/k;t=d['中'];g=E['Fr'](*f(t,0,0)[:2],a,z0+.05);g.fc=E['face'];g.box('p0',-.55,yb,z0_-.3,.55,y1,z0_+1.15)
        for e in(-1,1):g.fc('ro1',[g(e*.72,y1+.18,z0_+1.05),g(e*.72,yb-.4,z0_+1.05),g(0,yb-.7,z0_+1.65),g(0,y1+.18,z0_+1.65)])
        g.fc('p0',[g(-.55,y1,z0_+1.15),g(.55,y1,z0_+1.15),g(0,y1,z0_+1.6)]);win(g,lambda a_,o:(a_,y1+o),0,z0_+.15,.7,.85,near)
    if X.get('山墙小窗') and (not g_):
        w=X['山墙小窗'];b=[-W/2,-J,W/2,D]
        for sd in'SN':win(f,ED[sd](b),0,w['底'],w['宽'],w['高'],near)
    if X.get('门灯') and near:lantern(E,f,ED['S'](BB[0]),X['门灯']['中'],2.9,NI,X['门灯']['亮'])
    if X.get('招牌') and det:
        q=X['招牌'];Pp=ED['S'](BB[0]);t=q['中'];o1=.6;P3=lambda o,z:(*Pp(t,o),z)
        f.cyl('ir',P3(0,3.1),P3(.98,3.1),.02,6);f.cyl('ir',P3(0,2.72),P3(.5,3.08),.014,5)
        for e in(.42,.78):f.cyl('ir',P3(e,3.1),P3(e,2.9),.008,4)
        a_=Pp(t-.03,o1);b_=Pp(t+.03,o1);f.cyl('wdk',(*a_,2.68),(*b_,2.68),.3,24);a_=Pp(t-.036,o1);b_=Pp(t+.036,o1);f.cyl(SHN.get(q['颜色'],'sh0'),(*a_,2.68),(*b_,2.68),.265,24)
        n=q['样子'];G='gold';pt=lambda y,z,e:(*Pp(t+e*.05,o1+y),2.68+z)
        for e in(-1,1):
            D_=lambda y,z,r,m=G:f.cyl(m,pt(y,z,e*.6),pt(y,z,e),r,18)
            L_=lambda y0,z0,y1,z1,r=.016,m=G:f.cyl(m,pt(y0,z0,e),pt(y1,z1,e),r,6)
            def PG(Q,m=G):
                V=[f(*pt(y,z,e)) for y,z in Q];f.fc(m,V if e>0 else V[::-1]);f.fc(m,V[::-1] if e>0 else V)
            if n=='铜壶':D_(0,-.03,.11);PG([(-.06,.07),(.06,.07),(.03,.12),(-.03,.12)]);L_(.09,-.02,.19,.08,.02);L_(-.1,.04,-.17,.0);L_(-.17,0,-.1,-.07)
            elif n in('汤碗和勺','研钵','茶杯'):PG([(-.13,.02),(.13,.02),(.08,-.12),(-.08,-.12)]);L_(.02,.02,.12,.17,.02) if n!='茶杯' else (L_(.13,0,.18,-.03),L_(.18,-.03,.11,-.08))
            elif n=='一角奶酪':PG([(-.16,-.08),(.16,-.08),(.16,.02),(-.16,-.02)]);PG([(-.16,0),(.16,.04),(.16,.1)])
            elif n=='剪刀':L_(-.08,.16,.06,-.06);L_(.08,.16,-.06,-.06);D_(-.08,-.11,.055);D_(.08,-.11,.055)
            elif n=='麦穗结面包':[D_(.0+.09*math.cos(k*math.pi/3),.09*math.sin(k*math.pi/3),.052) for k in range(6)]
            elif n=='翻开的书':PG([(-.18,.09),(-.01,.05),(-.01,-.12),(-.18,-.08)]);PG([(.01,.05),(.18,.09),(.18,-.08),(.01,-.12)])
            elif n=='没有数字的钟':D_(0,0,.17);f.cyl('ir',pt(0,0,e*1.15),pt(0,.12,e*1.15),.01,5);f.cyl('ir',pt(0,0,e*1.15),pt(.08,.03,e*1.15),.012,5)
            elif n=='一枝花':L_(0,-.18,0,.02);[D_(.075*math.cos(k*1.257),.07+.075*math.sin(k*1.257),.045) for k in range(5)];L_(0,-.1,.08,-.04)
            elif n=='礼帽':PG([(-.18,-.07),(.18,-.07),(.18,-.04),(-.18,-.04)]);PG([(-.1,-.04),(.1,-.04),(.11,.12),(-.11,.12)])
            elif n=='靴子':PG([(-.08,.15),(.04,.15),(.04,-.13),(-.08,-.13)]);PG([(.03,-.02),(.15,-.07),(.15,-.13),(.03,-.13)])
            elif n=='钥匙':D_(-.1,0,.065);L_(-.05,0,.17,0);L_(.15,0,.15,-.07);L_(.1,0,.1,-.06)
            elif n=='鱼':PG([(-.12,0),(-.02,.07),(.1,0),(-.02,-.07)]);PG([(.08,0),(.17,.07),(.17,-.07)])
            elif n=='酒桶':PG([(-.09,-.14),(.09,-.14),(.13,0),(-.13,0)]);PG([(-.13,0),(.13,0),(.09,.14),(-.09,.14)])
            elif n=='灯':PG([(-.07,-.12),(.07,-.12),(.1,.08),(-.1,.08)]);L_(-.1,.08,0,.16);L_(.1,.08,0,.16)
            elif n=='晾着的衬衣':PG([(-.08,-.14),(.08,-.14),(.08,.1),(-.08,.1)]);PG([(-.18,.02),(-.08,-.02),(-.08,.1)]);PG([(.18,.02),(.08,.1),(.08,-.02)])
            elif n=='枕头和月亮':PG([(-.15,-.13),(.15,-.13),(.13,-.02),(-.13,-.02)]);D_(.03,.09,.06)
            else:PG([(-.13,.0),(.13,.0),(.09,-.13),(-.09,-.13)]);L_(-.13,0,0,.15);L_(.13,0,0,.15)
    if X.get('藤') and near:ivy(E,f,ED['S']([-W/2,-J,W/2,D]),X['藤']['从'],X['藤']['到'],X['藤']['高'],R)
