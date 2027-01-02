# 绿洲车站洗手间（第三版）：进门先是一间洗手的小厅，后面三间隔间，最大那间轮椅进得去。由 oasst.py 在桥后面执行；地面高 UPY
from picto import icon,plate,roundel
_INN=INN;INN=mesh('inwc');WF=mesh('wcfine');WS=mesh('wcglow','paper');IH_2=IH_
KC.update(plas=col('#f6ecd6'));_B=UPY+.006;X0,X1,Z0,Z1,ZP,YC,YP=-39.20,-34.80,17.74,21.06,19.50,UPY+2.52,UPY+2.16;CW=col('#f8efdc');ENT,WIN_=-38.3,-35.7
XP=(-38.11,-37.02);CA=[(X0,-38.145),(-38.075,-37.055),(-36.985,X1)]
pS=lambda z,s=1:(lambda u,h,t:np.array([u,_B+h,z+s*t],float));pE=lambda x,s=1:(lambda u,h,t:np.array([x+s*t,_B+h,u],float))
def bejmat(m,put,u0,u1,h0,h1,w=.075,h=.15,cs=None):          # 竖着错开贴的亮面小砖
    cs=cs or [KC['teal'],KC['teal']*1.08,KC['teal']*.93,col('#79b8b2')];nu=max(1,round((u1-u0)/w));a=(u1-u0)/nu;fan(m,put,[(u0,h0),(u1,h0),(u1,h1),(u0,h1)],.004,KC['cream']*.95)
    for i in range(nu):
        y=h0-(h/2 if i%2 else 0)
        while y<h1-.004:
            p,q=max(y,h0),min(y+h,h1)
            if q-p>.012:fan(m,put,[(u0+a*i+.0022,p+.0022),(u0+a*(i+1)-.0022,p+.0022),(u0+a*(i+1)-.0022,q-.0022),(u0+a*i+.0022,q-.0022)],.0075,vary(cs[RW_.randint(len(cs))],.035),.35)
            y+=h
RW_=np.random.RandomState(7)
def wtile(put,u0,u1,top=1.16,band=True,cs=None):          # 墙砖：踢脚、竖砖、花砖带、收边
    if u1-u0<.06:return
    mould(WF,put,u0,u1,0.,SKIRT,KC['deep']);bejmat(WF,put,u0,u1,.110,top-.185,cs=cs);tband(WF,put,u0,u1,top-.185,.125,.008);mould(WF,put,u0,u1,top-.056,CAPM,KC['carv'],.85,.2)
def wallp(put,u0,u1,H=(),h1=2.52,nrm=None):          # 抹灰的墙面，洞是拱的
    p=bx_(u0,0,u1,h1)
    for c,w,y,sp in H:p=p.difference(archp(c,w,y,sp,None,32))
    slab(INN,p,put,-.012,0.,CW,nrm if nrm is not None else _O(put),0.)
RV=CW*.985
def reveal(put,c,w,y,sp,d):          # 洞边往墙里那一截
    d=.325 if y<1.2 and w>.8 else d;L=archl(c,w-.014,y,sp,0.,None,32)
    for a,b in zip(L,L[1:]):m_=np.array([c,min(sp,(a[1]+b[1])/2)]);INN.quad([put(*a,0),put(*b,0),put(*b,-d),put(*a,-d)],RV,.2,unit(put(*m_,0)-(put(*a,0)+put(*b,0))/2))
    for A_,B_ in((archl(c,w-.014,y,sp,0.,None,32),archl(c,w-.014,y,sp,.030,None,32)),):          # 面和雕边之间那 7 毫米的缝，用一圈同色的边盖住
        for a,b,p,q in zip(A_,A_[1:],B_,B_[1:]):INN.quad([put(*a,.010),put(*b,.010),put(*q,.010),put(*p,.010)],RV,.2,_O(put));INN.quad([put(*a,0),put(*b,0),put(*b,.010),put(*a,.010)],RV,.2,unit(put(c,min(sp,(a[1]+b[1])/2),0)-(put(*a,0)+put(*b,0))/2))
    y>.2 and INN.quad([put(c-w/2,y,0),put(c+w/2,y,0),put(c+w/2,y,-d),put(c-w/2,y,-d)],RV,.2,UP)
