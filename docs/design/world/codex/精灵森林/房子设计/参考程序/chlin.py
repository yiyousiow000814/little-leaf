# 精灵森林的树屋外观：每个尺寸都从 spec.json 来（/tmp/r/lin/spec.json），画法照同意过的 jing.py
import json,os,math,random,numpy as np
CAMS=json.load(open(os.environ.get('CAMS','/tmp/t/cams_lin.json')));SP=json.load(open('/tmp/r/lin/spec.json'))
_s=open('/tmp/t/c_精灵森林.py').read()
_s=_s.replace("CLEAR=[(V[V_][0][0]","V.update({k+n:v['v'] for k,v in CAMS.items() for n in('','夜')});KIND.update({k:dict(sun=v.get('sun',(190,46)),fogd=v.get('fog',480)) for k,v in CAMS.items()});A.update(KIND.get(V_,{}) if V_ in CAMS else {})\nCLEAR=[(V[V_][0][0]",1).replace("jing.giant(E,-10,-30);","").replace("V_[:2]!='远望' and jing.oversteps(E)","None").replace("+[__import__('shapely').affinity.translate","+[__import__('shapely').affinity.translate").replace("jing.ropes(E)","ropes2(E)")
exec(_s)
import jing;from jing import tube,curve,petal,fruit,pod,leafroof,leafs,glow
jing.giant=lambda *a:None
WAY.update({k:v.get('way',.30) for k,v in CAMS.items()});WAY.update({k+'夜':v.get('way',.30) for k,v in CAMS.items()})
def GROUND2(R,ox,oy):
    import sys as y;y.path[:0]=['/mnt/project-files/story/好走的地形/程序'];import roadh
    D='/tmp/n/精灵森林/';b=R['box'];Q=(int(b[0])-60,int(b[1])-60,int(b[2])+60,int(b[3])+60);f='/tmp/t/_linG.npy'
    if os.path.exists(f):Z=np.load(f)
    else:Z=roadh.Ground(D,Q,D+'整图高度.png').Z;np.save(f,Z)
    from scipy.ndimage import map_coordinates as m
    _G2['Z']=(Z,Q,ox,oy);return lambda x,y:m(Z,[np.asarray(y)+oy-Q[1],np.asarray(x)+ox-Q[0]],order=1,mode='nearest')
_G2={}
def ropes2(E):                 # 藤桥接到平台的高度
    R=[];ox,oy=E['OX'],E['OY']
    L=[(k,s,(s['位置']['门面正中'][0]+s['位置']['往屋里'][0]*s['深']/2-ox,s['位置']['门面正中'][1]+s['位置']['往屋里'][1]*s['深']/2-oy)) for k,s in SP.items()]
    H=E['H']
    def top(p):
        k,s,c=min(L,key=lambda t:math.dist(t[2],p));return (s['位置']['一楼地板海拔']+s['外观']['平台']['高'] if math.dist(c,p)<16 else H(*p)+6.4)
    for g,p in E['R']['线状物']:
        if p['kind']!='rope':continue
        a,b=[(q[0]-ox,q[1]-oy) for q in(g.coords[0],g.coords[-1])];D=E['dc']((a[0]+b[0])/2,(a[1]+b[1])/2)
        if D>240:continue
        l=math.dist(a,b);z0,z1=top(a),top(b);sg=l*.035;n=max(6,int(l/(.4 if D<70 else 1.6)));dx,dy=(b[0]-a[0])/l,(b[1]-a[1])/l;nx,ny=-dy*.8,dx*.8;P=lambda t,s,h:(a[0]+dx*l*t+nx*s,a[1]+dy*l*t+ny*s,z0+(z1-z0)*t-4*sg*t*(1-t)+h)
        for i in range(n):t,u=i/n,(i+.86)/n;E['face']('wv%d'%(i%2),[P(t,-1,0),P(t,1,0),P(u,1,0),P(u,-1,0)],None);E['face']('bk1',[P(t,-1,-.05),P(u,-1,-.05),P(u,1,-.05),P(t,1,-.05)],None)
        for s in(-1,1):
            tube(E,'vn',[P(i/16,s*1.08,1.0+.05*math.sin(i*2)) for i in range(17)],.055,5);tube(E,'vn',[P(i/16,s*1.05,.5) for i in range(17)],.03,4);tube(E,'bk1',[P(i/16,s,0) for i in range(17)],.07,5)
            for i in range(0,n,2 if D<70 else 1):t=i/n;E['cyl']('vn',P(t,s,0),P(t,s*1.08,1.0),.018,3)
            for i in range(1,int(l/5)):p_=P(i*5/l,s*1.08,.95);E['ball']('gloL',(p_[0],p_[1],p_[2]-.15),.09,1.2,7);glow(E,*p_,.9,.32 if DARK else .1)
