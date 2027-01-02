# 鹿鸣原：照 spec.json 画每一栋的外观（放在 /tmp/t 旁边跑，CFG=/tmp/h/鹿鸣原/chlu）
exec(open('/tmp/t/c_鹿鸣原.py').read())
from fang import B,face_
import json as _j,sys as _s,os as _o,bisect
_old=HOUSE;SP=_j.load(open('/tmp/h/鹿鸣原/spec.json'));VWN=_s.argv[2] if len(_s.argv)>2 else '';DONE=set()
_c=_o.environ.get('CAMS');CAMS=_j.load(open(_c)) if _c and _o.path.exists(_c) else {}
for k_,v_ in CAMS.items():V[k_]=tuple(tuple(x) if isinstance(x,list) else x for x in v_['v']);KIND[k_]=dict(sun=tuple(v_['sun']))
if VWN in KIND:A.update(KIND[VWN])
if VWN in CAMS:P['rel']=1
if _o.environ.get('ORG'):P['org']=tuple(float(q) for q in _o.environ['ORG'].split(','))
CLR=CAMS.get(VWN);DC={'#6f8a4e':'dg0','#d98a4a':'dg1','#6f8fa3':'dg2'};_M=MATS
def MATS(E):
    _M(E);m=E['mat']
    for k,c in dict(dg0='#7d9a58',dg1='#dd9050',dg2='#7597ad',cla='#eadcc0').items():m(k,c,var=.05)
def HOUSE(E,q):
    i=str(q['id'])
    if CLR and int(i) not in CLR['keep']:
        c,t=CLR['v'][0],CLR['v'][1];n=math.hypot(t[0]-c[0],t[1]-c[1]);dx,dy=(t[0]-c[0])/n,(t[1]-c[1])/n;p,o=(q['x']-c[0])*dx+(q['y']-c[1])*dy,abs((q['x']-c[0])*dy-(q['y']-c[1])*dx);hd=math.hypot(q['w'],q['d'])/2
        if -hd-2<p<n-5 and o<hd*.8+max(p,0)*.75:return
    s=SP.get(i)
    if s is None:return _old(E,q)
    if i in DONE:return
    DONE.add(i);draw(E,s)