# 四面外墙的里面
HS=[(ENT,1.1,-.05,1.60),(WIN_,1.2,1.0,1.62)];HN=[(-38.67,.46,1.42,2.02),(-37.565,.46,1.42,2.02),(-35.7,.70,1.30,1.96)]
s_,n_,w_,e_=pS(Z1,-1),pS(Z0,1),pE(X0,1),pE(X1,-1);wallp(s_,X0,X1,HS);wallp(n_,X0,X1,HN);wallp(w_,Z0,Z1);wallp(e_,Z0,Z1)
for c,w,y,sp in HS:reveal(s_,c,w,y,sp,.10);trim(WF,s_,lambda e:archl(c,w,y,sp,e),.10,CW,.0,lip=(.012,.05))
for c,w,y,sp in HN:reveal(n_,c,w,y,sp,.10);trim(WF,n_,lambda e:archl(c,w,y,sp,e),.075,CW,.0,.011,.11,lip=(.012,.05));(mould(WF,n_,c-w/2-.10,c+w/2+.10,y-.045,CAPM,KC['carv'],.8,.2),fan(WF,n_,archl(c,w,y,sp),-.095,col('#eef1e6'),0.),starlat(DRL,n_,c-w/2+.02,c+w/2-.02,y+.02,sp,-.075,.145,IR,.015,.02),fret(DRL,n_,c,w/2,sp,-.075,IR,.45,7,.015,.02),bar(DRL,n_,(c-w/2,sp),(c+w/2,sp),.03,-.088,-.062,IR),bar(DRL,n_,(c-w/2,y+.015),(c+w/2,y+.015),.03,-.088,-.062,IR),[bar(DRL,n_,(c+q*(w/2-.012),y),(c+q*(w/2-.012),sp),.03,-.088,-.062,IR) for q in(-1,1)])
INN.quad([(X0,YC,Z0),(X1,YC,Z0),(X1,YC,Z1),(X0,YC,Z1)],CEI,.2,-UP);[mould(WF,p,a,b,2.52-.100,CORN,CW,.8,.2) for p,a,b in((s_,X0,X1),(n_,X0,X1),(w_,Z0,Z1),(e_,Z0,Z1))]
for i in range(7):          # 天花上开着一颗颗星星，光从那里进来（像老澡堂的屋顶）
    for j in range(2 if i%2==0 else 1):
        x=X0+.55+.55*i;z=20.28+(.33*(1 if j else -1) if i%2==0 else 0)
        if abs(x+37.0)<.1 and i%2==0:continue
        cp=lambda u,h,t:np.array([x+u,YC-t,z+h],float);r=.105 if i%2==0 else .135;fan(WS,cp,st8(0,0,r),.003,col('#fff3cf'),0.,(0,0));S=[(a*1.0,b) for a,b in st8(0,0,r+.010)];WF.tube([cp(*q,.002) for q in S+S[:1]],.011,KC['teal'],0.,5,False)
# 地
octfloor(IF,X0,X1,Z0,ZP,_B,.24);r=fborder(IF,X0,X1,ZP+.04,Z1,_B);octfloor(IF,*r,_B,.25);medal(IF,(X0+X1)/2+.0,(ZP+.04+Z1)/2,.42,_B)
IF.box((1.1,.02,.42),(ENT,UPY-.004,Z1+.20),vary(lkit.STONE,.02),.2,.004)
# 小厅的墙砖
tp=1.16
for a,b in((X0,ENT-.55-.10),(ENT+.55+.10,X1)):
    if a>ENT and b>WIN_:wtile(s_,a,b,.96)
    else:wtile(s_,a,b,tp if a<ENT else .96)
wtile(w_,ZP+.04,Z1,.96);bejmat(WF,e_,ZP+.04,Z1,.82,2.06);mould(WF,e_,ZP+.04,Z1,2.075,CAPM,KC['carv'],.85,.2);tband(WF,e_,ZP+.04,Z1,1.955,.115,.008);wtile(e_,ZP+.04,Z1,.96) if 0 else (mould(WF,e_,ZP+.04,Z1,0.,SKIRT,KC['deep']),bejmat(WF,e_,ZP+.04,Z1,.110,.82))
# 隔间：砖墙到 1.16，上面抹灰，顶上一条木头；门是蓝绿的木门，上半截星星木格透气
DRS=[(-38.672,.66),(-37.565,.66),(-36.42,.92)];zf,zb=ZP+.04,ZP-.04;pF,pB=pS(zf,1),pS(zb,-1);HD=1.98
def lineh(put,a,b):          # 隔墙的一面
    INN.quad([put(a,0,0),put(b,0,0),put(b,2.13,0),put(a,2.13,0)],CW,.2,_O(put));wtile(put,a,b,1.16)
