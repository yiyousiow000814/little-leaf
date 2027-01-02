# 麦丘村 11082 后院：院子整平，围墙从地面到顶同一面石墙、每层水平、墙顶整齐分级
import os,math,json
import numpy as np
HID=int(os.environ['HID']);VW_='A';TOWN='mq';ZONE='麦丘村';HOUSES='';CEN=(7295.,8533.);MAPD='/tmp/mq';HFILE='/tmp/mq/麦丘村.json';YARD=64.05
PU=lambda u,v:(7287.26-.6247*u+.7808*v,8528.13+.7808*u+.6247*v)
def VU(u,v,y,u2,v2,y2,f):a,b=PU(u,v),PU(u2,v2);return(a,(b[0]-a[0],a[1]-b[1]),y,y2-(y-1.65),f)
_b=[b for b in json.load(open('/tmp/mq/麦丘村.json')) if b['编号']==HID][0]['位置'];EYE=tuple(np.array(_b['门面正中'])-np.array(_b['往屋里'])*6);DIR=(_b['往屋里'][0],-_b['往屋里'][1]);EYEY,ATH,FOV=_b['一楼地板海拔']+1.65,1.6,50
WCOL=('ede0c4','e6d8ba','efe4cc');RCOL=('#b95f45','#b56048');DCOL=('8a6a48','5a6a4a');TRIM=('8d7a62','9a876d');EO2,GO2=.2,.35
ROADC=[(.58,.58,.55),(.60,.60,.57),(.78,.70,.58),(.83,.73,.58)];WALKC=[(.89,.81,.67),(.91,.83,.67)];VIEWP=[(-5,-12),(-5,12),(25,36),(130,105),(130,-105),(25,-36)];ROADCOL='c9bda4';ROWS=[.46,.58,.52,.66,.50,.6,.55,.6,.5];SLL=(.55,1.15)
PALEH=('d6cdb8','cbc1ab','ded5c1','d0c6b1');KCH=('bdb39c','b1a790','c8bea8');SCH=('aca089','b6aa93','a1967f');WBASE='9a907c'
def MODH(HS):pass
src=open('/tmp/w/vkit.py').read()
i=src.index('def DCHS():');j=src.index("_t=open('/tmp/w/town.py')")
src=src.replace('B[:,2]=-(-x*s+y*c)','B[:,2]=-(-x*s+y*c);B[:,1]-=.12')
if HID==13607:src=src.replace('x=A[:,0]-(EYE[0]-CEN[0]);y=-(A[:,2]-(EYE[1]-CEN[1]))','x=A[:,0]-(7293.-CEN[0]);y=-(A[:,2]-(8520.-CEN[1]))')
i=src.index('def DCHS():');j=src.index("_t=open('/tmp/w/town.py')")
src=src[:i]+'''def DCHS():
    HS={}
    for b in json.load(open(HFILE)):
        E=b.get('外观');R=(E or {}).get('屋顶')
        if not isinstance(R,dict) or '檐口' not in R or not b.get('宽'):continue
        E['窗']=[dict(w,式='') for w in E['窗']];E['门']=[dict(d,种='',**({'高':2.50} if b['编号']==HID else {})) for d in E.get('门',[])];HS[b['编号']]=b
    return HS,{}
'''+src[j:]
src=src.replace('_r("abs(h-1.45)<.01","h>1.1")','_r("abs(h-1.45)<.01","h>1.1");_r("AT,62,1200,750","AT,FOV,1200,750")')
src=src.replace("exec(_t)\n",'''_r("[lin('d6ccb4'),lin('cdc2aa'),lin('dcd3be')],t,.045,.32,(.45,.95)","[lin(q) for q in('cbbd9c','c4b591','d3c6a8','bdae8b')],t,.045,.27,(.24,.46)")
exec(_t)
''',1)
LV=int(os.environ.get('LV','0'));DL=[]
src=src.replace("exec(_t)\n","""
_r("if not vis:","if bk and ((f=='E' and x1==-hw) or (f=='W' and x0==hw)):continue\\n            if False:")
_r("            else:\\n                cutwall('wall',LW,-1.2,zt,ops","            elif i==HID and STONEH:stonewall(f,bk,LW,e_,r_,ops,ws,ds,t,top)\\n            else:\\n                cutwall('wall',LW,-1.2,zt,ops")
_r("for k in range(st):box((w+.55","for k in range(0 if i==HID else st):box((w+.55")
_r("if E.get('门罩'):","if E.get('门罩') and i!=HID:")
_r("for j in range(m):put((winB if fog else winA)(","for j in range(m):(CFG['开窗画法'] if i==HID and f=='S' and CFG.get('开着的窗') and abs(c-CFG['开着的窗'][0])<.01 else put)((winB if fog else winA)(")
_r("gab and i%3!=1 and","gab and TIMBER and")
_r("shop=f=='S' and bk==0 and","shop=i!=HID and f=='S' and bk==0 and");_r("cutwall('wall',LW,-1.2,zt,ops,wcol,'plaster'","cutwall('wall',LW,CFG.get('墙脚',-1.2),zt,ops,wcol,'plaster'");_r("(s*(hw+.07),.14,-.9)","(s*(hw+.07),.14,YD+.02)")
_r("x0_,x1_,h0,h1=doorA(","x0_,x1_,h0,h1=(doorG if i==HID else doorA)(")
exec(_t)
""",1)
exec(src)
OLD=set(o.name for o in sc.objects)
def box(size,at,rot=None,axis=0,col=(1,1,1),bev=.003,kind=1.,seg=2,va=.05,hold=None,tf=None):
    """游戏用：每条边一道斜面，法线磨圆"""
    b=min(bev*1.2,min(size)*.40);S=[q/2 for q in size];A=[]
    if LV or b<.0032 or min(size)<.012:
        Q=[(x,y,z) for x in(-S[0],S[0]) for y in(-S[1],S[1]) for z in(-S[2],S[2])];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    else:
        Q=[];I={}
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):
                    for k in range(3):
                        I[(sx,sy,sz,k)]=len(Q);q=[sx*(S[0]-b),sy*(S[1]-b),sz*(S[2]-b)];q[k]=(sx,sy,sz)[k]*S[k];Q.append(tuple(q))
        F=[]
        for k in range(3):
            a,c=(k+1)%3,(k+2)%3
            for s_ in(-1,1):
                f=[]
                for u,v in((-1,-1),(1,-1),(1,1),(-1,1)):e=[0,0,0];e[k]=s_;e[a]=u;e[c]=v;f.append(I[(*e,k)])
                F.append(tuple(f) if s_>0 else tuple(f[::-1]))
            for u in(-1,1): # 棱：沿 k 方向
                for v in(-1,1):
                    e0=[0,0,0];e0[a]=u;e0[c]=v;e1=list(e0);e0[k]=-1;e1[k]=1;f=(I[(*e0,a)],I[(*e1,a)],I[(*e1,c)],I[(*e0,c)]);F.append(f if u*v<0 else f[::-1])
        for sx in(-1,1):
            for sy in(-1,1):
                for sz in(-1,1):f=tuple(I[(sx,sy,sz,k)] for k in range(3));F.append(f if sx*sy*sz>0 else f[::-1])
    P=[]
    for q in Q:q=V(q);p=(rot@q if rot else q)+V(at);P.append(tf@p if tf else p)
    U=[]
    for f in F:
        q=[Q[i] for i in f];n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));m=int(np.argmax(abs(n)));ax=[i for i in range(3) if i!=m];ax=ax if axis not in ax else [axis]+[i for i in ax if i!=axis];of=(hash(tuple(np.round(at,2)))%97)*.13;U.append([(p[ax[0]]+of,p[ax[1]]+of*.37) for p in q])
    H.add(P,F,vary(col,va),[(0,0,0)]*len(P),kind,U)
    if len(F)>6 and bev>=.006: # 手绘感：每块上沿亮一点，下沿深一点
        for i in range(len(Q)):t=Q[i][2]/S[2];g=1.+(.10 if kind<.5 else .05)*t*(1 if t>0 else .8);H.c[-len(Q)+i]=tuple(min(1.,c*g) for c in H.c[-len(Q)+i][:3])+(1.,)
