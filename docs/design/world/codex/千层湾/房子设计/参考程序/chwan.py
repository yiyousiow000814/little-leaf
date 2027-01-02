# 千层湾：照 spec.json 画每一栋的外观（放在 /tmp/t 旁边跑，CFG=/tmp/h/千层湾/chwan）
exec(open('/tmp/t/c_千层湾.py').read())
from fang import B,face_
from dao import stack,boards,win,boat
from gx import two,lam
import json as _j,sys as _s,os as _o
_old=HOUSE;SP=_j.load(open('/tmp/h/千层湾/spec.json'));SP.update(_j.load(open('/tmp/h/千层湾/公共/spec.json')) if _o.path.exists('/tmp/h/千层湾/公共/spec.json') else {});VWN=_s.argv[2] if len(_s.argv)>2 else '';DONE=set()
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c and _o.path.exists(_c) else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);KIND[k_]=dict(sun=tuple(v_['sun']))
if VWN in KIND:A.update(KIND[VWN])
if VWN in CAMS:P['rel']=1
if _o.environ.get('ORG'):P['org']=tuple(float(q) for q in _o.environ['ORG'].split(','))
CLR=CAMS.get(VWN);DC={'#3f7fae':'dr0','#d1583f':'dr1','#e8ab3e':'dr2','#3f9a8c':'dr3','#e9e2d0':'dr4'}
SK=[a for r in _j.load(open(_o.environ['HP']+'/skip.json')) for a in [r]] if _o.path.exists(_o.environ.get('HP','')+'/skip.json') else []
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx);hd=math.hypot(q['w'],q['d'])/2
        if -hd-2<p<n-5 and o<hd*.8+max(p,0)*.75:return
    s=SP.get(i)
    if s is None or '每层' not in s['外观']['屋顶']:return None if int(i) in SK else _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