def draw(E,s):
    ox,oy=P['org'];x,y=s['位置']['门面正中'];rx,ry=s['位置']['往右'];a=math.atan2(ry,rx);x-=ox;y-=oy;X=s['外观'];Rf=X['屋顶'];W,d0=s['宽'],Rf['占地深'];hw=W/2;NI=E['NIGHT'];f0=E['Fr'](x,y,a,s['位置']['一楼地板海拔']+.03);f=f0
    D=E['dc'](x,y);near=D<48;mid=D<170;R=random.Random(s['编号']);lit=lambda p:R.random()<p;T=Rf['高度表'];U,V,G=T['u'],T['v'],T['高']
    def Z(u,v):
        i=max(0,min(len(U)-2,bisect.bisect(U,u)-1));j=max(0,min(len(V)-2,bisect.bisect(V,v)-1));p=max(0,min(1,(u-U[i])/(U[i+1]-U[i])));q=max(0,min(1,(v-V[j])/(V[j+1]-V[j])));return(G[j][i]*(1-p)+G[j][i+1]*p)*(1-q)+(G[j+1][i]*(1-p)+G[j+1][i+1]*p)*q
    F=lambda u,v,z:f(u,-v,z)
    for j in range(len(V)-1):
        for i in range(len(U)-1):
            a_,b_,c,e=U[i],U[i+1],V[j],V[j+1];E['face']('grf',[F(a_,c,G[j][i]),F(b_,c,G[j][i+1]),F(b_,e,G[j+1][i+1]),F(a_,e,G[j+1][i])],None,True)
            if j==0:
                q0,q1=G[0][i],G[0][i+1];two(f,'grd',[(a_,-c+.02,q0+.02),(b_,-c+.02,q1+.02),(b_,-c+.02,q1-.2),(a_,-c+.02,q0-.2)]);two(f,'wl0',[(a_,-c,q0-.2),(b_,-c,q1-.2),(b_,-c,q1-.46),(a_,-c,q0-.46)]);two(f,'wl1',[(a_,-c,q0-.3),(b_,-c,q1-.3),(b_,-.1,Z(b_,.1)-.3),(a_,-.1,Z(a_,.1)-.3)])
    VV=[v for v in V if v>0]+[d0]
    BD=[[-hw,0,hw,s['深']]]
    for e in(-1,1):
        for c,g in zip([0]+VV,VV):
            if g>c:two(f,'sa0',[(e*hw,-c,-2.5),(e*hw,-g,-2.5),(e*hw,-g,Z(e*hw,g)-.02),(e*hw,-c,Z(e*hw,c)-.02)])
    if mid:
        q=np.random.RandomState(s['编号']);dn=26 if near else 5;m=int(W*(d0+1.1)*dn);u=q.uniform(-hw,hw,m);v=q.uniform(-1.12,d0,m);sk=[w['范围'] for w in X['天窗']]+[[c['u']-.5,c['v']-.5,c['u']+.5,c['v']+.5] for c in X['烟囱']];ok=np.ones(m,bool)
        for r in sk:ok&=~((u>r[0]-.05)&(u<r[2]+.05)&(v>r[1]-.05)&(v<r[3]+.05))
        Q=[F(a_,b_,Z(a_,b_)-.03) for a_,b_ in zip(u[ok],v[ok])];anime.blades('lga',Q[::2],.34 if near else .42,.03 if near else .07,.4,s['编号']);anime.blades('lgb',Q[1::2],.3 if near else .4,.03 if near else .07,.4,s['编号']+1)
        e=q.uniform(-hw,hw,int(W*(30 if near else 8)));anime.blades('lgb',[F(a_,-1.15+q.uniform(0,.1),Z(a_,-1.15)-.28) for a_ in e],.42,.035 if near else .07,.6,s['编号']+2)
        for _ in range(int(W*d0*(.35 if near else .12))):a_,b_=R.uniform(-hw,hw),R.uniform(-.9,d0);E['ball'](R.choice(['fl_a','fl_a','fl_b','fl_c']),F(a_,b_,Z(a_,b_)+.33),.055 if near else .1,.7,6)
    if D>420:return
    for w in X['天窗']:
        a0,b0,a1,b1=w['范围'];t=w['顶'];z=lambda u,v:Z(u,v)-.1
        if mid:
            for p,r in(((a0,b0),(a1,b0)),((a1,b0),(a1,b1)),((a1,b1),(a0,b1)),((a0,b1),(a0,b0))):two(f,'wl0',[(p[0],-p[1],z(*p)),(r[0],-r[1],z(*r)),(r[0],-r[1],t+(.06 if r[1]==b0 else 0)),(p[0],-p[1],t+(.06 if p[1]==b0 else 0))])
            two(f,'gloP' if NI else 'gls0',[(a0,-b0,t+.06),(a1,-b0,t+.06),(a1,-b1,t),(a0,-b1,t)])
        if near:
            for k in range(14):
                g=math.tau*k/14;p=lambda g:((a0+a1)/2+(a1-a0+.7)/2*math.cos(g),(b0+b1)/2+(b1-b0+.7)/2*math.sin(g));c,e=p(g),p(g+math.tau/14);f.cyl('wl2',(c[0],-c[1],Z(*c)-.05),(c[0],-c[1],Z(*c)+.32),.022,4);[f.cyl('wl1',(c[0],-c[1],Z(*c)+h),(e[0],-e[1],Z(*e)+h),.018,4) for h in(.14,.27)]
    for c in X['烟囱']:u,v,w=c['u'],c['v'],c['宽']/2;f.box('sa0',u-w,-v-w,Z(u,v)-.5,u+w,-v+w,c['顶']-.12);mid and [f.box('sa0',u+q-.05,-v+r-.05,c['顶']-.12,u+q+.05,-v+r+.05,c['顶']) for q in(-.18,.18) for r in(-.18,.18)];f.box('sa1',u-w-.08,-v-w-.08,c['顶'],u+w+.08,-v+w+.08,c['顶']+.08)
    Pf=lambda t,o:(t,o);ED={'S':Pf,'N':lambda t,o:(t,-s['深']-o),'W':lambda t,o:(-hw-o,-t),'E':lambda t,o:(hw+o,-t)};zt=lambda t:Z(t,0)-.52
    n=max(4,round(W/1.4))
    for i in range(n):a_,b_=-hw+W*i/n,-hw+W*(i+1)/n;two(f,'cla',[(a_,-.06,0),(b_,-.06,0),(b_,-.06,Z(b_,0)-.2),(a_,-.06,Z(a_,0)-.2)])
    dS=[d for d in X['门'] if d['面']=='S'];cut=sorted((d['中']-d['宽']/2,d['中']+d['宽']/2) for d in dS);u=-hw
    for c,e in cut+[(hw,hw)]:c>u and B(f,Pf,'sa0',u,-.05,-1,c,.1,.55);u=e
    pw=X['檐下纸窗'];PS={-hw+.12,hw-.12}
    for d in dS:PS|={d['中']-d['宽']/2-.12,d['中']+d['宽']/2+.12}
    for w in X['窗']:
        if w['面']=='S':
            for t in(w['中']-w['宽']/2-.12,w['中']+w['宽']/2+.12):
                if all(abs(t-p)>.45 for p in PS):PS.add(t)
    for t in PS:f.cyl('wl0',(t,.06,-.3),(t,.06,zt(t)+.35),.105,9)
    B(f,Pf,'wl0',-hw,.02,2.2,hw,.13,2.32);paper(f,Pf,pw['从'],pw['到'],pw['底'],zt,NI,True,near) if mid else B(f,Pf,'gloP' if NI else 'pap',pw['从'],0,pw['底'],pw['到'],.04,zt(0))
    for w in X['窗']:
        Pp=ED[w['面']];t,q,z,h=w['中'],w['宽']/2,w['底'],w['高'];on=NI and lit(.75);B(f,Pp,'wl0',t-q-.07,0,z-.08,t+q+.07,.09,z+h+.08)
        if w['式'].startswith('店面'):B(f,Pp,'glsN' if NI else 'gls0',t-q,.05,z,t+q,.1,z+h);[B(f,Pp,'wl2',t-q+2*q*k/4-.02,.08,z,t-q+2*q*k/4+.02,.12,z+h) for k in range(5)]
        else:paper(f,lambda a_,o_:Pp(a_,o_+.06),t-q,t+q,z,lambda _t:z+h,NI,on,near,.3)
        if near and w['面']=='S' and s['用途'] not in('住家',None) or w['式'].startswith('店面') and near:
            B(f,Pp,'wl1',t-q-.05,.05,z-.1,t+q+.05,.5,z-.04)
            for j in range(int(2*q/.42)):
                x_=t-q+.25+j*.42;f.cyl(R.choice(['bk0','bk1']),(x_,.3,z-.04),(x_,.3,z+.08),.13,9,.16);[f.ball(R.choice(['fl_b','bun','bun','fl_c']),(x_+c,.3+e,z+.12),.065,.8,7) for c,e in((-.06,0),(.06,.03),(0,-.06))]
    for d in X['门']:
        Pp=ED[d['面']];t,q,h=d['中'],d['宽']/2,d['高'];cm=DC.get(X['门颜色'],'dg0');B(f,Pp,'wl0',t-q-.1,.0,0,t+q+.1,.08,h+.12)
        if X.get('门帘'):
            B(f,Pp,'glsN' if NI else 'dark',t-q,.05,.02,t+q,.09,h)
            for j in range(3):x_=t-q+.03+(2*q-.06)*j/3;B(f,Pp,cm,x_+.02,.12,X['门帘']['底'],x_+(2*q-.06)/3-.02,.15,h)
            f.cyl('wl2',(*Pp(t-q-.05,.135),h+.02),(*Pp(t+q+.05,.135),h+.02),.025,6)
        else:
            B(f,Pp,cm,t-q,.05,.02,t+q,.1,h);[B(f,Pp,'wl2',t-q+2*q*j/8-.018,.09,.02,t-q+2*q*j/8+.018,.13,h) for j in range(9)] if mid else 0;[B(f,Pp,'wl2',t-q,.09,z,t+q,.13,z+.05) for z in(.7,1.4)] if mid else 0;B(f,Pp,'wl0',t-.03,.09,.02,t+.03,.14,h)
    if D<120:
        for q in X['矮灯']:lu.low(E,f,q['中'],q['离墙'],near)
        for q in X['门口的东西']:
            t=q['中'];w=q['宽']/2;o=q['离墙']
            if '凳' in q['东西']:[f.box('sa0',t+e*w*.6-.14,o-.18,-.3,t+e*w*.6+.14,o+.18,.38) for e in(-1,1)];f.box('wl0',t-w,o-.21,.38,t+w,o+.21,.46)
            elif '水' in q['东西']:f.cyl('sa0',(t,o,-.3),(t,o,.42),.28,12,.35);f.cyl('wtr' if near else 'gls0',(t,o,.38),(t,o,.4),.28,12)
            else:f.box('wl1',t-w,o-.17,.12,t+w,o+.17,.38);[f.box('wl0',t+e*w*.7-.04,o-.2,-.2,t+e*w*.7+.04,o+.2,.2) for e in(-1,1)];anime.blades('lga',[f(t+R.uniform(-w,w)*.9,o+R.uniform(-.13,.13),.34) for _ in range(120)],.22,.02,.9,3)
        if X.get('招牌') and near:sign(f,X['招牌'],Z)
    if near and lit(.3) or VWN and CLR and lit(.5):a_=R.uniform(-.6,.6)*hw;b_=R.uniform(.5,d0*.5);all(not(r[0]-.8<a_<r[2]+.8 and r[1]-.8<b_<r[3]+.8) for r in [w['范围'] for w in X['天窗']]+[[c['u'],c['v'],c['u'],c['v']] for c in X['烟囱']]) and lu.deer(E,*F(a_,b_,Z(a_,b_)-.03),f.a+R.uniform(0,6),1,lit(.6),lit(.5))
    elif D<330 and lit(.16):a_=R.uniform(-.5,.5)*hw;b_=d0*R.uniform(.1,.6);lu.deer(E,*F(a_,b_,Z(a_,b_)-.03),f.a+R.uniform(0,6),1.0,lit(.6),lit(.4))
    for k in X['旁边的草坡']:r=k['范围'];g=E['Fr'](*f((r[0]+r[2])/2,-(r[1]+r[3])/2,0)[:2],a,s['位置']['一楼地板海拔']);lu.mound(E,g,r[2]-r[0],r[3]-r[1],k['前高'],k['后高'],s['编号'],.35,near,mid and D<90,s['编号'],True,.8)
    for k in X['块屋顶']:r=k['范围'];g=E['Fr'](*f((r[0]+r[2])/2,-(r[1]+r[3])/2,0)[:2],a,s['位置']['一楼地板海拔']);lu.mound(E,g,r[2]-r[0],r[3]-r[1],k['檐口'],2.6,s['编号'],.35,near,mid and D<90,s['编号'],True,.8)