def lowtile(w=.185,t=.014):
    n=4 if LV==0 else 2;P=[];Y=(0,.335,.36) if LV==0 else (.03,.36)
    for k,y in enumerate(Y):
        for i in range(n):
            u=i/(n-1)*2-1;hw=w/2*(.74 if (LV==0 and k==2) else 1);P.append((u*hw,-y,.010*(1-u*u)+t))
    m=len(Y);F=[(k*n+i,(k+1)*n+i,(k+1)*n+i+1,k*n+i+1) for k in range(m-1) for i in range(n-1)]
    if LV==0:b=len(P);P+=[(p[0],p[1],p[2]-t) for p in P[2*n:3*n]];F+=[(2*n+i,b+i,b+i+1,2*n+i+1) for i in range(n-1)]
    return np.array(P),np.array(F)
TP,TF_=lowtile();TILE=(TP,TF_);globals()['TF']=TF_
_tb=tube
def tube(path,rad,col,kind=0.,n=10,tf=None,flat=1.,cap=True):_tb(path,rad,col,kind,3 if (rad if not isinstance(rad,(list,tuple)) else max(rad))<.0045 else max(4,n//3) if LV else min(n,8),tf,flat,cap and n>5)
_lv=leaves
def leaves(name,at,nrm,size,col,mat='leaf',droop=.3,per=1):
    n=len(at);k={'bush':.20,'bedleaf':.16,'lavfl':.5,'lavlf':.4}.get(name,1.)*(1. if not LV else .28);i=np.random.default_rng(1).random(n)<k;c=np.asarray(col);at=np.asarray(at)[i];nn=np.asarray(nrm)[i];c=c[i] if len(c)==n else np.tile(c,(len(at),1));m=len(at)
    nn=nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9);a=rng.normal(0,1,(m,3))+[0,0,droop];d=a-(a*nn).sum(1,keepdims=True)*nn*.8;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;s_=np.cross(d,nn);s_/=np.linalg.norm(s_,axis=1,keepdims=True)+1e-9;u=np.cross(s_,d);sz=np.asarray(size)*k**-.42*rng.uniform(.75,1.2,m)
    T=np.array([(0,0,0),(.33,.50,.10),(0,1.,-.16),(-.33,.50,.10)]);P=at[:,None]+(T[None,:,0,None]*s_[:,None]+T[None,:,1,None]*d[:,None]+T[None,:,2,None]*u[:,None])*sz[:,None,None];F=(np.array([(0,1,2),(0,2,3)])[None]+np.arange(m)[:,None,None]*4).reshape(-1,3)
    o=tris(name,P.reshape(-1,3),F,np.repeat(c,2,0),mat);o.data.polygons.foreach_set('use_smooth',np.ones(len(F),bool));o.data.normals_split_custom_set_from_vertices(np.repeat(nn,4,0).tolist());return o
ZW=lambda a:a-G
ZW=lambda a:a-G
exec(open('/tmp/w/items.py').read());exec(open('/tmp/w/roof82.py').read());from shapely.geometry import box as _sbox
exec(open('/tmp/w/roofg.py').read())
CFG=dict(石墙=False,木架=False);exec(open(f'/tmp/w/cfg_{HID}.py').read())
STONEH=CFG['石墙'];TIMBER=CFG['木架'];BH=HS[HID];E0=BH['外观'];Z0=BH['位置']['一楼地板海拔'];hw=BH['宽']/2;De=BH['深'];YD=CFG['院子海拔']-Z0
hland=lambda p:np.full(len(np.atleast_2d(np.asarray(p,float))),ZW(CFG['院子海拔']));hwalk=hland
STO=[np.array(lin(c)) for c in('c4b591','cbbd9c','b8a985','d0c3a3','b3a684','bfb08f')];IR=lin('3f474d');rr=np.random.default_rng(5)
_km0=kmat;MT['joint']=(MT['stone'].m if hasattr(MT['stone'],'m') else MT['stone']).copy()
def kmat(k):return np.where(np.abs(np.asarray(k)-.21)<.004,'joint',_km0(k)) # 种类 .21 = 石缝：顶点颜色是旁边石头的颜色，深浅由着色器给
_cw=cutwall;exec(open('/tmp/w/stone.py').read())
if HID!='11090':CFG.setdefault('静',dict(石脚='c0b08c',立面='ab9b78',踏面='cbbfa3'))
import json as _js,os as _os
LN=_js.load(open('/tmp/w/线.json'))  # 细线浓淡：0 浅，0.5 中，1 深；只改这个文件就能换一档
if _os.environ.get('LINE'):LN={k_:float(_os.environ['LINE']) for k_ in LN}
def lnv(a_,b_,c_,k_='石缝'):t_=LN[k_];return a_+(b_-a_)*t_*2 if t_<.5 else b_+(c_-b_)*(t_*2-1) # 浅、中、深
if CFG.get('静'): # 石头颜色往中间收，只留一点点差别
    _hx=lambda a,b,t:''.join('%02x'%round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(0,2,4))
    for k_ in SW_:SW_[k_]=_hx(SW_[k_],SW_['field'],dict(dress=.35,sill=.25,mortar=lnv(.65,.35,0),field=0).get(k_,.6))
    STO=[c_*.35+np.mean(STO,0)*.65 for c_ in STO]
exec(open('/tmp/w/xwall.py').read())
# ---------- 灯、烟囱、屋顶 ----------
LAMPS=[]
def lant(x,z,out,lit,hang=True):LAMPS.append((x,z))
lantglow=lambda *k,**q:None
def chimn(tf,c,z0,*a):
    """石头烟囱：一层高一层矮，石头有长有短，四个角上下错开"""
    u,v,w,d=c['u'],c['v'],c.get('宽',.6),c.get('深',.6);z1=c['顶'];q=np.random.default_rng(9);box((w-.07,d-.07,z1-z0),(u,v,(z0+z1)/2),axis=2,col=lin(SW_['field' if CFG.get('静') else 'mortar']),bev=.003,kind=.21 if CFG.get('静') else .2);z=z0;k=0
    def cs():
        g=q.random();return _tone(SW_['light' if g<.12 else 'warm' if g<.24 else 'cool' if g<.32 else 'dress' if g<.5 else 'field'],.02,.006)
    while z<z1-.02:
        h=q.uniform(.20,.28) if CFG.get('静') else q.uniform(.13,.25);h=z1-z if z1-z-h<.12 else h;A_=k%2;bv_=.012 if CFG.get('静') else .026
        def row(L_):
            x=-L_/2;o=[]
            while x<L_/2-.01:l=q.uniform(.26,.46) if CFG.get('静') else q.uniform(.16,.36);l=L_/2-x if L_/2-x-l<.14 else l;o.append((x+l/2,l));x+=l
            return o
        for sy in(-1,1):
            for a_,l in row(w if A_ else w-.40):box((l-.011,.20,h-.011),(u+a_,v+sy*(d/2-.10)+q.normal(0,.005),z+h/2),axis=0,col=cs(),bev=bv_,kind=.2,va=.02,rot=M.Rotation(q.normal(0,.008),3,'Y'))
        for sx in(-1,1):
            for a_,l in row(d-.40 if A_ else d):box((.20,l-.011,h-.011),(u+sx*(w/2-.10)+q.normal(0,.005),v+a_,z+h/2),axis=1,col=cs(),bev=bv_,kind=.2,va=.02,rot=M.Rotation(q.normal(0,.008),3,'X'))
        z+=h;k+=1
    box((w+.16,d+.16,.10),(u,v,z1+.05),axis=0,col=lin(SW_['sill']),bev=.026,kind=.2);lathe((u,v,z1+.10),[(.13,0),(.115,.30),(.145,.33),(.145,.40),(.105,.40),(.10,.1)],lin('b06f52'),.2,24);part('chimn',tf)
_bk=E0.get('块屋顶',[]);ck=E0['烟囱'][0]
def rf(tf,x0,y0,x1,y1,ev,rd,ax,eo,go,tc,hip,fog,tr):
    main=(x0,x1)==(-hw,hw)
    if hip:return roof82(tf,x0,y0,x1,y1,ev,rd,ax,eo,go,tc,hip,fog,tr,chim=(ck['u'],ck['v'],ck['宽'],ck['深']))
    cu=[];eos=None
    if main:
        for b in _bk:
            a,c,d,e=b['范围'];cu.append((a-9,c-.16,d+.002,e+.16) if d<=-hw+.01 else (a-.002,c-.16,d+9,e+.16))
    else:eos=(0.,eo) if x1<=-hw+.01 else (eo,0.)
    roofg(tf,x0,y0,x1,y1,ev,rd,ax,eo,go,tc,chim=(ck['u'],ck['v'],ck['宽'],ck['深']) if main else None,cuts=cu,eos=eos)
    if not main: # 两片屋顶中间的天沟：一条铅皮
        s=1 if x1<=-hw+.01 else -1;xv=x1 if s>0 else x0;k=(rd-ev)/((x1-x0)/2);k2=(E0['屋顶']['脊高']-E0['屋顶']['檐口'])/hw;P=[]
        for y in(y0-.14,y1+.14):P+=[(xv-s*.15,y,ev+.06+.15*k+.030),(xv,y,ev+.066),(xv+s*.15,y,ev+.06+.15*k2+.030)]
        F=[(0,1,4),(0,4,3),(1,2,5),(1,5,4)];tris('rflead2',P,F+[f[::-1] for f in F],np.array(lin('7d858c')),'metal',parent=tf)
# ---------- 门：门扇单独做 ----------
DL=[];PIN=.058   # 合页轴离门板中线往屋里的距离
def doorG(x,w,h,col,glass=False,lit=False,stone=None):
    c=lin(col);ht=h-.32;n=max(4,round(w/.15));split=CFG.get('两截门') and not DL
    if not STONEH:
        for s in(-1,1):box((.13,.21,h+.02),(x+s*(w/2+.055),.055,h/2),axis=2,col=lin('d6ccb4'),bev=.012,kind=.2)
        box((w+.34,.24,.18),(x,.04,h+.09),axis=0,col=lin('d6ccb4'),bev=.014,kind=.2)
    box((w+.02,.34,.16),(x,.13,-.062),axis=0,col=STO[3]*1.04,bev=.014,kind=.2)
    for s in(-1,1):box((.07,.07,h),(x+s*(w/2+.02),.155,h/2),axis=2,col=c,bev=.006,kind=1.1)
    box((w,.07,.06),(x,.13,ht+.03),axis=0,col=c,bev=.008,kind=1.1);box((w,.07,.05),(x,.13,h-.025),axis=0,col=c,bev=.008,kind=1.1);box((.04,.06,.24),(x,.13,ht+.175),axis=2,col=c,bev=.006,kind=1.1)
    c2=tuple(np.array(c)*.86)   # 门挡：门关上时靠在它里面，比门框细一圈
    for s in(-1,1):box((.034,.026,ht),(x+s*(w/2-.017),.118,ht/2),axis=2,col=c2,bev=.005,kind=1.1)
    box((w-.068,.026,.034),(x,.118,ht-.017),axis=0,col=c2,bev=.005,kind=1.1)
    hz=(.15,.90,1.055+.15,ht-.15) if split else (.28,ht/2,ht-.28);px,py=x-w/2,.165+PIN
    for z in hz: # 合页：轴在屋里这一面，座子钉在门框上
        box((.050,.007,.11),(px-.027,.1935,z),axis=2,col=IR,bev=.002,kind=.1);box((.030,.034,.030),(px-.004,.208,z),axis=0,col=IR,bev=.003,kind=.1);tube([V((px,py,z-.024)),V((px,py,z+.024))],.0125,IR,.1,12);tube([V((px,py,z-.066)),V((px,py,z+.070))],.0065,IR,.1,8)
        for q in(-.035,.035):dome((px-.034,.197,z+q),.006,(0,1,0),IR)
    for z in((.80,1.055+.42) if split else (1.02,)):box((.007,.050,.15),(x+w/2-.013,.165,z),axis=2,col=lin('b08d4a'),bev=.002,kind=.1);box((.002,.022,.035),(x+w/2-.0175,.165,z),axis=2,col=lin('2a2622'),bev=.0,kind=.1)
    DL.append(dict(x=x,w=w,ht=ht,c=c,n=n,split=split));return(x-w/2,x+w/2,ht,h)
T_={}
for o in list(sc.objects):
    if o.type=='MESH':bpy.data.objects.remove(o)
_pl0=plinth
def handcut(q,d): # 手工石头：四个角各歪一点，四边不再平行；正面看得见的形状变，厚度不变
    B=H.v;D=q.uniform(-d,d,(2,2,2));D[...,1]*=.7
    for i in range(24):
        sx=i//12;sz=(i//3)%2;v=B[-24+i];B[-24+i]=type(v)((v[0]+D[sx,sz,0],v[1],v[2]+D[sx,sz,1]))
RAILS=[]
QW=CFG.get('静') # 安静的画法：墙退后、踏面最亮、立面暗，石头少而大，只有少数几块颜色不同
def plinth(W,z0,z1,ops,cols,tf,out=.05,rh=.30,ln=(.38,.85)):
    if QW:
        q=np.random.default_rng(31);base=np.array(lin(QW['石脚']));z0=CFG.get('石脚底',-.90);n=max(1,round((z1-z0)/.27));hs_=q.uniform(.84,1.16,n);hs_=hs_/hs_.sum()*(z1-z0);zz_=z1-np.r_[0,np.cumsum(hs_[::-1])][::-1]
        if CFG.get('正面让开') and any(abs(o[1]-CFG['正面让开'][0])<.01 for o in ops):ops=list(ops)+CFG['正面让开'][1]
        ops=[(c,ob,w+.246 if ob<.3 and oh>1.6 else w,oh) for c,ob,w,oh in ops] # 石头停在门框（宽 .12）旁边，不盖住门框
        for r in range(n):
            a=zz_[r];hh=hs_[r];iv=[(-W/2-.02,W/2+.02)]
            for c,ob,w,oh in ops:
                if ob<a+hh-.03 and ob+oh>a+.03:iv=[v for s in iv for v in((s[0],min(s[1],c-w/2)),(max(s[0],c+w/2),s[1])) if v[1]-v[0]>.03]
            for s_,t_ in iv:
                box((t_-s_-.012,.05,hh-.002),((s_+t_)/2,lnv(-.016,-.006,.002),a+hh/2),axis=0,col=base,bev=.001,kind=.21,va=0);x=s_;L_=[]
                while x<t_-.01:l=min(q.uniform(.34,.84),t_-x);l=t_-x if t_-x-l<.24 else l;L_.append((x,l));x+=l
                for x,l in L_:g=q.random();k=.93 if g<.07 else 1.06 if g<.13 else 1+q.normal(0,.014);cl=(r==0 or (r==1 and q.random()<.35) or min([abs(x+l/2-c)-w/2 for c,ob,w,oh in ops if ob<.3 and oh>1.6] or [9])<.75);box((l-lnv(.006,.010,.014),.14,hh-lnv(.006,.010,.014)),(x+l/2,.07-out-(.007 if cl else 0)+q.normal(0,.0012),a+hh/2),axis=0,col=base*k,bev=.018 if cl else .010,kind=.2,va=0);handcut(q,.011)
        return
    z0=CFG.get('石脚底',-.90);n=max(1,round((z1-z0)/rh));hh=(z1-z0)/n
    if CFG.get('正面让开') and any(abs(o[1]-CFG['正面让开'][0])<.01 for o in ops):ops=list(ops)+CFG['正面让开'][1]   # 大窗之间太窄的地方不砌石头
    for r in range(n): # 石缝里面深一点；石脚一直做到地面下
        a=z0+r*hh;iv=[(-W/2-.005,W/2+.005)]
        for c,ob,w,oh in ops:
            if ob<a+hh-.03 and ob+oh>a+.03:iv=[q for s in iv for q in((s[0],min(s[1],c-w/2)),(max(s[0],c+w/2),s[1])) if q[1]-q[0]>.03]
        for s_,t_ in iv:box((t_-s_-.012,.05,hh-.004),((s_+t_)/2,.008,a+hh/2),axis=0,col=STO[0]*.62,bev=.001,kind=.2,va=0)
    _pl0(W,z0,z1,ops,cols,tf,out,rh,ln)
exec(open('/tmp/w/rooms.py').read())
H=Part();PC.clear();T_[HID]=house(HID,{},1);HX=T_[HID];br=lin('b08d4a');EXTRA={}
def leafdoor(key,t,d,z0,z1):
    """一扇门（或半扇）。原点在合页轴、门扇底下；合页在屋里这一面，往屋里开。外面看得到的铁钉是里面合页的螺栓头"""
    w,n,c=d['w'],d['n'],d['c'];h=z1-z0;W=w-.012;full=h>1.5;up=z0>.1;zs=(.28,h/2,h-.28) if full else (.15,h-.15);b0=len(H.v)
    for i in range(n):box((W/n-.004,.045,h-.012),(.006+(i+.5)*W/n,-.005,h/2),axis=2,col=c,bev=.006,kind=1.1,va=.06)
    fw=W-.084 # 横档比门板短，两头让开门挡
    for z in zs:
        box((fw,.026,.12),(w/2,-.039,z),axis=0,col=c,bev=.008,kind=1.1,va=.03)
        for q in(.11,.30,.50):
            for s in(-1,1):dome((w*q,-.052,z+s*.022),.0085,(0,-1,0),IR)
    for i in range(n):box((W/n-.003,.014,h-.014),(.006+(i+.5)*W/n,.0245,h/2),axis=2,col=lin(('c98a45','d2944e','c08240','c98a45','bb7d3c')[i%5]),bev=.004,kind=1.1,va=.04)
    box((W-.006,.008,h-.018),(w/2,.0175,h/2),axis=2,col=lin('5a4634'),bev=.001,kind=1.1,va=.0)   # 两层板中间的薄板：板缝不透光
    for z in zs:
        box((fw,.016,.11),(w/2,.039,z),axis=0,col=lin('c08240'),bev=.005,kind=1.1)
        box((w*.58,.007,.040),(w*.29+.004,.050,z),axis=0,col=IR,bev=.003,kind=.1)   # 里面的长合页，套在轴上
        for s in(-1,1):tube([(0,PIN,z+s*.027),(0,PIN,z+s*.060)],.0125,IR,.1,12)
        box((.022,.012,.10),(.008,.054,z),axis=2,col=IR,bev=.002,kind=.1)
        for q in(.11,.30,.50):dome((w*q,.0535,z),.009,(0,1,0),IR)
    x=w-.115;zh=1.02 if full else .80
    if not up: # 把手、锁孔、锁舌
        for s,y0 in((-1,-.0275),(1,.0315)):
            box((.046,.008,.20),(x,y0+s*.004,zh-.03),axis=2,col=br,bev=.003,kind=.1);tube([(x,y0+s*.006,zh),(x,y0+s*.050,zh),(x-.016,y0+s*.060,zh),(x-.112,y0+s*.060,zh-.003)],.0095,br,.1,12);tube([(x,y0+s*.007,zh),(x,y0+s*.014,zh)],.017,br,.1,14)
            dome((x,y0+s*.008,zh-.088),.0085,(0,s,0),lin('2a2622'));box((.0055,.003,.020),(x,y0+s*.0085,zh-.100),axis=2,col=lin('2a2622'),bev=.0,kind=.1);[dome((x,y0+s*.008,zh+q),.0045,(0,s,0),lin('8a6c34')) for q in(.055,-.115)]
        box((.006,.024,.16),(w-.0055,.002,zh-.02),axis=2,col=br,bev=.002,kind=.1);box((.010,.014,.030),(w-.004,.002,zh),axis=2,col=br,bev=.003,kind=.1)
    if not full and not up: # 下半扇的台面：压住中间那条缝，外面翘起一道边当上半扇的门挡
        box((w-.072,.118,.030),(w/2,-.030,h-.018),axis=0,col=np.array(c)*1.06,bev=.007,kind=1.1);box((w-.072,.016,.046),(w/2,-.080,h+.006),axis=0,col=np.array(c)*1.06,bev=.005,kind=1.1)
        for q in(.25,.75):box((.045,.040,.075),(w*q,-.050,h-.070),axis=2,col=np.array(c)*.95,bev=.008,kind=1.1)
    if up: # 上半扇：外面一只拉环，里面一根插销插进下半扇
        zr=.20;tube([(x,-.0275,zr),(x,-.034,zr)],.024,IR,.1,16);tube([(x+.030*math.cos(a),-.044+.004*math.sin(a),zr-.030+.030*math.sin(a)) for a in np.linspace(0,2*pi,21)],.0048,IR,.1,8);tube([(x,-.030,zr),(x,-.046,zr)],.008,IR,.1,8)
        box((.050,.008,.20),(x,.036,.15),axis=2,col=IR,bev=.003,kind=.1);tube([(x,.048,-.05),(x,.048,.24)],.008,IR,.1,10);tube([(x,.048,.17),(x,.078,.17)],.006,IR,.1,8);[box((.034,.020,.020),(x,.046,q),axis=0,col=IR,bev=.003,kind=.1) for q in(.075,.225)]
    elif not full:box((.040,.020,.050),(x,.046,h-.070),axis=2,col=IR,bev=.003,kind=.1)   # 插销的座子
    if CFG.get('门痕') and key=='M1_down': # 狗爪子抓出来的痕迹：漆掉了，露出木头
        q=np.random.default_rng(6)
        for x,z,a_ in((.30,.62,-.12),(.52,.66,.10),(.44,.44,-.05),(.66,.50,.14),(.36,.38,.06),(.56,.34,-.08)):
            for j in range(4):L=q.uniform(.10,.19);X=x+.030*j;Z=z+q.uniform(-.02,.02)-.008*abs(j-1.5);tube([V((X,-.0285,Z)),V((X+a_*L*.5,-.0295,Z-L*.5)),V((X+a_*L,-.0285,Z-L))],[.0015,.0048,.0012],lin('d9b98e'),1.1,5)
    for i in range(b0,len(H.v)):X,Y,Z=H.v[i];H.v[i]=(X,Y-PIN,Z)
    part('ldoor_'+key,t)
for d,a in zip(DL,E0['门']):
    f=a['面'];ft=HX@(M.Translation((0,0,0)) if f=='S' else M.Translation((0,De,0))@M.Rotation(pi,4,'Z'));m='M1' if f=='S' else 'M2';t=ft@M.Translation((d['x']-d['w']/2,.165+PIN,0));a['扇']=d
    if d['split']:leafdoor(m+'_down',t,d,0,1.05);leafdoor(m+'_up',t@M.Translation((0,0,1.055)),d,1.055,d['ht'])
    else:leafdoor(m,t,d,0,d['ht'])
for i_,(x,z) in enumerate(LAMPS):t=HX@M.Translation((x,0,z));item_lamp();part('lant',t);item_lamp_glass(0.,t)
def canopy(u,w,out,zc,tc,rise=.50,zw=.02):
    """门罩：两个木托架、一根横梁、三根椽、望板、瓦，边上有封檐板"""
    c=np.array(lin('85705a'));x0,x1=u-w/2,u+w/2;th=math.atan2(rise,out);L_=math.hypot(out,rise)+.06;zr=zc+rise;t=HX
    for s in(-1,1):
        x=u+s*(w/2-.13);box((.09,.09,.86),(x,-.055,zc-.42),axis=2,col=c,bev=.010,kind=1.1);box((.09,out-.08,.09),(x,-(out-.08)/2,zc-.045),axis=1,col=c,bev=.010,kind=1.1)
        P0,P1=np.array((-.09,zc-.78)),np.array((-out+.26,zc-.09));d=P1-P0;box((.075,np.hypot(*d),.085),(x,*((P0+P1)/2)),rot=M.Rotation(math.atan2(d[1],d[0])+pi,3,'X'),axis=1,col=c*.97,bev=.010,kind=1.1)
    box((w-.35,.09,.09),(u,-out+.13,zc-.045),axis=0,col=c,bev=.010,kind=1.1)
    R_=M.Rotation(th,3,'X');m=lambda y_,h:(u,-L_/2*math.cos(th)+.0-h*math.sin(th)*1+.0,zr-L_/2*math.sin(th)+h*math.cos(th))
    for x in np.linspace(x0+.09,x1-.09,4):box((.055,L_-.05,.07),(x,*m(0,-.085)[1:]),rot=R_,axis=1,col=c,bev=.007,kind=1.1)
    box((w,L_,.022),m(0,-.035),rot=R_,axis=1,col=c*1.05,bev=.002,kind=1.1)
    for s in(-1,1):box((.026,L_+.01,.12),(u+s*(w/2+.014),*m(0,-.045)[1:]),rot=R_,axis=1,col=c*1.05,bev=.006,kind=1.1)
    part('hood',t);box((w+.05,.026,.11),(u,-L_*math.cos(th)-.012,zr-L_*math.sin(th)-.045),axis=0,col=c*1.05,bev=.006,kind=1.1);part('hood',t);tc=np.array(tc);tc=tc*.72+tc.mean()*.28
    wq=lambda x,d_:tuple(t@V((x,-d_*math.cos(th)-.02*math.sin(th)*0,zr-d_*math.sin(th)+.0)));n=max(4,round((w+.04)/.185));sp=(w+.04)/n;q=np.random.default_rng(6);ex=.20;nr=int(L_/ex)+1
    for r_ in range(nr):
        for k in range(n+(r_%2)):
            a=x0-.02+(k-(.5 if r_%2 else 0))*sp;b=a+sp;a,b=max(a,x0-.02)+.002,min(b,x1+.02)-.002;d1=L_+.035-r_*ex;d0=max(0,d1-ex-.07)
            if b-a<.03 or d1<.05:continue
            h=.012+q.uniform(0,.004);y,z=-(d0+d1)/2*math.cos(th),zr-(d0+d1)/2*math.sin(th);tl=.10*min(1,.27/(d1-d0));box((b-a,d1-d0,.016),((a+b)/2,y,z+h+.018),rot=M.Rotation(th-tl*.9,3,'X'),axis=1,col=np.array(tc)*q.uniform(.90,1.08),bev=.005,kind=.3,va=.03)
    part('hoodt',t,{q_:'tile' for q_ in('metal','stone','plaster','paint','wood','boards')});box((w+.06,.05,.06),(u,-.02,zr+.035),axis=0,col=lin('7d858c'),bev=.006,kind=.1);part('hood',t)
if E0.get('门罩'):g_=E0['门罩'];canopy([d['x'] for d,a in zip(DL,E0['门']) if a['面']=='S'][0],g_['宽'],g_['伸出'],g_['高']+.03,lin(hexc(g_['瓦'])))
at=lambda u,v,z=None:HX@M.Translation((u,v,YD if z is None else z))
exec(open('/tmp/w/things.py').read());exec(open('/tmp/w/things2.py').read())
CFG['东西']()
# ---------- 导出 ----------
XD=f'/tmp/w/x{HID}';os.makedirs(XD,exist_ok=True);bpy.context.view_layer.update()
exec(open('/tmp/w/xlib.py').read().replace("x%s"%'',"x%s"%''))
G_={};TH=CFG.get('件',{})
def gr(o):
    n=o.name
    if n.startswith('ldoor_'):return 'door_'+next(k for k in('M1_down','M1_up','M2_down','M2_up','M1','M2') if n[6:].startswith(k))
    if n.startswith('lant'):return 'door_lamp'
    if n.startswith(('win_room','win_cur','win_rod','room')):return 'window_rooms'
    for k in ITEMS:
        if n.startswith('it_'+k):return k
    return 'house_roof' if kk(o)=='tile' or n.startswith('rf') else 'house_body'
for o in sc.objects:
    if o.type=='MESH' and not o.hide_render:G_.setdefault(gr(o),[]).append(o)
print({k:len(v) for k,v in G_.items()});ORG={k:HX@M.Translation(v) for k,v in ITEMS.items()}
if LAMPS:ORG['door_lamp']=HX@M.Translation((LAMPS[0][0],0,LAMPS[0][1]))
exec(open('/tmp/w/ao_house.py').read())
OUTN=[]
for g,obs in G_.items():
    org=obs[0].matrix_world.copy() if g.startswith('door_M') else ORG.get(g,HX);OUTN.append(node(g,obs,org))
PLC={}
for o in OUTN:
    t=o.matrix_world.copy();PLC[o.name]=[o.name,[round(v,4) for v in(t.translation.x,t.translation.z,-t.translation.y)],round(math.degrees(t.to_euler().z),3)];o.matrix_world=M();save(f'{XD}/{o.name}.glb',[o]);o.matrix_world=t
for k,v in INFO.items():print(k,v['三角'],v['大小_uvz'],v['材质'])
def hx_(c):c=np.clip(c,0,1);c=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055);return '#%02x%02x%02x'%tuple(int(round(x*255)) for x in c)
CO={}
for g,obs in G_.items():
    for k,(p,n,c,u) in arrays(obs,HX).items():
        ar=np.linalg.norm(np.cross(p[1::3]-p[::3],p[2::3]-p[::3]),axis=1)/2;cc=c[::3];CO.setdefault(g,{})['mq_'+k]={'平均':hx_((cc*ar[:,None]).sum(0)/ar.sum()),'最深':hx_(np.percentile(cc,5,axis=0)),'最浅':hx_(np.percentile(cc,95,axis=0)),'面积_平方米':round(float(ar.sum()),2)}