def stair_window(*a):pass
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;X=s['外观'];Rf=X['屋顶'];W,Dp=s['宽'],s['深'];hw=W/2;NI=E['NIGHT'];z0=s['位置']['一楼地板海拔'];f=E['Fr'](x,y,a,z0+.02);D=E['dc'](x,y);near=D<48;mid=D<175;R=random.Random(s['编号']);lit=lambda p:R.random()<p
    BT=X.get('水道');top=Rf['檐口'];dc=DC.get(X['门颜色'],'dr0');cl='cla' if X['墙料']=='#efdfc0' else 'clb';em='没有人住' in X.get('坏掉的地方','');n=len(Rf['每层']);sd=s['编号']*7
    PF={'S':lambda t,o:(t,o),'N':lambda t,o:(t,-Dp-o),'W':lambda t,o:(-hw-o,-t),'E':lambda t,o:(hw+o,-t)};RG={'S':(-hw,hw),'N':(-hw,hw),'W':(0,Dp),'E':(0,Dp)}
    c=f(0,-Dp/2,0);g=E['Fr'](c[0],c[1],a+(math.pi if BT else 0),z0+.02);Eg=E
    if em:Eg=dict(E);Eg['face']=lambda m,*q,**k:E['face']('sw0' if m in('sw1','sw2','sw3') else m,*q,**k);Eg['cyl']=lambda m,*q,**k:E['cyl']('sw0' if m in('sw2','sw3') else m,*q,**k);Eg['ball']=lambda m,*q,**k:E['ball']('sw0' if m in('sw2','sw3') else m,*q,**k)
    sw=Rf.get('层间小窗');stack(Eg,g,W,Dp,top,n,sd,Rf['出檐'],near,mid,.34,Rf.get('坡') or (.98 if BT else 1.0)+(.1 if BT else .09)*max(0,n-3),((1,sw['中']),) if sw and D<240 else ())
    if em and mid:
        zz=top+1.15;[E['ball']('grf',g(R.uniform(-hw*.7,hw*.7),R.uniform(.2,Dp/2),zz-.3+R.uniform(-.3,.3)),R.uniform(.25,.5),.45,8) for _ in range(16)];anime.blades('lgb',[g(R.uniform(-hw*.8,hw*.8),Dp/2*R.uniform(.35,1.0),top+R.uniform(.45,1.3)) for _ in range(900)],.4,.03,.6,4)
        [f.cyl('wl2',(u,.25,top+.95-abs(u)*.1),(u*.6,-1.9,top+1.5),.05,5) for u in(-.9,-.45,0,.45,.9)];g.ball('dark',(0,Dp/2-1.0,top+1.05),.95,.35,12)
    def porch(r,e,m_,ps,j):
        h=E['Fr'](*f((r[0]+r[2])/2,-(r[1]+r[3])/2,0)[:2],a,z0+.02);stack(E,h,r[2]-r[0],r[3]-r[1],e,m_,s['编号']+j,.35,near,mid,.28,.8);f.box('bal',r[0]-.1,-r[3]-.1,-2,r[2]+.1,-r[1]+.1,0);[f.cyl('wl0',(u,-v,-.1),(u,-v,e+.15),.09,8) for u,v in ps]
    for j,q in enumerate(X.get('门廊',[])):'柱' in q and porch(q['范围'],q['檐口'],len(q['每层']),q['柱'],j)
    if X.get('柱子') and isinstance(X['柱子'],dict):
        f.box('bal',-hw,-Dp,-1.5,hw,0,0);[f.cyl('wl0',(u,-v,0),(u,-v,top+.3),.1,8) for u,v in X['柱子']['位置']];[f.box('wl0',-hw,-v-.06,top-.05,hw,-v+.06,top+.12) for v in {q[1] for q in X['柱子']['位置']}]
        for g_ in s['里面'][0]['房间'][0]['家具']:
            r=g_['范围'];h=g_['高']
            if '凳' in g_['东西']:f.box('wl1',r[0],-r[3],h-.06,r[2],-r[1],h);[f.box('wl0',u,-r[3]+.05,0,u+.07,-r[1]-.05,h-.06) for u in(r[0]+.15,r[2]-.22)]
            else:f.box('wl0',r[0],-r[3],.7,r[2],-r[1],h);f.box('paper',r[0]+.1,-r[3]-.01,.8,r[2]-.1,-r[1]+.01,h-.1);[f.box('wl0',u,-r[3],0,u+.08,-r[1],h) for u in(r[0],r[2]-.08)]
        return
    # 墙
    for k in range(s['层数']):
        L=X['层'][k];z,h=L['底'],L['高'];z1=z+h+(.25 if k==s['层数']-1 else 0)
        if BT and k==0:
            q=BT['范围'];ws=-z0;st=q[1]
            f.box('bal',-hw,-st,ws-2.4,hw,0,0);px=(-hw,q[0]) if BT['平台在']=='左' else (q[2],hw);f.box('bal',px[0],-Dp,ws-2.4,px[1],-st,0);[f.box('bal',e*hw-(.0 if e<0 else .3),-Dp,ws-2.4,e*hw+(.3 if e<0 else 0),-st,ws+1.25) for e in(-1,1)]
            G=BT['石阶'];[f.box('sto' if 0 else 'bal',q[0],-(st+(j+1)*G['踏面']),ws-2,q[2],-(st+j*G['踏面']),-(j+1)*G['每级高']) for j in range(G['级数'])] if mid else 0
            [f.box('tar',e*hw-(.0 if e<0 else .16),-Dp,-.02,e*hw+(.16 if e<0 else 0),0,z1) for e in(-1,1)];f.box('tar',-hw,-.15,0,hw,0,z1);f.box('dark',-hw+.2,-st+.02,.0,hw-.2,-st+.08,z1-.1);f.box('wl0',-hw,-Dp,z1-.2,hw,-Dp+.2,z1);f.box('wl2',-hw+.1,-Dp+.2,z1-.14,hw-.1,-.2,z1-.05)
            [f.cyl('wl0',(u,-Dp+.14,ws-3),(u,-Dp+.14,z1),.14,9) for u in([-hw+.14,hw-.14]+([(q[0] if BT['平台在']=='左' else q[2])] if W>9.2 else []))]
            if mid:
                b0=next(m for m in s['里面'][0]['房间'] if m['类']=='bath')['范围'];f.box(cl,b0[0]-.05,-Dp+.02,0,b0[2]+.05,-Dp+.12,z1-.2)
                for m in s['里面'][0]['房间']:
                    if m['类']!='boat':continue
                    for w in m['家具']:
                        r=w['范围'];h_=w['高']
                        if '架' in w['东西'] or '桨' in w['东西']:[f.cyl('bam',(p,-(r[1]+r[3])/2,0),(p,-(r[1]+r[3])/2,h_),.03,5) for p in(r[0]+.1,r[2]-.1)];f.cyl('bam',(r[0],-(r[1]+r[3])/2,h_-.1),(r[2],-(r[1]+r[3])/2,h_-.1),.025,5);[f.box('pl' if '鱿鱼' in w['东西'] else 'nb0',r[0]+.2+j*.25,-(r[1]+r[3])/2,h_-.45,r[0]+.34+j*.25,-(r[1]+r[3])/2+.01,h_-.12) for j in range(int((r[2]-r[0]-.3)/.25))]
                        else:f.box('wl1',r[0]+.05,-r[3]+.05,0,r[2]-.05,-r[1]-.05,h_*.8)
            o=X.get('船')
            if o:boat(E,f,o['中'][0],-o['中'][1],ws+.05,o['长'],dc,D=D)
            f.cyl('gloP' if NI else 'paper',((q[0]+q[2])/2,-Dp+1.2,z1-.75),((q[0]+q[2])/2,-Dp+1.2,z1-.35),.15,10,.18);NI and lam(E,f,((q[0]+q[2])/2,-Dp+.6,z1-.7),60,near=110)
            continue
        f.box(cl,-hw,-Dp,z,hw,0,z1)
        if not BT:f.box('bal',-hw-.1,-Dp-.1,-3,hw+.1,.1,.4);
        else:f.box('wl0',-hw-.12,-Dp-.05,z-.18,hw+.12,.05,z+.04)
        if D>330:continue
        for F_ in 'SNWE':
            Pf=PF[F_];lo,hi=RG[F_];cut=sorted([(d['中']-d['宽']/2-.1,d['中']+d['宽']/2+.1) for d in X['门'] if d['面']==F_ and d['层']==k+1 and not d.get('块')]+[(w['中']-w['宽']/2-.1,w['中']+w['宽']/2+.1) for w in X['窗'] if w['面']==F_ and w['层']==k+1 and w['底']<.3 and not w.get('块')]);u=lo+.1;t0,t1=((.35,1.35 if F_!='S' else 1.12) if not BT else (.0,.75))
            for c0,c1 in cut+[(hi-.1,hi)]:
                if c0>u+.05 and mid:boards(f,Pf,'tar',u,c0,z+t0,z+t1,near)
                u=c1
            PS=[lo+.1,hi-.1];nn=max(1,round((hi-lo)/2.6))
            for i in range(1,nn):
                t=lo+(hi-lo)*i/nn
                if all(not(c0-.08<t<c1+.08) for c0,c1 in cut) and all(abs(w['中']-t)>w['宽']/2+.18 for w in X['窗'] if w['面']==F_ and w['层']==k+1):PS.append(t)
            [B(f,Pf,'wl0',t-.09,0,z,t+.09,.1,z1) for t in PS];B(f,Pf,'wl0',lo,.0,z1-.32,hi,.09,z1-.18)
    if D>330:return
    for w in X['窗']:
        if w.get('块'):continue
        Pp=PF[w['面']];z=X['层'][w['层']-1]['底']+w['底'];t,q,h=w['中'],w['宽']/2,w['高']
        if w['式'].startswith('撑开'):
            B(f,Pp,'gloP' if NI else 'dark',t-q,.04,z,t+q,.08,z+h);B(f,Pp,'wl1',t-q-.05,.05,z-.08,t+q+.05,.6,z);p=lambda u,o,zz:(*Pp(u,o),zz);two(f,dc,[p(t-q,.1,z+h+.12),p(t+q,.1,z+h+.12),p(t+q,1.15,z+h-.2),p(t-q,1.15,z+h-.2)]);[f.cyl('bam',p(u,.55,z),p(u,1.1,z+h-.18),.025,4) for u in(t-q+.05,t+q-.05)]
            if near and s['用途']!='住家':
                for j in range(int((2*q-.2)/.42)):x_=t-q+.3+j*.42;f.cyl('bam',(*Pp(x_,.32),z),(*Pp(x_,.32),z+.1),.16,10,.19);[f.ball(['noW','th3','grf','dr1'][(j+sd)%4],(*Pp(x_+u,.32+v),z+.13),.07,.8,7) for u,v in((-.08,0),(.08,.03),(0,-.08))]
        elif '推门' in w['式']:B(f,Pp,'wl0',t-q-.08,.0,z,t+q+.08,.1,z+h+.08);B(f,Pp,'gloP' if NI else 'gls0',t-q,.05,z+.05,t+q,.12,z+h);[B(f,Pp,'wl0',t+e-.03,.12,z,t+e+.03,.15,z+h) for e in(-q,0,q)];B(f,Pp,'wl1',t-q,.12,z,t+q,.14,z+.7)
        else:win(f,Pp,t,2*q,z,h,E,near,lit(.7) and not em,dc if w.get('窗板') and not em else None);em and [B(f,Pp,'wl2',t-q-.1,.14,z+e,t+q+.1,.18,z+e+.16) for e in(.15,.55)]
    for d in X['门']:
        if '朝海' in d['种']:continue
        blk=d.get('块');Pp=PF[d['面']]
        if blk:r=s['旁边的块'][blk-1]['范围'];Pp={'S':lambda t,o:(t,-r[1]+o),'N':lambda t,o:(t,-r[3]-o),'W':lambda t,o:(r[0]-o,-t),'E':lambda t,o:(r[2]+o,-t)}[d['面']]
        t,q,h=d['中'],d['宽']/2,d['高'];sh=s['用途']!='住家' and d['面']=='S';B(f,Pp,'wl0',t-q-.1,.0,0,t+q+.1,.12,h+.12);B(f,Pp,'gloP' if NI and sh else 'dark',t-q,.05,.02,t+q,.13,h)
        if '开着' in d['种']:continue
        boards(f,lambda a_,o_:Pp(a_,o_+.1),dc if d['面']=='S' else 'wl1',t-q,t+(0 if sh else q),.02,h,near,.38)
        if not BT and d['面']=='S':f.box('bal',t-q-.25,0,-1,t+q+.25,.55,-.0 if s['位置']['门前台阶']==0 else .0)
        if X.get('门前路') and d['面']=='S':
            G=X['门前路'];[f.box('bal',t-.8,.6+j*G['每级深'],-2,t+.8,.6+(j+1)*G['每级深'],-(j+1)*G['每级高']) for j in range(G['级数'])];f.box('bal',t-.9,0,-1.5,t+.9,.6,0);continue
        if s['位置'].get('台阶走向') and d['面']=='S':
            e=-1 if '左' in s['位置']['台阶走向'] else 1;f.box('bal',t-.7,0,-2,t+.7,1.1,0);[f.box('bal',min(t+e*(.7+j*.3),t+e*(1+j*.3)),0,-2,max(t+e*(.7+j*.3),t+e*(1+j*.3)),1.1,-(j+1)*.17) for j in range(s['位置']['门前台阶'])];f.cyl('bam',(t+e*.7,1.05,.9),(t+e*(.7+.3*s['位置']['门前台阶']),1.05,.9-.17*s['位置']['门前台阶']),.03,5);continue
        for j in range(s['位置']['门前台阶'] if d['面']=='S' else 0):f.box('bal',t-q-.25,.55+j*.32,-2,t+q+.25,.55+(j+1)*.32,-(j+1)*.17)
    if BT and mid:
        b=X['阳台'];z=X['层'][1]['底'];f.box('wl1',-hw,-b['范围'][3],z-.1,hw,-Dp,z);m=max(2,round(W/2.7));v=-b['范围'][3]+.06
        for i in range(m+1):t=-hw+.08+(W-.16)*i/m;f.cyl('wl0',(t,v,z-.1),(t,v,top+.2),.06,6);f.cyl('wl0',(t,-Dp,z-.9),(t,v+.05,z-.1),.06,5)
        bk='竹栏杆断' in X.get('坏掉的地方','')
        for h in(.45,.9):
            if bk:f.cyl('bam',(-hw,v,z+h),(.4,v,z+h),.04,5);f.cyl('bam',(1.3,v,z+h),(hw,v,z+h),.04,5);f.cyl('pl',(.3,v,z+h),(1.4,v,z+h-.12),.018,4)
            else:f.cyl('bam',(-hw,v,z+h),(hw,v,z+h),.04,5)
        for j in range(4):
            u=-hw*.75+j*.8;k=b['晒的东西']
            if k=='衣服':two(f,['nb0','pl','dr1','paper'][j],[(u,v-.02,z+.92),(u+.62,v-.02,z+.92),(u+.6,v-.05,z+.25),(u+.02,v-.05,z+.3)])
            elif k=='一排鱿鱼':[f.box('pl',u+e,v-.03,z+.6,u+e+.16,v-.01,z+.88) for e in(0,.27,.54)]
            elif k=='稻穗':[f.cyl('sw3',(u+e,v-.02,z+.95),(u+e,v-.05,z+.35),.05,6,.14) for e in(0,.4)]
    if D<120:
        for q in X['门口的东西']:
            t=q['中'];w=q['宽']/2
            if '稻草' in q['东西']:[(f.cyl('sw3',(t-w+.2+j*.36,.5,0),(t-w+.25+j*.36,.2,1.05),.17,7,.1),f.cyl('sw2',(t-w+.25+j*.36,.22,.9),(t-w+.26+j*.36,.1,1.35),.07,7,.2)) for j in range(3)]
            elif '木桶' in q['东西']:f.cyl('wl1',(t,.5,0),(t,.5,.62),.32,12,.36);f.cyl('wtr' if near else 'gls0',(t,.5,.52),(t,.5,.54),.32,12)
            else:f.box('wl1',t-w,.3,.4,t+w,.7,.47);[f.box('wl0',t+e*w*.75-.04,.35,0,t+e*w*.75+.04,.65,.4) for e in(-1,1)]
        for q in X['檐下的灯']:
            t=q['中'];f.cyl('wl0',(t,0,q['底']+.45),(t,.45,q['底']+.45),.03,4);f.cyl('gloP' if NI else 'paper',(t,.42,q['底']),(t,.42,q['底']+q['高']),.13,10,.16);NI and lam(E,f,(t,.8,q['底']+.1),40)
        if X.get('招牌') and near:sign(f,X['招牌'],top)
    for k,b in zip(X['块屋顶'],[b for b in s['旁边的块']]):
        r=k['范围'];g=E['Fr'](*f((r[0]+r[2])/2,-(r[1]+r[3])/2,0)[:2],a,z0+.02);w,d=r[2]-r[0],r[3]-r[1];g.box('bal',-w/2-.05,-d/2-.05,-3,w/2+.05,d/2+.05,.35);g.box(cl,-w/2,-d/2,.3,w/2,d/2,2.4);stack(Eg,g,w,d,2.35,2,sd+1,.35,near,mid,.28) if min(w,d)>1.2 else g.box('sw2',-w/2-.2,-d/2-.2,2.3,w/2+.2,d/2+.2,2.6)
        if mid:
            for F_ in 'SNWE':q=face_(g,{'S':'f','N':'b','W':'l','E':'r'}[F_],w/2,d/2);boards(g,q,'tar',-(w if F_ in'SN' else d)/2+.05,(w if F_ in'SN' else d)/2-.05,.35,1.05,near)
            for q in X['窗']:
                if q.get('块') and s['旁边的块'][q['块']-1]['范围']==r:Pp={'S':lambda t,o:(t,-r[1]+o),'N':lambda t,o:(t,-r[3]-o),'W':lambda t,o:(r[0]-o,-t),'E':lambda t,o:(r[2]+o,-t)}[q['面']];win(f,Pp,q['中'],q['宽'],q['底'],q['高'],E,near,lit(.6),None)
