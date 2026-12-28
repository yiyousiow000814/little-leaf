# 云端城市：照 spec.json 一栋一栋画外面（样子是已经点过头的 c_云端城市.py）
exec(open('/tmp/t/c_云端城市.py').read())
import json as _j,sys as _s,os as _o
SP=_j.load(open(_o.environ.get('YSP','/tmp/r/yun/spec.json')));BRG=_j.load(open('/tmp/r/yun/吊桥.json'));_old=house;DONE=set()
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(_s.argv[2])
_M=MATS
def MATS(E):
    _M(E);m=E['mat'];m('wd','#b99a6b',var=.12);m('wdl','#d8bd92',var=.1);m('soilp','#6a5140',var=.2);m('cl0','#8fa9c0',var=.08);m('cl1','#a99bb8',var=.08);m('cl2','#e3cd94',var=.08);m('cl3','#dcae9f',var=.08);m('cl5','#54688c',var=.08);m('crm','#f3ead6',var=.03)
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s,q)
def sgn(E,g,n,c):          # 铁杆挂的木圆牌，图案是刷漆的铁片。g：v 朝外
    o=.62;g.cyl('dark',(0,0,0),(0,.95,0),.02,6);g.cyl('dark',(0,0,-.36),(0,.5,-.02),.013,5)
    for e in(.42,.82):g.cyl('dark',(0,e,0),(0,e,-.22),.008,4)
    Z=-.44;g.cyl('wdl',(-.03,o,Z),(.03,o,Z),.28,26);g.cyl(c,(-.034,o,Z),(.034,o,Z),.245,26);W='crm'
    for e in(-1,1):
        D=lambda y,z,r,m=W:g.cyl(m,(e*.02,o+y,Z+z),(e*.052,o+y,Z+z),r,18)
        L=lambda a,b,c_,d,r=.016,m=W:g.cyl(m,(e*.046,o+a,Z+b),(e*.046,o+c_,Z+d),r,6)
        def PG(Q,m=W,x=.05):K=[g(e*x,o+y,Z+z) for y,z in Q];E['face'](m,K);E['face'](m,K[::-1])
        A=lambda cy,cz,r,a0,a1,w=.016,k=12:[L(cy+r*math.cos(a0+(a1-a0)*i/k),cz+r*math.sin(a0+(a1-a0)*i/k),cy+r*math.cos(a0+(a1-a0)*(i+1)/k),cz+r*math.sin(a0+(a1-a0)*(i+1)/k),w) for i in range(k)]
        if n=='汤碗和勺':PG([(-.15,.0),(.15,.0),(.09,-.12),(-.09,-.12)]);L(.03,.02,.13,.16,.018);[A(-.09+k*.07,.09,.025,-1.57,1.57,.01,6) for k in(0,1)]
        elif n=='篮子':PG([(-.14,.01),(.14,.01),(.1,-.14),(-.1,-.14)]);A(0,.0,.12,0,math.pi,.015)
        elif n=='帽子':PG([(-.18,-.07),(.18,-.07),(.18,-.035),(-.18,-.035)]);PG([(-.1,-.035)]+[(.1*math.cos(math.pi-k*math.pi/8),-.035+.15*math.sin(math.pi-k*math.pi/8)) for k in range(1,8)]+[(.1,-.035)])
        elif n=='茶壶':D(0,-.02,.1);L(.08,-.05,.17,.05,.022);A(-.11,-.01,.055,1.2,5.1,.014);D(0,.1,.025)
        elif n=='毛线球':D(0,0,.13);[A(-.06+k*.06,-.14,.16,.75,2.35,.007,8) for k in range(3)];L(.1,-.09,.18,-.15,.012)
        elif n=='面包':PG([(-.15,-.08),(.15,-.08),(.15,.0)]+[(.15*math.cos(k*math.pi/8),.0+.09*math.sin(k*math.pi/8)) for k in range(1,8)]+[(-.15,.0)]);[L(-.07+k*.07,.0,-.04+k*.07,.06,.01,c) for k in range(3)]
        elif n=='风筝':PG([(0,.17),(.11,.04),(0,-.11),(-.11,.04)]);L(0,.17,0,-.11,.007,c);L(-.11,.04,.11,.04,.007,c);L(0,-.11,.05,-.15,.008);L(.05,-.15,.0,-.19,.008)
        elif n=='书':PG([(-.16,.08),(-.01,.05),(-.01,-.11),(-.16,-.08)]);PG([(.16,.08),(.01,.05),(.01,-.11),(.16,-.08)])
        elif n=='灯':D(0,.0,.1);L(-.05,-.12,.05,-.12,.02);L(0,.1,0,.17,.012);L(-.05,.11,.05,.11,.015)
        elif n=='风铃':L(-.12,.1,.12,.1,.018);[L(-.1+k*.05,.1,-.1+k*.05,-.02-.03*((k*2)%5),.012) for k in range(5)]
        elif n=='信':PG([(-.15,.1),(.15,.1),(.15,-.1),(-.15,-.1)]);L(-.15,.1,0,-.02,.008,c);L(.15,.1,0,-.02,.008,c)
        elif n=='一枝花':L(0,-.17,0,.02);[D(.07*math.cos(k*1.257),.07+.07*math.sin(k*1.257),.043) for k in range(5)];L(0,-.1,.08,-.04)
        elif n=='纸飞机':PG([(-.17,.03),(.17,.1),(-.03,-.04)]);PG([(-.03,-.04),(.17,.1),(.02,-.13)],W,.054)
        elif n=='羽毛':PG([(-.1,-.12),(-.12,.0),(.02,.15),(.13,.16),(.1,.03),(-.02,-.09)]);L(-.15,-.17,.1,.13,.008,c)
        else:D(0,0,.1)