json.dump(CO,open(f'{XD}/色号_从模型算出.json','w'),ensure_ascii=False,indent=1)
# 碰撞
CB=[]
def conv(name,pts):
    from scipy.spatial import ConvexHull
    p=np.array(pts,float);h=ConvexHull(p);F=[]
    for s_,e in zip(h.simplices,h.equations):a,b,c=p[s_];F.append(tuple(s_) if np.cross(b-a,c-a)@e[:3]>0 else tuple(s_[::-1]))
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(q) for q in p],[],[tuple(int(i) for i in f) for f in F]);me.update();o=bpy.data.objects.new(name+'-convcolonly',me);XC.objects.link(o);CB.append(o)
bx=lambda n,u0,v0,z0,u1,v1,z1:conv(n,[(u,v,z) for u in(u0,u1) for v in(v0,v1) for z in(z0,z1)])
ev=E0['屋顶']['檐口'];rd=E0['屋顶']['脊高'];BL=[(-hw,0,hw,De,ev,rd,0)]+[(*b['范围'],b['檐口'],b['檐口']+b['升高'],k+1) for k,b in enumerate(_bk)];LOWZ=CFG.get('墙脚',-1.2)
RU=lambda k:(E0['屋顶']['脊']=='跟街平行') if k==0 else _bk[k-1].get('脊')=='u'   # 屋脊跟街平行：坡面朝前后，山墙在左右