ed=[X0]+[v for c,w in DRS for v in(c-w/2-.05,c+w/2+.05)]+[X1]
for a,b in zip(ed[::2],ed[1::2]):
    INN.quad([pF(a,0,0),pF(b,0,0),pF(b,2.13,0),pF(a,2.13,0)],CW,.2,(0,0,1));INN.quad([pB(a,0,0),pB(b,0,0),pB(b,2.13,0),pB(a,2.13,0)],CW,.2,(0,0,-1));b-a>.07 and (wtile(pF,a,b,1.16),wtile(pB,a,b,1.16,cs=[KC['cream'],KC['cream']*.97,KC['cream']*1.02]))
for c,w in DRS:
    INN.quad([pF(c-w/2-.05,HD+.05,0),pF(c+w/2+.05,HD+.05,0),pF(c+w/2+.05,2.13,0),pF(c-w/2-.05,2.13,0)],CW,.2,(0,0,1));INN.quad([pB(c-w/2-.05,HD+.05,0),pB(c+w/2+.05,HD+.05,0),pB(c+w/2+.05,2.13,0),pB(c-w/2-.05,2.13,0)],CW,.2,(0,0,-1))
    for q in(-1,1):IH_.box((.05,HD+.05,.11),(c+q*(w/2+.025),_B+(HD+.05)/2,ZP),OW,1.,.008)          # 门框
    IH_.box((w+.10,.05,.11),(c,_B+HD+.025,ZP),OW,1.,.008)
IH_.box((X1-X0-.01,.045,.13),((X0+X1)/2,_B+2.15,ZP),OW,1.,.010)
for x in XP:
    IH_.box((.10,.045,ZP-.06-Z0),(x,_B+2.15,(Z0+ZP-.06)/2),OW,1.,.010)
    for s in(-1,1):
        p=pE(x+s*.035,s);INN.quad([p(Z0,0,0),p(zb,0,0),p(zb,2.13,0),p(Z0,2.13,0)],CW,.2,(s,0,0));wtile(p,Z0,zb,1.16,cs=[KC['cream'],KC['cream']*.97,KC['cream']*1.02])
WHT=[KC['cream'],KC['cream']*.97,KC['cream']*1.02];wtile(w_,Z0,zb,1.16,cs=WHT);wtile(e_,Z0,zb,1.16,cs=WHT)
def wcdoor(c,w,z,ic=('man','woman'),free=True,rail=False):          # 一扇隔间门，两面都做
    L,c0=w-.012,c;h0,h1=.03 if rail else .10,HD-.01;T=.020
    for s in(-1,1):
        p=pS(z+s*0.,s);bx=lambda a,b,y0,y1,t0,t1,cc=IR,k=0.,b_=.005:DRL.box((abs(b-a),y1-y0,t1-t0),p((a+b)/2,(y0+y1)/2,(t0+t1)/2),cc,k,b_)
        for q in(-1,1):bx(c0+q*(L/2-.045)-.045,c0+q*(L/2-.045)+.045,h0,h1,0,T)
        for a,b in((h0,h0+.14),(.96,1.05),(h1-.09,h1)):bx(c0-L/2+.09,c0+L/2-.09,a,b,0,T)
        bx(c0-L/2+.088,c0+L/2-.088,h0+.138,.962,0,.008,IR*.95);bx(c0-L/2+.13,c0+L/2-.13,h0+.185,.915,.006,.015,IR*1.06,0.,.006);u=c0+(L/2-.045)*(1 if not rail else -1)
        st=starlat(DRL,p,c0-L/2+.09,c0+L/2-.09,1.05,h1-.09,.004,.155 if not rail else .187,IR*1.12,.014,.010) if s>0 else None
        bx(u-.028,u+.028,.90,1.08,T,T+.006,COP,0.,.003);DRL.tube([p(u,.985,T),p(u,.985,T+.045),p(u-.11*(1 if not rail else -1),.985,T+.045)],.0085,COP,0.,8) if not rail else DRL.tube([p(u,.78,T),p(u,.78,T+.05),p(u,1.16,T+.05),p(u,1.16,T)],.011,COP,0.,8)
        bx(u-.016,u+.016,1.035,1.060,T+.004,T+.0075,col('#8fc98a') if free else CORL,0.,0.)
    fb=pS(z,1);DRL.quad([fb(c0-L/2+.08,1.04,-.006),fb(c0+L/2-.08,1.04,-.006),fb(c0+L/2-.08,h1-.08,-.006),fb(c0-L/2+.08,h1-.08,-.006)],col('#e9dcc0'),0.,(0,0,1));DRL.quad([fb(c0-L/2+.08,1.04,-.008),fb(c0+L/2-.08,1.04,-.008),fb(c0+L/2-.08,h1-.08,-.008),fb(c0-L/2+.08,h1-.08,-.008)],col('#e9dcc0'),0.,(0,0,-1))
