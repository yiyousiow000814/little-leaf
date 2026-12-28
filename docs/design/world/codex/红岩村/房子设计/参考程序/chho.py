# 红岩村：照 hy/spec.json 画每一栋的外观。CFG=chho python3 town.py 红岩村 视角 大小 采样
exec(open('/tmp/t/c_红岩村.py').read().replace('(s/2+.02)','(s/2+th+.04)'))   # 两头的墙比拱宽一点，拱的边不露出来
_=__import__('sys').path.insert(0,'/mnt/project-files/story/好走的地形/程序/')
import roadh as _r;GRID=_r.Ground('/tmp/cx/ll/docs/design/world/codex/红岩村/地图/',(14850,6620,15450,7180),png='/tmp/h/hy/h_full.png')
import json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open('/tmp/h/hy/spec.json'));VWN=_s.argv[2]
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);P['sun'][k_]=tuple(v_['sun'])
CLR=CAMS.get(VWN);DONE=set()
MW={'#d6b186':'w0','#cda276':'w1','#e2c9a0':'w2','#c18a66':'w3','#d9b594':'w4','#b5694a':'b0','#e8cfa4':'b1','#c79255':'b2','#b07a68':'b3'};MR={'#b56a48':'ro','#a65d40':'ro1','#c27c56':'ro2'};MD={'#4f7376':'d0','#7a4f36':'d1','#8c3f2c':'d2'}
def HOUSE(E,q):
    global FA;FA=E['face'];i=str(q['id'])
    if CLR and CLR.get('keep') and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        if -12<p<n-2 and o<5+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