def faces():
    for u0,v0,u1,v1,e_,r_,k in BL:
        for f in'SNWE':
            if k and ((f=='E' and u1==-hw) or (f=='W' and u0==hw)):continue
            op=[(a['中'],a['宽'],a.get('底',0),a['高'],'窗' if a in E0['窗'] else '门') for a in E0['窗']+(E0['门'] if k==0 else []) if a['面']==f and (a.get('块') or 0)==k]
            yield k,f,((u0,u1) if f in'SN' else(v0,v1)),{'S':(v0,1),'N':(v1,-1),'W':(u0,1),'E':(u1,-1)}[f],op,e_
def pieces(th,i0,doors_only):
    """墙切成长方块，门窗的洞留出来"""
    for k,f,(lo,hi),(c,sg),op,e_ in faces():
        a_,b_=sorted((c+sg*i0,c+sg*th));lo+=i0 if f in'SN' else th;hi-=i0 if f in'SN' else th;x=lo;zt=e_-(0 if doors_only else .05)
        q=lambda a,b,z0,z1:((a,a_,z0,b,b_,z1) if f in'SN' else (a_,a,z0,b_,b,z1)) if b-a>.02 and z1-z0>.02 else None
        for m,w,z,h,t in sorted(op):
            if doors_only and t=='窗':continue
            yield k,f,q(x,m-w/2,LOWZ,zt);yield k,f,q(m-w/2,m+w/2,LOWZ,z);yield k,f,q(m-w/2,m+w/2,z+h,zt);x=m+w/2
        yield k,f,q(x,hi,LOWZ,zt)