wcdoor(*DRS[0],ZP);wcdoor(*DRS[1],ZP)
wcdoor(DRS[2][0]+.96,.98,ZP+.085,rail=True);IH_.box((2.02,.045,.03),(DRS[2][0]+.50,_B+HD+.035,ZP+.075),COP,0.,.006)          # 大间的推拉门，推开在一边
plate(Loc((-36.42,_B+2.0+.0,ZP+.115) if 0 else (-36.915-.0,_B+1.42,zf+.0),0,IH_),.0001,.0001,[],IR) if 0 else None
# 马桶
def wcpan(tx,a,b,acc=0):          # a..b 是这间的左右；后面半高台子藏水箱
    f=Loc((tx,_B,Z0),0,IH_);q=pS(Z0+.17,1);f.bx(a-tx+.004,b-tx-.004,0,1.10,.0,.165,CW,.2,.006,0);bejmat(WF,q,a+.002,b-.002,.110,.965,cs=WHT);mould(WF,q,a,b,0.,SKIRT,KC['deep'],.8);tband(WF,q,a+.002,b-.002,.970,.115,.006);f.bx(a-tx+.004,b-tx-.004,1.095,1.13,.0,.20,OW,1.,.010,0)
    f.lt([(0,0),(.125,0),(.135,.02),(.13,.10),(.15,.24),(.19,.34),(.20,.385),(.185,.395),(0,.395)],0,0,.47,WHITE,0.,32);f.bx(-.145,.145,.06,.39,.17,.47,WHITE,0.,.04);f.lt([(0,.395),(.198,.395),(.205,.405),(.205,.418),(.195,.43),(0,.434)],0,0,.465,WHITE*.985,0.,32);f.bx(-.17,.17,.40,.435,.20,.43,WHITE*.985,0.,.014)
    f.bx(-.10,.10,.80,.90,.17,.184,COP,0.,.006);[f.bx(u-.032,u+.032,.818,.882,.182,.189,COP*1.10,0.,.006) for u in(-.045,.045)]
    s=-1;wl=a-tx if acc else a-tx;f.tb([(wl+.005,.70,.62),(wl+.075,.70,.62)],.008,COP,0.,6);f.tb([(wl+.05,.70,.56),(wl+.05,.70,.68)],.050,WHITE,0.,18);f.bx(wl+.0,wl+.10,.76,.768,.55,.69,COP,0.,.002)
    vase(f,(b-tx)*.55,1.13,.10,.72,[CORL,TEAL,SUNY][acc*2 if acc else(0 if tx<-38 else 1)])
    if acc:
        f.tb([(wl+.01,.72,.25),(wl+.085,.72,.27),(wl+.085,.72,.93),(wl+.01,.72,.95)],.017,MT_,0.,10);f.tb([(.36,.72,.17),(.36,.72,.84),(.36,.69,.87),(.36,.60,.87),(.36,.57,.84),(.36,.57,.17)],.017,MT_,0.,10);f.bx(.31,.41,.50,.79,.168,.180,MT_,0.,.004)
        f.tb([(.62,2.30,.175),(.62,.45,.175)],.0035,col('#d4574a'),0.,5);f.tb([(.58,.45,.175),(.66,.45,.175)],.010,col('#d4574a'),0.,8);f.lt([(0,0),(.018,.0),(.022,.03),(0,.04)],.62,.38,.175,col('#d4574a'),0.,10)          # 求助的红绳
    else:f.bx(b-tx-.13,b-tx-.02,.0,.02,.24,.35,COP,0.,.002);f.lt([(0,0),(.055,0),(.062,.20),(.050,.22),(.012,.23),(.012,.40),(0,.41)],b-tx-.11,.0,.30,IR,0.,16)
