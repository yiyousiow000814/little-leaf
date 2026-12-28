# 雪山村庄：照 spec.json 一栋一栋画外面（样子是已经点过头的 c_雪山村庄.py）
exec(open('/tmp/t/c_雪山村庄.py').read().replace('def two(mt,P):F(mt,P);F(mt,P[::-1])','def two(mt,P):F(mt,P)').replace('def two(m,Q):F(m,Q);F(m,Q[::-1])','def two(m,Q):F(m,Q)'))
import json as _j,sys as _s,os as _o
SP=_j.load(open(_o.environ.get('YSP','/tmp/r/xue/spec.json')));_old=house;DONE=set()
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(_s.argv[2]) if len(_s.argv)>2 else None
CLR=CLR if CLR and CLR["keep"] else None
_M=MATS
def MATS(E):
    _M(E);m=E['mat'];m('wd','#b99a6b',var=.12);m('wdl','#d8bd92',var=.1);m('crm','#f3ead6',var=.03);m('shp','#efe6d4',var=.06)
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    s=SP.get(i)
    if s is None or q['role']=='canopy' or q['kind']=='pdeck':return _old(E,q)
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
        elif n=='雪橇':L(-.17,-.1,.12,-.1);A(.12,-.03,.07,-1.57,.9,.016,8);L(-.15,-.01,.12,-.01,.022);[L(k,-.1,k,-.01,.012) for k in(-.1,.05)]
        elif n=='缆车':L(-.2,.13,.2,.17,.01);L(0,.15,0,.06,.012);PG([(-.12,.06),(.12,.06),(.1,-.14),(-.1,-.14)]);PG([(-.08,.03),(.08,.03),(.08,-.04),(-.08,-.04)],c,.054)
        elif n=='床':PG([(-.17,-.08),(.17,-.08),(.17,-.0),(-.17,.0)]);L(-.17,-.13,-.17,.1);L(.17,-.13,.17,.03);PG([(-.15,.01),(-.05,.01),(-.05,.06),(-.15,.06)])
        elif n in('杯子','汤碗和勺'):PG([(-.1,.06),(.08,.06),(.06,-.13),(-.08,-.13)]);A(.09,-.03,.045,-1.4,1.4,.014,8);[A(-.05+k*.07,.11,.025,-1.57,1.57,.01,6) for k in(0,1)]
        elif n in('火车','巴士'):PG([(-.15,.09),(.15,.09),(.15,-.08),(-.15,-.08)]);[PG([(k,.05),(k+.07,.05),(k+.07,-.01),(k,-.01)],c,.054) for k in(-.12,-.03,.06)];[D(k,-.1,.035) for k in(-.08,.08)]
        elif n=='冰鞋':PG([(-.09,.13),(.0,.13),(.01,.0),(.12,-.03),(.12,-.08),(-.09,-.08)]);L(-.13,-.13,.15,-.13,.012);[L(k,-.13,k,-.08,.01) for k in(-.05,.08)]
        elif n=='十字':L(0,-.15,0,.15,.03);L(-.15,0,.15,0,.03)
        elif n=='滑雪板':L(-.12,-.15,.1,.15,.018);L(.12,-.15,-.1,.15,.018)
        elif n=='冰块':PG([(-.1,.1),(.1,.1),(.1,-.1),(-.1,-.1)]);L(-.06,.02,.02,.07,.008,c)
        elif n=='炉子':PG([(-.11,.13),(.11,.13),(.11,-.14),(-.11,-.14)]);PG([(-.05,-.02),(.05,-.02),(.05,-.1),(-.05,-.1)],c,.054)
        elif n=='手套':PG([(-.07,-.13),(.07,-.13),(.08,.03),(.04,.14),(-.04,.14),(-.08,.03)]);L(.07,-.03,.14,.05,.03)
        else:D(0,0,.1)