for n_,(k,f,p) in enumerate(pieces(.40,0,True)):
    if p:bx(f'墙{k}{f}{n_}',*p)
for u0,v0,u1,v1,e_,r_,k in BL:
    bx(f'地板{k}',u0+.05,v0+.05,LOWZ,u1-.05,v1-.05,0);go=.22 if k==0 else .16;hp=E0['屋顶'].get('屋脊两头缩进',0) if k==0 else 0;eo=.35;dz=(r_-e_)/((u1-u0)/2)*eo
    if hp:um=(v0+v1)/2;conv(f'屋顶{k}',[(s*(hw+.16),v,e_-eo*(r_-e_)/((v1-v0)/2)+.05) for s in(-1,1) for v in(v0-eo,v1+eo)]+[(s*max(.05,hw-hp),um,r_) for s in(-1,1)])
    else:
        a0=u0-eo if not(k and u0==hw) else u0;a1=u1+eo if not(k and u1==-hw) else u1;fz=lambda u:r_-abs(u-(u0+u1)/2)*(r_-e_)/((u1-u0)/2)
        if RU(k):a0,a1=(v0-eo if not(k and v0==De) else v0),v1+eo;gz=lambda v:r_-abs(v-(v0+v1)/2)*(r_-e_)/((v1-v0)/2);conv(f'屋顶{k}',[(u,v,z) for u in(u0-go,u1+go) for v,z in((a0,gz(a0)+.05),(a1,gz(a1)+.05),((v0+v1)/2,r_+.05))])
        else:conv(f'屋顶{k}',[(u,v,z) for v in(v0-go,v1+go) for u,z in((a0,fz(a0)+.05),(a1,fz(a1)+.05),((u0+u1)/2,r_+.05))])