def draw(E,s,q):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];ix,iy=s['位置']['往屋里'];A=math.atan2(ry,rx);W,Dp=s['宽'],s['深'];z0=q['z']+.5;X=s['外观'];cx,cy=x+ix*Dp/2-ox,y+iy*Dp/2-oy
    f=E['Fr'](cx,cy,A,z0);near=E['nr'](cx,cy,48);det=E['nr'](cx,cy,140);NI=E['NIGHT'];R=random.Random(s['编号']);H=E['H'];wl=X['墙']['料'];rf=X['屋顶']['料'];tw=bool(X.get('塔檐风铃'));rnd=s['形']=='圆';rc=min(W,Dp)/2 if rnd else s['圆角'];hc=X['屋顶']['檐口'];dome=X['屋顶']['形']=='圆顶';n=len(s['里面']);ins=X['二楼缩进'];down=min(H(*f(a*W/2,b*Dp/2,0)[:2]) for a in(-1,0,1) for b in(-1,0,1))-z0-1.5
    G=lambda p,th,z,t=0:(lambda c,sn:E['Fr'](*f(p[0]+c*t,Dp/2-p[1]-sn*t,0)[:2],A+math.atan2(-sn,c)-math.pi/2,z0+z))(math.cos(math.radians(th)),math.sin(math.radians(th)))
    wt=.4;loft(E,f,'st',[(.1,down),(.1,0),(.0,.02)],W,Dp,rc)
    if tw:
        loft(E,f,'st',[(.12,down),(.12,1.0)],W,Dp,rc);loft(E,f,wl,[(0,1.0),(-.35,hc)],W,Dp,rc);hat(E,f,rf,W-.7,Dp-.7,rc-.35,hc,R,det,False)
        if det:
            m=X['塔檐风铃']
            for i in range(m):a=i*math.tau/m;r=W/2+.12;chime(E,sub(E,f,A,r*math.cos(a),r*math.sin(a),a,hc-.02),1.5 if m>9 else 1.2,5)
    else:
        h1=s['里面'][0]['层高'] if n>1 else hc;loft(E,f,wl,[(0,0),(-.03,h1)],W,Dp,rc);W2,D2,rc2=W,Dp,rc
        if n>1:
            loft(E,f,'ed',[(.02,h1-.02),(.22,h1),(.22,h1+.12),(.0,h1+.12)],W,Dp,rc);loft(E,f,wl,[(-.02,h1+.1),(-.02,h1+.55),(-.16,h1+.55),(-.16,h1+.1)],W,Dp,rc,False);loft(E,f,'ed',[(.02,h1+.55),(.02,h1+.6),(-.2,h1+.6),(-.2,h1+.55)],W,Dp,rc,False)
            W2,D2,rc2=W-2*ins,Dp-2*ins,max(.35,rc-ins);loft(E,f,wl,[(0,h1),(-.03,hc)],W2,D2,rc2)
            if near:       # 露台的菜盆和绳
                Q=ring(W-.7,Dp-.7,max(.3,rc-.35),7);N=len(Q);post=ring(W-.18,Dp-.18,max(.3,rc-.09),7);U=0;pp=None
                for i in range(N):
                    a,b=Q[i],Q[(i+1)%N];l=math.dist(a,b);m_=max(1,int(l/.45));bed=(i//5+s['编号'])%3
                    if l<.02:continue
                    for j in range(m_):
                        if bed==0 or R.random()<.25:continue
                        t=j/m_;K=f(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,h1+.45);[oas.leafs(R.choice(['rt1','rt2','rt3']),(K[0]+R.uniform(-.17,.17),K[1]+R.uniform(-.17,.17),K[2]+R.uniform(-.05,.25)),R.uniform(.12,.22),R) for _ in range(4)]
                        if R.random()<.3:E['ball'](R.choice(['geo','lem','hyd','white']),(K[0],K[1],K[2]+.2),.05,.8,6)
                    a,b=post[i],post[(i+1)%N];l=math.dist(a,b);m_=max(1,round(l/1.3)) if l>.7 else 1
                    for j in range(m_):
                        if l<=.7 and i%3:continue
                        t=j/m_;K=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t);f.cyl('po',(*K,h1+.55),(*K,h1+1.0),.025,6);k2=f(*K,h1+.98)
                        if pp and math.dist(pp,k2)<4:E['rope']('rib',pp,k2,.06,.016,6)
                        pp=k2
        hat(E,f,rf,W2,D2,rc2,hc,R,det,dome)
    for b in s['旁屋']:
        g=E['Fr'](*f(b['中'][0],Dp/2-b['中'][1],0)[:2],A-math.radians(b['转']),z0);r=min(b['宽'],b['深'])/2 if b['形']=='圆' else b['圆角'];loft(E,g,'st',[(.1,down),(.1,0),(0,.02)],b['宽'],b['深'],r);loft(E,g,wl,[(0,0),(-.03,b['檐口'])],b['宽'],b['深'],r);hat(E,g,rf,b['宽']-.1,b['深']-.1,max(.03,r-.05),b['檐口'],R,near,dome)
    if not det:return
    LL=[(F,0) for F in s['里面']]+[(b['里面'],1) for b in s['旁屋'] if b.get('里面')]
    for F,wg in LL:
        z=F.get('底',0) if not wg else 0;t=(.34 if wg else .32 if F.get('层',1)>1 and not tw else .52 if tw else wt)
        for w in F['窗']:
            g=G(w['中'],w['朝'],z+w['底'],t)
            if tw:th=math.radians(w['朝']);r=W/2-.35*(z+w['底'])/hc-.02;g=G((r*math.cos(th),Dp/2+r*math.sin(th)),w['朝'],z+w['底'])
            win(E,g,near,w.get('店') or R.random()<.5,w['宽'],w['高'])
            if near and not w.get('店') and not tw and w['宽']>.6 and (w['中'][0]*7+z)%1<.4:
                g.box('wd',-w['宽']/2-.08,.1,-.2,w['宽']/2+.08,.34,.0);[oas.leafs('rt1',g(R.uniform(-.5,.5)*w['宽'],.22+R.uniform(-.08,.1),R.uniform(.02,.16)),.1,R) for _ in range(14)];[E['ball'](R.choice(['geo','lem','white']),g(R.uniform(-.45,.45)*w['宽'],.25,R.uniform(.08,.2)),.04,.8,6) for _ in range(5)]
        for d in F['门']:
            if d['种'] in('大门',):continue
            if d['种']=='圆头门':continue
            th=math.radians(d['朝']);g=G(d['中'],d['朝'],z,t)
            if tw:r=W/2-.35*z/hc;g=G((r*math.cos(th),Dp/2+r*math.sin(th)),d['朝'],z)
            arch(E,g,'ed',d['宽']+.26,d['高']+.13,.08,-.02);arch(E,g,'cop' if d['种']!='小门' else 'wd',d['宽'],d['高'],.13)
            if near:g.ball('bras',(d['宽']/2-.14,.17,1.0),.035,1,8)
            if d['种']=='吊桥门':g.box('wd',-1.0,.0,-.16,1.0,1.7,-.03);[g.cyl('po',(e*.95,1.6,-.1),(e*.95,1.6,1.1),.06,7) for e in(-1,1)];[g.cyl('po',(e*.95,.1,-.7),(e*.95,1.5,-.1),.05,6) for e in(-1,1)]
    # 大门这一边
    d0=next(d for d in s['里面'][0]['门'] if d['种']=='大门');g=G(d0['中'],-90,0,wt if not tw else .74);c=X['门']['料'];arch(E,g,'ed',1.6,2.65,.08,-.05);arch(E,g,c,1.18,2.4,.13)
    if near:
        for u in(-.3,0,.3):g.box('dark',u-.008,.13,.1,u+.008,.145,1.7)
        g.ball('bras',(.42,.18,1.05),.045,1,8)
    g.box('ed',-1.0,-.1,down,1.0,.85,-.02);K=max(0,min(9,round((.03-(H(*g(0,2.2,0)[:2])-z0))/.17)-1))
    for i in range(K):g.box('stp',-1.0-.0*i,.85+i*.3,down-1,1.0,.85+(i+1)*.3,-.02-(i+1)*.17)
    if K>3:
        for e in(-1,1):g.cyl('po',(e*1.0,.8,-.02),(e*1.0,.8,.95),.03,6);g.cyl('po',(e*1.0,.85+K*.3,-K*.17-.1),(e*1.0,.85+K*.3,-K*.17+.9),.03,6);E['rope']('rib',g(e*1.0,.8,.92),g(e*1.0,.85+K*.3,-K*.17+.87),.08,.018,8)
    if not near:return
    e=1 if X['风铃']['偏']>0 else -1
    g.cyl('po',(e*1.05,.0,2.5),(e*1.05,.62,2.62),.028,6);chime(E,E['Fr'](*g(e*1.05,.56,0)[:2],R.uniform(0,3),g(0,0,2.6)[2]),1.15)
    lit=X['门灯']['亮'];g.box('dark',-e*1.05-.09,.05,2.0,-e*1.05+.09,.25,2.3);g.box('lit' if NI and lit else 'gl',-e*1.05-.065,.07,2.03,-e*1.05+.065,.27,2.27)
    if NI and lit:E['lamp'](g(-e*1.05,.6,2.1),70,'#ffc27a',.1)
    if s.get('招牌'):
        k=X['招牌'];u=k['偏']+d0['中'][0]
        if rnd:u=max(-W*.42,min(W*.42,u));v=Dp/2-math.sqrt(max(.01,(W/2)**2-u*u))
        else:
            v=0
            if abs(u)>W/2-rc:q_=abs(u)-(W/2-rc);v=rc-math.sqrt(max(0,rc*rc-q_*q_))
        sgn(E,E['Fr'](*f(u,Dp/2-v,0)[:2],A,z0+k['高']),k['样子'],R.choice([m for m in('dr0','dr2','dr3','dr4','dr6') if m!=c]))
    j=X.get('石缸')
    if j:
        th=math.radians(j['朝']);a=f(j['中'][0],Dp/2-j['中'][1],0);gz=H(a[0],a[1])-z0;t_=(s['里面'][0]['层高'] if n>1 else hc)-.1;E['Fr'];h=E['Fr'](a[0],a[1],A+math.atan2(-math.sin(th),math.cos(th))-math.pi/2,z0+gz);T=t_-gz;h.cyl('cop',(0,-.6,T),(0,-.6,1.5),.045,7);h.cyl('cop',(0,-.6,1.5),(0,-.1,1.3),.045,7);h.cyl('ed',(0,0,-1.5),(0,0,1.15),.5,18,.56);h.cyl('wd',(0,0,1.15),(0,0,1.2),.58,18)
    if R.random()<.6:
        K=G((d0['中'][0]+(1.5 if e<0 else -1.5),d0['中'][1]),-90,0,.9);a=K(0,0,0);gz=H(a[0],a[1])
        if abs(gz-z0)<.7:E['pot'](a[0],a[1],gz,1.0,R.choice(['geo','hyd','lem','white']))