def sign(f,q,top):
    t,z=q['中'],q['底']+.21;[f.cyl('wl0',(t+e*.14,.72,z+.16),(t+e*.14,.72,top),.008,4) for e in(-1,1)];m=DC.get(q['颜色'],'dr0');f.box('wl1',t-.26,.695,z-.2,t+.26,.745,z+.2);n=q['样子']
    for y in(.68,.76):
        L=lambda a,c,b,e,r=.018:f.cyl(m,(t+a,y,z+c),(t+b,y,z+e),r,6);dk=lambda a,c,r:f.cyl(m,(t+a,y-.006,z+c),(t+a,y+.006,z+c),r,16);pl=lambda *p:two(f,m,[(t+a,y,z+c) for a,c in p])
        if n=='鱼':[dk(-.08+k*.05,0,.075-.012*k) for k in range(4)];pl((.08,0),(.18,.08),(.18,-.08))
        elif n=='三角饭团':pl((-.14,-.11),(.14,-.11),(.03,.13),(-.03,.13))
        elif n=='斗笠':pl((-.18,-.05),(.18,-.05),(.01,.12),(-.01,.12))
        elif n=='鱿鱼':pl((-.06,-.03),(.06,-.03),(.06,.08),(-.06,.08));pl((-.11,.08),(.11,.08),(0,.16));[L(k*.03,-.03,k*.04,-.15,.009) for k in(-2,-1,0,1,2)]
        elif n=='酒葫芦':dk(0,-.06,.09);dk(0,.06,.055);L(0,.1,0,.15)
        elif n=='茶壶':dk(0,-.02,.09);L(.08,-.01,.15,.06);L(-.1,.05,-.14,0);L(-.05,.09,.05,.09)
        elif n=='绳圈':[L(.1*math.cos(k*.52),.1*math.sin(k*.52),.1*math.cos(k*.52+.52),.1*math.sin(k*.52+.52),.022) for k in range(12)]
        elif n=='篮子':pl((-.11,.0),(.11,.0),(.08,-.12),(-.08,-.12));[L(.1*math.cos(k),.1*math.sin(k),.1*math.cos(k+.52),.1*math.sin(k+.52),.012) for k in(0,.52,1.04,1.57,2.09,2.61)]
        elif n=='碗和筷':pl((-.13,.02),(.13,.02),(.07,-.1),(-.07,-.1));L(-.02,.03,.1,.14,.01);L(.02,.03,.14,.12,.01)
        elif n=='相机':pl((-.15,-.09),(.15,-.09),(.15,.07),(-.15,.07));pl((-.05,.07),(.05,.07),(.03,.12),(-.03,.12))
        elif n=='浪板':pl((-.14,-.12),(-.08,-.13),(.14,.12),(.08,.13))
        else:pl((-.1,-.13),(.1,-.13),(.03,0),(-.03,0));pl((-.03,0),(.03,0),(.09,.14),(-.09,.14))
_th=globals().get('things')
def things(E):
    for i_,s_ in SP.items():
        x_,y_=s_['位置']['门面正中']
        if i_ not in DONE and not CLR and E['dc'](x_-P['org'][0],y_-P['org'][1])<300:DONE.add(i_);draw(E,s_)
    if CLR:
        for i_ in map(str,CLR['keep']):
            if i_ in SP and i_ not in DONE:DONE.add(i_);draw(E,SP[i_])
    if VWN in CAMS and not CAMS[VWN].get('全'):gx.maptrees(E,200);return
    if _th:_th(E)