def frm(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);return x-ox,y-oy,a,s['位置']['一楼地板海拔'],E['Fr'](x-ox,y-oy,a,s['位置']['一楼地板海拔'])
def draw(E,s):
    x,y,a,z0,f=frm(E,s);X=s['外观'];near=E['nr'](x,y,70);det=E['nr'](x,y,160);NI=E['NIGHT'];i=s['编号'];R=random.Random(i);wm=MW[X['墙']['颜色']];rm=MR[X['屋顶']['颜色']];dm=MD[X['门颜色']];L=X['层']
    bx=lambda m,q,a_,b_,e=0:f.box(m,q[0]-e,-q[3]-e,a_,q[2]+e,-q[1]+e,b_)
    tops=L[0].get('墙顶组') or [2.75 if v['底']>2.5 else v['底'] for v in X['拱'] if v['层']==1]
    for b,t in zip(L[0]['范围组'],tops):
        bx('st',b,-5,X['墙脚']['高'],.14);bx(wm,b,0,t)
        for k,q in enumerate(X['泥带']):bx(MW[q['颜色']],b,q['底'],min(t-.04,q['底']+q['高']),.012+.006*k)
    for l in L[1:]:
        for b in l['范围组']:bx(wm,b,2.5,l['墙顶'])
    for v in X['拱']:
        r=v['范围'];al=v['顺着']=='u';c=(r[0]+r[2])/2 if not al else -(r[1]+r[3])/2;s_=v['跨']-.1;cv=v.get('楼上盖住')
        a0,a1=(-r[3],-r[1]) if not al else (r[0],r[2]);seg=[(a0,a1)]
        if cv:c0,c1=-cv[3],-cv[1];seg=[q for q in((a0,c0),(c1,a1)) if q[1]-q[0]>.4]
        for p,q in seg:vault(f,rm,c,s_,p+.02,q-.02,v['底'],v['高'],wm,along=al,front=wm)
        if not det:continue
        for e,k in enumerate(v['两头的罐子']):
            if al:Pf=(lambda t,o,u=r[0]:(u-o,t)) if e==0 else (lambda t,o,u=r[2]:(u+o,-t));t=c if e==0 else -c
            else:Pf=(lambda t,o,w=r[1]:(t,-w+o)) if e==0 else (lambda t,o,w=r[3]:(t,-w-o));t=c
            if cv and ((e==0 and abs(cv[1]-r[1])<.05) or (e==1 and abs(cv[3]-r[3])<.05)):continue
            n=k['个数']
            for j in range(n):
                u=t+(j-(n-1)/2)*.34;zz=k['底']+.1-abs(j-(n-1)/2)**2*.05
                for m,rr_,o in(('ter2',.13,.05),('dark' if not NI else 'win2',.09,.056)):FA(m,[f(*Pf(u+rr_*math.cos(g*math.pi/6),.14+o),zz+rr_*math.sin(g*math.pi/6)) for g in range(12)])
    if not det:return
    hosts=lambda F,at,th,lv:{'S':at-th/2,'N':at+th/2,'W':at-th/2,'E':at+th/2}[F]
    def PP(F,w):
        if F=='S':return lambda t,o:(t,-w+o)
        if F=='N':return lambda t,o:(t,-w-o)
        if F=='W':return lambda t,o:(w-o,-t)
        return lambda t,o:(w+o,-t)
    for w in X['窗']:
        z=L[w['层']-1]['底']+w['底'];Pf=PP(w['面'],hosts(w['面'],w['在'],w['墙厚'],w['层']));t=w['中'];m='win2'
        if w['式']=='圆窗':
            for mm,r,o in(('b1',w['宽']/2+.08,.03),(m,w['宽']/2,.05)):FA(mm,[f(*Pf(t+r*math.cos(g*math.pi/8),o),z+w['高']/2+r*math.sin(g*math.pi/8)) for g in range(16)])
            continue
        if w['式']=='店面开口':
            arch(f,Pf,m,t,z,w['宽'],w['高'],0,'b1')
            for j in(-1,1):fang.B(f,Pf,'po',t+j*w['宽']/6-.035,.02,z,t+j*w['宽']/6+.035,.08,z+w['高']-.3)
            fang.B(f,Pf,'st',t-w['宽']/2-.2,0,0,t+w['宽']/2+.2,.75,.5)
            if near:
                for j in range(int(w['宽']/.42)):vessel(f,t-w['宽']/2+.25+j*.42,-w['在']+.2+.38+R.uniform(-.1,.12),.5,R.uniform(.35,.75),R.choice(['ter','ter2','gl2',('ter','gl0'),('ter2','gl1'),'gl3','raw']),R.randrange(4))
            continue
        arch(f,Pf,m,t,z,w['宽'],w['高'],0,'b1');fang.B(f,Pf,dm,t-.02,.04,z,t+.02,.08,z+w['高']-.06);fang.B(f,Pf,dm,t-w['宽']/2,.04,z+w['高']*.42,t+w['宽']/2,.075,z+w['高']*.42+.04)
        if near and w['面']=='S' and (t*7)%1<.45:p=Pf(t,.16);fang.B(f,Pf,'st',t-w['宽']/2-.08,0,z-.07,t+w['宽']/2+.08,.26,z);vessel(f,p[0],p[1],z,.3,R.choice(['ter','gl2','gl0']),R.randrange(3))
    for d in X['门']:
        Pf=PP(d['面'],hosts(d['面'],d['在'],d['墙厚'],1));zb=d.get('底',0);h=d['高']-zb;op='白天' in d['种']
        arch(f,Pf,'dark' if op and not NI else 'win2' if op else dm,d['中'],zb,d['宽'],h,0,'b1')
        if op:
            for e in(-1,1):fang.B(f,Pf,dm,d['中']+e*(d['宽']/2+.42)-.36,.03,zb,d['中']+e*(d['宽']/2+.42)+.36,.09,zb+h-.45)
        else:fang.B(f,Pf,'gl2',d['中']+d['宽']*.32,.05,zb+1.0,d['中']+d['宽']*.32+.06,.12,zb+1.06)
        g=f(*Pf(d['中'],.6),0);drop=min(2.4,max(.1,z0-E['H'](g[0],g[1])));k=max(1,math.ceil((drop+zb)/.2))
        for j in range(k):fang.B(f,Pf,'st',d['中']-d['宽']/2-.25,0,zb-(j+1)*.2-.25,d['中']+d['宽']/2+.25,.42+.3*j,zb-j*.2)
    for q in X.get('烟囱',[]):
        u,v=q['中'];n=math.ceil((q['顶']-3.0)/.24)
        for k in range(n):f.cyl(R.choice(['sg0','sg1','sg2']),(u,-v,3.0+k*.24),(u,-v,3.0+k*.24+.225),.17,12,.155)
    for l in s['里面']:
        for m in l['房间']:
            for u,v in (m.get('透光管') or {}).get('位置',[]):
                V_=X['拱'][m['拱号']];c=(V_['范围'][0]+V_['范围'][2])/2 if V_['顺着']=='v' else (V_['范围'][1]+V_['范围'][3])/2;t=(u if V_['顺着']=='v' else v)-c;z=V_['底']+V_['高']*max(0,1-(2*t/V_['跨'])**2)**.425;f.cyl('gl0',(u,-v,z-.1),(u,-v,z+.42),.13,12);f.cyl('gl2',(u,-v,z+.42),(u,-v,z+.45),.15,12)
    if s.get('名字') in('陶窑','金线陶窑'):pass
    if near:
        for u,v,h,c in X.get('门边的坛子',[]):
            p=f(u,-v+.18,0);g=E['Fr'](p[0],p[1],0,E['H'](p[0],p[1]));vessel(g,0,0,0,h*1.05,{'陶':'ter','陶上绿釉':('ter','gl0'),'深褐釉':'gl3','沙色釉':'gl2'}[c],int(u*10)%4)