_th=things
def things(E):
    _th(E);ox,oy=P['org']
    for b in BRG:
        A_,B_=SP.get(str(b['从'])),SP.get(str(b['到']))
        a,c=b['线'];za,zb=b['两头海拔'];
        ca=[(s['位置']['门面正中'][0]+s['位置']['往屋里'][0]*s['深']/2,s['位置']['门面正中'][1]+s['位置']['往屋里'][1]*s['深']/2,s['宽']/2+1.0) for s in(A_,B_)];L=math.dist(ca[0][:2],ca[1][:2]);dx,dy=(ca[1][0]-ca[0][0])/L,(ca[1][1]-ca[0][1])/L;p=(ca[0][0]+dx*ca[0][2]-ox,ca[0][1]+dy*ca[0][2]-oy);L-=ca[0][2]+ca[1][2]
        if not E['ok'](p[0],p[1],330):continue
        N=int(L/.42);Z=lambda t:za+(zb-za)*t-6*t*(1-t);an=math.atan2(dy,dx)
        for i in range(N+1):
            t=i/N;f=E['Fr'](p[0]+dx*L*t,p[1]+dy*L*t,an,Z(t));f.box('wd',-.16,-.7,-.05,.16,.7,.0)
            if i%4==0 and i<N:
                g=E['Fr'](p[0]+dx*L*min(1,t+4/N),p[1]+dy*L*min(1,t+4/N),an,Z(min(1,t+4/N)))
                for e in(-1,1):E['cyl']('rib',f(0,e*.7,1.1),g(0,e*.7,1.1),.022,5);E['cyl']('rib',f(0,e*.7,-.04),f(0,e*.7,1.1),.012,4);E['cyl']('rib',f(0,e*.7,-.04),g(0,e*.7,-.04),.022,5)
def arch(E,g,m,w,h,v,z=0,n=8):                # 圆头的一片，前后两面隔开一点，远处才不会变黑
    P=[(-w/2,z),(w/2,z)]+[(w/2*math.cos(math.pi*i/n),z+h-w/2+w/2*math.sin(math.pi*i/n)) for i in range(n+1)]
    P=[p for i,p in enumerate(P) if i==0 or math.dist(p,P[i-1])>1e-5]
    if math.dist(P[0],P[-1])<1e-5:P.pop()
    E['face'](m,[g(u,v,k) for u,k in P]);E['face'](m,[g(u,v-.03,k) for u,k in P][::-1])