wcpan(-38.672,*CA[0]);wcpan(-37.565,*CA[1]);wcpan(-36.50,*CA[2],1)
for a,b in CA[:2]:          # 挂钩
    p=pB;x=b-.0
    for h in(1.55,):DRL.tube([pE(b,-1)(18.9,h,0),pE(b,-1)(18.9,h,.05),pE(b,-1)(18.9,h+.035,.055)],.008,COP,0.,8)
# 大间靠东墙：小洗手盆、镜子、换尿布的翻板、挂钩
f=Loc((X1,_B,18.32),0,IH_);f.A=np.array([[0,0,1.],[0,1,0],[-1.,0,0]]);f.bx(-.26,.26,.72,.78,.0,.36,CREAM,.2,.016,0);[IH_.quad([f.p(a,.7806,c_),f.p(a+.085,.7806,c_),f.p(a+.085,.7806,c_+.085),f.p(a,.7806,c_+.085)],CREAM,.2,UP) for a in np.linspace(-.255,.17,6) for c_ in(.01,.095,.18,.265)];f.lt([(0,0),(.11,0),(.155,.045),(.165,.085),(.155,.088),(.13,.045),(.09,.02),(0,.016)],0,.775,.19,WHITE,0.,32);f.tb([(0,.92,.0),(0,.92,.05),(0,.945,.085),(0,.945,.135),(0,.925,.145)],.011,COP,0.,10);f.tb([(0,.60,.18),(0,.73,.18)],.02,COP,0.,10);f.tb([(0,.61,.18),(0,.61,.0)],.014,COP,0.,10)
MIR=[]
def mirror(put,c,w,y,sp,th=.018,fr=None):          # 拱顶镜子：真的会照出屋里（build.gd 另外挂材质），外面雕花边
    mm=mesh('wcmirror','paint');L=archl(c,w,y,sp,0.,None,28);ctr=(c,(y+sp)/2);[mm.tri([put(*ctr,th),put(*a,th),put(*b,th)],_O(put),col('#cfe0e2'),_Z3,0.) for a,b in zip(L,L[1:]+L[:1])];trim(WF,put,lambda e:archl(c,w,y,sp,e),.062,COP*1.05,th-.010,.011,.085);WF.beam(put(c-w/2-.06,y-.012,th),put(c+w/2+.06,y-.012,th),.030,.024,COP*1.05,0.,.004,up=UP)