def sign(f,q,Z):          # 檐下吊一块刻出样子的木片
    t,z=q['中'],q['底']+.21;top=Z(t,-1.1)-.45;[f.cyl('wl2',(t+e*.14,1.0,z+.18),(t+e*.14,1.0,top),.008,4) for e in(-1,1)];f.cyl('wl0',(t,.975,z),(t,1.025,z),.23,22);f.cyl(DC.get(q['颜色'],'dg0'),(t,.96,z),(t,1.04,z),.2,22);G='sa1';n=q['样子']
    for y in(.95,1.05):
        L_=lambda a,c,b,e,r=.018:f.cyl(G,(t+a,y,z+c),(t+b,y,z+e),r,6);dk=lambda a,c,r:f.cyl(G,(t+a,y-.006,z+c),(t+a,y+.006,z+c),r,16);pl=lambda *p:two(f,G,[(t+a,y,z+c) for a,c in p])
        if n=='圆饼':dk(0,0,.12)
        elif n=='蹄印点心':dk(-.05,0,.055);dk(.05,0,.055)
        elif n=='茶壶':dk(0,-.02,.09);L_(.08,-.01,.15,.06);L_(-.1,.05,-.14,0);L_(-.05,.09,.05,.09)
        elif n=='小布袋':pl((-.08,-.12),(.08,-.12),(.1,.06),(-.1,.06));L_(-.06,.1,.06,.1)
        elif n=='毡帽':pl((-.15,-.05),(.15,-.05),(.15,-.01),(-.15,-.01));pl((-.09,-.01),(.09,-.01),(.05,.11),(-.05,.11))
        elif n=='碗和筷':pl((-.13,.02),(.13,.02),(.07,-.1),(-.07,-.1));L_(-.02,.03,.1,.14,.01);L_(.02,.03,.14,.12,.01)
        elif n=='鹿角':[(L_(e*.02,-.12,e*.08,.02),L_(e*.08,.02,e*.06,.13),L_(e*.08,.02,e*.14,.09)) for e in(-1,1)]
        elif n=='三缕烟':[(L_(a,-.12,a+.03,-.02),L_(a+.03,-.02,a-.01,.06),L_(a-.01,.06,a+.02,.13)) for a in(-.08,0,.08)]
        elif n=='矮灯':pl((-.13,.02),(.13,.02),(.03,.11),(-.03,.11));L_(0,.02,0,-.13)
        elif n=='伞':pl((-.14,0),(.14,0),(.07,.1),(-.07,.1));L_(0,.1,0,-.12,.012)
        elif n=='叶子':pl((0,-.12),(.08,.0),(0,.13),(-.08,.0))
        elif n=='枕头和月亮':dk(.03,.05,.07);pl((-.13,-.11),(.13,-.11),(.13,-.05),(-.13,-.05))
        elif n=='篮子':pl((-.11,.0),(.11,.0),(.08,-.12),(-.08,-.12));[L_(.1*math.cos(k),.1*math.sin(k),.1*math.cos(k+.52),.1*math.sin(k+.52),.012) for k in(0,.52,1.04,1.57,2.09,2.61)]
        elif n in('毛笔','笛子'):L_(-.1,-.1,.1,.1,.02 if n=='毛笔' else .026)
        else:pl((-.1,-.1),(.1,-.1),(.1,.1),(-.1,.1))
from lu import paper
_th=things
def things(E):
    for i_,s_ in SP.items():
        x_,y_=s_['位置']['门面正中']
        if i_ not in DONE and not CLR and E['dc'](x_-P['org'][0],y_-P['org'][1])<300:DONE.add(i_);draw(E,s_)
    if VWN in CAMS:gx.maptrees(E,200);c=E['cam'];t=CLR['v'][1];meadow(E,t[0],t[1],26,26000,.3);return
    _th(E)