bx('烟囱',ck['u']-ck['宽']/2,ck['v']-ck['深']/2,LOWZ if CFG.get('烟囱落地') else ev-.4,ck['u']+ck['宽']/2,ck['v']+ck['深']/2,ck['顶'])
for a in E0['门']:
    u=a['中'];s=1 if a['面']=='S' else -1;v=0 if s>0 else De;cz=a['扇']['x'] if s>0 else a['中'];yb=YD if s>0 else CFG.get('后面地面',YD);yo=CFG.get('门前坡',.36) if s>0 else .36
    if not(s>0 and CFG.get('台阶')):conv('门前'+a['面'],[(x,v-s*y,z) for x in(u-.72,u+.72) for y,z in((yo,yb+.01),(.02,0.),(yo,yb-.3),(.02,yb-.3))])
for n,b in CB_ITEMS:bx(n,*b)
for (xa,za),(xe,ze),dp,zb in CFG.get('斜面',[]):conv('石阶',[(x,y,z) for y in(-dp,0) for x,z in((xa,za),(xe,ze),(xa,zb),(xe,zb))])
for (xa,za),(xe,ze),yr,ht in CFG.get('斜栏',[]):conv('石阶栏杆',[(x,y,z) for y in(yr-.03,yr+.03) for x,z in((xa,za),(xe,ze),(xa,za+ht),(xe,ze+ht))])
for pts in CFG.get('斜块',[]):conv('石阶',pts)
save(f'{XD}/collision.glb',CB)
# 影子用的实心块
def shadow(name,fn):
    b4=set(sc.objects);fn();bpy.context.view_layer.update();so=[o for o in sc.objects if o not in b4];sn=node(name,so,HX);save(f'{XD}/{name}.glb',[sn]);[bpy.data.objects.remove(o) for o in so];INFO.pop(name)