pe=lambda u,h,t:e_(u,h,t);mirror(pe,18.32,.42,1.22,1.72)
f=Loc((X1,_B,19.02),0,IH_);f.A=np.array([[0,0,1.],[0,1,0],[-1.,0,0]]);f.bx(-.30,.30,.92,1.62,.0,.10,CREAM,0.,.03,1);f.bx(-.285,.285,.94,1.60,.095,.108,CREAM*1.02,0.,.02,1);f.bx(-.07,.07,1.545,1.565,.105,.13,MT_,0.,.006);icon(f,'baby',0,1.27,.26,.1095,col('#2f6f7c'),CREAM)
# ---- 洗手台：靠东墙，石头台面，两个白盆，两面拱顶镜子，镜子中间和两边有灯
f=Loc((X1,_B,20.30),0,IH_);f.A=np.array([[0,0,1.],[0,1,0],[-1.,0,0]]);w=1.50;f.bx(-w/2,w/2,.79,.84,.008,.50,col('#f3e8d2'),.2,.012,0);[IH_.quad([f.p(a,.8406,c_),f.p(a+w/12,.8406,c_),f.p(a+w/12,.8406,c_+.12),f.p(a,.8406,c_+.12)],col('#f3e8d2'),.2,UP) for a in np.linspace(-w/2,w/2,13)[:-1] for c_ in(.01,.13,.25,.37)];pv=lambda u,h,t:f.p(u,h,.478+t);f.bx(-w/2,w/2,.64,.79,.42,.478,CW,.2,.004,0);tband(WF,pv,-w/2,w/2,.652,.125,.004);f.bx(-w/2,w/2,.30,.335,.03,.44,OW,1.,.010,0);[f.bx(q*w/2-(.05 if q>0 else 0),q*w/2+(.05 if q<0 else 0),.0,.79,.03,.44,OW,1.,.008) for q in(-1,1)]
for i,u in enumerate((-.36,.36)):
    f.lt([(0,0),(.12,0),(.175,.035),(.205,.085),(.210,.115),(.198,.118),(.175,.070),(.11,.028),(0,.022)],u,.838,.255,WHITE,0.,40);f.lt([(0,0),(.022,0),(.022,.003),(0,.004)],u,.861,.255,COP,0.,14);f.tb([(u,1.09,.008),(u,1.09,.07),(u,1.115,.11),(u,1.115,.20),(u,1.09,.215)],.0125,COP,0.,12);f.lt([(0,0),(.030,0),(.030,.008),(.014,.014),(0,.014)],0,0,0,COP,0.,8) if 0 else f.tb([(u,1.09,.008),(u,1.09,.018)],.030,COP,0.,16)
    mirror(pe,20.30+u,.48,1.24,1.60)
    for j in range(3):f.tb([(u*.5+.0+(j-1)*.125+(.17 if u>0 else -.17),.395+.0,.10),(u*.5+(j-1)*.125+(.17 if u>0 else -.17),.395,.40)],.055,[CRM,CUS[0],CRM][j],0.,14)          # 卷好的毛巾
f.lt([(0,0),(.034,0),(.034,.11),(.014,.125),(.014,.15),(0,.15)],0,.84,.16,KC['clay'],0.,18);f.tb([(0,.985,.16),(0,.99,.215)],.007,COP,0.,6);vase(f,-.66,.84,.14,.72,TEAL);f.lt([(0,0),(.03,0),(.034,.05),(.030,.06),(0,.06)],.66,.84,.14,CREAM,0.,14)
def sconce(put,u,h,mg,s=1.,mt=None):          # 墙灯：铜座，弯臂，小玻璃球外面三道铜圈
    mt=mt or IH_;mt.tube([put(u,h-.02,.004),put(u,h-.02,.016)],.040*s,COP,0.,18);mt.tube([put(u,h-.02,.012),put(u,h-.03,.06*s),put(u,h-.005,.095*s),put(u,h+.02,.10*s)],.0075*s,COP,0.,8);c=put(u,h+.085*s,.10*s);mg.lathe([(.062*s*math.sin(t),-.062*s*math.cos(t)) for t in np.linspace(0,PI,11)],c,col('#ffe2a8'),0.,18);mt.lathe([(.0,-.072*s),(.030*s,-.066*s),(.040*s,-.050*s),(.0,-.056*s)],c,COP,0.,14);[mt.tube([c+np.array([math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b)])*.066*s for a in np.linspace(.0,PI-.5,9)],.0035*s,COP,0.,4,False) for b in np.arange(6)*PI/3]
for u in(19.66,20.94):sconce(pe,u,1.62,WS)
sconce(pe,20.30,1.62,WS)
# 小厅南墙：烘手机、纸巾和垃圾桶（两个洞中间）、挂钩
f=Loc((-37.02,_B,Z1),180,IH_);f.bx(-.40,-.10,1.02,1.36,.012,.17,CREAM,0.,.045);f.bx(-.36,-.14,1.012,1.03,.04,.14,SC_,0.,.004);f.bx(-.30,-.20,1.27,1.285,.166,.172,col('#8fd0cb'),0.,0.)
f.bx(.12,.42,.10,1.36,.0,.10,CREAM*.99,0.,.014);f.bx(.15,.39,1.10,1.14,.098,.104,SC_,0.,.003);f.bx(.20,.34,1.06,1.13,.085,.101,WHITE,0.,.002);f.bx(.15,.39,.62,.70,.098,.104,SC_,0.,.003);icon(f,'bin',.27,.50,.10,.1045,col('#2f6f7c'),CREAM)
[f.tb([(u,1.66,.0),(u,1.66,.05),(u,1.695,.055)],.008,COP,0.,8) for u in(-.33,-.17,.19,.35)];f.bx(-.42,.44,1.63,1.69,.0,.014,OW,1.,.004)
f=Loc((X0,_B,20.28),0,IH_);f.A=np.array([[0,0,-1.],[0,1,0],[1.,0,0]])          # 西墙：一幅小花砖画，下面一盆植物
for i in range(3):
    for j in range(3):startile(WF,lambda u,h,t:f.p(u,h,t),-.25+.25*i,1.38+.25*j,.25,.010,(i+j)%2)