_things=things
def bridge(E):       # 岔口天桥，数字在 other.json
    x,y=15005.5-P['org'][0],6824.8-P['org'][1];a=-.638;z=max(E['H'](x+d*math.cos(a+math.pi/2),y+d*math.sin(a+math.pi/2)) for d in(-3,0,3));f=E['Fr'](x,y,a,z);R=random.Random(4)
    b=lambda m,q,z0,z1:f.box(m,q[0],q[1],z0,q[2],q[3],z1);T=6.2
    b('ro',[-12,-1.6,12,1.6],5.55,T)
    for e in(-1,1):
        for k in range(3):                 # 很平的拱
            c=-7+k*7;n=14;pts=[(c-3.5+7*j/n,5.2+.42*math.sin(math.pi*j/n)) for j in range(n+1)]
            for(p,q),(r,s_) in zip(pts,pts[1:]):FA('kb' if k%2 else 'ro1',[f(p,e*1.62,q),f(r,e*1.62,s_),f(r,e*1.62,5.8),f(p,e*1.62,5.8)]);FA('kb',[f(p,-1.62,q),f(r,-1.62,s_),f(r,1.62,s_),f(p,1.62,q)])
        n=int(24/.25)
        for j in range(n):
            u=-12+(j+.5)*.25
            if e<0 and 9.5<abs(u)<11.9 or e>0 and 10.1<abs(u)<11.3:continue
            f.cyl(R.choice(['ter','ter2','ter','ter2','ter',R.choice(['gl0','gl1','gl2'])]),(u,e*1.47,T),(u,e*1.47,T+1.07),.08,8)
        for q in([(-9.5,9.5),(-12,-11.9),(11.9,12)] if e<0 else [(-10.1,10.1)]):b('po2',[q[0],e*1.47-.13,q[1],e*1.47+.13],T+1.07,T+1.15)
    for s_ in(-1,1):
        u0,u1=sorted((s_*9.6,s_*12));b('ro',[u0,-1.6,u1,1.6],-3,5.6);b('st',[u0-.08,-1.68,u1+.08,1.68],-3,1.2)
        w=9.6;Pq=lambda t,o:(s_*(w-o),t);arch(f,Pq,'soot',0,.1,1.4,2.6,.08,'b1')
        u0,u1=sorted((s_*9.5,s_*11.9))
        for k in range(32):                # 楼梯
            v0=-12.1+k*.3+(1.2-.3 if k>15 else 0);v1=v0+.3+(.9 if k==15 else 0);h=(k+1)*T/32;b('ro1',[u0,v0,u1,min(v1,-1.6)],-3,h-.03);b('st',[u0,v0-.03,u1,min(v1,-1.6)],h-.04,h)
            for j in range(8):t=u0+.15+j*(u1-u0-.3)/8;FA(R.choice(['gl0','gl1','gl2','ter2','gl2']),[f(t+.02,v0-.012,h-.17),f(t+.25,v0-.012,h-.17),f(t+.25,v0-.012,h-.06),f(t+.02,v0-.012,h-.06)])
        for u in(u0+.05,u1-.05):
            V_=[(-12.1,.19),(-12.1+4.8,3.1),(-12.1+6.0,3.1),(-1.6,T)]
            for(p,q),(r,g) in zip(V_,V_[1:]):
                n=max(2,int((r-p)/.25))
                for j in range(n):t=(j+.5)/n;f.cyl('ter' if j%3 else 'ter2',(u,p+(r-p)*t,q+(g-q)*t-.05),(u,p+(r-p)*t,q+(g-q)*t+.98),.07,7)
                f.cyl('po2',(u,p,q+1.02),(u,r,g+1.02),.06,8)
        for k,(v,h) in enumerate(((-3.0,3.6),(-5.0,2.4))):
            for e in(-1,1):Pq=lambda t,o,e=e:((u1+o) if e>0 else (u0-o),t);arch(f,Pq,'soot',v,0,1.3,h,.03,'b1')
        u0,u1=sorted((s_*9.6,s_*11.8));b('w0',[u0,1.6,u1,4.0],-3,9.0);b('st',[u0-.08,1.6,u1+.08,4.08],-3,.9);vault(f,'ro',(u0+u1)/2,2.1,1.62,3.98,9.0,.8,'w0',front='w0')
        Pn=lambda t,o:((u0+u1)/2+t,4.0+o);arch(f,Pn,'d0',0,0,1.0,2.1,.03,'b1')
        for k in range(6):
            for e in(-1,1):
                U=u1 if e>0 else u0
                for m,r_,o in(('ter2',.16,.02),('win2',.11,.03)):FA(m,[f(U+e*o,2.8+r_*math.cos(g*math.pi/6),2.2+k*1.15+r_*math.sin(g*math.pi/6)) for g in range(12)])
def things(E):
    global FA;_things(E);FA=E['face'];bridge(E)
V['天桥']=((-124.5-14,-75.2-33,2.6),(-124.5,-75.2,4.6),24,(-124.5,-75.2),60);P['sun']['天桥']=(250,34)