def draw(E,s,q):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];ix,iy=s['位置']['往屋里'];A=math.atan2(ry,rx);W,Dp=s['宽'],s['深'];X=s['外观'];cx,cy=x+ix*Dp/2-ox,y+iy*Dp/2-oy;Hh=E['H'];z0=q['z']+.65
    f=E['Fr'](cx,cy,A,z0);near=E['nr'](cx,cy,52);det=E['nr'](cx,cy,140);NI=E['NIGHT'];R=random.Random(s['编号']);R.p=R.uniform(0,6);random.seed(s['编号']);wl=X['墙']['料'];n=s['层数'];BLK=X['屋顶']['块'];shed=s['样']=='小棚';FC=E['face'];FH=2.7
    G=lambda p,th,z,t=0:(lambda c,sn:E['Fr'](*f(p[0]+c*t,Dp/2-p[1]-sn*t,0)[:2],A+math.atan2(-sn,c)-math.pi/2,z0+z))(math.cos(math.radians(th)),math.sin(math.radians(th)))
    zf=z0-.65-5
    for k,b in enumerate(BLK):
        a0,b0,a1,b1=b['边'];w,d=a1-a0,b1-b0;hw,hd=w/2,d/2;ru=b['脊']=='左右';g=E['Fr'](*f((a0+a1)/2,Dp/2-(b0+b1)/2,0)[:2],A,z0);h=b['檐口'];ph=b['升高'];o=.0 if k==0 else -.01
        g.box('st',-hw-.08,-hd-.08,-5,hw+.08,hd+.08,.5 if not shed else .1);g.box(wl,-hw+o*-1,-hd,.5 if not shed else .1,hw,hd,h)
        if det:
            for a in(-1,1):
                for c in(-1,1):g.box('po2',a*hw-.1 if a>0 else -hw-.04,c*hd-.1 if c>0 else -hd-.04,.5,a*hw+.04 if a>0 else -hw+.1,c*hd+.04 if c>0 else -hd+.1,h)
            for j in range(1,n):
                if j*FH<h-.4:g.box('po2',-hw-.04,-hd-.04,j*FH-.2,hw+.04,hd+.04,j*FH-.04)
        AA=(d if ru else w)/2
        for e in(-1,1):
            P3=[(e*hw,-hd,h),(e*hw,hd,h),(e*hw,0,h+ph)] if ru else [(-hw,e*hd,h),(hw,e*hd,h),(0,e*hd,h+ph)];Q=[g(*p) for p in P3];uv=[(0,0),(2*AA,0),(AA,ph)];FC(wl,Q,uv)
            if det and ph>1:
                T_=lambda u,z,o=.05:g(e*(hw+o),u,z) if ru else g(u,e*(hd+o),z)
                for c in(-1,1):E['cyl']('pl',T_(c*(AA+.5),h-.5*ph/AA-.1),T_(0,h+ph-.1),.075,6)
                if not(s['里面'][-1].get('阁楼')):E['cyl']('pl',T_(0,h+ph*.45,.0),T_(0,h+ph*.45,.07),.36,20);E['cyl']('dark',T_(0,h+ph*.45,.0),T_(0,h+ph*.45,.085),.28,20);[E['cyl']('pl',T_(-.26,h+ph*.45+z_,.09),T_(.26,h+ph*.45+z_,.09),.03,5) for z_ in(-.14,0,.14)]
        snowroof(E,g,w,d,h,ph,ru,.75 if not shed else .3,R,near)
    for b in s['旁屋']:
        U=[p[0] for p in b['外边']];Vv=[p[1] for p in b['外边']];a0,a1,b0,b1=min(U),max(U),min(Vv),max(Vv);g=E['Fr'](*f((a0+a1)/2,Dp/2-(b0+b1)/2,0)[:2],A,z0);g.box(wl,-(a1-a0)/2,-(b1-b0)/2,-5,(a1-a0)/2,(b1-b0)/2,1.9);snowroof(E,g,a1-a0,b1-b0,1.9,min(a1-a0,b1-b0)*.3,a1-a0>b1-b0,.3,R,False)
    k=X.get('烟囱')
    if k:
        a,b=k['中'];b=Dp/2-b;h0,h1=k['从']-.6,k['到'];f.box('st',a-.42,b-.42,h0,a+.42,b+.42,h1);f.box('sl',a-.55,b-.55,h1+.15,a+.55,b+.55,h1+.25);[f.box('st',a+u-.06,b+v-.06,h1,a+u+.06,b+v+.06,h1+.15) for u in(-.34,.34) for v in(-.34,.34)];f.box('sn',a-.5,b-.5,h1+.25,a+.5,b+.5,h1+.4)
    if not det or shed:return
    for F in s['里面']:
        for w in F['窗']:
            g=G(w['中'],w['朝'],F['底']+w['底'],.3);a,h=w['宽']/2,w['高'];lit=w.get('店') or R.random()<.6
            g.box('pl',-a-.12,0,-.12,a+.12,.08,h+.12);g.box('gl' if lit else 'gld',-a,0,0,a,.1,h);g.box('sn',-a-.14,0,-.14,a+.14,.2,-.03)
            if near:
                m=max(1,round(w['宽']/.48));[g.box('pl',-a+2*a*i/m-.025,0,0,-a+2*a*i/m+.025,.13,h) for i in range(1,m)]
                if h>.8:g.box('pl',-a,0,h*.5-.025,a,.13,h*.5+.025)
                if h>.8 and not w.get('店') and s['编号']%3!=1:       # 木窗板
                    for e in(-1,1):g.box(X['门']['料'],e*(a+.14) if e>0 else -a-.14-.42,.0,-.05,(a+.14+.42) if e>0 else -a-.14,.07,h+.05);g.box('crm',(e*(a+.35))-.1,.07,h*.35,(e*(a+.35))+.1,.085,h*.65)
    d0=next((d for d in s['里面'][0]['门'] if d['种']=='大门'),None)
    if not d0:return
    dt=d0['中'][0];g=E['Fr'](*f(0,Dp/2,0)[:2],A,z0);s_=-1 if X['门灯']['偏']>0 else 1;dr=X['门']['料'];w=d0['宽']/2;h=d0['高']
    g.box('po2',dt-w-.2,0,0,dt+w+.2,.14,h+.2);g.box(dr,dt-w,0,0,dt+w,.19,h);g.box('gl',dt-.25,.1,1.35,dt+.25,.21,1.85);near and g.ball('bras',(dt+w-.13,.23,1.05),.04,1,8)
    if near:[g.box('po2',dt-w+.1,.19,z,dt+w-.1,.205,z+.06) for z in(.18,1.1)]
    k=X.get('炉墙')
    if k:
        ct,tw=k['中'],k['宽'];t='t%d'%['绿','蓝','蜜黄','苔绿','米白','陶土'].index(k['瓷砖'].split(' ')[0]);g.box(t,ct-tw/2,0,-.4,ct+tw/2,.3,1.75);g.box('st',ct-tw/2-.08,0,1.75,ct+tw/2+.08,.38,1.87);g.box('st',ct-tw/2,.3,-.4,ct+tw/2,.78,.42);g.box('fl',ct-tw/2-.05,.3,.42,ct+tw/2+.05,.84,.49);g.box('bras',ct-.16,.28,1.05,ct+.16,.33,1.37)
        if near and s['编号']%2:g.box('shp',ct-tw*.35,.38,.49,ct+tw*.02,.82,.56)
    EV=X.get('雪檐') or [];dep=max([v['深'] for v in EV] or [0]);cov=any(v['从']<dt<v['到'] for v in EV)
    for v in EV:
        a,b,dp=v['从'],v['到'],v['深'];ze=2.42;zi=ze+.5;g.box('st',a,0,-4,b,dp+.12,-.06);g.box('fl',a,0,-.06,b,dp+.12,0);m=max(1,round((b-a)/2.6))
        for i in range(m+1):u=a+.12+(b-a-.24)*i/m;g.box('po',u-.09,dp-.16,0,u+.09,dp+.02,ze);g.box('po',u-.06,0,ze+.05,u+.06,dp+.2,ze+.17)
        g.box('po2',a-.1,dp-.18,ze-.02,b+.1,dp+.04,ze+.16);eave(E,g,a-.12,b+.12,0,dp,ze,zi,R,near)
    v1=dep if cov else .85
    if not cov:g.box('st',dt-1.0,0,-4,dt+1.0,v1,-.06);g.box('fl',dt-1.0,0,-.06,dt+1.0,v1+.05,0)
    K=max(0,min(9,round(-(Hh(*g(dt,v1+1.2,0)[:2])-z0)/.17)-1))
    for i in range(K):g.box('fl',dt-.8,v1+.12+i*.3,-(i+1)*.17-1.5,dt+.8,v1+.12+(i+1)*.3,-(i+1)*.17)
    if K>3:
        for e in(-1,1):g.cyl('po',(dt+e*.8,v1+.1,0),(dt+e*.8,v1+.1,.95),.035,6);g.cyl('po',(dt+e*.8,v1+.1+K*.3,-K*.17-.2),(dt+e*.8,v1+.1+K*.3,-K*.17+.92),.035,6);g.cyl('po',(dt+e*.8,v1+.1,.93),(dt+e*.8,v1+.1+K*.3,-K*.17+.9),.03,6)
    u=dt+X['门灯']['偏'];lamp1(E,g(u,dep*.55 if cov else .35,2.47 if cov else 2.6),NI,X['门灯']['亮'])
    if s.get('招牌'):k=X['招牌'];uu=k['偏'];vv=dep+.1 if cov else 0;sgn(E,E['Fr'](*g(uu,vv,0)[:2],A,z0+max(k['高'],2.75)),k['样子'],R.choice([m for m in('dr0','dr1','dr2','t5') if m!=dr]))
    if s['编号']==11:stack(g,-W/2+.6,dt-1.6,.1,0,.85,R);stack(g,X['炉墙']['中']+1.6,W/2-.6,.1,0,.85,R)
    if not near:return
    free=[c for v in EV for c in[(v['从']+.3,v['到']-.3)]];side=-s_
    for t in X.get('檐下放的') or []:
        if t.startswith('一摞'):
            a=max(v['从'] for v in EV)+.25 if side<0 else min(v['到'] for v in EV)-.25;b=a-side*min(1.8,W*.18)
            a,b=sorted((a,b));(b<dt-.7 or a>dt+.7) and stack(g,a,b,dep-.62,0,.8,R)
        elif '滑雪板' in t and k is not None and X.get('炉墙'):
            u=X['炉墙']['中']+s_*(X['炉墙']['宽']/2+.3)
            if abs(u)<W/2-.2:[g.box(c,u-.05+i*.13,.05,0,u+.03+i*.13,.1,1.75) for i,c in enumerate(('t2','t2','t5','t5')) if abs(u+i*.13)<W/2]
        elif '苹果' in t:E['crate'](g,dt+side*1.6,.45,0,.8,'red')
        elif '雪铲' in t:u=dt+side*1.15;[(g.cyl('cut',(u+i*.22,.1,.35),(u+i*.22,.06,1.45),.018,6),g.box('wd',u+i*.22-.14,.08,.02,u+i*.22+.14,.13,.42)) for i in(0,1)];g.cyl('ir',(u+.5*side,.35,0),(u+.5*side,.35,.3),.13,12,.15)
        elif '雪橇' in t:u=dt+side*2.0;[g.box('dr1',u-.5,.35+e*.3,.0,u+.5,.35+e*.3+.05,.05) for e in(0,1)];g.box('t5',u-.45,.33,.2,u+.45,.72,.24);[g.box('cut',u+c,.35+e*.3,.05,u+c+.05,.35+e*.3+.05,.2) for c in(-.35,.3) for e in(0,1)]
        elif '靴子' in t:u=dt+side*.95;[(g.cyl('po2',(u+i*.15,.3,0),(u+i*.15,.3,.28),.06,10,.065),g.box('po2',u+i*.15-.05,.3,0,u+i*.15+.05,.5,.09)) for i in(0,1)]
_pre=PRE
def PRE(E):
    _pre(E)
    for q in E['HS']:
        s=SP.get(str(q['id']))
        if s and q['main']:v=s['外观'].get('雪檐') or [];q['dep']=max([a['深'] for a in v if a['到']-a['从']>s['宽']*.8] or [0])
P['pave'].append(('炉火街','snow',(0,1),None))
_th=things
def things(E):
    _th(E);k=E['VW'].replace('夜','')
    if k in CAMS and isinstance(CAMS[k]['v'][0],str):E['folk'](CAMS[k]['v'][0],[(8,.6,'pc1'),(9.2,-.5,'pc5'),(16,-1.5,'pc2'),(24,1.4,'pc3'),(33,-.8,'pc1')])