def ws():
    for k,f,p in pieces(.34,.06,False):
        if p:box((p[3]-p[0],p[4]-p[1],p[5]-p[2]),((p[0]+p[3])/2,(p[1]+p[4])/2,(p[2]+p[5])/2),col=(.5,.5,.5),bev=0,kind=.2,va=0)
    for u0,v0,u1,v1,e_,r_,k in BL: # 屋里放一块实心的，阳光不会从门窗穿过屋子，在对面墙影里漏一个光点
        if min(u1-u0,v1-v0)>1.6:box((u1-u0-.84,v1-v0-.84,e_-.5),((u0+u1)/2,(v0+v1)/2,(e_-.5)/2+.05),col=(.5,.5,.5),bev=0,kind=.2,va=0)
    for u0,v0,u1,v1,e_,r_,k in BL: # 山墙的三角
        if k==0 and E0['屋顶'].get('屋脊两头缩进'):continue
        um=(u0+u1)/2
        if RU(k):
            vm=(v0+v1)/2
            for a,b in((u0+.06,u0+.34),(u1-.34,u1-.06)):H.add([(u,v,z) for u in(a,b) for v,z in((v0+.06,e_-.05),(v1-.06,e_-.05),(vm,r_-.12))],[(0,2,1),(5,3,4),(0,1,4,3),(1,2,5,4),(2,0,3,5)],(.5,.5,.5),[(0,0,0)]*6,.2)
            continue
        for a,b in((v0+.06,v0+.34),(v1-.34,v1-.06)):
            H.add([(u,v,z) for v in(a,b) for u,z in((u0+.06,e_-.05),(u1-.06,e_-.05),(um,r_-.12))],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],(.5,.5,.5),[(0,0,0)]*6,.2)
    box((ck['宽']-.12,ck['深']-.12,ck['顶']-ev+.36),(ck['u'],ck['v'],(ck['顶']+.06+ev-.3)/2),col=(.5,.5,.5),bev=0,kind=.2,va=0)
    for S_ in CFG.get('台阶',{}).values() if QW else ():
        if S_.get('正面'):
            tr_,ri_=S_['每级深'],S_['每级高'];n_=S_['级数'];a_,b_=S_['平台'];zl=-.02;pl=S_['伸出'];zb_=S_['脚高']-.2;ye_=-(pl+tr_*(n_-2));o=.03
            R_=[(0,zb_),(0,zl-o),(-pl+tr_,zl-o),(ye_+.02,zl-ri_*(n_-1)-o),(ye_+.02,zb_)];P_=[(x,y,z) for x in(a_+.13,b_-.13) for y,z in R_];m=5
            H.add(P_,[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)],(.5,.5,.5),[(0,0,0)]*(2*m),.2)
    if QW:
        for (ua_,zl),(ue_,zg),dep_,zb_ in CFG.get('斜面',[]):
            S_=CFG['台阶']['front_steps'];
            tr_,ri_=S_['每级深'],S_['每级高'];ub_=S_['平台'][1];n_=S_['级数'];xl=ua_-tr_*(n_-1);o=.03
            R_=[(xl,zb_),(ub_,zb_),(ub_,zl-o),(ua_+tr_,zl-o),(xl,zl-ri_*n_-o)];P_=[(x,y,z) for y in(-dep_+.14,0) for x,z in R_];m=5
            H.add(P_,[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)],(.5,.5,.5),[(0,0,0)]*(2*m),.2)
    part('ws',HX)