def HOUSE(E,q):
    if not(q['main'] and E['dc'](q['x'],q['y'])<FAR+60):return
    s=SP.get(str(q['id']))
    if s:hlin(E,s,q)
    elif q['id']==127:empty(E,q)
    elif q['kind']=='tree_house':jing.home(E,q)
def empty(E,q):                # 空了的树屋：门被树皮长成一条缝，猫头鹰住着
    jing.fruit,f=lambda *a,**k:None,jing.fruit;D=E['C'].DARK;E['C'].DARK=False
    try:jing.home(E,q)
    finally:jing.fruit=f;E['C'].DARK=D
LEAF=[('#7cb25a','#5f9c5c','#a4c766'),('#a9b85a','#d9b45e','#8fae5c'),('#cf8a5a','#d9a25e','#c4704f'),('#6faa94','#8fc0a8','#5a9488'),('#d9a0a8','#e6bcb8','#c98a98'),('#8a9fc0','#a9b8d0','#6f8ab0')];LQ=[0,1,3,0,4,2,0,5,3]
def hlin(E,s,q):
    W=s['外观'];Pz=s['位置'];ox,oy=E['OX'],E['OY'];F0=Pz['门面正中'];Rt=Pz['往右'];Iv=Pz['往屋里'];z=Pz['一楼地板海拔'];Yc=s['深']/2;i0=s['编号'];R=random.Random(i0);NI=E['C'].DARK
    pw=lambda u,v,h:(F0[0]+Rt[0]*u+Iv[0]*v-ox,F0[1]+Rt[1]*u+Iv[1]*v-oy,z+h)
    c=pw(0,Yc,0);D=E['dc'](c[0],c[1]);near=D<70;mid=D<160
    P=lambda deg,r,h:pw(r*math.cos(math.radians(deg)),Yc+r*math.sin(math.radians(deg)),h)
    bk='bk%d'%(i0%3);bo='bk%d'%((i0+1)%3);H=E['H'];face=E['face'];G='gloW' if NI else 'gw0';zt=W['编枝屋']['底'];rg=W['编枝屋']['外半径'];T=W['树干']['半径'];ph=R.uniform(0,6)
    rr=lambda h:float(np.interp(h,[t[0] for t in T],[t[1] for t in T]))
    # 树干：墙就是活的树皮，竖的沟
    hs=[-1.2,-.3,.2,.7,1.4,2.2]+list(np.arange(3,zt-.2,.8))+[zt-.1];n=112 if near else 30;RG=[]
    for h in hs:RG.append([P(360*j/n,rr(max(h,0))*(1+.022*math.sin(9*math.tau*j/n+ph)+.012*math.sin(23*math.tau*j/n+h*.35)+(.012*math.sin(math.tau*37*j/n+1.3*math.sin(h*.9+j)) if near else 0))+.45*math.exp(-max(h,0)/.55)*(0 if abs((360*j/n-270+180)%360-180)<14 else 1),h) for j in range(n)])
    for A_,B_ in zip(RG,RG[1:]):  # 树皮
        for j in range(n):l=(j+1)%n;face('bkd' if near and (j*7+3)%19<2 else bo if near and (j*5+i0)%23<4 else bk,[A_[j],A_[l],B_[l],B_[j]],None,True)
    # 大根，长着苔；不挡门和外面的楼梯
    st=W['外面的楼梯'];sa,sb=st['起'],st['止']
    for i in range(9):
        a=270+20+320*(i+.5)/9+R.uniform(-5,5);L=R.uniform(2.0,4.0)
        if min(abs((a-(sa+(sb-sa)*t)+180)%360-180) for t in(0,.08,.16,.24))<13:L=1.0
        def g(d,u,da=0):p=P(a+da,d,0);return (p[0],p[1],H(p[0],p[1])+u)
        r0=rr(0);C=curve([g(r0-.35,1.7),g(r0+.35,.75),g(r0+L*.55,.25,R.uniform(-4,4)),g(r0+L,-.3,R.uniform(-7,7))],3 if near else 2);tube(E,bk,C,[(.62 if L>1.2 else .4)*(1-.85*j/len(C)) for j in range(len(C))],9 if near else 5,.06,i)
        if mid:
            for k in range(3):p=g(r0+R.uniform(.1,L*.5),R.uniform(.2,.7),R.uniform(-4,4));E['ball']('ms%d'%(k%2),p,R.uniform(.2,.42),.5,8)
    if near:
        for i in range(26):a=R.uniform(0,360);h=R.uniform(.1,2.6)**1.2;E['ball']('ms%d'%(i%2),P(a,rr(h)+.02,h),R.uniform(.12,.34),.5,8) if abs((a-270+180)%360-180)>18 else 0
    # 大门：两条弯根合成尖顶，七片大叶子；门板是一整片树皮
    r0=rr(0)+.02;fr=lambda u,o,h:pw(u,-o+.0+(math.sqrt(max(0,1))-1),h);w=.62
    arc=[(-w,0),(-w,1.55)]+[(w*math.cos(math.pi*(1-j/10)),1.55+.75*math.sin(math.pi*j/10)) for j in range(1,10)]+[(w,1.55),(w,0)]
    face('dkw',[fr(u,.10,h) for u,h in arc],None);face('dkw',[fr(u,.10,h) for u,h in arc][::-1],None)
    for k in range(-2,3):E['cyl']('bk1',fr(k*.24,.12,.05),fr(k*.24,.12,2.0-.12*k*k),.022,4)
    q_=[fr(.24*math.cos(math.tau*j/12),.15,1.62+.24*math.sin(math.tau*j/12)) for j in range(12)];face(G,q_,None);face(G,q_[::-1],None);tube(E,bo,q_+q_[:1],.045,5)
    E['ball']('wv0',fr(.44,.17,1.02),.05,1,6)
    for e in(-1,1):tube(E,bo,curve([fr(e*1.75,.95,-.4),fr(e*1.05,.42,.6),fr(e*.84,.22,1.5),fr(e*.52,.16,2.45),fr(-e*.25,.10,2.85)],4),[.34-.0165*j for j in range(17)],8,.07)
    if mid:
        for i in range(7):u=-1.35+i*.45;petal(E,'lv%d'%(i%3),fr(u,.12,2.75-.2*abs(u)),math.atan2(-Iv[1],-Iv[0])+u*.12,0,.2,1.25,-.32,.34,.2,4,'lv%d'%((i+1)%3))
        for d in W['门灯']:e=1 if d['偏']>0 else -1;p=fr(d['偏'],.95,d['高']+.35);tube(E,'bk1',curve([fr(e*.95,.2,2.0),fr(e*1.3,.6,2.75),p],3),.045,5);fruit(E,p,.35,.14) if d['亮'] else E['ball']('wv1',(p[0],p[1],p[2]-.45),.13,1.2,8)
        gz=lambda u,o,h:(lambda p:(p[0],p[1],H(p[0],p[1])+h))(fr(u,o,0))
        E['cyl']('bk0',gz(W['门']['树桩偏'],1.5,-.3),gz(W['门']['树桩偏'],1.5,.5),.42,14,.38);E['cyl']('wv1',gz(W['门']['树桩偏'],1.5,.5),gz(W['门']['树桩偏'],1.5,.52),.36,14);E['ball']('gloL',gz(W['门']['树桩偏']-.1,1.45,.58),.07,1,7);E['ball']('ms0',gz(W['门']['树桩偏']+.12,1.6,.56),.1,.6,7)
        E['ball']('rs1',gz(0,.75,.0),.62,.14,10)
    # 窗：位置、大小照数字
    def win(cx,cy,deg,wd,h0,ht,arch,big=0):          # 墙外面的一点，朝外
        a=math.radians(deg);dx=(Rt[0]*math.cos(a)+Iv[0]*math.sin(a),Rt[1]*math.cos(a)+Iv[1]*math.sin(a));tx=(-dx[1],dx[0]);g=lambda u,o,h:(cx+dx[0]*o+tx[0]*u,cy+dx[1]*o+tx[1]*u,z+h)
        if arch:Q=[(-wd/2,h0),(wd/2,h0),(wd/2,h0+ht-wd/2)]+[(wd/2*math.cos(math.pi*j/8),h0+ht-wd/2+wd/2*math.sin(math.pi*j/8)) for j in range(1,8)]+[(-wd/2,h0+ht-wd/2)]
        else:Q=[(wd/2*math.cos(math.tau*j/16),h0+ht/2+ht/2*math.sin(math.tau*j/16)) for j in range(16)]
        L=[g(u,.05,h) for u,h in Q];face(G,L,None);face(G,L[::-1],None);tube(E,bo,[g(u*1.05,.07,h0+ht/2+(h-h0-ht/2)*1.05) for u,h in Q+Q[:1]],.085 if not arch else .06,6)
        if mid:
            if arch:[tube(E,bo,[g(u,.08,h0),g(u*.7,.08,h0+ht*.92)],.025,4) for u in(-wd*.18,wd*.18)]
            else:[tube(E,bo,[g(0,.08,h0+ht/2),g(math.cos(t)*wd/2,.08,h0+ht/2+math.sin(t)*ht/2)],.022,4) for t in(ph,ph+2.1,ph+4.2)]
        if near:
            for k in range(5):
                u=(-1 if k%2 else 1)*(wd/2+.1);petal(E,'lv%d'%(k%3),g(u,.05,h0+ht-.25*k),math.atan2(dx[1],dx[0])+(.5 if k%2 else -.5),0,0,.24,-.22,.12,.2,3)
            if not arch:E['ball']('ms0',g(0,.12,h0-.08),wd*.32,.3,8)
        NI and glow(E,*g(0,.25,h0+ht/2),wd*1.5,.28,'#ffd98a')
    A0=lambda p:(math.degrees(math.atan2(p[1]-Yc,p[0])),math.hypot(p[0],p[1]-Yc))
    nF=len(s['里面'])
    for f,F in enumerate(s['里面']):
        for v in F['窗']:
            pod_=next((b for b in F.get('花苞',[]) if b['名']==v['间']),None);h=F['底']+v['底']
            if pod_:
                a=math.radians(v['朝']);b=pod_['半径']+pod_['墙厚']+.12;p=pw(pod_['中'][0]+b*math.cos(a),pod_['中'][1]+b*math.sin(a),0);win(p[0],p[1],v['朝'],v['宽'],h,v['高'],0)
            else:
                deg,_=A0(v['中']);o=(rr(h+v['高']/2)*1.02 if f<nF-1 else rg)+.03;p=P(deg,o,0);win(p[0],p[1],deg,v['宽'],h,v['高'],v['样']!='圆窗')
        for b in F.get('花苞',[]):         # 花苞小屋：一根粗枝托着，地板跟这一层一样高
            r=b['半径']+b['墙厚'];p=pw(*b['中'],F['底']-1.25);k=1
            pod(E,p,r*1.06,4.9,i0+int(b['角']),near);dg,_=A0(b['中']);rb=rr(F['底']-2) if f else rr(1)
            tube(E,bk,curve([P(dg,rb*.8,F['底']-3.6),P(dg,(rb+math.hypot(b['中'][0],b['中'][1]-Yc))/2,F['底']-2.3),pw(*b['中'],F['底']-1.0)],4),[.5,.48,.45,.42,.4,.37,.35,.32,.3],8)
            for e in(-1,1):tube(E,bo,curve([P(dg+e*12,rb*.9,F['底']-1.8),P(dg+e*7,math.hypot(b['中'][0],b['中'][1]-Yc)-r*.6,F['底']-.55),pw(*b['中'],F['底']-.35)],3),.13,6)
    # 编枝的一圈屋：一道一道横编的枝条，十六根弯枝做柱子
    n=64 if near else 32;row=12 if near else 4;hh=2.8
    for i in range(row):
        for j in range(n):
            a,b=360*j/n,360*(j+1)/n;h0_,h1_=zt+hh*i/row,zt+hh*(i+1)/row;o=.035*(1 if (i+j//2)%2 else -1) if near else 0;face('wv%d'%((i+j//2)%2),[P(a,rg+o,h0_),P(b,rg+o,h0_),P(b,rg+o,h1_),P(a,rg+o,h1_)],None,True)
    pd=[A0(b['中'])[0] for b in s['里面'][-1].get('花苞',[])]
    clash=lambda a,L,e:any(abs((a-x+180)%360-180)<e for x in L);W3=[A0(v['中'])[0] for v in s['里面'][-1]['窗'] if v['样']!='圆窗']
    for j in range(16):
        a=360*j/16+6
        if not clash(a,W3,9):tube(E,bo,[P(a,rg+.04,zt),P(a+2,rg+.13,zt+1.2),P(a,rg+.02,zt+hh)],.09,6)
    # 平台、斜枝、栏杆（藤桥、楼梯口断开）
    pf=W['平台'];r2=pf['外'];n=48
    for j in range(n):
        a,b=360*j/n,360*(j+1)/n;face('wv%d'%(j%2),[P(a,rg-.1,zt),P(a,r2,zt),P(b,r2,zt),P(b,rg-.1,zt)],None);face('wv%d'%(j%2),[P(b,rg-.1,zt),P(b,r2,zt),P(a,r2,zt),P(a,rg-.1,zt)],None);face('bk1',[P(a,rr(zt)*.9,zt-.14),P(b,rr(zt)*.9,zt-.14),P(b,r2,zt-.14),P(a,r2,zt-.14)],None);face('bk1',[P(b,rr(zt)*.9,zt-.14),P(a,rr(zt)*.9,zt-.14),P(a,r2,zt-.14),P(b,r2,zt-.14)],None)
    tube(E,'bk1',[P(360*j/48,r2,zt-.06) for j in range(49)],.13,6)
    for j in range(8):a=360*j/8+11;tube(E,bk,curve([P(a,rr(zt-3)*.96,zt-3.0),P(a,(rr(zt-2)+r2)/2,zt-1.35),P(a,r2-.15,zt-.12)],3),[.26,.24,.22,.19,.16,.14,.12],7)
    gapA=[(b['角'],math.degrees(1.0/r2)) for b in W['桥头']]+[(sb+math.degrees(.5/r2)*(1 if sb>sa else -1),math.degrees(.75/r2))]
    N=int(math.tau*r2/.7);gone=lambda a:any(abs((a-g+180)%360-180)<e for g,e in gapA) or clash(a,pd,math.degrees(1.9/r2));Z1=[]
    for j in range(N):
        a=360*j/N
        if gone(a):Z1.append(None);continue
        tube(E,'bk1',[P(a,r2-.05,zt),P(a+.8,r2-.02,zt+.5),P(a,r2-.05,zt+1)],.035,4) if mid else 0;Z1.append(a)
    for j in range(N):
        a,b=Z1[j],Z1[(j+1)%N]
        if a is not None and b is not None:
            b=b if b>a else b+360;tube(E,'vn',[P(a,r2-.05,zt+1),P(b,r2-.05,zt+1)],.05,5);tube(E,'vn',[P(a,r2-.04,zt+.5),P(b,r2-.04,zt+.5)],.025,4)
    # 平台门
    a=pf['门'];w=.475;p=lambda u,h,o=.04:P(a+math.degrees(u/rg),rg+o,zt+h);Q=[(-w,0),(w,0),(w,1.68)]+[(w*math.cos(math.pi*j/8),1.68+w*math.sin(math.pi*j/8)) for j in range(1,8)]+[(-w,1.68)];L=[p(u,h) for u,h in Q];face('dkw',L,None);face('dkw',L[::-1],None);tube(E,bo,[p(u*1.08,h,.07) for u,h in Q[2:]+[(-w,0)]]+[],.08,6);L=[p(.2*math.cos(t),1.55+.2*math.sin(t),.07) for t in np.linspace(0,6.283,13)[:-1]];face(G,L,None);face(G,L[::-1],None)
    # 外面的楼梯：从树干长出来的短枝，上面踩平
    n=st['级数'];K=[]
    for i in range(n):
        t=(i+.5)/n;a=sa+(sb-sa)*t;h=(i+1)*st['每级高'];r=st['半径从']+(st['半径到']-st['半径从'])*t;d=abs(sb-sa)/n*.56
        q4=[P(a-d,r-.12,h),P(a-d,r+st['宽'],h),P(a+d,r+st['宽'],h),P(a+d,r-.12,h)];lo=[(x,y,k-.07) for x,y,k in q4];face('wv%d'%(i%2),q4,None);face('wv%d'%(i%2),q4[::-1],None);face('bk1',lo,None);face('bk1',lo[::-1],None)
        for k in range(4):face('bk1',[q4[k],q4[(k+1)%4],lo[(k+1)%4],lo[k]],None);face('bk1',[lo[k],lo[(k+1)%4],q4[(k+1)%4],q4[k]],None)
        if mid:tube(E,bk,[P(a,rr(h)*.92,h-.42),P(a,r+.45,h-.2),P(a,r+st['宽']+.03,h-.08)],[.13,.11,.06],6)
        e=P(a,r+st['宽']-.04,h)
        if i%2==0 or i==n-1:K.append(e);tube(E,'bk1',[e,(e[0],e[1],e[2]+.98)],.03,4)
    for x,y in zip(K,K[1:]):tube(E,'vn',[(x[0],x[1],x[2]+.95),(y[0],y[1],y[2]+.95)],.05,5);tube(E,'vn',[(x[0],x[1],x[2]+.5),(y[0],y[1],y[2]+.5)],.025,4)
    if NI and mid:[(E['ball']('gloL',(x[0],x[1],x[2]+1.0),.08,1,7),glow(E,x[0],x[1],x[2]+1,.9,.3)) for x in K[::3]]
    # 叶瓦顶、树心穿出去、树冠
    lt=W['编枝屋']['叶瓦'];leafroof(E,P(0,0,lt['檐口']),lt['半径'],lt['升高'],i0,5,16 if near else 11)
    for j in range(24):          # 墙顶到叶瓦里面封起来
        a,b=j*15,j*15+15;Q=[P(a,rg,zt+2.75),P(b,rg,zt+2.75),P(b,.6,lt['檐口']+lt['升高']*.80),P(a,.6,lt['檐口']+lt['升高']*.80)];face('lv%d'%(j%2),Q,None);face('lv%d'%(j%2),Q[::-1],None)
    for b in W['桥头']:          # 平台到藤桥的一小段：两根粗枝托着，上面铺短枝
        a=b['角'];N_=int((b['到']-b['从'])/.32)+1;w=b['宽']/2;L=lambda o,u,h:P(a+math.degrees(math.atan2(u,o)),math.hypot(o,u),zt+h)
        for i in range(N_):o=b['从']+(b['到']-b['从'])*i/N_;e=o+(b['到']-b['从'])/N_*.86;Q=[L(o,-w,0),L(e,-w,0),L(e,w,0),L(o,w,0)];face('wv%d'%(i%2),Q,None);face('bk1',Q[::-1],None)
        for u in(-w,w):
            tube(E,'bk1',[L(b['从']-.3,u,-.05),L(b['到'],u,-.05)],.09,6);tube(E,'vn',[L(b['从'],u,1),L(b['到'],u,1)],.05,5);tube(E,'vn',[L(b['从'],u,.5),L(b['到'],u,.5)],.028,4)
            for o in(b['从'],b['到']):tube(E,'bk1',[L(o,u,-.1),L(o,u,1.08)],.055,6)
            tube(E,bk,curve([P(a,rr(zt-3)*.95,zt-3.4),L((b['从']+rr(zt))/2,u*.6,-1.5),L(b['到']-.3,u*.9,-.14)],3),[.24,.22,.2,.17,.14,.12,.1],7)
    if mid:[fruit(E,P(a,rg+.75,zt+2.72),.3+.25*(i%2),.12) for i,a in enumerate(np.linspace(10,370,9)[:-1])]
    cr=W['树冠'];ap=lt['檐口']+lt['升高'];Ht=W['总高'];cd=cr['直径']/2;tz=ap+(Ht-ap)*.42;tube(E,bk,[P(0,0,ap-2.2),P(20,.1,ap),P(60,.25,tz)],[1.15,.85,.62],14,.07,ph,.3)
    big=s['宽']>13;m=11 if not big else 14
    for g in range(m):
        a=g*137.5;o=0 if g<2 else cd*R.uniform(.45,.72);h=Ht-3.2-g*2.0 if g<2 else tz+(Ht-tz)*R.uniform(.12,.62);p=P(a,o,h);leafs(E,'lfb' if g%4 else 'lfe',*p,cd*R.uniform(.44,.58),max(22,D*.8),i0*9+g)
        if g>1 and mid:tube(E,bk,curve([P(0,.1,ap+.4),P(a,o*.5,(ap+h)/2+.3),p],3),[.42*(1-.8*j/6) for j in range(7)],7)
    if NI:glow(E,*P(0,0,zt+1.4),rg*2,.24,'#ffd98a')
    if NI and near:p=fr(.9,2.2,2.6);E['lamp'](p,150,'#ffd98a',.5);p=P(300,r2+2.5,zt+1.5);E['lamp'](p,120,'#ffe6a2',.8)
    if W.get('坏掉的'):p=P(pd[0]+42,rg+1.6,zt-1.6);pod(E,p,1.3,2.6,i0,near,0);tube(E,'bk1',curve([P(pd[0]+42,rr(3)*.9,zt-3.4),P(pd[0]+42,rg+.6,zt-2.4),p],3),.2,6)
    if mid:extra(E,s,W['门边']['东西'],P,fr,H,rr,zt,rg,r2,near,gone)
def extra(E,s,k,P,fr,H,rr,zt,rg,r2,near,gone):       # 门外看得出是谁家
    i0=s['编号'];LV=['lh%d_%d'%(LQ[i0%9],j) for j in range(3)];ball=E['ball'];cyl=E['cyl'];x=s['外观']['门边']['偏'];_r=rr(0)+.05;fr=lambda u,o,h:P(270+math.degrees(u/_r),_r+o,h);gz=lambda u,o,h:(lambda p:(p[0],p[1],H(p[0],p[1])+h))(fr(u,o,0));al=[250,262,274,286,298,310,322,334];o0=1.35
    if k=='发光果子':[fruit(E,P(205+i*11,r2-.05,zt-.1),.35+.25*(i%3),.13) if i!=7 else ball('wv1',P(205+i*11,r2-.05,zt-.7),.12,1.1,7) for i in range(12)]
    elif k=='晾叶布':
        for i in range(3):
            a=258+i*17
            for j in range(4):
                for m in range(4):
                    b,c=a+m*3.2,a+(m+1)*3.2;h0,h1=zt+1.04-j*.42,zt+1.04-(j+1)*.42;Q=[P(b,r2+.05+.03*(j%2),h0),P(c,r2+.05+.03*(j%2),h0),P(c,r2+.05+.03*((j+1)%2),h1),P(b,r2+.05+.03*((j+1)%2),h1)];E['face'](LV[(i+(j+m)%2)%3],Q,None);E['face'](LV[(i+(j+m)%2)%3],Q[::-1],None)
    elif k=='接雨叶':
        for i in range(3):p=fr(x-i*.85+.5,.25,2.35-.2*(i%2));e=math.atan2(-s['位置']['往屋里'][1],-s['位置']['往屋里'][0]);tube(E,'vn',[gz(x-i*.85+.5,.35,0),p],.04,5);petal(E,'lv%d'%i,p,e,0,.1,1.3,-.55,.42,.2,4);cyl('wv0',gz(x-i*.85+.5,1.5,-.05),gz(x-i*.85+.5,1.5,.22),.2,14,.3)
    elif k=='木碗':cyl('bk0',gz(x,o0,-.2),gz(x,o0,.5),.3,14);[cyl('wv%d'%(i%2),gz(x-.75,o0+.1,i*.08),gz(x-.75,o0+.1,i*.08+.1),.2,14,.3-.02*i) for i in range(5)];cyl('wv0',gz(x,o0,.5),gz(x,o0,.62),.12,14,.2);[ball('wv0',gz(x+.6*math.cos(i*1.9),o0+.55*math.sin(i*1.9),.02),.05,.4,5) for i in range(14)]
    elif k=='蜂巢':
        for i in range(3):p=P(284+i*15,r2-.1,zt-.2);cyl('vn',p,(p[0],p[1],p[2]-.35),.02,4);[ball('wv0',(p[0],p[1],p[2]-.45-j*.14),.13+.1*math.sin((j+.5)/5*3.14),.45,10) for j in range(5)]
    elif k in('种子串','叶笛'):
        for i in range(9):
            a=236+i*9;p=P(a,rg+.95,zt+2.45);L=.5+.09*((i*5)%6);cyl('vn',p,(p[0],p[1],p[2]-L),.012,3)
            if k=='叶笛':cyl('wv0',(p[0],p[1],p[2]-.2),(p[0],p[1],p[2]-.3-L*.9),.035,6)
            else:[ball(('bk0','ms0','gw0','cap')[(i+j)%4],(p[0],p[1],p[2]-.15-j*.13),.055,1.1,7) for j in range(int(L/.13))]
    elif k=='蘑菇木':
        for j in range(2):
            a,b=gz(x-.9,o0+j*.5,.2+j*.0),gz(x+.6,o0+j*.5,.2);cyl('bk1',a,b,.2,10)
            for i in range(7):t=(i+.5)/7;p=[a[m]+(b[m]-a[m])*t for m in range(3)];jing.shroom(E,p[0],p[1],p[2]+.15,.28+.05*(i%3),i,False)
    elif k=='苔盘':
        for i in range(3):cyl('bk1',gz(x-.8+i*.75,o0,-.1),gz(x-.8+i*.75,o0,.45+.2*i),.05,6);cyl('wv0',gz(x-.8+i*.75,o0,.45+.2*i),gz(x-.8+i*.75,o0,.53+.2*i),.34,16);ball('gloT' if s['架子上']=='moss' else 'ms0',gz(x-.8+i*.75,o0,.54+.2*i),.3,.35,10);s['架子上']=='moss' and glow(E,*gz(x-.8+i*.75,o0,.6+.2*i),.9,.4 if DARK else .12,'#9fffe0')
    elif k in('花盆','坛子'):
        for i in range(5 if k=='花盆' else 3):
            p=[x-1.1+i*(.5 if k=='花盆' else .7),o0-.25*(i%2)];h=.3+.09*((i*3)%4)+(.25 if k!='花盆' else 0);cyl('pot%d'%(i%3),gz(*p,-.05),gz(*p,h),.17,12,.24 if k=='花盆' else .2);jing.fern(E,*gz(*p,h),.42,i,True) if k=='花盆' else cyl('wv1',gz(*p,h),gz(*p,h+.05),.17,12)
    elif k=='鸟窝':[[tube(E,'wv%d'%(j%2),[(lambda p:(p[0]+math.cos(t)*(.2+.02*j),p[1]+math.sin(t)*(.2+.02*j),p[2]+.02+j*.05))(P(a,r2-.05,zt+1.03)) for t in np.linspace(0,6.283,13)],.045,5) for j in range(3)] for a in(262,291)]
    elif k=='画布':
        for i in range(3):
            u=x-.9+i*.75;Q=[gz(u-.3,.95,.05),gz(u+.3,.95,.05),gz(u+.27,.62,.95+.1*(i%2)),gz(u-.25,.62,1.0)];E['face']('wv0',Q,None);E['face']('wv0',Q[::-1],None);[ball(LV[j%3],gz(u-.12+.12*j,.84-.07*j,.35+.2*j),.12,.5,7) for j in range(3)]
    elif k=='藤圈':[[tube(E,('vn','wv1')[j%2],[fr(x+.4-i*.62+math.cos(t)*(.2+.02*j),.32+.05*j,1.5-.35*(i%2)+math.sin(t)*(.24+.02*j)) for t in np.linspace(0,6.283,13)],.035,5) for j in range(3)] for i in range(4)]
    else:
        for u in(x-.7,x+.55):cyl('bk1',gz(u,o0,-.2),gz(u,o0,.36),.15,10)
        for i in range(4):ball('ms%d'%(i%2),gz(x-.75+i*.45,o0,.44),.3,.32,9)
        cyl('bk0',gz(x-1.0,o0,.36),gz(x+.85,o0,.36),.11,8)
_mats=MATS
def MATS(E):
    _mats(E);m=E['mat']
    for a,t in enumerate(LEAF):[m('lh%d_%d'%(a,j),c,var=.03) for j,c in enumerate(t)]
    m('pot0','#b98a68',var=.05);m('pot1','#9a7a5e',var=.05);m('pot2','#c9b594',var=.05)
_t3=things
def things(E):
    _t3(E);H=E['H'];v=CAMS.get(V_.replace('夜',''),{})
    for x,y,a,c,h in v.get('人',[]):E['person'](x,y,H(x,y) if h is None else h,a,c,ear=1,skin='sk1')