trim(WF,lambda u,h,t:f.p(u,h,t),lambda e:[(-.375-e,1.255-e),(-.375-e,2.005-.0+e),(.375+e,2.005+e),(.375+e,1.255-e),(-.375-e,1.255-e)],.05,OW,.0,.009,.1,False);ipot(f,.0,.24,.19,.36,KC['clay']);ipalm(f,0,.24,1.0,9,4)
lantern(IH_,G,-37.0,YC-.50,20.28,YC,.95)
lantern(IH_,WS,-35.55,YC-.42,18.62,YC,.72)
# 牌子：门上的图案，没有字
pl_=lambda u,h,zz,ks,w,hh:plate(Loc((u,_B+h,zz),0,IH_),w,hh,ks,COP,KC['deep'],KC['cream'],.68,.012)
pl_(-38.672,1.52,ZP+.018,('man','woman'),.24,.17);pl_(-37.565,1.52,ZP+.018,('man','woman'),.24,.17);pl_(-37.02+.0,1.56,zf,('wheel','baby'),.26,.17) if 0 else pl_(DRS[2][0]+.96,1.52,ZP+.103,('wheel','baby'),.34,.20)
# ======== 外面
WO=mesh('wcout');ZF=21.4;pf=lambda u,h,t:np.array([u,UPY+h,ZF+t],float);WX=(-39.6,-34.4)
a_=WX[0]+.22;b_=WX[1]-.22
for p,q in((a_,ENT-.55-.205),(ENT+.55+.205,b_)):dado(WO,pf,p,q,.0,.90,.235,.125)
mould(WO,pf,WIN_-.60-.24,WIN_+.60+.24,.945,CAPM,ADC*1.05,1.35,.2)
pm=lambda u,h,t:pf(u,h,-.17+t)          # 前厅的木格窗
for s in(-1,1):bar(WD,pm,(WIN_+s*.58,1.0),(WIN_+s*.58,1.62),.04,-.02,.02,LOG)
for h,ww in((1.02,.04),(1.62,.045)):bar(WD,pm,(WIN_-.60,h),(WIN_+.60,h),ww,-.022,.022,LOG)
bar(WD,pm,(WIN_,1.0),(WIN_,1.62),.04,-.02,.02,LOG);[starlat(WD,pm,WIN_+p,WIN_+q,1.04,1.60,0.,.14,LOG*1.06) for p,q in((-.56,-.02),(.02,.56))];fret(WD,pm,WIN_,.60,1.62,0.,LOG*1.04,.36,9,.017)
for x0_,x1_,z_,d_ in((a_,b_,ZF,1),(a_,b_,17.4,-1)):g=(lambda u,h,t,z_=z_,d_=d_:np.array([u,UPY+h,z_+d_*t],float));tband(WO,g,x0_,x1_,2.86,.17,.008);mould(WO,g,x0_,x1_,2.795,CAPM,ADC*1.04,1.,.2);mould(WO,g,x0_,x1_,3.032,CAPM,ADC*1.04,.9,.2)
for xx,d_ in((WX[0],-1),(WX[1],1)):g=(lambda u,h,t,xx=xx,d_=d_:np.array([xx+d_*t,UPY+h,u],float));tband(WO,g,17.62,21.18,2.86,.17,.008);mould(WO,g,17.62,21.18,2.795,CAPM,ADC*1.04,1.,.2);mould(WO,g,17.62,21.18,3.032,CAPM,ADC*1.04,.9,.2)
# 遮阳廊：三根木柱，木梁，上面铺一根根芦苇，地上是一条一条的影子
ZC=22.98;PX=(-39.42,-37.0,-34.58);yb=UPY+2.34;yw=UPY+2.66;yy=lambda z:yw+(yb+.10-yw)*(z-ZF)/(ZC-ZF)
for x in PX:
    WD.lathe([(0,0),(.17,0),(.17,.07),(.145,.10),(.145,.24),(.115,.30),(0,.30)],(x,UPY,ZC),vary(lkit.STONE,.03),.2,20);WD.lathe([(.062,0),(.075,.03),(.060,.09),(.066,.5),(.060,1.45),(.052,1.50),(.078,1.55),(.078,1.60),(.058,1.64),(.060,2.0)],(x,UPY+.29,ZC),vary(LOG,.03),1.,18)
    for e in(-1,1):
        if (x==PX[0] and e<0) or(x==PX[2] and e>0):continue
        A=np.linspace(0,PI/2,8);WD.tube([(x+e*(.055+.46*(1-math.cos(t))),yb-.52+.46*math.sin(t),ZC) for t in A],.026,LOG*1.03,1.,8)
