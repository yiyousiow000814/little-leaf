# 灯河港：照 spec.json 画每一栋的外观（放在 /tmp/t 旁边跑，CFG=/tmp/h/灯河港/chg）
exec(open('/tmp/t/c_灯河港.py').read())
from fang import B,face_
import lan,gx as _gx,json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open('/tmp/h/灯河港/spec.json'));_p='/tmp/h/灯河港/公共/spec.json';SQ=_j.load(open(_p)) if _o.path.exists(_p) else {}
if SQ:_s.path.insert(0,'/tmp/h/灯河港');from gong import drawpub
VWN=_s.argv[2];_o.environ.get('ORG') and P.update(org=tuple(float(t) for t in _o.environ['ORG'].split(',')))
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);KIND[k_]=dict(sun=tuple(v_['sun']))
if VWN in KIND:A.update(KIND[VWN])
if VWN in CAMS:P['rel']=1
CLR=CAMS.get(VWN);DC={'#a8493c':'dr1','#3f6f7c':'dr0','#d9a441':'dr2'};HX=lan.HEX;WMC={'#e9e0d0':'bd0','#a9c0c4':'bd1','#d9b28c':'bd2','#c4cdb4':'bd3','#d08a74':'br0','#bb6e5e':'br1','#e0a88e':'br2','#a9786e':'br3','#f3e8d6':'lim','#a9bcc8':'blu'};AW={'#4f8fa6':'can1','#e9a13f':'can0','#d86a56':'can2'}
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx)
        hd=math.hypot(q['w'],q['d'])/2
        if -hd-2<p<n-5 and o<hd*.8+max(p,0)*.75:return
    s=SP.get(i)
    if s is None and i in SQ:
        if i in DONE:return
        DONE.add(i);return drawpub(E,SQ[i],P,dict(globals(),MATS=()))
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
DONE=set()
def draw(E,s):
    two=lan.two;ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;z0=s['位置']['一楼地板海拔'];X=s['外观'];W,Dp=s['宽'],s['深'];hw=W/2;NI=E['NIGHT'];f=E['Fr'](x,y,a,z0);D_=E['dc'](x,y);near=D_<60;mid=D_<180;R=random.Random(s['编号']);L=X['层'];T_=X['屋顶'];rm=T_['瓦'];H=T_['檐口'];r=T_['升高'];lit=lambda p:R.random()<p
    wm=next(k for c,k in WMC.items() if c in X['墙料']);bd=wm[:2]=='bd';st=L[0]['料'].startswith('压舱石');f.box('bal',-hw-.06,-Dp-.06,-4,hw+.06,.06,3.05 if st else .9);f.box(wm,-hw,-Dp,.9,hw,0,H);g=T_['脊']=='山墙朝街'
    fc=E['Fr'](*f(0,-Dp/2,0)[:2],a,z0);o,rk=T_['出檐'],T_['山墙出檐'];lan.gwall(fc,wm,W,Dp,H,g,r,not bd);lan.roof(fc,rm,W,Dp,H,g,r,o,rk,D_<300)
    zz=lambda u,v:H+.17+r*(1-(abs(u)/hw if g else abs(v-Dp/2)/(Dp/2)))
    for q in X['天窗']:
        if mid:
            a0,b0,a1,b1=q['范围'];C=[(u,-v,zz(u,v)) for u,v in((a0,b0),(a1,b0),(a1,b1),(a0,b1))];two(f,'glsN' if NI else 'gls0',C);[f.cyl('frm',p,q_,.07,4) for p,q_ in zip(C,C[1:]+C[:1])]
    for q in X['块屋顶']:
        u0,v0,u1,v1=q['范围'];f.box('bal',u0-.05,-v1-.05,-4,u1+.05,-v0+.05,.9);f.box(q['料'] if len(q['料'])<4 else wm,u0,-v1,.9,u1,-v0,q['檐口']);fb=E['Fr'](*f((u0+u1)/2,-(v0+v1)/2,0)[:2],a,z0);lan.gwall(fb,wm,u1-u0,v1-v0,q['檐口'],q['脊']=='v',q['升高'],False);lan.roof(fb,q['瓦'],u1-u0,v1-v0,q['檐口'],q['脊']=='v',q['升高'],.25,.1,mid)
    for c in X['烟囱']:
        u,v,t=c['u'],-c['v'],c['顶']-.5;f.box('br1',u-c['宽']/2,v-c['深']/2,H-1,u+c['宽']/2,v+c['深']/2,t-.12);f.box('st',u-c['宽']/2-.07,v-c['深']/2-.07,t-.12,u+c['宽']/2+.07,v+c['深']/2+.07,t);[f.cyl('pot',(u+k,v,t),(u+k,v,t+.5),.12,7) for k in(-.18,.18)]
    for q in X.get('灯窗',[]):
        c=HX.index(q['颜色']);fb,v=(f,q['中']) if q['面']=='正面' else (E['Fr'](*f(0,-Dp,0)[:2],a+math.pi,z0),-q['中']);fb=E['Fr'](*fb(v,0,0)[:2],a+(0 if q['面']=='正面' else math.pi),z0);lan.bay(E,fb,q['底'],0,c,NI,near,D_,q['大小'])
        if q.get('补过'):s_=q['大小'];two(fb,'glo2' if NI else 'cg2',[(-.85*s_,.0,q['底']),(-.53*s_,.6*s_,q['底']),(-.53*s_,.6*s_,q['底']+.85*s_),(-.85*s_,.0,q['底']+.85*s_)])
    BB=[[-hw,0,hw,Dp]]+[b['范围'] for b in s['旁边的块']];ED={'S':lambda b:(lambda t,o:(t,-b[1]+o)),'N':lambda b:(lambda t,o:(t,-b[3]-o)),'W':lambda b:(lambda t,o:(b[0]-o,-t)),'E':lambda b:(lambda t,o:(b[2]+o,-t))};Ps=ED['S'](BB[0])
    def arch(Pp,t,z,ww,hh,m,off=.05):    # 半圆拱
        rr=ww/2;zs=z+hh-.5;C=[(*Pp(t+rr*math.cos(k*math.pi/8),off),zs+.5*math.sin(k*math.pi/8)) for k in range(9)];two(f,m,C);return C
    for w in X['窗']:
        if w['式']=='灯窗':continue
        Pp=ED[w['面']](BB[w.get('块',0)]);z=L[w['层']-1]['底']+w['底'];t,ww,hh=w['中'],w['宽'],w['高']
        if not mid:B(f,Pp,'glsN' if NI and lit(.5) else 'gls0',t-ww/2,0,z,t+ww/2,.06,z+hh);continue
        if w['式'].startswith('店面'):
            m='glsN' if NI else 'dark';B(f,Pp,m,t-ww/2,.03,z,t+ww/2,.07,z+hh-.5);C=arch(Pp,t,z,ww,hh,m,.075);[f.cyl('st',p,q_,.11,5) for p,q_ in zip(C,C[1:])]
            for e in(-1,1):p=Pp(t+e*ww/2,.08);f.cyl('st',(*p,.05),(*p,z+hh-.5),.11,5)
            n=max(2,round(ww/.6))
            for k in range(1,n):u=t-ww/2+ww*k/n;h_=.5*math.sqrt(max(0,1-((u-t)/(ww/2))**2));p=Pp(u,.1);f.cyl('frm',(*p,z),(*p,z+hh-.5+h_),.045,4)
            f.cyl('frm',(*Pp(t-ww/2,.1),z+.9),(*Pp(t+ww/2,.1),z+.9),.05,4);B(f,Pp,DC.get(X['门颜色'],'dr0'),t-ww/2,.02,.08,t+ww/2,.1,z);B(f,Pp,'wood',t-ww/2,.0,z-.05,t+ww/2,.16,z)
        else:lan.win(f,Pp,t,z,ww,hh,NI,lit(.55),near)
    for d in X['门']:
        Pp=ED[d['面']](BB[d.get('块',0)]);t=d['中'];q=d['宽']/2;h=d['高'];front=d['面']=='S' and not d.get('块');cm=DC.get(X['门颜色'],'dr0') if front else 'woodd'
        if front and d['种'].startswith('店门'):
            m='glsN' if NI else 'gls0';B(f,Pp,'st',t-q-.16,0,0,t+q+.16,.05,h);B(f,Pp,cm,t-q,.04,0,t+q,.1,h);B(f,Pp,m,t-q+.14,.06,.8,t+q-.14,.12,h-.12);C=arch(Pp,t,h-.0,q*2,.5,m,.09);[f.cyl('st',p,q_,.11,5) for p,q_ in zip(C,C[1:])]
        else:
            B(f,Pp,'st',t-q-.17,0,0,t+q+.17,.08,h+(.55 if front else .15));B(f,Pp,cm,t-q,.06,0,t+q,.12,h)
            if front:B(f,Pp,'glsN' if NI else 'gls0',t-q,.06,h+.05,t+q,.12,h+.4)
        if front:
            f.cyl('brs',(*Pp(t+q-.12,.15),1.0),(*Pp(t+q-.12,.15),1.25),.03,5);n=s['位置']['门前台阶'];Q=X.get('门前路');rl=X.get('比路低',0)
            if Q:
                k=Q['级数'];hh_=Q['每级高']
                for j in range(k+1):y0=0 if j==0 else .6+(j-1)*Q['每级深'];y1=.6+j*Q['每级深'] if j else .6;f.box('bal',t-Q['宽']/2,y0,-j*hh_-.5,t+Q['宽']/2,y1,-j*hh_-.005)
            else:
                for j in range(n+1):f.box('bal',t-.9,0,-.18*(j+1)-(.8 if j==n else 0),t+.9,.6+.3*j,-.18*j-.005)
    if X.get('门灯') and mid:
        q=X['门灯'];t=q['中'];e=q['伸出'];z=q['高'];c=HX.index(q['颜色']);f.cyl('frm',(t,0,z),(t,e,z+.1),.03,4);f.cyl(('glo%d' if NI else 'cg%d')%c,(t,e,z-.35),(t,e,z),.13,8);f.cyl('cop',(t,e,z),(t,e,z+.15),.17,8,.02);NI and near and E['lamp'](f(t,e+.4,z-.3),34,HX[c],.3)
    if X.get('布棚') and mid:
        q=X['布棚'];K=AW.get(q['颜色'],'can0');u0,u1,o_=q['从'],q['到'],q['伸出'];hi,lo=q['墙上高'],q['外边高'];two(f,K,[(u0,.05,hi),(u1,.05,hi),(u1,o_,lo),(u0,o_,lo)]);two(f,K,[(u0,o_,lo),(u1,o_,lo),(u1,o_,lo-.22),(u0,o_,lo-.22)]);[f.cyl('frm',(u,.05,lo-.2),(u,o_,lo),.03,4) for u in(u0,u1)]
    if X.get('门口的木箱') and near:
        q=X['门口的木箱']
        for i in range(q['几只']):
            t=q['中']+(i-(q['几只']-1)/2)*.62;f.box('wood',t-.24,.12,-.1,t+.24,.57,.5);K=R.choice(['cg0','cg1','cg2','cg4','cg5','can0','can1','dr2']);[f.ball(('glo'+K[2] if NI and K[:2]=='cg' else K),(t+x_,.35,.6),.12,1.1,8) for x_ in(-.11,.11)]
    if X.get('吊梁') and D_<120:q=X['吊梁'];u,z,e=q['中'],q['底'],q['伸出'];f.box('woodd',u-.1,-.1,z,u+.1,e,z+q['粗']);f.cyl('frm',(u,e-.15,z),(u,e-.15,z-.55),.03,4);f.ball('frm',(u,e-.15,z-.6),.09,1,6)
    if X.get('招牌') and near:sign(f,Ps,X['招牌'],NI)