shadow('wall_shadow',ws)
if os.path.exists(f'{XD}/rail_shadow.glb'):os.remove(f'{XD}/rail_shadow.glb')
if RAILS: # 栏杆单独一份只投影子的，淡和软由 rail_shadow.gdshader 管
    def rsh():
        for f_ in RAILS:f_(True)
        part('rails',HX)
    shadow('rail_shadow',rsh)
def rs(d=-.10,mat='plain',col=(.5,.5,.5)):
    for u0,v0,u1,v1,e_,r_,k in BL:
        hp=E0['屋顶'].get('屋脊两头缩进',0) if k==0 else 0
        if hp:eo,go=.42,.22;vm=(v0+v1)/2;ze=e_-eo*(r_-e_)/((v1-v0)/2)+.06+d;X,Y=hw+go,vm;Q=[(-X,v0-eo,ze),(X,v0-eo,ze),(X,v1+eo,ze),(-X,v1+eo,ze),(-hw+hp,vm,r_+.06+d),(hw-hp,vm,r_+.06+d)];F=[(0,1,5),(0,5,4),(2,3,4),(2,4,5),(1,2,5),(3,0,4),(3,2,1),(3,1,0)]
        else:
            eo,go=(.42,.22) if k==0 else (.30,.16);um=(u0+u1)/2;a0=u0-(0 if k and u0==hw else eo);a1=u1+(0 if k and u1==-hw else eo);fz=lambda u:r_-abs(u-um)*(r_-e_)/((u1-u0)/2)+.06+d;Q=[(u,v,fz(u)+t) for v in(v0-go,v1+go) for t in(0,-.06) for u in(a0,um,a1)]
            F=[(0,6,7),(0,7,1),(1,7,8),(1,8,2),(3,10,9),(3,4,10),(4,11,10),(4,5,11),(0,1,4),(0,4,3),(1,2,5),(1,5,4),(6,10,7),(6,9,10),(7,11,8),(7,10,11),(0,3,9),(0,9,6),(2,8,11),(2,11,5)]
            if RU(k):vm=(v0+v1)/2;a0=v0-(0 if k and v0==De else eo);a1=v1+eo;gz=lambda v:r_-abs(v-vm)*(r_-e_)/((v1-v0)/2)+.06+d;Q=[(u,v,gz(v)+t) for u in(u0-go,u1+go) for t in(0,-.06) for v in(a0,vm,a1)];F=[f[::-1] for f in F]
            # 主屋顶压在矮屋顶上面的那一段不用切，影子一样
        tris('rs',Q,F,np.array(col),mat,parent=HX)
shadow('roof_shadow',rs)
# 远处用的简单版
LV=1;b4=set(sc.objects);wc=np.array(lin(hexc(E0['墙颜色'])));rc=np.array(lin(hexc(E0['屋顶']['瓦'])));wc=wc if not STONEH else np.array(lin(SW_['field']))
for u0,v0,u1,v1,e_,r_,k in BL:
    box((u1-u0,v1-v0,e_-LOWZ),((u0+u1)/2,(v0+v1)/2,(e_+LOWZ)/2),col=wc,bev=0,kind=.3,va=0)
    if not STONEH:hs=E0['石脚']['高'];box((u1-u0+.08,v1-v0+.08,hs-LOWZ),((u0+u1)/2,(v0+v1)/2,(hs+LOWZ)/2),col=np.mean(STO,0),bev=0,kind=.2,va=0)
    if not(k==0 and E0['屋顶'].get('屋脊两头缩进')):um=(u0+u1)/2;vm=(v0+v1)/2;H.add([(u,v,z) for u in(u0,u1) for v,z in((v0,e_),(v1,e_),(vm,r_))] if RU(k) else [(u,v,z) for v in(v0,v1) for u,z in((u0,e_),(u1,e_),(um,r_))],[(0,2,1),(5,3,4)] if RU(k) else [(0,1,2),(5,4,3)],tuple(wc),[(0,0,0)]*6,.3)
box((ck['宽'],ck['深'],ck['顶']-ev+.4),(ck['u'],ck['v'],(ck['顶']+ev-.4)/2),col=np.mean(STO,0),bev=0,kind=.2,va=0)
for k,f,(lo,hi),(c,sg),op,e_ in faces():
    for m,w,z,h,t in op:
        col=np.array(lin('7f93a4')) if t=='窗' else np.array(lin(hexc(E0['门颜色'])));p=c-sg*.03;box((w,.05,h) if f in'SN' else (.05,w,h),(m,p,z+h/2) if f in'SN' else (p,m,z+h/2),col=col,bev=0,kind=.6,va=0)
        a=[q for q in E0['窗'] if q['面']==f and q['中']==m and q.get('窗板')]
        if a and w<1.45:
            for s in(-1,1):box((w/2,.05,h),(m+s*w*.77,p-sg*.02,z+h/2),col=np.array(lin(hexc(a[0]['窗板']))),bev=0,kind=.6,va=0)
part('far',HX);rs(.01,'tile',rc);bpy.context.view_layer.update();fo=[o for o in sc.objects if o not in b4];fn=node('far',fo,HX);save(f'{XD}/far.glb',[fn]);print('远看',INFO['far']['三角'])
json.dump(PLC,open(f'{XD}/放哪里.json','w'),ensure_ascii=False,indent=1);json.dump(INFO,open(f'{XD}/info0.json','w'),ensure_ascii=False,indent=1)
json.dump({'编号':HID,'位置':BH['位置'],'院子海拔':CFG['院子海拔'],'后面地面':CFG.get('后面地面'),'门':[{'号':('M1' if a['面']=='S' else 'M2'),'中':a['中'],'面':a['面'],'洞宽':a['宽'],'洞高':a['高'],'扇高':round(a['扇']['ht'],3),'两截':bool(a['扇']['split'])} for a in E0['门']],'窗':E0['窗'],'灯':LAMPS,'台阶':CFG.get('台阶',{}),'东西':{k:[round(float(q),3) for q in v] for k,v in ITEMS.items()}},open(f'{XD}/尺寸.json','w'),ensure_ascii=False,indent=1)
print('总三角',sum(v['三角'] for k,v in INFO.items() if k!='far'))