WD.beam((PX[0]-.28,yb,ZC),(PX[2]+.28,yb,ZC),.11,.13,LOG,1.,.016);WD.beam((PX[0]-.10,yw-.07,ZF+.05),(PX[2]+.10,yw-.07,ZF+.05),.08,.11,LOG,1.,.012)
RF=np.linspace(PX[0]-.20,PX[2]+.20,13)
for x in RF:WD.beam((x,yy(ZF+.02),ZF+.02),(x,yy(ZC+.34),ZC+.34),.06,.085,vary(LOG,.04),1.,.010)
zr=ZF+.05
while zr<ZC+.36:WD.tube([(RF[0]-.12,yy(zr)+.058,zr),(-37.+RW_.uniform(-.2,.2),yy(zr)+.058+RW_.uniform(-.004,.004),zr),(RF[-1]+.12,yy(zr)+.058,zr)],.015+RW_.uniform(-.002,.003),vary(col('#c9a66c'),.06),1.,6);zr+=.056
for x in(-38.3,-35.7):lantern(T_,G,x,UPY+1.98,ZC-.42,yy(ZC-.42),.95)
# 墙上的圆牌和挂在廊子前面的牌子：男、女、轮椅，没有字
f=Loc(pf(-37.0,1.60,0),0,T_)
f.tb([(.335*math.cos(a),.335*math.sin(a),.012) for a in np.linspace(0,2*PI,41)],.022,ADC*1.06,.2,8,False);pq=lambda u,h,t:f.p(u,h,t);fan(WO,pq,[(.32*math.cos(a),.32*math.sin(a)) for a in np.linspace(0,2*PI,41)[:-1]],.012,KC['deep'])
for i in range(24):a=i*2*PI/24;fan(WO,pq,[(.285*math.cos(a)+.022*math.cos(a+b),.285*math.sin(a)+.022*math.sin(a+b)) for b in np.arange(4)*PI/2],.0135,KC['gold'] if i%2 else KC['teal'])
fan(WO,pq,[(.248*math.cos(a),.248*math.sin(a)) for a in np.linspace(0,2*PI,41)[:-1]],.014,KC['cream']);[icon(f,k_,x_,0.,.245,.016,col('#2f6f7c'),KC['cream']) for k_,x_ in(('man',-.145),('woman',.0),('wheel',.155))]
for o_ in(0,180):plate(Loc((-38.21,yb-.30,ZC),o_,T_),.96,.34,('man','woman','wheel'),OW,KC['cream'],'#2f6f7c',.74,.016)
[T_.tube([(-38.21+q*.38,yb-.14,ZC),(-38.21+q*.38,yb-.05,ZC)],.008,COP,0.,6) for q in(-1,1)]
# 窗下的长凳，门边的陶罐，廊子前的花槽
WD.box((1.50,.05,.40),(WIN_,UPY+.46,ZF+.24),OW,1.,.014);[WO.box((.16,.435,.36),(WIN_+q*.60,UPY+.2175,ZF+.22),ADC*1.05,.2,.03) for q in(-1,1)]
pot(-39.18,21.78,1.05,UPY);pot(-37.43,21.72,.82,UPY)
for x in(-35.8,):planter(WO,mesh('plants','leaf'),Loc((x,UPY,ZC-.14),0,T_),1.9,.28,.40,11,col('#e8776a'))
INN=_INN;B_WC=True