def sign(f,Pp,q,NI):         # 铁圈里用铅条和颜色玻璃拼的图
    two=lan.two;t=q['中'];Z=q['铁杆高']-.42;o1=q['伸出']-.33;c=HX.index(q['颜色']);n=q['样子'];f.cyl('frm',(*Pp(t,0),Z+.36),(*Pp(t,q['伸出']),Z+.36),.022,6);[f.cyl('frm',(*Pp(t,o1+k),Z+.36),(*Pp(t,o1+k),Z+.24),.012,4) for k in(-.12,.12)]
    pt=lambda y,z,e=0:(*Pp(t+e*.02,o1+y),Z+z);K=[pt(.28*math.cos(k*math.pi/12),.28*math.sin(k*math.pi/12)) for k in range(25)];[f.cyl('frm',a,b,.022,5) for a,b in zip(K,K[1:])];gl=('glo%d' if NI else 'cg%d')%c
    f.cyl(gl,(*Pp(t-.012,o1),Z),(*Pp(t+.012,o1),Z),.27,28);[f.cyl('frm',pt(.0,0),pt(.28*math.cos(k),.28*math.sin(k)),.007,4) for k in(.6,2.5,4.0,5.4)]
    for e in(-1,1):
        M='cr' if 0 else 'pl';pp=lambda y,z:(*Pp(t+e*.022,o1+y),Z+z);S_=lambda Q,m=M:two(f,m,[pp(*k) for k in Q]);L_=lambda y0,z0,y1,z1,r=.018,m='frm':f.cyl(m,pp(y0,z0),pp(y1,z1),r,6);dk=lambda y,z,r,m=M:f.cyl(m,(*Pp(t+e*.018,o1+y),Z+z),(*Pp(t+e*.028,o1+y),Z+z),r,18)
        ring=lambda y,z,r,m='frm',w=.014:[L_(y+r*math.cos(k*.524),z+r*math.sin(k*.524),y+r*math.cos((k+1)*.524),z+r*math.sin((k+1)*.524),w,m) for k in range(12)]
        if n=='锚':L_(0,-.14,0,.13,.026);ring(0,.16,.035);L_(-.08,.08,.08,.08,.02);[L_(.14*math.cos(k),-.02+.13*math.sin(k),.14*math.cos(k+.35),-.02+.13*math.sin(k+.35),.024) for k in(3.4,3.75,4.1,4.45,4.8,5.15,5.5)]
        elif '壶' in n or '杯' in n or '茶' in n:S_([(-.1,.07),(.1,.07),(.07,-.11),(-.07,-.11)]);ring(.12,.0,.045);L_(-.04,.1,-.02,.18,.01);L_(.04,.1,.06,.18,.01)
        elif '面包' in n or '麦' in n:[dk(k,.0,.075,'dr2') for k in(-.09,0,.09)];S_([(-.15,-.02),(.15,-.02),(.13,-.1),(-.13,-.1)],'dr2');[L_(k-.02,-.03,k+.03,.05,.008) for k in(-.09,0,.09)]
        elif '书' in n:S_([(-.17,.08),(0,.04),(0,-.12),(-.17,-.07)]);S_([(.17,.08),(0,.04),(0,-.12),(.17,-.07)]);L_(0,.05,0,-.12,.014)
        elif '花' in n:[dk(.085*math.cos(k*1.257),.03+.085*math.sin(k*1.257),.055) for k in range(5)];dk(0,.03,.04,'dr2');L_(0,-.06,0,-.2,.014)
        elif '帽' in n:S_([(-.18,-.05),(.18,-.05),(.18,-.085),(-.18,-.085)]);S_([(-.1,-.05),(.1,-.05),(.085,.12),(-.085,.12)]);S_([(-.1,-.045),(.1,-.045),(.097,-.0),(-.097,-.0)],'dr1')
        elif '钟' in n or '表' in n:dk(0,0,.15);L_(0,0,0,.11,.014);L_(0,0,.07,-.03,.014);ring(0,0,.15)
        elif '盒' in n or '音' in n:S_([(-.13,-.02),(.13,-.02),(.13,-.14),(-.13,-.14)]);S_([(-.13,0),(.13,0),(.1,.05),(-.16,.05)],'dr0');L_(.03,.06,.03,.19,.012);L_(.03,.19,.1,.16,.012);dk(.005,.06,.03,'frm')
        elif '钥匙' in n:ring(-.09,0,.055);L_(-.04,0,.16,0);L_(.15,0,.15,-.07);L_(.1,0,.1,-.06)
        elif '玻璃' in n or '灯' in n or '瓶' in n:S_([(-.075,-.13),(.075,-.13),(.075,.03),(-.075,.03)]);S_([(-.1,.03),(.1,.03),(.02,.13),(-.02,.13)],'cop');ring(0,.155,.028);L_(0,-.13,0,.03,.01)
        elif '药' in n or '研' in n:S_([(-.13,.03),(.13,.03),(.07,-.13),(-.07,-.13)]);L_(-.02,.0,.09,.17,.02)
        elif '线' in n or '毛' in n:dk(0,-.03,.12,'dr0');[L_(-.1,-.03+k,.1,-.0+k,.007) for k in(-.05,0,.05)];L_(-.15,.14,.04,.0,.012);L_(.15,.14,-.04,.0,.012)
        elif '鱼' in n:S_([(-.14,0),(-.02,.07),(.08,.0),(-.02,-.07)]);S_([(.06,0),(.16,.07),(.16,-.07)]);dk(-.09,.012,.012,'frm')
        elif '勺' in n or '碗' in n or '锅' in n or '盘' in n:S_([(-.15,.02),(.15,.02),(.09,-.12),(-.09,-.12)]);[L_(k,.06,k+.02,.15,.01) for k in(-.06,.0,.06)]
        elif '月' in n or '床' in n:dk(0,.03,.11);dk(.055,.06,.09,gl)
        elif '船' in n:S_([(-.16,-.04),(.16,-.04),(.1,-.13),(-.1,-.13)],'dr0');S_([(-.0,.16),(.12,-.01),(0,-.01)]);S_([(-.02,.12),(-.1,-.01),(-.02,-.01)]);L_(-.01,-.04,-.01,.18,.01)
        else:S_([(-.12,.06),(.12,.06),(.12,-.12),(-.12,-.12)]);L_(-.06,.06,0,.14,.014);L_(.06,.06,0,.14,.014)
_th=things
def things(E):
    for i_,s_ in SQ.items():
        x_,y_=s_['位置']['门面正中']
        if i_ not in DONE and E['dc'](x_-P['org'][0],y_-P['org'][1])<400:DONE.add(i_);drawpub(E,s_,P,dict(globals(),MATS=()))
    if VWN in CAMS:_gx.maptrees(E,200);return
    _th(E)
